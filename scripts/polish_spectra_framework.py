#!/usr/bin/env python3
"""Surgically polish SPECTRA framework figure (paper/shared/figs/framework.{png,pdf}
and paper/figs/spectra_framework.{png,pdf}) at full 2680x1501 resolution:

1. Top Band 'Scalar Cost Feedback' box (Comment #1): replace bare 5-stick lines + stretched J(w)
   with a cohesive flat 2D 4-channel compression funnel icon + crisp vector J(w) scalar token
   and '4 Specs -> 1 Opaque Scalar' caption, plus a clean single-stroke rounded black border.
2. Stage 2 left column (Comment #2): fix clipped 'g' descender in 'Active-Set SPICE & Diagnosis',
   and replace blurry 4-color bar + cramped 'Shortfall / Vdsat / Mismatch / Sens.' with a
   high-contrast 2x2 vector 4-Channel Diagnostic Stack (C1 Shortfall, C2 Vdsat / OP,
   C3 Mismatch, C4 Sensitivity).
3. Stage 1 inner dashed sub-boxes & contour cleanup (Comments #3 & #4): cleanly erase the
   sliced/blemished dashed contours of 'Design-Intent Program' (64.5, 965.0, 449.0, 1412.5)
   and 'BSIM4 Corner LUTs' (483.0, 965.0, 839.0, 1412.5) and re-stroke them as unbroken
   anti-aliased vector rounded dashed contours, while surgically removing stray border spurs
   and isolated dust specks without disturbing any surrounding text or graphics.
"""

from __future__ import annotations

from collections import deque
import math
from pathlib import Path
import shutil
import subprocess

import matplotlib
matplotlib.use("Agg")
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle
import numpy as np
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
SHARED_FIGS = ROOT / "paper" / "shared" / "figs"
PAPER_FIGS = ROOT / "paper" / "figs"
ASSETS_DIR = PAPER_FIGS / "assets"
BASE_BACKUP = Path(r"D:\Temp\raw_base_spectra.png")
FUNNEL_ASSET = ASSETS_DIR / "scalar_funnel_icon.png"


def clean_funnel_rgba(src_img_path: Path, dst_png_path: Path) -> np.ndarray:
    """Exterior border flood-fill + white de-matting so icon edges have zero JPEG halo."""
    rgb = np.array(Image.open(src_img_path).convert("RGB"), dtype=np.float32)
    h, w, _ = rgb.shape
    dist_w = 255.0 - rgb.min(axis=2)
    is_bg_cand = dist_w < 30.0

    ext_bg = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        for y in (0, h - 1):
            if is_bg_cand[y, x] and not ext_bg[y, x]:
                ext_bg[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if is_bg_cand[y, x] and not ext_bg[y, x]:
                ext_bg[y, x] = True
                q.append((y, x))
    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not ext_bg[ny, nx] and is_bg_cand[ny, nx]:
                ext_bg[ny, nx] = True
                q.append((ny, nx))

    int_white = (~ext_bg) & (dist_w < 26.0)
    rgb[int_white] = 255.0
    rgb[ext_bg] = 255.0
    alpha = np.where(ext_bg, 0.0, 255.0)

    ext_pad = np.pad(ext_bg, 1, constant_values=True)
    adj_ext = ext_pad[:-2, 1:-1] | ext_pad[2:, 1:-1] | ext_pad[1:-1, :-2] | ext_pad[1:-1, 2:]
    fringe = (~ext_bg) & adj_ext & (dist_w < 95.0)
    if np.any(fringe):
        a_norm = np.clip((dist_w[fringe] - 18.0) / (95.0 - 18.0), 0.05, 1.0)
        for ch_i in range(3):
            rgb[fringe, ch_i] = np.clip((rgb[fringe, ch_i] - 255.0 * (1.0 - a_norm)) / a_norm, 0.0, 255.0)
        alpha[fringe] = np.round(a_norm * 255.0)

    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[:, :, :3] = np.clip(np.round(rgb), 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.clip(alpha, 0, 255).astype(np.uint8)

    fg = rgba[:, :, 3] > 16
    ys, xs = np.nonzero(fg)
    pad = 6
    y0, y1 = max(0, int(ys.min()) - pad), min(h, int(ys.max()) + pad + 1)
    x0, x1 = max(0, int(xs.min()) - pad), min(w, int(xs.max()) + pad + 1)
    cropped = rgba[y0:y1, x0:x1].copy()
    dst_png_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(cropped, mode="RGBA").save(dst_png_path)
    return cropped


def erase_rrect_band(
    arr: np.ndarray,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    r: float,
    half_band: float,
    protect_box: tuple[int, int, int, int] | None = None,
) -> None:
    """Erase raster border strokes along a rounded-rectangle perimeter to #FFFFFF."""
    h, w, _ = arr.shape
    saved = None
    if protect_box is not None:
        px0, py0, px1, py1 = protect_box
        saved = arr[py0:py1, px0:px1].copy()

    ix0 = max(0, int(math.floor(x0 - half_band - 3)))
    ix1 = min(w, int(math.ceil(x1 + half_band + 4)))
    iy0 = max(0, int(math.floor(y0 - half_band - 3)))
    iy1 = min(h, int(math.ceil(y1 + half_band + 4)))
    yy, xx = np.mgrid[iy0:iy1, ix0:ix1]
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    hx = max(1.0, 0.5 * (x1 - x0) - r)
    hy = max(1.0, 0.5 * (y1 - y0) - r)
    qx = np.abs(xx - cx) - hx
    qy = np.abs(yy - cy) - hy
    sdf = np.hypot(np.maximum(qx, 0.0), np.maximum(qy, 0.0)) + np.minimum(np.maximum(qx, qy), 0.0) - r
    mask = np.abs(sdf) <= half_band
    sub = arr[iy0:iy1, ix0:ix1]
    sub[mask] = 255

    if protect_box is not None and saved is not None:
        px0, py0, px1, py1 = protect_box
        arr[py0:py1, px0:px1] = saved


def main() -> None:
    local_font_dir = Path(r"D:\Temp\prism_fonts")
    if local_font_dir.is_dir():
        for ttf in sorted(local_font_dir.glob("*.ttf")):
            try:
                fm.fontManager.addfont(str(ttf))
            except Exception:
                pass

    plt.rcParams.update(
        {
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "font.family": "sans-serif",
            "font.sans-serif": [
                "Roboto Condensed",
                "Arial Narrow",
                "Liberation Sans Narrow",
                "DejaVu Sans",
            ],
        }
    )

    if not BASE_BACKUP.is_file():
        BASE_BACKUP.parent.mkdir(parents=True, exist_ok=True)
        raw_bytes = subprocess.check_output(
            ["git", "-C", str(ROOT), "show", "d8d2093a1:paper/shared/figs/framework.png"]
        )
        BASE_BACKUP.write_bytes(raw_bytes)

    arr = np.array(Image.open(BASE_BACKUP).convert("RGB"), dtype=np.uint8)
    h, w, _ = arr.shape

    # -------------------------------------------------------------------------
    # 1. Stage 1 inner dashed sub-boxes (Comments #3 & #4)
    #    True measured perimeters:
    #      S1_InL ('Design-Intent Program'): (64.5, 965.0, 449.0, 1412.5)
    #      S1_InR ('BSIM4 Corner LUTs'):     (483.0, 965.0, 839.0, 1412.5)
    #    Protect interior content boxes so zero letters ('BSIM4', 'Static ERC', CodeBox) are nicked!
    # -------------------------------------------------------------------------
    s1_inl = (64.5, 965.0, 449.0, 1389.5)
    s1_inr = (483.0, 965.0, 839.0, 1389.5)

    erase_rrect_band(arr, *s1_inl, r=26.0, half_band=7.5, protect_box=(74, 988, 441, 1381))
    # Clean sliced top corner fragments & inner corner anti-aliased speck on S1_InL
    arr[957:993, 57:93] = 255     # Top-left sliced corner
    arr[957:993, 422:456] = 255   # Top-right sliced corner
    arr[1378:1386, 433:444] = 255 # Bottom-right inner arc remnant (clear of Static ERC at x<=426)
    # Remove floating ghost smudges between 'Design-Intent Program' (bottom y<=1021) and CodeBox (top y>=1037)
    arr[1024:1036, 110:415] = 255

    erase_rrect_band(arr, *s1_inr, r=26.0, half_band=7.5, protect_box=(503, 983, 828, 1381))
    arr[957:992, 476:501] = 255   # Top-left corner (stops 6px left of 'BSIM4' at x=507)
    arr[957:992, 813:846] = 255   # Top-right corner

    # Clean S1_InL -> S1_InR small horizontal arrow so we redraw it crisply centered in gap (449..483)
    arr[1148:1182, 450:482] = 255

    # -------------------------------------------------------------------------
    # 2. Surgical removal of Top Callout top-edge 4px spurs & Stage 2/3 dust specks
    # -------------------------------------------------------------------------
    # Callout 1..3 top dashed borders sit at y=491..496; y=486..490 had 3 tiny 4px severed dash spurs
    arr[485:491, 70:2620] = 255
    # Two isolated 4x4 dust dots near bottom inside Stage 2 'Hierarchical Bilevel Repair'
    arr[1375:1381, 1419:1425] = 255
    arr[1375:1381, 1663:1670] = 255
    # Single isolated 3x3 dust dot inside Stage 3 '45-PVT Corner Grid' far left of '5 Process'
    arr[1346:1351, 1829:1834] = 255

    # -------------------------------------------------------------------------
    # 3. Top Box 4 ('Scalar Cost Feedback', Comment #1): wipe old box + right-edge step
    # -------------------------------------------------------------------------
    box4 = (1700.5, 195.5, 2077.0, 415.0)
    arr[190:421, 1695:2083] = 255

    # -------------------------------------------------------------------------
    # 4. Stage 2 Left Column (Comment #2):
    #    - Fix clipped 'g' in 'Active-Set SPICE & Diagnosis' (y=952..1053)
    #    - Replace blurry 4-color bar + 'Shortfall / Vdsat / Mismatch / Sens.' (y=1189..1394)
    # -------------------------------------------------------------------------
    arr[952:1053, 922:1338] = 255
    arr[1189:1394, 920:1354] = 255

    if FUNNEL_ASSET.is_file():
        funnel_rgba = np.array(Image.open(FUNNEL_ASSET).convert("RGBA"), dtype=np.uint8)
    else:
        raise FileNotFoundError(f"Missing funnel icon asset at {FUNNEL_ASSET}")

    # -------------------------------------------------------------------------
    # 5. Render crisp vector overlays on exact 2680x1501 @ 200 DPI canvas
    # -------------------------------------------------------------------------
    dpi = 200.0
    fig = plt.figure(figsize=(w / dpi, h / dpi), dpi=dpi, facecolor="#FFFFFF")
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], frameon=False, facecolor="#FFFFFF")
    ax.set_xlim(0.0, float(w))
    ax.set_ylim(float(h), 0.0)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.imshow(arr, extent=(0.0, float(w), float(h), 0.0), interpolation="antialiased", zorder=1)

    C_DARK_DASH = "#1C2937"
    C_BLACK = "#0B0F17"
    C_SLATE = "#233142"
    C_CORAL = "#DF6C53"
    C_AMBER = "#E39C2B"
    C_TEAL = "#3D9490"
    C_BLUE = "#567896"

    def pt_for_px(px: float) -> float:
        return px * 72.0 / dpi

    def draw_rbox(
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        ec: str,
        lw_px: float,
        r_px: float,
        fc: str = "none",
        ls: str | tuple = "solid",
        zorder: int = 5,
    ) -> None:
        ax.add_patch(
            FancyBboxPatch(
                (x0, y0),
                x1 - x0,
                y1 - y0,
                boxstyle=f"round,pad=0.0,rounding_size={r_px}",
                facecolor=fc,
                edgecolor=ec,
                linewidth=pt_for_px(lw_px),
                linestyle=ls,
                zorder=zorder,
            )
        )

    def draw_solid_arrow(
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        color: str = C_BLACK,
        lw_px: float = 4.8,
        hl_px: float = 15.0,
        hw_px: float = 15.0,
        zorder: int = 6,
    ) -> None:
        dx, dy = x1 - x0, y1 - y0
        dist = math.hypot(dx, dy)
        if dist < 1e-3:
            return
        ux, uy = dx / dist, dy / dist
        px, py = -uy, ux
        bx, by = x1 - ux * (hl_px * 0.78), y1 - uy * (hl_px * 0.78)
        if dist > hl_px * 0.82:
            ax.plot(
                [x0, bx],
                [y0, by],
                color=color,
                linewidth=pt_for_px(lw_px),
                solid_capstyle="butt",
                zorder=zorder,
            )
        hx_b, hy_b = x1 - ux * hl_px, y1 - uy * hl_px
        ax.add_patch(
            Polygon(
                [
                    (x1, y1),
                    (hx_b + px * (hw_px * 0.5), hy_b + py * (hw_px * 0.5)),
                    (hx_b - px * (hw_px * 0.5), hy_b - py * (hw_px * 0.5)),
                ],
                closed=True,
                facecolor=color,
                edgecolor="none",
                zorder=zorder + 1,
            )
        )

    def draw_phase_locked_dashed_rbox(
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        ec: str,
        lw_px: float = 4.8,
        r_px: float = 26.0,
        target_period_px: float = 38.0,
        visual_dash_px: float = 21.5,
        zorder: int = 5,
    ) -> None:
        """Draw a closed rounded-rectangle dashed border with 100% uniform arc-length dash/gap spacing
        around all 4 straight edges and all 4 rounded corners (zero seam collision at start/end)."""
        top_len = (x1 - r_px) - (x0 + r_px)
        right_len = (y1 - r_px) - (y0 + r_px)
        bot_len = top_len
        left_len = right_len
        arc_len = 0.5 * math.pi * r_px
        perim = top_len + right_len + bot_len + left_len + 4.0 * arc_len

        # Cumulants starting at top-left arc start (x0, y0 + r_px) going clockwise:
        # 0: TL arc -> 1: Top edge -> 2: TR arc -> 3: Right edge -> 4: BR arc -> 5: Bottom edge -> 6: BL arc -> 7: Left edge
        segs = [
            ("arc", (x0 + r_px, y0 + r_px), math.pi, 1.5 * math.pi, arc_len),
            ("line", (x0 + r_px, y0), (x1 - r_px, y0), 0.0, top_len),
            ("arc", (x1 - r_px, y0 + r_px), 1.5 * math.pi, 2.0 * math.pi, arc_len),
            ("line", (x1, y0 + r_px), (x1, y1 - r_px), 0.0, right_len),
            ("arc", (x1 - r_px, y1 - r_px), 0.0, 0.5 * math.pi, arc_len),
            ("line", (x1 - r_px, y1), (x0 + r_px, y1), 0.0, bot_len),
            ("arc", (x0 + r_px, y1 - r_px), 0.5 * math.pi, math.pi, arc_len),
            ("line", (x0, y1 - r_px), (x0, y0 + r_px), 0.0, left_len),
        ]

        def point_at_s(s_val: float) -> tuple[float, float]:
            s_mod = s_val % perim
            acc = 0.0
            for kind, p_a, p_b, p_c, slen in segs:
                if s_mod <= acc + slen + 1e-7:
                    t = max(0.0, min(1.0, (s_mod - acc) / max(slen, 1e-9)))
                    if kind == "line":
                        return (p_a[0] + t * (p_b[0] - p_a[0]), p_a[1] + t * (p_b[1] - p_a[1]))
                    ang = p_b + t * (p_c - p_b)
                    return (p_a[0] + r_px * math.cos(ang), p_a[1] + r_px * math.sin(ang))
                acc += slen
            return (x0, y0 + r_px)

        n_dashes = max(8, int(round(perim / target_period_px)))
        period = perim / n_dashes
        # Subtract round-cap extension (lw_px total across both ends) so visual ink length == visual_dash_px
        center_dash_len = max(4.0, visual_dash_px - lw_px)
        # Center dash #0 symmetrically on the 45-deg midpoint of the top-left corner arc
        s_offset = 0.5 * arc_len - 0.5 * center_dash_len

        for i in range(n_dashes):
            s0 = s_offset + i * period
            s1 = s0 + center_dash_len
            n_pts = max(6, int(math.ceil(center_dash_len / 1.5)) + 1)
            pts = [point_at_s(s0 + (s1 - s0) * (k / (n_pts - 1))) for k in range(n_pts)]
            xs_p = [pt[0] for pt in pts]
            ys_p = [pt[1] for pt in pts]
            ax.plot(
                xs_p,
                ys_p,
                color=ec,
                linewidth=pt_for_px(lw_px),
                solid_capstyle="round",
                solid_joinstyle="round",
                zorder=zorder,
            )

    # 5a. Re-stroke Stage 1 inner dashed sub-boxes with phase-locked uniform spacing & crisp connecting arrow
    draw_phase_locked_dashed_rbox(
        *s1_inl, ec=C_DARK_DASH, lw_px=4.8, r_px=26.0, target_period_px=38.0, visual_dash_px=21.2, zorder=5
    )
    draw_phase_locked_dashed_rbox(
        *s1_inr, ec=C_DARK_DASH, lw_px=4.8, r_px=26.0, target_period_px=38.0, visual_dash_px=21.2, zorder=5
    )
    draw_solid_arrow(453.0, 1166.0, 479.0, 1166.0, color=C_BLACK, lw_px=4.6, hl_px=13.5, hw_px=13.5)

    # 5b. Re-stroke Top Box 4 ('Scalar Cost Feedback') + 4-channel compression funnel + J(w)
    draw_rbox(*box4, ec=C_BLACK, lw_px=5.6, r_px=28.0, fc="#FFFFFF", zorder=4)

    fh, fw, _ = funnel_rgba.shape
    target_w = 340.0
    target_h = target_w * (fh / fw)
    if target_h > 150.0:
        target_h = 150.0
        target_w = target_h * (fw / fh)
    fx0 = 1700.5 + (376.5 - target_w) * 0.5 - 2.0
    fy0 = 207.0 + (160.0 - target_h) * 0.5
    ax.imshow(
        funnel_rgba,
        extent=(fx0, fx0 + target_w, fy0 + target_h, fy0),
        interpolation="antialiased",
        zorder=6,
    )

    right_part = funnel_rgba[:, int(fw * 0.72) :, :]
    r_ch = right_part[:, :, 0].astype(int)
    b_ch = right_part[:, :, 2].astype(int)
    a_ch = right_part[:, :, 3].astype(int)
    coral_mask = (a_ch > 200) & (r_ch - b_ch > 65) & (r_ch > 175)
    if np.any(coral_mask):
        ys_c, xs_c = np.nonzero(coral_mask)
        tok_cx = fx0 + (int(fw * 0.72) + float(xs_c.mean())) * (target_w / fw)
        tok_cy = fy0 + float(ys_c.mean()) * (target_h / fh)
        ax.text(
            tok_cx,
            tok_cy + 0.5,
            "J(w)",
            ha="center",
            va="center",
            fontsize=pt_for_px(18.0),
            fontweight="bold",
            color="#FFFFFF",
            zorder=8,
        )

    # Bottom caption inside Scalar Cost Feedback using a crisp vector arrow (zero missing font glyph!)
    y_cap = 389.0
    ax.text(
        1826.0,
        y_cap,
        "4 Specs",
        ha="right",
        va="center",
        fontsize=pt_for_px(21.5),
        fontweight="bold",
        color=C_SLATE,
        zorder=8,
    )
    draw_solid_arrow(1836.0, y_cap, 1864.0, y_cap, color=C_SLATE, lw_px=3.4, hl_px=9.5, hw_px=9.0, zorder=8)
    ax.text(
        1874.0,
        y_cap,
        "1 Opaque Scalar",
        ha="left",
        va="center",
        fontsize=pt_for_px(21.5),
        fontweight="bold",
        color=C_SLATE,
        zorder=8,
    )

    # 5c. Stage 2 Left Column: unclipped 'Active-Set SPICE & Diagnosis' + 2x2 '4-Channel Diagnostic Stack'
    ax.text(
        1126.0,
        997.0,
        "Active-Set SPICE\n& Diagnosis",
        ha="center",
        va="center",
        fontsize=pt_for_px(37.5),
        fontweight="bold",
        color=C_BLACK,
        linespacing=1.06,
        zorder=8,
    )

    draw_solid_arrow(1126.0, 1191.0, 1126.0, 1219.0, color=C_BLACK, lw_px=4.8, hl_px=15.5, hw_px=15.5)

    ax.text(
        1120.0,
        1239.0,
        "4-Channel Diagnostic Stack",
        ha="center",
        va="center",
        fontsize=pt_for_px(30.0),
        fontweight="bold",
        color=C_BLACK,
        zorder=8,
    )

    cards = [
        (924.0, 1262.0, "C1", C_CORAL, "#FDF2EF", "Shortfall"),
        (1124.0, 1262.0, "C2", C_AMBER, "#FEF8EC", "Vdsat / OP"),
        (924.0, 1329.0, "C3", C_TEAL, "#EEF7F6", "Mismatch"),
        (1124.0, 1329.0, "C4", C_BLUE, "#F0F4F8", "Sensitivity"),
    ]
    cw, ch, tab_w, rad_c = 188.0, 58.0, 47.0, 10.0
    for cx0, cy0, tag, accent_c, tint_c, label_txt in cards:
        draw_rbox(cx0, cy0, cx0 + cw, cy0 + ch, ec="none", lw_px=0.0, r_px=rad_c, fc=tint_c, zorder=5)
        draw_rbox(cx0, cy0, cx0 + tab_w + rad_c, cy0 + ch, ec="none", lw_px=0.0, r_px=rad_c, fc=accent_c, zorder=6)
        ax.add_patch(
            Rectangle(
                (cx0 + tab_w, cy0),
                rad_c + 2.0,
                ch,
                facecolor=tint_c,
                edgecolor="none",
                zorder=6.2,
            )
        )
        ax.plot(
            [cx0 + tab_w, cx0 + tab_w],
            [cy0 + 1.5, cy0 + ch - 1.5],
            color=C_SLATE,
            linewidth=pt_for_px(2.8),
            zorder=6.5,
        )
        draw_rbox(cx0, cy0, cx0 + cw, cy0 + ch, ec=C_SLATE, lw_px=3.4, r_px=rad_c, fc="none", zorder=7)
        ax.text(
            cx0 + tab_w * 0.5,
            cy0 + ch * 0.5 + 0.5,
            tag,
            ha="center",
            va="center",
            fontsize=pt_for_px(21.0),
            fontweight="bold",
            color="#FFFFFF",
            zorder=8,
        )
        ax.text(
            cx0 + tab_w + (cw - tab_w) * 0.5,
            cy0 + ch * 0.5 + 0.5,
            label_txt,
            ha="center",
            va="center",
            fontsize=pt_for_px(22.5),
            fontweight="bold",
            color=C_BLACK,
            zorder=8,
        )

    draw_solid_arrow(1318.0, 1323.0, 1351.0, 1323.0, color=C_BLACK, lw_px=4.8, hl_px=14.5, hw_px=14.5)

    SHARED_FIGS.mkdir(parents=True, exist_ok=True)
    PAPER_FIGS.mkdir(parents=True, exist_ok=True)

    out_shared_png = SHARED_FIGS / "framework.png"
    out_shared_pdf = SHARED_FIGS / "framework.pdf"
    fig.savefig(out_shared_png, dpi=dpi, facecolor="#FFFFFF", edgecolor="none")
    fig.savefig(
        out_shared_pdf,
        dpi=300,
        facecolor="#FFFFFF",
        edgecolor="none",
        metadata={"Creator": "", "Producer": "", "Author": "", "Title": ""},
    )
    plt.close(fig)

    shutil.copy2(out_shared_png, PAPER_FIGS / "spectra_framework.png")
    shutil.copy2(out_shared_pdf, PAPER_FIGS / "spectra_framework.pdf")
    print(f"Saved surgically polished SPECTRA framework -> {out_shared_png} and {out_shared_pdf}")


if __name__ == "__main__":
    main()
