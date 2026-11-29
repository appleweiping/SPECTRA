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
   variables) and ratio variables, i.e. AMSnet-KG's local annotations.  The
   prompt carries the same task context as the other end-to-end rows
   (``task_texts``: interface, testbench constants, robustness note, PDK sheet
   and topology knowledge cards).
2. *Constraint-augmented BO.*  Optuna TPE sizes the retrieved topology over the
   annotated (already symmetry-reduced) variables.  Robust tasks use the
   shared corner protocol v2 (``spectra.opt.pvt.CornerExchange``): TPE scores
   the active set (TT plus promoted corners), a candidate that passes it goes
   to the risk-ordered early-exit verification oracle, failing corners are
   promoted, and a design that fails verification is ranked by
   max(search score, worst verified violation).  A topology that is retrieved
   again continues its earlier TPE study instead of restarting it.
3. *Topology regeneration.*  If the spec is missed, the LLM receives the
   achieved metrics as a solved example (for a design that failed
   verification, the metrics at its failing PVT condition) and is asked for a
   topology that can reach the true targets, for up to ``rounds`` (three)
   retrieve-and-size rounds within the shared call and simulation caps, i.e.
   at most three LLM calls.  A family with a single library entry skips this
   call and keeps sizing that entry (one LLM call in total).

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
from ..sim.evaluate import NOMINAL
from .genbo import NO_DESIGN, _oracle_accept, _rank, _verify_failure

SYSTEM_AMSGEN = """You are an analog IC design assistant that plans circuits at the block level and retrieves
human-designed topologies from a circuit knowledge graph. You never write transistor sizes; a Bayesian
optimizer sizes the retrieved topology."""

STRATEGY = """# Specification
{nl_spec}

## Interface and testbench
{iface}
Testbench constants: {tb}
{robust_note}
## Process
{pdk}

## Topology knowledge
{knowledge}

## Knowledge graph entries for family `{family}` (topology id: description; annotated sizing variables)
{entries}

Write a short block-level design strategy (<= 80 words), then select the topology that can meet ALL specs.
Reply with a ```json block {{"strategy": "...", "triplets": [["<block>", "<relation>", "<object>"], ...],
"topology": "<topology id>"}}."""

REGEN = """# Specification
{nl_spec}

## Interface and testbench
{iface}
Testbench constants: {tb}
{robust_note}
## Topology knowledge
{knowledge}

## Knowledge graph entries for family `{family}`
{entries}

Example (solved): I wanted a circuit with the metrics below and obtained topology `{prev}`
({where}):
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
        text = ctx.ask(STRATEGY.format(**texts, family=family, entries=entries), SYSTEM_AMSGEN, "strategy")
    except llm.LLMError:
        text = ""
    topo = _choose(text, family, lib[0])
    ctx.log("kg_retrieval", topology=topo, candidates=len(lib))
    robust = bool(task.get("robust"))
    cx = CornerExchange(task) if robust else None
    status, final, best_overall = "budget_exhausted", None, NO_DESIGN
    conds = [NOMINAL]
    tried = []
    studies = {}          # topology -> (study, incumbent); a re-retrieved topology continues its study
    for rd in range(rounds):
        tried.append(topo)
        tpl = T[topo]
        vars_ = tpl["vars"]
        per_round = max(1, ctx.sims_left() // (rounds - rd))
        if topo in studies:
            study, best = studies[topo]
            ctx.log("kg_continue_study", topology=topo, trials=len(study.trials))
        else:
            sampler = optuna.samplers.TPESampler(seed=seed + 101 * rd, n_startup_trials=10, multivariate=True)
            study = optuna.create_study(direction="minimize", sampler=sampler)
            best = NO_DESIGN
        used = 0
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
            accepted, fail = False, None
            if ev.passed and cx is not None:
                accepted, fail_ev = _oracle_accept(ctx, cx, net, ev)
                fail = None if accepted else _verify_failure(fail_ev)
            eff = max(sc, fail[1]) if fail else sc      # a verified failure keeps its known grid violation
            study.tell(tr, eff)
            rank = _rank(task, ev, eff)
            if rank < best[0]:
                best = (rank, net, ev, fail)
            if accepted:
                status, final = "success", net
                break
            if ev.passed and cx is None:
                break
        studies[topo] = (study, best)
        if best[0] < best_overall[0]:
            best_overall = best
        if status == "success":
            break
        if best[2] is not None and best[2].passed and not robust:
            status, final = "success", best[1]
            break
        achieved, fail = best[2], best[3]
        single = len(lib) == 1
        cost = len(cx.active) if cx is not None else 1
        if rd == rounds - 1 or (not single and ctx.calls_left() <= 0) or ctx.sims_left() < cost:
            break
        if single:
            ctx.log("kg_regeneration_skipped", topology=topo, reason="single library entry")
            continue
        if achieved is not None and achieved.status == "ok":
            if fail is not None:
                # The design passed its active set but failed verification: report the failing condition.
                cond, src = fail[0], fail[2]
                where = f"metrics at {cond}, where it fails PVT verification"
            else:
                # Report the worst simulated condition, not TT, so corner failures reach the prompt.
                cond, src = max(achieved.checks, key=lambda c: sum(v[2] for v in achieved.checks[c].values())), achieved
                where = f"metrics at its worst simulated condition {cond}"
            ach = {s["metric"]: src.checks[cond].get(f"{s['metric']}{s['op']}{s['value']}", (None,))[0]
                   for s in task["specs"]}
            missing = [s["metric"] for s in task["specs"]
                       if not src.checks[cond].get(f"{s['metric']}{s['op']}{s['value']}", (0, False))[1]]
        else:
            ach, missing, where = {}, [s["metric"] for s in task["specs"]], "no valid simulation"
        try:
            text = ctx.ask(REGEN.format(**texts, family=family, entries=entries, prev=topo, where=where,
                                        achieved=json.dumps({k: diagnose.fmt(v) for k, v in ach.items()}),
                                        missing=", ".join(missing) or "robustness on the PVT conditions not yet verified"),
                           SYSTEM_AMSGEN, f"regen{rd + 1}")
        except llm.LLMError:
            text = ""
        nxt = _choose(text, family, topo)
        ctx.log("kg_regeneration", previous=topo, selected=nxt)
        topo = nxt
    if final is None:
        final = best_overall[1] or ctx.best.get("netlist")
    return {"status": status, "final_netlist": final, "topologies": tried, **ctx.summary(), "events": ctx.events}
