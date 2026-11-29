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

Every simulation is charged to ``Ctx.evaluate``; budgets below are in condition units.
"""
from __future__ import annotations

import inspect
import json
import math

import numpy as np

from ..agent import diagnose, llm
from ..agent.common import Budget, Ctx, task_texts
from ..agent.knowledge import render_cards, retrieve_cards
from ..agent.prompts import ROBUST_NOTE
from ..bench.templates import T
from ..opt.pvt import CornerExchange, cond_pass
from ..opt.sizing import Var
from ..sim.evaluate import NOMINAL, PVT, cond_name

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
        except (TypeError, ValueError):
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
    """Ask for ``n`` parameter points; returns a list of clipped dicts (possibly shorter on bad output)."""
    fmt = ('{"params": {"W1": 4.0, ...}}' if n == 1 else
           '{"points": [{"W1": 4.0, ...}, ...]}  (exactly %d points)' % n)
    prompt = (f"Role: {role}.\n\n{circuit_context(task)}\n\n" + (f"{extra}\n\n" if extra else "")
              + f"Return JSON only in the form {fmt}.")
    try:
        text = ctx.ask(prompt, SYSTEM, role)
    except llm.LLMError as exc:
        ctx.log("llm_failure_fallback", role=role, error=str(exc)[:200])
        return []
    data = llm.extract_json(text) or {}
    pts = []
    if isinstance(data, dict):
        if isinstance(data.get("points"), list):
            pts = [p for p in data["points"] if isinstance(p, dict)]
        elif isinstance(data.get("params"), dict):
            pts = [data["params"]]
        elif all(isinstance(v, (int, float)) for v in data.values()) and data:
            pts = [data]
    return [clip(p, vars_) for p in pts[:max(1, n)]]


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
    data = llm.extract_json(text) or {}
    out = {}
    for v in vars_:
        b = (data.get("bounds") or {}).get(v.name) if isinstance(data, dict) else None
        try:
            lo, hi = float(b[0]), float(b[1])
        except Exception:
            continue
        lo, hi = max(v.lo, min(lo, hi)), min(v.hi, max(lo, hi))
        if hi > lo:
            out[v.name] = (lo, hi)
    p = data.get("params") if isinstance(data, dict) else None
    return out, (clip(p, vars_) if isinstance(p, dict) else None)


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
        self.rng = np.random.default_rng(seed + 4242)
        self.success_net = None
        self.history = []         # (x, score, ev, net)
        self.known_vio = {}       # net -> worst violation seen in a failed verification

    # -- evaluation
    def conds(self):
        return list(self.cx.active) if self.robust else [NOMINAL]

    def cost(self):
        return len(self.conds())

    def left(self):
        return self.ctx.sims_left()

    def evaluate(self, x):
        """Simulate one point on the active set; returns (score, ev, net).  Charges the budget."""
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
        self.history.append((x, score, ev, net))
        if ev.status == "ok" and ev.passed:
            self._accept(x, net, ev)
        return score, ev, net

    def best_net(self):
        """Verified pass first, then TT pass, then the larger of search and known grid violation."""
        best, rank_best = None, None
        for x, score, ev, net in self.history:
            if ev is None or ev.status != "ok" or net is None:
                continue
            tt_ok = cond_pass(self.task, ev, NOMINAL) if self.robust else bool(ev.passed)
            rank = (1, 0 if tt_ok else 1, max(float(score), self.known_vio.get(net, 0.0)))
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
    def feedback(self, k=5):
        if not self.history:
            return "(no simulations yet)"
        top = sorted(self.history, key=lambda h: h[1])[:k]
        lines = [f"Best {len(top)} simulated points so far (lower violation is better; 0 means all active "
                 f"conditions pass):"]
        for x, sc, ev, _ in top:
            short = {n: float(f"{v:.4g}") for n, v in x.items()}
            lines.append(f"- violation {sc:.4f}: {json.dumps(short)}")
        x, sc, ev, _ = top[0]
        if ev is not None and ev.status == "ok":
            worst = max(ev.checks, key=lambda c: sum(v[2] for v in ev.checks[c].values()))
            lines.append("Spec table of the best point:\n" + diagnose.spec_table(self.task, ev, None, cond=worst))
        if self.robust:
            lines.append("Active PVT conditions: " + ", ".join(cond_name(c) for c in self.cx.active))
        return "\n".join(lines)


# ---------------------------------------------------------------------------------------------- optimizers
def units(row, x):
    return np.array([v.to_unit(float(x.get(v.name, mid(v)))) for v in row.vars])


def from_units(row, u, vars_=None):
    vars_ = vars_ or row.vars
    return {v.name: v.from_unit(float(ui)) for v, ui in zip(vars_, u)}


def tpe(row, budget, seed, starts=(), vars_=None, tag="tpe"):
    """Optuna TPE over ``vars_`` (default: all raw variables); budget in condition units."""
    import optuna
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    vars_ = vars_ or row.vars
    names = {v.name for v in vars_}
    base = dict(starts[0]) if starts else {v.name: mid(v) for v in row.vars}
    study = optuna.create_study(direction="minimize", sampler=optuna.samplers.TPESampler(
        seed=seed, n_startup_trials=8, multivariate=True))
    for s in starts:
        study.enqueue_trial({v.name: min(v.hi, max(v.lo, float(s.get(v.name, mid(v))))) for v in vars_})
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


def cmaes(row, budget, seed, x0, sigma=0.25, vars_=None, tag="cmaes"):
    import cma
    vars_ = vars_ or row.vars
    base = dict(x0)
    u0 = [v.to_unit(float(base.get(v.name, mid(v)))) for v in vars_]
    es = cma.CMAEvolutionStrategy(u0, sigma, {"bounds": [0, 1], "seed": seed, "verbose": -9})
    start = row.ctx.sims
    while not row.done and not es.stop() and row.ctx.sims - start + row.cost() <= budget and row.left() >= row.cost():
        sols = es.ask()
        scores = []
        for s in sols:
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
    """LLM-only feedback loop (AnalogCoder): propose, simulate, read feedback, revise; all 12 calls."""
    row = Row(task, model, seed, budget, "analogcoder")
    pts = ask_points(row.ctx, task, row.vars, "feedback-driven sizing designer")
    x = pts[0] if pts else {v.name: mid(v) for v in row.vars}
    while not row.done and row.left() >= row.cost():
        row.evaluate(x)
        if row.done or row.ctx.calls_left() <= 0:
            break
        pts = ask_points(row.ctx, task, row.vars, "sizing revision from simulation feedback",
                         "Simulation feedback:\n" + row.feedback())
        if not pts:
            break
        x = pts[0]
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
    """Analyst plan, then TPE with an LLM critic that adapts the sampling region and injects points (AnaFlow)."""
    row = Row(task, model, seed, budget, "anaflow")
    plan = ask_points(row.ctx, task, row.vars, "multi-agent circuit and specification analyst")
    starts = plan or [{v.name: mid(v) for v in row.vars}]
    rounds = 0
    vars_ = row.vars
    while not row.done and row.left() >= row.cost():
        rounds += 1
        tpe(row, min(row.left(), 36 * row.cost()), seed + 31 * rounds, starts=starts, vars_=vars_,
            tag="anaflow_adaptive_tpe")
        if row.done or row.ctx.calls_left() <= 0:
            continue
        bounds, center = ask_bounds(row.ctx, task, row.vars, "critic and adaptive-sampling advisor",
                                    "Optimization history:\n" + row.feedback())
        if bounds:
            vars_ = [Var(v.name, *bounds.get(v.name, (v.lo, v.hi)), v.log, v.integer) for v in row.vars]
        best_x = sorted(row.history, key=lambda h: h[1])[0][0] if row.history else starts[0]
        starts = [center or best_x, best_x]
    return row.finish()


def run_artisan_style(task, model="claude-sonnet-5-5", seed=0, budget=None):
    """Domain-plan initialization, CMA-ES parameter tuning, LLM re-planning when tuning stalls (Artisan)."""
    row = Row(task, model, seed, budget, "artisan")
    plan = ask_points(row.ctx, task, row.vars, "domain-specific sizing plan and parameter tuning")
    x0 = plan[0] if plan else {v.name: mid(v) for v in row.vars}
    k = 0
    while not row.done and row.left() >= row.cost():
        k += 1
        cmaes(row, min(row.left(), 60 * row.cost()), seed + 41 * k, x0, sigma=0.2, tag="artisan_cmaes")
        if row.done:
            break
        best_x = sorted(row.history, key=lambda h: h[1])[0][0] if row.history else x0
        if row.ctx.calls_left() > 0:
            pts = ask_points(row.ctx, task, row.vars, "re-plan after parameter tuning stalled",
                             "Tuning history:\n" + row.feedback())
            x0 = pts[0] if pts else best_x
        else:
            x0 = best_x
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
        starts = [s for s in [x0] if s] + ([sorted(row.history, key=lambda h: h[1])[0][0]] if row.history else [])
        tpe(row, share, seed + 11 * outer, starts=starts, vars_=vars_, tag="autosizer_inner")
        if row.done or row.ctx.calls_left() <= 0:
            continue
        hits = []
        if row.history:
            bx = sorted(row.history, key=lambda h: h[1])[0][0]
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
        S = np.array([h[1] for h in row.history])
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
    """Risk-sensitive initialization, then global/local Gaussian search around the incumbent (GLOVA)."""
    row = Row(task, model, seed, budget, "glova")
    pts = ask_points(row.ctx, task, row.vars, "risk-sensitive, variation-aware initialization")
    inc = pts[0] if pts else {v.name: mid(v) for v in row.vars}
    inc_score, _, _ = row.evaluate(inc)
    rng = np.random.default_rng(seed + 51)
    sigma, stall = 0.25, 0
    while not row.done and row.left() >= row.cost():
        u = units(row, inc) + rng.normal(0, sigma, len(row.vars))
        x = from_units(row, np.clip(u, 0, 1))
        sc, _, _ = row.evaluate(x)
        if sc < inc_score:
            inc, inc_score, stall = x, sc, 0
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
                best = sorted(row.history, key=lambda h: h[1])[0][0] if row.history else x0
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
