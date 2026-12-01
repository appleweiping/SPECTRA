"""Generate paper/shared/c27_numbers.tex from task files and C27 aggregate JSONs.

Every number quoted in the 2027 manuscripts comes from this file.  Missing aggregates produce
the placeholder "\\textbf{??}" so an incomplete build is visible in the PDF.  So do rows with fewer cells than
expected (and tests and best-baseline macros that involve such a row) unless --allow-incomplete is given.

  PYTHONPATH=. python3 scripts/c27_numbers.py [--allow-incomplete]
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from spectra.paths import ROOT

OUT = ROOT / "paper" / "shared" / "c27_numbers.tex"
RES = ROOT / "results"
MISSING = r"\textbf{??}"


def holm_adjust(ps):
    """Holm step-down adjusted p-values, in the input order."""
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    out, run = [0.0] * len(ps), 0.0
    for k, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - k) * ps[i]))
        out[i] = run
    return out


def tasks(name):
    p = ROOT / "data" / "bench" / name
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []


def load(name):
    p = RES / f"{name}.json"
    return json.loads(p.read_text()) if p.exists() else None


def pct(v, d=1):
    return MISSING if v is None else f"{100 * v:.{d}f}\\%"


def num(v, d=2):
    """Round half up (a median of 146.5 units prints as 147), unlike Python's round-half-even formatting."""
    if v is None:
        return MISSING
    from decimal import ROUND_HALF_UP, Decimal
    return str(Decimal(repr(float(v))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))


def sgn(x):
    """Signed one-decimal number; a value that rounds to zero prints as 0.0 (no signed zero)."""
    t = f"{x:+.1f}"
    return "0.0" if t in ("+0.0", "-0.0") else t


def intf(v):
    return MISSING if v is None else f"{int(round(v)):,}".replace(",", "{,}")


def pval(p):
    if p is None:
        return MISSING
    if p < 1e-4:
        exp = int(f"{p:.0e}".split("e")[1])
        return f"$<10^{{{exp + 1}}}$"
    return f"{p:.3f}" if p >= 0.001 else f"{p:.1e}"


def macro_name(*parts):
    s = "".join(p[:1].upper() + p[1:] for p in parts)
    return "".join(ch for ch in s if ch.isalpha())


ALIASES = {"spectra": "Spectra", "analogcoder": "AnalogCoder", "ado_llm": "AdoLlm", "anaflow": "AnaFlow",
           "artisan": "Artisan", "autosizer": "AutoSizer", "atlas": "Atlas", "glova": "Glova",
           "classical_tpe": "Tpe", "classical_cmaes": "Cmaes", "classical_random": "Random",
           "direct": "Direct", "genbo": "GenTpe", "amsgen": "AmsGen", "spectra_min": "SpectraMin",
           "spectra_nointent": "NoIntent", "spectra_nodiag": "NoDiag", "spectra_norefine": "NoRefine",
           "spectra_noknow": "NoKnow", "spectra_pvt_fullgrid": "PvtFull", "spectra_pvt_fixed3": "PvtFixed",
           "spectra_nopolish": "NoPolish", "spectra_lhs": "Lhs", "spectra_pvt_adaptive": "PvtAdaptive",
           "spectra_pvt_all": "PvtAll", "spectra_v1": "SpectraVone", "spectra_noguard": "NoGuard",
           "spectra_randorder": "RandOrder", "spectra_noforecast": "NoForecast",
           "spectra_pvt_classic5": "PvtClassic", "spectra_pvt_ttgate": "PvtTTGate", "spectra_pvt_prior5": "PvtPrior",
           "spectra_pvt_ttgate_ee": "PvtTTGateEE", "spectra_pvt_noee": "PvtNoEE"}


BASELINE_NAMES = {"analogcoder": "AnalogCoder", "ado_llm": "ADO-LLM", "anaflow": "AnaFlow", "artisan": "Artisan",
                  "autosizer": "AutoSizer", "atlas": "ATLAS", "glova": "GLOVA", "classical_tpe": "TPE",
                  "classical_cmaes": "CMA-ES", "direct": "AnalogCoder", "genbo": "Gen+TPE",
                  "amsgen": "AMSnet-KG"}


def complete(row):
    return row.get("cells", 0) >= row.get("expected", float("inf"))


def emit_summary(lines, prefix, summary, allow_incomplete=False):
    """Row and test macros of one matrix; a macro that uses an incomplete row is ?? unless allow_incomplete,
    except <Prefix><Alias>Cells and Expected, which are always printed.  Tests: Holm-adjusted Wilcoxon p (P),
    unadjusted Wilcoxon p, task-level W/T/L and exact sign test p; the co-primary PVT test on robust tasks uses the
    same names with a Pvt infix (e.g. FixAnaFlowPvtP)."""
    if summary is None:
        return
    rows = summary["rows"]
    ok = {m: allow_incomplete or complete(r) for m, r in rows.items()}

    def nc(name, value, valid):
        lines.append(f"\\newcommand{{\\{name}}}{{{value if valid else MISSING}}}")

    for m, r in rows.items():
        a = ALIASES.get(m, macro_name(m))
        for key, fmt in (("closure", pct), ("tt_success", pct), ("pvt_success", pct), ("nominal_closure", pct)):
            nc(f"{prefix}{a}{macro_name(key)}", fmt(r.get(key)), ok[m])
        ci = r.get("closure_ci") or [None, None]
        nc(f"{prefix}{a}ClosureCI", f"[{pct(ci[0], 0)[:-2] if ci[0] is not None else '??'}, "
                                    f"{pct(ci[1], 0)[:-2] if ci[1] is not None else '??'}]", ok[m])
        nc(f"{prefix}{a}TTViol", num(r.get('mean_tt_violation'), 3), ok[m])
        nc(f"{prefix}{a}PVTViol", num(r.get('mean_pvt_violation'), 3), ok[m])
        nc(f"{prefix}{a}Sims", num(r.get('mean_sims'), 0), ok[m])
        nc(f"{prefix}{a}SimsSucc", num(r.get('median_sims_success'), 0), ok[m])
        nc(f"{prefix}{a}Calls", num(r.get('mean_calls'), 1), ok[m])
        nc(f"{prefix}{a}KTok", num((r.get('mean_tokens') or 0) / 1000 if r.get('mean_tokens') is not None else None, 1),
           ok[m])
        # never masked: the manuscript needs them to disclose a shortfall (e.g. 170/180 cells)
        nc(f"{prefix}{a}Cells", r.get('cells'), True)
        nc(f"{prefix}{a}Expected", r.get('expected', MISSING), True)
    ref = summary.get("ref", "spectra")
    for block, infix in (("tests", ""), ("pvt_tests", "Pvt")):
        for m, t in (summary.get(block) or {}).items():
            a = ALIASES.get(m, macro_name(m))
            valid = ok.get(m, False) and ok.get(ref, False)
            ties = t["task_n"] - t["task_wins"] - t["task_losses"]
            nc(f"{prefix}{a}{infix}P", pval(t.get("holm_p")), valid)
            nc(f"{prefix}{a}{infix}WilcoxonP", pval(t.get("wilcoxon_p")), valid)
            nc(f"{prefix}{a}{infix}TaskWTL", f"{t['task_wins']}/{ties}/{t['task_losses']}", valid)
            nc(f"{prefix}{a}{infix}SignP", pval(t.get("task_sign_p")), valid)
            if not infix:     # cell-level wins/losses (not the pre-registered unit; kept for the appendix)
                nc(f"{prefix}{a}CellWL", f"{t['wins']}/{t['losses']}", valid)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--allow-incomplete", action="store_true",
                    help="emit numbers for rows with fewer cells than expected instead of ??")
    a = ap.parse_args()
    lines = ["% auto-generated by scripts/c27_numbers.py -- do not edit by hand"]
    if a.allow_incomplete:
        lines.append("% --allow-incomplete: rows with fewer cells than expected are NOT masked")
    alltasks = tasks("all_tasks.jsonl")
    fams = Counter(t["family"] for t in alltasks)
    designer = tasks("designer_tasks.jsonl")
    primary = tasks("E1_primary.jsonl")
    sizing36 = tasks("paper_sizing_tasks.jsonl")
    sizing92 = tasks("all_sizing_tasks.jsonl")
    dev = tasks("dev24_sizing_tasks.jsonl")          # pre-registered development split
    held = tasks("heldout_tasks.jsonl")
    lines += [
        f"\\newcommand{{\\NTasksTotal}}{{{len(alltasks)}}}",
        f"\\newcommand{{\\NFamilies}}{{{len(fams)}}}",
        f"\\newcommand{{\\NDesigner}}{{{len(designer)}}}",
        f"\\newcommand{{\\NCertified}}{{{len(alltasks) - len(designer)}}}",
        f"\\newcommand{{\\NPrimary}}{{{len(primary)}}}",
        f"\\newcommand{{\\NPrimaryRobust}}{{{sum(1 for t in primary if t.get('robust'))}}}",
        f"\\newcommand{{\\NPrimaryTThree}}{{{sum(1 for t in primary if not t.get('robust'))}}}",
        f"\\newcommand{{\\NSizTasks}}{{{len(sizing36)}}}",
        f"\\newcommand{{\\NSizRobust}}{{{sum(1 for t in sizing36 if t.get('robust'))}}}",
        f"\\newcommand{{\\NSizFamilies}}{{{len({t['family'] for t in sizing36})}}}",
        f"\\newcommand{{\\NSizAll}}{{{len(sizing92)}}}",
        f"\\newcommand{{\\NDevTasks}}{{{len(dev)}}}",
        f"\\newcommand{{\\NHeld}}{{{len(held) or MISSING}}}",
        f"\\newcommand{{\\NHeldRobust}}{{{sum(1 for t in held if t.get('robust')) or MISSING}}}",
        f"\\newcommand{{\\NHeldNominal}}{{{sum(1 for t in held if not t.get('robust')) or MISSING}}}",
        f"\\newcommand{{\\NHeldFamilies}}{{{len({t['family'] for t in held}) or MISSING}}}",
        f"\\newcommand{{\\NHeldTemplates}}{{{len({t['ref']['template'] for t in held}) or MISSING}}}",
        # references whose frontier refinement moved the archive point (build_heldout.py: ref.frontier_refined)
        f"\\newcommand{{\\NHeldRefined}}{{{sum(1 for t in held if t['ref'].get('frontier_refined')) if held else MISSING}}}",
        f"\\newcommand{{\\NHeldUnrefined}}"
        f"{{{sum(1 for t in held if not t['ref'].get('frontier_refined')) if held else MISSING}}}",
        "\\newcommand{\\NTemplates}{28}",
        "\\newcommand{\\NExploreEvals}{17{,}390}",
        "\\newcommand{\\NPVT}{45}",
    ]
    # protocol constants, read from the code and data rather than typed
    from scripts.run_bench import budget_for
    lines += [
        f"\\newcommand{{\\BudgetCalls}}{{{budget_for({'robust': False}).llm_calls}}}",
        f"\\newcommand{{\\BudgetSims}}{{{budget_for({'robust': False}).sims}}}",
        f"\\newcommand{{\\BudgetSimsRobustEte}}{{{budget_for({'robust': True}).sims}}}",
    ]
    man = ROOT / "data" / "bench" / "heldout_manifest.json"
    if man.exists():
        md = json.loads(man.read_text()).get("min_distance_to_v1_reference") or {}
        lines += [f"\\newcommand{{\\VOneMinDist}}{{{num(md.get('rule'), 2)}}}",
                  f"\\newcommand{{\\VOneMinDistAchieved}}{{{num(md.get('min'), 3)}}}",
                  f"\\newcommand{{\\VOneMedianDist}}{{{num(md.get('median'), 2)}}}"]
    try:   # spacing of the exploration archives behind the held-out slots (normalised RMS distance)
        import numpy as np
        from scripts.build_heldout import SLOTS_H, _unit
        from scripts.build_bench import EXP as ARCH
        sp = []
        for slots in SLOTS_H.values():
            for tag, _, _ in slots:
                X = np.array([_unit(tag.split("@")[0], json.loads(l)["x"]) for l in open(ARCH / f"{tag}.jsonl")
                              if l.strip()])
                if len(X) < 3:
                    continue
                X = X[np.random.default_rng(0).choice(len(X), min(len(X), 600), replace=False)]
                D = np.sqrt(((X[:, None] - X[None]) ** 2).mean(-1))
                np.fill_diagonal(D, np.inf)
                sp.append(float(np.median(D.min(1))))
        lines += [f"\\newcommand{{\\ArchiveNNSpacing}}{{{num(float(np.median(sp)), 3)}}}",
                  f"\\newcommand{{\\ArchiveNNSpacingMin}}{{{num(min(sp), 2)}}}",
                  f"\\newcommand{{\\ArchiveNNSpacingMax}}{{{num(max(sp), 2)}}}"]
    except (OSError, ImportError, ValueError):
        pass
    gym = tasks("analoggym_sizing_tasks.jsonl")
    lines += [
        f"\\newcommand{{\\NGymTasks}}{{{len(gym) or MISSING}}}",
        f"\\newcommand{{\\NGymTopologies}}{{{len({t['sizing']['template'] for t in gym}) or MISSING}}}",
        f"\\newcommand{{\\NGymRobust}}{{{sum(1 for t in gym if t.get('robust')) or MISSING}}}",
    ]
    # AnalogGym targets relaxed to the CMA-ES certificate (data/bench/analoggym_certificates.json, field "relaxed")
    cert = ROOT / "data" / "bench" / "analoggym_certificates.json"
    if cert.exists():
        ct = json.loads(cert.read_text())["tasks"]
        rob = {t["id"] for t in gym if t.get("robust")}
        rel = [k for k, v in ct.items() if v.get("relaxed")]
        lines += [f"\\newcommand{{\\NGymRelaxed}}{{{len(rel)}}}",
                  f"\\newcommand{{\\NGymRelaxedRobust}}{{{sum(1 for k in rel if k in rob)}}}",
                  f"\\newcommand{{\\NGymRelaxedNominal}}{{{sum(1 for k in rel if k not in rob)}}}"]
    # AnalogGym topologies of the development-time pilots (results/analoggym_*.json, run before the method freeze)
    pilot = set()
    for p in RES.glob("analoggym_*.json"):
        try:
            d = json.loads(p.read_text())
        except ValueError:
            continue
        if isinstance(d, dict):
            pilot |= {r["task"] for r in d.get("rows", []) if isinstance(r, dict) and r.get("topology_sha256")}
    lines.append(f"\\newcommand{{\\NGymPilotTopologies}}{{{len(pilot) or MISSING}}}")
    # op-amp application tasks of SPECTRA-Bench-H whose closed-loop gain targets are all attenuations (< 0.1 V/V)
    gains = {t["id"]: [abs(t["ref_metrics"][sp["metric"]]) for sp in t["specs"] if sp["metric"] in ("a1", "a2")]
             for t in held if t["family"] == "opamp_app"}
    small = [g for g in gains.values() if g and max(g) < 0.1]
    flat = [x for g in small for x in g]
    lines += [f"\\newcommand{{\\NHeldAppSmallGain}}{{{len(small)}}}",
              f"\\newcommand{{\\HeldAppGainMin}}{{{f'{min(flat):.1g}' if flat else MISSING}}}",
              f"\\newcommand{{\\HeldAppGainMax}}{{{f'{max(flat):.1g}' if flat else MISSING}}}"]
    # SPECTRA-Bench-H matrices (scripts/aggregate_h27.py)
    for prefix, name in (("Nat", "h27_fix_nat_summary"), ("Fix", "h27_fix_summary"), ("Ete", "h27_e2e_summary"),
                         ("FixAbl", "h27_fixabl_a_summary"), ("PvtAbl", "h27_fixabl_p_summary"),
                         ("EteAbl", "h27_e2eabl_summary"), ("BbFtHaiku", "h27_bb_ft_haiku_summary"),
                         ("BbFtOpus", "h27_bb_ft_opus_summary"), ("BbEteHaiku", "h27_bb_e2e_haiku_summary"),
                         ("BbEteOpus", "h27_bb_e2e_opus_summary"), ("BbFtSonnet", "h27_bb_ft_sonnet_summary"),
                         ("BbEteSonnet", "h27_bb_e2e_sonnet_summary"), ("Gym", "h27_ag_fix_summary"), ("FixAblThree", "h27_fixabl_a3_summary"),
                         ("PvtAblThree", "h27_fixabl_p3_summary"), ("FixFloor", "h27_fix_floor_summary"),
                         ("PvtAblE", "h27_fixabl_pE_summary"),
                         ("GymRegex", "h27_ag_fix_regex_summary")):
        summ = load(name)
        emit_summary(lines, prefix, summ, a.allow_incomplete)
        if summ:
            # paired per-task difference of the reference row minus each row (percentage points) and its 95% CI
            for m, t in (summ.get("tests") or {}).items():
                r = summ["rows"].get(m) or {}
                ok = a.allow_incomplete or (complete(r) and complete(summ["rows"].get("spectra") or {}))
                d, ci_ = t.get("mean_task_diff"), t.get("diff_ci")
                al = ALIASES.get(m, macro_name(m))
                lines.append(f"\\newcommand{{\\{prefix}{al}Diff}}{{{f'{sgn(100 * float(d))}' if d is not None and ok else MISSING}}}")
                if ci_ and ci_[0] is not None:
                    lines.append(f"\\newcommand{{\\{prefix}{al}DiffCI}}"
                                 f"{{{f'[{sgn(100 * ci_[0])}, {sgn(100 * ci_[1])}]' if ok else MISSING}}}")
        if summ and prefix in ("Nat", "Fix", "Ete", "Gym", "GymRegex"):
            # strongest non-SPECTRA row by closure (SPECTRA-min is our own variant and is excluded); undefined
            # while any baseline row is incomplete
            base = {m: r for m, r in summ["rows"].items() if m not in ("spectra", "spectra_min")}
            # same rule as h27_tables.main_table: only complete rows can be the strongest baseline
            others = [(r["closure"], m) for m, r in base.items()
                      if r.get("closure") is not None and r["cells"] and complete(r)]
            valid = a.allow_incomplete or all(complete(r) for r in base.values())
            if others:
                best_c, best_m = max(others)
                lines.append(f"\\newcommand{{\\{prefix}BestBaselineClosure}}{{{pct(best_c) if valid else MISSING}}}")
                lines.append(f"\\newcommand{{\\{prefix}BestBaselineName}}"
                             f"{{{BASELINE_NAMES.get(best_m, best_m) if valid else MISSING}}}")
    tot = load("h27_compute_totals")
    if tot:
        # NSimUnitsTotal = budget-charged units + verifier condition units; see the totals' "note"
        lines += [f"% compute totals cover {', '.join(tot.get('experiments') or ['?'])} only",
                  f"\\newcommand{{\\NRunCells}}{{{intf(tot['cells'])}}}",
                  f"\\newcommand{{\\NLLMCallsTotal}}{{{intf(tot['calls'])}}}",
                  f"\\newcommand{{\\NTokensTotal}}{{{num(tot['tokens'] / 1e6, 0)}\\,M}}",
                  f"\\newcommand{{\\NSimUnitsTotal}}{{{intf(tot['sims'])}}}",
                  f"\\newcommand{{\\NSimUnitsSearch}}{{{intf(tot.get('sims_search'))}}}",
                  f"\\newcommand{{\\NSimUnitsVerify}}{{{intf(tot.get('sims_verify'))}}}",
                  f"\\newcommand{{\\NWallHoursTotal}}{{{intf(tot['wall_hours'])}}}"]
    gtot = load("ag_compute_totals")
    if gtot:
        lines += [f"\\newcommand{{\\GymRunCells}}{{{intf(gtot['cells'])}}}",
                  f"\\newcommand{{\\GymLLMCallsTotal}}{{{intf(gtot['calls'])}}}",
                  f"\\newcommand{{\\GymSimUnitsTotal}}{{{intf(gtot['sims'])}}}",
                  f"\\newcommand{{\\GymWallHours}}{{{intf(gtot['wall_hours'])}}}"]
    # exploratory corner-protocol study (scripts/protocol_study.py)
    ps = load("protocol_study")
    if ps:
        ext = []
        for m, r in ps["rows"].items():
            a_ = ALIASES.get(m, macro_name(m))
            ok = r.get("complete")
            for key, val in (("Exchange", r.get("pvt_exchange")), ("Fixed", r.get("pvt_fixed3")),
                             ("Full", r.get("pvt_fullgrid")), ("Classic", r.get("pvt_classic5")),
                             ("TTGate", r.get("pvt_ttgate"))):
                if key in ("Classic", "TTGate"):
                    if f"cells_{key.lower().replace('classic', 'classic5')}" in r or val is not None:
                        done_ = r.get("complete_classic5" if key == "Classic" else "complete_ttgate")
                        lines.append(f"\\newcommand{{\\Proto{a_}{key}}}{{{pct(val) if val is not None and done_ else MISSING}}}")
                    continue
                if val is not None or key != "Full":
                    lines.append(f"\\newcommand{{\\Proto{a_}{key}}}{{{(pct(val) if val is not None and ok else MISSING)}}}")
            d_ = r.get("delta")       # percentage points, without a percent sign
            lines.append(f"\\newcommand{{\\Proto{a_}Delta}}{{{f'{sgn(100 * d_)}' if d_ is not None and ok else MISSING}}}")
            q = r.get("p_holm")
            lines.append(f"\\newcommand{{\\Proto{a_}PHolm}}{{{pval(q) if q is not None and ok else MISSING}}}")
            lines.append(f"\\newcommand{{\\Proto{a_}WTL}}{{{r['wins']}/{r['ties']}/{r['losses']}}}")
            for tag, key in (("classic5", "Classic"), ("ttgate", "TTGate"), ("fullgrid", "Full")):
                if f"p_vs_{tag}" in r:   # exchange vs this arm, Holm over the rows that ran it
                    q_ = r.get(f"p_holm_vs_{tag}")
                    lines.append(f"\\newcommand{{\\Proto{a_}P{key}}}{{{pval(q_) if q_ is not None else MISSING}}}")
            if m != "spectra" and ok:
                ext.append(r)
        if ext:
            lines.append(f"\\newcommand{{\\ProtoExtMeanExchange}}{{{pct(sum(r['pvt_exchange'] for r in ext) / len(ext))}}}")
            lines.append(f"\\newcommand{{\\ProtoExtMeanFixed}}{{{pct(sum(r['pvt_fixed3'] for r in ext) / len(ext))}}}")
    # model-response cache: responses whose text contains tool-call markup (all tools are disabled in the CLI call,
    # so such markup is plain text and nothing runs)
    n_cache = n_markup = n_scratch = 0
    for f in (ROOT / "data" / "llm_cache").glob("*/*.json"):
        try:
            t = json.loads(f.read_text()).get("text") or ""
        except (OSError, ValueError):
            continue
        n_cache += 1
        n_markup += ("<invoke name=" in t) or ("<function_calls>" in t)
        n_scratch += "scratchpad" in t
    if n_cache:
        lines += [f"\\newcommand{{\\NCacheResponses}}{{{intf(n_cache)}}}",
                  f"\\newcommand{{\\NCacheToolMarkup}}{{{n_markup}}}",
                  f"\\newcommand{{\\NCacheScratchpad}}{{{n_scratch}}}"]
    # Addendum F factorial (scripts/factorial_f.py): early exit x promotion, SPECTRA, robust tasks, seeds 0-2
    ff = load("factorial_f")
    if ff:
        names = {"PE": "PromEE", "E": "EEOnly", "P": "PromOnly", "N": "Neither"}
        for k, r in ff["arms"].items():
            ok_ = r.get("complete")
            lines.append(f"\\newcommand{{\\FacF{names[k]}Pvt}}{{{pct(r['pvt']) if ok_ and r['pvt'] is not None else MISSING}}}")
            units_ = f"{r['units']:.0f}" if ok_ and r["units"] is not None else MISSING
            lines.append(f"\\newcommand{{\\FacF{names[k]}Units}}{{{units_}}}")
        for name, e in (ff.get("effects") or {}).items():
            ci = e.get("ci")
            lines += [f"\\newcommand{{\\FacF{name}Diff}}{{{sgn(100 * e['diff'])}}}",
                      f"\\newcommand{{\\FacF{name}CI}}{{{f'[{sgn(100 * ci[0])}, {sgn(100 * ci[1])}]' if ci else MISSING}}}",
                      f"\\newcommand{{\\FacF{name}P}}{{{pval(e['p_holm'])}}}",
                      f"\\newcommand{{\\FacF{name}WL}}{{{e['wins']}/{e['losses']}}}"]
        for name, e in (ff.get("secondary") or {}).items():
            ci = e.get("ci")
            lines += [f"\\newcommand{{\\FacF{name}Diff}}{{{sgn(100 * e['diff'])}}}",
                      f"\\newcommand{{\\FacF{name}CI}}{{{f'[{sgn(100 * ci[0])}, {sgn(100 * ci[1])}]' if ci else MISSING}}}",
                      f"\\newcommand{{\\FacF{name}P}}{{{pval(e['p'])}}}"]
    # secondary analyses (scripts/h27_analyses.py)
    an = load("h27_analyses")
    if an:
        for view, pre in (("fix", "Fix"), ("e2e", "Ete")):
            for m, t in (an.get(f"template_test_{view}") or {}).items():
                if t:
                    lines.append(f"\\newcommand{{\\Tmpl{pre}{ALIASES.get(m, macro_name(m))}P}}"
                                 f"{{{pval(t.get('p_holm', t['p']))}}}")
            for m, r in (an.get(f"ranking_{view}") or {}).items():
                if m != "tasks":
                    lines.append(f"\\newcommand{{\\Rank{pre}{ALIASES.get(m, macro_name(m))}}}{{{r['mean_rank']:.2f}}}")
                    lines.append(f"\\newcommand{{\\Rank{pre}{ALIASES.get(m, macro_name(m))}First}}{{{100 * r['p_first']:.0f}\\%}}")
            sens = an.get(f"sensitivity_{view}") or {}
            if sens:
                lines.append(f"\\newcommand{{\\Sens{pre}Tasks}}{{{sens['tasks_kept']}}}")
                for m, c in sens["closure"].items():
                    if c is not None:
                        lines.append(f"\\newcommand{{\\Sens{pre}{ALIASES.get(m, macro_name(m))}}}{{{pct(c)}}}")
                # paired task-level Wilcoxon on the kept tasks; PHolm is Holm over the external rows
                # (SPECTRA-min, an ablation, is reported unadjusted as in the primary analysis)
                sp = {m: q for m, q in (sens.get("wilcoxon_p") or {}).items() if q is not None}
                ext_ = [m for m in sp if m != "spectra_min"]
                hq = dict(zip(ext_, holm_adjust([sp[m] for m in ext_])))
                for m, q in sp.items():
                    a_ = ALIASES.get(m, macro_name(m))
                    lines.append(f"\\newcommand{{\\Sens{pre}{a_}P}}{{{pval(q)}}}")
                    if m in hq:
                        lines.append(f"\\newcommand{{\\Sens{pre}{a_}PHolm}}{{{pval(hq[m])}}}")
    # units spent in the verification oracle per robust cell (scripts/h27_analyses.py, failures_and_verification);
    # the full-grid arms evaluate every condition inside the search and have no separate verification step
    fv = (an or {}).get("failures_and_verification") or {}
    for key, pre in (("H27_FIX", "Fix"), ("H27_FIXABL_P", "PvtArm"), ("H27_NATPVT", "ProtoFixed"),
                     ("H27_NATCLASSIC", "ProtoClassic"), ("H27_NATTTGATE", "ProtoTTGate")):
        for k, v in fv.items():
            exp_, row = k.split("/")
            m = row.split("@")[0]
            if exp_ != key or not row.endswith("@claude-sonnet-5-5") or "fullgrid" in m:
                continue
            u = v.get("verify_units_per_robust_cell")
            if u is not None:
                lines.append(f"\\newcommand{{\\VerUnits{pre}{ALIASES.get(m, macro_name(m))}}}{{{u:.0f}}}")
    if an:
        cr = an.get("closure_route_gym_ast") or {}
        if cr.get("closed"):
            lines.append(f"\\newcommand{{\\GymSpectraClosedIntentPct}}"
                         f"{{{100 * cr['closed_by_final_space'].get('intent', 0) / cr['closed']:.0f}\\%}}")
    # corner-forecast evaluation (scripts/corner_forecast_eval.py on H27_FIX robust designs)
    cx = load("corner_forecast_eval_h27")
    if cx:
        sm = cx["summary"]
        lines += [f"\\newcommand{{\\CxDesigns}}{{{sm['n_designs']}}}",
                  f"\\newcommand{{\\CxFailDesigns}}{{{sm['n_pvt_fail_designs']}}}",
                  f"\\newcommand{{\\CxPriorFirstFail}}{{{num(sm['prior_first_fail_mean'], 1)}}}",
                  f"\\newcommand{{\\CxRandomFirstFail}}{{{num(sm['random_first_fail_mean'], 1)}}}"]
        for k, word in (("2", "Two"), ("4", "Four"), ("8", "Eight")):
            r = sm.get(k) or sm.get(int(k)) or {}
            for key, name, d in (("median_rho", "Rho", 2), ("mean_forecast_first_fail", "ForecastFirstFail", 1),
                                 ("mean_prior_first_fail_same_held", "PriorFirstFailHeld", 1),
                                 ("first_batch_differs_frac", "FirstBatchDiffers", None),
                                 ("forecast_all_zero_frac", "AllZero", None), ("top3_worst_recall", "TopThree", None)):
                v = r.get(key)
                if v is not None:
                    lines.append(f"\\newcommand{{\\Cx{name}{word}}}{{{pct(v) if d is None else num(v, d)}}}")
    # mismatch Monte Carlo of PVT-closed designs (scripts/mc_yield_h27.py)
    mc = load("h27_fix_mc_yield")
    if mc and mc.get("summary"):
        lines.append(f"\\newcommand{{\\McSamples}}{{{mc.get('n_samples')}}}")
        for m, r in mc["summary"].items():
            a_ = ALIASES.get(m, macro_name(m))
            lines.append(f"\\newcommand{{\\Mc{a_}Designs}}{{{r['designs']}}}")
            if r.get("mean_yield") is not None:
                lines.append(f"\\newcommand{{\\Mc{a_}Yield}}{{{pct(r['mean_yield'])}}}")
                lines.append(f"\\newcommand{{\\Mc{a_}GeNinety}}{{{r['ge90']}}}")
        # paired view: designs of the same task and seed that both SPECTRA and the row closed under PVT
        yl = mc.get("yield") or {}
        sp_ = yl.get("spectra") or {}
        for m, d in yl.items():
            common = sorted(set(sp_) & set(d)) if m != "spectra" else []
            if common:
                a_ = ALIASES.get(m, macro_name(m))
                lines += [f"\\newcommand{{\\McCommon{a_}N}}{{{len(common)}}}",
                          f"\\newcommand{{\\McCommon{a_}Spectra}}{{{pct(sum(sp_[k] for k in common) / len(common))}}}",
                          f"\\newcommand{{\\McCommon{a_}Row}}{{{pct(sum(d[k] for k in common) / len(common))}}}"]
        lat = [v for d in yl.values() for k, v in d.items() if k.split("-")[1] == "latch"]
        if lat:
            lines.append(f"\\newcommand{{\\McLatchYield}}{{{pct(sum(lat) / len(lat))}}}")
        lat_rows = [sum(v for k, v in d.items() if k.split("-")[1] == "latch") /
                    max(1, sum(1 for k in d if k.split("-")[1] == "latch")) for d in yl.values()
                    if any(k.split("-")[1] == "latch" for k in d)]
        if lat_rows:
            lines.append(f"\\newcommand{{\\McLatchYieldMin}}{{{pct(min(lat_rows))}}}")
            lines.append(f"\\newcommand{{\\McLatchYieldMax}}{{{pct(max(lat_rows))}}}")
    # development split (DEV24, variant selection) and the historical v1 end-to-end study (E1), from raw cells;
    # both were used during development and are reported under their own labels
    def dev_counts(pattern):
        n = ok = 0
        for f in sorted(ROOT.glob(pattern)):
            try:
                r = json.loads(f.read_text())
            except (OSError, ValueError):
                continue
            v = r.get("verify") or {}
            rob = (r.get("task_meta") or {}).get("robust")
            n += 1
            ok += bool(v.get("pvt_pass") if rob and "pvt_pass" in v else v.get("tt_pass"))
        return n, ok
    for name, pat in (("DevTpe", "results/raw/dev/DEV24_TPE/*/*/s*.json"), ("DevLhs", "results/raw/dev/DEV24_LHS/*/*/s*.json"),
                      ("VOneSpectra", "results/raw/E1/spectra/*/s*.json"), ("VOneDirect", "results/raw/E1/direct/*/s*.json"),
                      ("VOneGenTpe", "results/raw/E1/genbo/*/s*.json"), ("VOneSpectraMin", "results/raw/E1/spectra_min/*/s*.json")):
        n, ok = dev_counts(pat)
        if n:
            lines += [f"\\newcommand{{\\{name}Cells}}{{{n}}}", f"\\newcommand{{\\{name}Closed}}{{{ok}}}",
                      f"\\newcommand{{\\{name}Closure}}{{{pct(ok / n)}}}"]
    e4 = load("E4_summary")
    if e4 and e4.get("n_cases"):
        lines += [
            f"\\newcommand{{\\EFourCases}}{{{e4['n_cases']}}}",
            f"\\newcommand{{\\EFourRuleTopOne}}{{{pct(e4['rule']['top1'])}}}",
            f"\\newcommand{{\\EFourRuleTopThree}}{{{pct(e4['rule']['top3'])}}}",
            f"\\newcommand{{\\EFourRawTopOne}}{{{pct(e4['raw']['top1'])}}}",
            f"\\newcommand{{\\EFourRawTopThree}}{{{pct(e4['raw']['top3'])}}}",
            f"\\newcommand{{\\EFourSpectraTopOne}}{{{pct(e4['spectra']['top1'])}}}",
            f"\\newcommand{{\\EFourSpectraTopThree}}{{{pct(e4['spectra']['top3'])}}}",
        ]
    for k, v in (load("h27_extra_numbers") or {}).items():       # scripts/h27_analyses.py
        lines.append(f"\\newcommand{{\\{k}}}{{{v}}}")
    extra = load("c27_extra_numbers")
    if extra:
        for k, v in extra.items():
            lines.append(f"\\newcommand{{\\{k}}}{{{v}}}")
    # Fallback definitions keep the build alive while matrices are still running.
    defined = {l.split("{\\", 1)[1].split("}", 1)[0] for l in lines if l.startswith("\\newcommand")}
    lines.append("% placeholders for macros that are referenced but not yet available")
    import re
    used = set()
    for tex in list((ROOT / "paper").glob("*/sections/*.tex")) + list((ROOT / "paper" / "shared").glob("*.tex")):
        if tex.name == OUT.name or "archive" in tex.parts:
            continue
        used |= set(re.findall(r"\\((?:Nat|Fix|Ete|PvtAbl|FixAbl|EteAbl|Bb|Gym|NHeld|NRun|NLLM|NTok|NSim|NWall|Spectra|Proto|Tmpl|Rank|Sens|Cx|Mc|Sbx|VerUnits|FacF|EFour)[A-Za-z]*)", tex.read_text()))
    for m in sorted(used - defined):
        lines.append(f"\\providecommand{{\\{m}}}{{{MISSING}}}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n")
    print(f"wrote {OUT} with {len(defined)} macros")


if __name__ == "__main__":
    main()
