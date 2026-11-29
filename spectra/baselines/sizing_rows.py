"""External fixed-topology rows, protocol v2 (clean-room "-style" re-implementations).

Every LLM row receives the same circuit context as SPECTRA's prompt: the template description and
builder source, raw variable bounds, testbench constants, the PDK sheet, the family knowledge
cards, the specified metric names and, for robust tasks, the robustness note.  The gm/Id lookup
table is the only resource private to SPECTRA.

Robust tasks use one shared corner protocol for every row (the generic part of SPECTRA's corner
exchange): candidates are simulated on an active set that starts at TT; a candidate that passes its
active set is verified on the remaining conditions in forecast-risk order, four at a time, stopping
at the first failing batch; failing conditions join the active set (capacity six).  What SPECTRA
adds on top -- the forecast guard band in its search objective, intent programs, diagnosis and
repair -- is not given to these rows.

A design that passes its active set but fails the verification keeps one effective score, the larger of its
active-set score and its verified grid violation (and, for a re-simulated design, of its worst earlier score);
every optimizer, restart, incumbent and feedback message uses that score.

Every simulation is charged to ``Ctx.evaluate``; budgets below are in condition units.
"""
from __future__ import annotations

import inspect
import json
import math
import os

import numpy as np

from ..agent import diagnose, llm
from ..agent.common import Budget, Ctx, task_texts
from ..agent.knowledge import render_cards, retrieve_cards
from ..agent.prompts import ROBUST_NOTE
from ..bench.templates import T
from ..opt.pvt import CornerExchange, cond_pass, prior_risk
from ..opt.sizing import Var
from ..sim.evaluate import NOMINAL, PVT, cond_name, region_report, spec_key

SYSTEM = """You are an expert analog IC designer reproducing a published sizing framework on a frozen topology
in the SkyWater SKY130 1.8 V process. Choose numeric values for the listed template variables only; never
add devices or change nets. Return JSON exactly in the requested format with values inside the bounds."""

PRACTITIONER = [NOMINAL, {"corner": "ss", "temp": 125, "vdd": 1.8}, {"corner": "ff", "temp": -40, "vdd": 1.8}]


# ---------------------------------------------------------------------------------------------- context
def raw_vars(task):
    return [Var(v["name"], float(v["lo"]), float(v["hi"]), bool(v.get("log", True)), bool(v.get("integer", False)))
            for v in task["sizing"]["variables"]]


def mid(v):
    return math.sqrt(v.lo * v.hi) if v.log else (v.lo + v.hi) / 2


def clip(x, vars_):
    out = {}
    for v in vars_:
        try:
            val = float(x.get(v.name, mid(v)))
        except (TypeError, ValueError, OverflowError):
            val = mid(v)
        if not math.isfinite(val):
            val = mid(v)
        val = min(v.hi, max(v.lo, val))
        out[v.name] = int(round(val)) if v.integer else val
    return out


def circuit_context(task, analysis=None):
    """The shared circuit context (identical information to SPECTRA's lifting prompt, minus the LUT API)."""
    name = task["sizing"]["template"]
    tpl = T[name]
    try:
        source = tpl.get("source_text") or inspect.getsource(tpl["build"])
    except (OSError, TypeError):
        source = "(builder source unavailable)"
    t = task_texts(task)
    bounds = ", ".join(f"{v.name}=[{v.lo:g},{v.hi:g}]" for v in raw_vars(task))
    cards = render_cards(retrieve_cards(task, analysis))
    parts = [f"Specification: {task['nl_spec']}",
             f"Frozen topology `{name}`: {tpl.get('doc', '')}",
             "Netlist builder (x[...] are the template variables):\n" + source,
             f"Template variables and bounds: {bounds}",
             f"Testbench constants: {json.dumps(task.get('tb', {}), default=str)}",
             "Specified metrics: " + ", ".join(s["metric"] for s in task.get("specs", [])),
             t["pdk"], "Topology knowledge:\n" + t["knowledge"], "Retrieved cards:\n" + cards]
    if task.get("robust"):
        parts.append(ROBUST_NOTE)
    return "\n\n".join(parts)


def ask_points(ctx, task, vars_, role, extra="", n=1):
    """Ask for ``n`` parameter points; returns a list of clipped dicts (shorter or empty on bad output).

    Every JSON shape is checked by type; anything unusable degrades to an empty answer, logged as
    ``parse_fallback``."""
    fmt = ('{"params": {"W1": 4.0, ...}}' if n == 1 else
           '{"points": [{"W1": 4.0, ...}, ...]}  (exactly %d points)' % n)
    prompt = (f"Role: {role}.\n\n{circuit_context(task)}\n\n" + (f"{extra}\n\n" if extra else "")
              + f"Return JSON only in the form {fmt}.")
    try:
        text = ctx.ask(prompt, SYSTEM, role)
    except llm.LLMError as exc:
        ctx.log("llm_failure_fallback", role=role, error=str(exc)[:200])
        return []
    data = llm.extract_json(text)
    names = {v.name for v in vars_}
    point = lambda p: isinstance(p, dict) and bool(names & set(p))   # a dict naming at least one variable
    pts = []
    if isinstance(data, list):                      # a bare list of points
        pts = [p for p in data if point(p)]
    elif isinstance(data, dict):
        for key in ("points", "params"):
            body = data.get(key)
            if isinstance(body, list):
                pts = [p for p in body if point(p)]
            elif point(body):
                pts = [body]
            if pts:
                break
        if not pts and point(data):                 # flat {"W1": 4.0, ...}, maybe with comments
            pts = [data]
    if not pts:
        ctx.log("parse_fallback", role=role, got=type(data).__name__)
    return [clip(p, vars_) for p in pts[:max(1, n)]]


def _pair(b):
    """(lo, hi) from ``[lo, hi]`` or ``{"lo": .., "hi": ..}``; None when malformed or not finite."""
    if isinstance(b, dict):
        b = [b.get("lo"), b.get("hi")]
    if not isinstance(b, (list, tuple)) or len(b) < 2:
        return None
    try:
        lo, hi = float(b[0]), float(b[1])
    except (TypeError, ValueError, OverflowError):
        return None
    return (lo, hi) if math.isfinite(lo) and math.isfinite(hi) else None


def ask_bounds(ctx, task, vars_, role, extra):
    """Ask for a narrowed search region; returns {name: (lo, hi)} within the template bounds."""
    prompt = (f"Role: {role}.\n\n{circuit_context(task)}\n\n{extra}\n\n"
              'Return JSON only: {"bounds": {"W1": [lo, hi], ...}, "params": {...}} where bounds narrow the '
              "search region for the next optimization loop and params is its starting point.")
    try:
        text = ctx.ask(prompt, SYSTEM, role)
    except llm.LLMError as exc:
        ctx.log("llm_failure_fallback", role=role, error=str(exc)[:200])
        return {}, None
    data = llm.extract_json(text)
    data = data if isinstance(data, dict) else {}
    bd = data.get("bounds")
    if isinstance(bd, list):                        # [{"name": "W1", "lo": .., "hi": ..}, ...]
        bd = {b["name"]: b for b in bd if isinstance(b, dict) and isinstance(b.get("name"), str)}
    bd = bd if isinstance(bd, dict) else {}
    out = {}
    for v in vars_:
        b = _pair(bd.get(v.name))
        if b is None:
            continue
        lo, hi = max(v.lo, min(b)), min(v.hi, max(b))
        if hi > lo:
            out[v.name] = (lo, hi)
    p = data.get("params")
    p = clip(p, vars_) if isinstance(p, dict) else None
    if not out or p is None:
        ctx.log("parse_fallback", role=role, bounds=len(out), params=p is not None)
    return out, p


# ---------------------------------------------------------------------------------------------- protocol
class Row:
    """Shared budgeted evaluation, corner protocol and incumbent tracking for one external run."""

    def __init__(self, task, model, seed, budget, method):
        self.task = task
        self.ctx = Ctx(task=task, model=model, seed=seed, method=method)
        self.ctx.budget = budget or Budget()
        self.vars = raw_vars(task)
        self.build = T[task["sizing"]["template"]]["build"]
        self.robust = bool(task.get("robust"))
        self.cx = CornerExchange(task) if self.robust else None
        mode = os.environ.get("SPECTRA_BASELINE_PVT", "exchange")
        if self.robust and mode == "fixed3":
            # Exploratory corner-protocol study only (run_bench --baseline-pvt fixed3): the fixed screening set of
            # SPECTRA's fixed3 ablation, acceptance by the same early-exit oracle, failures never promoted.
            self.cx = CornerExchange(task, promote_failures=False)
            self.cx.active = [NOMINAL, {"corner": "ss", "temp": 125, "vdd": 1.8},
                              {"corner": "ff", "temp": -40, "vdd": 1.8}]
        elif self.robust and mode == "classic5":
            # Same study (Addendum E): the industrial five-corner screening set, failures never promoted.
            self.cx = CornerExchange(task, promote_failures=False)
            self.cx.active = [NOMINAL, {"corner": "ss", "temp": -40, "vdd": 1.62}, {"corner": "ss", "temp": 125, "vdd": 1.62},
                              {"corner": "ff", "temp": -40, "vdd": 1.98}, {"corner": "ff", "temp": 125, "vdd": 1.98}]
        elif self.robust and mode == "ttgate":
            # Same study (Addendum E): search at TT, verify a TT-passing candidate on every condition in one batch.
            self.cx = CornerExchange(task, promote_failures=False)
            self.cx.active = [NOMINAL]
            self.cx.batch = len(self.cx.grid)
        elif self.robust and mode == "prior5":
            # Same study, static prior set (Addendum E): TT and the four conditions the designer prior ranks riskiest.
            self.cx = CornerExchange(task, promote_failures=False)
            self.cx.active = [NOMINAL] + sorted((c for c in PVT if cond_name(c) != cond_name(NOMINAL)),
                                                key=lambda c: -prior_risk(c))[:4]
        elif self.robust and mode == "fullgrid":
            # Same study, full-grid arm (as SPECTRA's fullgrid ablation): every candidate on all conditions.
            self.cx = CornerExchange(task, promote_failures=False)
            self.cx.active = list(PVT)
        self.rng = np.random.default_rng(seed + 4242)
        self.success_net = None
        self.history = []         # (x, effective score, ev, net)
        self.known_vio = {}       # net -> worst violation seen in a failed verification
        self.verify_fail = {}     # net -> (failing cond names, {cond name: EvalResult}) of that verification
        self.worst = {}           # net -> worst ok-status score over all its active-set simulations

    # -- evaluation
    def conds(self):
        return list(self.cx.active) if self.robust else [NOMINAL]

    def cost(self):
        return len(self.conds())

    def left(self):
        return self.ctx.sims_left()

    def eff(self, h):
        """Effective score of a history entry: its active-set score, raised to its known grid violation and to
        the worst score of any simulation of the same design (e.g. a later one on an enlarged active set)."""
        return max(float(h[1]), self.known_vio.get(h[3], 0.0), self.worst.get(h[3], 0.0))

    def simulated_on(self, h):
        """Condition names a history entry's design has been simulated on: its search step plus its verification."""
        return set(h[2].checks) | set(self.verify_fail.get(h[3], ([], {}))[1])

    def incumbent(self, default=None):
        """Parameters of the history point with the lowest effective score (``default`` before any simulation)."""
        return min(self.history, key=self.eff)[0] if self.history else default

    def evaluate(self, x):
        """Simulate one point on the active set; returns (effective score, ev, net).  Charges the budget.

        A design that passes its active set but fails the full verification scores its known grid violation,
        both in the history and for the caller; a re-simulated design never scores below its earlier worst."""
        x = clip(x, self.vars)
        try:
            net = self.build(x)
        except Exception:
            return 60.0, None, None
        if self.left() < self.cost():
            return 60.0, None, None
        ev = self.ctx.evaluate(net, self.conds())
        if ev.status == "budget":
            return 60.0, None, None
        score = float(ev.score) if ev.status == "ok" and math.isfinite(ev.score) else 50.0
        if self.robust and ev.status == "ok":
            self.cx.learn(ev)
        accepted = ev.status == "ok" and ev.passed and self._accept(x, net, ev)
        if not accepted:
            score = max(score, self.known_vio.get(net, 0.0), self.worst.get(net, 0.0))
        if ev.status == "ok":
            self.worst[net] = max(self.worst.get(net, 0.0), score)
        self.history.append((x, score, ev, net))
        return score, ev, net

    def best_net(self):
        """Verified pass first, then TT pass, then the effective score (search or known grid violation)."""
        best, rank_best = None, None
        for h in self.history:
            ev, net = h[2], h[3]
            if ev is None or ev.status != "ok" or net is None:
                continue
            tt_ok = cond_pass(self.task, ev, NOMINAL) if self.robust else bool(ev.passed)
            rank = (1, 0 if tt_ok else 1, self.eff(h))
            if rank_best is None or rank < rank_best:
                best, rank_best = net, rank
        return best

    def _accept(self, x, net, ev):
        if self.success_net is not None:
            return True
        if not self.robust:
            self.success_net = net
            return True
        tt = ev.per_cond.get(cond_name(NOMINAL))
        already = {n: all(v[1] for v in chk.values()) for n, chk in ev.checks.items()}

        def charged(conds):
            if self.left() < len(conds):
                return None
            return self.ctx.evaluate(net, conds)

        passed, failing, results = self.cx.verify(charged, tt, already)
        self.ctx.log("protocol_v2_verify", passed=passed, simulated=len(results),
                     failing=[cond_name(c) for c in failing])
        if passed:
            self.success_net = net
            return True
        worst = 0.0
        for name, evc in results.items():
            chk = evc.checks.get(name) if evc is not None else None
            if chk:
                worst = max(worst, float(sum(v[2] for v in chk.values())))
        if failing:
            self.cx.promote(failing, tt)
        # The failed design keeps its place only with its now-known grid violation.
        self.known_vio[net] = max(worst, 1e-3)
        self.verify_fail[net] = ([cond_name(c) for c in failing], results)
        return False

    @property
    def done(self):
        return self.success_net is not None

    def finish(self):
        ctx = self.ctx
        if self.success_net is not None:
            ctx.best = {"score": 0.0, "netlist": self.success_net, "passed": True}
            net, status = self.success_net, "success"
        else:
            net = self.best_net()
            status = "budget_exhausted"
        return {"status": status, "final_netlist": net,
                "active_corners": [cond_name(c) for c in self.cx.active] if self.cx else None,
                **ctx.summary(), "events": ctx.events}

    # -- feedback text for LLM rows
    def _verify_note(self, net):
        """One-line outcome of a failed full verification (empty for a design never verified)."""
        if net not in self.verify_fail:
            return ""
        names, results = self.verify_fail[net]
        if not names:
            return " [passed its active conditions; full PVT verification was cut short by the budget]"
        evc = results.get(names[0])
        chk = evc.checks.get(names[0], {}) if evc is not None else {}
        bad = [f"{s['metric']}={diagnose.fmt(chk[spec_key(s)][0])} (target {s['op']} {diagnose.fmt(s['value'])})"
               for s in self.task["specs"] if spec_key(s) in chk and not chk[spec_key(s)][1]]
        return (" [passed its active conditions but FAILED full PVT verification at " + ", ".join(names)
                + (f"; at {names[0]}: " + ", ".join(bad) if bad else "") + "]")

    def _table(self, h):
        """Spec table at the first failing verification condition, else at the worst simulated condition."""
        ev, net = h[2], h[3]
        names, results = self.verify_fail.get(net, ([], {}))
        evc = results.get(names[0]) if names else None
        if evc is not None and names[0] in evc.checks:
            return (f"Failed full PVT verification at {', '.join(names)}.\n"
                    + diagnose.spec_table(self.task, evc, None, cond=names[0]))
        if ev.status != "ok" or not ev.checks:
            return f"Evaluation status: {ev.status}; errors: " + "; ".join(ev.errors[:3])
        worst = max(ev.checks, key=lambda c: sum(v[2] for v in ev.checks[c].values()))
        return diagnose.spec_table(self.task, ev, None, cond=worst)

    def feedback(self, k=5, last=False):
        """Best ``k`` designs by effective score (each with its latest simulation) and the best one's spec table.
        ``last`` adds the most recent simulation with its spec table and, when it fails TT, AnalogCoder's
        zero-current operating-point message."""
        if not self.history:
            return "(no simulations yet)"
        latest = {h[3]: h for h in self.history}       # net -> its latest entry (the most recent active set)
        top = sorted(latest.values(), key=self.eff)[:k]
        lines = [f"Best {len(top)} simulated points so far (lower violation is better; 0 means all active "
                 f"conditions pass; a point that failed full PVT verification shows its verified violation):"]
        for h in top:
            short = {n: float(f"{v:.4g}") for n, v in h[0].items()}
            lines.append(f"- violation {self.eff(h):.4f}: {json.dumps(short)}{self._verify_note(h[3])}")
        lines.append("Spec table of the best point:\n" + self._table(top[0]))
        if last:
            h = self.history[-1]
            if h is top[0]:
                lines.append("Last simulated point: the best point above.")
            else:
                short = {n: float(f"{v:.4g}") for n, v in h[0].items()}
                lines.append(f"Last simulated point (violation {self.eff(h):.4f}): {json.dumps(short)}"
                             f"{self._verify_note(h[3])}\n" + self._table(h))
            off = [d for d, r in region_report(h[2].ops).items() if r["region"] == "off"]
            if off and not cond_pass(self.task, h[2], NOMINAL):   # TT op point; some devices are off by design
                lines.append("The circuit does not function correctly: the drain current I_D of "
                             + ", ".join(off) + " is 0.")
        if self.robust:
            lines.append("Active PVT conditions: " + ", ".join(cond_name(c) for c in self.cx.active))
        return "\n".join(lines)


# ---------------------------------------------------------------------------------------------- optimizers
def units(row, x):
    return np.array([v.to_unit(float(x.get(v.name, mid(v)))) for v in row.vars])


def from_units(row, u, vars_=None):
    vars_ = vars_ or row.vars
    return {v.name: v.from_unit(float(ui)) for v, ui in zip(vars_, u)}


def tpe(row, budget, seed, starts=(), vars_=None, tag="tpe", warm=False):
    """Optuna TPE over ``vars_`` (default: all raw variables); budget in condition units.

    ``warm`` adds the history points inside ``vars_`` to the study as completed trials with their effective score
    and skips starts that were already simulated (search step or verification) on the current active set."""
    import optuna
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    vars_ = vars_ or row.vars
    base = dict(starts[0]) if starts else {v.name: mid(v) for v in row.vars}
    study = optuna.create_study(direction="minimize", sampler=optuna.samplers.TPESampler(
        seed=seed, n_startup_trials=8, multivariate=True))
    known = []
    if warm:
        dists = {v.name: (optuna.distributions.IntDistribution(int(v.lo), int(v.hi)) if v.integer
                          else optuna.distributions.FloatDistribution(v.lo, v.hi, log=v.log)) for v in vars_}
        active = {cond_name(c) for c in row.conds()}
        for h in row.history:
            if active <= row.simulated_on(h):
                known.append(h[0])
            # Points scored on an earlier, smaller active set stay in the study with their effective score,
            # as they would in one persistent study; dropping them would erase the search memory at every
            # promotion of a failing condition.
            params = {v.name: h[0][v.name] for v in vars_}
            if all((int(v.lo) <= params[v.name] <= int(v.hi)) if v.integer else (v.lo <= params[v.name] <= v.hi)
                   for v in vars_):
                study.add_trial(optuna.trial.create_trial(params=params, distributions=dists, value=row.eff(h)))
    queued = []
    for s in starts:
        p = {v.name: min(v.hi, max(v.lo, float(s.get(v.name, mid(v))))) for v in vars_}
        q = {v.name: int(p[v.name]) if v.integer else p[v.name] for v in vars_}   # as suggest_int will fix it
        if warm and (p in queued or clip({**base, **q}, row.vars) in known):
            continue
        queued.append(p)
        study.enqueue_trial(p)
    start = row.ctx.sims
    while not row.done and row.ctx.sims - start + row.cost() <= budget and row.left() >= row.cost():
        tr = study.ask()
        x = dict(base)
        x.update({v.name: (tr.suggest_int(v.name, int(v.lo), int(v.hi)) if v.integer
                           else tr.suggest_float(v.name, v.lo, v.hi, log=v.log)) for v in vars_})
        sc, ev, _ = row.evaluate(x)
        study.tell(tr, sc)
        row.ctx.log("paper_search", algorithm=tag, score=round(sc, 5))
    return row.done


def cmaes(row, budget, seed, x0, sigma=0.25, vars_=None, tag="cmaes", state=None):
    """CMA-ES over unit coordinates; budget in condition units.

    ``state`` (a dict) carries the strategy and a partly simulated generation across calls: a stored strategy
    that has not stopped is resumed instead of restarting at ``x0``."""
    import cma
    vars_ = vars_ or row.vars
    base = dict(x0)
    state = {} if state is None else state
    es = state.get("es")
    if es is None or es.stop():
        u0 = [v.to_unit(float(base.get(v.name, mid(v)))) for v in vars_]
        es = state["es"] = cma.CMAEvolutionStrategy(u0, sigma, {"bounds": [0, 1], "seed": seed, "verbose": -9})
        state.pop("pending", None)
    start = row.ctx.sims
    while not row.done and not es.stop() and row.ctx.sims - start + row.cost() <= budget and row.left() >= row.cost():
        sols, scores = state.pop("pending", None) or (es.ask(), [])
        for s in sols[len(scores):]:
            if row.done or row.ctx.sims - start + row.cost() > budget or row.left() < row.cost():
                break
            x = dict(base)
            x.update(from_units(row, s, vars_))
            sc, _, _ = row.evaluate(x)
            scores.append(sc)
            row.ctx.log("paper_search", algorithm=tag, score=round(sc, 5))
        if len(scores) == len(sols):
            es.tell(sols, scores)
        else:
            state["pending"] = (sols, scores)
            break
    return row.done


def gp_bo(row, budget, seed, starts=(), propose=None, propose_every=40):
    """GP-UCB over unit coordinates; ``propose(row)`` may inject LLM points every ``propose_every`` units."""
    rng = np.random.default_rng(seed)
    X, y = [], []
    for s in starts:
        if row.done or row.left() < row.cost():
            break
        sc, _, _ = row.evaluate(s)
        X.append(units(row, s)); y.append(sc)
    start, last_prop = row.ctx.sims, row.ctx.sims
    d = len(row.vars)
    while not row.done and row.ctx.sims - start + row.cost() <= budget and row.left() >= row.cost():
        if propose is not None and row.ctx.sims - last_prop >= propose_every and row.ctx.calls_left() > 0:
            last_prop = row.ctx.sims
            for p in propose(row):
                if row.done or row.left() < row.cost():
                    break
                sc, _, _ = row.evaluate(p)
                X.append(units(row, p)); y.append(sc)
            continue
        if len(X) < 4:
            u = rng.random(d)
        else:
            Xa, ya = np.asarray(X), np.asarray(y)
            mu, sd = ya.mean(), ya.std() + 1e-9
            yn = (ya - mu) / sd
            d2 = ((Xa[:, None, :] - Xa[None, :, :]) ** 2).sum(-1)
            ls = max(0.08, float(np.median(np.sqrt(d2[d2 > 0]))) if np.any(d2 > 0) else 0.25)
            K = np.exp(-d2 / (2 * ls * ls)) + 1e-4 * np.eye(len(Xa))
            pool = np.vstack([rng.random((256, d)),
                              np.clip(Xa[np.argmin(ya)] + rng.normal(0, 0.08, (128, d)), 0, 1)])
            Ks = np.exp(-((pool[:, None, :] - Xa[None, :, :]) ** 2).sum(-1) / (2 * ls * ls))
            sol = np.linalg.solve(K, yn)
            mean = Ks @ sol
            var = np.maximum(1e-9, 1.0 - np.einsum("ij,ji->i", Ks, np.linalg.solve(K, Ks.T)))
            u = pool[int(np.argmin(mean - 2.0 * np.sqrt(var)))]
        x = from_units(row, u)
        sc, _, _ = row.evaluate(x)
        X.append(np.asarray(u)); y.append(sc)
        row.ctx.log("paper_search", algorithm="gp_ucb", score=round(sc, 5))
    return row.done


def lhs(row, n, seed):
    rng = np.random.default_rng(seed)
    d = len(row.vars)
    cols = [rng.permutation(n) for _ in range(d)]
    return [from_units(row, [(cols[j][i] + rng.random()) / n for j in range(d)]) for i in range(n)]


# ---------------------------------------------------------------------------------------------- rows
def run_analogcoder_style(task, model="claude-sonnet-5-5", seed=0, budget=None):
    """LLM-only feedback loop (AnalogCoder): propose, simulate, read feedback, revise; all 12 calls.

    The feedback adds the last simulated point and, when it fails TT, its zero-current devices.  An unusable
    reply simulates nothing: the incumbent is kept and the next call is told that the reply could not be used.
    No call is made once the simulation budget cannot cover another point."""
    row = Row(task, model, seed, budget, "analogcoder")
    pts = ask_points(row.ctx, task, row.vars, "feedback-driven sizing designer")
    x = pts[0] if pts else {v.name: mid(v) for v in row.vars}
    note = ""
    while not row.done and row.left() >= row.cost():
        if x is not None:
            row.evaluate(x)
        if row.done or row.ctx.calls_left() <= 0 or row.left() < row.cost():
            break
        calls = row.ctx.calls
        pts = ask_points(row.ctx, task, row.vars, "sizing revision from simulation feedback",
                         note + "Simulation feedback:\n" + row.feedback(last=True))
        if not pts and row.ctx.calls == calls:
            break                      # the LLM call itself failed (logged as llm_failure_fallback)
        x = pts[0] if pts else None
        note = "" if pts else ("Your previous reply contained no usable parameter values; return JSON exactly "
                               "in the requested form.\n\n")
    return row.finish()


def run_ado_llm_style(task, model="claude-sonnet-5-5", seed=0, budget=None):
    """LLM-seeded Gaussian-process BO with periodic LLM candidate proposals (ADO-LLM)."""
    row = Row(task, model, seed, budget, "ado_llm")
    seeds = ask_points(row.ctx, task, row.vars, "LLM initial candidates for Bayesian optimization", n=5)

    def propose(r):
        return ask_points(r.ctx, task, r.vars, "LLM candidate proposal inside Bayesian optimization",
                          "Optimization history:\n" + r.feedback(), n=2)
    gp_bo(row, row.left(), seed + 11, starts=seeds, propose=propose, propose_every=40)
    return row.finish()


def run_anaflow_style(task, model="claude-sonnet-5-5", seed=0, budget=None):
    """Analyst plan, then TPE with an LLM critic that adapts the sampling region and injects points (AnaFlow).

    Each round's TPE study is warm-started with the simulated history inside the current region."""
    row = Row(task, model, seed, budget, "anaflow")
    plan = ask_points(row.ctx, task, row.vars, "multi-agent circuit and specification analyst")
    starts = plan or [{v.name: mid(v) for v in row.vars}]
    rounds = 0
    vars_ = row.vars
    while not row.done and row.left() >= row.cost():
        rounds += 1
        tpe(row, min(row.left(), 36 * row.cost()), seed + 31 * rounds, starts=starts, vars_=vars_,
            tag="anaflow_adaptive_tpe", warm=True)
        if row.done or row.ctx.calls_left() <= 0 or row.left() < row.cost():
            continue
        bounds, center = ask_bounds(row.ctx, task, row.vars, "critic and adaptive-sampling advisor",
                                    "Optimization history:\n" + row.feedback())
        if bounds:
            vars_ = [Var(v.name, *bounds.get(v.name, (v.lo, v.hi)), v.log, v.integer) for v in row.vars]
        best_x = row.incumbent(starts[0])
        starts = [center or best_x, best_x]
    return row.finish()


def run_artisan_style(task, model="claude-sonnet-5-5", seed=0, budget=None):
    """Domain-plan initialization, CMA-ES parameter tuning, LLM re-planning when tuning stalls (Artisan).

    CMA-ES keeps its state while each 60-candidate round improves the effective incumbent.  After a round
    without improvement the model re-plans; its point is simulated as an extra start, and CMA-ES restarts
    there only if it beats the incumbent."""
    row = Row(task, model, seed, budget, "artisan")
    plan = ask_points(row.ctx, task, row.vars, "domain-specific sizing plan and parameter tuning")
    x0 = plan[0] if plan else {v.name: mid(v) for v in row.vars}
    state, best, k = {}, math.inf, 0
    while not row.done and row.left() >= row.cost():
        k += 1
        cmaes(row, min(row.left(), 60 * row.cost()), seed + 41 * k, x0, sigma=0.2, tag="artisan_cmaes",
              state=state)
        if row.done:
            break
        prev, best = best, min(map(row.eff, row.history), default=math.inf)
        x0 = row.incumbent(x0)
        if best < prev - 1e-4 or row.ctx.calls_left() <= 0 or row.left() < row.cost():
            continue
        pts = ask_points(row.ctx, task, row.vars, "re-plan after parameter tuning stalled",
                         "Tuning history:\n" + row.feedback())
        if pts and row.left() >= row.cost():
            sc, _, _ = row.evaluate(pts[0])
            if sc < best:
                x0, state, best = pts[0], {}, sc
    return row.finish()


def run_autosizer_style(task, model="claude-sonnet-5-5", seed=0, budget=None):
    """Reflective two-loop sizing (AutoSizer): LLM builds a search region, TPE inner loop, reflection."""
    row = Row(task, model, seed, budget, "autosizer")
    bounds, x0 = ask_bounds(row.ctx, task, row.vars, "search-space construction (outer loop)",
                            "No simulations yet: propose a promising region and starting point.")
    outer = 0
    while not row.done and row.left() >= row.cost():
        outer += 1
        vars_ = [Var(v.name, *bounds.get(v.name, (v.lo, v.hi)), v.log, v.integer) for v in row.vars]
        share = row.left() if row.ctx.calls_left() <= 0 else max(row.cost() * 12, row.left() // 2)
        starts = [s for s in [x0] if s] + ([row.incumbent()] if row.history else [])
        tpe(row, share, seed + 11 * outer, starts=starts, vars_=vars_, tag="autosizer_inner")
        if row.done or row.ctx.calls_left() <= 0 or row.left() < row.cost():
            continue
        hits = []
        if row.history:
            bx = row.incumbent()
            for v in vars_:
                span = (math.log(v.hi) - math.log(v.lo)) if v.log else (v.hi - v.lo)
                pos = ((math.log(bx[v.name]) - math.log(v.lo)) if v.log else (bx[v.name] - v.lo)) / max(span, 1e-12)
                if pos < 0.03 or pos > 0.97:
                    hits.append(f"{v.name} at {'lower' if pos < 0.5 else 'upper'} edge of the current region")
        bounds, x0 = ask_bounds(row.ctx, task, row.vars, "reflection: update the search region",
                                "Inner-loop result:\n" + row.feedback()
                                + ("\nRegion edges hit: " + "; ".join(hits) if hits else ""))
    return row.finish()


def run_atlas_style(task, model="claude-sonnet-5-5", seed=0, budget=None):
    """Latin-hypercube exploration then Mapper-style frontier/bridge acquisition (ATLAS, no LLM)."""
    row = Row(task, model, seed, budget, "atlas")
    for x in lhs(row, min(24, max(4, row.left() // max(1, row.cost()) // 4)), seed + 23):
        if row.done or row.left() < row.cost():
            break
        row.evaluate(x)
    rng = np.random.default_rng(seed + 24)
    while not row.done and row.left() >= row.cost() and row.history:
        P = np.array([units(row, h[0]) for h in row.history])
        S = np.array([row.eff(h) for h in row.history])
        k = max(2, min(5, len(P) // 4))
        D = np.linalg.norm(P[:, None, :] - P[None, :, :], axis=-1)
        np.fill_diagonal(D, np.inf)
        sparsity = np.sort(D, axis=1)[:, :k].mean(axis=1)
        frontier = np.argsort(S)[:max(1, len(S) // 4)]
        bridge = np.argsort(-sparsity)[:max(1, len(S) // 4)]
        anchor = P[int(rng.choice(np.unique(np.concatenate([frontier, bridge]))))]
        step = rng.normal(0, 0.1, P.shape[1])
        if rng.random() < 0.5:
            step += P[int(rng.choice(frontier))] - anchor
        row.evaluate(from_units(row, np.clip(anchor + step, 0, 1)))
    return row.finish()


def run_glova_style(task, model="claude-sonnet-5-5", seed=0, budget=None):
    """Risk-sensitive initialization, then global/local Gaussian search around the incumbent (GLOVA).

    The incumbent keeps the active set it was scored on.  When a candidate that does not beat it was scored on
    a different (promoted) active set, the incumbent is re-simulated there (charged) before the comparison."""
    row = Row(task, model, seed, budget, "glova")
    act = lambda: {cond_name(c) for c in row.conds()}
    pts = ask_points(row.ctx, task, row.vars, "risk-sensitive, variation-aware initialization")
    inc = pts[0] if pts else {v.name: mid(v) for v in row.vars}
    inc_score, _, inc_net = row.evaluate(inc)
    inc_act = act()
    rng = np.random.default_rng(seed + 51)
    sigma, stall = 0.25, 0
    while not row.done and row.left() >= row.cost():
        u = units(row, inc) + rng.normal(0, sigma, len(row.vars))
        x = from_units(row, np.clip(u, 0, 1))
        sc, _, net = row.evaluate(x)
        x_act = act()
        # effective score of the incumbent
        inc_score = max(inc_score, row.known_vio.get(inc_net, 0.0), row.worst.get(inc_net, 0.0))
        if sc >= inc_score and inc_act != x_act and not row.done and row.left() >= row.cost():
            inc_score, _, inc_net = row.evaluate(inc)       # re-score the incumbent on the promoted corners
            inc_act = act()
        if sc < inc_score:
            inc, inc_score, inc_net, inc_act, stall = x, sc, net, x_act, 0
            sigma = min(0.3, sigma * 1.1)
        else:
            stall += 1
            if stall >= 6:
                sigma, stall = max(0.04, sigma * 0.7), 0
    return row.finish()


def classical(optimizer):
    def runner(task, model="none", seed=0, budget=None):
        row = Row(task, "none", seed, budget, f"classical_{optimizer}")
        x0 = {v.name: mid(v) for v in row.vars}
        if optimizer == "tpe":
            tpe(row, row.left(), seed + 3, starts=[x0], tag="classical_tpe")
        elif optimizer == "cmaes":
            k = 0
            while not row.done and row.left() >= row.cost():
                k += 1
                best = row.incumbent(x0)
                cmaes(row, row.left(), seed + 7 * k, best, sigma=0.3 if k == 1 else 0.15, tag="classical_cmaes")
        else:
            rng = np.random.default_rng(seed)
            while not row.done and row.left() >= row.cost():
                row.evaluate(from_units(row, rng.random(len(row.vars))))
        return row.finish()
    return runner


ROWS = {
    "analogcoder": run_analogcoder_style,
    "ado_llm": run_ado_llm_style,
    "anaflow": run_anaflow_style,
    "artisan": run_artisan_style,
    "autosizer": run_autosizer_style,
    "atlas": run_atlas_style,
    "glova": run_glova_style,
    "classical_tpe": classical("tpe"),
    "classical_cmaes": classical("cmaes"),
    "classical_random": classical("random"),
}
