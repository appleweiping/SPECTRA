"""Cross-protocol corner-management study (docs/EVALUATION_PROTOCOL.md): method x corner protocol on robust held-out tasks.

  PYTHONPATH=. python3 scripts/protocol_study.py

For each external fixed-topology row, PVT closure under the shared corner exchange (its H27_FIX cells) is paired
with closure under the fixed screening set (its H27_NATPVT cells), on the robust held-out tasks and seeds 0-1;
SPECTRA's own pair is SPECTRA (H27_FIX) versus spectra_pvt_fixed3 (H27_FIXABL_P).  Per-task closure rates (mean over
seeds) are compared with the exact two-sided Wilcoxon signed-rank test of aggregate_c27 and Holm-adjusted over the
rows.  Writes results/protocol_study.json and paper/shared/tables/protocol_study.tex; a row with missing cells is
reported with its cell count and left out of the tests (?? in the table) unless --allow-incomplete.
"""
from __future__ import annotations

import argparse
import json
from fractions import Fraction

import numpy as np

from scripts.aggregate_c27 import closure, holm, load_tasks, record, template_ci, wilcoxon_signed_rank
from spectra.paths import ROOT

ROB = ROOT / "data" / "bench" / "heldout_sizing_robust.jsonl"
MODEL = "claude-sonnet-5-5"
SEEDS = (0, 1)
# Inner-loop numerical searchers evaluated for plug-and-play corner-protocol transfer (AnalogCoder-style has no
# inner-loop numerical optimizer and proposes <=12 direct LLM points total, so it is recorded separately in JSON).
ROWS = ["ado_llm", "anaflow", "artisan", "autosizer", "atlas", "glova", "classical_tpe", "classical_cmaes"]
ALL_EXT_ROWS = ["analogcoder", *ROWS]
NAME = {"spectra": r"\sys (ours)", "analogcoder": "AnalogCoder-style", "ado_llm": "ADO-LLM-style",
        "anaflow": "AnaFlow-style", "artisan": "Artisan-style", "autosizer": "AutoSizer-style",
        "atlas": "ATLAS-style", "glova": "GLOVA-style", "classical_tpe": "TPE", "classical_cmaes": "CMA-ES"}
PAIRS = {"spectra": (("H27_FIX", "spectra"), ("H27_FIXABL_P", "spectra_pvt_fixed3"))}
PAIRS.update({m: (("H27_FIX", m), ("H27_NATPVT", m)) for m in ROWS})
EXTRA_PAIRS = {"analogcoder": (("H27_FIX", "analogcoder"), ("H27_NATPVT", "analogcoder"))}
# Full-grid arm (Addendum D): SPECTRA's spectra_pvt_fullgrid ablation and the H27_NATFULL rows.
FULL = {"spectra": ("H27_FIXABL_P", "spectra_pvt_fullgrid"), "classical_tpe": ("H27_NATFULL", "classical_tpe"),
        "anaflow": ("H27_NATFULL", "anaflow")}
# Addendum E: industrial five-corner set and TT-gated full verification (verified violations scored).
CLASSIC = {"spectra": ("H27_FIXABL_P", "spectra_pvt_classic5"),
           **{m: ("H27_NATCLASSIC", m) for m in ("glova", "ado_llm", "classical_tpe")}}
TTGATE = {"spectra": ("H27_FIXABL_P", "spectra_pvt_ttgate"),
          **{m: ("H27_NATTTGATE", m) for m in ("glova", "ado_llm", "classical_tpe")}}


def cells(tasks, exp, method):
    out, units = {}, {}
    for tid, t in tasks.items():
        for s in SEEDS:
            r = record(exp, method, MODEL, tid, s)
            if r is not None:
                out[(tid, s)] = closure(t, r)
                units[(tid, s)] = r.get("sims") or 0
    return out, units


def rates(tasks, d):
    by = {}
    for (tid, _), v in d.items():
        by.setdefault(tid, []).append(Fraction(int(v)))
    return {tid: sum(v, Fraction(0)) / len(v) for tid, v in by.items() if len(v) == len(SEEDS)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--allow-incomplete", action="store_true")
    a = ap.parse_args()
    tasks = load_tasks([ROB])
    expected = len(tasks) * len(SEEDS)
    rows = {}
    for m, ((exp_x, m_x), (exp_f, m_f)) in PAIRS.items():
        cx, ux = cells(tasks, exp_x, m_x)
        cf, uf = cells(tasks, exp_f, m_f)
        complete = len(cx) == expected and len(cf) == expected
        rx, rf = rates(tasks, cx), rates(tasks, cf)
        common = sorted(set(rx) & set(rf), key=list(tasks).index)
        diffs = [rx[t] - rf[t] for t in common]
        p, stat = wilcoxon_signed_rank(diffs) if diffs else (None, None)
        rows[m] = {
            "cells_exchange": len(cx), "cells_fixed3": len(cf), "expected": expected, "complete": complete,
            "pvt_exchange": float(np.mean(list(cx.values()))) if cx else None,
            "pvt_fixed3": float(np.mean(list(cf.values()))) if cf else None,
            "delta": float(np.mean([float(d) for d in diffs])) if diffs else None,
            "delta_ci": template_ci(tasks, {t: float(rx[t] - rf[t]) for t in common}) if common else None,
            "wins": sum(d > 0 for d in diffs), "losses": sum(d < 0 for d in diffs), "ties": sum(d == 0 for d in diffs),
            "p": p, "W": stat, "tasks_paired": len(common),
            "units_exchange": float(np.mean(list(ux.values()))) if ux else None,
            "units_fixed3": float(np.mean(list(uf.values()))) if uf else None,
        }
        for tag, arms in (("classic5", CLASSIC), ("ttgate", TTGATE)):
            if m in arms:
                ca, _ = cells(tasks, *arms[m])
                ra = rates(tasks, ca)
                common_a = sorted(set(rx) & set(ra), key=list(tasks).index)
                da = [rx[t] - ra[t] for t in common_a]
                pa, _ = wilcoxon_signed_rank(da) if da else (None, None)
                rows[m].update({f"cells_{tag}": len(ca), f"complete_{tag}": len(ca) == expected,
                                f"pvt_{tag}": float(np.mean(list(ca.values()))) if ca else None,
                                f"delta_vs_{tag}": float(np.mean([float(d) for d in da])) if da else None,
                                f"p_vs_{tag}": pa})
        if m in FULL:
            cg, _ = cells(tasks, *FULL[m])
            rg = rates(tasks, cg)
            cg_common = sorted(set(rx) & set(rg), key=list(tasks).index)
            dg = [rx[t] - rg[t] for t in cg_common]
            pg, _ = wilcoxon_signed_rank(dg) if dg else (None, None)
            rows[m].update({"cells_fullgrid": len(cg), "complete_fullgrid": len(cg) == expected,
                            "pvt_fullgrid": float(np.mean(list(cg.values()))) if cg else None,
                            "delta_vs_fullgrid": float(np.mean([float(d) for d in dg])) if dg else None,
                            "p_vs_fullgrid": pg})
    tested = [m for m in PAIRS if rows[m]["p"] is not None and (a.allow_incomplete or rows[m]["complete"])]
    for m, q in zip(tested, holm([rows[m]["p"] for m in tested])):
        rows[m]["p_holm"] = q
    # Addendum E arms and the full grid: Holm over the rows that ran each arm (exchange vs that arm).
    for tag in ("classic5", "ttgate", "fullgrid"):
        arm = [m for m in rows if rows[m].get(f"p_vs_{tag}") is not None
               and (a.allow_incomplete or (rows[m]["complete"] and rows[m].get(f"complete_{tag}")))]
        for m, q in zip(arm, holm([rows[m][f"p_vs_{tag}"] for m in arm])):
            rows[m][f"p_holm_vs_{tag}"] = q
    out = {"note": "plug-and-play corner-protocol transfer across inner-loop searchers on robust held-out tasks; "
                   "exchange = Lazy Corner Exchange (H27_FIX), fixed3 = Static 3-Corner (H27_NATPVT; SPECTRA: spectra_pvt_fixed3)",
           "inner_rows": list(PAIRS),
           "rows": rows}
    (ROOT / "results" / "protocol_study.json").write_text(json.dumps(out, indent=1, default=float))

    def pct(v):
        return "??" if v is None else f"{100 * v:.2f}"

    def fmt_rank(val_str, v, vals_list):
        xs = sorted({round(x, 12) for x in vals_list if x is not None}, reverse=True)
        if v is None or not xs:
            return val_str
        rv = round(v, 12)
        if rv == xs[0]:
            return f"\\textbf{{{val_str}}}"
        if len(xs) > 1 and rv == xs[1]:
            return f"\\underline{{{val_str}}}"
        return val_str

    shown_keys = [m for m in PAIRS if a.allow_incomplete or rows[m]["complete"]]
    f3_vals = [rows[m]["pvt_fixed3"] for m in shown_keys]
    ex_vals = [rows[m]["pvt_exchange"] for m in shown_keys]
    dl_vals = [rows[m]["delta"] for m in shown_keys]

    lines = ["% generated by scripts/protocol_study.py (docs/EVALUATION_PROTOCOL.md)",
             "\\begin{tabular}{lrrrrr}", "\\toprule",
             "Method & Static 3-Corner (\\%) & Lazy Corner Exchange (\\%) & $\\Delta$ (pp) & W/T/L & $p_\\mathrm{Holm}$ \\\\",
             "\\midrule"]
    for m, r in rows.items():
        show = a.allow_incomplete or r["complete"]
        q = r.get("p_holm")
        d_str = "??"
        if show and r["delta"] is not None:
            raw_d = f"{100 * r['delta']:+.2f}"
            d_str = "0.00" if raw_d in ("+0.00", "-0.00") else raw_d.replace("-", "$-$", 1)
            d_str = fmt_rank(d_str, r["delta"], dl_vals)
        f3_str = fmt_rank(pct(r["pvt_fixed3"]), r["pvt_fixed3"], f3_vals) if show else "??"
        ex_str = fmt_rank(pct(r["pvt_exchange"]), r["pvt_exchange"], ex_vals) if show else "??"
        p_str = "??" if q is None or not show else f"{q:.4f}" if q >= 1e-4 else "$<$0.0001"
        lines.append(" & ".join([NAME[m], f3_str, ex_str, d_str,
                                 (f"{r['wins']}/{r['ties']}/{r['losses']}" if show else "??"),
                                 p_str]) + " \\\\")
        if m == "spectra":
            lines.append("\\midrule")
    lines += ["\\bottomrule", "\\end{tabular}"]
    tab = ROOT / "paper" / "shared" / "tables"
    tab.mkdir(parents=True, exist_ok=True)
    (tab / "protocol_study.tex").write_text("\n".join(lines) + "\n")
    for m, r in rows.items():
        print(f"{m:16s} exchange {r['cells_exchange']:3d} cells {pct(r['pvt_exchange']):>6s}  fixed3 {r['cells_fixed3']:3d} "
              f"cells {pct(r['pvt_fixed3']):>6s}  delta {pct(r['delta']):>6s}  p_holm {r.get('p_holm')}")


if __name__ == "__main__":
    main()
