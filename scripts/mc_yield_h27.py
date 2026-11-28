"""Post-hoc Pelgrom mismatch Monte Carlo of PVT-closed designs (held-out suite).

For every method, every robust task and the given seeds, the final netlist of a cell whose independent
verifier passed all 45 conditions is simulated at TT/27 C with N mismatch samples (agauss on the PDK
Pelgrom slopes, one `.option seed` per sample).  Yield = fraction of samples meeting every specification.

  PYTHONPATH=. python3 scripts/mc_yield_h27.py --exp H27_FIX --tasks data/bench/heldout_sizing_tasks.jsonl \
      --methods spectra,anaflow,autosizer --seeds 0 --n 100 --out results/h27_fix_mc_yield.json
"""
from __future__ import annotations

import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from spectra.paths import ROOT
from spectra.sim.evaluate import MC, evaluate


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp", required=True)
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--methods", required=True)
    ap.add_argument("--seeds", default="0")
    ap.add_argument("--model", default="claude-sonnet-5-5")
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    tasks = {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / a.tasks) if l.strip()}
    outp = ROOT / a.out
    out = json.loads(outp.read_text()) if outp.exists() else {"n_samples": a.n, "yield": {}}
    jobs = []
    for m in a.methods.split(","):
        for s in [int(x) for x in a.seeds.split(",")]:
            for tid, t in tasks.items():
                if not t.get("robust"):
                    continue
                p = ROOT / "results" / "raw" / a.exp / f"{m}@{a.model}" / tid / f"s{s}.json"
                if not p.exists():
                    continue
                r = json.loads(p.read_text())
                if not r.get("verify", {}).get("pvt_pass") or not r.get("final_netlist"):
                    continue
                key = f"{tid}/s{s}"
                if key in out["yield"].get(m, {}):
                    continue
                jobs.append((m, key, t, r["final_netlist"]))
    print(len(jobs), "designs", flush=True)

    def one(j):
        m, key, t, net = j
        ev = evaluate(t, net, conds=MC[:a.n])
        ok = [all(v[1] for v in chk.values()) for chk in ev.checks.values()]
        return m, key, sum(ok) / a.n

    with ThreadPoolExecutor(2) as ex:
        for m, key, y in ex.map(one, jobs):
            out["yield"].setdefault(m, {})[key] = y
            outp.write_text(json.dumps(out, indent=1))
            print(m, key, f"yield={y:.2f}", flush=True)
    summary = {m: {"designs": len(v), "mean_yield": sum(v.values()) / len(v) if v else None,
                   "ge90": sum(1 for y in v.values() if y >= 0.9)} for m, v in out["yield"].items()}
    out["summary"] = summary
    outp.write_text(json.dumps(out, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
