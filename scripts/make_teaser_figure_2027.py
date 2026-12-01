"""Page-1 single-column 1:1 Introduction Teaser figure (Fig. 1 of ICML/ICCAD 2027).

  PYTHONPATH=. python3 scripts/make_teaser_figure_2027.py

Reads exact verified numbers from results/h27_fix_nat_summary.json and results/h27_fixabl_pE_summary.json.
Pure #FFFFFF white background, uniform closed rounded borders (no inner hair-lines, no checkmarks),
contrasting prior raw-box/static-corner sizing against SPECTRA's symbolic gm/Id program + lazy
corner exchange, paired with real held-out SKY130 closure & 45-corner PVT SOTA bars.
Writes paper/shared/figs/teaser.pdf and paper/shared/figs/teaser.png.
"""
from __future__ import annotations

import json
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

from spectra.paths import ROOT  # noqa: E402

OUT = ROOT / "paper" / "shared" / "figs"
RES = ROOT / "results"

INK = "#1e293b"
EDGE = "#334155"
BLUE = "#2563eb"
TEAL = "#0d9488"
CORAL = "#dc2626"
SLATE_BAR = "#94a3b8"
SLATE_LIGHT = "#e2e8f0"

plt.rcParams.update({
    "font.family": "Liberation Sans",
    "font.size": 7.2,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})


def card(ax, x, y, w, h, fc="white", ec=EDGE, lw=1.05, r=0.045):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        lw=lw, ec=ec, fc=fc, zorder=2
    ))


def arrow(ax, p0, p1, color=EDGE, lw=1.05, scale=7.5):
    ax.add_patch(FancyArrowPatch(
        p0, p1,
        arrowstyle="-|>",
        mutation_scale=scale,
        lw=lw,
        color=color,
        shrinkA=0,
        shrinkB=0,
        zorder=5,
    ))


def main():
    nat = json.loads((RES / "h27_fix_nat_summary.json").read_text())["rows"]
    pE = json.loads((RES / "h27_fixabl_pE_summary.json").read_text())["rows"]
    full_grid_pct = 100.0 * pE["spectra_pvt_fullgrid"]["pvt_success"]

    fig = plt.figure(figsize=(3.40, 3.38))
    fig.patch.set_facecolor("white")

    # ---- Top Panel (a): Paradigm Contrast ----
    ax_top = fig.add_axes([0.02, 0.50, 0.96, 0.48])
    ax_top.set_xlim(0, 3.26)
    ax_top.set_ylim(0, 1.62)
    ax_top.axis("off")

    ax_top.text(0.03, 1.53, "(a) Action Space & Corner-Verification Paradigm",
                ha="left", va="center", fontsize=7.5, fontweight="bold", color=INK)

    # Row 1: Prior Agents
    y1, h1 = 0.89, 0.53
    card(ax_top, 0.03, y1, 3.20, h1, fc="#fffafa", ec="#94a3b8", lw=0.95, r=0.05)
    ax_top.text(0.11, y1 + h1 - 0.105, "Prior Sizing Agents", ha="left", va="center",
                fontsize=6.4, fontweight="bold", color=CORAL)

    b_y, b_h = y1 + 0.065, 0.28
    card(ax_top, 0.10, b_y, 0.92, b_h, fc="white", ec="#64748b", lw=0.85, r=0.035)
    ax_top.text(0.56, b_y + b_h / 2, "Raw (W, L)\nProposals", ha="center", va="center", fontsize=6.0, color=INK)

    arrow(ax_top, (1.02, b_y + b_h / 2), (1.16, b_y + b_h / 2), color="#64748b", lw=0.95)

    card(ax_top, 1.16, b_y, 1.04, b_h, fc="white", ec="#64748b", lw=0.85, r=0.035)
    ax_top.text(1.68, b_y + b_h / 2, "Static 3-Corner\nor 45x Full Grid", ha="center", va="center", fontsize=6.0, color=INK)

    arrow(ax_top, (2.20, b_y + b_h / 2), (2.34, b_y + b_h / 2), color="#64748b", lw=0.95)

    card(ax_top, 2.34, b_y, 0.82, b_h, fc="#fee2e2", ec=CORAL, lw=0.9, r=0.035)
    ax_top.text(2.75, b_y + b_h / 2, "Corner Collapse\n17% - 46% PVT", ha="center", va="center",
                fontsize=5.85, fontweight="bold", color=CORAL)

    # Row 2: SPECTRA (Ours)
    y2, h2 = 0.21, 0.56
    card(ax_top, 0.03, y2, 3.20, h2, fc="#f8fbff", ec=EDGE, lw=1.1, r=0.05)
    ax_top.text(0.11, y2 + h2 - 0.105, "SPECTRA (Ours)", ha="left", va="center",
                fontsize=6.5, fontweight="bold", color=BLUE)

    b2_y, b2_h = y2 + 0.07, 0.30
    card(ax_top, 0.10, b2_y, 0.92, b2_h, fc="white", ec=BLUE, lw=0.95, r=0.035)
    ax_top.text(0.56, b2_y + b2_h / 2, "gm/Id Intent\nProgram + LUT", ha="center", va="center",
                fontsize=6.0, fontweight="bold", color=INK)

    arrow(ax_top, (1.02, b2_y + b2_h / 2), (1.16, b2_y + b2_h / 2), color=EDGE, lw=1.05)

    card(ax_top, 1.16, b2_y, 1.04, b2_h, fc="white", ec=TEAL, lw=0.95, r=0.035)
    ax_top.text(1.68, b2_y + b2_h / 2, "Lazy Corner\nExchange (b = 4)", ha="center", va="center",
                fontsize=6.0, fontweight="bold", color=INK)

    arrow(ax_top, (2.20, b2_y + b2_h / 2), (2.34, b2_y + b2_h / 2), color=EDGE, lw=1.05)

    card(ax_top, 2.34, b2_y, 0.82, b2_h, fc="#dbeafe", ec=BLUE, lw=1.0, r=0.035)
    ax_top.text(2.75, b2_y + b2_h / 2, "63.6% Closure\n51.4% 45-PVT", ha="center", va="center",
                fontsize=5.85, fontweight="bold", color=BLUE)

    # Flush-left title for Panel (b) aligned with Panel (a)
    ax_top.text(0.03, 0.06, "(b) Held-Out SKY130 Closure & 45-PVT Benchmark",
                ha="left", va="center", fontsize=7.5, fontweight="bold", color=INK)

    # ---- Bottom Panel (b): Overall Closure + 45-PVT Closure ----
    ax_bot = fig.add_axes([0.21, 0.085, 0.75, 0.355])
    ax_bot.set_facecolor("white")

    rows_order = [
        ("SPECTRA", "spectra"),
        ("ADO-LLM", "ado_llm"),
        ("AnaFlow", "anaflow"),
        ("AutoSizer", "autosizer"),
        ("GLOVA", "glova"),
        ("ATLAS", "atlas"),
    ]
    labels = [r[0] for r in rows_order][::-1]
    keys = [r[1] for r in rows_order][::-1]
    clos_vals = [100.0 * nat[k]["closure"] for k in keys]
    pvt_vals = [100.0 * nat[k]["pvt_success"] for k in keys]

    y_pos = np.arange(len(labels))
    bar_h = 0.35

    clos_colors = [SLATE_BAR] * (len(labels) - 1) + [BLUE]
    pvt_colors = [SLATE_LIGHT] * (len(labels) - 1) + [TEAL]

    ax_bot.barh(y_pos + bar_h / 2, clos_vals, height=bar_h, color=clos_colors,
                edgecolor=EDGE, linewidth=0.6, label="Overall (59)", zorder=3)
    ax_bot.barh(y_pos - bar_h / 2, pvt_vals, height=bar_h, color=pvt_colors,
                edgecolor="#64748b", linewidth=0.55, label="45-PVT (35)", zorder=3)
    ax_bot.axvline(full_grid_pct, color=CORAL, ls="--", lw=1.0,
                   label=f"Full Grid ({full_grid_pct:.1f}%)", zorder=4)

    for i, (cv, pv) in enumerate(zip(clos_vals, pvt_vals)):
        is_sp = (i == len(labels) - 1)
        txt = f"{cv:.1f}% / {pv:.1f}%"
        ax_bot.text(cv + 1.0, y_pos[i] + 0.02, txt,
                    va="center", ha="left", fontsize=5.8,
                    fontweight="bold" if is_sp else "normal",
                    color=BLUE if is_sp else INK)

    ax_bot.set_yticks(y_pos)
    ax_bot.set_yticklabels(labels, fontsize=6.5, color=INK)
    ax_bot.get_yticklabels()[-1].set_fontweight("bold")
    ax_bot.get_yticklabels()[-1].set_color(BLUE)
    ax_bot.set_xlim(0, 84)
    ax_bot.set_xlabel("Verified Task Closure / 45-PVT Rate (%)", fontsize=6.7, color=INK, labelpad=2)
    ax_bot.grid(axis="x", color="#e2e8f0", lw=0.5, zorder=1)
    for sp in ("top", "right"):
        ax_bot.spines[sp].set_visible(False)
    ax_bot.spines["left"].set_color(EDGE)
    ax_bot.spines["bottom"].set_color(EDGE)
    ax_bot.tick_params(labelsize=6.2, length=2.5, color=EDGE)
    ax_bot.legend(loc="lower right", bbox_to_anchor=(1.02, 0.99), ncol=3, frameon=False,
                  fontsize=5.4, handlelength=1.0, columnspacing=0.6)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "teaser.pdf", facecolor="white")
    fig.savefig(OUT / "teaser.png", dpi=600, facecolor="white")
    plt.close(fig)
    print("wrote", OUT / "teaser.pdf", "and", OUT / "teaser.png")


if __name__ == "__main__":
    main()
