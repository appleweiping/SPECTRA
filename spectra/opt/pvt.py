"""Risk-ordered corner exchange for budgeted PVT closure.

PVT closure asks for a design p with V_c(p) = 0 on every condition c of a
finite grid C (45 conditions here).  Simulating the whole grid for every
search candidate multiplies the cost by |C|.  This module treats the problem
as a semi-infinite minimax program and solves it with an exchange
(cutting-plane) scheme:

1. The search simulates only an active set A (TT plus the corners that have
   been shown to bind).  Every other corner is scored through a factorized
   corner-shift model fitted to the conditions simulated so far.
2. A candidate whose restricted objective reaches zero is passed to a
   separation oracle that simulates the remaining corners in decreasing
   predicted risk, in small batches, and stops at the first failing batch.
   Only a full pass simulates all |C| conditions.
3. Failing corners enter A (capacity-bounded), the shift model is refitted,
   and the search continues from the incumbent.

The corner-shift model writes each spec metric at condition c as its TT value
plus an additive shift in the same transformed space that the violation uses
(log10 for scale metrics, linear otherwise).  Shifts follow a main-effects
factorization over the process x temperature x supply grid,

    delta_{s,c} = a_s[proc(c)] + b_s[temp(c)] + d_s[vdd(c)],

so a handful of simulated corners predicts all 45.  The fit is a small ridge
regression per spec, refreshed after every simulated condition.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from ..sim.evaluate import LOG_METRICS, NOMINAL, PVT, cond_name, spec_key, violation

PROCS = ("tt", "ff", "ss", "sf", "fs")
TEMPS = (-40, 27, 125)
VDDS = (1.62, 1.8, 1.98)


def _g(metric: str, value):
    """Transform a metric into the space where corner shifts are additive."""
    if value is None:
        return None
    try:
        v = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(v):
        return None
    if metric in LOG_METRICS:
        return math.log10(max(abs(v), 1e-30))
    return v


def _ginv(metric: str, value: float, sign: float = 1.0):
    if metric in LOG_METRICS:
        return sign * 10 ** value
    return value


def _features(c: dict) -> np.ndarray:
    """One-hot main effects (TT, 27 C and 1.8 V are the reference levels)."""
    f = np.zeros(4 + 2 + 2)
    pi = PROCS.index(c["corner"]) if c["corner"] in PROCS else 0
    if pi > 0:
        f[pi - 1] = 1.0
    ti = TEMPS.index(c["temp"]) if c["temp"] in TEMPS else 1
    if ti == 0:
        f[4] = 1.0
    elif ti == 2:
        f[5] = 1.0
    vi = VDDS.index(c["vdd"]) if c["vdd"] in VDDS else 1
    if vi == 0:
        f[6] = 1.0
    elif vi == 2:
        f[7] = 1.0
    return f


def prior_risk(c: dict) -> float:
    """Designer prior on corner difficulty, used before any corner is simulated.

    Low supply removes headroom, slow and skewed process corners lower
    transconductance or unbalance mirrors, and temperature extremes move
    threshold and mobility in opposite directions.
    """
    r = 0.0
    r += {1.62: 2.0, 1.8: 0.0, 1.98: 0.7}.get(c["vdd"], 0.0)
    r += {"tt": 0.0, "ff": 0.6, "ss": 1.2, "sf": 1.1, "fs": 1.0}.get(c["corner"], 0.0)
    r += {-40: 0.9, 27: 0.0, 125: 0.8}.get(c["temp"], 0.0)
    return r


@dataclass
class CornerShiftModel:
    """Factorized additive model of metric shifts relative to TT."""

    specs: list
    ridge: float = 0.3
    # per spec metric: list of (features, shift, weight)
    data: dict = field(default_factory=dict)
    coef: dict = field(default_factory=dict)
    n_obs: int = 0

    def observe(self, tt_metrics: dict, cond: dict, metrics: dict, weight: float = 1.0) -> None:
        if not tt_metrics or not metrics or cond_name(cond) == cond_name(NOMINAL):
            return
        x = _features(cond)
        for s in self.specs:
            met = s["metric"]
            a, b = _g(met, tt_metrics.get(met)), _g(met, metrics.get(met))
            if a is None or b is None:
                continue
            self.data.setdefault(met, []).append((x, b - a, weight))
        self.n_obs += 1
        self._fit()

    def decay(self, factor: float = 0.85) -> None:
        """Down-weight old observations after the incumbent moves."""
        for met, rows in self.data.items():
            self.data[met] = [(x, y, w * factor) for x, y, w in rows if w * factor > 1e-3]
        self._fit()

    def _fit(self) -> None:
        for met, rows in self.data.items():
            X = np.array([r[0] for r in rows])
            y = np.array([r[1] for r in rows])
            w = np.array([r[2] for r in rows])
            W = np.diag(w)
            A = X.T @ W @ X + self.ridge * np.eye(X.shape[1])
            self.coef[met] = np.linalg.solve(A, X.T @ W @ y)

    def shift(self, metric: str, cond: dict) -> float:
        c = self.coef.get(metric)
        if c is None:
            return 0.0
        return float(_features(cond) @ c)

    def predict_metrics(self, tt_metrics: dict, cond: dict) -> dict:
        out = {}
        for s in self.specs:
            met = s["metric"]
            v = tt_metrics.get(met)
            gv = _g(met, v)
            if gv is None:
                out[met] = v
                continue
            sign = -1.0 if (met in LOG_METRICS and float(v) < 0) else 1.0
            out[met] = _ginv(met, gv + self.shift(met, cond), sign)
        return out

    def predict_violation(self, tt_metrics: dict, cond: dict) -> float:
        pm = self.predict_metrics(tt_metrics, cond)
        return float(sum(violation(s, pm.get(s["metric"])) for s in self.specs))


def cond_violation(task: dict, ev, cond: dict) -> float | None:
    chk = ev.checks.get(cond_name(cond)) if ev is not None else None
    if not chk:
        return None
    return float(sum(v[2] for v in chk.values()))


def cond_pass(task: dict, ev, cond: dict) -> bool:
    chk = ev.checks.get(cond_name(cond)) if ev is not None else None
    return bool(chk) and all(v[1] for v in chk.values())


class CornerExchange:
    """Active-set bookkeeping, restricted objective and the separation oracle.

    ``evaluate(conds) -> EvalResult`` must be a charged evaluator for a fixed
    design.  The class never simulates by itself, so all accounting stays with
    the caller's budget context.
    """

    def __init__(self, task: dict, capacity: int = 6, batch: int = 4, grid: list | None = None,
                 order: str = "forecast", guard: bool = True, promote_failures: bool = True, seed: int = 0):
        self.task = task
        self.order = order                    # forecast | prior | random  (separation-oracle order)
        self.guard = guard                    # forecast term in the restricted objective
        self.promote_failures = promote_failures
        self._rng = np.random.default_rng(seed + 9091)
        self.grid = list(grid or PVT)
        self.capacity = max(2, int(capacity))
        self.batch = max(1, int(batch))
        self.model = CornerShiftModel(task.get("specs", []))
        self.active = [NOMINAL]
        self.passed_on = {}          # cond name -> last observed pass flag for the incumbent
        self.history = []            # (round, conds simulated, first failure)
        self.verified = set()        # cond names that passed for the current verification candidate

    # ----------------------------------------------------------- learning
    def learn(self, ev) -> None:
        """Feed every simulated non-TT condition of one design into the shift model."""
        if ev is None or ev.status != "ok":
            return
        tt = ev.per_cond.get(cond_name(NOMINAL))
        if not tt:
            return
        for c in self.grid:
            name = cond_name(c)
            if name == cond_name(NOMINAL) or name not in ev.per_cond:
                continue
            self.model.observe(tt, c, ev.per_cond[name])

    # ----------------------------------------------------------- objective
    def restricted_score(self, ev) -> float:
        """max over simulated active corners and model-predicted inactive corners."""
        if ev is None or ev.status != "ok" or not ev.checks:
            return 50.0
        sim = max((sum(v[2] for v in chk.values()) for chk in ev.checks.values()), default=50.0)
        tt = ev.per_cond.get(cond_name(NOMINAL))
        if not self.guard or not tt or self.model.n_obs == 0:
            return float(sim)
        simulated = set(ev.checks)
        pred = 0.0
        for c in self.grid:
            if cond_name(c) in simulated:
                continue
            pred = max(pred, self.model.predict_violation(tt, c))
        # Predicted corners are discounted so a simulated failure always ranks
        # worse than an equally large forecast.
        return float(max(sim, 0.7 * pred))

    # ----------------------------------------------------------- oracle
    def risk_order(self, tt_metrics: dict | None, exclude: set) -> list:
        rest = [c for c in self.grid if cond_name(c) not in exclude]
        if self.order == "random":
            return [rest[i] for i in self._rng.permutation(len(rest))]
        if self.order == "forecast" and tt_metrics and self.model.n_obs > 0:
            key = lambda c: (-self.model.predict_violation(tt_metrics, c), -prior_risk(c))
        else:
            key = lambda c: -prior_risk(c)
        return sorted(rest, key=key)

    def verify(self, evaluate, tt_metrics: dict | None, already: dict | None = None):
        """Simulate remaining corners in risk order; stop at the first failing batch.

        ``already`` maps cond names to pass flags that were simulated for this
        design in the search step.  Returns (passed_all, failing_conds,
        simulated_results) where simulated_results maps cond name -> EvalResult.
        """
        done = dict(already or {})
        failing = [c for c in self.grid if done.get(cond_name(c)) is False]
        if failing:
            return False, failing, {}
        order = self.risk_order(tt_metrics, set(done))
        results = {}
        for i in range(0, len(order), self.batch):
            chunk = order[i:i + self.batch]
            ev = evaluate(chunk)
            if ev is None or ev.status == "budget":
                return False, [], results
            for c in chunk:
                results[cond_name(c)] = ev
            self.learn_partial(tt_metrics, ev, chunk)
            bad = [c for c in chunk if not cond_pass(self.task, ev, c)]
            if bad:
                self.history.append((len(self.history), len(results), [cond_name(c) for c in bad]))
                return False, bad, results
        self.history.append((len(self.history), len(results), []))
        return True, [], results

    def learn_partial(self, tt_metrics, ev, conds) -> None:
        if not tt_metrics or ev is None or ev.status != "ok":
            return
        for c in conds:
            m = ev.per_cond.get(cond_name(c))
            if m:
                self.model.observe(tt_metrics, c, m)

    def promote(self, failing: list, tt_metrics: dict | None = None) -> list:
        """Add failing corners to the active set, evicting the least risky ones."""
        if not self.promote_failures:
            return list(self.active)
        names = {cond_name(c) for c in self.active}
        for c in failing:
            if cond_name(c) not in names:
                self.active.append(c)
                names.add(cond_name(c))
        if len(self.active) > self.capacity:
            keep = [NOMINAL]
            rest = [c for c in self.active if cond_name(c) != cond_name(NOMINAL)]
            fresh = {cond_name(c) for c in failing}
            if tt_metrics and self.model.n_obs:
                rest.sort(key=lambda c: (cond_name(c) not in fresh,
                                         -self.model.predict_violation(tt_metrics, c)))
            else:
                rest.sort(key=lambda c: (cond_name(c) not in fresh, -prior_risk(c)))
            self.active = keep + rest[:self.capacity - 1]
        return list(self.active)
