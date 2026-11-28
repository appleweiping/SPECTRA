"""AMSgen-style baseline (AMSnet-KG, Shi et al., ACM TODAES 2025), clean-room.

AMSnet-KG retrieves human-designed topologies from a knowledge graph, sizes
them with Bayesian optimization under symmetry/ratio annotations, and
regenerates the topology when the specification is not met, relabelling the
failed attempt as a solved example for the achieved numbers ("hindsight"
prompting).  The published system has no public code; this adapter keeps its
three stages on the shared SPECTRA interface:

1. *Strategy and retrieval.*  The LLM writes a block-level design strategy and
   selects a topology from the knowledge graph.  The graph is the family's
   library of annotated parametric topologies (``spectra.bench.templates``):
   each entry carries its description, matched-device groups (shared
   variables) and ratio variables, i.e. AMSnet-KG's local annotations.
2. *Constraint-augmented BO.*  Optuna TPE sizes the retrieved topology over the
   annotated (already symmetry-reduced) variables.  Robust tasks use the same
   three practitioner corners as the Gen+TPE baseline during search, then the
   full PVT grid for acceptance.
3. *Topology regeneration.*  If the spec is missed, the LLM receives the
   achieved metrics as a solved example and is asked for a topology that can
   reach the true targets, up to the shared call and simulation caps.

The knowledge graph includes the templates used to certify the benchmark
specifications, so this baseline has privileged topology access; the paper
reports that disclosure next to its row.
"""
from __future__ import annotations

import json

from ..agent import diagnose, llm
from ..agent.common import Ctx, task_texts
from ..bench.templates import T
from ..opt.pvt import CornerExchange
from ..sim.evaluate import NOMINAL, PVT, cond_name
from .genbo import _oracle_accept

FIXED_CORNERS = [NOMINAL, {"corner": "ss", "temp": 125, "vdd": 1.8}, {"corner": "ff", "temp": -40, "vdd": 1.8}]

SYSTEM_AMSGEN = """You are an analog IC design assistant that plans circuits at the block level and retrieves
human-designed topologies from a circuit knowledge graph. You never write transistor sizes; a Bayesian
optimizer sizes the retrieved topology."""

STRATEGY = """# Specification
{nl_spec}

## Process
{pdk}

## Knowledge graph entries for family `{family}` (topology id: description; annotated sizing variables)
{entries}

Write a short block-level design strategy (<= 80 words), then select the topology that can meet ALL specs.
Reply with a ```json block {{"strategy": "...", "triplets": [["<block>", "<relation>", "<object>"], ...],
"topology": "<topology id>"}}."""

REGEN = """# Specification
{nl_spec}

## Knowledge graph entries for family `{family}`
{entries}

Example (solved): I wanted a circuit with the metrics below and obtained topology `{prev}`:
{achieved}

The real targets are stricter in these metrics: {missing}.
Choose the topology most likely to reach ALL real targets (it may be the same one only if no other entry can).
Reply with a ```json block {{"strategy": "...", "topology": "<topology id>"}}."""


def _entries(family):
    rows = []
    for name, tpl in T.items():
        if tpl["family"] != family:
            continue
        vars_ = ", ".join(v.name for v in tpl["vars"])
        rows.append(f"- {name}: {tpl.get('doc', '')}; variables: {vars_}")
    return "\n".join(rows)


def _choose(text, family, fallback):
    data = llm.extract_json(text) or {}
    name = str(data.get("topology", "")).strip()
    if name in T and T[name]["family"] == family:
        return name
    for cand in T:
        if T[cand]["family"] == family and cand in (text or ""):
            return cand
    return fallback


def run_amsgen(task, model="claude-sonnet-5-5", seed=0, budget=None, method="amsgen", rounds=3):
    import optuna
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    ctx = Ctx(task=task, model=model, seed=seed, method=method)
    if budget:
        ctx.budget = budget
    family = task["family"]
    lib = [n for n, t in T.items() if t["family"] == family]
    if not lib:
        return {"status": "no_topology", "final_netlist": None, **ctx.summary(), "events": ctx.events}
    texts = task_texts(task)
    entries = _entries(family)
    try:
        text = ctx.ask(STRATEGY.format(nl_spec=task["nl_spec"], pdk=texts["pdk"], family=family, entries=entries),
                       SYSTEM_AMSGEN, "strategy")
    except llm.LLMError:
        text = ""
    topo = _choose(text, family, lib[0])
    ctx.log("kg_retrieval", topology=topo, candidates=len(lib))
    robust = bool(task.get("robust"))
    cx = CornerExchange(task) if robust else None
    status, final, best_overall = "budget_exhausted", None, (float("inf"), None, None)
    conds = [NOMINAL]
    tried = []
    for rd in range(rounds):
        tried.append(topo)
        tpl = T[topo]
        vars_ = tpl["vars"]
        per_round = max(1, ctx.sims_left() // (rounds - rd))
        sampler = optuna.samplers.TPESampler(seed=seed + 101 * rd, n_startup_trials=10, multivariate=True)
        study = optuna.create_study(direction="minimize", sampler=sampler)
        best, used = (float("inf"), None, None), 0
        conds = list(cx.active) if cx is not None else [NOMINAL]
        while used + len(conds) <= per_round and ctx.sims_left() >= len(conds):
            conds = list(cx.active) if cx is not None else [NOMINAL]
            tr = study.ask()
            x = {v.name: (tr.suggest_int(v.name, int(v.lo), int(v.hi)) if v.integer
                          else tr.suggest_float(v.name, v.lo, v.hi, log=v.log)) for v in vars_}
            try:
                net = tpl["build"](x)
            except Exception:
                study.tell(tr, 60.0)
                used += len(conds)
                continue
            ev = ctx.evaluate(net, conds)
            used += len(conds)
            if cx is not None and ev.status == "ok":
                cx.learn(ev)
            sc = ev.score if ev.status == "ok" else 30.0
            study.tell(tr, sc)
            if sc < best[0]:
                best = (sc, net, ev)
            if ev.passed and cx is not None:
                ok, _ = _oracle_accept(ctx, cx, net, ev)
                if ok:
                    status, final = "success", net
                    break
                continue
            if ev.passed:
                break
        if best[0] < best_overall[0]:
            best_overall = best
        if status == "success":
            break
        if best[2] is not None and best[2].passed and not robust:
            status, final = "success", best[1]
            break
        achieved = best[2]
        if rd == rounds - 1 or ctx.calls_left() <= 0 or ctx.sims_left() < len(conds):
            break
        if achieved is not None and achieved.status == "ok":
            # Report the worst simulated condition, not TT, so corner failures reach the prompt.
            cond = max(achieved.checks, key=lambda c: sum(v[2] for v in achieved.checks[c].values()))
            ach = {s["metric"]: achieved.checks[cond].get(f"{s['metric']}{s['op']}{s['value']}", (None,))[0]
                   for s in task["specs"]}
            missing = [s["metric"] for s in task["specs"]
                       if not achieved.checks[cond].get(f"{s['metric']}{s['op']}{s['value']}", (0, False))[1]]
        else:
            ach, missing = {}, [s["metric"] for s in task["specs"]]
        try:
            text = ctx.ask(REGEN.format(nl_spec=task["nl_spec"], family=family, entries=entries, prev=topo,
                                        achieved=json.dumps({k: diagnose.fmt(v) for k, v in ach.items()}),
                                        missing=", ".join(missing) or "all"),
                           SYSTEM_AMSGEN, f"regen{rd + 1}")
        except llm.LLMError:
            text = ""
        nxt = _choose(text, family, topo)
        ctx.log("kg_regeneration", previous=topo, selected=nxt)
        topo = nxt
    if final is None:
        final = best_overall[1] or ctx.best.get("netlist")
    return {"status": status, "final_netlist": final, "topologies": tried, **ctx.summary(), "events": ctx.events}
