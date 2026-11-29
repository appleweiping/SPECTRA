"""Draft framework figure (Fig. 1 of the ICCAD and ICML manuscripts), drawn to docs/FIGURE_BRIEF.md.

  PYTHONPATH=. python3 scripts/make_framework_figure.py

White background, one border style, module names as the only words (plus the arrow labels Edit, Refine and
verify), one distinct line icon per module, and the real insets of paper/figs/assets/ (see PROVENANCE.json there).
The specification inset is the text of the same held-out task, re-wrapped for the tall input box.  Writes
paper/shared/figs/framework.pdf and framework.png.  The final figure may be redrawn from the same brief.
"""
from __future__ import annotations

import json
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle, Wedge  # noqa: E402
from PIL import Image  # noqa: E402

from spectra.paths import ROOT  # noqa: E402

A = ROOT / "paper" / "figs" / "assets"
OUT = ROOT / "paper" / "shared" / "figs"
INK, EDGE = "#2b2b2b", "#4a4a4a"
C = {"spec": "#5b5b5b", "prog": "#257de0", "lut": "#f47230", "spice": "#00b894", "diag": "#6a4ce2",
     "repair": "#008a17", "cx": "#ec4647", "out": "#5b5b5b"}
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 7.5, "pdf.fonttype": 42})

W, H = 7.0, 2.92
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")
fig.patch.set_facecolor("white")

TOP, ROW_H = 1.50, 1.12        # top row: y in [TOP, TOP + ROW_H]
BOT, BOT_H = 0.06, 1.12        # bottom row
GAP = 0.15
# x extents of the boxes
SPEC = (0.05, 0.98)
x = SPEC[0] + SPEC[1] + GAP
TOPW = {"prog": 1.36, "lut": 0.98, "spice": 0.98, "diag": 0.88, "repair": 0.88}
XS = {}
for k, w in TOPW.items():
    XS[k] = (x, w)
    x += w + GAP
OUTX = (XS["prog"][0], XS["lut"][0] + XS["lut"][1] - XS["prog"][0])
CXX = (XS["spice"][0], XS["repair"][0] + XS["repair"][1] - XS["spice"][0])
TITLE_H = 0.24


def box(x0, y0, w, h, key, name, icon):
    ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0,rounding_size=0.06", lw=1.0, ec=EDGE,
                                fc="white", zorder=2))
    ax.add_patch(Rectangle((x0 + 0.05, y0 + h - 0.035), w - 0.10, 0.022, lw=0, fc=C[key], zorder=3))
    icon(x0 + 0.10, y0 + h - TITLE_H / 2 - 0.035, C[key])
    lines = textwrap.wrap(name, 22 if w > 1.3 else 14)
    ax.text(x0 + 0.21, y0 + h - TITLE_H / 2 - 0.035, "\n".join(lines), ha="left", va="center", color=INK,
            fontsize=6.8, linespacing=1.0, zorder=4, fontweight="bold")


def inset(path_or_img, x0, y0, w, h, pad=0.06):
    """Place an image inside the box area (x0, y0, w, h) keeping its aspect ratio, centred."""
    im = path_or_img if isinstance(path_or_img, Image.Image) else Image.open(path_or_img).convert("RGB")
    aw, ah = w - 2 * pad, h - 2 * pad
    r = im.size[0] / im.size[1]
    iw, ih = (aw, aw / r) if aw / r <= ah else (ah * r, ah)
    cx, cy = x0 + w / 2, y0 + h / 2
    ax.imshow(im, extent=(cx - iw / 2, cx + iw / 2, cy - ih / 2, cy + ih / 2), zorder=3, interpolation="lanczos")


def arrow(p, q, style="-|>", ls="-", lw=1.0, rad=0.0, color=EDGE):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=7, lw=lw, ls=ls, color=color, zorder=5,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))


def poly(pts, color, **kw):
    ax.add_patch(Polygon(pts, closed=kw.pop("closed", True), fill=False, ec=color, lw=1.0, zorder=4, **kw))


# ---------------------------------------------------------------- icons (flat line icons, one per module)
def ic_document(x, y, c):
    s = 0.075
    poly([(x - s, y - s * 1.3), (x - s, y + s * 1.3), (x + s * 0.4, y + s * 1.3), (x + s, y + s * 0.7),
          (x + s, y - s * 1.3)], c)
    for k in (0.35, -0.05, -0.45):
        ax.plot([x - s * 0.6, x + s * 0.6], [y + s * k * 1.3, y + s * k * 1.3], color=c, lw=0.8, zorder=4)


def ic_braces(x, y, c):
    ax.text(x, y, "{ }", ha="center", va="center", color=c, fontsize=8.5, fontweight="bold", zorder=4,
            family="DejaVu Sans Mono")


def ic_table(x, y, c):
    s = 0.075
    ax.add_patch(Rectangle((x - s, y - s), 2 * s, 2 * s, fill=False, ec=c, lw=1.0, zorder=4))
    for k in (-1 / 3, 1 / 3):
        ax.plot([x - s, x + s], [y + k * 2 * s, y + k * 2 * s], color=c, lw=0.7, zorder=4)
        ax.plot([x + k * 2 * s, x + k * 2 * s], [y - s, y + s], color=c, lw=0.7, zorder=4)


def ic_wave(x, y, c):
    import numpy as np
    t = np.linspace(-1, 1, 40)
    ax.plot(x + 0.085 * t, y + 0.055 * np.sin(3.2 * t * np.pi / 2), color=c, lw=1.1, zorder=4)


def ic_magnifier(x, y, c):
    ax.add_patch(Circle((x - 0.015, y + 0.015), 0.048, fill=False, ec=c, lw=1.1, zorder=4))
    ax.plot([x + 0.02, x + 0.075], [y - 0.02, y - 0.075], color=c, lw=1.6, zorder=4, solid_capstyle="round")


def ic_wrench(x, y, c):
    ax.plot([x - 0.06, x + 0.035], [y - 0.06, y + 0.035], color=c, lw=1.6, zorder=4, solid_capstyle="round")
    ax.add_patch(Wedge((x + 0.05, y + 0.05), 0.038, 100, 350, width=0.018, fc=c, ec=c, lw=0.3, zorder=4))


def ic_checker(x, y, c):
    s = 0.075
    ax.add_patch(Rectangle((x - s, y - s), 2 * s, 2 * s, fill=False, ec=c, lw=1.0, zorder=4))
    for i in range(3):
        for j in range(3):
            if (i + j) % 2 == 0:
                ax.add_patch(Rectangle((x - s + i * 2 * s / 3, y - s + j * 2 * s / 3), 2 * s / 3, 2 * s / 3, lw=0,
                                       fc=c, alpha=0.85, zorder=4))


def ic_shield(x, y, c):
    s = 0.07
    poly([(x - s, y + s * 1.1), (x + s, y + s * 1.1), (x + s, y - s * 0.1), (x, y - s * 1.25), (x - s, y - s * 0.1)], c)
    ax.plot([x - s * 0.45, x - s * 0.05, x + s * 0.5], [y, y - s * 0.4, y + s * 0.45], color=c, lw=1.0, zorder=4)


# ---------------------------------------------------------------- boxes and insets
task = next(json.loads(l) for l in (ROOT / "data" / "bench" / "heldout_tasks.jsonl").read_text().splitlines()
            if l.strip() and json.loads(l)["id"] == json.loads((A / "PROVENANCE.json").read_text())["task"])


def spec_image():
    """The task's specification text, re-wrapped for the tall input box (a rendering of real benchmark text)."""
    words = " ".join(task["nl_spec"].split())
    lines = textwrap.wrap(words, 22)[:15]
    f = plt.figure(figsize=(1.75, 0.2 * len(lines) + 0.08), dpi=400)
    f.text(0.03, 0.98, "\n".join(lines) + " ...", ha="left", va="top", fontsize=9.2, color="#303030",
           linespacing=1.55, family="Liberation Sans")
    f.canvas.draw()
    im = Image.frombuffer("RGBA", f.canvas.get_width_height(physical=True), f.canvas.buffer_rgba()).convert("RGB")
    plt.close(f)
    return im


y_top_body = TOP
box(SPEC[0], BOT, SPEC[1], TOP + ROW_H - BOT, "spec", "Specification", ic_document)
inset(spec_image(), SPEC[0], BOT, SPEC[1], TOP + ROW_H - BOT - TITLE_H, pad=0.07)

box(*XS["prog"][:1], TOP, XS["prog"][1], ROW_H, "prog", "Design-Intent Program", ic_braces)
inset(A / "program_snippet.png", XS["prog"][0], TOP, XS["prog"][1], ROW_H - TITLE_H)

box(XS["lut"][0], TOP, XS["lut"][1], ROW_H, "lut", "gm/Id LUT Sizing + ERC", ic_table)
inset(A / "lut_gmid_nfet.png", XS["lut"][0], TOP, XS["lut"][1], ROW_H - TITLE_H - 0.06)

box(XS["spice"][0], TOP, XS["spice"][1], ROW_H, "spice", "SPICE Evaluation", ic_wave)
inset(A / "bode.png", XS["spice"][0], TOP, XS["spice"][1], ROW_H - TITLE_H)

box(XS["diag"][0], TOP, XS["diag"][1], ROW_H, "diag", "Four-Channel Diagnosis", ic_magnifier)
# four stacked bars labelled 1-4 only (the four diagnosis channels)
dx0, dw = XS["diag"][0] + 0.20, XS["diag"][1] - 0.32
for i, frac in enumerate((0.55, 0.85, 0.35, 0.65)):
    yy = TOP + 0.13 + (3 - i) * 0.17
    ax.text(XS["diag"][0] + 0.11, yy + 0.045, str(i + 1), ha="center", va="center", fontsize=6.5, color=INK, zorder=4)
    ax.add_patch(Rectangle((dx0, yy), dw, 0.09, fill=False, ec="#9a9a9a", lw=0.6, zorder=3))
    ax.add_patch(Rectangle((dx0, yy), dw * frac, 0.09, lw=0, fc=C["diag"], alpha=0.75 if i != 1 else 1.0, zorder=3))

box(XS["repair"][0], TOP, XS["repair"][1], ROW_H, "repair", "Hierarchical Repair", ic_wrench)
# a search box with sampled points and a trust region around the incumbent
rx, ry, rw, rh = XS["repair"][0] + 0.14, TOP + 0.12, XS["repair"][1] - 0.28, ROW_H - TITLE_H - 0.26
ax.add_patch(Rectangle((rx, ry), rw, rh, fill=False, ec="#9a9a9a", lw=0.6, ls=(0, (2, 1.5)), zorder=3))
import numpy as np  # noqa: E402
rng = np.random.default_rng(3)
pts = rng.uniform(0.08, 0.92, (14, 2))
ax.scatter(rx + pts[:, 0] * rw, ry + pts[:, 1] * rh, s=2.5, c="#8a8a8a", zorder=4, lw=0)
inc = (rx + 0.62 * rw, ry + 0.42 * rh)
ax.add_patch(Circle(inc, 0.13, fill=False, ec=C["repair"], lw=0.9, zorder=4))
ax.scatter(inc[0] + rng.normal(0, 0.045, 8), inc[1] + rng.normal(0, 0.045, 8), s=3, c=C["repair"], zorder=4, lw=0)

box(OUTX[0], BOT, OUTX[1], BOT_H, "out", "Verified Netlist", ic_shield)
inset(A / "netlist_snippet.png", OUTX[0], BOT, OUTX[1], BOT_H - TITLE_H)

box(CXX[0], BOT, CXX[1], BOT_H, "cx", "Risk-Ordered Corner Exchange", ic_checker)
# left: verification batches of four conditions in forecast-risk order with early exit at the first failing batch
bx, by = CXX[0] + 0.14, BOT + 0.30
for b in range(3):
    for k in range(4):
        fail = b == 2 and k == 1
        ax.add_patch(Rectangle((bx + b * 0.36 + k * 0.075, by), 0.06, 0.06, lw=0.5, ec="#6f6f6f",
                               fc=(C["cx"] if fail else "#8fd19e") if b < 3 else "white", zorder=4))
    if b < 2:
        arrow((bx + b * 0.36 + 0.30, by + 0.03), (bx + (b + 1) * 0.36 - 0.01, by + 0.03), lw=0.7)
for b in range(3, 5):          # batches never simulated after the early exit
    for k in range(4):
        ax.add_patch(Rectangle((bx + b * 0.36 + k * 0.075, by), 0.06, 0.06, lw=0.5, ec="#bdbdbd", fc="white",
                               ls=(0, (1.5, 1)), zorder=4))
# risk ramp under the batches (forecast order, high to low)
ramp = np.linspace(1, 0.15, 200)[None, :]
ax.imshow(ramp, extent=(bx, bx + 5 * 0.36 - 0.06, by - 0.12, by - 0.07), cmap="Reds", vmin=0, vmax=1.2,
          aspect="auto", zorder=3)
inset(A / "corner_grid.png", CXX[0] + CXX[1] - 1.25, BOT, 1.25, BOT_H - TITLE_H, pad=0.07)

# ---------------------------------------------------------------- arrows
ymid = TOP + (ROW_H - TITLE_H) / 2
arrow((SPEC[0] + SPEC[1], ymid), (XS["prog"][0], ymid))
seq = ["prog", "lut", "spice", "diag", "repair"]
for a_, b_ in zip(seq, seq[1:]):
    arrow((XS[a_][0] + XS[a_][1], ymid), (XS[b_][0], ymid))
# Edit: dashed, over the top row back to the program
lane = TOP + ROW_H + 0.12
xr, xp = XS["repair"][0] + XS["repair"][1] / 2, XS["prog"][0] + XS["prog"][1] / 2
ax.plot([xr, xr, xp], [TOP + ROW_H, lane, lane], color=EDGE, lw=1.0, ls=(0, (3, 2)), zorder=5)
arrow((xp, lane), (xp, TOP + ROW_H), ls=(0, (3, 2)))
ax.text((xr + xp) / 2, lane + 0.065, "Edit", ha="center", va="center", fontsize=6.8, color=INK, style="italic")
# Refine: solid, from repair down into a small trust region next to SPICE Evaluation
lane2 = (BOT + BOT_H + TOP) / 2
tr = (XS["spice"][0] + XS["spice"][1] + GAP / 2, lane2)
xr2 = XS["repair"][0] + 0.25
ax.plot([xr2, xr2], [TOP, lane2], color=EDGE, lw=1.0, zorder=5)
arrow((xr2, lane2), (tr[0] + 0.075, lane2))
ax.add_patch(Circle(tr, 0.07, fill=False, ec=C["repair"], lw=1.0, zorder=5))
ax.add_patch(Circle(tr, 0.012, fc=C["repair"], ec=C["repair"], zorder=5))
arrow((tr[0] - 0.05, tr[1] + 0.05), (XS["spice"][0] + XS["spice"][1] - 0.10, TOP))
ax.text((xr2 + tr[0]) / 2 + 0.05, lane2 + 0.07, "Refine", ha="center", va="center", fontsize=6.8, color=INK,
        style="italic")
# verify: SPICE Evaluation <-> Corner Exchange (failing conditions join the active set)
xv = XS["spice"][0] + 0.28
arrow((xv, TOP), (xv, BOT + BOT_H), style="<|-|>")
ax.text(xv - 0.06, lane2, "verify", ha="right", va="center", fontsize=6.8, color=INK, style="italic")
# Corner Exchange -> Verified Netlist
yb = BOT + (BOT_H - TITLE_H) / 2
arrow((CXX[0], yb), (OUTX[0] + OUTX[1], yb))

OUT.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT / "framework.pdf", facecolor="white")
fig.savefig(OUT / "framework.png", dpi=600, facecolor="white")
print("wrote", OUT / "framework.pdf")
