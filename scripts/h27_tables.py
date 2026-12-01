"""LaTeX tables for the 2027 manuscripts, generated from results/h27_*_summary.json (scripts/aggregate_h27.py).

  PYTHONPATH=. python3 scripts/h27_tables.py [--allow-incomplete]

Writes paper/shared/tables/{main_fix,main_e2e,ablation,pvt_mech,backbone,cost}.tex. Each table is a
bare tabular (the manuscript provides float, caption and label) so the three venues can size it.
Best value per column is bold; the best non-SPECTRA row is underlined in the closure column.  The main tables
carry the Holm p of the closure test and, with a PVT column, of the co-primary PVT test on robust tasks.
A row with fewer cells than expected is never bold or underlined, and its name carries an asterisk and
cells/expected.  As in c27_numbers.py, unless --allow-incomplete its numbers, and the tests that involve it or an
incomplete SPECTRA row, print as ?? (so does a backbone column whose matrix has no summary yet), and no row is
underlined while a baseline row is incomplete.
"""
from __future__ import annotations

import argparse
import json

from spectra.paths import ROOT

RES = ROOT / "results"
OUT = ROOT / "paper" / "shared" / "tables"
NAME = {"spectra": r"\sys (ours)", "analogcoder": "AnalogCoder-style", "ado_llm": "ADO-LLM-style",
        "anaflow": "AnaFlow-style", "artisan": "Artisan-style", "autosizer": "AutoSizer-style",
        "atlas": "ATLAS-style", "glova": "GLOVA-style", "classical_tpe": "TPE", "classical_cmaes": "CMA-ES",
        "direct": "AnalogCoder-style", "genbo": "Gen+TPE (AnalogCoder-Pro-style)",
        "amsgen": r"AMSnet-KG-style$^\dagger$", "spectra_min": r"\textsc{SPECTRA}-min",
        "spectra_nointent": "w/o intent programs", "spectra_nodiag": "w/o diagnosis",
        "spectra_noknow": "w/o knowledge cards", "spectra_norefine": "w/o \\textsc{Refine} (edit only)",
        "spectra_nopolish": "w/o raw polish", "spectra_noguard": "w/o guard band ($\\lambda=0$)",
        "spectra_randorder": "random oracle order", "spectra_noforecast": "prior order, no forecast",
        "spectra_pvt_fixed3": "fixed 3 screening corners", "spectra_pvt_fullgrid": "full 45-condition grid",
        "spectra_pvt_adaptive": "v1 adaptive corners",
        "spectra_pvt_classic5": "five-corner set", "spectra_pvt_ttgate": "TT-gated full verification",
        "spectra_pvt_ttgate_ee": "TT search, early-exit verification", "spectra_pvt_noee": "exchange without early exit",
        "spectra_pvt_prior5": "prior-ranked five conditions"}
REF = "spectra"
MISSING = r"\textbf{??}"


def load(name):
    p = RES / f"h27_{name}_summary.json"
    return json.loads(p.read_text()) if p.exists() else None


def pct(v):
    return "--" if v is None else f"{100 * v:.1f}"


def ci(c):
    return "" if not c or c[0] is None else f"\\,\\tiny[{100 * c[0]:.0f},{100 * c[1]:.0f}]"


def pv(t):
    if not t or t.get("holm_p") is None:
        return "--"
    p = t["holm_p"]
    return "$<$0.001" if p < 1e-3 else f"{p:.3f}"


def pv_pvt(s, m):
    return pv((s.get("pvt_tests") or {}).get(m))


def done(r):
    """A row with every expected cell (summaries written before the "complete" field count as complete)."""
    return bool(r) and r.get("complete", True)


def mark(name, r):
    return name if done(r) else f"{name}$^{{\\ast}}$\\,\\tiny({r['cells']}/{r['expected']})"


def fmt(r, k, f, show=True):
    """f(r[k]); ?? for a masked row, -- for a missing value."""
    return MISSING if not show else "--" if r.get(k) is None else f(r[k])


def incomplete_note(*ss):
    rows = [f"{s['exp']}/{m}" for s in ss if s for m in s.get("incomplete_rows", [])]
    return [f"% INCOMPLETE rows (cells < expected): {', '.join(rows)}"] if rows else []


def bold_best(vals, higher=True):
    xs = [v for v in vals if v is not None]
    if not xs:
        return None
    return max(xs) if higher else min(xs)


def main_table(s, cols, fname, robust_col=True, allow_incomplete=False):
    rows = s["rows"]
    order = [REF] + [m for m in rows if m != REF]
    show = {m: allow_incomplete or done(rows[m]) for m in order}
    best = {k: bold_best([rows[m].get(k) for m in order if done(rows[m])], hi) for k, hi in cols}
    bases = [m for m in order if m not in (REF, "spectra_min")]
    base_best = None              # undefined while a baseline row is incomplete, as \<P>BestBaselineName
    if allow_incomplete or all(done(rows[m]) for m in bases):
        base_best = max((((rows[m].get("closure") or -1), m) for m in bases if done(rows[m])),
                        default=(None, None))[1]
    head = ["Method", "Closure (\\%)", "TT (\\%)"] + (["PVT (\\%)"] if robust_col else []) + \
           ["Viol.", "Units", "Calls", "W/T/L", "$p_\\mathrm{Holm}$"] + \
           (["$p^\\mathrm{PVT}_\\mathrm{Holm}$"] if robust_col else [])
    lines = incomplete_note(s) + ["\\begin{tabular}{l" + "r" * (len(head) - 1) + "}", "\\toprule",
                                  " & ".join(head) + " \\\\", "\\midrule"]
    for m in order:
        r, t = rows[m], s["tests"].get(m)

        def cell(k, extra=""):
            v = r.get(k)
            if not show[m]:
                return MISSING
            if done(r) and v is not None and best.get(k) is not None and abs(v - best[k]) < 1e-12:
                return f"\\textbf{{{pct(v)}}}" + extra
            return pct(v) + extra

        def test(txt):            # the reference row has no test of its own
            return "--" if m == REF else txt if show[m] and show[REF] else MISSING
        clo = cell("closure", ci(r.get("closure_ci")))
        if m == base_best:
            clo = f"\\underline{{{pct(r.get('closure'))}}}" + ci(r.get("closure_ci"))
        vals = [mark(NAME.get(m, m.replace("_", "\\_")), r), clo, cell("tt_success")]
        if robust_col:
            vals.append(cell("pvt_success"))
        viol = "mean_pvt_violation" if robust_col and r.get("mean_pvt_violation") is not None else "mean_tt_violation"
        vals += [fmt(r, viol, lambda v: f"{v:.3f}", show[m]),
                 fmt(r, "mean_sims", lambda v: f"{v:.0f}", show[m]),
                 fmt(r, "mean_calls", lambda v: f"{v:.1f}", show[m]),
                 test(f"{t['task_wins']}/{t['task_n'] - t['task_wins'] - t['task_losses']}/{t['task_losses']}"
                      if t else "--"),
                 test(pv(t))] + ([test(pv_pvt(s, m))] if robust_col else [])
        lines.append(" & ".join(vals) + " \\\\")
        if m == REF:
            lines.append("\\midrule")
    lines += ["\\bottomrule", "\\end{tabular}"]
    (OUT / fname).write_text("\n".join(lines) + "\n")


def half_up(v):
    """Integer rounding half up (a median of 146.5 units prints as 147), matching scripts/c27_numbers.py."""
    from decimal import ROUND_HALF_UP, Decimal
    return str(Decimal(repr(float(v))).quantize(Decimal(1), rounding=ROUND_HALF_UP))

def delta_table(s, fname, metrics, allow_incomplete=False):
    rows = s["rows"]
    ref = rows.get(REF)
    show = {m: allow_incomplete or done(r) for m, r in rows.items()}
    head = ["Variant"] + [lab for _, lab in metrics] + ["$\\Delta$ closure", "$p_\\mathrm{Holm}$"]
    lines = incomplete_note(s) + ["\\begin{tabular}{l" + "r" * (len(head) - 1) + "}", "\\toprule",
                                  " & ".join(head) + " \\\\", "\\midrule"]
    for m in [REF] + [k for k in rows if k != REF]:
        r, t = rows[m], s["tests"].get(m)
        vals = [mark(NAME.get(m, m.replace("_", "\\_")) if m != REF else "full \\sys", r)]
        for k, _ in metrics:
            vals.append(fmt(r, k, pct if k in ("closure", "pvt_success", "tt_success", "nominal_closure")
                            else half_up, show[m]))
        if m != REF and not (show[m] and show.get(REF)):
            vals += [MISSING, MISSING]
        elif m == REF or ref is None or r.get("closure") is None or ref.get("closure") is None:
            vals += ["--", "--"]
        else:
            vals += [f"{100 * (r['closure'] - ref['closure']):+.1f}".replace("-", "$-$", 1), pv(t)]
        lines.append(" & ".join(vals) + " \\\\")
        if m == REF:
            lines.append("\\midrule")
    lines += ["\\bottomrule", "\\end{tabular}"]
    (OUT / fname).write_text("\n".join(lines) + "\n")


def backbone_table(allow_incomplete=False):
    """Closure per backbone, all columns on seed 0 (the Sonnet column is the seed-0 slice of the main matrix)."""
    rows, used = [], []
    for view, names in (("Fixed topology", ("bb_ft_sonnet", "bb_ft_haiku", "bb_ft_opus")),
                        ("End to end", ("bb_e2e_sonnet", "bb_e2e_haiku", "bb_e2e_opus"))):
        ss = [load(n) for n in names]
        if not any(ss):
            continue
        used += ss
        methods = [m for m in (ss[1] or ss[2] or ss[0] or {}).get("rows", {})]
        for m in methods:
            vals = [view if m == methods[0] else "", NAME.get(m, m.replace("_", "\\_"))]
            for s in (ss[1], ss[0], ss[2]):
                r = (s or {}).get("rows", {}).get(m)
                if done(r):
                    vals.append(pct(r.get("closure")))
                elif not allow_incomplete:          # row short of cells, or matrix not aggregated yet
                    vals.append(MISSING)
                else:
                    vals.append(mark(pct(r.get("closure")), r) if r and r.get("cells") else "--")
            rows.append(" & ".join(vals) + " \\\\")
        rows.append("\\midrule")
    if not rows:
        return
    lines = ["% closure (%) on seed 0 for every backbone"] + incomplete_note(*used) + \
            ["\\begin{tabular}{llrrr}", "\\toprule", "View & Method & Haiku 5.5 & Sonnet 5.5 & Opus 5.5 \\\\",
             "\\midrule"] + rows[:-1] + ["\\bottomrule", "\\end{tabular}"]
    (OUT / "backbone.tex").write_text("\n".join(lines) + "\n")


FAMILY = {"opamp": "Op-amp", "amp": "Amp", "tia": "TIA", "cmirror": "Mirror", "ldo": "LDO", "ref": "Ref",
          "comparator": "Comp.", "filter": "Filter", "vco": "VCO", "latch": "Latch", "schmitt": "Schmitt",
          "opamp_app": "Op-amp app.", "analoggym_amp": "AnalogGym"}


def family_table(s, fname, allow_incomplete=False):
    """Closure (%) per family for every row; the best complete row of each family is bold."""
    rows = s["rows"]
    order = [REF] + [m for m in rows if m != REF]
    fams = sorted({f for r in rows.values() for f in (r.get("by_family") or {})},
                  key=lambda f: (list(FAMILY).index(f) if f in FAMILY else 99, f))
    best = {f: bold_best([rows[m]["by_family"].get(f) for m in order if done(rows[m])]) for f in fams}
    lines = incomplete_note(s) + ["\\begin{tabular}{l" + "r" * len(fams) + "}", "\\toprule",
                                  " & ".join(["Method"] + [FAMILY.get(f, f) for f in fams]) + " \\\\",
                                  "\\midrule"]
    for m in order:
        r = rows[m]
        show = allow_incomplete or done(r)
        cells = []
        for f in fams:
            v = (r.get("by_family") or {}).get(f)
            if not show:
                cells.append(MISSING)
            elif v is None:
                cells.append("--")
            elif done(r) and best[f] is not None and abs(v - best[f]) < 1e-12:
                cells.append(f"\\textbf{{{100 * v:.0f}}}")
            else:
                cells.append(f"{100 * v:.0f}")
        lines.append(" & ".join([mark(NAME.get(m, m.replace("_", "\\_")), r)] + cells) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    (OUT / fname).write_text("\n".join(lines) + "\n")


def cost_table(allow_incomplete=False):
    # Cells record no simulator-seconds, so the last column is per-cell wall-clock time.
    lines = ["% Wall (min): per-cell wall-clock (SPECTRA and SPECTRA-min batch 4 simulations in parallel; the baseline "
             "rows simulate one candidate at a time). Units: budget-charged condition units, verifier simulations "
             "excluded.",
             "\\begin{tabular}{llrrrr}", "\\toprule",
             "View & Method & Units & Calls & kTokens & Wall (min) \\\\", "\\midrule"]
    any_ = False
    for view, name in (("Fixed topology", "fix"), ("End to end", "e2e")):
        s = load(name)
        if not s:
            continue
        any_ = True
        for i, (m, r) in enumerate(s["rows"].items()):
            show = allow_incomplete or done(r)
            lines.append(" & ".join([view if i == 0 else "", mark(NAME.get(m, m.replace("_", "\\_")), r),
                                     fmt(r, "mean_sims", lambda v: f"{v:.0f}", show),
                                     fmt(r, "mean_calls", lambda v: f"{v:.1f}", show),
                                     fmt(r, "mean_tokens", lambda v: f"{v / 1e3:.0f}", show),
                                     fmt(r, "mean_wall_s", lambda v: f"{v / 60:.1f}", show)])
                         + " \\\\")
        lines.append("\\midrule")
    if any_:
        lines = lines[:-1] + ["\\bottomrule", "\\end{tabular}"]
        (OUT / "cost.tex").write_text("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--allow-incomplete", action="store_true",
                    help="print the numbers of rows with fewer cells than expected (marked) instead of ??")
    inc = ap.parse_args().allow_incomplete
    OUT.mkdir(parents=True, exist_ok=True)
    fix_nat, fix, e2e = load("fix_nat"), load("fix"), load("e2e")
    cols = [("closure", True), ("tt_success", True), ("pvt_success", True)]
    if fix_nat:
        main_table(fix_nat, cols, "main_nat.tex", allow_incomplete=inc)
    if fix:
        main_table(fix, cols, "main_fix.tex", allow_incomplete=inc)
    if e2e:
        main_table(e2e, cols, "main_e2e.tex", allow_incomplete=inc)
    ag = load("ag_fix")
    if ag:
        main_table(ag, cols, "main_gym.tex", allow_incomplete=inc)
    agr = load("ag_fix_regex")
    if agr:
        main_table(agr, cols, "main_gym_regex.tex", allow_incomplete=inc)
    a = load("fixabl_a")
    if a:
        delta_table(a, "ablation.tex", [("closure", "Closure (\\%)"), ("pvt_success", "PVT (\\%)"),
                                        ("nominal_closure", "Nominal (\\%)"), ("mean_sims", "Units")], inc)
    p = load("fixabl_p")
    if p:
        delta_table(p, "pvt_mech.tex", [("pvt_success", "PVT (\\%)"), ("mean_sims", "Units"),
                                        ("median_sims_success", "Units to close")], inc)
    for name, fname, cols_ in (("fixabl_a3", "ablation_3seeds.tex",
                                [("closure", "Closure (\\%)"), ("pvt_success", "PVT (\\%)"),
                                 ("nominal_closure", "Nominal (\\%)"), ("mean_sims", "Units")]),
                               ("fixabl_pE", "pvt_protocols.tex",
                                [("pvt_success", "PVT (\\%)"), ("mean_sims", "Units"),
                                 ("median_sims_success", "Units to close")]),
                               ("fixabl_p3", "pvt_mech_3seeds.tex",
                                [("pvt_success", "PVT (\\%)"), ("mean_sims", "Units"),
                                 ("median_sims_success", "Units to close")])):
        x = load(name)          # Addendum D: the same arms with seed 2 added
        if x:
            delta_table(x, fname, cols_, inc)
    e = load("e2eabl")
    if e:
        delta_table(e, "ablation_e2e.tex", [("closure", "Closure (\\%)"), ("pvt_success", "PVT (\\%)"),
                                            ("nominal_closure", "Nominal (\\%)")], inc)
    for name, fname in (("fix_nat", "families_nat.tex"), ("fix", "families_fix.tex"),
                        ("e2e", "families_e2e.tex"), ("ag_fix", "families_gym.tex")):
        fs = load(name)
        if fs:
            family_table(fs, fname, inc)
    backbone_table(inc)
    cost_table(inc)
    print("tables:", sorted(x.name for x in OUT.glob("*.tex")))


if __name__ == "__main__":
    main()
