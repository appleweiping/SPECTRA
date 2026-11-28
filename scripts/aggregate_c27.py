"""Aggregate a 2027 (Claude-backbone) benchmark matrix.

  PYTHONPATH=. python3 scripts/aggregate_c27.py --exp C27_FIX36 --tasks data/bench/paper_sizing_tasks.jsonl \
      --methods spectra,anaflow,... --seeds 0,1,2 --model claude-sonnet-5-5 --ref spectra \
      --out results/c27_fix36_summary

Definitions (all on the independent out-of-loop verifier record):
* closure: nominal task -> TT pass; robust task -> all 45 PVT conditions pass (implies TT).
* TT success: TT pass on every task; PVT success: 45-condition pass on robust tasks only.
* violation: capped normalized violation from the verifier (0 = satisfied).
Confidence intervals resample tasks (all seeds of a task stay together).  Paired tests compare the
reference row with each other row cell by cell (exact two-sided sign test, Holm across rows).
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from statistics import median

import numpy as np

from spectra.paths import ROOT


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
    keys = list(groups)
    if not keys:
        return None
    rng = np.random.default_rng(seed)
    means = []
    for _ in range(reps):
        pick = rng.integers(0, len(keys), len(keys))
        vals = [x for i in pick for x in groups[keys[i]]]
        means.append(float(np.mean(vals)))
    return [round(float(np.percentile(means, 2.5)), 4), round(float(np.percentile(means, 97.5)), 4)]


def cluster_ci(groups, reps=4000, seed=0):
    groups = [np.asarray(g, float) for g in groups if len(g)]
    if not groups:
        return None
    rng = np.random.default_rng(seed)
    means = []
    for _ in range(reps):
        idx = rng.integers(0, len(groups), len(groups))
        vals = np.concatenate([groups[i] for i in idx])
        means.append(vals.mean())
    return [round(float(np.percentile(means, 2.5)), 4), round(float(np.percentile(means, 97.5)), 4)]


def _mean(x):
    x = [v for v in x if v is not None and (not isinstance(v, float) or math.isfinite(v))]
    return float(np.mean(x)) if x else None


def summarize(exp, tasks, methods, seeds, model, ref, budgets=(25, 50, 100, 150, 200, 300, 450, 600)):
    rows, cells = {}, {}
    src = {}
    for spec in methods:                       # "method" or "method:EXP" (paired reference from another matrix)
        name, _, other = spec.partition(":")
        src[name] = other or exp
    methods = list(src)
    for m in methods:
        mm = model
        recs = {}
        for tid in tasks:
            for s in seeds:
                r = record(src[m], m, mm, tid, s)
                if r is not None:
                    recs[(tid, s)] = r
        cells[m] = recs
        clos = {k: closure(tasks[k[0]], r) for k, r in recs.items()}
        tt = {k: bool(r.get("verify", {}).get("tt_pass")) for k, r in recs.items()}
        pvt = {k: bool(r.get("verify", {}).get("pvt_pass")) for k, r in recs.items() if tasks[k[0]].get("robust")}
        groups = lambda d: [[float(v) for (t, s), v in d.items() if t == tid] for tid in tasks]
        ttv = [r.get("verify", {}).get("tt_score") for r in recs.values()]
        pvv = [r.get("verify", {}).get("pvt_score") for k, r in recs.items() if tasks[k[0]].get("robust")]
        fam = {}
        for (tid, s), v in clos.items():
            fam.setdefault(tasks[tid]["family"], []).append(v)
        succ_sims = sorted(r.get("sims", 0) or 0 for k, r in recs.items() if clos[k])
        anytime = {b: (sum(1 for x in succ_sims if x <= b) / len(recs) if recs else None) for b in budgets}
        rows[m] = {
            "method": m, "cells": len(recs), "expected": len(tasks) * len(seeds),
            "closure": _mean(list(clos.values())),
            "closure_ci": template_ci(tasks, {tid: float(np.mean([v for (t2, s2), v in clos.items() if t2 == tid]))
                                             for tid in {k[0] for k in clos}}) if clos else None,
            "tt_success": _mean(list(tt.values())), "tt_ci": cluster_ci(groups(tt)),
            "pvt_success": _mean(list(pvt.values())), "pvt_ci": cluster_ci(groups(pvt)),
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
    tests = {}
    if ref in cells:
        ps, names = [], []
        for m in methods:
            if m == ref:
                continue
            common = set(cells[ref]) & set(cells[m])
            w = l = t = 0
            for k in common:
                a, b = closure(tasks[k[0]], cells[ref][k]), closure(tasks[k[0]], cells[m][k])
                w += a and not b
                l += b and not a
                t += a == b
            diffs = [[float(closure(tasks[tid], cells[ref][(tid, s)])) - float(closure(tasks[tid], cells[m][(tid, s)]))
                      for s in seeds if (tid, s) in common] for tid in tasks]
            # Pre-registered unit: per-task closure rate over seeds.
            per_task = {}
            for tid in tasks:
                ks = [(tid, s) for s in seeds if (tid, s) in common]
                if ks:
                    a_ = np.mean([closure(tasks[tid], cells[ref][k]) for k in ks])
                    b_ = np.mean([closure(tasks[tid], cells[m][k]) for k in ks])
                    per_task[tid] = float(a_ - b_)
            tw = sum(1 for d in per_task.values() if d > 0)
            tl = sum(1 for d in per_task.values() if d < 0)
            nz = [d for d in per_task.values() if d != 0]
            try:
                from scipy.stats import wilcoxon
                wp = float(wilcoxon(nz).pvalue) if len(nz) >= 2 else 1.0
            except Exception:
                wp = None
            p = wp if wp is not None else sign_p(tw, tl)
            tests[m] = {"common": len(common), "wins": w, "losses": l, "ties": t, "sign_p": sign_p(w, l),
                        "task_wins": tw, "task_losses": tl, "task_n": len(per_task), "task_sign_p": sign_p(tw, tl), "wilcoxon_p": wp,
                        "mean_task_diff": float(np.mean(list(per_task.values()))) if per_task else None,
                        "diff_ci": template_ci(tasks, per_task) if per_task else None}
            ps.append(p)
            names.append(m)
        for name, adj in zip(names, holm(ps)):
            tests[name]["holm_p"] = adj
    return {"exp": exp, "model": model, "seeds": list(seeds), "n_tasks": len(tasks),
            "n_robust": sum(1 for t in tasks.values() if t.get("robust")), "rows": rows, "tests": tests, "ref": ref}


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
    if summary["tests"]:
        lines += ["", f"Paired tests against `{summary['ref']}`: per-task closure rate over seeds, Wilcoxon signed-rank,"
                  " Holm across rows; CI resamples templates.", "",
                  "| Method | Cells | Task W/L | Wilcoxon p | Holm p | Mean task diff [95% CI] | Cell W/L/T |",
                  "|---|---:|---|---:|---:|---|---|"]
        for m, t in summary["tests"].items():
            ci = t["diff_ci"] or [None, None]
            wp = t.get("wilcoxon_p")
            lines.append(f"| {m} | {t['common']} | {t['task_wins']}/{t['task_losses']} | "
                         f"{'--' if wp is None else f'{wp:.3g}'} | {t.get('holm_p', float('nan')):.3g} | "
                         f"{f(t.get('mean_task_diff'))} [{f(ci[0])}, {f(ci[1])}] | {t['wins']}/{t['losses']}/{t['ties']} |")
    fams = sorted({fm for r in summary["rows"].values() for fm in r["by_family"]})
    lines += ["", "Per-family closure.", "", "| Method | " + " | ".join(fams) + " |", "|---|" + "---:|" * len(fams)]
    for m, r in summary["rows"].items():
        lines.append(f"| {m} | " + " | ".join(f(r["by_family"].get(fm)) for fm in fams) + " |")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp", required=True)
    ap.add_argument("--tasks", nargs="+", required=True)
    ap.add_argument("--methods", required=True)
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--model", default="claude-sonnet-5-5")
    ap.add_argument("--ref", default="spectra")
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="")
    a = ap.parse_args()
    tasks = load_tasks(a.tasks)
    s = summarize(a.exp, tasks, a.methods.split(","), [int(x) for x in a.seeds.split(",")], a.model, a.ref)
    Path(a.out + ".json").write_text(json.dumps(s, indent=1, default=float))
    Path(a.out + ".md").write_text(to_markdown(s, a.title or a.exp))
    print(to_markdown(s, a.title or a.exp))


if __name__ == "__main__":
    main()
