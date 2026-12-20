#!/usr/bin/env python3
"""Paper 3 v15.5 Main Figure 1 (180 x 140 mm -> figures_v15/Figure1.{pdf,png}).

Nature Print-Production Taut High-Density Master ("寸版寸金" zero-wasted-space edition):
  - ZERO per-panel subtitles (strict Nature bold lowercase a-e only)
  - Taut 140 mm total height eliminating all inter-row & intra-panel blank voids:
    * Panel a (32 mm): Borderless Nature Cell Biology illustration balanced edge-to-edge (zero dead air)
    * Panel b (42 mm): 8-discipline mirrored diverging butterfly (Bioinformatics-dominant <- 0 -> Functional wet-lab)
                       docked to log-scale corpus-size bars (120 -> 12,371) — 100% area utilization, zero empty triangle!
    * Panel c (42 mm): Expanded 10-yr ferroptosis surge, dual-control erosion & tight bracketed Kitagawa bridge
    * Panel d (52 mm): Wide, balanced 3-column Alluvial / Sankey flow + LLPS ablation (no blank lower-right pocket)
    * Panel e (52 mm): Taut white-gapped zero-NA 3x5 RCD matrix + luminous shaded all-20 state-variable curve
"""
from __future__ import annotations

import json
import pathlib
import sys
import warnings

import matplotlib.image as mpimg
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, PathPatch, Polygon, Rectangle
from matplotlib.path import Path

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))

from paper3_style import (  # noqa: E402
    AMBER, GRID, INK, MUTED, NAVY, PAPER3_HEAT_CMAP,
    PLUM, RUST, RUST_LT, SAGE, SLATE, SLATE_LT,
    TEAL, TEAL_LT, TEAL_MID,
    apply_nature_rcparams, bezier_ribbon,
)

DS = REPO / "data_summaries"
OUT_DIR = REPO / "figures"
ASSETS = OUT_DIR / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)

RC = json.loads((DS / "rigor_cliff_stratified.json").read_text(encoding="utf-8"))
CM = json.loads((DS / "codex_fig_metrics.json").read_text(encoding="utf-8"))
F1M = json.loads((DS / "batch2_f_fig1_metrics.json").read_text(encoding="utf-8"))
D5 = json.loads((DS / "five_domain_audit_summary_600.json").read_text(encoding="utf-8"))

apply_nature_rcparams()
W_MM = 180.0
FIG_H_MM = 140.0


def add_axes_mm(fig, x: float, y_top: float, w: float, h: float):
    return fig.add_axes([x / W_MM, 1.0 - (y_top + h) / FIG_H_MM, w / W_MM, h / FIG_H_MM])


def panel_letter(fig, x_mm: float, y_top_mm: float, letter: str) -> None:
    fig.text(x_mm / W_MM, 1.0 - y_top_mm / FIG_H_MM, letter,
             fontsize=8.6, fontweight="bold", color=INK, ha="left", va="top")


def wilson_ci_pct(k: np.ndarray | int, n: np.ndarray | int):
    k_a = np.asarray(k, dtype=float)
    n_a = np.maximum(np.asarray(n, dtype=float), 1.0)
    p = k_a / n_a
    z = 1.959964
    den = 1.0 + z * z / n_a
    ctr = (p + z * z / (2.0 * n_a)) / den
    hw = z * np.sqrt((p * (1.0 - p) + z * z / (4.0 * n_a)) / n_a) / den
    return 100.0 * p, 100.0 * np.maximum(0.0, ctr - hw), 100.0 * np.minimum(1.0, ctr + hw)


def draw_nature_panel_a(ax) -> None:
    """Taut 32 mm borderless Nature editorial illustration with even horizontal rhythm & zero dead air."""
    ax.set_xlim(0, 174.0)
    ax.set_ylim(0, 32.0)
    ax.axis("off")

    tube_im = mpimg.imread(ASSETS / "fig1a_tube.png")
    cell_im = mpimg.imread(ASSETS / "fig1a_cell.png")

    ax.plot([28.2, 28.2], [2.2, 30.2], color="#E8EDF2", lw=0.6, ls=":", zorder=0)
    ax.plot([134.8, 134.8], [2.2, 30.2], color="#E8EDF2", lw=0.6, ls=":", zorder=0)

    # --- STAGE 1 (x=2.5..24): Refined Dog-Eared Scientific Article Stack ---
    ax.add_patch(FancyBboxPatch((6.4, 9.6), 16.0, 18.8, boxstyle="round,pad=0.1,rounding_size=0.6",
                                facecolor="#EBF0F5", edgecolor="none", zorder=1))
    for dx, dy, fc, ec in [(2.4, 1.8, "#F3F6FA", "#D0DAE4"), (1.2, 0.9, "#F9FBFD", "#BCC8D6")]:
        ax.add_patch(FancyBboxPatch((4.2 + dx, 10.0 + dy), 15.8, 18.6, boxstyle="round,pad=0.05,rounding_size=0.4",
                                    facecolor=fc, edgecolor=ec, lw=0.45, zorder=2))
    fx0, fy0, fw, fh, fold = 4.2, 10.0, 15.8, 18.6, 3.0
    front_poly = [(fx0, fy0), (fx0 + fw, fy0), (fx0 + fw, fy0 + fh - fold), (fx0 + fw - fold, fy0 + fh), (fx0, fy0 + fh)]
    ax.add_patch(Polygon(front_poly, closed=True, facecolor="white", edgecolor="#3A5372", lw=0.72, zorder=3))
    fold_poly = [(fx0 + fw - fold, fy0 + fh), (fx0 + fw - fold, fy0 + fh - fold), (fx0 + fw, fy0 + fh - fold)]
    ax.add_patch(Polygon(fold_poly, closed=True, facecolor="#E6EDF4", edgecolor="#3A5372", lw=0.55, zorder=4))
    ax.add_patch(Rectangle((fx0 + 1.5, fy0 + 15.9), 9.0, 1.15, facecolor=NAVY, alpha=0.82, edgecolor="none", zorder=4))
    for ly, c_l, c_r in [
        (13.6, "#DFE6EE", "#DFE6EE"),
        (11.7, "#F5DFC0", "#DFE6EE"),
        (9.8,  "#DFE6EE", "#F3CFC8"),
        (7.9,  "#DFE6EE", "#DFE6EE"),
        (6.0,  "#CBE1EE", "#DFE6EE"),
        (4.1,  "#DFE6EE", "#DFE6EE"),
        (2.2,  "#DFE6EE", "#DFE6EE"),
    ]:
        ax.add_patch(Rectangle((fx0 + 1.5, fy0 + ly), 5.7, 0.90, facecolor=c_l, edgecolor="none", zorder=4))
        ax.add_patch(Rectangle((fx0 + 8.3, fy0 + ly), 5.7, 0.90, facecolor=c_r, edgecolor="none", zorder=4))
    ax.text(12.6, 7.6, "PMC XML corpus", ha="center", va="top", fontsize=5.35, fontweight="bold", color=INK)
    ax.text(12.6, 4.3, "14,894 records · 98.98% span-aligned", ha="center", va="top", fontsize=4.4, color=MUTED)

    # --- STAGE 2A (x=32..40): Test Tube (In Vitro Droplets) ---
    tube_h = 25.0
    tube_w = tube_h * (tube_im.shape[1] / tube_im.shape[0])
    tx0, ty0 = 33.2, 5.4
    ax.imshow(tube_im, extent=[tx0, tx0 + tube_w, ty0, ty0 + tube_h], aspect="auto", zorder=3, interpolation="bilinear")
    ax.text(tx0 + tube_w / 2.0, 4.2, "Route 1", ha="center", va="top", fontsize=5.2, fontweight="bold", color="#9A600C")
    ax.text(tx0 + tube_w / 2.0, 1.2, "In vitro droplets", ha="center", va="top", fontsize=4.6, color=MUTED)

    p_r1 = Path(
        [(tx0 + tube_w + 0.8, 26.8), (62.0, 31.6), (108.0, 31.6), (136.8, 25.2)],
        [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4],
    )
    ax.add_patch(PathPatch(p_r1, facecolor="none", edgecolor=AMBER, lw=1.1, ls="--", zorder=4))
    ax.add_patch(FancyArrowPatch((133.8, 26.2), (137.4, 25.0), arrowstyle="-|>,head_length=2.8,head_width=1.6",
                                 color=AMBER, lw=1.05, zorder=5))
    ax.text(85.5, 30.8, "Purified coexistence (disabled in cellular ablation)", ha="center", va="bottom",
            fontsize=4.75, style="italic", color="#9A600C")

    # --- STAGE 2B (x=50..84): Living Eukaryotic Cell Cross-Section ---
    cell_h = 24.4
    cell_w = cell_h * (cell_im.shape[1] / cell_im.shape[0])
    cx0, cy0 = 49.5, 4.6
    ax.imshow(cell_im, extent=[cx0, cx0 + cell_w, cy0, cy0 + cell_h], aspect="auto", zorder=3, interpolation="bilinear")
    ax.text(cx0 + cell_w / 2.0, 3.0, "Live-cell context", ha="center", va="top", fontsize=5.0, style="italic", color=TEAL)

    # Route 2: Dissolving terracotta droplets -> solid T-bar veto
    ax.plot([78.2, 114.0], [20.8, 20.8], color=RUST, lw=1.2, ls="--", zorder=5)
    ax.plot([114.0, 114.0], [18.5, 23.1], color=RUST, lw=1.7, solid_capstyle="round", zorder=6)
    ax.text(96.0, 22.2, "Route 2 · Endogenous + 1,6-HD", ha="center", va="bottom",
            fontsize=5.0, fontweight="bold", color=RUST)
    ax.text(115.8, 20.8, "2,5-HD\nlocal veto", ha="left", va="center",
            fontsize=4.7, color=RUST, linespacing=1.08)

    # Route 3: Intact teal droplets + folded protein domain -> sweeps cleanly to Lean 4 policy
    p_r3 = Path(
        [(78.5, 11.8), (103.0, 11.8), (120.0, 11.8), (136.8, 15.6)],
        [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4],
    )
    ax.add_patch(PathPatch(p_r3, facecolor="none", edgecolor=NAVY, lw=1.3, zorder=5))
    ax.add_patch(FancyArrowPatch((133.8, 14.8), (137.4, 15.7), arrowstyle="-|>,head_length=2.8,head_width=1.6",
                                 color=NAVY, lw=1.25, zorder=6))
    ax.text(103.5, 10.2, "Route 3 · Liquidity + SOF mutant", ha="center", va="top",
            fontsize=5.0, fontweight="bold", color=NAVY)
    ax.text(103.5, 6.9, "Isolated from Route 2 veto", ha="center", va="top",
            fontsize=4.55, style="italic", color=MUTED)

    ax.add_patch(FancyArrowPatch((21.4, 20.5), (32.4, 20.5), arrowstyle="-|>,head_length=2.4,head_width=1.3",
                                 color=SLATE, lw=0.8, zorder=2))
    ax.add_patch(FancyArrowPatch((21.4, 14.5), (48.8, 14.5), connectionstyle="arc3,rad=0.14",
                                 arrowstyle="-|>,head_length=2.4,head_width=1.3", color=SLATE, lw=0.8, zorder=2))

    # --- STAGE 3 (x=138..174): Borderless Formal Policy Syntax ---
    ax.plot([138.2, 138.2], [4.5, 29.0], color=NAVY, lw=1.8, solid_capstyle="round", zorder=4)
    ax.text(141.0, 28.6, "Compiled Lean 4 policy", ha="left", va="top", fontsize=5.6, fontweight="bold", color=NAVY)
    ax.text(141.0, 24.8, "Tier 1 route-scoped algebra", ha="left", va="top", fontsize=4.75, color=MUTED)
    ax.text(141.0, 19.6, r"$R_1 \;\vee\; (R_2 \wedge \neg V_2) \;\vee\; R_3$", ha="left", va="center",
            fontsize=6.55, color=INK)
    ax.text(141.0, 14.6, r"Ablate $R_1 \rightarrow$ cellular routes only", ha="left", va="center",
            fontsize=4.7, style="italic", color="#9A600C")
    for idx_k, (col_k, lbl_k) in enumerate([(NAVY, "Strict"), (TEAL_MID, "Relaxed"), (RUST, "Contradicted")]):
        yk = 10.3 - idx_k * 2.8
        ax.scatter([142.0], [yk], s=15, color=col_k, edgecolor="none", zorder=5)
        ax.text(144.2, yk, lbl_k, ha="left", va="center", fontsize=4.8, color=INK)


def main() -> None:
    f4 = F1M["f4"]
    f_lean_yearly = {int(y): (int(v[0]), int(v[1])) for y, v in F1M["f_lean_yearly"].items()}

    fig = plt.figure(figsize=(W_MM / 25.4, FIG_H_MM / 25.4), facecolor="white")

    # =========================================================================
    # PANEL a (y=1.2..33.5 mm): Taut Borderless Nature Illustration
    # =========================================================================
    panel_letter(fig, 2.5, 1.5, "a")
    ax_a = add_axes_mm(fig, 3.0, 1.5, 174.0, 32.0)
    draw_nature_panel_a(ax_a)

    # =========================================================================
    # ROW 1 (y=36.0..79.5 mm): PANEL b (Mirrored Butterfly + Log Volume)
    #                        & PANEL c (Aligned Strictly on Right Rail x_letter=94.0, x_axis=110.5!)
    # =========================================================================
    panel_letter(fig, 2.5, 36.2, "b")
    ax_b = add_axes_mm(fig, 25.5, 41.2, 46.5, 32.5)
    ax_b_n = add_axes_mm(fig, 73.2, 41.2, 16.8, 32.5)

    j7 = CM["joint_7fields"]
    raw_b = [
        ("Disulfidptosis", j7["D"], "RCD"),
        ("Cuproptosis", j7["C"], "RCD"),
        ("Microbiome", j7["MICRO"], "5D"),
        ("Immunother.", j7["ICB"], "5D"),
        ("Ferroptosis", f4, "RCD"),
        ("Senescence", j7["SEN"], "5D"),
        ("Phase sep.", j7["LLPS"], "5D"),
        ("Autophagy", j7["AUTO"], "5D"),
    ]
    # Sort strictly from most bioinformatics-dominant (top) to most functional wet-lab (bottom) -> dramatic S-sweep!
    yb = np.arange(len(raw_b))[::-1].astype(float)
    ax_b.axvline(0.0, color=INK, lw=0.75, zorder=4)
    ax_b.axvspan(-105, 0, facecolor="#FDF6F4", alpha=0.65, zorder=0)
    ax_b.axvspan(0, 105, facecolor="#F3F7FB", alpha=0.65, zorder=0)

    for yi, (nm, r, coh) in zip(yb, raw_b):
        n_v = int(r["n"])
        bio_p = 100.0 * (r["both"] + r["bio_only"]) / n_v
        wet_p = 100.0 * r["neither"] / n_v
        c_bio = RUST if coh == "RCD" else "#C96A53"
        c_wet = NAVY if coh == "RCD" else TEAL
        ax_b.barh(yi, -bio_p, height=0.62, color=c_bio, edgecolor="white", lw=0.45, zorder=3)
        ax_b.barh(yi, wet_p, height=0.62, color=c_wet, edgecolor="white", lw=0.45, zorder=3)
        if bio_p >= 22:
            ax_b.text(-bio_p / 2.0, yi, f"{bio_p:.0f}%", ha="center", va="center", fontsize=4.65, fontweight="bold", color="white", zorder=5)
        else:
            ax_b.text(-bio_p - 2.5, yi, f"{bio_p:.0f}%", ha="right", va="center", fontsize=4.55, color=MUTED, zorder=5)
        if wet_p >= 22:
            ax_b.text(wet_p / 2.0, yi, f"{wet_p:.0f}%", ha="center", va="center", fontsize=4.65, fontweight="bold", color="white", zorder=5)
        else:
            ax_b.text(wet_p + 2.5, yi, f"{wet_p:.0f}%", ha="left", va="center", fontsize=4.55, color=MUTED, zorder=5)

    ax_b.text(-5.0, 7.82, "← Bioinfo.-dominant", ha="right", va="bottom", fontsize=4.85, fontweight="bold", color=RUST, clip_on=False)
    ax_b.text(5.0, 7.82, "Perturbed wet-lab →", ha="left", va="bottom", fontsize=4.85, fontweight="bold", color=NAVY, clip_on=False)
    ax_b.set_yticks(yb)
    ax_b.set_yticklabels([r[0] for r in raw_b], fontsize=5.0)
    for idx_t, tlbl in enumerate(ax_b.get_yticklabels()):
        if raw_b[idx_t][2] == "RCD":
            tlbl.set_fontweight("bold")
    ax_b.set_xlim(-104, 104)
    ax_b.set_ylim(-0.55, 7.65)
    ax_b.set_xticks([-100, -50, 0, 50, 100])
    ax_b.set_xticklabels(["100", "50", "0", "50", "100"], fontsize=4.9)
    ax_b.set_xlabel("Share of records (%)", fontsize=5.8, labelpad=1.5)
    ax_b.xaxis.grid(True, color=GRID, lw=0.35, zorder=0)

    # Docked log-scale corpus size strip (120 -> 12,371) on the right of Panel b!
    for yi, (_nm, r, coh) in zip(yb, raw_b):
        n_v = int(r["n"])
        lv = np.log10(n_v)
        col_n = NAVY if coh == "RCD" else "#A9BAC9"
        ax_b_n.barh(yi, lv, height=0.54, color=col_n, edgecolor="white", lw=0.4, zorder=3)
        txt_n = f"{n_v:,}" if n_v >= 1000 else str(n_v)
        ax_b_n.text(lv + 0.14, yi, txt_n, ha="left", va="center", fontsize=4.55,
                    fontweight="bold" if coh == "RCD" else "normal", color=NAVY if coh == "RCD" else MUTED)
    ax_b_n.text(0.0, 7.82, "Records (log)", ha="left", va="bottom", fontsize=4.7, fontweight="bold", color=MUTED, clip_on=False)
    ax_b_n.set_xlim(0, 7.0)
    ax_b_n.set_ylim(-0.55, 7.65)
    ax_b_n.set_xticks([])
    ax_b_n.set_yticks([])
    for sp in ("top", "right", "bottom"):
        ax_b_n.spines[sp].set_visible(False)
    ax_b_n.spines["left"].set_color(SLATE_LT)
    ax_b_n.spines["left"].set_linewidth(0.5)

    # PANEL c (Row 1 Right): Left spine locked strictly to x=110.5 mm (matches 1e exactly!)
    panel_letter(fig, 94.0, 36.2, "c")
    yrs = sorted(RC["yearly"].keys())
    yr_x = np.array([int(y) for y in yrs])
    yr_n = np.array([RC["yearly"][y]["n"] for y in yrs])
    yr_dual = np.array([RC["yearly"][y]["dual_pct"] for y in yrs])
    yr_dual_k = np.round(yr_dual / 100.0 * yr_n)
    yr_mech = np.array([RC["yearly"][y]["by_paper_type"]["mechanistic_original"]["dual_pct"] for y in yrs])
    yr_mech_n = np.array([RC["yearly"][y]["by_paper_type"]["mechanistic_original"]["n"] for y in yrs])
    yr_mech_k = np.round(yr_mech / 100.0 * yr_mech_n)
    yr_lean_k = np.array([f_lean_yearly[int(y)][0] for y in yrs])
    yr_lean_n = np.array([f_lean_yearly[int(y)][1] for y in yrs])

    _, lo_all, hi_all = wilson_ci_pct(yr_dual_k, yr_n)
    _, lo_mech, hi_mech = wilson_ci_pct(yr_mech_k, yr_mech_n)
    yr_lean, lo_lean, hi_lean = wilson_ci_pct(yr_lean_k, yr_lean_n)

    ax_c1 = add_axes_mm(fig, 110.5, 38.0, 48.0, 7.6)
    ax_c1.fill_between(yr_x, 0, yr_n, color=TEAL_LT, alpha=0.55, zorder=1)
    ax_c1.plot(yr_x[:-1], yr_n[:-1], color=NAVY, lw=1.2, marker="o", ms=2.1, clip_on=False, zorder=3)
    ax_c1.plot(yr_x[-2:], yr_n[-2:], color=NAVY, lw=0.95, ls=":", clip_on=False, zorder=3)
    ax_c1.scatter([yr_x[-1]], [yr_n[-1]], s=12, facecolor="white", edgecolor=NAVY, lw=0.85, clip_on=False, zorder=4)
    ax_c1.text(2025.0, yr_n[-2] + 340, "3,082", ha="center", va="bottom", fontsize=4.9, fontweight="bold", color=NAVY)
    ax_c1.text(2017.2, yr_n[0] + 400, "50", ha="center", va="bottom", fontsize=4.75, color=MUTED)
    ax_c1.set_ylim(0, 4700)
    ax_c1.set_yticks([0, 2000, 4000])
    ax_c1.set_yticklabels(["0", "2k", "4k"], fontsize=4.8)
    ax_c1.set_ylabel("Papers", fontsize=5.15)
    ax_c1.set_xlim(2016.4, 2027.7)
    ax_c1.tick_params(axis="x", labelbottom=False, length=0)

    ax_c2 = add_axes_mm(fig, 110.5, 50.2, 48.0, 23.5)
    ax_c2.axvspan(2016.4, 2020.4, color="#F3F6FA", zorder=0)
    ax_c2.axvspan(2023.6, 2026.5, color="#FDF4F2", zorder=0)
    ax_c2.text(2018.4, 63.5, "2017–2020", ha="center", va="top", fontsize=4.75, color=MUTED)
    ax_c2.text(2025.0, 63.5, "2024–2026*", ha="center", va="top", fontsize=4.75, color=RUST)
    ax_c2.fill_between(yr_x, lo_mech, hi_mech, color="#D8E5F2", alpha=0.45, zorder=1)
    ax_c2.fill_between(yr_x, lo_all, hi_all, color=RUST_LT, alpha=0.34, zorder=1)
    ax_c2.fill_between(yr_x, lo_lean, hi_lean, color=TEAL_LT, alpha=0.42, zorder=1)
    ax_c2.plot(yr_x[:-1], yr_mech[:-1], color=NAVY, lw=1.2, marker="s", ms=2.1, zorder=4)
    ax_c2.plot(yr_x[-2:], yr_mech[-2:], color=NAVY, lw=0.95, ls=":", zorder=4)
    ax_c2.scatter([yr_x[-1]], [yr_mech[-1]], s=12, marker="s", facecolor="white", edgecolor=NAVY, lw=0.85, zorder=5)
    ax_c2.plot(yr_x[:-1], yr_dual[:-1], color=SLATE, lw=1.2, marker="o", ms=2.1, zorder=4)
    ax_c2.plot(yr_x[-2:], yr_dual[-2:], color=SLATE, lw=0.95, ls=":", zorder=4)
    ax_c2.scatter([yr_x[-1]], [yr_dual[-1]], s=12, facecolor="white", edgecolor=SLATE, lw=0.85, zorder=5)
    ax_c2.plot(yr_x[:-1], yr_lean[:-1], color=TEAL, lw=1.35, ls="--", marker="^", ms=2.3, zorder=5)
    ax_c2.plot(yr_x[-2:], yr_lean[-2:], color=TEAL, lw=0.95, ls=":", zorder=5)
    ax_c2.scatter([yr_x[-1]], [yr_lean[-1]], s=13, marker="^", facecolor="white", edgecolor=TEAL, lw=0.9, zorder=6)

    c_handles = [
        Line2D([0], [0], color=NAVY, lw=1.2, marker="s", ms=2.6, label="Mech. orig."),
        Line2D([0], [0], color=SLATE, lw=1.2, marker="o", ms=2.6, label="All regex"),
        Line2D([0], [0], color=TEAL, lw=1.3, ls="--", marker="^", ms=2.8, label="Lean-strict"),
    ]
    ax_c2.legend(handles=c_handles, loc="lower center", bbox_to_anchor=(0.50, 1.02), ncol=3,
                 frameon=False, fontsize=4.75, handlelength=1.05, handletextpad=0.22, columnspacing=0.5)
    for y_val, y_lbl, col in [(float(yr_mech[-1]), 23.0, NAVY),
                              (float(yr_dual[-1]), 13.0, SLATE),
                              (float(yr_lean[-1]), 3.8, TEAL)]:
        ax_c2.plot([2026.18, 2026.55], [y_val, y_lbl], color=col, lw=0.55, alpha=0.85, zorder=6)
        ax_c2.text(2026.62, y_lbl, f"{y_val:.1f}%", ha="left", va="center", fontsize=4.75, fontweight="bold", color=col)
    ax_c2.set_xlim(2016.4, 2027.7)
    ax_c2.set_ylim(0, 66)
    ax_c2.set_yticks([0, 20, 40, 60])
    ax_c2.set_xticks([2017, 2019, 2021, 2023, 2025])
    ax_c2.set_xticklabels(["'17", "'19", "'21", "'23", "'25"])
    ax_c2.set_ylabel("Dual-control (%)", fontsize=5.7)
    ax_c2.set_xlabel("Publication year (*partial 2026)", fontsize=5.7, labelpad=1.5)
    ax_c2.yaxis.grid(True, color=GRID, lw=0.35, zorder=0)

    ax_kw = add_axes_mm(fig, 160.5, 50.2, 16.0, 23.5)
    y_hi, y_mid, y_lo = 25.75, 25.75 - 10.86, 12.17
    ax_kw.bar([0.0], [10.86], bottom=[y_mid], width=0.46, color=RUST, edgecolor="white", lw=0.5, zorder=3)
    ax_kw.bar([0.0], [2.72], bottom=[y_lo], width=0.46, color=SLATE_LT, edgecolor="white", lw=0.5, zorder=3)
    ax_kw.plot([-0.40, 0.30], [y_hi, y_hi], color=SLATE, lw=0.65, ls=":", zorder=2)
    ax_kw.plot([-0.40, 0.30], [y_lo, y_lo], color=RUST, lw=0.65, ls=":", zorder=2)
    ax_kw.plot([0.33, 0.40, 0.40, 0.33], [y_hi, y_hi, y_lo, y_lo], color=INK, lw=0.65, zorder=4)
    ax_kw.text(0.0, y_hi + 2.0, "25.8%", ha="center", va="bottom", fontsize=4.85, color=MUTED)
    ax_kw.text(0.0, y_lo - 2.0, "12.2%", ha="center", va="top", fontsize=4.85, fontweight="bold", color=RUST)
    ax_kw.text(0.0, 54.0, "−13.6 pp", ha="center", va="center", fontsize=5.0, fontweight="bold", color=INK)
    ax_kw.text(0.0, 45.5, "Within −10.9", ha="center", va="center", fontsize=4.75, fontweight="bold", color=RUST)
    ax_kw.text(0.0, 38.0, "Mix −2.7", ha="center", va="center", fontsize=4.75, color=MUTED)
    ax_kw.set_xlim(-0.48, 0.52)
    ax_kw.set_ylim(0, 66)
    ax_kw.axis("off")

    # =========================================================================
    # ROW 2 (y=83.0..138.0 mm): PANEL d (Complete 3-Stage Alluvial — ALL 374 flow to Col 2; ZERO empty corner!)
    #                         & PANEL e (Locked strictly to x_letter=94.0, x_axis=110.5 matching 1c!)
    # =========================================================================
    panel_letter(fig, 2.5, 83.0, "d")
    ax_d = add_axes_mm(fig, 3.0, 84.8, 88.5, 53.2)
    ax_d.set_xlim(-0.46, 2.18)
    ax_d.set_ylim(-14, 464)
    ax_d.axis("off")

    dom_ord = ["LLPS", "AUTO", "SEN", "ICB", "MICRO"]
    dom_pretty = {"LLPS": "Phase sep.", "AUTO": "Autophagy", "SEN": "Senescence", "ICB": "Immunother.", "MICRO": "Microbiome"}
    dom_cols = {"LLPS": TEAL, "AUTO": SAGE, "SEN": TEAL_MID, "ICB": PLUM, "MICRO": AMBER}
    st_ord = ["strict_pass", "relaxed_only", "incomplete", "unassessable", "contradicted"]
    st_pretty = {"strict_pass": "Strict", "relaxed_only": "Relaxed", "incomplete": "Incomplete",
                 "unassessable": "Unassess.", "contradicted": "Contrad."}
    st_cols = {"strict_pass": NAVY, "relaxed_only": TEAL_MID, "incomplete": "#B7C4D0",
               "unassessable": "#D6CBB9", "contradicted": RUST}

    flows = {dm: D5["by_domain"][dm]["all_2017_2026"]["lean4_policy"]["statuses"] for dm in dom_ord}
    in_n = {dm: D5["by_domain"][dm]["all_2017_2026"]["lean4_policy"]["in_scope_n"] for dm in dom_ord}
    st_tot = {st: sum(flows[dm].get(st, 0) for dm in dom_ord) for st in st_ord}

    gap_y = 11.0
    x_c0, x_c1, x_c2 = 0.0, 0.78, 1.46
    bw = 0.095

    c0_pos = {}
    y_cur = 418.0
    for dm in dom_ord:
        h = float(in_n[dm])
        c0_pos[dm] = (y_cur - h, y_cur)
        ax_d.add_patch(Rectangle((x_c0, y_cur - h), bw, h, facecolor=dom_cols[dm], edgecolor="white", lw=0.55, zorder=4))
        ax_d.text(x_c0 - 0.03, y_cur - h / 2.0, f"{dom_pretty[dm]}\n({in_n[dm]})",
                  ha="right", va="center", fontsize=4.75, fontweight="bold" if dm == "LLPS" else "normal",
                  color=INK, linespacing=1.06)
        y_cur -= (h + gap_y)

    c1_pos = {}
    y_cur = 418.0
    for st in st_ord:
        h = float(st_tot[st])
        c1_pos[st] = (y_cur - h, y_cur)
        ax_d.add_patch(Rectangle((x_c1, y_cur - h), bw, h, facecolor=st_cols[st], edgecolor="white", lw=0.55, zorder=4))
        y_cur -= (h + gap_y)
    ax_d.text(x_c1 + bw / 2.0, 424.0, "Strict (101)", ha="center", va="bottom", fontsize=4.65, fontweight="bold", color=NAVY)
    ax_d.text(x_c1 + bw / 2.0, (c1_pos["relaxed_only"][0] + c1_pos["relaxed_only"][1]) / 2.0, "146",
              ha="center", va="center", fontsize=4.4, fontweight="bold", color="white", zorder=5)
    ax_d.text(x_c1 + bw / 2.0, (c1_pos["incomplete"][0] + c1_pos["incomplete"][1]) / 2.0, "95",
              ha="center", va="center", fontsize=4.4, fontweight="bold", color=INK, zorder=5)

    c0_cur = {dm: c0_pos[dm][1] for dm in dom_ord}
    c1_cur = {st: c1_pos[st][1] for st in st_ord}
    strict_slices_c1 = {}
    for dm in dom_ord:
        for st in st_ord:
            v = float(flows[dm].get(st, 0))
            if v <= 0:
                continue
            y0_hi = c0_cur[dm]; y0_lo = y0_hi - v; c0_cur[dm] = y0_lo
            y1_hi = c1_cur[st]; y1_lo = y1_hi - v; c1_cur[st] = y1_lo
            if st == "strict_pass":
                strict_slices_c1[dm] = (y1_lo, y1_hi)
            fc = dom_cols[dm] if st == "strict_pass" else st_cols[st]
            alp = 0.58 if st == "strict_pass" else 0.28
            bezier_ribbon(ax_d, x_c0 + bw, y0_lo, y0_hi, x_c1, y1_lo, y1_hi, fc=fc, alpha=alp, zorder=2)

    # Col 2 (ALL 374 in-scope records carried across to cellular-only ablation — 100% full, zero empty bottom-right!)
    y_drop_hi, y_drop_lo = 418.0, 418.0 - 47.0
    y_keep_hi, y_keep_lo = y_drop_lo - 11.0, y_drop_lo - 11.0 - 54.0
    y_rel2_hi, y_rel2_lo = y_keep_lo - 11.0, y_keep_lo - 11.0 - 146.0
    y_nonp_hi, y_nonp_lo = y_rel2_lo - 11.0, y_rel2_lo - 11.0 - 127.0  # 95 incomplete + 20 unassessable + 12 contradicted

    ax_d.add_patch(Rectangle((x_c2, y_drop_lo), bw, 47.0, facecolor="#F5DEB8", edgecolor=RUST, lw=0.85, ls="--", zorder=4))
    ax_d.add_patch(Rectangle((x_c2, y_keep_lo), bw, 54.0, facecolor=NAVY, edgecolor="white", lw=0.55, zorder=4))
    ax_d.add_patch(Rectangle((x_c2, y_rel2_lo), bw, 146.0, facecolor=TEAL_MID, edgecolor="white", lw=0.55, zorder=4))
    # Sub-segmented non-passing block preserving exact visual distinction of Incomplete (95) / Unassess (20) / Contrad (12)
    ax_d.add_patch(Rectangle((x_c2, y_nonp_hi - 95.0), bw, 95.0, facecolor="#B7C4D0", edgecolor="white", lw=0.45, zorder=4))
    ax_d.add_patch(Rectangle((x_c2, y_nonp_hi - 115.0), bw, 20.0, facecolor="#D6CBB9", edgecolor="white", lw=0.45, zorder=4))
    ax_d.add_patch(Rectangle((x_c2, y_nonp_lo), bw, 12.0, facecolor=RUST, edgecolor="white", lw=0.45, zorder=4))

    # Ribbons Col 1 -> Col 2
    llps_lo, llps_hi = strict_slices_c1["LLPS"]
    bezier_ribbon(ax_d, x_c1 + bw, llps_hi - 47.0, llps_hi, x_c2, y_drop_lo, y_drop_hi, fc=AMBER, alpha=0.55, zorder=3)
    k_cur = y_keep_hi
    bezier_ribbon(ax_d, x_c1 + bw, llps_lo, llps_lo + 3.0, x_c2, k_cur - 3.0, k_cur, fc=TEAL, alpha=0.92, zorder=4)
    k_cur -= 3.0
    for dm in ("AUTO", "SEN", "ICB"):
        slo, shi = strict_slices_c1[dm]
        dv = shi - slo
        bezier_ribbon(ax_d, x_c1 + bw, slo, shi, x_c2, k_cur - dv, k_cur, fc=dom_cols[dm], alpha=0.52, zorder=2)
        k_cur -= dv

    # Carry Relaxed (146) + Incomplete (95) + Unassess (20) + Contrad (12) smoothly to Col 2
    bezier_ribbon(ax_d, x_c1 + bw, c1_pos["relaxed_only"][0], c1_pos["relaxed_only"][1],
                  x_c2, y_rel2_lo, y_rel2_hi, fc=TEAL_MID, alpha=0.26, zorder=2)
    bezier_ribbon(ax_d, x_c1 + bw, c1_pos["incomplete"][0], c1_pos["incomplete"][1],
                  x_c2, y_nonp_hi - 95.0, y_nonp_hi, fc="#B7C4D0", alpha=0.34, zorder=2)
    bezier_ribbon(ax_d, x_c1 + bw, c1_pos["unassessable"][0], c1_pos["unassessable"][1],
                  x_c2, y_nonp_hi - 115.0, y_nonp_hi - 95.0, fc="#D6CBB9", alpha=0.42, zorder=2)
    bezier_ribbon(ax_d, x_c1 + bw, c1_pos["contradicted"][0], c1_pos["contradicted"][1],
                  x_c2, y_nonp_lo, y_nonp_hi - 115.0, fc=RUST, alpha=0.42, zorder=2)

    # Crisp right-side labels aligned along the entire height of Col 2!
    ax_d.text(x_c2 + bw + 0.035, (y_drop_lo + y_drop_hi) / 2.0,
              "In vitro only (47)\nLLPS 58.8% → 3.5%", ha="left", va="center",
              fontsize=4.65, fontweight="bold", color=RUST, linespacing=1.08)
    ax_d.text(x_c2 + bw + 0.035, (y_keep_lo + y_keep_hi) / 2.0,
              "Cellular strict (54)\n3 LLPS · 51 other", ha="left", va="center",
              fontsize=4.65, fontweight="bold", color=NAVY, linespacing=1.08)
    ax_d.text(x_c2 + bw + 0.035, (y_rel2_lo + y_rel2_hi) / 2.0,
              "Relaxed\n(146; 39%)", ha="left", va="center", fontsize=4.65, color=INK, linespacing=1.08)
    ax_d.text(x_c2 + bw + 0.035, y_nonp_hi - 47.5,
              "Incomplete\n(95; 25%)", ha="left", va="center", fontsize=4.6, color=INK, linespacing=1.06)
    ax_d.text(x_c2 + bw + 0.035, y_nonp_hi - 105.0,
              "Unassess. (20)", ha="left", va="center", fontsize=4.45, color=MUTED)
    ax_d.text(x_c2 + bw + 0.035, y_nonp_lo + 6.0,
              "Contrad. (12)", ha="left", va="center", fontsize=4.5, fontweight="bold", color=RUST)

    ax_d.text(x_c0 + bw / 2.0, 449.0, "Disciplines", ha="center", va="bottom", fontsize=4.9, fontweight="bold", color=MUTED)
    ax_d.text(x_c1 + bw / 2.0, 449.0, "Baseline policy", ha="center", va="bottom", fontsize=4.9, fontweight="bold", color=MUTED)
    ax_d.text(x_c2 + bw / 2.0, 449.0, "Cellular ablation", ha="center", va="bottom", fontsize=4.9, fontweight="bold", color=RUST)
    ax_d.text(-0.44, -8.0, "374/600 in-scope records (226 out-of-scope excluded prior to gating)",
              ha="left", va="center", fontsize=4.45, style="italic", color=MUTED)

    # =========================================================================
    # PANEL e (Row 2 Right): STRICTLY ALIGNED TO 1c! (x_letter=94.0, left spine=110.5, right edge=176.5)
    # =========================================================================
    panel_letter(fig, 94.0, 83.0, "e")

    ax_e1 = add_axes_mm(fig, 110.5, 87.8, 62.5, 15.8)
    ax_e1_cb = add_axes_mm(fig, 174.3, 87.8, 2.2, 15.8)
    b1_cd = json.loads((REPO / "data_summaries" / "batch1_cd_summary_v2.json").read_text(encoding="utf-8"))
    b2_f = json.loads((REPO / "data_summaries" / "batch2_f_summary_v2.json").read_text(encoding="utf-8"))
    fw = b2_f["mechanistic_applied_wet_metrics_pct"]
    cw = b1_cd["domains"]["C"]["mechanistic_applied_wet_metrics_pct"]
    dw = b1_cd["domains"]["D"]["mechanistic_applied_wet_metrics_pct"]
    mat_rcd = np.array([
        [fw["state_oxygen_implicit_co2_pct"], fw["state_density_pct"], fw["state_oxygen_explicit_pct"], fw["state_selenium_pct"], fw["state_stiffness_pct"]],
        [cw["state_oxygen_implicit_co2_pct"], cw["state_density_pct"], cw["state_oxygen_explicit_pct"], cw["state_selenium_pct"], cw["state_stiffness_pct"]],
        [dw["state_oxygen_implicit_co2_pct"], dw["state_density_pct"], dw["state_oxygen_explicit_pct"], dw["state_selenium_pct"], dw["state_stiffness_pct"]],
    ], dtype=float)
    im_r = ax_e1.imshow(mat_rcd, cmap=PAPER3_HEAT_CMAP, vmin=0, vmax=80, aspect="auto")
    for r_i in range(3):
        for c_i in range(5):
            v = mat_rcd[r_i, c_i]
            is_bl = v < 10.0
            tc = "white" if v >= 45 else (RUST if is_bl else INK)
            ax_e1.text(c_i, r_i, f"{v:.1f}%", ha="center", va="center",
                       fontsize=4.8, fontweight="bold" if is_bl else "normal", color=tc, zorder=5)
            if is_bl:
                ax_e1.add_patch(Rectangle((c_i - 0.44, r_i - 0.44), 0.88, 0.88,
                                          facecolor="none", edgecolor=RUST, lw=0.85, zorder=6))
    for xg in np.arange(-0.5, 5, 1):
        ax_e1.axvline(xg, color="white", lw=1.35, zorder=4)
    for yg in np.arange(-0.5, 3, 1):
        ax_e1.axhline(yg, color="white", lw=1.35, zorder=4)
    ax_e1.axvline(1.5, color=NAVY, lw=1.05, ls="--", zorder=7)
    ax_e1.text(0.5, -0.66, "Boilerplate", ha="center", va="bottom", fontsize=4.8, fontweight="bold", color=NAVY, clip_on=False)
    ax_e1.text(3.0, -0.66, "Physical blind spots (<10%)", ha="center", va="bottom", fontsize=4.8, fontweight="bold", color=RUST, clip_on=False)
    ax_e1.set_xticks(range(5))
    ax_e1.set_xticklabels([r"5% CO$_2$", "Density", r"Expl. O$_2$", "Exog. Se", "Stiffness"], fontsize=4.7)
    ax_e1.set_yticks(range(3))
    ax_e1.set_yticklabels(["Ferro. (9,107)", "Cupro. (470)", "Disulf. (62)"], fontsize=4.85)
    ax_e1.tick_params(length=0)
    for sp in ("top", "right", "bottom", "left"):
        ax_e1.spines[sp].set_visible(False)
    cb_r = fig.colorbar(im_r, cax=ax_e1_cb)
    cb_r.set_ticks([0, 40, 80])
    cb_r.ax.tick_params(labelsize=4.5, length=1.3, pad=0.8)
    cb_r.outline.set_linewidth(0.35)

    ax_e2 = add_axes_mm(fig, 110.5, 111.8, 66.0, 20.8)
    sv20 = []
    for dm in dom_ord:
        for k, v in D5["by_domain"][dm]["all_2017_2026"]["state_variables"].items():
            sv20.append((float(v["documented_resolved_pct"]), float(v["documented_resolved_ci95"][0]),
                         float(v["documented_resolved_ci95"][1]), dm, k))
    sv20.sort(key=lambda x: x[0])
    xr = np.arange(1, 21, dtype=float)
    y_est = np.array([x[0] for x in sv20])

    ax_e2.axhspan(0, 10, color="#FCECE8", alpha=0.85, zorder=0)
    ax_e2.fill_between(xr, 10.0, np.maximum(10.0, y_est), color="#E9F0F7", alpha=0.68, zorder=1)
    ax_e2.axhline(10.0, color=RUST, ls="--", lw=0.8, zorder=2)
    ax_e2.text(20.3, 4.5, "<10% blind spot", ha="right", va="center", fontsize=4.6, fontweight="bold", color=RUST)

    ax_e2.plot(xr, y_est, color="#9EB2C5", lw=1.05, zorder=2)
    for xi, (est, lo, hi, dm, k) in zip(xr, sv20):
        col = dom_cols[dm]
        ax_e2.plot([xi, xi], [lo, hi], color=col, lw=0.95, alpha=0.88, zorder=3)
        ax_e2.scatter([xi], [est], s=21, color=RUST if est < 10.0 else col, edgecolor="white", lw=0.5, zorder=5)

    ax_e2.annotate("SEN Expl. O$_2$\n9.5%", xy=(1.0, 9.52), xytext=(4.0, 29.0), ha="left", va="center",
                   fontsize=4.6, fontweight="bold", color=RUST, linespacing=1.04,
                   arrowprops=dict(arrowstyle="-", color=RUST, lw=0.55, shrinkA=1, shrinkB=2.4), zorder=7)
    ax_e2.annotate("AUTO Lyso. pH\n17.0%", xy=(2.0, 17.0), xytext=(9.0, 17.5), ha="left", va="center",
                   fontsize=4.55, fontweight="bold", color=SAGE, linespacing=1.04,
                   arrowprops=dict(arrowstyle="-", color=SAGE, lw=0.55, shrinkA=1, shrinkB=2.4), zorder=7)
    ax_e2.annotate("LLPS crowding / SEN pass.\n(47.8%)", xy=(3.5, 47.8), xytext=(1.0, 81.5), ha="left", va="bottom",
                   fontsize=4.45, color=INK, linespacing=1.04,
                   arrowprops=dict(arrowstyle="-", color=SLATE, lw=0.52, shrinkA=1, shrinkB=2.4), zorder=7)
    ax_e2.annotate("MICRO diet/cage\n(50–56%)", xy=(9.0, 55.6), xytext=(13.4, 33.5), ha="left", va="center",
                   fontsize=4.45, color="#8F510D", linespacing=1.04,
                   arrowprops=dict(arrowstyle="-", color=AMBER, lw=0.52, shrinkA=1, shrinkB=2.4), zorder=7)
    ax_e2.text(19.6, 82.0, "Routine controls\n(93–98%)", ha="right", va="top", fontsize=4.45, style="italic", color=MUTED, linespacing=1.05)

    ax_e2.set_xlim(0.3, 20.7)
    ax_e2.set_ylim(0, 105)
    ax_e2.set_xticks([1, 5, 10, 15, 20])
    ax_e2.set_yticks([0, 25, 50, 75, 100])
    ax_e2.set_xlabel("20 five-domain state variables (ranked by reporting)", fontsize=5.35, labelpad=1.2)
    ax_e2.set_ylabel("Documented (%)", fontsize=5.45, labelpad=1.2)
    ax_e2.yaxis.grid(True, color=GRID, lw=0.35, zorder=0)
    e2_h = [Line2D([0], [0], marker="o", color="none", mfc=dom_cols[d], mec="white", ms=3.7, label=d) for d in dom_ord]
    ax_e2.legend(handles=e2_h, loc="lower center", bbox_to_anchor=(0.50, 1.02), ncol=5, frameon=False,
                 fontsize=4.5, handletextpad=0.14, columnspacing=0.48)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        for ext in ("pdf", "png"):
            fig.savefig(OUT_DIR / f"Figure1.{ext}", dpi=600, facecolor="white")
        gw = [str(w.message) for w in caught if "glyph" in str(w.message).lower() or "missing from" in str(w.message).lower()]
    plt.close(fig)
    print(f"Saved v15.5 Figure1.{{pdf,png}} (180 x {FIG_H_MM:.0f} mm; glyph_warnings={len(gw)})")


if __name__ == "__main__":
    main()
