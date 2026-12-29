"""Addendum F: 2x2 factorial separating early-exit verification from promotion of failed conditions.

  PYTHONPATH=. python3 scripts/factorial_f.py [--allow-incomplete]

SPECTRA on the 35 robust held-out tasks, seeds 0-2 (H27_FIXABL_P), all four cells without the guard band:
promotion + early exit = spectra_noguard, neither = spectra_pvt_ttgate, early exit only = spectra_pvt_ttgate_ee,
promotion only = spectra_pvt_noee.  Primary analysis (docs/EVALUATION_PROTOCOL.md): the four
simple effects by the exact task-level Wilcoxon signed-rank test on per-task PVT closure (mean over seeds),
Holm-adjusted over the four; secondary: main effects and the interaction from per-task contrasts, units per run
and median units of closed runs.  Writes results/factorial_f.json and paper/shared/tables/pvt_factorial.tex.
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
SEEDS = (0, 1, 2)
EXP = "H27_FIXABL_P"
ARMS = {"PE": "spectra_noguard", "N": "spectra_pvt_ttgate", "E": "spectra_pvt_ttgate_ee", "P": "spectra_pvt_noee"}
LABEL = {"PE": "promotion + early exit", "E": "early exit only", "P": "promotion only", "N": "neither (TT-gated)"}
# simple effects: (name, arm with the factor, arm without it)
EFFECTS = [("EarlyExitNoProm", "E", "N"), ("EarlyExitWithProm", "PE", "P"),
           ("PromNoEarlyExit", "P", "N"), ("PromWithEarlyExit", "PE", "E")]


def arm_cells(tasks, method):
    out, units = {}, {}
    for tid, t in tasks.items():
        for s in SEEDS:
            r = record(EXP, method, MODEL, tid, s)
            if r is not None:
                out[(tid, s)] = bool(closure(t, r))
                units[(tid, s)] = r.get("sims") or 0
    return out, units


def per_task(tasks, d):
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
    arms, rates = {}, {}
    for key, m in ARMS.items():
        c, u = arm_cells(tasks, m)
        closed_units = [u[k] for k, v in c.items() if v]
        arms[key] = {"method": m, "cells": len(c), "complete": len(c) == expected,
                     "pvt": float(np.mean(list(c.values()))) if c else None,
                     "units": float(np.mean(list(u.values()))) if u else None,
                     "units_closed_median": float(np.median(closed_units)) if closed_units else None}
        rates[key] = per_task(tasks, c)
    complete = all(v["complete"] for v in arms.values())
    out = {"note": "Addendum F factorial; robust held-out tasks, seeds 0-2, no guard band in any cell",
           "expected_cells": expected, "complete": complete, "arms": arms, "effects": {}}
    if complete or a.allow_incomplete:
        common = sorted(set.intersection(*(set(r) for r in rates.values())), key=list(tasks).index)
        ps = []
        for name, hi, lo in EFFECTS:
            d = [rates[hi][t] - rates[lo][t] for t in common]
            p, w = wilcoxon_signed_rank(d)
            out["effects"][name] = {"with": hi, "without": lo, "diff": float(np.mean([float(x) for x in d])),
                                    "ci": template_ci(tasks, {t: float(rates[hi][t] - rates[lo][t]) for t in common}),
                                    "wins": sum(x > 0 for x in d), "losses": sum(x < 0 for x in d), "p": p}
            ps.append(p)
        for (name, _, _), q in zip(EFFECTS, holm(ps)):
            out["effects"][name]["p_holm"] = q
        sec = {}
        for name, f in (("MainEarlyExit", lambda t: (rates["PE"][t] + rates["E"][t] - rates["P"][t] - rates["N"][t]) / 2),
                        ("MainProm", lambda t: (rates["PE"][t] + rates["P"][t] - rates["E"][t] - rates["N"][t]) / 2),
                        ("Interaction", lambda t: rates["PE"][t] - rates["E"][t] - rates["P"][t] + rates["N"][t])):
            d = [f(t) for t in common]
            p, _ = wilcoxon_signed_rank(d)
            sec[name] = {"diff": float(np.mean([float(x) for x in d])),
                         "ci": template_ci(tasks, {t: float(f(t)) for t in common}), "p": p}
        out["secondary"] = sec
        out["tasks_paired"] = len(common)
    (ROOT / "results" / "factorial_f.json").write_text(json.dumps(out, indent=1, default=float))

    def pct(v):
        return "??" if v is None else f"{100 * v:.2f}"

    def fmt_rank(raw_s, val, all_vals, higher=True):
        xs = sorted({round(float(x), 12) for x in all_vals if x is not None}, reverse=higher)
        if val is None or not xs:
            return raw_s
        rv = round(float(val), 12)
        if abs(rv - xs[0]) < 1e-11:
            return f"\\textbf{{{raw_s}}}"
        if len(xs) > 1 and abs(rv - xs[1]) < 1e-11:
            return f"\\underline{{{raw_s}}}"
        return raw_s

    row_defs = [("On", "On", "PE"), ("On", "Off", "P"), ("Off", "On", "E"), ("Off", "Off", "N")]
    shown_arms = [k for _, _, k in row_defs if arms[k]["complete"] or a.allow_incomplete]
    pvt_vals = [arms[k]["pvt"] for k in shown_arms]
    unit_vals = [arms[k]["units"] for k in shown_arms]
    med_vals = [arms[k]["units_closed_median"] for k in shown_arms]
    base_pvt = arms["N"]["pvt"] if (arms["N"]["complete"] or a.allow_incomplete) else None
    delta_map = {k: (arms[k]["pvt"] - base_pvt if arms[k]["pvt"] is not None and base_pvt is not None else None)
                 for k in shown_arms if k != "N"}
    delta_vals = list(delta_map.values())

    lines = ["% generated by scripts/factorial_f.py (Addendum F)",
             "\\begin{tabular}{llrrrr}", "\\toprule",
             "Promotion & Early Exit & PVT (\\%) & Units & Units to close & $\\Delta$ (pp) \\\\",
             "\\midrule"]
    for prom_s, ee_s, k in row_defs:
        ar = arms[k]
        if not (ar["complete"] or a.allow_incomplete) or ar["pvt"] is None:
            lines.append(f"{prom_s} & {ee_s} & ?? & ?? & ?? & ?? \\\\")
            continue
        c_pvt = fmt_rank(pct(ar["pvt"]), ar["pvt"], pvt_vals, higher=True)
        c_uni = fmt_rank(f"{ar['units']:.2f}", ar["units"], unit_vals, higher=False)
        c_med = fmt_rank(f"{ar['units_closed_median']:.2f}", ar["units_closed_median"], med_vals, higher=False) \
            if ar["units_closed_median"] is not None else "--"
        if k == "N" or delta_map.get(k) is None:
            c_del = "--"
        else:
            dv = delta_map[k]
            raw_d = f"{100 * dv:+.2f}"
            d_s = "0.00" if raw_d in ("+0.00", "-0.00") else raw_d.replace("-", "$-$", 1)
            c_del = fmt_rank(d_s, dv, delta_vals, higher=True)
        lines.append(f"{prom_s} & {ee_s} & {c_pvt} & {c_uni} & {c_med} & {c_del} \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    (ROOT / "paper" / "shared" / "tables" / "pvt_factorial.tex").write_text("\n".join(lines) + "\n")
    for k, v in arms.items():
        print(f"{LABEL[k]:24s} {v['cells']:3d}/{expected} cells  PVT {pct(v['pvt'])}  units {v['units']:.2f}")
    for name, e in out["effects"].items():
        print(f"{name:20s} diff {100 * e['diff']:+.2f}  CI {e['ci']}  W/L {e['wins']}/{e['losses']}  p_H {e['p_holm']:.4f}")


if __name__ == "__main__":
    main()
