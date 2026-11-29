"""Build and certify the AnalogGym fixed-topology sizing tasks.

python -m scripts.build_analoggym_tasks [--topologies Leung_NMCF_Pin_3,...] [--work runs/analoggym_build]
       [--tt-budget 600] [--pvt-budget 200] [--parallel 2] [--seed 0]

For each usable AnalogGym three-stage amplifier (``spectra.sim.analoggym.TOPOLOGIES``) this writes one
nominal task ``ag-<short>`` (TT, 27 C, 1.8 V) and one robust task ``ag-<short>-pvt`` (all 45 PVT
conditions) to ``data/bench/analoggym_sizing_tasks.jsonl`` and the certificates (a design meeting each
task's specs on its conditions) to ``data/bench/analoggym_certificates.json``.  Certificates never
enter the task file.

Spec rule (recorded per task in the certificate file under ``spec_rule``):

1. Starting specs S0 come from AnalogGym-Opt ``circuit_configs/amp_<short>.yaml`` (``performance``):
   DC gain >= dcgain, UGBW >= GBW, PM >= phase_margin (60 deg), power <= Power, plus two more:
   CMRR >= -cmrrdc (AnalogGym's negative-dB value as a positive rejection ratio) and 1 % settling
   <= settlingTime (1 us).
2. Nominal certificate: classical CMA-ES (``spectra.opt.sizing.run_cmaes``) at TT on the full spec
   set, from the box midpoint (sigma 0.3, ``stage1_budget`` evaluations) and, if nothing passed, again
   from its best point (sigma 0.15, the rest of ``tt_budget``); both stop at the first passing design.
   (An AC-only first stage was tried and rejected: it converges to internally unstable designs whose
   Bode PM looks fine but whose follower oscillates.)
3. Robust certificate: the nominal certificate is checked on all 45 conditions against the nominal
   specs; if it fails, CMA-ES restarts from it on TT plus the three conditions with the largest
   violation (``pvt_budget`` condition evaluations), and the result is checked on all 45 conditions.
   The candidate with the smaller worst-condition violation is the robust certificate.
4. Relaxation (only for specs the certificate fails; passing specs keep the target): the target
   moves to 0.9x of the certificate's value in the quantity's linear scale, taken at the worst
   condition for robust tasks -- Hz: 0.9 * UGBW; W and s: power / 0.9, settling / 0.9; dB ratios:
   20 log10(0.9) = -0.92 dB on gain and CMRR; degrees: 0.9 * PM -- then rounded in the loose
   direction (2 significant digits for Hz/W/s, whole dB and degrees), so the certificate passes.
   Robust tasks start from the final nominal specs, so they are never tighter than the nominal task.
5. A task is kept only if its certificate passes the final specs on all of its conditions, every
   spec metric is defined there (an undefined metric cannot be relaxed), each relaxed target is
   really looser than the certificate value, and no PM spec falls below 30 deg (a 0.9x relaxation
   of a small or negative worst-case Bode PM is meaningless); otherwise it is dropped and the reason
   recorded.
6. If seed 0 leaves a topology without one of its two tasks, steps 2-5 are repeated once with an
   independent seed (seed + 10); that attempt replaces seed 0 only if it certifies both tasks.
   Both attempts are listed under ``search.attempts`` in the certificate file.
"""
from __future__ import annotations

import argparse
import json
import math
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from spectra.bench.nl import spec_phrase
from spectra.bench.templates import T
from spectra.opt.sizing import run_cmaes
from spectra.paths import ROOT
from spectra.sim import analoggym as ag
from spectra.sim.evaluate import LOG_METRICS, NOMINAL, PVT, cond_name, evaluate, shaping_extra

TASKS_OUT = ROOT / "data" / "bench" / "analoggym_sizing_tasks.jsonl"
CERTS_OUT = ROOT / "data" / "bench" / "analoggym_certificates.json"
RELAX = 0.9
RETRY_OFFSET = 10
PM_FLOOR = 30.0           # a phase-margin spec is never relaxed below this
RULE = ("S0 = AnalogGym-Opt circuit_configs/amp_<short>.yaml targets (dcgain, GBW, phase_margin, Power, -cmrrdc, "
        "settlingTime); only specs the certificate fails are relaxed, to 0.9x of the certificate's (worst-condition) "
        "value in linear scale: UGBW*0.9, power/0.9, settle/0.9, gain and CMRR -0.92 dB (20log10 0.9), PM*0.9; "
        "rounded loose (2 significant digits for Hz/W/s, whole dB/deg); robust tasks start from the nominal specs; a "
        "topology missing a task after seed 0 is searched once more (seed+10), kept only if both tasks certify; tasks "
        "whose PM spec would fall below 30 deg (or whose target would not be looser) are dropped")


def s0_specs(topo):
    t = ag.TOPOLOGIES[topo]["targets"]
    return [{"metric": "gain_db", "op": ">=", "value": float(t["gain_db"])},
            {"metric": "ugbw", "op": ">=", "value": float(t["ugbw"])},
            {"metric": "pm", "op": ">=", "value": 60.0},
            {"metric": "power", "op": "<=", "value": float(t["power"])},
            {"metric": "cmrr_db", "op": ">=", "value": float(-t["cmrr"])},
            {"metric": "settle", "op": "<=", "value": float(t["settle"])}]


def tb_for(topo):
    cl = ag.TOPOLOGIES[topo]["cl"]
    return {"cl": cl, "vcm_ratio": ag.VCM_RATIO, "step": 0.2, "tran_half": ag.default_tran_half(cl)}


def make_task(topo, specs, robust):
    cfg = ag.TOPOLOGIES[topo]
    name = ag.template_name(topo)
    tid = f"ag-{cfg['short']}" + ("-pvt" if robust else "")
    tb = tb_for(topo)
    task = {"id": tid, "family": ag.FAMILY, "robust": bool(robust), "tier": 3,
            "external": {"kind": "analoggym", "topology": topo},
            "sizing": {"template": name, "topology_source": "data/external/analoggym/spice_netlist (AnalogGym "
                                                            f"{ag.UPSTREAM['commit'][:7]}, BSD-3-Clause)",
                       "topology_digest": ag.topology_digest(topo),
                       "variables": [{"name": v.name, "lo": v.lo, "hi": v.hi, "log": v.log, "integer": v.integer}
                                     for v in T[name]["vars"]]},
            "specs": [dict(s) for s in specs], "tb": tb}
    task["nl_spec"] = nl_spec(task)
    return task


def nl_spec(task):
    topo = task["external"]["topology"]
    cfg = ag.TOPOLOGIES[topo]
    tb = task["tb"]
    bias = [v.name for v in T[task["sizing"]["template"]]["vars"] if v.name.startswith("CURRENT_")]
    parts = [f"Size the frozen AnalogGym three-stage operational amplifier `{topo}` ({cfg['doc']}) in the SkyWater "
             "SKY130 process (1.8 V devices, VDD = 1.8 V); only the listed device, compensation and bias parameters "
             "may change.",
             f"Operating conditions: load capacitance {tb['cl'] * 1e12:g} pF; input common mode 0.25 x VDD; the bias "
             f"current is an internal ideal source ({', '.join(bias)}); settling is measured for a "
             f"{tb['step']:g} V unity-gain follower step.",
             "Requirements: " + "; ".join(spec_phrase(s) for s in task["specs"]) + "."]
    if task.get("robust"):
        parts.append("All requirements must hold across process corners (tt, ff, ss, sf, fs), temperatures "
                     "-40/27/125 C and supply 1.62-1.98 V.")
    return " ".join(parts)


# ---------------------------------------------------------------------------------------------- search
def shaped(task):
    """Worst-condition violation plus dense shaping far from feasibility (search objective only).

    Beyond :func:`shaping_extra`, a design whose follower does not settle (``settle`` undefined, e.g.
    sustained oscillation) is ranked by its residual tail error so the search is not on a plateau.
    """
    specs = task["specs"]

    def fn(ev):
        if ev.status != "ok":
            return 50.0
        base = float(ev.score) if math.isfinite(ev.score) else 50.0
        extra = max([shaping_extra(specs, m) for m in ev.per_cond.values() if m] + [0.0])
        tail = max([m.get("_settle_err", 0.0) for m in ev.per_cond.values() if m and m.get("settle") is None] + [0.0])
        return base + 0.25 * extra + (0.25 * math.log1p(min(tail, 1e6)) if tail else 0.0)
    return fn


def search(task, x0, budget, conds, seed, sigma0):
    name = task["sizing"]["template"]
    vars_ = T[name]["vars"]
    archive = []
    res = run_cmaes(task, T[name]["build"], vars_, budget=budget, conds=conds, seed=seed, x0=x0, sigma0=sigma0,
                    workers=4, stop_on_pass=True, score_fn=shaped(task), archive=archive)
    return res, archive


def worst_values(task, ev):
    """Worst value of every spec metric over the evaluated conditions (None if undefined anywhere)."""
    out = {}
    for s in task["specs"]:
        vals = [m.get(s["metric"]) for m in ev.per_cond.values()]
        if not vals or any(v is None or (isinstance(v, float) and not math.isfinite(v)) for v in vals):
            out[s["metric"]] = None
        else:
            out[s["metric"]] = min(vals) if s["op"] == ">=" else max(vals)
    return out


def _sig_floor(v, digits=2):
    e = math.floor(math.log10(v)) - digits + 1
    return math.floor(v / 10 ** e + 1e-9) * 10 ** e


def _sig_ceil(v, digits=2):
    e = math.floor(math.log10(v)) - digits + 1
    return math.ceil(v / 10 ** e - 1e-9) * 10 ** e


def relaxed_target(spec, value):
    met, op = spec["metric"], spec["op"]
    if met.endswith("_db"):
        new = math.floor(value + 20 * math.log10(RELAX))
    elif met in LOG_METRICS:
        new = _sig_floor(value * RELAX) if op == ">=" else _sig_ceil(value / RELAX)
    else:   # degrees and other linear quantities
        new = math.floor(value * RELAX) if op == ">=" else math.ceil(value / RELAX)
    return float(f"{new:.6g}")


def relax(task, worst):
    """Relax only failing specs (per the rule); returns (new specs, list of relaxations) or (None, reason)."""
    from spectra.sim.evaluate import violation
    specs, changes = [], []
    for s in task["specs"]:
        v = worst.get(s["metric"])
        if v is None:
            return None, f"{s['metric']} undefined at some condition"
        if violation(s, v) == 0.0:
            specs.append(dict(s))
            continue
        new = relaxed_target(s, v)
        if (s["op"] == ">=" and new > v) or (s["op"] == "<=" and new < v):
            return None, f"{s['metric']} value {v:.4g} cannot be relaxed by the 0.9x rule"
        if s["metric"] == "pm" and new < PM_FLOOR:
            return None, f"pm would relax to {new:g} deg, below the {PM_FLOOR:g} deg floor"
        specs.append({**s, "value": new})
        changes.append({"metric": s["metric"], "op": s["op"], "from": s["value"], "to": new, "certificate_value": v})
    return specs, changes


def task_ok(rec):
    """Assembly-time re-check of the rule's floors on a stored record (also covers records of earlier runs)."""
    return rec is not None and all(s["value"] >= PM_FLOOR for s in rec["task"]["specs"] if s["metric"] == "pm")


def certify_topology(topo, args, log, seed=0):
    t0 = time.time()
    name = ag.template_name(topo)
    out = {"topology": topo, "template": name, "n_vars": len(T[name]["vars"]), "yaml": ag.TOPOLOGIES[topo]["yaml"], "seed": seed}
    s0 = s0_specs(topo)
    # ---- nominal: CMA-ES from the box midpoint on the full spec set, then a narrower restart from its best
    task_full = make_task(topo, s0, robust=False)
    r1, _ = search(task_full, None, min(args.stage1_budget, args.tt_budget), [NOMINAL], seed, 0.3)
    passed1 = r1.best_eval is not None and r1.best_eval.passed
    log(f"{topo}: stage 1 {r1.n_evals} evals, best {r1.best_score:.3f}, pass={passed1}")
    x_best = r1.best_x
    left = args.tt_budget - r1.n_evals
    r2 = None
    if not passed1 and left >= 8 and x_best:
        r2, _ = search(task_full, x_best, left, [NOMINAL], seed + 1, 0.15)
        log(f"{topo}: stage 2 {r2.n_evals} evals, best {r2.best_score:.3f}, pass={r2.best_eval is not None and r2.best_eval.passed}")
    # certificate candidate = best full-spec design (re-evaluated, deterministic)
    cands = [x for x in (r2.best_x if r2 else None, x_best) if x]
    best_x, best_ev = None, None
    for x in cands:
        ev = evaluate(task_full, T[name]["build"](x), keep_ops=False)
        if ev.status == "ok" and (best_ev is None or ev.score < best_ev.score):
            best_x, best_ev = x, ev
    out["tt_evals"] = r1.n_evals + (r2.n_evals if r2 else 0)
    if best_ev is None:
        out["dropped"] = "no simulatable design found"
        return out
    specs_tt, changes_tt = relax(task_full, worst_values(task_full, best_ev))
    if specs_tt is None:
        out["dropped"] = f"nominal: {changes_tt}"
        return out
    task_tt = make_task(topo, specs_tt, robust=False)
    ev = evaluate(task_tt, T[name]["build"](best_x), keep_ops=False)
    if not ev.passed:
        out["dropped"] = "nominal certificate does not pass the relaxed specs"
        return out
    out["nominal"] = {"task": task_tt, "x": best_x, "relaxed": changes_tt, "metrics": ev.per_cond[cond_name(NOMINAL)]}
    log(f"{topo}: nominal certified ({len(changes_tt)} relaxed) score0={best_ev.score:.3f}")
    # ---- robust
    task_r = make_task(topo, specs_tt, robust=True)
    build = T[name]["build"]
    ev45 = evaluate(task_r, build(best_x), conds=PVT, keep_ops=False)
    pool = [(best_x, ev45)]
    pvt_evals = len(PVT)
    if not ev45.passed:
        viol = sorted(((sum(v[2] for v in ev45.checks[cond_name(c)].values()), i) for i, c in enumerate(PVT)), reverse=True)
        hard = [NOMINAL] + [PVT[i] for _, i in viol if PVT[i] is not NOMINAL][:3]
        n_cand = max(8, args.pvt_budget // len(hard))
        r3, _ = search(task_r, best_x, n_cand, hard, seed + 2, 0.15)
        pvt_evals += r3.n_evals * len(hard)
        if r3.best_x:
            evr = evaluate(task_r, build(r3.best_x), conds=PVT, keep_ops=False)
            pvt_evals += len(PVT)
            pool.append((r3.best_x, evr))
        log(f"{topo}: robust search {r3.n_evals}x{len(hard)} on {[cond_name(c) for c in hard]}, best45 "
            f"{min(e.score for _, e in pool):.3f}")
    pool = [p for p in pool if p[1].status == "ok"]
    pool.sort(key=lambda p: (any(v is None for v in worst_values(task_r, p[1]).values()), p[1].score))
    x_r, ev_r = pool[0]
    specs_r, changes_r = relax(task_r, worst_values(task_r, ev_r))
    out["pvt_evals"] = pvt_evals
    if specs_r is None:
        out["dropped_robust"] = f"robust: {changes_r}"
    else:
        task_r2 = make_task(topo, specs_r, robust=True)
        evc = evaluate(task_r2, build(x_r), conds=PVT, keep_ops=False)
        if evc.passed:
            out["robust"] = {"task": task_r2, "x": x_r, "relaxed": changes_r,
                             "worst": worst_values(task_r2, evc), "same_as_nominal": x_r is best_x}
            log(f"{topo}: robust certified ({len(changes_r)} relaxed)")
        else:
            out["dropped_robust"] = "robust certificate does not pass the relaxed specs"
    if "dropped_robust" in out:
        log(f"{topo}: robust task dropped ({out['dropped_robust']})")
    out["seconds"] = round(time.time() - t0, 1)
    return out


def _complete(res):
    return bool(res) and task_ok(res.get("nominal")) and task_ok(res.get("robust"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--topologies", default="")
    ap.add_argument("--work", default=str(ROOT / "runs" / "analoggym_build"))
    ap.add_argument("--tt-budget", type=int, default=600)
    ap.add_argument("--stage1-budget", type=int, default=400)
    ap.add_argument("--pvt-budget", type=int, default=200)
    ap.add_argument("--parallel", type=int, default=2)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--assemble-only", action="store_true")
    ap.add_argument("--no-retry", dest="retry", action="store_false",
                    help="do not run the second search for topologies whose robust task was dropped")
    args = ap.parse_args()
    topos = [t for t in args.topologies.split(",") if t] or list(ag.TOPOLOGIES)
    work = Path(args.work)
    work.mkdir(parents=True, exist_ok=True)

    def log(msg):
        print(time.strftime("%H:%M:%S"), msg, flush=True)

    def attempt(topo, seed, suffix):
        fp = work / f"{topo}{suffix}.json"
        if fp.exists():
            return json.loads(fp.read_text())
        res = certify_topology(topo, args, log, seed)
        fp.write_text(json.dumps(res, default=float, indent=1))
        return res

    def one(topo):
        res = attempt(topo, args.seed, "")
        if not _complete(res) and args.retry:
            attempt(topo, args.seed + RETRY_OFFSET, ".retry")
        return res

    def pick(topo):
        """Seed-0 record unless it misses a task and the retry certifies both (rule step 6)."""
        first = json.loads((work / f"{topo}.json").read_text()) if (work / f"{topo}.json").exists() else None
        fp2 = work / f"{topo}.retry.json"
        second = json.loads(fp2.read_text()) if fp2.exists() else None
        chosen = second if (not _complete(first) and _complete(second)) else first
        attempts = [{"seed": r.get("seed"), "nominal": "nominal" in r, "robust": "robust" in r,
                     "dropped": r.get("dropped") or r.get("dropped_robust")} for r in (first, second) if r]
        return chosen, attempts

    if not args.assemble_only:
        with ThreadPoolExecutor(max_workers=args.parallel) as ex:
            list(ex.map(one, topos))
    rows, certs = [], {"schema": "spectra-analoggym-certificates/v1", "spec_rule": RULE,
                       "upstream": ag.UPSTREAM, "targets_source": ag.OPT_UPSTREAM,
                       "skipped_topologies": ag.SKIPPED, "tasks": {}, "dropped": {}}
    for topo in ag.TOPOLOGIES:
        res, attempts = pick(topo)
        if res is None:
            continue
        for kind, n_conds in (("nominal", 1), ("robust", len(PVT))):
            rec = res.get(kind)
            if not rec:
                certs["dropped"][f"{topo}:{kind}"] = res.get("dropped" if kind == "nominal" else "dropped_robust",
                                                            res.get("dropped", "not certified"))
                continue
            if not task_ok(rec):
                certs["dropped"][f"{topo}:{kind}"] = f"pm spec below the {PM_FLOOR:g} deg floor"
                continue
            task = rec["task"]
            rows.append(task)
            certs["tasks"][task["id"]] = {
                "topology": topo, "template": task["sizing"]["template"], "certificate": {"x": rec["x"], "conditions": n_conds},
                "targets_yaml": res["yaml"], "relaxed": rec["relaxed"],
                ("worst_metrics" if kind == "robust" else "tt_metrics"): rec.get("worst") if kind == "robust" else rec["metrics"],
                "search": {"tt_evals": res.get("tt_evals"), "pvt_condition_evals": res.get("pvt_evals") if kind == "robust" else None,
                           "seed": res.get("seed", args.seed), "attempts": attempts}}
    order = {t: i for i, t in enumerate(ag.TOPOLOGIES)}
    rows.sort(key=lambda t: (order[t["external"]["topology"]], t["robust"]))
    TASKS_OUT.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    CERTS_OUT.write_text(json.dumps(certs, indent=1, sort_keys=True, default=float) + "\n")
    print(f"wrote {len(rows)} tasks to {TASKS_OUT} and certificates to {CERTS_OUT}")


if __name__ == "__main__":
    main()
