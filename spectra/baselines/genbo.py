"""AnalogCoder-Pro-style baseline: LLM proposes a (parameterised) topology, TPE (Optuna) sizes it with SPICE.

Up to `rounds` sizing rounds with regeneration feedback of the best TPE result, under the same LLM and simulation
budget as SPECTRA.  A reply that yields no simulatable netlist (no ```spice block, or only parse/ERC errors, which
are refunded) charges no simulation units, and a reply without tunable parameters is evaluated once (plus
verification on robust tasks); neither uses up one of the `rounds`: the row keeps regenerating while LLM calls
and simulation units remain, and the budget split applies to the rounds that size a netlist.

For PVT-robust tasks the row uses the shared corner protocol v2 (``spectra.opt.pvt.CornerExchange``): the TPE
objective is the worst case over the active set (TT plus the corners promoted so far), a candidate that passes it
goes to the risk-ordered early-exit verification oracle on the rest of the 45-condition grid, and failing corners
are promoted.  A design that fails verification is ranked by max(search score, worst verified violation) and the
regeneration feedback reports its failing condition.  ``adaptive_pvt=False`` keeps the legacy fixed practitioner
corners (tt/27C, ss/125C, ff/-40C) followed by full-grid verification; no registered row uses it.
"""
from __future__ import annotations

import re

from ..agent import diagnose, llm
from ..agent.common import Ctx, task_texts
from ..agent.prompts import GENBO_PLAN, GENBO_RETRY, SYSTEM_DIRECT
from ..opt.sizing import Var
from ..opt.pvt import CornerExchange, cond_pass
from ..sim.evaluate import NOMINAL, PVT, cond_name

FIXED_CORNERS = [NOMINAL, {"corner": "ss", "temp": 125, "vdd": 1.8}, {"corner": "ff", "temp": -40, "vdd": 1.8}]
NO_DESIGN = ((2, float("inf")), None, None, None)     # (rank, netlist, search ev, verification failure)


def _parse(text):
    net = llm.extract_block(text, "spice")
    js = llm.extract_json(text) or {}
    params = js.get("params", {}) if isinstance(js, dict) else {}
    vars_, init = [], {}
    for k, v in params.items():
        try:
            i0, lo, hi = float(v[0]), float(v[1]), float(v[2])
        except Exception:
            continue
        if hi <= lo or lo <= 0:
            continue
        vars_.append(Var(k, lo, hi, log=True)); init[k] = min(max(i0, lo), hi)
    return net, vars_[:16], init


def _fill(net, x):
    def rep(m):
        k = m.group(1)
        return f"{x[k]:.6g}" if k in x else m.group(0)
    return re.sub(r"\{(\w+)\}", rep, net)


def _oracle_accept(ctx, cx, net, ev):
    """Shared corner protocol (v2): risk-ordered early-exit verification and promotion."""
    tt = ev.per_cond.get(cond_name(NOMINAL))
    already = {n: all(v[1] for v in chk.values()) for n, chk in ev.checks.items()}

    def charged(conds):
        if ctx.sims_left() < len(conds):
            return None
        return ctx.evaluate(net, conds)
    passed, failing, results = cx.verify(charged, tt, already)
    ctx.log("protocol_v2_verify", passed=passed, simulated=len(results), failing=[cond_name(c) for c in failing])
    if not passed and failing:
        cx.promote(failing, tt)
    fail_ev = results.get(cond_name(failing[0])) if failing else None
    return passed, fail_ev


def _verify_failure(ev):
    """Worst failing condition of a verification result: (cond name, violation, ev), or None if nothing failed."""
    if ev is None:
        return None
    bad = {n: float(sum(v[2] for v in chk.values())) for n, chk in ev.checks.items()
           if not chk or not all(v[1] for v in chk.values())}
    if not bad:
        return None
    cn = max(bad, key=bad.get)
    return cn, max(bad[cn], 1e-3), ev


def _rank(task, ev, eff):
    """Order of sizing_rows.Row.best_net: TT pass first, then the effective (search or known grid) violation."""
    tt_ok = ev is not None and ev.status == "ok" and cond_pass(task, ev, NOMINAL)
    return (0 if tt_ok else 1, float(eff))


def _failure_feedback(task, fail):
    cn, _, fev = fail
    fb = f"Passes the active PVT conditions but fails verification at {cn}:\n" + diagnose.spec_table(task, fev, None, cond=cn)
    others = [f"- {n}: " + "; ".join(f"{k}: {diagnose.fmt(v[0])}" for k, v in chk.items() if not v[1])
              for n, chk in fev.checks.items() if n != cn and not all(v[1] for v in chk.values())]
    if others:
        fb += "\nOther failing conditions in the same verification batch:\n" + "\n".join(others)
    return fb


def run_genbo(task, model="claude-sonnet-5-5", seed=0, budget=None, rounds=3, method="genbo", optimizer="tpe", adaptive_pvt=True):
    import optuna
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    ctx = Ctx(task=task, model=model, seed=seed, method=method)
    if budget:
        ctx.budget = budget
    t = task_texts(task)
    robust = task.get("robust", False)
    cx = CornerExchange(task) if (robust and adaptive_pvt) else None
    conds = (cx.active if cx is not None else FIXED_CORNERS) if robust else [NOMINAL]
    text = ctx.ask(GENBO_PLAN.format(**t), SYSTEM_DIRECT, "plan")
    status, final = "budget_exhausted", None
    best_overall = NO_DESIGN
    sized, it = 0, 0      # rounds that sized a netlist (charged units, had parameters); regenerations asked
    while True:
        net, vars_, init = _parse(text)
        best = NO_DESIGN
        sims0 = ctx.sims
        if net:
            per_round = max(len(conds), (ctx.sims_left()) // (rounds - sized))
            if optimizer == "tpe":
                sampler = optuna.samplers.TPESampler(seed=seed + sized, n_startup_trials=10, multivariate=True)
                study = optuna.create_study(direction="minimize", sampler=sampler)
                if init:
                    study.enqueue_trial(init)
            else:
                import cma
                u0 = [v.to_unit(init.get(v.name, (v.lo * v.hi) ** 0.5)) for v in vars_] or [0.5]
                es = cma.CMAEvolutionStrategy(u0, 0.25, {"bounds": [0, 1], "seed": seed + sized + 1, "verbose": -9})
                pending = []
            used = 0
            while used + len(conds) <= per_round and ctx.sims_left() >= len(conds):
                if optimizer == "tpe":
                    tr = study.ask()
                    x = {v.name: tr.suggest_float(v.name, v.lo, v.hi, log=True) for v in vars_}
                else:
                    if not pending:
                        sols = es.ask(); pending = [list(u) for u in sols]; scores_cma = []; batch = sols
                    u = pending.pop(0)
                    x = {v.name: v.from_unit(ui) for v, ui in zip(vars_, u)}
                filled = _fill(net, x)
                if cx is not None:
                    conds = list(cx.active)
                ev = ctx.evaluate(filled, conds)
                used += len(conds)
                if cx is not None and ev.status == "ok":
                    cx.learn(ev)
                sc = ev.score if ev.status == "ok" else 20.0 + (10.0 if ev.status != "sim_error" else 0.0)
                accepted, fail = False, None
                if ev.passed and cx is not None:
                    accepted, fail_ev = _oracle_accept(ctx, cx, filled, ev)
                    fail = None if accepted else _verify_failure(fail_ev)
                eff = max(sc, fail[1]) if fail else sc      # a verified failure keeps its known grid violation
                if optimizer == "tpe":
                    study.tell(tr, eff)
                else:
                    scores_cma.append(eff)
                    if not pending:
                        es.tell(batch, scores_cma)
                rank = _rank(task, ev, eff)
                if rank < best[0]:
                    best = (rank, filled, ev, fail)
                if accepted:
                    status, final = "success", filled
                    break
                if ev.status in ("parse_error", "erc_error") and used >= 3 * len(conds):
                    break     # structural error: no point tuning
                if ev.passed and cx is None:
                    break
                if not vars_:
                    break     # nothing to tune: the same netlist would only be simulated again
            if status == "success":
                break
            if best[2] is not None and best[2].passed and not robust:
                status, final = "success", best[1]
                break
            if best[2] is not None and best[2].passed and cx is None:
                evP = ctx.evaluate(best[1], PVT)
                if evP.passed:
                    status, final = "success", best[1]
                    break
                fail = _verify_failure(evP)
                if fail:
                    best = (_rank(task, best[2], max(best[0][1], fail[1])), best[1], best[2], fail)
                fb = "Passes the search corners but fails full PVT:\n" + "\n".join(
                    f"- {cn}: " + "; ".join(f"{k}={diagnose.fmt(v[0])}" for k, v in chk.items() if not v[1])
                    for cn, chk in evP.checks.items() if not all(v[1] for v in chk.values()))
            elif best[2] is not None and best[2].status == "ok" and robust and cx is not None:
                if best[3] is not None:
                    fb = _failure_feedback(task, best[3])
                else:
                    worst = max(best[2].checks, key=lambda c: sum(v[2] for v in best[2].checks[c].values()))
                    fb = ("Best design after sizing (worst active PVT condition " + worst + "):\n"
                          + diagnose.spec_table(task, best[2], None, cond=worst))
                fb += "\nActive PVT conditions: " + ", ".join(cond_name(c) for c in cx.active)
            elif best[2] is not None:
                fb = diagnose.report(task, best[2]) if best[2].status != "ok" else diagnose.spec_table(task, best[2], None)
            else:
                fb = "No valid design evaluated."
        else:
            fb = "No ```spice block found."
        if best[0] < best_overall[0]:
            best_overall = best
        if ctx.sims > sims0 and vars_:
            sized += 1        # only a round that sized (simulated and tuned) a netlist uses up one of the `rounds`
        cost = len(cx.active) if cx is not None else len(conds)
        if sized >= rounds or ctx.calls_left() <= 0 or ctx.sims_left() < cost:
            break
        it += 1
        text = ctx.ask(GENBO_RETRY.format(task_id=task["id"], it=it, nl_spec=task["nl_spec"], netlist=net or "(none)",
                                          feedback=fb), SYSTEM_DIRECT, f"regen{it}")
    if final is None:
        final = best_overall[1] or ctx.best.get("netlist")
    return {"status": status, "final_netlist": final, **ctx.summary(), "events": ctx.events}
