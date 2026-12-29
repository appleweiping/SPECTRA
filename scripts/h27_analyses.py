"""Secondary statistical analyses of the held-out matrices (docs/EVALUATION_PROTOCOL.md).

  PYTHONPATH=. python3 scripts/h27_analyses.py

Everything is read from results/raw cells and the task files; nothing is simulated.  Writes
results/h27_analyses.json and results/h27_extra_numbers.json (macros picked up by scripts/c27_numbers.py).

1. How SPECTRA closes (fixed topology): final search space of closed cells (intent program vs raw box), how
   many closed after the raw polish, Edit acceptance, raw-fallback rate.
2. Crash and timeout counts per row and matrix.
3. Verification cost: condition units spent in verification batches per robust cell, per row.
4. Template-level test: sign-flip permutation test over templates of the mean per-template closure difference
   (SPECTRA minus row), exact when there are at most 20 templates, Holm over the rows of a view.
5. All-pairs ranking: mean per-task rank of every row (ties share the mean rank), with a template bootstrap
   for the rank of each row and the probability that it ranks first.
6. Held-out separation: held-out tasks whose targets are dominated by a development (v1) task on the same
   template (every target at least as loose, so any design meeting the v1 task meets it), tasks within 15%
   of a v1 task on every shared target, and op-amp application tasks with degenerate gain targets; the main
   comparison is repeated without them.
"""
from __future__ import annotations

import itertools
import json
import math
from collections import defaultdict
from fractions import Fraction

import numpy as np

from scripts.aggregate_c27 import closure, holm, load_tasks, record, template_of, wilcoxon_signed_rank
from spectra.paths import ROOT

B = ROOT / "data" / "bench"
RAW = ROOT / "results" / "raw"
SONNET = "claude-sonnet-5-5"
FT_ROWS = ["spectra", "analogcoder", "ado_llm", "anaflow", "artisan", "autosizer", "atlas", "glova", "classical_tpe",
           "classical_cmaes"]
E2E_ROWS = ["spectra", "direct", "genbo", "amsgen", "spectra_min"]
VIEWS = {"fix": ("H27_FIX", B / "heldout_sizing_tasks.jsonl", FT_ROWS),
         "e2e": ("H27_E2E", B / "heldout_tasks.jsonl", E2E_ROWS)}
SEEDS = (0, 1, 2)


def cells(exp, tasks, method, seeds=SEEDS):
    out = {}
    for tid in tasks:
        for s in seeds:
            r = record(exp, method, SONNET, tid, s)
            if r is not None:
                out[(tid, s)] = r
    return out


def rates(tasks, recs):
    by = defaultdict(list)
    for (tid, _), r in recs.items():
        by[tid].append(Fraction(int(closure(tasks[tid], r))))
    return {tid: sum(v, Fraction(0)) / len(v) for tid, v in by.items() if len(v) == len(SEEDS)}


# ------------------------------------------------------------------ 1. how SPECTRA closes
def closure_route(exp, tasks):
    recs = cells(exp, tasks, "spectra")
    closed = [(k, r) for k, r in recs.items() if closure(tasks[k[0]], r)]
    space = defaultdict(int)
    for _, r in closed:
        space[str(r.get("final_space") or r.get("space") or "unknown")] += 1
    polished_closed = sum(1 for _, r in closed if r.get("polished"))
    edits = [e for r in recs.values() for e in r.get("events", []) if e.get("kind") == "revise" and e.get("action") == "edit"]
    fallback = sum(1 for r in recs.values() if any(e.get("kind") == "intent_fallback_raw" for e in r.get("events", [])))
    return {"cells": len(recs), "closed": len(closed), "closed_by_final_space": dict(space),
            "closed_after_polish": polished_closed, "edits": len(edits),
            "edits_accepted": sum(1 for e in edits if e.get("accepted")), "cells_with_raw_fallback": fallback}


# ------------------------------------------------------------------ 2./3. failures and verification cost
def failures_and_verification():
    out = {}
    for exp_dir in sorted(p for p in RAW.iterdir() if p.is_dir() and (p.name.startswith("H27") or p.name.startswith("AG_"))):
        for row_dir in sorted(p for p in exp_dir.iterdir() if p.is_dir()):
            n = crash = timeout = 0
            vunits, vcells = 0, 0
            for f in row_dir.glob("*/s*.json"):
                try:
                    r = json.loads(f.read_text())
                except (OSError, json.JSONDecodeError):
                    continue
                n += 1
                crash += r.get("status") == "crash"
                timeout += r.get("status") == "timeout"
                ver = [e for e in r.get("events", []) if e.get("kind") in ("corner_exchange_verify", "protocol_v2_verify")]
                if (r.get("task_meta") or {}).get("robust"):
                    vcells += 1
                    vunits += sum(int(e.get("simulated") or 0) for e in ver)
            out[f"{exp_dir.name}/{row_dir.name}"] = {"cells": n, "crash": crash, "timeout": timeout,
                                                     "verify_units_per_robust_cell": (vunits / vcells) if vcells else None}
    return out


# ------------------------------------------------------------------ 4. template-level permutation test
def template_test(tasks, ra, rb):
    groups = defaultdict(list)
    for tid in set(ra) & set(rb):
        groups[template_of(tasks[tid])].append(float(ra[tid] - rb[tid]))
    d = np.array([np.mean(v) for _, v in sorted(groups.items(), key=lambda kv: str(kv[0]))])
    if len(d) == 0:
        return None
    obs = abs(d.mean())
    if len(d) <= 20:
        signs = np.array(list(itertools.product((1, -1), repeat=len(d))))
    else:
        signs = np.random.default_rng(0).choice((1, -1), size=(100000, len(d)))
    null = np.abs((signs * d).mean(axis=1))
    return {"templates": int(len(d)), "mean_template_diff": float(d.mean()), "p": float(np.mean(null >= obs - 1e-12))}


# ------------------------------------------------------------------ 5. all-pairs ranking
def ranking(tasks, rate_by_row, reps=2000):
    rows = list(rate_by_row)
    common = sorted(set.intersection(*[set(r) for r in rate_by_row.values()]), key=list(tasks).index)
    if not common:
        return None

    def mean_ranks(task_ids):
        rk = np.zeros(len(rows))
        for tid in task_ids:
            vals = np.array([float(rate_by_row[m][tid]) for m in rows])
            order = (-vals).argsort(kind="stable")
            ranks = np.empty(len(rows))
            i = 0
            while i < len(rows):          # ties share the mean rank
                j = i
                while j + 1 < len(rows) and vals[order[j + 1]] == vals[order[i]]:
                    j += 1
                ranks[order[i:j + 1]] = (i + j) / 2 + 1
                i = j + 1
            rk += ranks
        return rk / len(task_ids)

    base = mean_ranks(common)
    groups = defaultdict(list)
    for tid in common:
        groups[template_of(tasks[tid])].append(tid)
    keys = sorted(groups, key=str)
    rng = np.random.default_rng(0)
    first = np.zeros(len(rows))
    boot = []
    for _ in range(reps):
        pick = [tid for i in rng.integers(0, len(keys), len(keys)) for tid in groups[keys[i]]]
        mr = mean_ranks(pick)
        boot.append(mr)
        first[mr == mr.min()] += 1 / max(1, int((mr == mr.min()).sum()))
    boot = np.array(boot)
    return {m: {"mean_rank": float(base[i]), "rank_ci": [float(np.percentile(boot[:, i], 2.5)),
                                                         float(np.percentile(boot[:, i], 97.5))],
                "p_first": float(first[i] / reps)} for i, m in enumerate(rows)} | {"tasks": len(common)}


# ------------------------------------------------------------------ 6. held-out separation
def loose_or_equal(a, b, op):
    """Is target a at least as loose as target b?"""
    return a <= b if op == ">=" else a >= b


def separation(tasks_e2e):
    v1 = [json.loads(l) for l in (B / "all_tasks.jsonl").read_text().splitlines() if l.strip()]
    by_t = defaultdict(list)
    for t in v1:
        if isinstance(t.get("ref"), dict):
            by_t[t["ref"].get("template")].append(t)
    dominated, near = {}, {}
    for tid, t in tasks_e2e.items():
        tmpl = (t.get("ref") or {}).get("template")
        hs = {(s["metric"], s["op"]): s["value"] for s in t["specs"] if isinstance(s.get("value"), (int, float))}
        for u in by_t.get(tmpl, []):
            us = {(s["metric"], s["op"]): s["value"] for s in u["specs"] if isinstance(s.get("value"), (int, float))}
            if bool(t.get("robust")) and not bool(u.get("robust")):
                continue                # a nominal v1 task cannot dominate a robust held-out task
            shared = set(hs) & set(us)
            if not shared:
                continue
            if set(hs) <= set(us) and all(loose_or_equal(hs[k], us[k], k[1]) for k in hs):
                dominated.setdefault(tid, []).append(u["id"])
            if all(abs(hs[k] - us[k]) <= 0.15 * max(abs(us[k]), 1e-30) for k in shared):
                near.setdefault(tid, []).append(u["id"])
    degenerate = []
    for tid, t in tasks_e2e.items():
        if t["family"] != "opamp_app":
            continue
        # closed-loop gains a1/a2 are range targets; a window centred below 0.05 V/V in magnitude, or a
        # non-inverting stage at unity gain (a follower), does not test the application it names
        gains = [sum(s["value"]) / 2 for s in t["specs"] if s["metric"] in ("a1", "a2")
                 and isinstance(s.get("value"), list) and len(s["value"]) == 2]
        if any(abs(g) < 0.05 for g in gains) or any(abs(g - 1.0) < 0.15 for g in gains):
            degenerate.append(tid)
    return {"dominated_by_v1": dominated, "within_15pct_of_v1": near, "degenerate_opamp_app": degenerate}


# ------------------------------------------------------------------ 7. reviewer-requested additions (Round 2)
def failing_conditions(exp, tasks):
    """Over returned designs that pass TT but fail the grid: how often each condition fails, and how many fail."""
    freq, counts = defaultdict(int), []
    for m in FT_ROWS:
        for (tid, s), r in cells(exp, tasks, m).items():
            v = r.get("verify") or {}
            if tasks[tid].get("robust") and v.get("tt_pass") and v.get("pvt_pass") is False:
                fc = v.get("pvt_fail_conds") or []
                counts.append(len(fc))
                for c in fc:
                    freq[c] += 1
    top = sorted(freq.items(), key=lambda kv: -kv[1])[:8]
    return {"designs": len(counts), "median_failing": float(np.median(counts)) if counts else None,
            "mean_failing": float(np.mean(counts)) if counts else None,
            "top_conditions": [(c, n, n / len(counts)) for c, n in top] if counts else []}


def all_pairs(tasks, rate_by_row):
    rows = list(rate_by_row)
    res, ps = {}, []
    for i, a in enumerate(rows):
        for b in rows[i + 1:]:
            common = sorted(set(rate_by_row[a]) & set(rate_by_row[b]))
            d = [rate_by_row[a][t] - rate_by_row[b][t] for t in common]
            p = wilcoxon_signed_rank(d)[0] if any(x != 0 for x in d) else 1.0
            res[f"{a}|{b}"] = {"p": p, "mean_diff": float(np.mean([float(x) for x in d])) if d else None}
            ps.append(p)
    for (k, v), q in zip(res.items(), holm(ps)):
        v["p_holm"] = q
    return {"pairs": len(res), "separated": sum(1 for v in res.values() if v["p_holm"] < 0.05), "detail": res}


def closed_by_none_or_all(tasks, rate_by_row):
    common = set.intersection(*[set(r) for r in rate_by_row.values()])
    none_ = sum(1 for t in common if all(rate_by_row[m][t] == 0 for m in rate_by_row))
    all_ = sum(1 for t in common if all(rate_by_row[m][t] == 1 for m in rate_by_row))
    return {"tasks": len(common), "closed_by_none": none_, "closed_by_every_row": all_}


def suite_rank_correlation():
    from scipy.stats import kendalltau, spearmanr
    fix = json.loads((ROOT / "results" / "h27_fix_summary.json").read_text())["rows"]
    gym = json.loads((ROOT / "results" / "h27_ag_fix_summary.json").read_text())["rows"]
    rows = [m for m in FT_ROWS if fix.get(m, {}).get("closure") is not None and gym.get(m, {}).get("closure") is not None]
    a, b = [fix[m]["closure"] for m in rows], [gym[m]["closure"] for m in rows]
    rho, prho = spearmanr(a, b)
    tau, ptau = kendalltau(a, b)
    model_rows = [m for m in rows if m not in ("atlas", "classical_tpe", "classical_cmaes", "classical_random")]
    rho_m, prho_m = spearmanr([fix[m]["closure"] for m in model_rows], [gym[m]["closure"] for m in model_rows])
    return {"rows": rows, "spearman": float(rho), "spearman_p": float(prho), "kendall": float(tau), "kendall_p": float(ptau),
            "model_rows": model_rows, "spearman_model_rows": float(rho_m), "spearman_model_rows_p": float(prho_m),
            "leader_fix": max(rows, key=lambda m: fix[m]["closure"]), "leader_gym": max(rows, key=lambda m: gym[m]["closure"])}


def usd_totals():
    out = {}
    for exp in ("H27_FIX", "H27_E2E", "H27_FIXABL_A", "H27_FIXABL_P", "H27_E2EABL", "H27_BB_FT", "H27_BB_E2E",
                "H27_NATPVT", "H27_NATFULL", "H27_NATCLASSIC", "H27_NATTTGATE", "AG_FIX", "AG_FIX_AST", "H27_SBX_FT", "H27_SBX_E2E"):
        tot = n = 0.0
        for f in (RAW / exp).glob("*/*/s*.json"):
            try:
                tot += float(json.loads(f.read_text()).get("cost_usd") or 0.0)
                n += 1
            except (OSError, ValueError, TypeError):
                pass
        out[exp] = {"cells": int(n), "usd": round(tot, 2)}
    return out


def main():
    out, macros = {}, {}
    tasks_fix = load_tasks([B / "heldout_sizing_tasks.jsonl"])
    tasks_e2e = load_tasks([B / "heldout_tasks.jsonl"])
    out["closure_route_fix"] = closure_route("H27_FIX", tasks_fix)
    gym = load_tasks([B / "analoggym_sizing_tasks.jsonl"])
    out["closure_route_gym_ast"] = closure_route("AG_FIX_AST", gym)
    out["failures_and_verification"] = failures_and_verification()
    sep = separation(tasks_e2e)
    out["separation"] = sep
    flagged = set(sep["dominated_by_v1"]) | set(sep["within_15pct_of_v1"]) | set(sep["degenerate_opamp_app"])
    out["flagged_tasks"] = sorted(flagged)
    for view, (exp, tf, rows) in VIEWS.items():
        tasks = load_tasks([tf])
        rate_by_row = {m: rates(tasks, cells(exp, tasks, m)) for m in rows}
        tests = {}
        for m in rows[1:]:
            tests[m] = template_test(tasks, rate_by_row["spectra"], rate_by_row[m])
        ext = [m for m in rows[1:] if m != "spectra_min" and tests[m]]
        for m, q in zip(ext, holm([tests[m]["p"] for m in ext])):
            tests[m]["p_holm"] = q
        out[f"template_test_{view}"] = tests
        out[f"ranking_{view}"] = ranking(tasks, rate_by_row)
        keep = [t for t in tasks if t not in flagged]
        sens = {}
        for m in rows:
            r = rate_by_row[m]
            sens[m] = float(np.mean([float(r[t]) for t in keep if t in r])) if any(t in r for t in keep) else None
        diffs = {m: [rate_by_row["spectra"][t] - rate_by_row[m][t] for t in keep
                     if t in rate_by_row["spectra"] and t in rate_by_row[m]] for m in rows[1:]}
        out[f"sensitivity_{view}"] = {"tasks_kept": len(keep), "closure": sens,
                                      "wilcoxon_p": {m: (wilcoxon_signed_rank(d)[0] if d else None)
                                                     for m, d in diffs.items()}}
        keep_rates = {m: {t: v for t, v in rate_by_row[m].items() if t not in flagged} for m in rows}
        tt = {}
        for m in rows[1:]:
            tt[m] = template_test(tasks, keep_rates["spectra"], keep_rates[m])
        ext = [m for m in rows[1:] if m != "spectra_min" and tt[m]]
        for m, q in zip(ext, holm([tt[m]["p"] for m in ext])):
            tt[m]["p_holm"] = q
        out[f"template_test_unflagged_{view}"] = tt
        out[f"all_pairs_{view}"] = all_pairs(tasks, {m: rate_by_row[m] for m in rows if m != "spectra_min"})
        out[f"none_or_all_{view}"] = closed_by_none_or_all(tasks, {m: rate_by_row[m] for m in rows if m != "spectra_min"})
    out["failing_conditions_fix"] = failing_conditions("H27_FIX", tasks_fix)
    out["suite_rank_correlation"] = suite_rank_correlation()
    out["usd"] = usd_totals()
    fc = out["failing_conditions_fix"]
    if fc["designs"]:
        macros["NFailDesigns"] = str(fc["designs"])
        macros["MedianFailingConds"] = f"{fc['median_failing']:.0f}"
        c0, n0, f0 = fc["top_conditions"][0]
        p_raw, t_raw, v_raw = c0.split("_")
        t_tex = t_raw.replace("C", r"^\circ\mathrm{C}")
        v_tex = v_raw.replace("V", r"\,\mathrm{V}")
        macros["TopFailCond"] = f"\\ensuremath{{\\mathrm{{{p_raw.upper()}}}/{t_tex}/{v_tex}}}"
        macros["TopFailCondPct"] = f"{100 * f0:.2f}\\%"
    src = out["suite_rank_correlation"]
    macros["SuiteSpearman"] = f"{src['spearman']:.4f}"
    macros["SuiteKendall"] = f"{src['kendall']:.4f}"
    macros["SuiteSpearmanP"] = f"{src['spearman_p']:.4f}"
    macros["SuiteKendallP"] = f"{src['kendall_p']:.4f}"
    macros["SuiteSpearmanModelRows"] = f"{src['spearman_model_rows']:.4f}"
    macros["SuiteNModelRows"] = str(len(src["model_rows"]))
    for view, pre in (("fix", "Fix"), ("e2e", "Ete")):
        ap = out[f"all_pairs_{view}"]
        macros[f"AllPairs{pre}Separated"] = str(ap["separated"])
        macros[f"AllPairs{pre}Pairs"] = str(ap["pairs"])
        na = out[f"none_or_all_{view}"]
        macros[f"{pre}ClosedByNone"] = str(na["closed_by_none"])
        macros[f"{pre}ClosedByAll"] = str(na["closed_by_every_row"])
        tu = out[f"template_test_unflagged_{view}"]
        macros[f"TmplUnflagged{pre}Ahead"] = str(sum(1 for t in tu.values() if t and t.get("p_holm", 1) < 0.05
                                                     and t["mean_template_diff"] > 0))
    macros["UsdHeldOut"] = f"{sum(v['usd'] for k, v in out['usd'].items() if k.startswith('H27')):.2f}"
    macros["UsdFix"] = f"{out['usd']['H27_FIX']['usd']:.2f}"
    macros["UsdAll"] = f"{sum(v['usd'] for v in out['usd'].values()):.2f}"
    macros["UsdEte"] = f"{out['usd']['H27_E2E']['usd']:.2f}"
    cr = out["closure_route_fix"]
    if cr["closed"]:
        macros["SpectraClosedIntentPct"] = f"{100 * cr['closed_by_final_space'].get('intent', 0) / cr['closed']:.2f}\\%"
        macros["SpectraClosedAfterPolishPct"] = f"{100 * cr['closed_after_polish'] / cr['closed']:.2f}\\%"
    if cr["edits"]:
        macros["SpectraEditAcceptPct"] = f"{100 * cr['edits_accepted'] / cr['edits']:.2f}\\%"
    if cr["cells"]:
        macros["SpectraRawFallbackPct"] = f"{100 * cr['cells_with_raw_fallback'] / cr['cells']:.2f}\\%"
    macros["NHeldDominated"] = str(len(sep["dominated_by_v1"]))
    macros["NHeldNearVOne"] = str(len(sep["within_15pct_of_v1"]))
    macros["NHeldDegenerate"] = str(len(sep["degenerate_opamp_app"]))
    macros["NHeldFlagged"] = str(len(flagged))
    (ROOT / "results" / "h27_analyses.json").write_text(json.dumps(out, indent=1, default=str))
    extra = ROOT / "results" / "h27_extra_numbers.json"
    kept = {k: v for k, v in (json.loads(extra.read_text()) if extra.exists() else {}).items()
            if k.startswith("Sbx")}           # written by scripts/sandbox_secondary.py compare; keep them
    extra.write_text(json.dumps({**kept, **macros}, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "failures_and_verification"}, indent=1, default=str)[:4000])


if __name__ == "__main__":
    main()
