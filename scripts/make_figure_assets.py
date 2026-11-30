"""Render the real-data inset images used by the framework figure (docs/FIGURE_BRIEF.md).

Every image is drawn from repository data: a benchmark task's natural-language specification, the
intent program and final netlist stored in a result cell, an AC sweep re-simulated from that netlist
with the benchmark testbench, and the per-condition pass/fail map from the independent 45-condition
verifier (with the run's final active set outlined). Nothing is synthesized or generated.

    PYTHONPATH=. python3 scripts/make_figure_assets.py --tasks data/bench/heldout_tasks.jsonl \
        --cell results/raw/H27_FIX/spectra@claude-sonnet-5-5/H-ldo-02/s0.json \
        --bode-cell results/raw/H27_FIX/spectra@claude-sonnet-5-5/H-opamp-01/s0.json
"""
from __future__ import annotations

import argparse
import json
import re
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from spectra.sim import ngspice as ng  # noqa: E402
from spectra.sim.evaluate import FAMILIES, NOMINAL, PVT, cond_name, evaluate  # noqa: E402
from spectra.sim.netlist import compile_sky130, parse  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
INK, GRID = "#2b2b2b", "#d9d9d9"
PASS, FAIL, ACCENT = "#8fd19e", "#ec4647", "#257de0"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7, "axes.edgecolor": "#4a4a4a",
                     "axes.linewidth": 0.6, "savefig.facecolor": "white", "figure.facecolor": "white"})


def load_task(path, tid):
    for line in open(path):
        if line.strip():
            t = json.loads(line)
            if t["id"] == tid:
                return t
    raise SystemExit(f"task {tid} not in {path}")


def text_card(lines, out, width_in=2.4, mono=False, highlight=None):
    fig = plt.figure(figsize=(width_in, 0.17 * len(lines) + 0.12))
    for i, ln in enumerate(lines):
        y = 1 - (i + 0.8) / (len(lines) + 0.3)
        color = INK
        if highlight and re.search(highlight, ln):
            color = ACCENT
        fig.text(0.03, y, ln, family="DejaVu Sans Mono" if mono else "DejaVu Sans",
                 fontsize=6.2 if mono else 6.8, color=color, va="center")
    fig.savefig(out, dpi=600, bbox_inches="tight", pad_inches=0.04)
    fig.savefig(out.with_suffix(".pdf"), bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)


def spec_card(task, out):
    words = task["nl_spec"].replace("\n", " ")
    lines = textwrap.wrap(words, 52)[:4]
    if len(textwrap.wrap(words, 52)) > 4:
        lines[-1] = lines[-1].rstrip(" ,.;") + " ..."
    text_card(lines, out)


def program_snippet(program, out, n=4, width=44):
    """A few lines around the first lookup-table call, clipped so the text stays legible at column width."""
    rows = [ln.rstrip() for ln in program.splitlines() if ln.strip() and not ln.strip().startswith("#")]
    key = [i for i, ln in enumerate(rows) if re.search(r"lut\.size|size\(|gm_id", ln)]
    start = max(0, (key[0] - 1) if key else 0)
    sel = textwrap.dedent("\n".join(rows[start:start + n])).splitlines()
    sel = [ln if len(ln) <= width else ln[:width - 3] + "..." for ln in sel]
    text_card(sel, out, width_in=2.6, mono=True, highlight=r"size\(|gm_id")


def netlist_snippet(netlist, out, n=6):
    rows = [ln for ln in netlist.splitlines() if ln.strip() and not ln.startswith("*")]
    sel = [ln[:60] for ln in rows[:n]]
    if len(rows) > n:
        sel[-1] = "..."
    text_card(sel, out, width_in=2.4, mono=True)


def bode(task, netlist, out):
    fam = FAMILIES[task["family"]]
    ckt = parse(netlist, task.get("ports", fam.PORTS))
    dut = compile_sky130(ckt, "dut")
    tbp = dict(task.get("tb", {}))
    jobs = fam.build(dut, ckt, NOMINAL, tbp)
    files = tuple(sorted({f for _, fs in jobs for f in fs}))
    rs = ng.run_many([j[0] for j in jobs], wrdata_files=files, timeout=120)
    vecs = [(name, a) for r in rs for name, a in r.vectors.items()
            if "ac" in name and a is not None and a.ndim == 2 and a.shape[1] >= 3]
    # the forward (differential) response, never the common-mode or supply-rejection sweeps
    rank = {"ac_dm.txt": 0, "ac.txt": 1}
    vecs.sort(key=lambda nv: rank.get(nv[0], 2 if nv[0] not in ("ac_cm.txt", "ac_ps.txt") else 9))
    for name, a in vecs[:1]:
        if True:
                f, h = a[:, 0], a[:, 1] + 1j * a[:, 2]
                mag = 20 * np.log10(np.maximum(np.abs(h), 1e-30))
                ph = np.degrees(np.unwrap(np.angle(h)))
                fig, ax = plt.subplots(figsize=(1.6, 1.05))
                ax.semilogx(f, mag, color=ACCENT, lw=1.0)
                ax.set_xlabel("Hz", fontsize=6, labelpad=1)
                ax.set_ylabel("dB", fontsize=6, labelpad=1)
                ax2 = ax.twinx()
                ax2.semilogx(f, ph, color="#f47230", lw=0.8, ls="--")
                ax2.set_ylabel("deg", fontsize=6, labelpad=1)
                for a_ in (ax, ax2):
                    a_.tick_params(labelsize=5, length=2, pad=1)
                ax.grid(color=GRID, lw=0.4)
                fig.tight_layout(pad=0.2)
                fig.savefig(out, dpi=600)
                fig.savefig(out.with_suffix(".pdf"))
                plt.close(fig)
                return name
    raise SystemExit(f"no AC vector for family {task['family']}")


def corner_grid(task, netlist, active, out):
    ev = evaluate(task, netlist, conds=PVT)
    corners = ["tt", "ff", "ss", "sf", "fs"]
    cols = [(t, v) for t in (-40, 27, 125) for v in (1.62, 1.8, 1.98)]
    status = np.zeros((len(corners), len(cols)))
    act = set(active or [])
    fig, ax = plt.subplots(figsize=(1.75, 1.05))
    for i, c in enumerate(corners):
        for j, (t, v) in enumerate(cols):
            name = cond_name({"corner": c, "temp": t, "vdd": v})
            chk = ev.checks.get(name, {})
            ok = bool(chk) and all(p for _, p, _ in chk.values())
            status[i, j] = ok
            ax.add_patch(plt.Rectangle((j + 0.06, i + 0.06), 0.88, 0.88, facecolor=PASS if ok else FAIL,
                                       edgecolor=INK if name in act else "white", lw=1.1 if name in act else 0))
    ax.set_xlim(0, len(cols)); ax.set_ylim(len(corners), 0)
    ax.set_yticks(np.arange(len(corners)) + 0.5, [c.upper() for c in corners], fontsize=5)
    ax.set_xticks([1.5, 4.5, 7.5], ["-40°C", "27°C", "125°C"], fontsize=5)
    ax.tick_params(length=0, pad=1)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.tight_layout(pad=0.2)
    fig.savefig(out, dpi=600)
    fig.savefig(out.with_suffix(".pdf"))
    plt.close(fig)
    return int(status.sum()), status.size


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--cell", required=True, help="result cell for spec/program/netlist/corner grid")
    ap.add_argument("--bode-cell", default="", help="result cell of an AC-measured family (default: --cell)")
    ap.add_argument("--out", default=str(ROOT / "paper" / "figs" / "assets"))
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    cell = json.load(open(a.cell))
    task = load_task(a.tasks, cell["task"])
    spec_card(task, out / "spec_card.png")
    program_snippet(cell.get("program") or "", out / "program_snippet.png")
    netlist_snippet(cell["final_netlist"], out / "netlist_snippet.png")
    npass, ntot = corner_grid(task, cell["final_netlist"], cell.get("active_corners"), out / "corner_grid.png")
    bcell = json.load(open(a.bode_cell)) if a.bode_cell else cell
    btask = load_task(a.tasks, bcell["task"])
    vec = bode(btask, bcell["final_netlist"], out / "bode.png")
    prov = {"tasks_file": a.tasks, "cell": a.cell, "bode_cell": a.bode_cell or a.cell,
            "task": cell["task"], "bode_task": bcell["task"], "corner_grid_pass": f"{npass}/{ntot}",
            "active_corners": cell.get("active_corners"), "bode_vector": vec}
    (out / "PROVENANCE.json").write_text(json.dumps(prov, indent=1))
    print(json.dumps(prov, indent=1))


if __name__ == "__main__":
    main()
