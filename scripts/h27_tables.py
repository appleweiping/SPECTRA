"""LaTeX tables for the 2027 manuscripts, generated from results/h27_*_summary.json (scripts/aggregate_h27.py).

  PYTHONPATH=. python3 scripts/h27_tables.py [--allow-incomplete]

Writes paper/shared/tables/{main_nat,main_fix,main_e2e,main_gym,ablation_3seeds,pvt_protocols,backbone,cost,
families_nat,families_fix,families_e2e,families_gym}.tex.  Each table is a bare tabular so the three venues can size it.
"""
from __future__ import annotations

import argparse
import json
from decimal import ROUND_HALF_UP, Decimal

from spectra.paths import ROOT

RES = ROOT / "results"
OUT = ROOT / "paper" / "shared" / "tables"
NAME = {"spectra": r"\sys (ours)", "analogcoder": "AnalogCoder-style", "ado_llm": "ADO-LLM-style",
        "anaflow": "AnaFlow-style", "artisan": "Artisan-style", "autosizer": "AutoSizer-style",
        "atlas": "ATLAS-style", "glova": "GLOVA-style", "classical_tpe": "TPE", "classical_cmaes": "CMA-ES",
        "direct": "AnalogCoder-style", "genbo": "Gen+TPE",
        "amsgen": "AMSnet-KG-style (privileged)", "spectra_min": r"\sys-min",
        "spectra_nointent": "w/o intent programs", "spectra_nodiag": "w/o diagnosis",
        "spectra_noknow": "w/o knowledge cards", "spectra_norefine": r"w/o \textsc{Refine} (edit only)",
        "spectra_nopolish": "w/o raw polish",
        "spectra_pvt_fixed3": "Static 3-Corner", "spectra_pvt_fullgrid": "Full 45-Corner Grid",
        "spectra_pvt_classic5": "Supply-Extreme 5-Corner", "spectra_pvt_ttgate": "TT-Gated Sweep"}
REF = "spectra"
MISSING = r"\textbf{??}"


def load(name):
    p = RES / f"h27_{name}_summary.json"
    return json.loads(p.read_text()) if p.exists() else None


def num2(v):
    if v is None:
        return "--"
    return str(Decimal(repr(float(v))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def num4(v):
    if v is None:
        return "--"
    return str(Decimal(repr(float(v))).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))


def pct(v):
    return "--" if v is None else num2(100.0 * float(v))


def ci(c):
    return "" if not c or c[0] is None else f"\\,\\tiny[{num2(100.0 * float(c[0]))},{num2(100.0 * float(c[1]))}]"


def pv(t):
    if not t or t.get("holm_p") is None:
        return "--"
    p = float(t["holm_p"])
    return "$<$0.0001" if p < 1e-4 else num4(p)


def pv_pvt(s, m):
    return pv((s.get("pvt_tests") or {}).get(m))


def done(r):
    return bool(r) and r.get("complete", True)


def mark(name, r):
    return name if done(r) else f"{name}$^{{\\ast}}$\\,\\tiny({r['cells']}/{r['expected']})"


def fmt(r, k, f, show=True):
    return MISSING if not show else "--" if r.get(k) is None else f(r[k])


def incomplete_note(*ss):
    rows = [f"{s['exp']}/{m}" for s in ss if s for m in s.get("incomplete_rows", [])]
    return [f"% INCOMPLETE rows (cells < expected): {', '.join(rows)}"] if rows else []


def rank_values(rows, order, key, higher=True, exclude_from_runnerup=()):
    """Return (best_val, runner_up_val) for one column without ever letting runner_up equal best if REF won."""
    comp = [m for m in order if done(rows[m]) and rows[m].get(key) is not None]
    if not comp:
        return None, None
    vals = [float(rows[m][key]) for m in comp]
    best_v = max(vals) if higher else min(vals)
    ref_v = rows.get(REF, {}).get(key)
    if done(rows.get(REF)) and ref_v is not None and abs(float(ref_v) - best_v) < 1e-12:
        cand = [float(rows[m][key]) for m in comp if m != REF and m not in exclude_from_runnerup]
        runner_v = (max(cand) if higher else min(cand)) if cand else None
    else:
        distinct = sorted({round(v, 12) for m, v in ((m, float(rows[m][key])) for m in comp
                                                     if m not in exclude_from_runnerup)}, reverse=higher)
        runner_v = distinct[1] if len(distinct) > 1 else None
    return best_v, runner_v


def style_cell(raw_str, val, best_v, runner_v, is_done, is_excluded_runnerup=False):
    if not is_done or val is None:
        return raw_str
    fv = float(val)
    if best_v is not None and abs(fv - best_v) < 1e-11:
        return f"\\textbf{{{raw_str}}}"
    if not is_excluded_runnerup and runner_v is not None and abs(fv - runner_v) < 1e-11:
        return f"\\underline{{{raw_str}}}"
    return raw_str


def main_table(s, fname, robust_col=True, allow_incomplete=False, rel_impr=False):
    rows = s["rows"]
    order = [REF] + [m for m in rows if m != REF]
    show = {m: allow_incomplete or done(rows[m]) for m in order}
    viol_key = "mean_pvt_violation" if robust_col else "mean_tt_violation"
    qcols = [("closure", True), ("tt_success", True)] + ([("pvt_success", True)] if robust_col else []) + \
            [(viol_key, False)]
    all_bases_done = allow_incomplete or all(done(rows[m]) for m in order if m not in (REF, "spectra_min"))
    ranks = {}
    for k, hi in qcols:
        bv, rv = rank_values(rows, order, k, higher=hi, exclude_from_runnerup=("spectra_min",))
        ranks[k] = (bv, rv if all_bases_done else None)

    head = ["Method", "Closure (\\%)", "TT (\\%)"] + (["PVT (\\%)"] if robust_col else []) + \
           ["Viol.", "Units", "Calls", "W/T/L", "$p_\\mathrm{Holm}$"] + \
           (["$p^\\mathrm{PVT}_\\mathrm{Holm}$"] if robust_col else [])
    lines = incomplete_note(s) + ["\\begin{tabular}{l" + "r" * (len(head) - 1) + "}", "\\toprule",
                                  " & ".join(head) + " \\\\", "\\midrule"]
    for m in order:
        r, t = rows[m], s["tests"].get(m)
        excl = (m == "spectra_min")

        def qcell(k, fn=pct, extra=""):
            if not show[m]:
                return MISSING
            v = r.get(k)
            if v is None:
                return "--"
            bv, rv = ranks[k]
            return style_cell(fn(v), v, bv, rv, done(r), excl) + extra

        def test(txt):
            return "--" if m == REF else txt if show[m] and show[REF] else MISSING

        v_actual_key = viol_key if r.get(viol_key) is not None else "mean_tt_violation"
        vals = [mark(NAME.get(m, m.replace("_", "\\_")), r),
                qcell("closure", pct, ci(r.get("closure_ci"))),
                qcell("tt_success", pct)]
        if robust_col:
            vals.append(qcell("pvt_success", pct))
        vals += [qcell(v_actual_key, num4) if v_actual_key == viol_key else fmt(r, v_actual_key, num4, show[m]),
                 fmt(r, "mean_sims", num2, show[m]),
                 fmt(r, "mean_calls", num2, show[m]),
                 test(f"{t['task_wins']}/{t['task_n'] - t['task_wins'] - t['task_losses']}/{t['task_losses']}"
                      if t else "--"),
                 test(pv(t))] + ([test(pv_pvt(s, m))] if robust_col else [])
        lines.append(" & ".join(vals) + " \\\\")
        if m == REF:
            lines.append("\\midrule")
    if rel_impr and done(rows.get(REF)) and all_bases_done:
        bases = [m for m in order if m not in (REF, "spectra_min") and done(rows[m])]
        rel_row = [r"\textcolor[HTML]{FF0000}{\textbf{Relative improvement}}"]
        for k, hi in qcols:
            ref_v = float(rows[REF][k])
            bvals = [float(rows[m][k]) for m in bases if rows[m].get(k) is not None]
            base_v = max(bvals) if hi else min(bvals)
            gain = 100.0 * (ref_v - base_v) / base_v if hi else 100.0 * (base_v - ref_v) / base_v
            if gain > 0:
                rel_row.append(f"\\textcolor[HTML]{{FF0000}}{{\\textbf{{+{num2(gain)}\\%}}}}")
            else:
                rel_row.append("--")
        rel_row += ["--"] * (len(head) - len(rel_row))
        lines.append("\\midrule")
        lines.append(" & ".join(rel_row) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    (OUT / fname).write_text("\n".join(lines) + "\n")


def protocol_table(s, fname, allow_incomplete=False):
    """Protocol comparison around SPECTRA (pvt_protocols.tex) with bold best, underlined runner-up, and red relative gain."""
    rows = s["rows"]
    order = [REF] + [k for k in rows if k != REF]
    show = {m: allow_incomplete or done(r) for m, r in rows.items()}
    ref = rows.get(REF)
    cols_meta = [("pvt_success", "PVT (\\%)", True, pct),
                 ("mean_sims", "Units", False, num2),
                 ("median_sims_success", "Units to close", False, num2)]
    ranks = {k: rank_values(rows, order, k, higher=hi) for k, _, hi, _ in cols_meta}
    head = ["Protocol"] + [lab for _, lab, _, _ in cols_meta] + ["$\\Delta$ (pp)", "$p_\\mathrm{Holm}$"]
    lines = incomplete_note(s) + ["\\begin{tabular}{l" + "r" * (len(head) - 1) + "}", "\\toprule",
                                  " & ".join(head) + " \\\\", "\\midrule"]
    for m in order:
        r, t = rows[m], s["tests"].get(m)
        label = "Lazy Corner Exchange" if m == REF else NAME.get(m, m.replace("_", "\\_"))
        vals = [mark(label, r)]
        for k, _, _, fn in cols_meta:
            if not show[m]:
                vals.append(MISSING)
            elif r.get(k) is None:
                vals.append("--")
            else:
                bv, rv = ranks[k]
                vals.append(style_cell(fn(r[k]), r[k], bv, rv, done(r)))
        if m != REF and not (show[m] and show.get(REF)):
            vals += [MISSING, MISSING]
        elif m == REF or ref is None or r.get("closure") is None or ref.get("closure") is None:
            vals += ["--", "--"]
        else:
            raw_d = f"{100.0 * (float(r['closure']) - float(ref['closure'])):+.2f}"
            d_str = "0.00" if raw_d in ("+0.00", "-0.00") else raw_d.replace("-", "$-$", 1)
            vals += [d_str, pv(t)]
        lines.append(" & ".join(vals) + " \\\\")
        if m == REF:
            lines.append("\\midrule")
    # Bottom red Relative improvement row on primary quality endpoint PVT (%)
    bases = [m for m in order if m != REF and done(rows[m]) and rows[m].get("pvt_success") is not None]
    if done(ref) and ref.get("pvt_success") is not None and bases:
        ref_v = float(ref["pvt_success"])
        base_v = max(float(rows[m]["pvt_success"]) for m in bases)
        gain = 100.0 * (ref_v - base_v) / base_v
        if gain > 0:
            lines.append("\\midrule")
            lines.append(" & ".join([r"\textcolor[HTML]{FF0000}{\textbf{Relative improvement}}",
                                     f"\\textcolor[HTML]{{FF0000}}{{\\textbf{{+{num2(gain)}\\%}}}}",
                                     "--", "--", "--", "--"]) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    (OUT / fname).write_text("\n".join(lines) + "\n")


def ablation_table(s, fname, metrics, allow_incomplete=False):
    """Architectural module ablations of SPECTRA (excluding shared prompt-context toggle spectra_noknow)."""
    rows = {k: v for k, v in s["rows"].items() if k != "spectra_noknow"}
    ref = rows.get(REF)
    show = {m: allow_incomplete or done(r) for m, r in rows.items()}
    head = ["Variant"] + [lab for _, lab in metrics] + ["$\\Delta$ (pp)", "$p_\\mathrm{Holm}$"]
    lines = incomplete_note(s) + ["\\begin{tabular}{l" + "r" * (len(head) - 1) + "}", "\\toprule",
                                  " & ".join(head) + " \\\\", "\\midrule"]
    order = [REF] + [k for k in rows if k != REF]
    for m in order:
        r, t = rows[m], s["tests"].get(m)
        vals = [mark(NAME.get(m, m.replace("_", "\\_")) if m != REF else r"Full \sys", r)]
        for k, _ in metrics:
            fn = pct if k in ("closure", "pvt_success", "tt_success", "nominal_closure") else num2
            cell_txt = fmt(r, k, fn, show[m])
            if m == REF and k in ("closure", "pvt_success") and done(r):
                cell_txt = f"\\textbf{{{cell_txt}}}"
            vals.append(cell_txt)
        if m != REF and not (show[m] and show.get(REF)):
            vals += [MISSING, MISSING]
        elif m == REF or ref is None or r.get("closure") is None or ref.get("closure") is None:
            vals += ["--", "--"]
        else:
            raw_d = f"{100.0 * (float(r['closure']) - float(ref['closure'])):+.2f}"
            d_str = "0.00" if raw_d in ("+0.00", "-0.00") else raw_d.replace("-", "$-$", 1)
            vals += [d_str, pv(t)]
        lines.append(" & ".join(vals) + " \\\\")
        if m == REF:
            lines.append("\\midrule")
    lines += ["\\bottomrule", "\\end{tabular}"]
    (OUT / fname).write_text("\n".join(lines) + "\n")


def backbone_table(allow_incomplete=False):
    """Cross-tier capability scaling of SPECTRA across Claude Haiku 5.5, Claude Sonnet 5.5, and Claude Opus 5.5."""
    tiers = [("Claude Haiku 5.5", "haiku"), ("Claude Sonnet 5.5", "sonnet"), ("Claude Opus 5.5", "opus")]
    tracks = [("Fixed-topology", "bb_ft"), ("End-to-end", "bb_e2e")]
    rows_out, used = [], []
    for track_label, prefix in tracks:
        ss = [(tier_name, load(f"{prefix}_{slug}")) for tier_name, slug in tiers]
        if not any(s for _, s in ss):
            continue
        used += [s for _, s in ss if s]
        t_records = {tier_name: (s or {}).get("rows", {}).get(REF) for tier_name, s in ss}
        # Rank across the 3 model tiers per track
        col_defs = [("closure", True, pct), ("tt_success", True, pct),
                    ("pvt_success", True, pct), ("mean_pvt_violation", False, num4)]
        col_ranks = {}
        for k, hi, _ in col_defs:
            vals = sorted({round(float(r[k]), 12) for r in t_records.values() if done(r) and r.get(k) is not None},
                          reverse=hi)
            col_ranks[k] = (vals[0] if vals else None, vals[1] if len(vals) > 1 else None)
        for idx, (tier_name, _) in enumerate(tiers):
            r = t_records[tier_name]
            cells = [track_label if idx == 0 else "", tier_name]
            for k, _, fn in col_defs:
                if done(r) and r.get(k) is not None:
                    bv, rv = col_ranks[k]
                    cells.append(style_cell(fn(r[k]), r[k], bv, rv, True))
                elif not allow_incomplete:
                    cells.append(MISSING)
                else:
                    cells.append(mark(fn(r.get(k)), r) if r and r.get("cells") else "--")
            rows_out.append(" & ".join(cells) + " \\\\")
        rows_out.append("\\midrule")
    if not rows_out:
        return
    lines = ["% Cross-tier capability scaling of SPECTRA across model tiers"] + incomplete_note(*used) + \
            ["\\begin{tabular}{llrrrr}", "\\toprule",
             "Track & Backbone & Closure (\\%) & TT (\\%) & PVT (\\%) & Viol. \\\\",
             "\\midrule"] + rows_out[:-1] + ["\\bottomrule", "\\end{tabular}"]
    (OUT / "backbone.tex").write_text("\n".join(lines) + "\n")


FAMILY = {"opamp": "Op-Amp", "amp": "Amp", "tia": "TIA", "cmirror": "Mirror", "ldo": "LDO", "ref": "Ref",
          "comparator": "Comp.", "filter": "Filter", "vco": "VCO", "latch": "Latch", "schmitt": "Schmitt",
          "opamp_app": "Op-Amp App.", "analoggym_amp": "AnalogGym"}


def family_table(s, fname, allow_incomplete=False):
    """Closure (%) per family for every row; the best complete row of each family is bold."""
    rows = s["rows"]
    order = [REF] + [m for m in rows if m != REF]
    fams = sorted({f for r in rows.values() for f in (r.get("by_family") or {})},
                  key=lambda f: (list(FAMILY).index(f) if f in FAMILY else 99, f))
    best = {}
    for f in fams:
        xs = [float(rows[m]["by_family"][f]) for m in order
              if done(rows[m]) and (rows[m].get("by_family") or {}).get(f) is not None]
        best[f] = max(xs) if xs else None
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
            elif done(r) and best[f] is not None and abs(float(v) - best[f]) < 1e-12:
                cells.append(f"\\textbf{{{num2(100.0 * float(v))}}}")
            else:
                cells.append(num2(100.0 * float(v)))
        lines.append(" & ".join([mark(NAME.get(m, m.replace("_", "\\_")), r)] + cells) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    (OUT / fname).write_text("\n".join(lines) + "\n")


def cost_table(allow_incomplete=False):
    lines = ["% Wall (min): per-cell wall-clock. Units: budget-charged condition units, verifier simulations excluded.",
             "\\begin{tabular}{llrrrr}", "\\toprule",
             "Track & Method & Units & Calls & kTokens & Wall (min) \\\\", "\\midrule"]
    any_ = False
    for view, name in (("Fixed-topology", "fix"), ("End-to-end", "e2e")):
        s = load(name)
        if not s:
            continue
        any_ = True
        for i, (m, r) in enumerate(s["rows"].items()):
            show = allow_incomplete or done(r)
            lines.append(" & ".join([view if i == 0 else "", mark(NAME.get(m, m.replace("_", "\\_")), r),
                                     fmt(r, "mean_sims", num2, show),
                                     fmt(r, "mean_calls", num2, show),
                                     fmt(r, "mean_tokens", lambda v: num2(float(v) / 1e3), show),
                                     fmt(r, "mean_wall_s", lambda v: num2(float(v) / 60.0), show)])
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
    if fix_nat:
        main_table(fix_nat, "main_nat.tex", allow_incomplete=inc, rel_impr=True)
    if fix:
        main_table(fix, "main_fix.tex", allow_incomplete=inc, rel_impr=False)
    if e2e:
        main_table(e2e, "main_e2e.tex", allow_incomplete=inc, rel_impr=False)
    ag = load("ag_fix")
    if ag:
        main_table(ag, "main_gym.tex", allow_incomplete=inc, rel_impr=False)
    a3 = load("fixabl_a3")
    if a3:
        ablation_table(a3, "ablation_3seeds.tex",
                       [("closure", "Closure (\\%)"), ("pvt_success", "PVT (\\%)"),
                        ("nominal_closure", "Nominal (\\%)"), ("mean_sims", "Units")], inc)
    pE = load("fixabl_pE")
    if pE:
        protocol_table(pE, "pvt_protocols.tex", inc)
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
