"""Figures for the 2027 manuscripts, drawn only from raw cell records and aggregate JSONs.

  PYTHONPATH=. python3 scripts/c27_figures.py --exp H27_FIX --tasks data/bench/heldout_sizing_tasks.jsonl \
      --methods spectra,anaflow,... --seeds 0,1,2 --prefix fix

Outputs in paper/shared/figs/: <prefix>_anytime.pdf, <prefix>_families.pdf, <prefix>_verify_cost.pdf
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from spectra.paths import ROOT

OUT = ROOT / "paper" / "shared" / "figs"
# Categorical slots (validated reference palette), fixed order; SPECTRA is always slot 1.
PALETTE = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
GREY = "#9c9c9c"
LABEL = {"spectra": "SPECTRA", "anaflow": "AnaFlow-style", "autosizer": "AutoSizer-style", "ado_llm": "ADO-LLM-style",
         "artisan": "Artisan-style", "analogcoder": "AnalogCoder-style", "atlas": "ATLAS-style", "glova": "GLOVA-style",
         "classical_tpe": "TPE", "classical_cmaes": "CMA-ES", "direct": "AnalogCoder-style", "genbo": "Gen+TPE",
         "amsgen": "AMSnet-KG-style", "spectra_min": "SPECTRA-min"}
FAMILY = {"opamp": "Op-Amp", "amp": "Amp", "tia": "TIA", "cmirror": "Mirror", "ldo": "LDO", "ref": "Ref",
          "comparator": "Comp.", "latch": "Latch", "vco": "VCO", "filter": "Filter", "schmitt": "Schmitt",
          "opamp_app": "Op-Amp\nApp."}


def style(ax):
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(labelsize=7)
    ax.grid(True, color="#e6e6e6", lw=0.5)


def load(exp, method, model, tasks, seeds):
    if "/" in exp:
        nom_exp, rob_exp = exp.split("/", 1)
    else:
        nom_exp = rob_exp = exp
    out = {}
    for tid, t in tasks.items():
        use_exp = rob_exp if t.get("robust") else nom_exp
        for s in seeds:
            p = ROOT / "results" / "raw" / use_exp / f"{method}@{model}" / tid / f"s{s}.json"
            if not p.exists():
                p = ROOT / "results" / "raw" / use_exp / method / tid / f"s{s}.json"
            if p.exists():
                out[(tid, s)] = json.loads(p.read_text())
    return out


def closure(task, rec):
    v = rec.get("verify", {})
    return bool(v.get("pvt_pass")) if task.get("robust") else bool(v.get("tt_pass"))


STYLE = {}          # method -> (colour, linestyle), fixed once from the full row list so colour follows the row


def set_styles(methods):
    """Palette slots in row order; rows beyond the palette share grey and differ by dash pattern."""
    dashes = ["-", (0, (4, 2)), (0, (1, 1.5)), (0, (6, 2, 1, 2))]
    for i, m in enumerate(methods):
        STYLE[m] = (PALETTE[i], "-") if i < len(PALETTE) else (GREY, dashes[(i - len(PALETTE)) % len(dashes)])


def anytime(ax, data, tasks, methods, key, xmax, xlabel):
    grid = np.linspace(0, xmax, 121)
    for m in methods:
        recs = data[m]
        if not recs:
            continue
        cost = [r.get(key, 0) or 0 for k, r in recs.items() if closure(tasks[k[0]], r)]
        frac = [sum(1 for c in cost if c <= g) / len(recs) for g in grid]
        color, ls = STYLE[m]
        ax.plot(grid, frac, color=color, ls=ls, lw=1.8 if m == "spectra" else 1.2, label=LABEL.get(m, m),
                zorder=3 if m == "spectra" else 2)
    ax.set_xlabel(xlabel, fontsize=8)
    ax.set_ylabel("Closed cells", fontsize=8)
    ax.set_ylim(0, 1)
    style(ax)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp", required=True)
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--methods", required=True)
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--model", default="claude-sonnet-5-5")
    ap.add_argument("--prefix", required=True)
    ap.add_argument("--budget", type=int, default=300)
    a = ap.parse_args()
    tasks = {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / a.tasks) if l.strip()}
    seeds = [int(s) for s in a.seeds.split(",")]
    src = {}
    for spec in a.methods.split(","):
        m, _, other = spec.partition(":")
        src[m] = other or a.exp
    methods = list(src)
    data = {m: load(src[m], m, a.model, tasks, seeds) for m in methods}
    set_styles(methods)
    OUT.mkdir(parents=True, exist_ok=True)

    # F2: anytime closure vs simulations and vs LLM calls
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.3), dpi=200)
    anytime(axes[0], data, tasks, methods, "sims", a.budget, "Condition units")
    anytime(axes[1], data, tasks, [m for m in methods if not m.startswith("classical") and m != "atlas"],
            "calls", 12, "LLM calls")
    axes[0].legend(fontsize=6, frameon=False, ncol=2, loc="upper left")
    fig.tight_layout()
    fig.savefig(OUT / f"{a.prefix}_anytime.pdf")
    plt.close(fig)

    # F3: per-family closure heatmap
    fams = [f for f in FAMILY if any(t["family"] == f for t in tasks.values())]
    M = np.full((len(methods), len(fams)), np.nan)
    for i, m in enumerate(methods):
        by = defaultdict(list)
        for (tid, s), r in data[m].items():
            by[tasks[tid]["family"]].append(closure(tasks[tid], r))
        for j, f in enumerate(fams):
            if by.get(f):
                M[i, j] = np.mean(by[f])
    fig, ax = plt.subplots(figsize=(7.0, 0.32 * len(methods) + 0.7), dpi=200)
    im = ax.imshow(M, cmap="Blues", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(fams)))
    ax.set_xticklabels([FAMILY[f] for f in fams], fontsize=7)
    ax.set_yticks(range(len(methods)))
    ax.set_yticklabels([LABEL.get(m, m) for m in methods], fontsize=7)
    for i in range(len(methods)):
        for j in range(len(fams)):
            if not np.isnan(M[i, j]):
                ax.text(j, i, f"{100 * M[i, j]:.0f}", ha="center", va="center", fontsize=6,
                        color="white" if M[i, j] > 0.6 else "#191919")
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / f"{a.prefix}_families.pdf")
    plt.close(fig)

    # F4: simulations spent per verification (robust tasks): distribution per method
    costs = {}
    for m in methods:
        vals = []
        for (tid, s), r in data[m].items():
            for e in r.get("events", []):
                if e.get("kind") in ("corner_exchange_verify", "protocol_v2_verify") and not e.get("passed"):
                    vals.append(e.get("simulated", 0))
        if vals:
            costs[m] = vals
    if costs:
        fig, ax = plt.subplots(figsize=(3.4, 2.2), dpi=200)
        ms = list(costs)
        ax.bar(range(len(ms)), [np.mean(costs[m]) for m in ms],
               color=[PALETTE[methods.index(m)] if methods.index(m) < len(PALETTE) else GREY for m in ms])
        ax.axhline(44, color="#666666", lw=0.8, ls="--")
        ax.text(len(ms) - 0.5, 45.5, "full sweep (44)", fontsize=6, ha="right", color="#666666")
        ax.set_xticks(range(len(ms)))
        ax.set_xticklabels([LABEL.get(m, m) for m in ms], fontsize=6, rotation=30, ha="right")
        ax.set_ylabel("Conditions per failed check", fontsize=7)
        style(ax)
        fig.tight_layout()
        fig.savefig(OUT / f"{a.prefix}_verify_cost.pdf")
        plt.close(fig)
    print("figures written to", OUT)


if __name__ == "__main__":
    main()
