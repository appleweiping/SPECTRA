"""SPECTRA on a frozen topology: intent lifting, archive diagnosis, corner exchange.

The fixed-topology track hands every framework the same parametric netlist and
raw variable box (W, L, R, C, ratios).  SPECTRA keeps its own action space:
the LLM writes an executable *lifting program* that maps a few physical intent
variables (gm/Id, L, branch currents, f0/Q, compensation ratios) to the raw
template variables through the gm/Id lookup tables.  Search then runs in the
intent space, where mirror ratios and current budgets stay consistent by
construction.

Robust tasks use the risk-ordered corner exchange of :mod:`spectra.opt.pvt`:
candidates are simulated on a small active corner set and scored with a
factorized corner-shift forecast for the remaining corners; a candidate that
clears the restricted problem is verified corner by corner in risk order and
the first failing corners enter the active set.

Every simulator call goes through :class:`Ctx.evaluate`, so the 300-unit
condition budget and the 12-call LLM cap are identical to the external rows.
"""
from __future__ import annotations

import inspect
import json
import math
from dataclasses import dataclass

import numpy as np

from ..bench.templates import T
from ..opt.pvt import CornerExchange, cond_pass, prior_risk
from ..opt.sizing import Var
from ..sim.evaluate import NOMINAL, PVT, cond_name, shaping_extra, spec_key
from . import diagnose, llm
from .common import Budget, Ctx, task_texts
from .knowledge import render_cards, retrieve_cards
from .prompts import ROBUST_NOTE
from .sandbox import run_program

SYSTEM_LIFT = """You are SPECTRA, an expert analog IC designer working in the SkyWater SKY130 1.8 V process.
The circuit topology is frozen by the benchmark. You do not guess raw widths: you write a short Python
LIFTING PROGRAM that maps a few physical design-intent variables (gm/Id, channel length, branch currents,
filter f0/Q, compensation ratios) to the template's raw variables using a characterised gm/Id lookup table,
and that predicts its own performance with first-order models. A deterministic tool chain executes the
program, simulates it with ngspice and returns a diagnosis. Budget currents and headroom first, keep
Vds-Vdsat margins, then size. Be concise in prose; put effort into the program."""

LIFT_DOC = '''Lifting-program API (Python; `math`, `np`, `par`, `db`, `PI`, `UT` are pre-imported; no imports, no I/O):
PARAMS = {"name": (initial, lo, hi), ...}   # 3-8 INTENT variables; a numerical refiner searches inside [lo, hi]
                                            # (log-scale when hi/lo > 4), so give honest, generous ranges
def lift(p, lut, spec):                     # p: dict of PARAMS values; spec: testbench constants (cl, iref, ...)
    op = lut.size(dev, gm_id, L, Id, vds=0.6, vsb=0.0)   # dev 'n'|'p' -> DevOP with fields
         # W [um], L, Id, gm_id, vgs, vth, vdsat, gm, gds, gmbs, cgg, cgd, cdd [F], ft, intrinsic_gain
    lut.op(dev, W, L, vgs, vds, vsb=0.0) -> dict(Id, gm, gds, vth, vdsat, gm_id, cgg)   # forward model
    lut.at(corner, temp)                    # same API at corner tt/ff/ss/sf/fs and temp -40/27/125
    x = {...}                               # a value for EVERY template variable listed below (W, L in um)
    return x, {"metric": predicted_value, ...}   # predictions use the spec metric names/units
Rules: values are clipped to the template bounds (the diagnosis reports clipping); matched devices already share
template variables; ratio variables scale reference widths exactly as the builder code shows, so derive them
from your current budget (e.g. a mirror ratio equals I_out / I_ref when both devices share L and gm/Id).'''

LIFT_PLAN = """# Task
{nl_spec}

## Frozen topology: template `{template}` ({doc})
The benchmark builds the netlist with this code; `x[...]` are the template variables you must set:
```python
{source}
```
Template variables and bounds: {bounds}
Testbench constants passed to lift() as `spec`: {tb}
Predict the specified metrics using exactly these names and the spec units: {spec_metrics}
{robust_note}
## Process
{pdk}

## Topology knowledge
{knowledge}

## How you work
{lift_doc}

Reply with ONE complete lifting program (PARAMS and lift) in a ```python block, preceded by at most 80 words
on your current/headroom budget."""

LIFT_FIX = """Your lifting program failed to execute:
{error}

Template variables that lift() must return: {names}
Return the corrected COMPLETE program in a ```python block."""

LIFT_ITERATE = """# Task - revision {it} (LLM calls left: {calls_left}, simulation budget left: {sims_left})
{nl_spec}

## Current lifting program
```python
{program}
```

## Incumbent design and diagnosis
{diagnosis}

## Retrieved knowledge cards
{cards}

## Search trace (most recent last)
{history}

Choose ONE action. Reply with a ```json block {{"action": "refine"|"edit", "reason": "<= 50 words"}} plus:
- "refine": the intent parameterization is right; optionally add "params" (new initial intent values) and
  "bounds" {{"name": [lo, hi]}} to move or widen the search region.
- "edit": a COMPLETE new lifting program in a ```python block (new intent variables, current budget,
  bias/compensation equations or wider ranges). Use it when devices sit in the wrong region, variables are
  clipped at their bounds, predictions disagree with simulation, or a spec is structurally out of reach.
{robust_note}"""

SYSTEM_RAW = """You are SPECTRA, an expert analog IC designer working in the SkyWater SKY130 1.8 V process.
The topology is frozen. Choose numeric values for the listed template variables only, using the knowledge
cards and diagnosis. Return JSON only with a params object whose values lie within the supplied bounds."""


@dataclass
class FixedConfig:
    use_intent: bool = True        # LLM lifting program (else LLM proposes raw values)
    use_diag: bool = True          # structured diagnosis + archive attribution in revisions
    use_refine: bool = True        # trust-region CMA-ES (else LLM-only revisions plus a random local probe)
    use_knowledge: bool = True     # retrieved family cards
    pvt: str = "exchange"          # exchange | fullgrid | fixed3 | prior5 | classic5 | ttgate | ttgate_ee | exchange_noee
    capacity: int = 6
    batch: int = 4
    raw_polish: bool = True
    global_search: str = "tpe"     # tpe | lhs: global stage in the current space (first tranche, far stalls)
    guard: bool = True             # forecast guard band in the restricted objective
    order: str = "forecast"        # separation-oracle order: forecast | prior | random


# ---------------------------------------------------------------------------- spaces
def _vars(task):
    return [Var(v["name"], float(v["lo"]), float(v["hi"]), bool(v.get("log", True)), bool(v.get("integer", False)))
            for v in task["sizing"]["variables"]]


def _mid(v):
    return math.sqrt(v.lo * v.hi) if v.log else (v.lo + v.hi) / 2


def _clip_raw(x, vars_):
    out, clipped = {}, []
    for v in vars_:
        try:
            val = float(x.get(v.name, _mid(v)))
        except (TypeError, ValueError):
            val = _mid(v)
        if not math.isfinite(val):
            val = _mid(v)
        c = min(v.hi, max(v.lo, val))
        if v.name in x and abs(c - val) > 1e-12 * max(1.0, abs(val)):
            clipped.append(f"{v.name}={val:.4g}->{c:.4g} ({'upper' if val > v.hi else 'lower'} bound)")
        out[v.name] = int(round(c)) if v.integer else c
    return out, clipped


class RawSpace:
    kind = "raw"

    def __init__(self, vars_):
        self.vars = list(vars_)
        self.names = [v.name for v in self.vars]

    def lift(self, ps):
        res = []
        for p in ps:
            x, clipped = _clip_raw(p, self.vars)
            res.append({"ok": True, "x": x, "pred": {}, "clipped": clipped, "params": dict(p)})
        return res

    def init(self):
        return {v.name: _mid(v) for v in self.vars}


class IntentSpace:
    kind = "intent"

    def __init__(self, program, params_spec, raw_vars, tb):
        self.program = program
        self.raw_vars = list(raw_vars)
        self.tb = tb
        self.params_spec = dict(params_spec)
        self.vars = []
        for k, (init, lo, hi) in self.params_spec.items():
            if hi > lo:
                self.vars.append(Var(k, float(lo), float(hi), log=(lo > 0 and hi / lo > 4)))
        self.names = [v.name for v in self.vars]

    def init(self):
        return {k: float(v[0]) for k, v in self.params_spec.items()}

    def lift(self, ps):
        full = []
        for p in ps:
            q = self.init()
            q.update(p)
            full.append(q)
        out = run_program(self.program, full, spec=self.tb, mode="lift", variables=[v.name for v in self.raw_vars])
        if not out.get("ok"):
            return [{"ok": False, "error": out.get("error", "program failed"), "params": p} for p in full]
        res = []
        for p, r in zip(full, out["results"]):
            if not r.get("ok"):
                res.append({"ok": False, "error": r.get("error", "lift failed"), "params": p})
                continue
            x, clipped = _clip_raw(r["x"], self.raw_vars)
            res.append({"ok": True, "x": x, "pred": r.get("pred") or {}, "clipped": clipped,
                        "missing": (r.get("program_stats") or {}).get("missing", []), "params": p})
        return res


def _probe_program(program, raw_vars, tb):
    out = run_program(program, [{}], spec=tb, mode="lift", variables=[v.name for v in raw_vars])
    if not out.get("ok"):
        return None, out.get("error", "program failed")
    r = out["results"][0]
    if not r.get("ok"):
        return None, r.get("error", "lift failed")
    missing = (r.get("program_stats") or {}).get("missing", [])
    if missing:
        return None, f"lift() did not return values for template variables {missing}"
    params = {k: tuple(v) for k, v in out.get("PARAMS", {}).items()}
    if not any(v[2] > v[1] for v in params.values()):
        return None, "PARAMS has no searchable variable (every range is empty)"
    return params, None


# ---------------------------------------------------------------------------- the runner
class FixedSpectra:
    def __init__(self, task, model="claude-sonnet-5-5", seed=0, budget=None, cfg: FixedConfig | None = None,
                 method="spectra"):
        self.task = task
        self.cfg = cfg or FixedConfig()
        self.ctx = Ctx(task=task, model=model, seed=seed, method=method)
        self.ctx.budget = budget or Budget()
        self.raw_vars = _vars(task)
        self.build = T[task["sizing"]["template"]]["build"]
        self.robust = bool(task.get("robust"))
        self.tb = dict(task.get("tb", {}))
        self.rng = np.random.default_rng(seed + 1009)
        self.program = None
        self.space = RawSpace(self.raw_vars)
        if self.robust:
            fixed3 = self.cfg.pvt in ("fixed3", "prior5", "classic5", "ttgate", "ttgate_ee")   # static sets, never promoted
            self.cx = CornerExchange(task, capacity=self.cfg.capacity, batch=self.cfg.batch,
                                     order=self.cfg.order,
                                     guard=self.cfg.guard and not fixed3 and self.cfg.pvt != "exchange_noee",
                                     promote_failures=not fixed3, seed=seed)
            if self.cfg.pvt == "fullgrid":
                self.cx.active = list(PVT)
            elif self.cfg.pvt == "classic5":
                # Industrial five-corner screening set (Addendum E): TT plus slow/low-supply and fast/high-supply
                # process corners at both temperature extremes; never promoted, verified violations always scored.
                self.cx.active = [NOMINAL, {"corner": "ss", "temp": -40, "vdd": 1.62}, {"corner": "ss", "temp": 125, "vdd": 1.62},
                                  {"corner": "ff", "temp": -40, "vdd": 1.98}, {"corner": "ff", "temp": 125, "vdd": 1.98}]
            elif self.cfg.pvt == "ttgate":
                # TT-gated full verification (Addendum E): search at TT only; a TT-passing candidate is checked on
                # every remaining condition in one batch (no early exit); verified violations always scored.
                self.cx.active = [NOMINAL]
                self.cx.batch = len(self.cx.grid)
            elif self.cfg.pvt == "ttgate_ee":
                # Factorial arm (Addendum F): search at TT only, early-exit verification in batches of four as in the
                # exchange, no promotion of failed conditions; verified violations always scored.  No guard band.
                self.cx.active = [NOMINAL]
            elif self.cfg.pvt == "exchange_noee":
                # Factorial arm (Addendum F): failed conditions are promoted as in the exchange, but a candidate that
                # passes its active set is checked on all remaining conditions in one batch (no early exit).
                # No guard band.
                self.cx.batch = len(self.cx.grid)
            elif self.cfg.pvt == "prior5":
                # Static set from the designer prior (Addendum E): TT and the four conditions the prior ranks
                # riskiest; acceptance by the same oracle, never promoted, verified violations always scored.
                self.cx.active = [NOMINAL] + sorted((c for c in PVT if cond_name(c) != cond_name(NOMINAL)),
                                                    key=lambda c: -prior_risk(c))[:4]
            elif fixed3:
                # Fixed practitioner screening set; acceptance by the same oracle, never promoted.
                self.cx.active = [NOMINAL, {"corner": "ss", "temp": 125, "vdd": 1.8},
                                  {"corner": "ff", "temp": -40, "vdd": 1.8}]
        else:
            self.cx = None
        self.archive = []            # (space kind, unit vector, score)
        self.history = []
        self.inc = None              # incumbent dict: params, x, net, ev, score, pred, clipped
        self.best_robust = None      # (rank tuple, net)
        self.success_net = None
        self.success_space = None
        self.verify_rounds = 0

    # ------------------------------------------------------------- LLM helpers
    def _ask(self, prompt, system, tag):
        try:
            return self.ctx.ask(prompt, system, tag)
        except llm.LLMError as exc:
            self.ctx.calls += 1
            self.ctx.log("llm_failure_fallback", role=tag, error=str(exc)[:240])
            return ""

    def _bounds_text(self):
        return ", ".join(f"{v.name}=[{v.lo:g},{v.hi:g}]" for v in self.raw_vars)

    def _knowledge(self, analysis=None):
        if not self.cfg.use_knowledge:
            return "(no family-specific cards; use only the interface, PDK and observed simulation evidence)"
        t = task_texts(self.task)
        cards = retrieve_cards(self.task, analysis)
        return t["knowledge"] + "\nRetrieved cards:\n" + render_cards(cards)

    def _plan_intent(self):
        tpl = T[self.task["sizing"]["template"]]
        try:
            source = tpl.get("source_text") or inspect.getsource(tpl["build"])
        except (OSError, TypeError):
            source = "(builder source unavailable)"
        t = task_texts(self.task)
        prompt = LIFT_PLAN.format(nl_spec=self.task["nl_spec"], template=self.task["sizing"]["template"],
                                  doc=tpl.get("doc", ""), source=source, bounds=self._bounds_text(),
                                  tb=json.dumps(self.tb, default=str),
                                  robust_note=("\n" + ROBUST_NOTE + "\n") if self.robust else "",
                                  pdk=t["pdk"], knowledge=self._knowledge(), lift_doc=LIFT_DOC,
                                  spec_metrics=", ".join(sp["metric"] for sp in self.task.get("specs", [])))
        text = self._ask(prompt, SYSTEM_LIFT, "lift_plan")
        program = llm.extract_block(text, "python")
        for attempt in range(2):
            if program:
                params, err = _probe_program(program, self.raw_vars, self.tb)
                if params is not None:
                    return program, params
            else:
                err = "No ```python lifting program was found in your reply."
            if self.ctx.calls_left() <= 2:
                break
            text = self._ask(prompt + "\n\n" + LIFT_FIX.format(error=str(err)[-1800:],
                                                               names=[v.name for v in self.raw_vars]),
                             SYSTEM_LIFT, f"lift_fix{attempt + 1}")
            program = llm.extract_block(text, "python") or program
        self.ctx.log("intent_fallback_raw", error=str(err)[:240])
        return None, None

    def _plan_raw(self):
        prompt = (f"Specification: {self.task['nl_spec']}\nTemplate: {self.task['sizing']['template']}\n"
                  f"Variables: {self._bounds_text()}\nKnowledge:\n{self._knowledge()}\n"
                  "Return JSON only, for example {\"params\": {\"W1\": 4.0}}.")
        text = self._ask(prompt, SYSTEM_RAW, "raw_plan")
        data = llm.extract_json(text) or {}
        params = data.get("params", data) if isinstance(data, dict) else {}
        x, _ = _clip_raw(params if isinstance(params, dict) else {}, self.raw_vars)
        return x

    # ------------------------------------------------------------- evaluation
    def _conds(self):
        if not self.robust:
            return [NOMINAL]
        return list(self.cx.active)

    def _score(self, ev):
        """Search objective: (restricted) capped violation plus dense shaping far from feasibility."""
        if ev is None or ev.status != "ok":
            return 50.0
        base = (float(ev.score) if math.isfinite(ev.score) else 50.0) if not self.robust \
            else self.cx.restricted_score(ev)
        extra = 0.0
        for metrics in ev.per_cond.values():
            if metrics:
                extra = max(extra, shaping_extra(self.task.get("specs", []), metrics))
        return base + 0.25 * extra

    def _evaluate_batch(self, ps):
        """Lift, build and simulate a batch of points of the current space."""
        lifted = self.space.lift(ps)
        out = []
        conds = self._conds()
        from concurrent.futures import ThreadPoolExecutor

        def one(item):
            if not item.get("ok"):
                return None, None
            try:
                net = self.build(item["x"])
            except Exception as exc:  # builder failure counts as an invalid design
                item["error"] = f"builder failed: {exc}"
                return None, None
            if self.ctx.sims_left() < len(conds):
                return net, None
            return net, self.ctx.evaluate(net, conds)

        with ThreadPoolExecutor(max_workers=4) as ex:
            evs = list(ex.map(one, lifted))
        for item, (net, ev) in zip(lifted, evs):
            if ev is not None and ev.status == "budget":
                ev = None
            if self.robust and ev is not None:
                self.cx.learn(ev)
            sc = self._score(ev)
            rec = {**item, "net": net, "ev": ev, "score": sc,
                   "vio": ({n: float(sum(v[2] for v in chk.values())) for n, chk in ev.checks.items()}
                           if ev is not None and ev.status == "ok" else {})}
            out.append(rec)
            if ev is not None and ev.status == "ok":
                self._track_robust(rec)
        return out

    def _active_pass(self, rec):
        ev = rec.get("ev")
        if ev is None or ev.status != "ok":
            return False
        return all(all(v[1] for v in chk.values()) for chk in ev.checks.values())

    def _track_robust(self, rec):
        ev = rec["ev"]
        if not self.robust:
            if ev.score < self.ctx.best.get("score", float("inf")):
                self.ctx.best = {"score": float(ev.score), "netlist": rec["net"], "passed": bool(ev.passed)}
            return
        tt_ok = cond_pass(self.task, ev, NOMINAL)
        rank = (0 if tt_ok else 1, float(rec["score"]))
        if self.best_robust is None or rank < self.best_robust[0]:
            self.best_robust = (rank, rec["net"])

    def _update_incumbent(self, recs):
        improved = False
        for r in recs:
            if r.get("ev") is None:
                continue
            if self.inc is None or r["score"] < self.inc["score"] - 1e-9:
                self.inc = r
                improved = True
        return improved

    def _rescore(self, rec):
        """Restricted objective of a record under the *current* active set.

        Conditions simulated for this design (search or verification) use their
        simulated violation; active conditions it never saw and inactive
        conditions use the corner-shift forecast (inactive ones discounted).
        """
        ev = rec.get("ev")
        if ev is None or ev.status != "ok":
            return 50.0
        tt = ev.per_cond.get(cond_name(NOMINAL)) or {}
        vio = rec.get("vio", {})
        active = {cond_name(c) for c in self.cx.active}
        if self.cfg.pvt in ("prior5", "classic5", "ttgate", "ttgate_ee"):   # static sets never grow: a verified failure counts anywhere
            active = set(vio) | active
        sim = max([v for k, v in vio.items() if k in active] + [0.0])
        pred_active, pred_rest = 0.0, 0.0
        if self.cx.model.n_obs and tt:
            for c in self.cx.grid:
                n = cond_name(c)
                if n in vio:
                    continue
                pv = self.cx.model.predict_violation(tt, c)
                if n in active:
                    pred_active = max(pred_active, pv)
                else:
                    pred_rest = max(pred_rest, pv)
        extra = 0.0
        for metrics in ev.per_cond.values():
            if metrics:
                extra = max(extra, shaping_extra(self.task.get("specs", []), metrics))
        lam = 0.7 if self.cx.guard else 0.0
        return max(sim, pred_active, lam * pred_rest) + 0.25 * extra

    # ------------------------------------------------------------- verification (robust)
    def _try_verify(self, rec):
        """Separation oracle on a candidate that clears its active corners."""
        if self.cfg.pvt == "fullgrid":
            ok = rec["ev"] is not None and rec["ev"].passed and len(rec["ev"].checks) >= len(PVT)
            if ok:
                self.success_net = rec["net"]
            return ok
        ev = rec["ev"]
        tt = ev.per_cond.get(cond_name(NOMINAL))
        already = {name: all(v[1] for v in chk.values()) for name, chk in ev.checks.items()}
        net = rec["net"]

        def charged(conds):
            if self.ctx.sims_left() < len(conds):
                return None
            return self.ctx.evaluate(net, conds)

        self.verify_rounds += 1
        grid = self.cx.grid
        passed, failing, results = self.cx.verify(charged, tt, already)
        self.ctx.log("corner_exchange_verify", round=self.verify_rounds, passed=passed,
                     simulated=len(results), failing=[cond_name(c) for c in failing],
                     active=[cond_name(c) for c in self.cx.active])
        for name, evc in results.items():
            chk = evc.checks.get(name) if evc is not None else None
            if chk:
                rec.setdefault("vio", {})[name] = float(sum(v[2] for v in chk.values()))
        if passed:
            self.success_net, self.success_space = net, self.space.kind
            return True
        if failing:
            self.cx.promote(failing, tt)
            # Re-score the verified candidate and the incumbent under the enlarged active
            # set; corners simulated during verification count as simulated evidence.
            rec["score"] = self._rescore(rec)
            if self.inc is not None:
                self.inc["score"] = self._rescore(self.inc)
                if rec["score"] < self.inc["score"]:
                    self.inc = rec
            if self.best_robust is not None and rec.get("net") is not None:
                tt_ok = cond_pass(self.task, rec["ev"], NOMINAL)
                rank = (0 if tt_ok else 1, float(rec["score"]))
                if rank < self.best_robust[0] or self.best_robust[1] is rec.get("net"):
                    self.best_robust = (rank, rec["net"])
        return False

    # ------------------------------------------------------------- search
    def _attribution(self, kind):
        """Least-squares slopes of score vs unit coordinates from the search archive (no extra sims)."""
        key = (kind, id(self.space), len(self.space.vars))
        pts = [(u, s) for k, u, s in self.archive if k == key and s < 40 and len(u) == len(self.space.vars)]
        if len(pts) < 6:
            return []
        U = np.array([p[0] for p in pts])
        y = np.array([p[1] for p in pts])
        U1 = np.hstack([U - U.mean(axis=0), np.ones((len(U), 1))])
        coef, *_ = np.linalg.lstsq(U1, y, rcond=None)
        names = self.space.names
        items = [(abs(c), n, float(c)) for n, c in zip(names, coef[:-1])]
        items.sort(reverse=True)
        return [{"param": n, "slope": round(c, 4), "direction": "decrease" if c > 0 else "increase"}
                for _, n, c in items[:6]]

    def _search(self, budget, radius=0.2):
        """Trust-region CMA-ES around the incumbent in the current space."""
        import cma
        vars_ = self.space.vars
        if not vars_ or budget <= 0:
            return False
        conds_cost = len(self._conds())
        base = dict(self.inc["params"]) if self.inc else self.space.init()
        u0 = [v.to_unit(float(base.get(v.name, _mid(v)))) for v in vars_]
        lo = [max(0.0, u - radius) for u in u0]
        hi = [min(1.0, u + radius) for u in u0]
        pop = max(6, min(10, 4 + int(3 * math.log(max(2, len(vars_))))))
        es = cma.CMAEvolutionStrategy(u0, max(0.04, radius / 2),
                                       {"bounds": [lo, hi], "seed": int(self.rng.integers(1, 10_000)),
                                        "verbose": -9, "popsize": pop})
        used, found = 0, False
        while not es.stop() and used + conds_cost <= budget and self.ctx.sims_left() >= conds_cost:
            sols = es.ask()
            k = min(len(sols), (budget - used) // max(1, conds_cost), self.ctx.sims_left() // max(1, conds_cost))
            if k < 2:
                break
            ps = [{**base, **{v.name: v.from_unit(float(x)) for v, x in zip(vars_, s)}} for s in sols[:k]]
            recs = self._evaluate_batch(ps)
            used += k * conds_cost
            scores = []
            for s, r in zip(sols[:k], recs):
                scores.append(r["score"])
                self.archive.append(((self.space.kind, id(self.space), len(vars_)), np.array(s), r["score"]))
            self._update_incumbent(recs)
            if k == len(sols):
                es.tell(sols, scores)
            cands = sorted([r for r in recs if self._active_pass(r)], key=lambda r: r["score"])
            for r in cands:
                if not self.robust:
                    self.success_net, self.success_space = r["net"], self.space.kind
                    return True
                if self._try_verify(r):
                    return True
                found = True
                break
            if found:
                # The active set changed; restart the strategy from the incumbent.
                return False
            if k < len(sols):
                break
        return False

    # ------------------------------------------------------------- diagnosis prompt
    def _diagnosis_text(self):
        if self.inc is None or self.inc.get("ev") is None:
            return "(no valid design evaluated yet)"
        ev = self.inc["ev"]
        lines = []
        if self.cfg.use_diag:
            analysis = diagnose.analyze(self.task, ev, self.inc.get("pred"))
            lines.append(diagnose.render_analysis(analysis))
            rt, _ = diagnose.region_table(ev)
            lines.append(rt)
            attr = self._attribution(self.space.kind)
            if attr:
                lines.append("Archive attribution (score slope per unit move; positive -> decrease the variable): "
                             + "; ".join(f"{a['param']} {a['slope']:+.3f} ({a['direction']})" for a in attr))
            if self.inc.get("clipped"):
                lines.append("Clipped template variables: " + "; ".join(self.inc["clipped"][:8]))
        else:
            lines.append(diagnose.spec_table(self.task, ev, None))
        if self.robust:
            lines.append("Active PVT corners: " + ", ".join(cond_name(c) for c in self.cx.active))
            fails = []
            for name, chk in ev.checks.items():
                bad = [k for k, v in chk.items() if not v[1]]
                if bad:
                    fails.append(f"{name}: {', '.join(b.split('>')[0].split('<')[0] for b in bad)}")
            if fails:
                lines.append("Failing active corners: " + " | ".join(fails[:6]))
        lines.append("Incumbent intent params: " + json.dumps({k: round(float(v), 6) for k, v in
                                                               self.inc["params"].items()}))
        return "\n".join(lines)

    def _revise(self, it):
        analysis = None
        if self.inc is not None and self.inc.get("ev") is not None and self.cfg.use_diag:
            analysis = diagnose.analyze(self.task, self.inc["ev"], self.inc.get("pred"))
        cards = render_cards(retrieve_cards(self.task, analysis)) if self.cfg.use_knowledge else "(none)"
        if self.space.kind == "intent":
            prompt = LIFT_ITERATE.format(it=it, calls_left=self.ctx.calls_left(), sims_left=self.ctx.sims_left(),
                                         nl_spec=self.task["nl_spec"], program=self.program,
                                         diagnosis=self._diagnosis_text(), cards=cards,
                                         history="\n".join(self.history[-6:]) or "(first revision)",
                                         robust_note=ROBUST_NOTE if self.robust else "")
            text = self._ask(prompt, SYSTEM_LIFT, f"revise{it}")
            act = llm.extract_json(text) or {}
            new_prog = llm.extract_block(text, "python")
            action = str(act.get("action", "edit" if new_prog else "refine")).lower()
            if action == "edit" and new_prog:
                params, err = _probe_program(new_prog, self.raw_vars, self.tb)
                if params is not None:
                    old = (self.program, self.space, self.inc)
                    self.program = new_prog
                    self.space = IntentSpace(new_prog, params, self.raw_vars, self.tb)
                    recs = self._evaluate_batch([self.space.init()])
                    self.inc = None
                    self._update_incumbent(recs)
                    if self._maybe_success(recs):
                        self.ctx.log("revise", it=it, action="edit", accepted=True)
                        return True
                    # Structural-step acceptance: give the new program a short global trial and keep it
                    # only if it beats the old incumbent; otherwise restore the old program and incumbent.
                    trial = min(8 * len(self._conds()), max(0, self.ctx.sims_left() // 4))
                    done = self._tpe_search(trial) if trial >= 4 * len(self._conds()) else False
                    if done:
                        self.ctx.log("revise", it=it, action="edit", accepted=True)
                        return True
                    new_score = self.inc["score"] if self.inc else float("inf")
                    old_score = old[2]["score"] if old[2] else float("inf")
                    if old[2] is not None and new_score >= old_score:
                        self.program, self.space, self.inc = old
                        self.history.append(f"rev {it}: edit trial {new_score:.3f} >= {old_score:.3f}; reverted")
                        self.ctx.log("revise", it=it, action="edit", accepted=False, trial_score=round(new_score, 5),
                                     old_score=round(old_score, 5))
                        return False
                    self.history.append(f"rev {it}: edit accepted ({new_score:.3f} vs {old_score:.3f})")
                    self.ctx.log("revise", it=it, action="edit", accepted=True, trial_score=round(new_score, 5),
                                 old_score=round(old_score, 5))
                    return False
                self.history.append(f"rev {it}: edit rejected ({str(err)[:80]})")
                self.ctx.log("revise", it=it, action="edit", accepted=False, error=str(err)[:160])
                return False
            # refine: update bounds / params
            bounds = act.get("bounds") if isinstance(act.get("bounds"), dict) else {}
            init = act.get("params") if isinstance(act.get("params"), dict) else {}
            changed = False
            for k, b in bounds.items():
                if k in self.space.params_spec:
                    try:
                        lo, hi = float(b[0]), float(b[1])
                    except Exception:
                        continue
                    if hi > lo:
                        i0 = self.space.params_spec[k][0]
                        self.space.params_spec[k] = (min(max(i0, lo), hi), lo, hi)
                        changed = True
            if changed:
                self.space = IntentSpace(self.program, self.space.params_spec, self.raw_vars, self.tb)
            if init:
                base = dict(self.inc["params"]) if self.inc else self.space.init()
                for k, v in init.items():
                    if k in self.space.params_spec and isinstance(v, (int, float)):
                        _, lo, hi = self.space.params_spec[k]
                        base[k] = min(max(float(v), lo), hi)
                recs = self._evaluate_batch([base])
                self._update_incumbent(recs)
                if self._maybe_success(recs):
                    return True
            self.history.append(f"rev {it}: refine (bounds {len(bounds)}, params {len(init)})")
            self.ctx.log("revise", it=it, action="refine", bounds=len(bounds), params=len(init))
            return False
        # raw-space revision: LLM proposes a new raw point from the diagnosis
        prompt = (f"Specification: {self.task['nl_spec']}\nVariables: {self._bounds_text()}\n"
                  f"Incumbent diagnosis:\n{self._diagnosis_text()}\nKnowledge cards:\n{cards}\n"
                  "Return JSON only with an improved params object.")
        text = self._ask(prompt, SYSTEM_RAW, f"raw_revise{it}")
        data = llm.extract_json(text) or {}
        params = data.get("params", data) if isinstance(data, dict) else {}
        x, _ = _clip_raw(params if isinstance(params, dict) else {}, self.raw_vars)
        recs = self._evaluate_batch([x])
        self._update_incumbent(recs)
        self.history.append(f"rev {it}: raw proposal score {recs[0]['score']:.3f}")
        return self._maybe_success(recs)

    def _maybe_success(self, recs):
        for r in sorted([r for r in recs if self._active_pass(r)], key=lambda r: r["score"]):
            if not self.robust:
                self.success_net, self.success_space = r["net"], self.space.kind
                return True
            if self._try_verify(r):
                return True
            break
        return False

    def _tpe_search(self, budget):
        """Global Bayesian search (TPE) over the whole box of the current space.

        The incumbent is enqueued first; the study is local to this tranche, so a
        changed active set or a new program never mixes stale objective values.
        """
        import optuna
        optuna.logging.set_verbosity(optuna.logging.WARNING)
        vars_ = self.space.vars
        cost = len(self._conds())
        n = min(budget // max(1, cost), self.ctx.sims_left() // max(1, cost))
        if not vars_ or n < 4:
            return False
        study = optuna.create_study(direction="minimize", sampler=optuna.samplers.TPESampler(
            seed=int(self.rng.integers(1, 10_000)), n_startup_trials=min(8, max(3, n // 4)), multivariate=True))
        base = dict(self.inc["params"]) if self.inc else self.space.init()
        study.enqueue_trial({v.name: min(v.hi, max(v.lo, float(base.get(v.name, _mid(v))))) for v in vars_})
        key = (self.space.kind, id(self.space), len(vars_))
        done, k = False, 0
        while k < n and self.ctx.sims_left() >= cost and not done:
            m = min(4, n - k)
            trials = [study.ask() for _ in range(m)]
            ps = [{**base, **{v.name: t.suggest_float(v.name, v.lo, v.hi, log=v.log) for v in vars_}} for t in trials]
            recs = self._evaluate_batch(ps)
            k += m
            for t, p, r in zip(trials, ps, recs):
                study.tell(t, r["score"])
                self.archive.append((key, np.array([v.to_unit(float(p[v.name])) for v in vars_]), r["score"]))
            self._update_incumbent(recs)
            cands = sorted([r for r in recs if self._active_pass(r)], key=lambda r: r["score"])
            for r in cands:
                if not self.robust:
                    self.success_net, self.success_space = r["net"], self.space.kind
                    return True
                if self._try_verify(r):
                    return True
                return False          # active set changed: end this study
        self.ctx.log("tpe_search", space=self.space.kind, trials=k,
                     best=round(self.inc["score"], 5) if self.inc else None)
        return False

    def _global_probe(self, budget):
        """Latin-hypercube probe of the whole box of the current space (far from feasibility)."""
        vars_ = self.space.vars
        cost = len(self._conds())
        n = min(16, budget // max(1, cost), self.ctx.sims_left() // max(1, cost))
        if not vars_ or n < 2:
            return False
        d = len(vars_)
        cols = [self.rng.permutation(n) for _ in range(d)]
        base = dict(self.inc["params"]) if self.inc else self.space.init()
        ps = []
        for i in range(n):
            p = dict(base)
            for j, v in enumerate(vars_):
                p[v.name] = v.from_unit(float((cols[j][i] + self.rng.random()) / n))
            ps.append(p)
        recs = self._evaluate_batch(ps)
        key = (self.space.kind, id(self.space), len(vars_))
        for p, r in zip(ps, recs):
            self.archive.append((key, np.array([v.to_unit(float(p[v.name])) for v in vars_]), r["score"]))
        self._update_incumbent(recs)
        self.ctx.log("global_probe", space=self.space.kind, n=n,
                     best=round(min(r["score"] for r in recs), 5))
        return self._maybe_success(recs)

    def _local_probe(self, budget):
        """LLM-free fallback search when trust-region refinement is ablated: Gaussian probes."""
        vars_ = self.space.vars
        if not vars_:
            return False
        cost = len(self._conds())
        n = max(0, min(budget, self.ctx.sims_left()) // max(1, cost))
        base = dict(self.inc["params"]) if self.inc else self.space.init()
        ps = []
        for _ in range(min(n, 8)):
            p = dict(base)
            for v in vars_:
                u = v.to_unit(float(base.get(v.name, _mid(v)))) + float(self.rng.normal(0, 0.08))
                p[v.name] = v.from_unit(u)
            ps.append(p)
        if not ps:
            return False
        recs = self._evaluate_batch(ps)
        self._update_incumbent(recs)
        return self._maybe_success(recs)

    # ------------------------------------------------------------- main
    def run(self):
        ctx = self.ctx
        if self.cfg.use_intent:
            program, params = self._plan_intent()
            if program is not None:
                self.program = program
                self.space = IntentSpace(program, params, self.raw_vars, self.tb)
        if self.space.kind == "raw":
            x0 = self._plan_raw()
            recs = self._evaluate_batch([x0])
        else:
            recs = self._evaluate_batch([self.space.init()])
        self._update_incumbent(recs)
        ctx.log("spectra_fixed_plan", space=self.space.kind, dims=len(self.space.vars),
                raw_dims=len(self.raw_vars), score=(self.inc or {}).get("score"))
        done = self._maybe_success(recs)
        it, no_imp, radius, polished = 0, 0, 0.32, False
        far_stall = self.inc is not None and self.inc["score"] >= 1.5
        first_tranche = True
        total = ctx.budget.sims
        max_revisions = max(0, ctx.budget.llm_calls - 2)
        while not done and ctx.sims_left() >= len(self._conds()):
            before = self.inc["score"] if self.inc else float("inf")
            verify_before = self.verify_rounds
            cost = len(self._conds())
            # Short search tranches give the LLM several decision points inside the budget.
            chunk = max(8 * cost, min((48 if self.robust else 60) * cost if self.robust else 60,
                                      ctx.sims_left() // 2 + 1))
            if self.cfg.use_refine:
                if far_stall or (first_tranche and self.cfg.global_search == "tpe"):
                    if self.cfg.global_search == "tpe":
                        done = self._tpe_search(min(chunk, ctx.sims_left()))
                    else:
                        done = self._global_probe(min(chunk, ctx.sims_left()))
                    far_stall = False
                elif not done:
                    done = self._search(min(chunk, ctx.sims_left()), radius=radius)
                first_tranche = False
            else:
                done = self._local_probe(min(chunk, ctx.sims_left()))
            if done:
                break
            after = self.inc["score"] if self.inc else float("inf")
            improved = after < before * 0.9 - 1e-9 or self.verify_rounds > verify_before
            if after >= 1.0:
                radius = 0.5          # far from feasibility: search the whole box of the current space
                far_stall = not improved
            else:
                radius = min(0.4, radius * 1.25) if improved else max(0.08, radius * 0.7)
            no_imp = 0 if improved else no_imp + 1
            self.history.append(f"search r={radius:.2f}: score {before:.3f} -> {after:.3f}")
            ctx.log("search_chunk", space=self.space.kind, before=round(before, 5), after=round(after, 5),
                    radius=round(radius, 3), active=len(self._conds()), sims_left=ctx.sims_left())
            if (self.cfg.raw_polish and not polished and self.space.kind == "intent" and self.inc is not None
                    and (no_imp >= 2 or ctx.sims_left() < 0.25 * total)):
                # Intent search has stalled: spend the last tranche in the raw box around the
                # lifted incumbent so local asymmetric corrections remain reachable.
                self.space = RawSpace(self.raw_vars)
                self.inc = dict(self.inc, params=dict(self.inc["x"]))
                polished, radius = True, (0.5 if self.inc["score"] >= 1.0 else 0.12)
                far_stall = self.inc["score"] >= 1.0
                ctx.log("raw_polish", sims_left=ctx.sims_left())
            if ctx.calls_left() > 0 and it < max_revisions and ctx.sims_left() >= 2 * cost:
                # Hierarchical repair: after every tranche the LLM reads the diagnosis and either keeps
                # the program (refine, optionally moving bounds) or rewrites the lifting program (edit).
                it += 1
                done = self._revise(it)
                continue
            if ctx.sims_left() < 2 * len(self._conds()):
                break
        return self._finish()

    def _finish(self):
        ctx = self.ctx
        if self.success_net is not None:
            ctx.best = {"score": 0.0, "netlist": self.success_net, "passed": True}
            net = self.success_net
            status = "success"
        else:
            if self.robust:
                net = self.best_robust[1] if self.best_robust else (self.inc or {}).get("net")
            else:
                net = ctx.best.get("netlist") or (self.inc or {}).get("net")
            status = "budget_exhausted"
        return {"status": status, "final_netlist": net, "program": self.program,
                "space": self.space.kind, "intent_dims": len(self.space.vars) if self.space.kind == "intent" else None,
                "raw_dims": len(self.raw_vars), "verify_rounds": self.verify_rounds,
                "final_space": self.success_space, "polished": any(e.get("kind") == "raw_polish" for e in ctx.events),
                "active_corners": [cond_name(c) for c in self.cx.active] if self.cx else None,
                **ctx.summary(), "events": ctx.events}


def run_spectra_fixed(task, model="claude-sonnet-5-5", seed=0, budget=None, cfg=None, method="spectra"):
    return FixedSpectra(task, model=model, seed=seed, budget=budget, cfg=cfg, method=method).run()
