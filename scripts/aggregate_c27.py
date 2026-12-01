"""Aggregate a 2027 (Claude-backbone) benchmark matrix.

  PYTHONPATH=. python3 scripts/aggregate_c27.py --exp C27_FIX36 --tasks data/bench/paper_sizing_tasks.jsonl \
      --methods spectra,anaflow,... --seeds 0,1,2 --model claude-sonnet-5-5 --ref spectra \
      --out results/c27_fix36_summary

Definitions (all on the independent out-of-loop verifier record):
* closure: nominal task -> TT pass; robust task -> all 45 PVT conditions pass (implies TT).
* TT success: TT pass on every task; PVT success: 45-condition pass on robust tasks only.
* violation: capped normalized violation from the verifier (0 = satisfied).
Closure, TT and PVT intervals are 95% bootstrap intervals that resample templates (tasks sharing a template,
and all seeds of a task, move together).  Paired tests (docs/EVALUATION_PROTOCOL.md): a task's score is its
rate over the seeds both rows have, computed as an exact fraction; two-sided Wilcoxon signed-rank test on the
per-task differences (zero differences dropped, mid-ranks for ties, exact null over all sign flips), exact sign
test on task wins/losses alongside, Holm within a family (WILCOXON / holm_family below).  Closure is tested on
all tasks and the co-primary PVT endpoint on robust tasks ("pvt_tests"), each with its own Holm families.

  PYTHONPATH=. python3 scripts/aggregate_c27.py --self-check     # tie-handling regression test, writes nothing
"""
from __future__ import annotations

import argparse
import json
import math
from fractions import Fraction
from pathlib import Path
from statistics import median

import numpy as np

from spectra.paths import ROOT

# Pinned test definition, recorded in every summary.
WILCOXON = {"alternative": "two-sided", "zero_method": "wilcox (zero differences dropped)",
            "ties": "mid-ranks of exact per-task differences",
            "method": "exact conditional null: all 2^n sign flips of the observed ranks (dynamic programming); "
                      "equals scipy.stats.wilcoxon(zero_method='wilcox', method=PermutationMethod(n_resamples=inf))",
            "unit": "task: rate over the seeds both rows have (fractions.Fraction)"}


def load_tasks(paths):
    out = {}
    for p in paths:
        for line in Path(p).read_text().splitlines():
            if line.strip():
                t = json.loads(line)
                out[t["id"]] = t
    return out


def record(exp, method, model, tid, seed):
    p = ROOT / "results" / "raw" / exp / f"{method}@{model}" / tid / f"s{seed}.json"
    if not p.exists():
        p = ROOT / "results" / "raw" / exp / method / tid / f"s{seed}.json"
    return json.loads(p.read_text()) if p.exists() else None


def closure(task, rec):
    v = rec.get("verify", {})
    if task.get("robust"):
        return bool(v.get("pvt_pass"))
    return bool(v.get("tt_pass"))


def sign_p(w, l):
    n = w + l
    if n == 0:
        return 1.0
    k = min(w, l)
    tail = sum(math.comb(n, i) for i in range(0, k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def wilcoxon_signed_rank(diffs):
    """Two-sided Wilcoxon signed-rank test as pinned in WILCOXON. Returns (p, statistic min(W+, W-)).

    Differences must be exact (Fraction or int) so that equal differences tie; zeros are dropped."""
    d = [x for x in diffs if x != 0]
    n = len(d)
    a = sorted(abs(x) for x in d)
    rank2, i = {}, 0                           # twice the mid-rank of each |difference| (an integer)
    while i < n:
        j = i
        while j < n and a[j] == a[i]:
            j += 1
        rank2[a[i]] = i + 1 + j
        i = j
    r = [rank2[abs(x)] for x in d]
    total = sum(r)
    wplus = sum(ri for ri, x in zip(r, d) if x > 0)
    counts = [1] + [0] * total                 # counts[s]: sign assignments whose doubled W+ equals s
    for ri in r:
        for s in range(total - ri, -1, -1):
            if counts[s]:
                counts[s + ri] += counts[s]
    dev = abs(2 * wplus - total)               # null is symmetric about total / 2
    extreme = sum(c for s, c in enumerate(counts) if abs(2 * s - total) >= dev)
    return min(1.0, extreme / 2 ** n), min(wplus, total - wplus) / 2


def holm_family(m):
    """Holm families (prereg Addendum A): the external baselines of a track form one family; SPECTRA-min and the
    ablation arms (our own variants) are tested in families of their own."""
    if m == "spectra_min":
        return "spectra_min"
    return "ablations" if m.startswith("spectra_") else "baselines"


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj = [0.0] * len(ps)
    run = 0.0
    m = len(ps)
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * ps[i]))
        adj[i] = run
    return adj


def template_of(task):
    if isinstance(task.get("sizing"), dict):
        return task["sizing"].get("template")
    if isinstance(task.get("ref"), dict):
        return task["ref"].get("template")
    return task["id"]


def template_ci(tasks, per_task, reps=4000, seed=0):
    """95% bootstrap CI of the mean over tasks, resampling templates (pre-registered unit)."""
    groups = {}
    for tid, v in per_task.items():
        groups.setdefault(template_of(tasks[tid]), []).append(v)
    keys = sorted(groups, key=str)             # fixed order, so the interval does not depend on hash seeds
    if not keys:
        return None
    rng = np.random.default_rng(seed)
    means = []
    for _ in range(reps):
        pick = rng.integers(0, len(keys), len(keys))
        vals = [x for i in pick for x in groups[keys[i]]]
        means.append(float(np.mean(vals)))
    return [round(float(np.percentile(means, 2.5)), 4), round(float(np.percentile(means, 97.5)), 4)]


def task_rates(tasks, d):
    """Per-task rate over seeds of a {(task id, seed): bool} dict, in task-file order."""
    by = {}
    for (tid, _), v in d.items():
        by.setdefault(tid, []).append(float(v))
    return {tid: float(np.mean(by[tid])) for tid in tasks if tid in by}


def paired_tests(tasks, cells, ref, methods, seeds, outcome, task_ids):
    """Pre-registered paired comparison of `ref` with every other row on `task_ids`; Holm within holm_family."""
    tests, ids = {}, set(task_ids)
    for m in methods:
        if m == ref:
            continue
        common = {k for k in set(cells[ref]) & set(cells[m]) if k[0] in ids}
        w = l = t = 0
        for k in common:
            a, b = outcome(tasks[k[0]], cells[ref][k]), outcome(tasks[k[0]], cells[m][k])
            w += a and not b
            l += b and not a
            t += a == b
        # Pre-registered unit: per-task rate over seeds, as an exact fraction so equal differences tie.
        per_task = {}
        for tid in task_ids:
            ks = [(tid, s) for s in seeds if (tid, s) in common]
            if ks:
                per_task[tid] = Fraction(sum(outcome(tasks[tid], cells[ref][k]) for k in ks)
                                         - sum(outcome(tasks[tid], cells[m][k]) for k in ks), len(ks))
        tw = sum(1 for d in per_task.values() if d > 0)
        tl = sum(1 for d in per_task.values() if d < 0)
        wp, stat = wilcoxon_signed_rank(per_task.values())
        tests[m] = {"common": len(common), "wins": w, "losses": l, "ties": t, "sign_p": sign_p(w, l),
                    "task_wins": tw, "task_losses": tl, "task_n": len(per_task), "task_sign_p": sign_p(tw, tl),
                    "wilcoxon_p": wp, "wilcoxon_stat": stat, "wilcoxon_n": tw + tl,
                    "mean_task_diff": float(sum(per_task.values()) / len(per_task)) if per_task else None,
                    "diff_ci": template_ci(tasks, {k: float(v) for k, v in per_task.items()}) if per_task else None,
                    "holm_family": holm_family(m), "per_task_diff": {k: str(v) for k, v in per_task.items()}}
    families = {}
    for m, t in tests.items():
        families.setdefault(t["holm_family"], []).append(m)
    for members in families.values():
        for m, adj in zip(members, holm([tests[m]["wilcoxon_p"] for m in members])):
            tests[m]["holm_p"] = adj
            tests[m]["holm_m"] = len(members)
    return tests, families


def _mean(x):
    x = [v for v in x if v is not None and (not isinstance(v, float) or math.isfinite(v))]
    return float(np.mean(x)) if x else None


def summarize(exp, tasks, methods, seeds, model, ref, budgets=(25, 50, 100, 150, 200, 300, 450, 600), load=record):
    rows, cells = {}, {}
    src = {}
    for spec in methods:                       # "method", "method:EXP", or "method:NOM_EXP/ROB_EXP"
        name, _, other = spec.partition(":")
        if "/" in other:
            nom_exp, rob_exp = other.split("/", 1)
            src[name] = (nom_exp or exp, rob_exp or exp)
        else:
            src[name] = (other or exp, other or exp)
    methods = list(src)
    for m in methods:
        mm = model
        nom_exp, rob_exp = src[m]
        recs = {}
        for tid in tasks:
            use_exp = rob_exp if tasks[tid].get("robust") else nom_exp
            for s in seeds:
                r = load(use_exp, m, mm, tid, s)
                if r is not None:
                    recs[(tid, s)] = r
        cells[m] = recs
        clos = {k: closure(tasks[k[0]], r) for k, r in recs.items()}
        tt = {k: bool(r.get("verify", {}).get("tt_pass")) for k, r in recs.items()}
        pvt = {k: bool(r.get("verify", {}).get("pvt_pass")) for k, r in recs.items() if tasks[k[0]].get("robust")}
        ttv = [r.get("verify", {}).get("tt_score") for r in recs.values()]
        pvv = [r.get("verify", {}).get("pvt_score") for k, r in recs.items() if tasks[k[0]].get("robust")]
        fam = {}
        for (tid, s), v in clos.items():
            fam.setdefault(tasks[tid]["family"], []).append(v)
        succ_sims = sorted(r.get("sims", 0) or 0 for k, r in recs.items() if clos[k])
        anytime = {b: (sum(1 for x in succ_sims if x <= b) / len(recs) if recs else None) for b in budgets}
        expected = len(tasks) * len(seeds)
        src_label = nom_exp if nom_exp == rob_exp else f"{nom_exp}/{rob_exp}"
        rows[m] = {
            "method": m, "source_exp": src_label, "cells": len(recs), "expected": expected,
            "complete": len(recs) == expected,
            "closure": _mean(list(clos.values())),
            "closure_ci": template_ci(tasks, task_rates(tasks, clos)),
            "tt_success": _mean(list(tt.values())), "tt_ci": template_ci(tasks, task_rates(tasks, tt)),
            "pvt_success": _mean(list(pvt.values())), "pvt_ci": template_ci(tasks, task_rates(tasks, pvt)),
            "pvt_cells": len(pvt),
            "nominal_closure": _mean([v for k, v in clos.items() if not tasks[k[0]].get("robust")]),
            "mean_tt_violation": _mean([float(v) for v in ttv if v is not None]),
            "mean_pvt_violation": _mean([float(v) for v in pvv if v is not None]),
            "median_pvt_violation": (float(median([float(v) for v in pvv if v is not None]))
                                     if any(v is not None for v in pvv) else None),
            "mean_sims": _mean([r.get("sims") for r in recs.values()]),
            "median_sims_success": float(median(succ_sims)) if succ_sims else None,
            "mean_calls": _mean([r.get("calls") for r in recs.values()]),
            "median_calls_success": (float(median([r.get("calls", 0) for k, r in recs.items() if clos[k]]))
                                     if succ_sims else None),
            "mean_tokens": _mean([(r.get("tokens_in") or 0) + (r.get("tokens_out") or 0) for r in recs.values()]),
            "mean_cost_usd": _mean([r.get("cost_usd") for r in recs.values()]),
            "mean_wall_s": _mean([r.get("wall_seconds") for r in recs.values()]),
            "crashes": sum(1 for r in recs.values() if r.get("status") == "crash"),
            "by_family": {f: round(float(np.mean(v)), 4) for f, v in sorted(fam.items())},
            "anytime": anytime,
        }
    tests, pvt_tests, families = {}, {}, {}
    if ref in cells:
        robust = [tid for tid in tasks if tasks[tid].get("robust")]
        tests, families["closure"] = paired_tests(tasks, cells, ref, methods, seeds, closure, list(tasks))
        if robust:    # co-primary sub-endpoint: PVT success on the robust tasks
            pvt_tests, families["pvt"] = paired_tests(tasks, cells, ref, methods, seeds,
                                                      lambda t, r: bool(r.get("verify", {}).get("pvt_pass")), robust)
    return {"exp": exp, "model": model, "seeds": list(seeds), "n_tasks": len(tasks),
            "n_robust": sum(1 for t in tasks.values() if t.get("robust")), "rows": rows, "tests": tests,
            "pvt_tests": pvt_tests, "holm_families": families, "wilcoxon": WILCOXON, "ref": ref,
            "incomplete_rows": [m for m, r in rows.items() if not r["complete"]]}


def to_markdown(summary, title):
    lines = [f"# {title}", "",
             f"Experiment `{summary['exp']}`, backbone `{summary['model']}`, {summary['n_tasks']} tasks "
             f"({summary['n_robust']} robust), seeds {summary['seeds']}.", "",
             "| Method | Cells | Closure [95% CI] | TT | PVT | Mean TT viol. | Mean PVT viol. | Sims | Calls | kTok | Wall s |",
             "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    f = lambda v, d=3: "--" if v is None else (f"{v:.{d}f}")
    for m, r in summary["rows"].items():
        ci = r["closure_ci"] or [None, None]
        lines.append(f"| {m} | {r['cells']}/{r['expected']} | {f(r['closure'])} [{f(ci[0])}, {f(ci[1])}] | "
                     f"{f(r['tt_success'])} | {f(r['pvt_success'])} | {f(r['mean_tt_violation'], 4)} | "
                     f"{f(r['mean_pvt_violation'], 4)} | {f(r['mean_sims'], 1)} | {f(r['mean_calls'], 1)} | "
                     f"{f((r['mean_tokens'] or 0) / 1000, 1)} | {f(r['mean_wall_s'], 0)} |")
    if summary.get("incomplete_rows"):
        lines += ["", "**INCOMPLETE rows (cells < expected): " + ", ".join(summary["incomplete_rows"]) + ".**"]
    pvt_label = ("PVT success on robust tasks (co-primary)" if summary.get("exp") == "H27_FIX"
                 else "PVT success on robust tasks (secondary)")
    for key, what in (("tests", "closure on all tasks"), ("pvt_tests", pvt_label)):
        if not summary.get(key):
            continue
        lines += ["", f"Paired tests against `{summary['ref']}`, {what}: per-task rate over seeds, two-sided Wilcoxon "
                  "signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples "
                  "templates.", "",
                  "| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] "
                  "| Cell W/L/T |", "|---|---:|---|---:|---:|---|---:|---|---|"]
        for m, t in summary[key].items():
            ci = t["diff_ci"] or [None, None]
            wp = t.get("wilcoxon_p")
            lines.append(f"| {m} | {t['common']} | {t['task_wins']}/{t['task_n'] - t['task_wins'] - t['task_losses']}/"
                         f"{t['task_losses']} | {t['task_sign_p']:.3g} | {'--' if wp is None else f'{wp:.3g}'} | "
                         f"{t.get('holm_family', '--')} ({t.get('holm_m', '--')}) | {t.get('holm_p', float('nan')):.3g} | "
                         f"{f(t.get('mean_task_diff'))} [{f(ci[0])}, {f(ci[1])}] | {t['wins']}/{t['losses']}/{t['ties']} |")
    fams = sorted({fm for r in summary["rows"].values() for fm in r["by_family"]})
    lines += ["", "Per-family closure.", "", "| Method | " + " | ".join(fams) + " |", "|---|" + "---:|" * len(fams)]
    for m, r in summary["rows"].items():
        lines.append(f"| {m} | " + " | ".join(f(r["by_family"].get(fm)) for fm in fams) + " |")
    return "\n".join(lines) + "\n"


def self_check():
    """Regression test for tie handling (no files read or written): 16 tasks x 3 seeds where the reference row
    closes 3/3 vs 2/3 on 6 tasks, 0/3 vs 1/3 on 3, 3/3 vs 0/3 on 2 and ties on 5. Per-task differences
    1/3 (x6), -1/3 (x3) and 1 (x2) must tie exactly, and the p-value must not depend on where on the closure scale
    the differences sit (mirrored pattern 1/3 vs 0/3, 2/3 vs 3/3, 3/3 vs 0/3)."""
    seeds = [0, 1, 2]

    def run(pattern):
        tasks, have = {}, {}
        for i, (ka, kb) in enumerate(pattern):
            tid = f"t{i:02d}"
            tasks[tid] = {"id": tid, "family": "amp", "robust": False, "sizing": {"template": f"tpl{i // 2}"}}
            have[("spectra", tid)], have[("base", tid)] = ka, kb
        load = lambda exp, m, model, tid, s: {"verify": {"tt_pass": s < have[(m, tid)]}, "sims": 1}
        return summarize("SELF", tasks, ["spectra", "base"], seeds, "none", "spectra", load=load)["tests"]["base"]

    t = run([(3, 2)] * 6 + [(0, 1)] * 3 + [(3, 0)] * 2 + [(1, 1)] * 5)
    diffs = [Fraction(d) for d in t["per_task_diff"].values()]
    assert sorted(diffs) == sorted([Fraction(1, 3)] * 6 + [Fraction(-1, 3)] * 3 + [Fraction(1)] * 2 + [0] * 5), diffs
    assert len({abs(float(d)) for d in diffs if d}) == 2, "equal differences must stay equal as floats"
    assert (t["task_wins"], t["task_losses"], t["task_n"], t["wilcoxon_n"]) == (8, 3, 16, 11), t
    assert t["wilcoxon_stat"] == 15.0, t          # W- = 3 tied ranks of 5 (mid-rank of 9 tied |1/3|)
    assert abs(t["wilcoxon_p"] - 264 / 2048) < 1e-12, t
    m = run([(1, 0)] * 6 + [(2, 3)] * 3 + [(3, 0)] * 2 + [(1, 1)] * 5)
    assert m["wilcoxon_p"] == t["wilcoxon_p"] and m["wilcoxon_stat"] == t["wilcoxon_stat"], (m, t)
    assert wilcoxon_signed_rank([])[0] == 1.0 and wilcoxon_signed_rank([Fraction(1, 2)])[0] == 1.0
    try:                                          # cross-check the exact null against scipy where scipy is exact
        from scipy.stats import PermutationMethod, wilcoxon
    except ImportError:
        print("scipy not available: cross-check skipped")
    else:
        assert abs(wilcoxon([float(d) for d in diffs], zero_method="wilcox",
                            method=PermutationMethod(n_resamples=np.inf)).pvalue - t["wilcoxon_p"]) < 1e-12
        rng = np.random.default_rng(0)
        for n in (3, 7, 12, 20, 40):
            x = [Fraction(int(v), 7) for v in rng.permutation(np.arange(1, 3 * n + 1))[:n] * rng.choice([-1, 1], n)]
            ref = wilcoxon([float(v) for v in x], zero_method="wilcox", method="exact").pvalue   # no ties: exact
            assert abs(wilcoxon_signed_rank(x)[0] - ref) < 1e-9, (n, ref)
    print(f"self-check passed: tied differences rank equally, Wilcoxon p = {t['wilcoxon_p']:.6f} "
          f"(W = {t['wilcoxon_stat']}, n = {t['wilcoxon_n']}) for both arrangements")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-check", action="store_true", help="run the tie-handling regression test and exit")
    ap.add_argument("--exp")
    ap.add_argument("--tasks", nargs="+")
    ap.add_argument("--methods")
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--model", default="claude-sonnet-5-5")
    ap.add_argument("--ref", default="spectra")
    ap.add_argument("--out")
    ap.add_argument("--title", default="")
    a = ap.parse_args()
    if a.self_check:
        self_check()
        return
    if not (a.exp and a.tasks and a.methods and a.out):
        ap.error("--exp, --tasks, --methods and --out are required")
    tasks = load_tasks(a.tasks)
    s = summarize(a.exp, tasks, a.methods.split(","), [int(x) for x in a.seeds.split(",")], a.model, a.ref)
    Path(a.out + ".json").write_text(json.dumps(s, indent=1, default=float))
    Path(a.out + ".md").write_text(to_markdown(s, a.title or a.exp))
    print(to_markdown(s, a.title or a.exp))


if __name__ == "__main__":
    main()
