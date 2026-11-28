"""LaTeX tables for the 2027 manuscripts, generated from results/h27_*_summary.json (scripts/aggregate_h27.py).

  PYTHONPATH=. python3 scripts/h27_tables.py

Writes paper/shared/tables/{main_fix,main_e2e,ablation,pvt_mech,backbone,cost}.tex. Each table is a
bare tabular (the manuscript provides float, caption and label) so the three venues can size it.
Best value per column is bold; the best non-SPECTRA row is underlined in the closure column.
"""
from __future__ import annotations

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
        "spectra_pvt_adaptive": "v1 adaptive corners"}
REF = "spectra"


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


def bold_best(vals, higher=True):
    xs = [v for v in vals if v is not None]
    if not xs:
        return None
    return max(xs) if higher else min(xs)


def main_table(s, cols, fname, robust_col=True):
    rows = s["rows"]
    order = [REF] + [m for m in rows if m != REF]
    best = {k: bold_best([rows[m].get(k) for m in order], hi) for k, hi in cols}
    base_best = max(((rows[m].get("closure") or -1), m) for m in order if m not in (REF, "spectra_min"))[1]
    head = ["Method", "Closure (\\%)", "TT (\\%)"] + (["PVT (\\%)"] if robust_col else []) + \
           ["Viol.", "Units", "Calls", "W/T/L", "$p_\\mathrm{Holm}$"]
    lines = ["\\begin{tabular}{l" + "r" * (len(head) - 1) + "}", "\\toprule", " & ".join(head) + " \\\\", "\\midrule"]
    for m in order:
        r, t = rows[m], s["tests"].get(m)

        def cell(k, txt):
            v = r.get(k)
            if v is not None and best.get(k) is not None and abs(v - best[k]) < 1e-12:
                return f"\\textbf{{{txt}}}"
            return txt
        clo = cell("closure", pct(r.get("closure"))) + ci(r.get("closure_ci"))
        if m == base_best:
            clo = f"\\underline{{{pct(r.get('closure'))}}}" + ci(r.get("closure_ci"))
        vals = [NAME.get(m, m.replace("_", "\\_")), clo, cell("tt_success", pct(r.get("tt_success")))]
        if robust_col:
            vals.append(cell("pvt_success", pct(r.get("pvt_success"))))
        viol = r.get("mean_pvt_violation") if robust_col and r.get("mean_pvt_violation") is not None else r.get("mean_tt_violation")
        vals += [f"{viol:.3f}" if viol is not None else "--",
                 f"{r['mean_sims']:.0f}" if r.get("mean_sims") is not None else "--",
                 f"{r['mean_calls']:.1f}" if r.get("mean_calls") is not None else "--",
                 f"{t['task_wins']}/{t['task_n'] - t['task_wins'] - t['task_losses']}/{t['task_losses']}" if t else "--",
                 pv(t)]
        lines.append(" & ".join(vals) + " \\\\")
        if m == REF:
            lines.append("\\midrule")
    lines += ["\\bottomrule", "\\end{tabular}"]
    (OUT / fname).write_text("\n".join(lines) + "\n")


def delta_table(s, fname, metrics):
    rows = s["rows"]
    ref = rows.get(REF)
    head = ["Variant"] + [lab for _, lab in metrics] + ["$\\Delta$ closure", "$p_\\mathrm{Holm}$"]
    lines = ["\\begin{tabular}{l" + "r" * (len(head) - 1) + "}", "\\toprule", " & ".join(head) + " \\\\", "\\midrule"]
    for m in [REF] + [k for k in rows if k != REF]:
        r, t = rows[m], s["tests"].get(m)
        vals = [NAME.get(m, m.replace("_", "\\_")) if m != REF else "full \\sys"]
        for k, _ in metrics:
            v = r.get(k)
            vals.append("--" if v is None else (pct(v) if k in ("closure", "pvt_success", "tt_success", "nominal_closure")
                                                else f"{v:.0f}"))
        if m == REF or ref is None or r.get("closure") is None:
            vals += ["--", "--"]
        else:
            vals += [f"{100 * (r['closure'] - ref['closure']):+.1f}", pv(t)]
        lines.append(" & ".join(vals) + " \\\\")
        if m == REF:
            lines.append("\\midrule")
    lines += ["\\bottomrule", "\\end{tabular}"]
    (OUT / fname).write_text("\n".join(lines) + "\n")


def backbone_table():
    rows = []
    for view, names in (("Fixed topology", ("fix", "bb_ft_haiku", "bb_ft_opus")),
                        ("End to end", ("e2e", "bb_e2e_haiku", "bb_e2e_opus"))):
        ss = [load(n) for n in names]
        if not any(ss):
            continue
        methods = [m for m in (ss[1] or ss[2] or {}).get("rows", {})]
        for m in methods:
            vals = [view if m == methods[0] else "", NAME.get(m, m.replace("_", "\\_"))]
            for s in (ss[1], ss[0], ss[2]):
                r = (s or {}).get("rows", {}).get(m)
                vals.append(pct(r.get("closure")) if r and r.get("cells") else "--")
            rows.append(" & ".join(vals) + " \\\\")
        rows.append("\\midrule")
    if not rows:
        return
    lines = ["\\begin{tabular}{llrrr}", "\\toprule",
             "View & Method & Haiku 5.5 & Sonnet 5.5 & Opus 5.5 \\\\", "\\midrule"] + rows[:-1] + ["\\bottomrule",
                                                                                                  "\\end{tabular}"]
    (OUT / "backbone.tex").write_text("\n".join(lines) + "\n")


def cost_table():
    lines = ["\\begin{tabular}{llrrrr}", "\\toprule",
             "View & Method & Units & Calls & kTokens & Wall (min) \\\\", "\\midrule"]
    any_ = False
    for view, name in (("Fixed topology", "fix"), ("End to end", "e2e")):
        s = load(name)
        if not s:
            continue
        any_ = True
        for i, (m, r) in enumerate(s["rows"].items()):
            lines.append(" & ".join([view if i == 0 else "", NAME.get(m, m.replace("_", "\\_")),
                                     f"{r['mean_sims']:.0f}" if r.get("mean_sims") is not None else "--",
                                     f"{r['mean_calls']:.1f}" if r.get("mean_calls") is not None else "--",
                                     f"{r['mean_tokens'] / 1e3:.0f}" if r.get("mean_tokens") is not None else "--",
                                     f"{r['mean_wall_s'] / 60:.1f}" if r.get("mean_wall_s") is not None else "--"])
                         + " \\\\")
        lines.append("\\midrule")
    if any_:
        lines = lines[:-1] + ["\\bottomrule", "\\end{tabular}"]
        (OUT / "cost.tex").write_text("\n".join(lines) + "\n")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    fix, e2e = load("fix"), load("e2e")
    cols = [("closure", True), ("tt_success", True), ("pvt_success", True)]
    if fix:
        main_table(fix, cols, "main_fix.tex")
    if e2e:
        main_table(e2e, cols, "main_e2e.tex")
    a = load("fixabl_a")
    if a:
        delta_table(a, "ablation.tex", [("closure", "Closure (\\%)"), ("pvt_success", "PVT (\\%)"),
                                        ("nominal_closure", "Nominal (\\%)"), ("mean_sims", "Units")])
    p = load("fixabl_p")
    if p:
        delta_table(p, "pvt_mech.tex", [("pvt_success", "PVT (\\%)"), ("mean_sims", "Units"),
                                        ("median_sims_success", "Units to close")])
    e = load("e2eabl")
    if e:
        delta_table(e, "ablation_e2e.tex", [("closure", "Closure (\\%)"), ("pvt_success", "PVT (\\%)"),
                                            ("nominal_closure", "Nominal (\\%)")])
    backbone_table()
    cost_table()
    print("tables:", sorted(x.name for x in OUT.glob("*.tex")))


if __name__ == "__main__":
    main()
