#!/usr/bin/env python3
"""Paper 3 v15.2 Extended Data Figure 4 -> figures_v15/Extended_Data_Figure4.{pdf,png}.

Nature print-production 180 mm Swiss-Grid edition:
  - Strict vertical rail alignment:
      Left column:  a1 (14.0..92.0) & b1 (34.0..92.0) locked to exact right rail 92.0 mm.
      Right column: a2 (108.0..176.0) & b2..b3 (108.0..176.0) locked to exact 108.0..176.0 mm rails!
  - Non-bar visual diversity & Nature-grade editorial illustration in 4c:
      a: Continuous 1-hop -> 2-hop -> 3-hop Joint Grade I decay curves with 95% Wilson CIs (a1, ZERO bars!)
         + 5,000-perm collapse null diagnostics (a2).
      b: Native Lean signed-chain discordance nulls (b1) + ranked Cleveland hub-bubble stems for 3-hop target
         hubs (b2) & source hubs (b3, ZERO bars!).
      c: Nature editorial high-density epithelial monolayer + magnified E-cadherin adherens-junction bilayer
         illustration composited cleanly with vector CDH1 -> NF2 -| YAP1 sign-algebra circuit + YAP1 lab split
         (24 sup. vs 20 pro., n = 44) & wet-lab cell-density reporting (29.2% omit / 70.8% rep., n = 9,107).
"""
from __future__ import annotations

import json
import pathlib
import sys
import warnings

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
from matplotlib.patches import Arc, Circle, FancyArrowPatch, FancyBboxPatch, Wedge
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))

from paper3_style import (  # noqa: E402
    AMBER, AMBER_LT, GRID, INK, MUTED, NAVY,
    RUST, RUST_LT, SAGE, SLATE, SLATE_LT,
    TEAL, TEAL_LT, draw_arrow,
)

OUT_DIR = REPO / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)
ASSETS = OUT_DIR / "assets"
DATA_DIR = REPO / "data_summaries"

NULLS = json.loads((DATA_DIR / "graph_null_models_audit.json").read_text(encoding="utf-8"))
ATLAS = json.loads((DATA_DIR / "atlas_data.json").read_text(encoding="utf-8"))
FSUM = json.loads((DATA_DIR / "batch2_f_summary_v2.json").read_text(encoding="utf-8"))

W_MM = 180.0
H_MM = 148.0


def setup_rc() -> None:
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "font.size": 6.1,
        "axes.labelsize": 6.2,
        "axes.titlesize": 6.3,
        "xtick.labelsize": 5.5,
        "ytick.labelsize": 5.5,
        "axes.linewidth": 0.6,
        "xtick.major.width": 0.55,
        "ytick.major.width": 0.55,
        "xtick.major.size": 2.3,
        "ytick.major.size": 2.3,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": INK,
        "text.color": INK,
        "axes.labelcolor": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "savefig.dpi": 600,
    })


def add_ax(fig: plt.Figure, x: float, y_top: float, w: float, h: float) -> plt.Axes:
    return fig.add_axes([x / W_MM, 1.0 - (y_top + h) / H_MM, w / W_MM, h / H_MM])


def panel_lbl(fig: plt.Figure, x_mm: float, y_top_mm: float, letter: str) -> None:
    fig.text(x_mm / W_MM, 1.0 - y_top_mm / H_MM, letter, fontsize=9.2, fontweight="bold",
             color=INK, ha="left", va="top")


def wci(k: int, n: int) -> tuple[float, float, float]:
    p = k / max(n, 1)
    z = 1.959964
    den = 1.0 + z * z / max(n, 1)
    ctr = (p + z * z / (2.0 * max(n, 1))) / den
    hw = z * np.sqrt((p * (1.0 - p) + z * z / (4.0 * max(n, 1))) / max(n, 1)) / den
    return 100.0 * p, 100.0 * max(0.0, ctr - hw), 100.0 * min(1.0, ctr + hw)


def main() -> None:
    setup_rc()
    yap = next(n for n in ATLAS["network"]["nodes"] if n["id"] == "YAP1")
    assert yap["dir"] == -1 and yap["groups"] == 24 and yap["groups_opp"] == 20
    wet_dens_rep = float(FSUM["mechanistic_applied_wet_metrics_pct"]["state_density_pct"])
    wet_dens_omit = 100.0 - wet_dens_rep
    assert abs(wet_dens_rep - 70.8) < 0.15

    fig = plt.figure(figsize=(W_MM / 25.4, H_MM / 25.4), facecolor="white")

    L_R = 92.0
    R_X, R_R = 108.0, 176.0

    # =========================================================================
    # ROW 0 (y=3..43 mm): PANEL a — Continuous Hop-Decay Curves (ZERO BARS!) & 5,000-Perm Nulls
    # =========================================================================
    panel_lbl(fig, 2.5, 2.5, "a")
    ax_a1 = add_ax(fig, 14.0, 6.5, L_R - 14.0, 29.0)
    hops = np.array([1.0, 2.0, 3.0])
    te_raw = [(140, 292), (4, 172), (0, 115)]
    pm_raw = [(4, 173), (0, 115), (0, 31)]
    te_p, te_lo, te_hi = zip(*[wci(k, n) for k, n in te_raw])
    pm_p, pm_lo, pm_hi = zip(*[wci(k, n) for k, n in pm_raw])

    ax_a1.fill_between(hops - 0.05, te_lo, te_hi, color=TEAL_LT, alpha=0.55, zorder=1)
    ax_a1.fill_between(hops + 0.05, pm_lo, pm_hi, color=RUST_LT, alpha=0.55, zorder=1)
    ax_a1.plot(hops - 0.05, te_p, color=TEAL, lw=1.7, marker="o", ms=5.0, markeredgecolor="white",
               markeredgewidth=0.5, label="Terminal-effect paths", zorder=4)
    ax_a1.plot(hops + 0.05, pm_p, color=RUST, lw=1.7, ls="--", marker="s", ms=4.8, markeredgecolor="white",
               markeredgewidth=0.5, label="Pure-molecular paths", zorder=4)
    for xh, p, (k, n) in zip(hops, te_p, te_raw):
        if xh == 1:
            ax_a1.text(xh + 0.08, p + 2.2, f"{p:.1f}% ({k}/{n})", ha="left", va="bottom",
                       fontsize=4.95, fontweight="bold", color=TEAL)
        elif xh == 2:
            ax_a1.text(xh + 0.05, p + 6.8, f"{p:.1f}% ({k}/{n})", ha="left", va="bottom",
                       fontsize=4.95, fontweight="bold", color=TEAL)
        else:
            ax_a1.text(xh - 0.04, p + 5.2, f"{p:.1f}% ({k}/{n})", ha="center", va="bottom",
                       fontsize=4.95, fontweight="bold", color=TEAL)
    for xh, p, (k, n) in zip(hops, pm_p, pm_raw):
        ax_a1.text(xh + (0.08 if xh == 1 else 0.05), p + (3.2 if xh == 1 else -4.8 if xh == 2 else -4.8),
                   f"{p:.1f}% ({k}/{n})", ha="left" if xh == 1 else "center",
                   va="bottom" if xh == 1 else "top", fontsize=4.85, fontweight="bold", color=RUST)

    ax_a1.set_xticks([1, 2, 3])
    ax_a1.set_xticklabels(["1-hop\n(292 / 173)", "2-hop\n(172 / 115)", "3-hop\n(115 / 31)"], fontsize=5.2, fontweight="bold")
    ax_a1.set_ylabel("Joint Grade I survival (%, 95% CI)")
    ax_a1.set_xlim(0.72, 3.35)
    ax_a1.set_ylim(-9.5, 62)
    ax_a1.set_yticks([0, 20, 40, 60])
    ax_a1.axhline(0, color=GRID, lw=0.6, zorder=1)
    ax_a1.yaxis.grid(True, color=GRID, lw=0.4, zorder=0)
    ax_a1.legend(loc="upper right", frameon=False, fontsize=5.05, handlelength=1.4)

    ax_a2 = add_ax(fig, R_X, 6.5, R_R - R_X, 29.0)
    ep = NULLS["epistemic_collapse_nulls"]
    n1 = ep["null1_joint_node_and_edge_perm"]
    n1b = ep["null1b_fixed_real_nodes_permute_edges_only"]
    cats_n = ["2-hop\nNode I", "2-hop\nJoint I", "3-hop\nNode I", "3-hop\nJoint I"]
    obs_n = [40, 4, 11, 0]
    null_m = [n1["hop2_node_I"]["mean"], n1b["hop2_joint_I_given_real_40_nodeI"]["mean"],
              n1["hop3_node_I"]["mean"], n1b["hop3_joint_I_given_real_11_nodeI"]["mean"]]
    null_lo = [n1["hop2_node_I"]["ci95"][0], n1b["hop2_joint_I_given_real_40_nodeI"]["ci95"][0],
               n1["hop3_node_I"]["ci95"][0], n1b["hop3_joint_I_given_real_11_nodeI"]["ci95"][0]]
    null_hi = [n1["hop2_node_I"]["ci95"][1], n1b["hop2_joint_I_given_real_40_nodeI"]["ci95"][1],
               n1["hop3_node_I"]["ci95"][1], n1b["hop3_joint_I_given_real_11_nodeI"]["ci95"][1]]
    xn = np.arange(4, dtype=float)
    for i in range(4):
        ax_a2.plot([xn[i] - 0.14, xn[i] - 0.14], [null_lo[i], null_hi[i]], color=SLATE, lw=2.3, solid_capstyle="round", zorder=2)
        ax_a2.scatter([xn[i] - 0.14], [null_m[i]], s=22, color=SLATE, edgecolor="white", lw=0.45, zorder=3,
                      label="5,000-perm null (95% CI)" if i == 0 else None)
        is_node = i in (0, 2)
        col_o = TEAL if is_node else RUST
        lbl_o = "Observed Node I" if i == 0 else ("Observed Joint I" if i == 1 else None)
        ax_a2.scatter([xn[i] + 0.14], [obs_n[i]], s=28, marker="D", color=col_o, edgecolor="white", lw=0.45, zorder=5, label=lbl_o)
        ax_a2.text(xn[i] + 0.25, obs_n[i] + 0.8, f"{obs_n[i]}", ha="left", va="bottom",
                   fontsize=5.4, fontweight="bold", color=col_o)
    ax_a2.set_xticks(xn)
    ax_a2.set_xticklabels(cats_n, fontsize=5.25, fontweight="bold")
    ax_a2.set_xlim(-0.5, 3.65)
    ax_a2.set_ylim(-3.5, 60)
    ax_a2.set_yticks([0, 20, 40, 60])
    ax_a2.set_ylabel("Qualifying paths (n)")
    ax_a2.yaxis.grid(True, color=GRID, lw=0.4, zorder=0)
    ax_a2.legend(loc="upper right", frameon=False, fontsize=4.95, handletextpad=0.25)

    # =========================================================================
    # ROW 1 (y=46..85 mm): PANEL b — Signed Nulls & Ranked Hub Dot-Bubble Stems (ZERO BARS!)
    # =========================================================================
    panel_lbl(fig, 2.5, 46.5, "b")
    sp = NULLS["signed_paradox_nulls"]
    b_r3 = sp["source_hub_clustered_bootstrap"]["hop3_rate"]
    n_s2 = sp["null2_both_node_and_edge_signs_perm"]["hop2_rate"]
    n_s3 = sp["null2_both_node_and_edge_signs_perm"]["hop3_rate"]

    ax_b1 = add_ax(fig, 34.0, 51.5, L_R - 34.0, 27.0)
    rows_b1 = [
        ("Random null (3-hop)", 100 * n_s3["mean"], 100 * n_s3["ci95"][0], 100 * n_s3["ci95"][1], SLATE),
        ("Random null (2-hop)", 100 * n_s2["mean"], 100 * n_s2["ci95"][0], 100 * n_s2["ci95"][1], SLATE_LT),
        ("Observed 3-hop (112)", 22.32, 100 * b_r3["ci95"][0], 100 * b_r3["ci95"][1], RUST),
        ("Observed 2-hop (148)", 8.11, 4.70, 13.64, TEAL),
    ]
    yb1 = np.arange(len(rows_b1), dtype=float)
    for yi, (_lbl, mv, lo, hi, col) in enumerate(rows_b1):
        if yi % 2 == 0:
            ax_b1.axhspan(yi - 0.45, yi + 0.45, color="#F7F9FB", zorder=0)
        ax_b1.plot([lo, hi], [yi, yi], color=col, lw=2.0, solid_capstyle="round", zorder=3)
        ax_b1.scatter([mv], [yi], s=26, color=col, edgecolor="white", lw=0.45, zorder=4)
        ax_b1.text(hi + 1.8, yi, f"{mv:.1f}%", va="center", ha="left", fontsize=5.2,
                   fontweight="bold" if yi >= 2 else "normal", color=INK)
    ax_b1.set_yticks(yb1)
    ax_b1.set_yticklabels([r[0] for r in rows_b1], fontsize=5.2)
    ax_b1.set_xlim(0, 72)
    ax_b1.set_ylim(-0.55, 3.55)
    ax_b1.set_xticks([0, 20, 40, 60])
    ax_b1.set_xlabel("Signed discordance rate (%, 95% CI)")
    ax_b1.xaxis.grid(True, color=GRID, lw=0.4, zorder=0)

    ax_b2 = add_ax(fig, R_X, 51.5, 29.0, 27.0)
    t_hubs = sp["hub_concentration"]["hop3_by_target"][:5][::-1]
    yt = np.arange(len(t_hubs), dtype=float)
    for yi, (_nm, cnt) in enumerate(t_hubs):
        if yi % 2 == 0:
            ax_b2.axhspan(yi - 0.45, yi + 0.45, color="#F7F9FB", zorder=0)
        col = NAVY if cnt >= 8 else SLATE
        ax_b2.plot([0, cnt], [yi, yi], color=SLATE_LT, lw=1.4, zorder=2)
        ax_b2.scatter([cnt], [yi], s=24 + 5.0 * cnt, color=col, edgecolor="white", lw=0.55, zorder=4)
        ax_b2.text(cnt + 0.85, yi, str(cnt), va="center", ha="left", fontsize=5.1,
                   fontweight="bold" if cnt >= 8 else "normal", color=col)
    ax_b2.set_yticks(yt)
    ax_b2.set_yticklabels([x[0].capitalize() if x[0].islower() else x[0] for x in t_hubs], fontsize=5.1, fontweight="bold")
    ax_b2.set_xlim(0, 13.5)
    ax_b2.set_xticks([0, 5, 10])
    ax_b2.set_title("3-hop target hubs", fontsize=5.35, fontweight="bold", color=NAVY, pad=2.5)
    ax_b2.set_xlabel("Chains (n)")
    ax_b2.xaxis.grid(True, color=GRID, lw=0.4, zorder=0)

    ax_b3 = add_ax(fig, 151.0, 51.5, R_R - 151.0, 27.0)
    s_hubs = sp["hub_concentration"]["hop3_by_source"][:5][::-1]
    ys = np.arange(len(s_hubs), dtype=float)
    for yi, (_nm, cnt) in enumerate(s_hubs):
        if yi % 2 == 0:
            ax_b3.axhspan(yi - 0.45, yi + 0.45, color="#F7F9FB", zorder=0)
        col = AMBER if cnt >= 3 else SLATE
        ax_b3.plot([0, cnt], [yi, yi], color=SLATE_LT, lw=1.4, zorder=2)
        ax_b3.scatter([cnt], [yi], s=24 + 7.0 * cnt, color=col, edgecolor="white", lw=0.55, zorder=4)
        ax_b3.text(cnt + 0.5, yi, str(cnt), va="center", ha="left", fontsize=5.1,
                   fontweight="bold" if cnt >= 3 else "normal", color=INK)
    ax_b3.set_yticks(ys)
    ax_b3.set_yticklabels([x[0].capitalize() if x[0].islower() else x[0] for x in s_hubs], fontsize=5.0, fontweight="bold")
    ax_b3.set_xlim(0, 7.0)
    ax_b3.set_xticks([0, 2, 4, 6])
    ax_b3.set_title("3-hop source hubs", fontsize=5.35, fontweight="bold", color=NAVY, pad=2.5)
    ax_b3.set_xlabel("Chains (n)")
    ax_b3.xaxis.grid(True, color=GRID, lw=0.4, zorder=0)

    # =========================================================================
    # ROW 2 (y=90..146 mm): PANEL c — NATURE-GRADE EDITORIAL CDH1 -> NF2 -| YAP1 CIRCUIT!
    # =========================================================================
    panel_lbl(fig, 2.5, 90.0, "c")
    ax_c1 = add_ax(fig, 3.0, 93.0, 118.5, 49.5)
    ax_c1.set_xlim(0, 118.5)
    ax_c1.set_ylim(0, 49.5)
    ax_c1.axis("off")

    # 1. Composite Nature-grade high-density epithelial monolayer illustration (left)
    im_mono = Image.open(ASSETS / "ed4c_monolayer.png")
    ab_mono = AnnotationBbox(OffsetImage(im_mono, zoom=0.145), (14.5, 28.5), frameon=False, zorder=2)
    ax_c1.add_artist(ab_mono)
    ax_c1.text(14.5, 8.2, "High-density\nconfluent monolayer", ha="center", va="center",
               fontsize=5.1, fontweight="bold", color=NAVY, linespacing=1.12, zorder=5)

    # 2. Composite magnified E-cadherin adherens-junction phospholipid bilayer (zoomed callout!)
    ax_c1.add_patch(FancyBboxPatch((30.8, 12.2), 16.4, 30.8, boxstyle="round,pad=0.3,rounding_size=2.0",
                                   facecolor="#F8FBFD", edgecolor=TEAL, lw=0.7, ls="--", zorder=1))
    im_cad = Image.open(ASSETS / "ed4c_cadherin.png")
    ab_cad = AnnotationBbox(OffsetImage(im_cad, zoom=0.112), (39.0, 27.6), frameon=False, zorder=3)
    ax_c1.add_artist(ab_cad)
    ax_c1.text(39.0, 8.2, "CDH1 adherens\njunction zipper", ha="center", va="center",
               fontsize=5.0, fontweight="bold", color=RUST, linespacing=1.12, zorder=5)

    # Delicate dotted zoom rays connecting monolayer cell-cell junction to magnified bilayer box
    ax_c1.plot([19.2, 30.8], [32.2, 42.4], color=TEAL, lw=0.6, ls=":", alpha=0.85, zorder=2)
    ax_c1.plot([19.2, 26.8], [26.8, 13.0], color=TEAL, lw=0.6, ls=":", alpha=0.0, zorder=2)
    ax_c1.plot([19.2, 30.8], [27.0, 12.8], color=TEAL, lw=0.6, ls=":", alpha=0.85, zorder=2)

    # 3. Crisp downstream vector signaling architecture & sign algebra
    # Soft concordant (top) & discordant (bottom) outcome bands
    ax_c1.add_patch(FancyBboxPatch((82.5, 27.2), 34.8, 17.5, boxstyle="round,pad=0.25,rounding_size=1.8",
                                   facecolor="#EFF7F4", edgecolor="#C5E0D6", lw=0.7, zorder=0))
    ax_c1.add_patch(FancyBboxPatch((82.5, 4.8), 34.8, 17.5, boxstyle="round,pad=0.25,rounding_size=1.8",
                                   facecolor="#FDF4F2", edgecolor="#EED2CA", lw=0.7, zorder=0))

    def sign_badge(x, y, txt, col):
        ax_c1.add_patch(Circle((x, y), 2.35, facecolor="white", edgecolor=col, lw=0.9, zorder=7))
        ax_c1.text(x, y, txt, ha="center", va="center", fontsize=4.8, fontweight="bold", color=col, zorder=8)

    # Cortical NF2 (Merlin) scaffold medallion
    ax_c1.add_patch(Wedge((56.2, 26.5), 5.9, 125, 235, width=1.9, facecolor=TEAL, edgecolor=NAVY, lw=0.75, zorder=4))
    ax_c1.add_patch(Circle((56.9, 26.5), 4.8, facecolor=TEAL_LT, edgecolor=TEAL, lw=1.05, zorder=3))
    ax_c1.text(57.2, 27.9, "NF2", ha="center", va="center", fontsize=5.5, fontweight="bold", color=NAVY, zorder=5)
    ax_c1.text(57.2, 24.4, "Grade I (−)", ha="center", va="center", fontsize=4.35, color=MUTED, zorder=5)

    # Nuclear-envelope dashed arc + YAP1 Grade C conditional hub
    ax_c1.add_patch(Arc((75.8, 26.5), 14.5, 21.0, theta1=108, theta2=252, edgecolor=SLATE, lw=0.95, ls="--", zorder=2))
    ax_c1.add_patch(Circle((73.2, 26.5), 5.1, facecolor=AMBER_LT, edgecolor=AMBER, lw=1.15, zorder=4))
    ax_c1.text(73.2, 27.9, "YAP1", ha="center", va="center", fontsize=5.5, fontweight="bold", color="#7D4A06", zorder=5)
    ax_c1.text(73.2, 24.4, "Grade C", ha="center", va="center", fontsize=4.35, color="#7D4A06", zorder=5)
    ax_c1.text(73.2, 14.2, "Hippo / nuclear\ngate (context)", ha="center", va="center",
               fontsize=4.5, style="italic", color=MUTED, linespacing=1.1, zorder=5)

    # Target effector boxes
    ax_c1.add_patch(FancyBboxPatch((84.4, 30.2), 14.2, 11.4, boxstyle="round,pad=0.2,rounding_size=2.4",
                                   facecolor="white", edgecolor=TEAL, lw=0.95, zorder=4))
    ax_c1.text(91.5, 37.4, "ACSL4", ha="center", va="center", fontsize=5.4, fontweight="bold", color=NAVY, zorder=6)
    ax_c1.text(91.5, 33.4, "TFRC (I, +)", ha="center", va="center", fontsize=4.55, color=TEAL, zorder=6)

    ax_c1.add_patch(FancyBboxPatch((84.4, 7.8), 14.2, 11.4, boxstyle="round,pad=0.2,rounding_size=2.4",
                                   facecolor="white", edgecolor=RUST, lw=0.95, zorder=4))
    ax_c1.text(91.5, 15.0, "SLC7A11", ha="center", va="center", fontsize=5.4, fontweight="bold", color=RUST, zorder=6)
    ax_c1.text(91.5, 11.0, "GPX4 (I, −)", ha="center", va="center", fontsize=4.55, color=RUST, zorder=6)

    # Connecting arrows + sign badges
    draw_arrow(ax_c1, 47.4, 26.5, 50.2, 26.5, color=TEAL, lw=1.25)
    ax_c1.add_patch(FancyArrowPatch((61.9, 26.5), (67.8, 26.5), arrowstyle="-[,widthB=2.2,lengthB=0.0",
                                    color=NAVY, lw=1.25, zorder=3))
    sign_badge(64.8, 31.8, "−1", NAVY)
    ax_c1.add_patch(FancyArrowPatch((78.0, 29.2), (84.1, 35.8), connectionstyle="arc3,rad=-0.16",
                                    arrowstyle="-|>", mutation_scale=8.5, color=TEAL, lw=1.25, zorder=3))
    sign_badge(80.5, 37.8, "+1", TEAL)
    ax_c1.add_patch(FancyArrowPatch((78.0, 23.6), (84.1, 13.6), connectionstyle="arc3,rad=0.16",
                                    arrowstyle="-|>", mutation_scale=8.5, color=RUST, lw=1.2, ls="--", zorder=3))
    sign_badge(80.5, 11.8, "+1", RUST)

    ax_c1.text(100.0, 35.9, "→ Ferro. (+)\n2/2 concordant\n(−1 = −1)", fontsize=4.75, fontweight="bold",
               color=SAGE, ha="left", va="center", linespacing=1.15)
    ax_c1.text(100.0, 13.5, "→ Ferro. (−)\n2/2 discordance\n(+1 ≠ −1)", fontsize=4.75, fontweight="bold",
               color=RUST, ha="left", va="center", linespacing=1.15)

    # Right summary proportions aligned flush to R_R = 176.0 mm
    ax_c2 = add_ax(fig, 139.0, 102.5, R_R - 139.0, 30.0)
    maj_pct = 100.0 * 24 / 44
    opp_pct = 100.0 * 20 / 44
    ax_c2.barh(1.0, maj_pct, height=0.52, color=TEAL, edgecolor="white", lw=0.45)
    ax_c2.barh(1.0, opp_pct, left=maj_pct, height=0.52, color=RUST, edgecolor="white", lw=0.45)
    ax_c2.text(maj_pct / 2, 1.0, "24 maj.\n(sup.)", ha="center", va="center", fontsize=4.9, color="white", fontweight="bold", linespacing=1.05)
    ax_c2.text(maj_pct + opp_pct / 2, 1.0, "20 opp.\n(pro.)", ha="center", va="center", fontsize=4.9, color="white", fontweight="bold", linespacing=1.05)

    ax_c2.barh(0.0, wet_dens_omit, height=0.52, color=AMBER, edgecolor="white", lw=0.45)
    ax_c2.barh(0.0, wet_dens_rep, left=wet_dens_omit, height=0.52, color=SLATE_LT, edgecolor="white", lw=0.45)
    ax_c2.text(wet_dens_omit / 2, 0.0, f"{wet_dens_omit:.1f}%\nomit", ha="center", va="center", fontsize=4.85, color=INK, fontweight="bold", linespacing=1.05)
    ax_c2.text(wet_dens_omit + wet_dens_rep / 2, 0.0, f"{wet_dens_rep:.1f}% rep.", ha="center", va="center", fontsize=5.0, color=INK, fontweight="bold")

    ax_c2.set_yticks([1.0, 0.0])
    ax_c2.set_yticklabels(["YAP1 labs\n(n = 44)", "Wet-lab density\n(n = 9,107)"], fontsize=5.15)
    ax_c2.set_xlim(0, 100)
    ax_c2.set_ylim(-0.55, 1.55)
    ax_c2.set_xticks([0, 50, 100])
    ax_c2.set_xlabel("Share (%)")

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        for ext in ("pdf", "png"):
            fig.savefig(OUT_DIR / f"Extended_Data_Figure4.{ext}", dpi=600, facecolor="white")
        gw = [str(w.message) for w in caught if "glyph" in str(w.message).lower() or "missing from" in str(w.message).lower()]
    plt.close(fig)
    print(f"Saved v15.2 Extended_Data_Figure4.{{pdf,png}} -> figures_v15/ ({W_MM:.0f}x{H_MM:.0f} mm, glyph_warnings={len(gw)})")
    if gw:
        print("GLYPH WARNINGS:", gw)


if __name__ == "__main__":
    main()
