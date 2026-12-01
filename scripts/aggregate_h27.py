"""Aggregate every SPECTRA-Bench-H matrix with the pre-registered procedure and collect compute totals.

  PYTHONPATH=. python3 scripts/aggregate_h27.py

Writes results/h27_<name>_summary.{json,md} for each matrix below and results/h27_compute_totals.json, then
scripts/c27_numbers.py turns them into LaTeX macros.  Ablation rows are paired with the main-matrix SPECTRA cells
of the same seeds.  Backbone matrices compare rows under one backbone on seed 0; bb_*_sonnet restrict the main
matrices to seed 0 and the backbone-study methods, so the backbone table compares one seed with one seed.
A missing task file of a pre-registered matrix is an error; rows with fewer cells than expected are listed in a
warning (and c27_numbers.py prints their macros as ?? unless --allow-incomplete).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from scripts.aggregate_c27 import load_tasks, summarize, to_markdown
from spectra.paths import ROOT
from spectra.sim.evaluate import PVT

B = ROOT / "data" / "bench"
RAW = ROOT / "results" / "raw"
OUT = ROOT / "results"
SIZ, E2E, ROB = str(B / "heldout_sizing_tasks.jsonl"), str(B / "heldout_tasks.jsonl"), str(B / "heldout_sizing_robust.jsonl")
FT_ROWS = "spectra,analogcoder,ado_llm,anaflow,artisan,autosizer,atlas,glova,classical_tpe,classical_cmaes"
FT_NAT_ROWS = ("spectra:H27_FIX," +
               ",".join(f"{m}:H27_FIX/H27_NATPVT" for m in FT_ROWS.split(",")[1:]))
E2E_ROWS = "spectra,direct,genbo,amsgen,spectra_min"
SONNET, HAIKU, OPUS = "claude-sonnet-5-5", "claude-haiku-5-5", "claude-opus-5-5"

MATRICES = {
    "fix": dict(exp="H27_FIX", tasks=SIZ, methods=FT_ROWS, seeds="0,1,2", model=SONNET),
    "fix_nat": dict(exp="H27_NATPVT", tasks=SIZ, methods=FT_NAT_ROWS, seeds="0,1", model=SONNET, derived=True),
    "e2e": dict(exp="H27_E2E", tasks=E2E, methods=E2E_ROWS, seeds="0,1,2", model=SONNET),
    "fixabl_a": dict(exp="H27_FIXABL_A", tasks=SIZ, seeds="0,1", model=SONNET,
                     methods="spectra:H27_FIX,spectra_nointent,spectra_nodiag,spectra_noknow,spectra_norefine,"
                             "spectra_nopolish"),
    "fixabl_p": dict(exp="H27_FIXABL_P", tasks=ROB, seeds="0,1", model=SONNET,
                     methods="spectra:H27_FIX,spectra_noguard,spectra_randorder,spectra_noforecast,"
                             "spectra_pvt_fixed3,spectra_pvt_fullgrid"),
    # Addendum D: the same fixed-topology ablations at seeds 0-2 (seed 2 added after the first external review).
    "fixabl_a3": dict(exp="H27_FIXABL_A", tasks=SIZ, seeds="0,1,2", model=SONNET,
                      methods="spectra:H27_FIX,spectra_nointent,spectra_nodiag,spectra_noknow,spectra_norefine,"
                              "spectra_nopolish"),
    "fixabl_p3": dict(exp="H27_FIXABL_P", tasks=ROB, seeds="0,1,2", model=SONNET,
                      methods="spectra:H27_FIX,spectra_noguard,spectra_randorder,spectra_noforecast,"
                              "spectra_pvt_fixed3,spectra_pvt_fullgrid"),
    # Addendum E: corner exchange against every static or gated protocol (own Holm family of four comparators).
    "fixabl_pE": dict(exp="H27_FIXABL_P", tasks=ROB, seeds="0,1,2", model=SONNET,
                      methods="spectra:H27_FIX,spectra_pvt_fixed3,spectra_pvt_classic5,spectra_pvt_ttgate,"
                              "spectra_pvt_fullgrid"),
    # Addendum D: uniform random search as a difficulty floor, outside the pre-registered Holm family.
    "fix_floor": dict(exp="H27_FIX", tasks=SIZ, seeds="0,1,2", model=SONNET, methods="spectra,classical_random"),
    "e2eabl": dict(exp="H27_E2EABL", tasks=E2E, seeds="0", model=SONNET,
                   methods="spectra:H27_E2E,spectra_nointent,spectra_nodiag,spectra_norefine,spectra_noknow,"
                           "spectra_pvt_adaptive"),
    "bb_ft_haiku": dict(exp="H27_BB_FT", tasks=SIZ, seeds="0", model=HAIKU, methods="spectra,anaflow,autosizer"),
    "bb_ft_opus": dict(exp="H27_BB_FT", tasks=SIZ, seeds="0", model=OPUS, methods="spectra,anaflow,autosizer"),
    "bb_e2e_haiku": dict(exp="H27_BB_E2E", tasks=E2E, seeds="0", model=HAIKU, methods="spectra,direct"),
    "bb_e2e_opus": dict(exp="H27_BB_E2E", tasks=E2E, seeds="0", model=OPUS, methods="spectra,direct"),
    "bb_ft_sonnet": dict(exp="H27_FIX", tasks=SIZ, seeds="0", model=SONNET, methods="spectra,anaflow,autosizer"),
    "bb_e2e_sonnet": dict(exp="H27_E2E", tasks=E2E, seeds="0", model=SONNET, methods="spectra,direct"),
    # Third-party transfer suite (AnalogGym testbenches and topologies, added after the freeze); summarized with the
    # same procedure but kept out of the held-out compute totals, which cover the pre-registered matrices only.
    # The table's SPECTRA row runs with the syntax-tree sandbox check (AG_FIX_AST, docs/EVALUATION_PROTOCOL.md);
    # ag_fix_regex is the same comparison with the default-check SPECTRA cells of AG_FIX, for the appendix.
    "ag_fix": dict(exp="AG_FIX", tasks=str(B / "analoggym_sizing_tasks.jsonl"), seeds="0,1,2", model=SONNET,
                   methods="spectra:AG_FIX_AST," + FT_ROWS.split(",", 1)[1], transfer=True),
    "ag_fix_regex": dict(exp="AG_FIX", tasks=str(B / "analoggym_sizing_tasks.jsonl"), methods=FT_ROWS, seeds="0,1,2",
                         model=SONNET, transfer=True),
}


def verify_units(r):
    """Condition units the out-of-loop verifier simulated for a cell (not charged to the method's budget): one TT
    condition when it simulated anything (verify.n_sims > 0), plus the full PVT grid on robust tasks."""
    v = r.get("verify") or {}
    if not (v.get("n_sims") or 0):
        return 0
    return 1 + (len(PVT) if "pvt_pass" in v else 0)


def compute_totals(transfer=False):
    sel = [m for m in MATRICES.values() if not m.get("derived") and bool(m.get("transfer")) == transfer]
    exps = sorted({m["exp"] for m in sel} | {x.split(":", 1)[1] for m in sel for x in m["methods"].split(",") if ":" in x})
    cells = calls = tokens = sims = vsims = vjobs = 0
    wall = 0.0
    for exp in exps:
        for p in (RAW / exp).glob("*/*/s*.json"):
            try:
                r = json.loads(p.read_text())
            except (OSError, json.JSONDecodeError):
                continue
            cells += 1
            calls += r.get("calls") or 0
            tokens += (r.get("tokens_in") or 0) + (r.get("tokens_out") or 0)
            sims += r.get("sims") or 0
            vsims += verify_units(r)
            vjobs += (r.get("verify") or {}).get("n_sims") or 0
            wall += r.get("wall_seconds") or 0.0
    return dict(experiments=exps, cells=cells, calls=calls, tokens=tokens, sims=sims + vsims, sims_search=sims,
                sims_verify=vsims, verify_tt_ngspice_jobs=vjobs, wall_hours=wall / 3600,
                note=f"cells of results/raw/{{{','.join(exps)}}} only ("
                     + ("the AnalogGym transfer suite; " if transfer else "no dev, pilot, Monte Carlo or transfer runs; ")
                     + "sims = budget-charged condition units (sims_search) + verifier condition units (sims_verify: "
                     f"1 TT + {len(PVT)} PVT per robust cell, from verify.n_sims); verify_tt_ngspice_jobs = sum of "
                     "verify.n_sims (TT testbench runs; PVT runs are not recorded per job); wall_hours = per-cell "
                     "wall-clock (SPECTRA and its variants batch 4 simulations in parallel, baseline rows simulate one "
                     "candidate at a time; cells record no simulator-seconds)")


def main():
    missing = [f"{name}: {m['tasks']}" for name, m in MATRICES.items() if not Path(m["tasks"]).exists()]
    if missing:
        raise FileNotFoundError("task file of a pre-registered matrix is missing (run scripts/build_heldout.py "
                                "--merge first): " + "; ".join(missing))
    out, incomplete = {}, []
    for name, m in MATRICES.items():
        tasks = load_tasks([m["tasks"]])
        s = summarize(m["exp"], tasks, m["methods"].split(","), [int(x) for x in m["seeds"].split(",")],
                      m["model"], "spectra")
        if not any(r["cells"] for r in s["rows"].values()):
            print(f"WARNING: matrix {name} ({m['exp']}, {m['model']}) has no cells yet; no summary written",
                  file=sys.stderr)
            continue
        base = OUT / f"h27_{name}_summary"
        base.with_suffix(".json").write_text(json.dumps(s, indent=1, default=float))
        base.with_suffix(".md").write_text(to_markdown(s, f"{m['exp']} ({m['model']})"))
        out[name] = {k: (r["cells"], r["closure"]) for k, r in s["rows"].items()}
        incomplete += [f"{name}/{k}: {r['cells']}/{r['expected']} cells" for k, r in s["rows"].items()
                       if not r["complete"]]
        print(name, {k: f"{v[0]} cells, closure {v[1]}" for k, v in out[name].items()})
    tot = compute_totals()
    (OUT / "h27_compute_totals.json").write_text(json.dumps(tot, indent=1))
    (OUT / "ag_compute_totals.json").write_text(json.dumps(compute_totals(transfer=True), indent=1))
    print("totals", tot)
    if incomplete:
        bar = "!" * 100
        print(f"\n{bar}\nWARNING: {len(incomplete)} INCOMPLETE ROWS (cells < expected). Their point estimates use "
              "fewer cells than the other rows; c27_numbers.py prints their macros as ?? unless --allow-incomplete.\n  "
              + "\n  ".join(incomplete) + f"\n{bar}", file=sys.stderr)


if __name__ == "__main__":
    main()
