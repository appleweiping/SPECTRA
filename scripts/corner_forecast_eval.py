"""E6: accuracy of the factorized corner-shift forecast and cost of the separation oracle.

For every TT-passing design of a robust task found in the given raw experiment
directories, the full 45-condition grid is simulated once (outside any method
budget).  Then, for k observed non-TT corners, the corner-shift model is fitted
from those corners only and used to rank the held-out corners.  Reported:

* Spearman rank correlation between forecast and simulated violation on the
  held-out corners;
* recall of the true worst held-out corner within the forecast top-3;
* corners simulated until the first failing corner is found under three
  orders: forecast-risk order (oracle used by SPECTRA), designer prior order,
  and random order (mean over 20 permutations).

Usage:
  PYTHONPATH=. python3 scripts/corner_forecast_eval.py --raw results/raw/C27_FIX36 \
      --tasks data/bench/paper_sizing_tasks.jsonl --out results/corner_forecast_eval.json
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

import numpy as np

from spectra.opt.pvt import CornerShiftModel, prior_risk
from spectra.sim.evaluate import NOMINAL, PVT, cond_name, evaluate


def _spearman(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 3 or np.all(a == a[0]) or np.all(b == b[0]):
        return None
    ra = np.argsort(np.argsort(a)); rb = np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])


def _first_fail(order, fails):
    for i, c in enumerate(order):
        if cond_name(c) in fails:
            return i + 1
    return len(order)


def analyse(task, netlist, ks=(2, 4, 8), seed=0):
    ev = evaluate(task, netlist, conds=PVT)
    if ev.status != "ok":
        return None
    tt = ev.per_cond.get(cond_name(NOMINAL))
    if not tt or not all(v[1] for v in ev.checks[cond_name(NOMINAL)].values()):
        return None
    viol = {cond_name(c): sum(v[2] for v in ev.checks[cond_name(c)].values()) for c in PVT}
    fails = {n for n, v in viol.items() if v > 0}
    others = [c for c in PVT if cond_name(c) != cond_name(NOMINAL)]
    rng = random.Random(seed)
    out = {"n_fail": len(fails), "pvt_pass": not fails, "by_k": {}}
    prior_order = sorted(others, key=lambda c: -prior_risk(c))
    out["prior_first_fail"] = _first_fail(prior_order, fails) if fails else None
    rand = [_first_fail(rng.sample(others, len(others)), fails) for _ in range(20)] if fails else []
    out["random_first_fail"] = float(np.mean(rand)) if rand else None
    for k in ks:
        rows = []
        for rep in range(5):
            obs = rng.sample(prior_order[:12], min(k, 12))
            model = CornerShiftModel(task.get("specs", []))
            for c in obs:
                model.observe(tt, c, ev.per_cond[cond_name(c)])
            held = [c for c in others if c not in obs]
            pred = [model.predict_violation(tt, c) for c in held]
            true = [viol[cond_name(c)] for c in held]
            rho = _spearman(pred, true)
            order = [c for _, c in sorted(zip(pred, held), key=lambda t: (-t[0], -prior_risk(t[1])))]
            prior_held = [c for c in prior_order if c in held]
            held_fails = {cond_name(c) for c in held} & fails
            worst = max(held, key=lambda c: viol[cond_name(c)])
            rows.append({"rho": rho,
                         "top3_worst": cond_name(worst) in {cond_name(c) for c in order[:3]} if held_fails else None,
                         "forecast_first_fail": _first_fail(order, held_fails) if held_fails else None,
                         "observed_fail": len({cond_name(c) for c in obs} & fails),
                         # how often the forecast changes what the oracle simulates first (its first batch of 4)
                         "first_batch_differs": {cond_name(c) for c in order[:4]} != {cond_name(c) for c in prior_held[:4]},
                         "forecast_all_zero": bool(all(v <= 0 for v in pred)),
                         "prior_first_fail_held": _first_fail(prior_held, held_fails) if held_fails else None})
        out["by_k"][k] = rows
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", nargs="+", required=True)
    ap.add_argument("--tasks", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max", type=int, default=60)
    a = ap.parse_args()
    tasks = {}
    for f in a.tasks:
        for line in open(f):
            if line.strip():
                t = json.loads(line)
                tasks[t["id"]] = t
    designs = []
    for root in a.raw:
        for p in sorted(Path(root).glob("*/*/s*.json")):
            rec = json.loads(p.read_text())
            tid = p.parent.name
            t = tasks.get(tid)
            if not t or not t.get("robust"):
                continue
            v = rec.get("verify", {})
            if v.get("tt_pass") and rec.get("final_netlist"):
                designs.append((str(p), t, rec["final_netlist"]))
    # one design per task first (rows in a seeded random order), then further designs round-robin over tasks,
    # so the sample covers the robust tasks instead of the first rows in path order
    rng = random.Random(0)
    rng.shuffle(designs)
    by_task = {}
    for d in designs:
        by_task.setdefault(d[1]["id"], []).append(d)
    picked, depth = [], 0
    while len(picked) < a.max and any(len(v) > depth for v in by_task.values()):
        for tid in sorted(by_task):
            if len(by_task[tid]) > depth and len(picked) < a.max:
                picked.append(by_task[tid][depth])
        depth += 1
    designs = picked
    results = []
    for path, t, net in designs:
        r = analyse(t, net)
        if r is not None:
            r["source"] = path
            r["task"] = t["id"]
            results.append(r)
            print(path, r["n_fail"], r.get("prior_first_fail"), flush=True)
    summary = {}
    for k in (2, 4, 8):
        rhos = [x["rho"] for r in results for x in r["by_k"][k] if x["rho"] is not None]
        ff = [x["forecast_first_fail"] for r in results for x in r["by_k"][k] if x["forecast_first_fail"] is not None]
        t3 = [x["top3_worst"] for r in results for x in r["by_k"][k] if x["top3_worst"] is not None]
        diff = [x["first_batch_differs"] for r in results for x in r["by_k"][k]]
        zero = [x["forecast_all_zero"] for r in results for x in r["by_k"][k]]
        pff = [x["prior_first_fail_held"] for r in results for x in r["by_k"][k] if x["prior_first_fail_held"] is not None]
        summary[k] = {"median_rho": float(np.median(rhos)) if rhos else None, "n": len(rhos),
                      "first_batch_differs_frac": float(np.mean(diff)) if diff else None,
                      "forecast_all_zero_frac": float(np.mean(zero)) if zero else None,
                      "mean_prior_first_fail_same_held": float(np.mean(pff)) if pff else None,
                      "mean_forecast_first_fail": float(np.mean(ff)) if ff else None,
                      "top3_worst_recall": float(np.mean(t3)) if t3 else None}
    pf = [r["prior_first_fail"] for r in results if r["prior_first_fail"] is not None]
    rf = [r["random_first_fail"] for r in results if r["random_first_fail"] is not None]
    summary["prior_first_fail_mean"] = float(np.mean(pf)) if pf else None
    summary["random_first_fail_mean"] = float(np.mean(rf)) if rf else None
    summary["n_designs"] = len(results)
    summary["n_pvt_fail_designs"] = sum(1 for r in results if r["n_fail"])
    Path(a.out).write_text(json.dumps({"summary": summary, "designs": results}, indent=1, default=float))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
