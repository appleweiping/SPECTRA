"""Publication-grade framework overview figure (Fig. 2 of the 2027 manuscripts).

  PYTHONPATH=. python3 scripts/make_framework_figure.py

Pure #FFFFFF white background, uniform single-stroke closed rounded cards (no inner
hair-lines, no checkmarks, no floating mid-air circles), planar zero-crossing orthogonal
arrows, concise module names, and real held-out SKY130 artifacts from paper/figs/assets/.
Writes paper/shared/figs/framework.pdf and paper/shared/figs/framework.png.
"""
from __future__ import annotations

import json
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle, Wedge  # noqa: E402
from PIL import Image  # noqa: E402

from spectra.paths import ROOT  # noqa: E402

ASSETS = ROOT / "paper" / "figs" / "assets"
OUT = ROOT / "paper" / "shared" / "figs"

INK = "#1e293b"
EDGE = "#334155"
MUTED = "#64748b"

ACCENT = {
    "spec": "#475569",
    "prog": "#2563eb",
    "lut": "#ea580c",
    "spice": "#0d9488",
    "diag": "#7c3aed",
    "repair": "#15803d",
    "cx": "#dc2626",
    "out": "#1e293b",
}
TINT = {
    "spec": "#f8fafc",
    "prog": "#eff6ff",
    "lut": "#fff7ed",
    "spice": "#f0fdfa",
    "diag": "#f5f3ff",
    "repair": "#f0fdf4",
    "cx": "#fef2f2",
    "out": "#f8fafc",
}

plt.rcParams.update({
    "font.family": "Liberation Sans",
    "font.size": 7.2,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})


def make_clean_spec_card(task: dict) -> Image.Image:
    """Render a high-legibility 5-line excerpt of the real held-out task specification."""
    tb = task.get("tb", {})
    smap = {s["metric"]: float(s["value"]) for s in task.get("specs", [])}
    cl_pf = float(tb.get("cl", 2e-12)) * 1e12
    ib_ua = float(tb.get("iref", 10e-6)) * 1e6
    gain = smap.get("gain_db", 43.0)
    ugbw_mhz = smap.get("ugbw", 1e6) / 1e6
    pm = smap.get("pm", 70.0)
    pwr_uw = smap.get("power", 30e-6) * 1e6
    lines = [
        f"Task {task['id']} (SKY130 1.8V)",
        "Diff. Op-Amp | 45 PVT Corners",
        f"CL = {cl_pf:g} pF, Ibias = {ib_ua:g} uA",
        f"Gain >= {gain:g} dB, UGBW >= {ugbw_mhz:g} MHz",
        f"PM >= {pm:g} deg, Power <= {pwr_uw:g} uW",
    ]
    f = plt.figure(figsize=(1.55, 0.92), dpi=500)
    f.patch.set_facecolor("white")
    for idx, ln in enumerate(lines):
        y = 0.88 - idx * 0.19
        weight = "bold" if idx == 0 else "normal"
        col = "#1e293b" if idx in (0, 3, 4) else "#475569"
        f.text(0.03, y, ln, ha="left", va="center", fontsize=6.3, fontweight=weight,
               color=col, family="Liberation Sans")
    f.canvas.draw()
    im = Image.frombuffer("RGBA", f.canvas.get_width_height(physical=True), f.canvas.buffer_rgba()).convert("RGB")
    plt.close(f)
    return im


def draw_card(ax, x0: float, y0: float, w: float, h: float, key: str, title: str, icon_fn):
    """Draw a uniform closed single-border rounded card with a soft header fill and zero inner hair-lines."""
    r = 0.055
    hdr_h = 0.25
    # Subtle header background clipped cleanly inside the card bounds before stroking the single outer border
    hdr = FancyBboxPatch(
        (x0 + 0.008, y0 + h - hdr_h),
        w - 0.016,
        hdr_h - 0.008,
        boxstyle=f"round,pad=0,rounding_size={r * 0.85}",
        lw=0,
        fc=TINT[key],
        zorder=2,
    )
    ax.add_patch(hdr)
    # Mask bottom rounding of header tint with white body rectangle
    ax.add_patch(Rectangle((x0 + 0.008, y0 + 0.02), w - 0.016, h - hdr_h + 0.03, lw=0, fc="white", zorder=2.1))
    # Single crisp outer rounded border (no inner double lines)
    outer = FancyBboxPatch(
        (x0, y0),
        w,
        h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        lw=1.15,
        ec=EDGE,
        fc="none",
        zorder=4,
    )
    ax.add_patch(outer)
    yc = y0 + h - hdr_h / 2 - 0.005
    icon_fn(ax, x0 + 0.105, yc, ACCENT[key])
    ax.text(
        x0 + 0.205,
        yc,
        title,
        ha="left",
        va="center",
        color=INK,
        fontsize=6.6,
        fontweight="bold",
        linespacing=0.98,
        zorder=5,
    )
    return hdr_h


def place_inset(ax, path_or_im, x0: float, y0: float, w: float, h: float, pad: float = 0.045):
    im = path_or_im if isinstance(path_or_im, Image.Image) else Image.open(path_or_im).convert("RGB")
    aw, ah = max(0.05, w - 2 * pad), max(0.05, h - 2 * pad)
    ratio = im.size[0] / im.size[1]
    iw, ih = (aw, aw / ratio) if (aw / ratio) <= ah else (ah * ratio, ah)
    cx, cy = x0 + w / 2, y0 + h / 2
    ax.imshow(im, extent=(cx - iw / 2, cx + iw / 2, cy - ih / 2, cy + ih / 2), zorder=3, interpolation="lanczos")


def arrow_seg(ax, p0, p1, ls="-", lw=1.15, color=EDGE, head=True, scale=8.5):
    if head:
        ax.add_patch(FancyArrowPatch(
            p0, p1,
            arrowstyle="-|>",
            mutation_scale=scale,
            lw=lw,
            ls=ls,
            color=color,
            shrinkA=0,
            shrinkB=0,
            zorder=6,
        ))
    else:
        ax.plot([p0[0], p1[0]], [p0[1], p1[1]], ls=ls, lw=lw, color=color, solid_capstyle="round", zorder=6)


def ortho_loop_above(ax, x_start: float, x_end: float, y_box_top: float, y_lane: float,
                     label: str, ls: str = "-", color: str = EDGE):
    """Draw a clean orthogonal feedback arch above the top row with crisp corners and terminal arrowhead."""
    ax.plot([x_start, x_start, x_end], [y_box_top, y_lane, y_lane],
            ls=ls, lw=1.15, color=color, solid_joinstyle="round", solid_capstyle="round", zorder=6)
    arrow_seg(ax, (x_end, y_lane), (x_end, y_box_top + 0.005), ls=ls, lw=1.15, color=color, head=True)
    ax.text(
        (x_start + x_end) / 2,
        y_lane + 0.052,
        label,
        ha="center",
        va="center",
        fontsize=6.8,
        fontweight="bold",
        style="italic",
        color=color,
        zorder=7,
    )


# ---- Distinct flat icons (zero checkmarks) ----
def ic_doc(ax, x, y, c):
    s = 0.058
    pts = [(x - s, y - s * 1.25), (x - s, y + s * 1.25), (x + s * 0.45, y + s * 1.25),
           (x + s, y + s * 0.7), (x + s, y - s * 1.25)]
    ax.add_patch(Polygon(pts, closed=True, fill=False, ec=c, lw=1.05, zorder=5))
    for k in (0.35, -0.08, -0.50):
        ax.plot([x - s * 0.58, x + s * 0.58], [y + s * k * 1.2, y + s * k * 1.2], color=c, lw=0.85, zorder=5)


def ic_code(ax, x, y, c):
    ax.text(x, y, "{ }", ha="center", va="center", color=c, fontsize=8.0, fontweight="bold",
            family="DejaVu Sans Mono", zorder=5)


def ic_lut(ax, x, y, c):
    s = 0.062
    ax.add_patch(Rectangle((x - s, y - s), 2 * s, 2 * s, fill=False, ec=c, lw=1.05, zorder=5))
    for k in (-1 / 3, 1 / 3):
        ax.plot([x - s, x + s], [y + k * 2 * s, y + k * 2 * s], color=c, lw=0.75, zorder=5)
        ax.plot([x + k * 2 * s, x + k * 2 * s], [y - s, y + s], color=c, lw=0.75, zorder=5)


def ic_wave(ax, x, y, c):
    t = np.linspace(-1, 1, 45)
    ax.plot(x + 0.072 * t, y + 0.048 * np.sin(3.0 * t * np.pi / 2), color=c, lw=1.15, zorder=5)


def ic_diag(ax, x, y, c):
    ax.add_patch(Circle((x - 0.014, y + 0.014), 0.044, fill=False, ec=c, lw=1.15, zorder=5))
    ax.plot([x + 0.018, x + 0.064], [y - 0.018, y - 0.064], color=c, lw=1.5, solid_capstyle="round", zorder=5)


def ic_repair(ax, x, y, c):
    ax.plot([x - 0.052, x + 0.030], [y - 0.052, y + 0.030], color=c, lw=1.5, solid_capstyle="round", zorder=5)
    ax.add_patch(Wedge((x + 0.042, y + 0.042), 0.034, 100, 350, width=0.016, fc=c, ec=c, lw=0.3, zorder=5))


def ic_grid(ax, x, y, c):
    s = 0.062
    ax.add_patch(Rectangle((x - s, y - s), 2 * s, 2 * s, fill=False, ec=c, lw=1.0, zorder=5))
    for i in range(3):
        for j in range(3):
            if (i + j) % 2 == 0:
                ax.add_patch(Rectangle(
                    (x - s + i * 2 * s / 3, y - s + j * 2 * s / 3),
                    2 * s / 3, 2 * s / 3, lw=0, fc=c, alpha=0.85, zorder=5
                ))


def ic_mosfet(ax, x, y, c):
    """Clean schematic MOSFET symbol (gate, channel, drain/source terminals — zero checkmarks)."""
    s = 0.062
    # Gate terminal + vertical gate plate
    ax.plot([x - s * 1.05, x - s * 0.45], [y, y], color=c, lw=1.05, zorder=5)
    ax.plot([x - s * 0.45, x - s * 0.45], [y - s * 0.85, y + s * 0.85], color=c, lw=1.15, zorder=5)
    # Channel plate + drain/source leads
    ax.plot([x - s * 0.12, x - s * 0.12], [y - s * 0.95, y + s * 0.95], color=c, lw=1.15, zorder=5)
    ax.plot([x - s * 0.12, x + s * 0.75, x + s * 0.75], [y + s * 0.65, y + s * 0.65, y + s * 1.15], color=c, lw=1.0, zorder=5)
    ax.plot([x - s * 0.12, x + s * 0.75, x + s * 0.75], [y - s * 0.65, y - s * 0.65, y - s * 1.15], color=c, lw=1.0, zorder=5)


def main():
    W, H = 7.2, 2.95
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    # Coordinates: 6 crisp cards on Top Row, 2 spacious cards on Bottom Row
    TOP_Y, TOP_H = 1.42, 1.10
    BOT_Y, BOT_H = 0.07, 1.08
    GAP = 0.145
    widths = [
        ("spec", 1.04, "Specification", ic_doc),
        ("prog", 1.28, "Design-Intent\nProgram", ic_code),
        ("lut", 1.04, "gm/Id LUT\nSizing + ERC", ic_lut),
        ("spice", 1.04, "SPICE\nEvaluation", ic_wave),
        ("diag", 0.96, "Four-Channel\nDiagnosis", ic_diag),
        ("repair", 0.96, "Hierarchical\nRepair", ic_repair),
    ]
    total_w = sum(w for _, w, _, _ in widths) + GAP * (len(widths) - 1)
    x_cur = (W - total_w) / 2
    XS = {}
    for key, w, title, ic in widths:
        hdr_h = draw_card(ax, x_cur, TOP_Y, w, TOP_H, key, title, ic)
        XS[key] = (x_cur, w, hdr_h)
        x_cur += w + GAP

    prov = json.loads((ASSETS / "PROVENANCE.json").read_text())
    task = next(
        json.loads(l)
        for l in (ROOT / "data" / "bench" / "heldout_tasks.jsonl").read_text().splitlines()
        if l.strip() and json.loads(l)["id"] == prov["task"]
    )

    # Populate Top Row insets
    x0, w, hh = XS["spec"]
    place_inset(ax, make_clean_spec_card(task), x0, TOP_Y, w, TOP_H - hh, pad=0.04)

    x0, w, hh = XS["prog"]
    place_inset(ax, ASSETS / "program_snippet.png", x0, TOP_Y, w, TOP_H - hh, pad=0.045)

    x0, w, hh = XS["lut"]
    place_inset(ax, ASSETS / "lut_gmid_nfet.png", x0, TOP_Y, w, TOP_H - hh, pad=0.04)

    x0, w, hh = XS["spice"]
    place_inset(ax, ASSETS / "bode.png", x0, TOP_Y, w, TOP_H - hh, pad=0.04)

    # Four-Channel Diagnosis visual: 4 crisp channel bars (1..4)
    x0, w, hh = XS["diag"]
    bx0, bw = x0 + 0.20, w - 0.29
    body_h = TOP_H - hh
    for idx, frac in enumerate((0.62, 0.88, 0.42, 0.74)):
        yy = TOP_Y + 0.10 + (3 - idx) * ((body_h - 0.20) / 3.6)
        ax.text(x0 + 0.11, yy + 0.042, str(idx + 1), ha="center", va="center",
                fontsize=6.4, fontweight="bold", color=INK, zorder=5)
        ax.add_patch(Rectangle((bx0, yy), bw, 0.084, fill=False, ec="#94a3b8", lw=0.65, zorder=3))
        ax.add_patch(Rectangle((bx0, yy), bw * frac, 0.084, lw=0, fc=ACCENT["diag"],
                               alpha=0.92 if idx == 1 else 0.72, zorder=3))

    # Hierarchical Repair visual: bounded parameter box + trust-region samples
    x0, w, hh = XS["repair"]
    rx, ry, rw, rh = x0 + 0.13, TOP_Y + 0.10, w - 0.26, TOP_H - hh - 0.18
    ax.add_patch(Rectangle((rx, ry), rw, rh, fill=False, ec="#94a3b8", lw=0.75, ls=(0, (2.5, 1.5)), zorder=3))
    rng = np.random.default_rng(7)
    pts = rng.uniform(0.10, 0.90, (12, 2))
    ax.scatter(rx + pts[:, 0] * rw, ry + pts[:, 1] * rh, s=3.2, c="#94a3b8", zorder=4, lw=0)
    inc = (rx + 0.60 * rw, ry + 0.46 * rh)
    ax.add_patch(Circle(inc, 0.135, fc="#dcfce7", ec=ACCENT["repair"], lw=1.0, zorder=4))
    ax.scatter(inc[0] + rng.normal(0, 0.042, 7), inc[1] + rng.normal(0, 0.042, 7),
               s=4.0, c=ACCENT["repair"], zorder=5, lw=0)

    # Bottom Row: Left = Verified Netlist (spanning cols 1..3), Right = Lazy Corner Exchange (spanning cols 4..6)
    out_x0 = XS["spec"][0]
    out_w = (XS["lut"][0] + XS["lut"][1]) - out_x0 - 0.16
    cx_x0 = XS["spice"][0] - 0.08
    cx_w = (XS["repair"][0] + XS["repair"][1]) - cx_x0

    hh_out = draw_card(ax, out_x0, BOT_Y, out_w, BOT_H, "out", "Verified Netlist", ic_mosfet)
    place_inset(ax, ASSETS / "netlist_snippet.png", out_x0, BOT_Y, out_w, BOT_H - hh_out, pad=0.05)

    hh_cx = draw_card(ax, cx_x0, BOT_Y, cx_w, BOT_H, "cx", "Lazy Corner Exchange", ic_grid)
    # Left half of Lazy Corner Exchange: batch-of-4 early-exit verification queue
    qx, qy = cx_x0 + 0.14, BOT_Y + 0.36
    for b in range(3):
        for k in range(4):
            is_fail = (b == 2 and k == 1)
            fc = ACCENT["cx"] if is_fail else "#86efac"
            ax.add_patch(Rectangle((qx + b * 0.37 + k * 0.075, qy), 0.062, 0.068,
                                   lw=0.6, ec="#475569", fc=fc, zorder=4))
        if b < 2:
            arrow_seg(ax, (qx + b * 0.37 + 0.30, qy + 0.034), (qx + (b + 1) * 0.37 - 0.01, qy + 0.034),
                      lw=0.85, scale=6.0)
    for b in range(3, 5):
        for k in range(4):
            ax.add_patch(Rectangle((qx + b * 0.37 + k * 0.075, qy), 0.062, 0.068,
                                   lw=0.55, ec="#cbd5e1", fc="white", ls=(0, (1.5, 1.0)), zorder=4))
    ramp = np.linspace(1.0, 0.15, 200)[None, :]
    ax.imshow(ramp, extent=(qx, qx + 5 * 0.37 - 0.065, qy - 0.13, qy - 0.075),
              cmap="Reds", vmin=0, vmax=1.2, aspect="auto", zorder=3)
    # Right half of Lazy Corner Exchange: real 5x9 45-condition pass/active-set map
    place_inset(ax, ASSETS / "corner_grid.png", cx_x0 + cx_w - 1.32, BOT_Y, 1.28, BOT_H - hh_cx, pad=0.045)

    # ---- Crisp Orthogonal Arrows (Zero Crossings) ----
    y_flow = TOP_Y + (TOP_H - 0.25) / 2
    keys_seq = [k for k, _, _, _ in widths]
    for k_a, k_b in zip(keys_seq, keys_seq[1:]):
        xa, wa, _ = XS[k_a]
        xb, _, _ = XS[k_b]
        arrow_seg(ax, (xa + wa, y_flow), (xb, y_flow), lw=1.2, color=EDGE)

    # Nested orthogonal feedback loops above Top Row:
    # Inner arch (solid): Hierarchical Repair -> gm/Id LUT Sizing + ERC (Refine parameter box)
    xr_in = XS["repair"][0] + XS["repair"][1] * 0.36
    xlut = XS["lut"][0] + XS["lut"][1] * 0.50
    ortho_loop_above(ax, xr_in, xlut, TOP_Y + TOP_H, TOP_Y + TOP_H + 0.135, "Refine", ls="-", color="#15803d")

    # Outer arch (dashed): Hierarchical Repair -> Design-Intent Program (Edit program)
    xr_out = XS["repair"][0] + XS["repair"][1] * 0.68
    xprog = XS["prog"][0] + XS["prog"][1] * 0.50
    ortho_loop_above(ax, xr_out, xprog, TOP_Y + TOP_H, TOP_Y + TOP_H + 0.295, "Edit", ls=(0, (3.5, 2.0)), color="#2563eb")

    # Vertical paired arrows between SPICE Evaluation and Lazy Corner Exchange (Verify down, Promote up)
    x_sp = XS["spice"][0] + XS["spice"][1] * 0.50
    y_corridor = (BOT_Y + BOT_H + TOP_Y) / 2
    arrow_seg(ax, (x_sp - 0.12, TOP_Y), (x_sp - 0.12, BOT_Y + BOT_H), lw=1.15, color=EDGE)
    arrow_seg(ax, (x_sp + 0.12, BOT_Y + BOT_H), (x_sp + 0.12, TOP_Y), lw=1.15, color=ACCENT["cx"])
    ax.text(x_sp - 0.17, y_corridor, "Verify", ha="right", va="center", fontsize=6.5,
            fontweight="bold", style="italic", color=INK)
    ax.text(x_sp + 0.17, y_corridor, "Promote", ha="left", va="center", fontsize=6.5,
            fontweight="bold", style="italic", color=ACCENT["cx"])

    # Horizontal output arrow: Lazy Corner Exchange -> Verified Netlist
    y_bot_flow = BOT_Y + (BOT_H - 0.25) / 2
    arrow_seg(ax, (cx_x0, y_bot_flow), (out_x0 + out_w, y_bot_flow), lw=1.25, color=EDGE)

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "framework.pdf", facecolor="white")
    fig.savefig(OUT / "framework.png", dpi=600, facecolor="white")
    plt.close(fig)
    print("wrote", OUT / "framework.pdf", "and", OUT / "framework.png")


if __name__ == "__main__":
    main()
