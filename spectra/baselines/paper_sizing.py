"""Paper-backed fixed-topology sizing adapters.

These runners are clean-room, paper-aligned reimplementations. They share the
same frozen topology, variable bounds, simulator, task text and budget.
"""
from __future__ import annotations

import json
import math
import os

import numpy as np

from ..agent.common import Budget, Ctx
from ..agent import diagnose
from ..agent.knowledge import render_cards, retrieve_cards
from ..agent import llm
from ..bench.templates import T
from ..opt.sizing import Var
from ..sim.evaluate import NOMINAL


def _pvt_popsize():
    """Return the bounded CMA-ES population used by robust sizing.

    The benchmark default remains the preregistered four-point population.
    The environment override is reserved for smoke tests and preregistered
    ablations so an exploratory population cannot silently change the primary
    evidence.
    """
    try:
        return max(3, min(8, int(os.environ.get("SPECTRA_PVT_POPSIZE", "4"))))
    except (TypeError, ValueError):
        return 4

PAPER_META = {
    "spectra": {"paper": "SPECTRA (ours)", "venue": "this work", "repo": "local framework"},
    "analogcoder": {"paper": "AnalogCoder", "venue": "AAAI-25", "repo": "https://github.com/laiyao1/AnalogCoder"},
    "ado_llm": {"paper": "ADO-LLM", "venue": "ICCAD-24", "repo": "paper-only-clean-room"},
    "anaflow": {"paper": "AnaFlow", "venue": "ICCAD-25", "repo": "paper-only-clean-room"},
    "artisan": {"paper": "Artisan", "venue": "DAC-24", "repo": "paper-only-clean-room"},
    "autosizer": {"paper": "AutoSizer", "venue": "ICML-26", "repo": "https://github.com/yuxi120407/AutoSizer"},
    "atlas": {"paper": "ATLAS", "venue": "ICCAD-26", "repo": "https://github.com/youngmin0oh/atlas"},
    "glova": {"paper": "GLOVA", "venue": "DAC-25", "repo": "paper-only-clean-room"},
}

SYSTEM = """You reproduce a published analog transistor sizing framework on a frozen topology.
Choose numeric values for the listed variables only. Do not add devices or change net names.
Return JSON with a params object whose values lie within the supplied bounds."""

SYSTEM_SPECTRA_FIXED = """You are the SPECTRA fixed-topology sizing agent.
The circuit topology and simulator interface are frozen by the benchmark. You may choose only
the numeric sizing variables listed in the task. Use the family knowledge, structured diagnosis,
and observed simulator measurements to propose a physically coherent design. Return JSON only
with a params object. Every value must lie within the supplied bounds."""


def _vars(task):
    return [Var(v["name"], float(v["lo"]), float(v["hi"]), bool(v.get("log", True)), bool(v.get("integer", False)))
            for v in task["sizing"]["variables"]]


def _template(task):
    return T[task["sizing"]["template"]]["build"]


def _midpoint(vars_):
    return {v.name: math.sqrt(v.lo * v.hi) if v.log else (v.lo + v.hi) / 2 for v in vars_}


def _clip(x, vars_):
    out = {}
    for v in vars_:
        fallback = _midpoint([v])[v.name]
        try:
            value = float(x.get(v.name, fallback))
        except (TypeError, ValueError):
            value = fallback
        value = min(v.hi, max(v.lo, value))
        out[v.name] = int(round(value)) if v.integer else value
    return out


def _ask_params(ctx, task, vars_, role, context="", system=SYSTEM):
    bounds = ", ".join(f"{v.name}=[{v.lo:g},{v.hi:g}]" for v in vars_)
    prompt = f"Role: {role}.\nSpecification: {task['nl_spec']}\nVariables: {bounds}\n"
    if context:
        prompt += f"Context:\n{context}\n"
    prompt += "Return JSON only, for example {\"params\": {\"W1\": 4.0}}."
    text = ctx.ask(prompt, system, role)
    data = llm.extract_json(text) or {}
    params = data.get("params", data) if isinstance(data, dict) else {}
    return _clip(params if isinstance(params, dict) else {}, vars_)


def _safe_ask_params(ctx, task, vars_, role, context="", system=SYSTEM):
    """Keep a transient gateway failure inside the fixed-budget run.

    The strict row records the failed attempt and falls back to the deterministic
    midpoint so the SPECTRA refinement stage can still consume the remaining
    simulator budget. This preserves a completed, auditable row instead of
    converting an infrastructure timeout into a missing task.
    """
    try:
        return _ask_params(ctx, task, vars_, role, context, system), False
    except llm.LLMError as exc:
        ctx.calls += 1
        ctx.log("llm_failure_fallback", error=str(exc)[:240], role=role)
        return _midpoint(vars_), True


def run_spectra(task, model="claude-sonnet-5-5", seed=0, budget=None):
    """Run SPECTRA's diagnosis/knowledge/refinement loop on the frozen topology.

    This adapter keeps the strict track's fixed-topology contract. SPECTRA controls the
    intent proposal, structured failure diagnosis, knowledge-card retrieval and bounded
    refinement, while the public template supplies the immutable netlist topology.
    """
    ctx = Ctx(task=task, model=model, seed=seed, method="spectra")
    ctx.budget = budget or Budget()
    vars_, build = _vars(task), _template(task)
    initial_cards = retrieve_cards(task, None)
    initial_context = "Family knowledge cards:\n" + render_cards(initial_cards)
    x, llm_failed = _safe_ask_params(ctx, task, vars_, "SPECTRA intent planner",
                                     initial_context, SYSTEM_SPECTRA_FIXED)
    refinement_done = False
    robust = bool(task.get("robust"))
    pvt_strategy = os.environ.get("SPECTRA_PVT_STRATEGY", "fullgrid")
    if robust and pvt_strategy == "staged":
        return _run_spectra_staged(task, model, seed, ctx, vars_, build, x, llm_failed)
    if robust and pvt_strategy == "racing":
        return _run_spectra_racing(task, model, seed, ctx, vars_, build, x, llm_failed)
    if robust and pvt_strategy == "hybrid":
        return _run_spectra_hybrid(task, model, seed, ctx, vars_, build, x, llm_failed)
    # Robust tasks use the same 300 condition-evaluation budget as every other
    # strict row, but spend it on the actual 45-corner objective.  The old path
    # stopped as soon as TT passed, which made a nominally good design consume
    # three search corners and then fail the independent PVT verifier.  Keeping
    # the full-grid score in-loop gives the diagnosis and violation objective the
    # information that the final verifier uses.
    robust_conds = None
    if robust:
        from ..sim.evaluate import PVT
        robust_conds = PVT
    ev, net, score = _evaluate(ctx, build, x, conds=robust_conds)
    if robust:
        _update_robust_best(ctx, ev, net, score)
    ctx.log("spectra_plan", score=score, passed=bool(ev and ev.passed), topology="frozen")
    if ev is not None and ev.passed:
        if robust:
            _update_robust_best(ctx, ev, net, score)
            return _finish(ctx, ctx.best.get("netlist"))
        else:
            ctx.best = {"score": score, "netlist": net, "passed": True}
        return _finish(ctx, net)

    # Keep the same 12-call cap. Each revision receives a structured diagnosis and
    # versioned family cards, then the remaining simulation budget is used by the
    # active-set trust-region refinement implemented by the SPECTRA adapter.
    while not llm_failed and ctx.calls_left() > 1 and ctx.sims_left() > 0:
        analysis = diagnose.analyze(task, ev) if ev is not None and ev.status == "ok" else None
        cards = retrieve_cards(task, analysis) if analysis else []
        context = ""
        if analysis:
            context += "Structured diagnosis:\n" + diagnose.render_analysis(analysis)
        if cards:
            context += "\nKnowledge cards:\n" + render_cards(cards)
        context += "\nCurrent parameters:\n" + json.dumps(x, sort_keys=True)
        x, llm_failed = _safe_ask_params(ctx, task, vars_, "SPECTRA diagnosis-guided revision", context,
                                         SYSTEM_SPECTRA_FIXED)
        # Full-grid evaluations are charged in 45-unit blocks.  If the tail of
        # the budget cannot fit a full block, use the fixed three-corner search
        # set while retaining the best full-grid candidate found so far.
        eval_conds = robust_conds if (robust_conds is not None and ctx.sims_left() >= len(robust_conds)) else None
        ev, net, score = _evaluate(ctx, build, x, conds=eval_conds)
        if robust and eval_conds is robust_conds:
            _update_robust_best(ctx, ev, net, score)
        ctx.log("spectra_revision", score=score, passed=bool(ev and ev.passed),
                diagnosis=analysis.get("schema") if analysis else None,
                cards=[c.get("id") for c in cards])
        if ev is not None and ev.passed and (not robust or eval_conds is robust_conds):
            if robust:
                _update_robust_best(ctx, ev, net, score)
                return _finish(ctx, ctx.best.get("netlist"))
            else:
                ctx.best = {"score": score, "netlist": net, "passed": True}
            return _finish(ctx, net)
        # Reserve a bounded refinement tranche after enough evidence has accumulated.
        # For robust tasks the refinement is charged against the full PVT grid so
        # that a local move cannot improve only the three search corners.
        if robust and ctx.calls >= 2 and ctx.sims_left() >= 4 * len(robust_conds):
            popsize = _pvt_popsize()
            refine_budget = min(popsize * len(robust_conds), ctx.sims_left())
            refined = _cmaes(ctx, build, vars_, seed + 71, x0=x, budget=refine_budget,
                             tag="spectra_pvt_fullgrid_refine", conds=robust_conds,
                             popsize=popsize)
            refinement_done = True
            if refined:
                net = refined
                ctx.log("spectra_refine_trace", budget=refine_budget,
                         returned_best=True, objective="full_pvt_worst_violation",
                         popsize=popsize)
            break
        if not robust and ctx.calls >= 1 and ctx.sims_left() >= 24:
            refine_budget = min(240, ctx.sims_left())
            refined = _cmaes(ctx, build, vars_, seed + 71, x0=x, budget=refine_budget,
                             tag="spectra_active_set_refine")
            refinement_done = True
            if refined:
                net = refined
                ctx.log("spectra_refine_trace", budget=refine_budget,
                         returned_best=True)
                ctx.best = {"score": score, "netlist": net, "passed": False}
            break
    if llm_failed and not refinement_done and ctx.sims_left() >= 24:
        refine_budget = min(240, ctx.sims_left())
        refined = _cmaes(ctx, build, vars_, seed + 71, x0=x, budget=refine_budget,
                         tag="spectra_fallback_refine")
        if refined:
            net = refined
            ctx.log("spectra_refine_trace", budget=refine_budget, returned_best=True,
                    fallback=True)
    # A robust tail evaluation may use only the three search corners after the
    # 45-corner blocks no longer fit.  Never let that tail replace the best
    # full-grid candidate that was actually scored against the verifier.
    final_net = ctx.best.get("netlist") if robust else (net or ctx.best.get("netlist"))
    return _finish(ctx, final_net)


def _run_spectra_staged(task, model, seed, ctx, vars_, build, x, llm_failed):
    """Optional staged robust strategy for sensitivity analysis.

    It keeps an incumbent that passes TT plus two representative corners while
    reserving the remaining budget for full-grid local refinement.  The default
    strict row remains the full-grid strategy above.  This path is deliberately
    selected by an environment flag so it cannot silently replace the primary
    evidence.
    """
    from ..sim.evaluate import PVT
    search_conds = [NOMINAL, {"corner": "ss", "temp": 125, "vdd": 1.8},
                    {"corner": "ff", "temp": -40, "vdd": 1.8}]
    ev, net, score = _evaluate(ctx, build, x, conds=search_conds)
    staged_best = {"score": score, "netlist": net, "params": dict(x), "passed": bool(ev and ev.passed)}
    staged_rank = (0 if staged_best["passed"] else 1, score)
    ctx.log("spectra_staged_plan", score=score, passed=staged_best["passed"], search_corners=3)
    revisions = 0
    while not llm_failed and ctx.calls_left() > 1 and revisions < 2 and ctx.sims_left() >= len(search_conds):
        analysis = diagnose.analyze(task, ev) if ev is not None and ev.status == "ok" else None
        cards = retrieve_cards(task, analysis) if analysis else []
        context = ""
        if analysis:
            context += "Structured diagnosis:\n" + diagnose.render_analysis(analysis)
        if cards:
            context += "\nKnowledge cards:\n" + render_cards(cards)
        context += "\nCurrent parameters:\n" + json.dumps(x, sort_keys=True)
        x, llm_failed = _safe_ask_params(ctx, task, vars_, "SPECTRA staged diagnosis revision",
                                         context, SYSTEM_SPECTRA_FIXED)
        ev, net, score = _evaluate(ctx, build, x, conds=search_conds)
        ctx.log("spectra_staged_revision", score=score, passed=bool(ev and ev.passed),
                diagnosis=analysis.get("schema") if analysis else None,
                cards=[c.get("id") for c in cards])
        candidate_rank = (0 if ev is not None and ev.passed else 1, score)
        if ev is not None and ev.status == "ok" and candidate_rank < staged_rank:
            staged_best = {"score": score, "netlist": net, "params": dict(x), "passed": bool(ev.passed)}
            staged_rank = candidate_rank
        revisions += 1
    # One full-grid evaluation anchors the PVT objective, then a small-sigma
    # CMA search stays near the TT-feasible staged incumbent.
    # Preserve a staged TT-feasible incumbent while full-grid candidates are
    # being tested. A full-grid candidate that still fails TT must not replace
    # this incumbent merely because its PVT worst-case score is numerically
    # smaller.
    if staged_best.get("passed") and staged_best.get("netlist"):
        ctx.best = {"score": float("inf"), "netlist": staged_best["netlist"], "passed": False,
                    "robust_rank": (0, float("inf")), "robust_tt_pass": True}
    if ctx.sims_left() >= len(PVT) and staged_best.get("netlist"):
        ev_full, net_full, score_full = _evaluate(ctx, build, staged_best.get("params", _midpoint(vars_)), conds=PVT)
        _update_robust_best(ctx, ev_full, net_full, score_full)
    popsize = _pvt_popsize()
    if ctx.sims_left() >= popsize * len(PVT) and ctx.best.get("netlist"):
        _cmaes(ctx, build, vars_, seed + 197, x0=_params_from_netlist(task, vars_, staged_best),
               budget=popsize * len(PVT), tag="spectra_pvt_staged_refine", conds=PVT,
               popsize=popsize, sigma=0.08)
        ctx.log("spectra_refine_trace", budget=popsize * len(PVT),
                 returned_best=True, objective="full_pvt_worst_violation", popsize=popsize,
                 strategy="staged")
    final_net = ctx.best.get("netlist") or staged_best.get("netlist")
    return _finish(ctx, final_net)


def _run_spectra_racing(task, model, seed, ctx, vars_, build, x, llm_failed):
    """Screen many candidates on three corners, then verify the best on all PVT corners."""
    from ..sim.evaluate import PVT
    search_conds = [NOMINAL, {"corner": "ss", "temp": 125, "vdd": 1.8},
                    {"corner": "ff", "temp": -40, "vdd": 1.8}]
    pool_target = max(8, min(48, int(os.environ.get("SPECTRA_PVT_POOL", "30"))))
    top_k = max(1, min(6, int(os.environ.get("SPECTRA_PVT_TOPK", "4"))))
    screened = []
    ev, net, score = _evaluate(ctx, build, x, conds=search_conds)
    if ev is not None and ev.status == "ok" and net:
        screened.append((score, dict(x), net))
    ctx.log("spectra_racing_plan", score=score, screened=len(screened),
            search_corners=len(search_conds), pool_target=pool_target, top_k=top_k)
    revisions = 0
    while not llm_failed and ctx.calls_left() > 1 and revisions < 2 and ctx.sims_left() >= len(search_conds):
        analysis = diagnose.analyze(task, ev) if ev is not None and ev.status == "ok" else None
        cards = retrieve_cards(task, analysis) if analysis else []
        context = ""
        if analysis:
            context += "Structured diagnosis:\n" + diagnose.render_analysis(analysis)
        if cards:
            context += "\nKnowledge cards:\n" + render_cards(cards)
        context += "\nCurrent parameters:\n" + json.dumps(x, sort_keys=True)
        x, llm_failed = _safe_ask_params(ctx, task, vars_, "SPECTRA racing diagnosis revision",
                                          context, SYSTEM_SPECTRA_FIXED)
        ev, net, score = _evaluate(ctx, build, x, conds=search_conds)
        if ev is not None and ev.status == "ok" and net:
            screened.append((score, dict(x), net))
        ctx.log("spectra_racing_revision", score=score, screened=len(screened),
                diagnosis=analysis.get("schema") if analysis else None,
                cards=[c.get("id") for c in cards])
        revisions += 1
    remaining = max(0, ctx.sims_left() // len(search_conds))
    screened.extend(_screen_cmaes(ctx, build, vars_, seed + 197, x, search_conds,
                                  min(pool_target, remaining)))
    screened.sort(key=lambda item: float(item[0]))
    unique, seen = [], set()
    for item in screened:
        key = tuple(round(float(item[1].get(v.name, 0.0)), 12) for v in vars_)
        if key not in seen:
            seen.add(key)
            unique.append(item)
    candidates = unique[:top_k]
    for screened_score, params, _ in candidates[:ctx.sims_left() // len(PVT)]:
        ev_full, net_full, score_full = _evaluate(ctx, build, params, conds=PVT)
        _update_robust_best(ctx, ev_full, net_full, score_full)
        ctx.log("spectra_racing_fullgrid", score=score_full,
                passed=bool(ev_full and ev_full.passed), screened_score=float(screened_score),
                candidates=len(candidates))
        if ev_full is not None and ev_full.passed:
            return _finish(ctx, ctx.best.get("netlist"))
    if not ctx.best.get("netlist") and screened:
        ctx.best = {"score": float("inf"), "netlist": screened[0][2], "passed": False,
                    "robust_rank": (1, float("inf")), "robust_tt_pass": False}
    return _finish(ctx, ctx.best.get("netlist"))


def _screen_cmaes(ctx, build, vars_, seed, x0, conds, budget):
    """Return screened candidates without mutating the robust incumbent."""
    import cma
    if budget <= 0 or not vars_:
        return []
    u0 = [v.to_unit(float(x0.get(v.name, _midpoint([v])[v.name]))) for v in vars_]
    popsize = max(4, min(8, budget))
    es = cma.CMAEvolutionStrategy(u0, 0.25, {"bounds": [0, 1], "seed": seed,
                                               "verbose": -9, "popsize": popsize})
    out = []
    while len(out) < budget and ctx.sims_left() >= len(conds) and not es.stop():
        solutions = es.ask()
        take = min(len(solutions), budget - len(out), ctx.sims_left() // len(conds))
        if take <= 0:
            break
        scores = []
        for unit in solutions[:take]:
            params = {v.name: v.from_unit(float(u)) for v, u in zip(vars_, unit)}
            ev, net, score = _evaluate(ctx, build, params, conds=conds)
            scores.append(score)
            if ev is not None and ev.status == "ok" and net:
                out.append((score, params, net))
            ctx.log("paper_search", algorithm="spectra_pvt_racing_screen", score=score,
                    passed=bool(ev and ev.passed))
        if len(scores) >= int(getattr(getattr(es, "sp", None), "mu", 3)):
            es.tell(solutions[:len(scores)], scores)
        else:
            break
    return out


def _run_spectra_hybrid(task, model, seed, ctx, vars_, build, x, llm_failed):
    """Use corner search for coverage, then verify several candidates on full PVT.

    The strict default spends most of its 300-unit robust budget on 45-corner
    evaluations.  This opt-in variant reserves three full-grid evaluations for
    final selection and uses the remaining units for a reproducible three-corner
    TPE search.  The verifier-facing incumbent is still selected only through
    ``_update_robust_best`` on the complete PVT grid.
    """
    from ..sim.evaluate import PVT

    corner_mode = os.environ.get("SPECTRA_HYBRID_CORNERS", "nominal")
    if corner_mode == "family":
        corner_mode = "nominal" if task.get("family") in {"opamp", "opamp_app"} else "lowv"
    if corner_mode == "lowv":
        search_conds = [NOMINAL, {"corner": "ss", "temp": -40, "vdd": 1.62},
                        {"corner": "sf", "temp": -40, "vdd": 1.62}]
    elif corner_mode == "dual":
        search_conds = [NOMINAL, {"corner": "ss", "temp": -40, "vdd": 1.62},
                        {"corner": "sf", "temp": -40, "vdd": 1.62},
                        {"corner": "ss", "temp": 125, "vdd": 1.8},
                        {"corner": "ff", "temp": -40, "vdd": 1.8}]
    else:
        search_conds = [NOMINAL, {"corner": "ss", "temp": 125, "vdd": 1.8},
                        {"corner": "ff", "temp": -40, "vdd": 1.8}]
    seed_candidates = []

    def add_seed(ev, net, score, params):
        if ev is not None and ev.status == "ok" and net:
            seed_candidates.append({
                "rank": (0 if ev.passed else 1, float(score)),
                "score": float(score), "netlist": net, "params": dict(params),
                "passed": bool(ev.passed),
            })

    ev, net, score = _evaluate(ctx, build, x, conds=search_conds)
    add_seed(ev, net, score, x)
    ctx.log("spectra_hybrid_plan", score=score, passed=bool(ev and ev.passed), search_corners=3)

    # Spend two calls on diagnosis-guided seeds, matching the staged variant.
    revisions = 0
    while not llm_failed and ctx.calls_left() > 1 and revisions < 2:
        if ctx.sims_left() < len(search_conds):
            break
        analysis = diagnose.analyze(task, ev) if ev is not None and ev.status == "ok" else None
        cards = retrieve_cards(task, analysis) if analysis else []
        context = ""
        if analysis:
            context += "Structured diagnosis:\n" + diagnose.render_analysis(analysis)
        if cards:
            context += "\nKnowledge cards:\n" + render_cards(cards)
        context += "\nCurrent parameters:\n" + json.dumps(x, sort_keys=True)
        x, llm_failed = _safe_ask_params(ctx, task, vars_, "SPECTRA hybrid diagnosis revision",
                                         context, SYSTEM_SPECTRA_FIXED)
        ev, net, score = _evaluate(ctx, build, x, conds=search_conds)
        add_seed(ev, net, score, x)
        ctx.log("spectra_hybrid_revision", score=score, passed=bool(ev and ev.passed),
                diagnosis=analysis.get("schema") if analysis else None,
                cards=[c.get("id") for c in cards])
        revisions += 1

    top_k = max(1, min(5, int(os.environ.get("SPECTRA_HYBRID_TOPK", "3"))))
    # Reserve a fixed tranche for independent full-grid candidate verification.
    # The search budget is rounded down to whole three-corner evaluations.
    reserve = top_k * len(PVT)
    if corner_mode == "skew":
        lowv_conds = [NOMINAL, {"corner": "ss", "temp": -40, "vdd": 1.62},
                      {"corner": "sf", "temp": -40, "vdd": 1.62}]
        remaining = max(0, ctx.sims_left() - reserve)
        lowv_budget = min(12, remaining)
        nominal_budget = 3 * max(0, (remaining - lowv_budget) // 3)
        search_budget = nominal_budget + lowv_budget
        if nominal_budget > 0:
            best_seed = min(seed_candidates, key=lambda c: c["rank"]) if seed_candidates else None
            starts = best_seed["params"] if best_seed else _midpoint(vars_)
            seed_candidates.extend(_corner_tpe_candidates(
                ctx, build, vars_, seed + 313, starts, nominal_budget, search_conds, keep=6))
        if lowv_budget >= len(lowv_conds):
            seed_candidates.extend(_corner_tpe_candidates(
                ctx, build, vars_, seed + 619, starts, lowv_budget, lowv_conds, keep=6))
    elif corner_mode == "union":
        lowv_conds = [NOMINAL, {"corner": "ss", "temp": -40, "vdd": 1.62},
                      {"corner": "sf", "temp": -40, "vdd": 1.62}]
        per_budget = 3 * max(0, (ctx.sims_left() - reserve) // 6)
        search_budget = 2 * per_budget
        if per_budget > 0:
            best_seed = min(seed_candidates, key=lambda c: c["rank"]) if seed_candidates else None
            starts = best_seed["params"] if best_seed else _midpoint(vars_)
            seed_candidates.extend(_corner_tpe_candidates(
                ctx, build, vars_, seed + 313, starts, per_budget, search_conds, keep=6))
            seed_candidates.extend(_corner_tpe_candidates(
                ctx, build, vars_, seed + 619, starts, per_budget, lowv_conds, keep=6))
    else:
        search_budget = len(search_conds) * max(0, (ctx.sims_left() - reserve) // len(search_conds))
        if search_budget > 0:
            best_seed = min(seed_candidates, key=lambda c: c["rank"]) if seed_candidates else None
            starts = best_seed["params"] if best_seed else _midpoint(vars_)
            seed_candidates.extend(_corner_tpe_candidates(
                ctx, build, vars_, seed + 313, starts, search_budget, search_conds, keep=6))
    ctx.log("spectra_hybrid_search", budget=search_budget, candidates=len(seed_candidates),
            reserved_fullgrid=reserve)

    # Deduplicate by normalized parameter values and verify the best three
    # corner candidates against the same full-grid objective as the verifier.
    unique = {}
    for candidate in sorted(seed_candidates, key=lambda c: c["rank"]):
        key = tuple(round(float(candidate["params"].get(v.name, 0.0)), 12) for v in vars_)
        unique.setdefault(key, candidate)
    candidates = list(unique.values())[:top_k]
    for candidate in candidates:
        if ctx.sims_left() < len(PVT):
            break
        ev_full, net_full, score_full = _evaluate(ctx, build, candidate["params"], conds=PVT)
        _update_robust_best(ctx, ev_full, net_full, score_full)
        ctx.log("spectra_hybrid_fullgrid", score=score_full,
                passed=bool(ev_full and ev_full.passed),
                corner_score=candidate["score"])

    final_net = ctx.best.get("netlist")
    if final_net is None and candidates:
        final_net = candidates[0]["netlist"]
    return _finish(ctx, final_net)


def _corner_tpe_candidates(ctx, build, vars_, seed, x0, budget, conds, keep=6):
    """Return top corner-search candidates without early stopping on a proxy pass."""
    import optuna

    optuna.logging.set_verbosity(optuna.logging.WARNING)
    budget = min(int(budget), ctx.sims_left())
    budget -= budget % len(conds)
    if budget <= 0 or not vars_:
        return []
    study = optuna.create_study(direction="minimize", sampler=optuna.samplers.TPESampler(
        seed=seed, n_startup_trials=min(12, max(4, budget // len(conds) // 5)), multivariate=True))
    study.enqueue_trial({v.name: min(v.hi, max(v.lo, x0[v.name])) for v in vars_})
    candidates = []
    while budget >= len(conds) and ctx.sims_left() >= len(conds):
        trial = study.ask()
        x = {v.name: trial.suggest_float(v.name, v.lo, v.hi, log=v.log) for v in vars_}
        ev, net, score = _evaluate(ctx, build, x, conds=conds)
        study.tell(trial, score)
        rank = (0 if ev is not None and ev.passed else 1, float(score))
        if ev is not None and ev.status == "ok" and net:
            candidates.append({"rank": rank, "score": float(score), "netlist": net,
                               "params": dict(x), "passed": bool(ev.passed)})
        ctx.log("paper_search", algorithm="spectra_hybrid_corner_tpe", score=score,
                passed=bool(ev and ev.passed))
        budget -= len(conds)
    candidates.sort(key=lambda c: c["rank"])
    return candidates[:keep]


def _params_from_netlist(task, vars_, staged_best):
    """Return the staged parameter center when it is already represented."""
    # The staged path retains parameters directly via this private field.  Fall
    # back to geometric midpoints for old result records.
    return staged_best.get("params") or _midpoint(vars_)


PRACTITIONER_CORNERS = [NOMINAL, {"corner": "ss", "temp": 125, "vdd": 1.8}, {"corner": "ff", "temp": -40, "vdd": 1.8}]


def _search_conds(ctx):
    """Search corner set of an external row on a robust task (protocol v2, mutable per run)."""
    conds = getattr(ctx, "search_conds", None)
    if conds is None:
        conds = list(PRACTITIONER_CORNERS)
        ctx.search_conds = conds
    return conds


def _evaluate(ctx, build, x, conds=None):
    try:
        net = build(x)
    except Exception:
        return None, None, 60.0
    explicit = conds is not None
    if conds is None:
        conds = [NOMINAL]
        if ctx.task.get("robust"):
            conds = _search_conds(ctx)
    ev = ctx.evaluate(net, list(conds))
    score = ev.score if ev.status == "ok" and math.isfinite(ev.score) else 50.0
    if ctx.task.get("robust") and not explicit and ev.status == "ok":
        _update_robust_best(ctx, ev, net, score)
    return ev, net, score


def _accept(ctx, ev, net):
    """Acceptance test shared by every external row (protocol v2).

    Nominal tasks accept a simulated pass.  On robust tasks a candidate that
    clears the row's search corners is verified on the remaining PVT
    conditions (charged to the budget).  A failure promotes the two worst
    failing conditions into the row's search set (at most eight) and the
    row's own search continues, so no row stops on a proxy pass while budget
    remains.
    """
    if ev is None or not ev.passed:
        return False
    if not ctx.task.get("robust"):
        return True
    from ..sim.evaluate import PVT, cond_name
    done = set(ev.checks)
    rest = [c for c in PVT if cond_name(c) not in done]
    if not rest:
        ctx.best = {"score": 0.0, "netlist": net, "passed": True, "robust_rank": (-1, 0.0),
                    "robust_tt_pass": True, "pvt_verified": True}
        return True
    if ctx.sims_left() < len(rest):
        return False
    ev_rest = ctx.evaluate(net, rest)
    if ev_rest.status != "ok":
        return False
    if ev_rest.passed:
        ctx.best = {"score": 0.0, "netlist": net, "passed": True, "robust_rank": (-1, 0.0),
                    "robust_tt_pass": True, "pvt_verified": True}
        ctx.log("protocol_v2_accept", passed=True, verified=len(rest))
        return True
    worst = sorted(rest, key=lambda c: -sum(v[2] for v in ev_rest.checks.get(cond_name(c), {}).values()))
    conds = _search_conds(ctx)
    names = {cond_name(c) for c in conds}
    for c in worst[:2]:
        if cond_name(c) not in names and len(conds) < 8:
            conds.append(c)
    ctx.log("protocol_v2_accept", passed=False, verified=len(rest), search_corners=len(conds))
    return False


def _update_robust_best(ctx, ev, net, score):
    """Keep TT feasibility lexicographically ahead of PVT violation.

    A full-grid candidate can reduce a cold-corner violation by sacrificing the
    nominal target.  The strict endpoint requires TT success as well, so such a
    candidate must not replace a TT-feasible incumbent merely because its raw
    worst-corner score is smaller.
    """
    if ev is None or ev.status != "ok" or not net:
        return
    nominal = ev.checks.get("tt_27C_1.8V", {})
    tt_pass = bool(nominal) and all(v[1] for v in nominal.values())
    rank = (0 if tt_pass else 1, float(score))
    old_rank = ctx.best.get("robust_rank", (1, float("inf")))
    if ctx.best.get("pvt_verified"):
        return
    if rank < old_rank:
        ctx.best = {"score": score, "netlist": net, "passed": ev.passed,
                    "robust_rank": rank, "robust_tt_pass": tt_pass}


def _finish(ctx, net):
    if ctx.task.get("robust"):
        status = "success" if ctx.best.get("pvt_verified") else "budget_exhausted"
        if ctx.best.get("pvt_verified"):
            net = ctx.best.get("netlist")
        elif ctx.best.get("netlist"):
            net = ctx.best.get("netlist")
    else:
        status = "success" if ctx.best.get("passed") else "budget_exhausted"
    return {"status": status, "final_netlist": net or ctx.best.get("netlist"), **ctx.summary(), "events": ctx.events}


def _tpe(ctx, build, vars_, seed, x0=None, budget=None, tag="tpe"):
    import optuna
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    budget = ctx.sims_left() if budget is None else min(budget, ctx.sims_left())
    if budget <= 0 or not vars_:
        return ctx.best.get("netlist")
    study = optuna.create_study(direction="minimize", sampler=optuna.samplers.TPESampler(
        seed=seed, n_startup_trials=min(12, max(4, budget // 5)), multivariate=True))
    if x0:
        study.enqueue_trial({v.name: min(v.hi, max(v.lo, x0[v.name])) for v in vars_})
    while budget > 0 and ctx.sims_left() > 0:
        trial = study.ask()
        x = {v.name: trial.suggest_float(v.name, v.lo, v.hi, log=v.log) for v in vars_}
        ev, net, score = _evaluate(ctx, build, x)
        study.tell(trial, score)
        ctx.log("paper_search", algorithm=tag, score=score, passed=bool(ev and ev.passed))
        budget -= 1
        if ev is not None and ev.passed and _accept(ctx, ev, net):
            return net
    return ctx.best.get("netlist")


def _cmaes(ctx, build, vars_, seed, x0=None, budget=None, tag="cmaes", conds=None, popsize=None, sigma=0.25):
    import cma
    budget = ctx.sims_left() if budget is None else min(budget, ctx.sims_left())
    if budget <= 0 or not vars_:
        return ctx.best.get("netlist")
    u0 = [v.to_unit((x0 or _midpoint(vars_)).get(v.name, _midpoint([v])[v.name])) for v in vars_]
    options = {"bounds": [0, 1], "seed": seed, "verbose": -9}
    if popsize is not None:
        options["popsize"] = int(popsize)
    es = cma.CMAEvolutionStrategy(u0, sigma, options)
    while budget > 0 and ctx.sims_left() > 0 and not es.stop():
        solutions = es.ask()
        scores = []
        for unit in solutions:
            x = {v.name: v.from_unit(float(u)) for v, u in zip(vars_, unit)}
            ev, net, score = _evaluate(ctx, build, x, conds=conds)
            scores.append(score)
            ctx.log("paper_search", algorithm=tag, score=score, passed=bool(ev and ev.passed))
            if conds is not None:
                _update_robust_best(ctx, ev, net, score)
            budget -= 1
            if budget <= 0 or ctx.sims_left() <= 0:
                break
            if ev is not None and ev.passed and _accept(ctx, ev, net):
                return net
        # A final truncated batch can contain fewer points than CMA-ES needs
        # for an update when the strict simulation budget is exhausted.
        if len(scores) >= int(getattr(getattr(es, "sp", None), "mu", 4)):
            es.tell(solutions[:len(scores)], scores)
        else:
            break
    return ctx.best.get("netlist")


def _gp_bo(ctx, build, vars_, seed, starts, budget):
    """Small GP-BO loop matching ADO-LLM's LLM-seeded BO idea."""
    rng = np.random.default_rng(seed)
    points, values = [], []
    for x in starts:
        ev, net, score = _evaluate(ctx, build, x)
        points.append(np.array([v.to_unit(x[v.name]) for v in vars_])); values.append(score)
        ctx.log("paper_search", algorithm="ado_llm_gp", score=score, passed=bool(ev and ev.passed))
        if ev is not None and ev.passed and _accept(ctx, ev, net):
            return net
    while budget > 0 and ctx.sims_left() > 0:
        pool = rng.random((128, len(vars_)))
        X, y = np.asarray(points), np.asarray(values)
        d2 = ((X[:, None, :] - X[None, :, :]) ** 2).sum(axis=2)
        length = max(0.05, float(np.median(np.sqrt(d2[d2 > 0]))) if np.any(d2 > 0) else 0.25)
        K = np.exp(-d2 / (2 * length * length)) + np.eye(len(X)) * 1e-6
        inv = np.linalg.solve(K, y)
        cross = np.exp(-((pool[:, None, :] - X[None, :, :]) ** 2).sum(axis=2) / (2 * length * length))
        mean = cross @ inv
        var = np.maximum(1e-9, 1.0 - (cross @ np.linalg.solve(K, cross.T)).diagonal())
        unit = pool[int(np.argmin(mean - 1.5 * np.sqrt(var)))]
        x = {v.name: v.from_unit(float(u)) for v, u in zip(vars_, unit)}
        ev, net, score = _evaluate(ctx, build, x)
        points.append(unit); values.append(score); budget -= 1
        ctx.log("paper_search", algorithm="ado_llm_gp", score=score, passed=bool(ev and ev.passed))
        if ev is not None and ev.passed and _accept(ctx, ev, net):
            return net
    return ctx.best.get("netlist")


def _narrow(vars_, centre, factor=0.35):
    narrowed = []
    for v in vars_:
        c = centre.get(v.name, _midpoint([v])[v.name])
        if v.log:
            lo, hi = max(v.lo, c * factor), min(v.hi, c / factor)
        else:
            span = (v.hi - v.lo) * factor
            lo, hi = max(v.lo, c - span), min(v.hi, c + span)
        narrowed.append(Var(v.name, lo, hi, v.log, v.integer) if hi > lo else v)
    return narrowed


def _lhs(ctx, build, vars_, seed, n, history=None):
    rng = np.random.default_rng(seed)
    for i in range(n):
        x = {v.name: v.from_unit(float((i + rng.random()) / n)) for v in vars_}
        ev, net, score = _evaluate(ctx, build, x)
        if history is not None:
            history.append((np.array([v.to_unit(x[v.name]) for v in vars_]), score, bool(ev and ev.passed)))
        ctx.log("paper_search", algorithm="mapper_lhs", score=score, passed=bool(ev and ev.passed))
        if ev is not None and ev.passed and _accept(ctx, ev, net):
            return net
    return ctx.best.get("netlist")


def _atlas_graph_search(ctx, build, vars_, seed, history):
    """Mapper-style bridge/frontier/interior acquisition over normalized samples."""
    rng = np.random.default_rng(seed)
    if not history:
        return ctx.best.get("netlist")
    points = np.array([h[0] for h in history])
    scores = np.array([h[1] for h in history])
    k = max(2, min(5, len(points) // 4))
    for _ in range(min(40, ctx.sims_left())):
        distances = np.linalg.norm(points[:, None, :] - points[None, :, :], axis=-1)
        np.fill_diagonal(distances, np.inf)
        nearest = np.partition(distances, k - 1, axis=1)[:, :k].mean(axis=1)
        order = np.argsort(scores)
        frontier = order[:max(1, len(order) // 4)]
        bridge = np.argsort(-nearest)[:max(1, len(order) // 4)]
        pool = np.unique(np.concatenate([frontier, bridge]))
        anchor = points[int(rng.choice(pool))]
        direction = rng.normal(0, 0.12, len(vars_))
        if int(rng.integers(2)) == 0:
            direction += points[int(rng.choice(frontier))] - anchor
        unit = np.clip(anchor + direction, 0.0, 1.0)
        x = {v.name: v.from_unit(float(u)) for v, u in zip(vars_, unit)}
        ev, net, score = _evaluate(ctx, build, x)
        points = np.vstack([points, unit]); scores = np.append(scores, score)
        ctx.log("paper_search", algorithm="mapper_bridge_frontier", score=score, passed=bool(ev and ev.passed))
        if ev is not None and ev.passed and _accept(ctx, ev, net):
            return net
    return ctx.best.get("netlist")


def run_analogcoder(task, model="claude-sonnet-5-5", seed=0, budget=None):
    ctx = Ctx(task=task, model=model, seed=seed, method="analogcoder")
    ctx.budget = budget or Budget()
    vars_, build = _vars(task), _template(task)
    x, net = _ask_params(ctx, task, vars_, "feedback-enhanced direct sizing"), None
    for _ in range(4):
        ev, net, _ = _evaluate(ctx, build, x)
        if ev is not None and ev.passed and _accept(ctx, ev, net):
            break
        if ctx.calls_left() <= 0:
            break
        feedback = "no result" if ev is None else json.dumps(ev.summary(), default=str)[:4000]
        x = _ask_params(ctx, task, vars_, "direct sizing revision", feedback)
    return _finish(ctx, net)


def run_ado_llm(task, model="claude-sonnet-5-5", seed=0, budget=None):
    ctx = Ctx(task=task, model=model, seed=seed, method="ado_llm")
    ctx.budget = budget or Budget()
    vars_, build = _vars(task), _template(task)
    starts = [_ask_params(ctx, task, vars_, "LLM-guided Bayesian-optimization initialization", f"seed_point={i}") for i in range(min(5, ctx.calls_left()))]
    return _finish(ctx, _gp_bo(ctx, build, vars_, seed, starts, ctx.sims_left()))


def run_anaflow(task, model="claude-sonnet-5-5", seed=0, budget=None):
    ctx = Ctx(task=task, model=model, seed=seed, method="anaflow")
    ctx.budget = budget or Budget()
    vars_, build = _vars(task), _template(task)
    plan = _ask_params(ctx, task, vars_, "multi-agent circuit and specification analyst")
    ev, _, score = _evaluate(ctx, build, plan)
    context = f"analyst score={score}; " + (json.dumps(ev.summary(), default=str)[:3500] if ev else "no result")
    advisor = _ask_params(ctx, task, vars_, "critic and adaptive-sampling advisor", context)
    return _finish(ctx, _tpe(ctx, build, vars_, seed + 31, x0=advisor, tag="adaptive_sample_bo"))


def run_artisan(task, model="claude-sonnet-5-5", seed=0, budget=None):
    ctx = Ctx(task=task, model=model, seed=seed, method="artisan")
    ctx.budget = budget or Budget()
    vars_, build = _vars(task), _template(task)
    x = _ask_params(ctx, task, vars_, "domain-specific op-amp sizing plan and parameter tuning")
    return _finish(ctx, _cmaes(ctx, build, vars_, seed + 41, x0=x, tag="artisan_parameter_tuning"))


def run_ledro(task, model="claude-sonnet-5-5", seed=0, budget=None):
    ctx = Ctx(task=task, model=model, seed=seed, method="ledro")
    ctx.budget = budget or Budget()
    vars_, build = _vars(task), _template(task)
    x = _ask_params(ctx, task, vars_, "LLM design-space reduction")
    reduced = _narrow(vars_, x, factor=0.30)
    ctx.log("space_reduction", kept_variables=len(reduced), factor=0.30)
    return _finish(ctx, _tpe(ctx, build, reduced, seed + 7, x0=x, tag="reduced_space_bo"))


def run_autosizer(task, model="claude-sonnet-5-5", seed=0, budget=None):
    ctx = Ctx(task=task, model=model, seed=seed, method="autosizer")
    ctx.budget = budget or Budget()
    vars_, build = _vars(task), _template(task)
    x = _ask_params(ctx, task, vars_, "reflective outer-loop search-space construction")
    first = max(1, ctx.sims_left() // 2)
    _tpe(ctx, build, vars_, seed + 11, x0=x, budget=first, tag="autosizer_inner")
    reflection = _ask_params(ctx, task, vars_, "reflective outer-loop bounds update", "incumbent score and netlist are in the simulation trace")
    return _finish(ctx, _tpe(ctx, build, _narrow(vars_, reflection, factor=0.45), seed + 12, x0=reflection, tag="autosizer_refined_inner"))


def run_astra(task, model="claude-sonnet-5-5", seed=0, budget=None):
    ctx = Ctx(task=task, model=model, seed=seed, method="astra")
    ctx.budget = budget or Budget()
    vars_, build = _vars(task), _template(task)
    x = _ask_params(ctx, task, vars_, "gm/id knowledge initialization and critical-device reasoning")
    critical = vars_[:max(1, min(4, len(vars_)))]
    ctx.log("critical_variable_selection", variables=[v.name for v in critical])
    base = _midpoint(vars_)
    def build_critical(partial):
        return build({**base, **partial})
    critical_x = {v.name: x.get(v.name, base[v.name]) for v in critical}
    _tpe(ctx, build_critical, critical, seed + 17, x0=critical_x,
         budget=max(1, ctx.sims_left() // 2), tag="astra_focal_bo")
    return _finish(ctx, _tpe(ctx, build, vars_, seed + 18, x0=x, tag="astra_global_bo"))


def run_glova(task, model="claude-sonnet-5-5", seed=0, budget=None):
    ctx = Ctx(task=task, model=model, seed=seed, method="glova")
    ctx.budget = budget or Budget()
    vars_, build = _vars(task), _template(task)
    x = _ask_params(ctx, task, vars_, "risk-sensitive global/local variation-aware initialization")
    rng = np.random.default_rng(seed + 51)
    best = x
    rounds = max(1, min(8, ctx.sims_left() // max(1, len(vars_))))
    for rd in range(rounds):
        candidates = []
        for _ in range(3):
            candidate = dict(best)
            for v in vars_:
                u = v.to_unit(candidate[v.name]) + float(rng.normal(0, 0.12 if rd else 0.25))
                candidate[v.name] = v.from_unit(u)
            candidates.append(candidate)
        for candidate in candidates:
            ev, net, score = _evaluate(ctx, build, candidate)
            ctx.log("paper_search", algorithm="risk_sensitive_global_local", score=score, passed=bool(ev and ev.passed))
            if ev is not None and ev.status == "ok" and score < ctx.best.get("score", float("inf")):
                best = candidate
            if ev is not None and ev.passed and _accept(ctx, ev, net):
                return _finish(ctx, net)
            if ctx.sims_left() <= 0:
                break
    return _finish(ctx, ctx.best.get("netlist"))


def run_atlas(task, model="claude-sonnet-5-5", seed=0, budget=None):
    ctx = Ctx(task=task, model=model, seed=seed, method="atlas")
    ctx.budget = budget or Budget()
    vars_, build = _vars(task), _template(task)
    n = min(24, ctx.sims_left())
    history = []
    _lhs(ctx, build, vars_, seed + 23, n, history=history)
    ctx.log("mapper_graph", nodes=n, normalized=True, landscape_edge="nearest-neighbor", acquisition="bridge_frontier_interior")
    return _finish(ctx, _atlas_graph_search(ctx, build, vars_, seed + 24, history))


def _spectra_v2(cfg_kwargs=None, method="spectra"):
    from ..agent.fixed_topology import FixedConfig, run_spectra_fixed

    def runner(task, model="claude-sonnet-5-5", seed=0, budget=None):
        return run_spectra_fixed(task, model=model, seed=seed, budget=budget,
                                 cfg=FixedConfig(**(cfg_kwargs or {})), method=method)
    return runner


from .sizing_rows import ROWS as _ROWS  # noqa: E402  protocol-v2 external rows

RUNNERS = {
    "spectra": _spectra_v2(),
    "analogcoder": _ROWS["analogcoder"],
    "ado_llm": _ROWS["ado_llm"],
    "anaflow": _ROWS["anaflow"],
    "artisan": _ROWS["artisan"],
    "autosizer": _ROWS["autosizer"],
    "atlas": _ROWS["atlas"],
    "glova": _ROWS["glova"],
}

# Frozen 2026 (protocol v1) adapters, kept only to reproduce the archived GPT-6.1-sol matrices.
LEGACY_V1 = {"analogcoder_v1": run_analogcoder, "ado_llm_v1": run_ado_llm, "anaflow_v1": run_anaflow,
             "artisan_v1": run_artisan, "autosizer_v1": run_autosizer, "atlas_v1": run_atlas,
             "glova_v1": run_glova}

def _classical(optimizer):
    """Non-LLM optimizer control on the frozen template (protocol v2 corner handling)."""
    from ..opt.sizing import OPTIMIZERS
    from ..sim.evaluate import PVT, cond_name

    def runner(task, model="none", seed=0, budget=None):
        ctx = Ctx(task=task, model="none", seed=seed, method=f"classical_{optimizer}")
        ctx.budget = budget or Budget()
        vars_, build = _vars(task), _template(task)
        robust = bool(task.get("robust"))
        conds = list(PRACTITIONER_CORNERS) if robust else [NOMINAL]
        x0, final, status = None, None, "budget_exhausted"
        for rnd in range(10):
            reserve = len(PVT) - len(conds) if robust else 0
            n = (ctx.sims_left() - reserve) // len(conds)
            if n < 4:
                break
            res = OPTIMIZERS[optimizer](task, build, vars_, budget=n, conds=conds, seed=seed + 13 * rnd, x0=x0,
                                        stop_on_pass=True)
            ctx.sims += res.n_evals * len(conds)
            if res.best_x:
                x0, final = res.best_x, build(res.best_x)
            if not (res.best_eval is not None and res.best_eval.passed):
                if robust and final is not None:
                    ctx.best = {"score": res.best_score, "netlist": final, "passed": False}
                continue
            if not robust:
                status = "success"
                break
            rest = [c for c in PVT if c not in conds]
            if ctx.sims_left() < len(rest):
                break
            evP = evaluate_conds(task, final, rest)
            ctx.sims += len(rest)
            if evP.passed:
                status = "success"
                break
            worst = sorted(rest, key=lambda c: -sum(v[2] for v in evP.checks[cond_name(c)].values()))
            for c in worst[:2]:
                if c not in conds and len(conds) < 8:
                    conds.append(c)
        if final is not None:
            ctx.best = {"score": 0.0 if status == "success" else ctx.best.get("score", float("inf")),
                        "netlist": final, "passed": status == "success"}
        return {"status": status, "final_netlist": final, **ctx.summary(), "events": ctx.events}
    return runner


def evaluate_conds(task, netlist, conds):
    from ..sim.evaluate import evaluate
    return evaluate(task, netlist, conds=list(conds))


# Component ablations and the frozen v1 adapter (GPT-6.1-sol era) for the fixed-topology track.
ABLATION_RUNNERS = {
    "spectra_v1": run_spectra,
    "spectra_nointent": _spectra_v2({"use_intent": False}, "spectra_nointent"),
    "spectra_nodiag": _spectra_v2({"use_diag": False}, "spectra_nodiag"),
    "spectra_norefine": _spectra_v2({"use_refine": False}, "spectra_norefine"),
    "spectra_noknow": _spectra_v2({"use_knowledge": False}, "spectra_noknow"),
    "spectra_pvt_fullgrid": _spectra_v2({"pvt": "fullgrid"}, "spectra_pvt_fullgrid"),
    "spectra_pvt_fixed3": _spectra_v2({"pvt": "fixed3"}, "spectra_pvt_fixed3"),
    "spectra_pvt_prior5": _spectra_v2({"pvt": "prior5"}, "spectra_pvt_prior5"),     # Addendum E
    "spectra_pvt_classic5": _spectra_v2({"pvt": "classic5"}, "spectra_pvt_classic5"),
    "spectra_pvt_ttgate": _spectra_v2({"pvt": "ttgate"}, "spectra_pvt_ttgate"),
    "spectra_pvt_ttgate_ee": _spectra_v2({"pvt": "ttgate_ee"}, "spectra_pvt_ttgate_ee"),
    "spectra_pvt_noee": _spectra_v2({"pvt": "exchange_noee"}, "spectra_pvt_noee"),
    "spectra_nopolish": _spectra_v2({"raw_polish": False}, "spectra_nopolish"),
    "spectra_lhs": _spectra_v2({"global_search": "lhs"}, "spectra_lhs"),
    "spectra_noguard": _spectra_v2({"guard": False}, "spectra_noguard"),
    "spectra_randorder": _spectra_v2({"order": "random"}, "spectra_randorder"),
    "spectra_noforecast": _spectra_v2({"guard": False, "order": "prior"}, "spectra_noforecast"),
    "classical_tpe": _ROWS["classical_tpe"],
    "classical_cmaes": _ROWS["classical_cmaes"],
    "classical_random": _ROWS["classical_random"],
    **LEGACY_V1,
}
