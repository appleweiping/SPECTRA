"""Aggregate every SPECTRA-Bench-H matrix with the pre-registered procedure and collect compute totals.

  PYTHONPATH=. python3 scripts/aggregate_h27.py

Writes results/h27_<name>_summary.{json,md} for each matrix below and results/h27_extra_numbers.json
(compute totals and best-baseline macros), then scripts/c27_numbers.py turns them into LaTeX macros.
Ablation and backbone rows are paired with the main-matrix SPECTRA cells of the same seeds.
"""
from __future__ import annotations

import json
from pathlib import Path

from scripts.aggregate_c27 import load_tasks, summarize, to_markdown
from spectra.paths import ROOT

B = ROOT / "data" / "bench"
SIZ, E2E, ROB = str(B / "heldout_sizing_tasks.jsonl"), str(B / "heldout_tasks.jsonl"), str(B / "heldout_sizing_robust.jsonl")
FT_ROWS = "spectra,analogcoder,ado_llm,anaflow,artisan,autosizer,atlas,glova,classical_tpe,classical_cmaes"
E2E_ROWS = "spectra,direct,genbo,amsgen,spectra_min"
SONNET, HAIKU, OPUS = "claude-sonnet-5-5", "claude-haiku-5-5", "claude-opus-5-5"

MATRICES = {
    "fix": dict(exp="H27_FIX", tasks=SIZ, methods=FT_ROWS, seeds="0,1,2", model=SONNET),
    "e2e": dict(exp="H27_E2E", tasks=E2E, methods=E2E_ROWS, seeds="0,1,2", model=SONNET),
    "fixabl_a": dict(exp="H27_FIXABL_A", tasks=SIZ, seeds="0,1", model=SONNET,
                     methods="spectra:H27_FIX,spectra_nointent,spectra_nodiag,spectra_noknow,spectra_norefine,"
                             "spectra_nopolish"),
    "fixabl_p": dict(exp="H27_FIXABL_P", tasks=ROB, seeds="0,1", model=SONNET,
                     methods="spectra:H27_FIX,spectra_noguard,spectra_randorder,spectra_noforecast,"
                             "spectra_pvt_fixed3,spectra_pvt_fullgrid"),
    "e2eabl": dict(exp="H27_E2EABL", tasks=E2E, seeds="0", model=SONNET,
                   methods="spectra:H27_E2E,spectra_nointent,spectra_nodiag,spectra_norefine,spectra_noknow,"
                           "spectra_pvt_adaptive"),
    "bb_ft_haiku": dict(exp="H27_BB_FT", tasks=SIZ, seeds="0", model=HAIKU, methods="spectra,anaflow,autosizer"),
    "bb_ft_opus": dict(exp="H27_BB_FT", tasks=SIZ, seeds="0", model=OPUS, methods="spectra,anaflow,autosizer"),
    "bb_e2e_haiku": dict(exp="H27_BB_E2E", tasks=E2E, seeds="0", model=HAIKU, methods="spectra,direct"),
    "bb_e2e_opus": dict(exp="H27_BB_E2E", tasks=E2E, seeds="0", model=OPUS, methods="spectra,direct"),
}


def compute_totals():
    cells = calls = tokens = sims = 0
    wall = 0.0
    for exp in sorted({m["exp"] for m in MATRICES.values()}):
        for p in (ROOT / "results" / "raw" / exp).glob("*/*/s*.json"):
            try:
                r = json.loads(p.read_text())
            except (OSError, json.JSONDecodeError):
                continue
            cells += 1
            calls += r.get("calls") or 0
            tokens += (r.get("tokens_in") or 0) + (r.get("tokens_out") or 0)
            sims += r.get("sims") or 0
            wall += r.get("wall_seconds") or 0.0
    return dict(cells=cells, calls=calls, tokens=tokens, sims=sims, wall_hours=wall / 3600)


def main():
    out = {}
    for name, m in MATRICES.items():
        if not Path(m["tasks"]).exists():
            continue
        tasks = load_tasks([m["tasks"]])
        s = summarize(m["exp"], tasks, m["methods"].split(","), [int(x) for x in m["seeds"].split(",")],
                      m["model"], "spectra")
        if not any(r["cells"] for r in s["rows"].values()):
            continue
        base = ROOT / "results" / f"h27_{name}_summary"
        base.with_suffix(".json").write_text(json.dumps(s, indent=1, default=float))
        base.with_suffix(".md").write_text(to_markdown(s, f"{m['exp']} ({m['model']})"))
        out[name] = {k: (r["cells"], r["closure"]) for k, r in s["rows"].items()}
        print(name, {k: f"{v[0]} cells, closure {v[1]}" for k, v in out[name].items()})
    tot = compute_totals()
    (ROOT / "results" / "h27_compute_totals.json").write_text(json.dumps(tot, indent=1))
    print("totals", tot)


if __name__ == "__main__":
    main()
