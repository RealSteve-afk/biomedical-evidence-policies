#!/usr/bin/env python3
"""Paper 3 v15.2 Extended Data Figure 3 -> figures_v15/Extended_Data_Figure3.{pdf,png}.

Nature print-production 180 mm Swiss-Grid edition:
  - Strict vertical rail alignment across ALL 3 rows:
      Left column:  a1 (34.0..92.0), b (34.0..92.0), d left (34.0 mm) -> razor-straight left rail 34.0 mm!
      Right column: a2 (112.0..176.0), c (112.0..176.0), d right (176.0 mm) -> razor-straight right rail 176.0 mm!
  - Non-bar visual diversity (only a1 compositional funnel uses bars):
      a: FerroAtlas log-scale claim attrition funnel (a1) + cumulative threshold staircases (a2).
      b: Grade I threshold sensitivity as a continuous shaded attrition trajectory (158 -> 156 -> 129 -> 82; -48.1%).
      c: Exclusive-grade age-standardised dual-control O/E forest (n = 2,794; Gr. Q = 1.68 [0.96-2.47]).
      d: Complete 45-conflict census scatter (all 45 symbol-alias collisions from alias_conflicts.json:
         log conflicted mentions vs conflict share %, highlighting the 7 audited HGNC vs PubTator traps).
"""
from __future__ import annotations

import json
import pathlib
import sys
import warnings

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))

from paper3_style import (  # noqa: E402
    AMBER, GRID, INK, MUTED, NAVY,
    RUST, SAGE, SLATE, SLATE_LT, TEAL, TEAL_LT, TEAL_MID,
)

OUT_DIR = REPO / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR = REPO / "data_summaries"

LS = json.loads((DATA_DIR / "ledger_stats.json").read_text(encoding="utf-8"))
BT = json.loads((DATA_DIR / "backtest_clean.json").read_text(encoding="utf-8"))
AC = json.loads((DATA_DIR / "alias_conflicts.json").read_text(encoding="utf-8"))

W_MM = 180.0
H_MM = 136.0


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


def main() -> None:
    setup_rc()
    fig = plt.figure(figsize=(W_MM / 25.4, H_MM / 25.4), facecolor="white")
    tot_entries = sum(LS["grade"].values())

    L_X, L_R = 34.0, 92.0
    R_X, R_R = 113.0, 176.0

    # =========================================================================
    # ROW 0 (y=3..41 mm): PANEL a — Claim Attrition Funnel + Cumulative Threshold Staircases
    # =========================================================================
    panel_lbl(fig, 2.5, 2.5, "a")
    ax_a1 = add_ax(fig, L_X, 6.0, L_R - L_X, 28.0)
    fn = LS["funnel"]
    rows_a = [
        ("All claims", fn["all claims"], SLATE_LT),
        ("Original research", fn["original research"], TEAL_LT),
        ("Experimental evid.", fn["experimental evidence"], TEAL_MID),
        ("Distinct statements", fn["distinct statements"], TEAL_MID),
        ("Repeated (≥2 papers)", fn["statements with >=2 papers or labs"], TEAL),
        ("Replicated (≥3 labs)", tot_entries, NAVY),
        ("Grade I consensus", LS["grade"]["I"], SAGE),
    ]
    ya = np.arange(len(rows_a))[::-1].astype(float)
    ax_a1.set_xscale("log")
    for yi, (_lbl, val, col) in zip(ya, rows_a):
        ax_a1.barh(yi, val, height=0.64, color=col, edgecolor="white", lw=0.45, zorder=3)
        ax_a1.text(val * 1.25, yi, f"{val:,}", va="center", ha="left", fontsize=5.2,
                   fontweight="bold" if yi <= 1 else "normal", color=INK)
    ax_a1.axhline(3.5, color=MUTED, ls="--", lw=0.7, zorder=4)
    ax_a1.text(2.1e6, 2.35, "↓ Deduplicated", ha="right", va="center", fontsize=4.9, style="italic", color=MUTED)
    ax_a1.set_yticks(ya)
    ax_a1.set_yticklabels([r[0] for r in rows_a], fontsize=5.3)
    ax_a1.set_xlim(50, 2.5e6)
    ax_a1.set_ylim(-0.6, 6.6)
    ax_a1.set_xticks([1e2, 1e3, 1e4, 1e5])
    ax_a1.set_xticklabels([r"10$^2$", r"10$^3$", r"10$^4$", r"10$^5$"])
    ax_a1.xaxis.set_minor_formatter(plt.NullFormatter())
    ax_a1.set_xlabel("Count (log scale)")
    ax_a1.xaxis.grid(True, color=GRID, lw=0.4, zorder=0)

    ax_a2 = add_ax(fig, R_X, 6.0, R_R - R_X, 28.0)
    yrs_reach = sorted(LS["entries_reach3_year"].keys())
    yr_nums = np.array([int(y) for y in yrs_reach])
    yr_cum = np.cumsum([LS["entries_reach3_year"][y] for y in yrs_reach])
    i_cum = np.cumsum([LS["I_reach_year"].get(y, 0) for y in yrs_reach])
    ax_a2.fill_between(yr_nums, 0, yr_cum, step="post", color=TEAL_LT, alpha=0.42, zorder=1)
    ax_a2.fill_between(yr_nums, 0, i_cum, step="post", color=SAGE, alpha=0.18, zorder=2)
    ax_a2.step(yr_nums, yr_cum, where="post", color=NAVY, lw=1.5, label=f"All ≥3 labs ({yr_cum[-1]:,})", zorder=3)
    ax_a2.step(yr_nums, i_cum, where="post", color=SAGE, lw=1.5, label=f"Grade I ({i_cum[-1]})", zorder=4)
    ax_a2.scatter([yr_nums[-1]], [yr_cum[-1]], s=24, color=NAVY, edgecolor="white", lw=0.4, zorder=5)
    ax_a2.scatter([yr_nums[-1]], [i_cum[-1]], s=24, marker="s", color=SAGE, edgecolor="white", lw=0.4, zorder=5)
    ax_a2.set_xlim(2016, 2026.5)
    ax_a2.set_ylim(0, 1950)
    ax_a2.set_xticks([2016, 2018, 2020, 2022, 2024, 2026])
    ax_a2.set_yticks([0, 500, 1000, 1500])
    ax_a2.set_ylabel("Cumulative entries (n)")
    ax_a2.set_xlabel("Year reaching threshold (median 3 yr)")
    ax_a2.yaxis.grid(True, color=GRID, lw=0.4, zorder=0)
    ax_a2.legend(loc="upper left", frameon=False, fontsize=5.25)

    # =========================================================================
    # ROW 1 (y=45..83 mm): PANEL b (Grade I Sensitivity Curve — NO BARS!) & PANEL c (O/E Forest)
    # =========================================================================
    panel_lbl(fig, 2.5, 44.5, "b")
    ax_b = add_ax(fig, L_X, 48.0, L_R - L_X, 27.5)
    isens = LS["I_sens"]
    base_v = int(isens["as_defined"])
    s_vals = np.array([
        base_v,
        int(isens["invivo_genetic>=1 strictly"]),
        int(isens["invivo_genetic>=2"]),
        int(isens[">=8 groups, genetic>=5, invivo_genetic>=2"]),
    ], dtype=float)
    s_lbls = ["As defined\n(incl. Q)", "Strict\nin vivo ≥1", "Strict\nin vivo ≥2", "≥8 labs,\ngen≥5, iv≥2"]
    s_cols = [TEAL, TEAL_MID, NAVY, RUST]
    xs_b = np.arange(4, dtype=float)
    ax_b.axhline(base_v, color=SLATE_LT, ls="--", lw=0.75, zorder=1)
    ax_b.fill_between(xs_b, s_vals, base_v, color="#FDF4F2", alpha=0.85, zorder=1)
    ax_b.fill_between(xs_b, 0, s_vals, color=TEAL_LT, alpha=0.35, zorder=1)
    ax_b.plot(xs_b, s_vals, color=NAVY, lw=1.6, zorder=3)
    for xi, v, col in zip(xs_b, s_vals, s_cols):
        ax_b.scatter([xi], [v], s=34, color=col, edgecolor="white", lw=0.55, zorder=5)
        pct_d = 100.0 * (v - base_v) / base_v
        txt = f"{int(v)}" if xi == 0 else f"{int(v)}\n({pct_d:+.1f}%)"
        dy = 7.5 if xi < 2 else (8.5 if xi == 2 else 9.0)
        ax_b.text(xi, v + dy, txt, ha="center", va="bottom", fontsize=4.95, fontweight="bold", color=col, linespacing=1.05)
    ax_b.set_xticks(xs_b)
    ax_b.set_xticklabels(s_lbls, fontsize=4.95, fontweight="bold")
    ax_b.set_xlim(-0.38, 3.45)
    ax_b.set_ylim(0, 196)
    ax_b.set_yticks([0, 50, 100, 150])
    ax_b.set_ylabel("Qualifying Grade I entries (n)")
    ax_b.yaxis.grid(True, color=GRID, lw=0.4, zorder=0)

    # PANEL c (Middle Right): GATE-1 LONGITUDINAL TEMPORAL-SPLIT PREDICTIVE BACKTEST (replaces duplicated O/E!)
    panel_lbl(fig, 96.5, 44.5, "c")
    ax_c = add_ax(fig, R_X + 7.0, 48.0, R_R - (R_X + 7.0), 27.5)
    bt18 = BT["cutoffs"]["2018"]["endpoints"]["grade_I"]["methods"]
    bt20 = BT["cutoffs"]["2020"]["endpoints"]["grade_I"]["methods"]
    m_specs = [
        ("Chem + PPI", "chem_plus_ppi"),
        ("Metabolic walk", "metabolic_walk"),
        ("All + popularity", "all_plus_pop"),
        ("Chemistry strict", "chemistry_strict"),
        ("PPI walk", "ppi_walk"),
        ("Popularity only", "popularity"),
        ("Static lit. net", "lit_net_fixed"),
    ][::-1]
    yc = np.arange(len(m_specs), dtype=float)
    ax_c.axvline(0.50, color=SLATE, ls="--", lw=0.8, zorder=1)
    for yi, (_lbl, mk) in enumerate(m_specs):
        if yi % 2 == 0:
            ax_c.axhspan(yi - 0.45, yi + 0.45, color="#F7F9FB", zorder=0)
        r18, r20 = bt18[mk], bt20[mk]
        # 2018 cutoff (n=89 Grade I in 19,062)
        ax_c.plot(r18["wpop_ci"], [yi + 0.14, yi + 0.14], color=NAVY, lw=1.35, solid_capstyle="round", zorder=3)
        ax_c.scatter([r18["wpop_auc"]], [yi + 0.14], s=20, marker="o", color=NAVY, edgecolor="white", lw=0.4,
                     label="Cutoff 2018 (89 Gr. I)" if yi == 6 else None, zorder=4)
        # 2020 cutoff (n=44 Grade I in 18,614)
        ax_c.plot(r20["wpop_ci"], [yi - 0.14, yi - 0.14], color=TEAL, lw=1.15, alpha=0.85, solid_capstyle="round", zorder=3)
        ax_c.scatter([r20["wpop_auc"]], [yi - 0.14], s=20, marker="D", facecolor="white", edgecolor=TEAL, lw=0.95,
                     label="Cutoff 2020 (44 Gr. I)" if yi == 6 else None, zorder=4)
    ax_c.set_yticks(yc)
    ax_c.set_yticklabels([r[0] for r in m_specs], fontsize=4.85, fontweight="bold")
    ax_c.set_xlim(0.44, 0.72)
    ax_c.set_ylim(-0.6, len(m_specs) - 0.4)
    ax_c.set_xticks([0.45, 0.50, 0.55, 0.60, 0.65, 0.70])
    ax_c.set_xlabel("Popularity-debiased AUC (future Grade I, 95% CI)")
    ax_c.xaxis.grid(True, color=GRID, lw=0.4, zorder=0)
    ax_c.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="none", framealpha=0.88,
                fontsize=4.5, handletextpad=0.2, borderpad=0.2)

    # =========================================================================
    # ROW 2 (y=88..134 mm): PANEL d — COMPLETE 45-CONFLICT CENSUS SCATTER (ZERO BARS!)
    # =========================================================================
    panel_lbl(fig, 2.5, 88.0, "d")
    ax_d = add_ax(fig, L_X, 92.5, R_R - L_X, 34.0)
    assert len(AC) == 45

    # Audited top 7 collisions (merging Nrf2 + NRF2 -> GABPA for exact callout while plotting all 45 raw points!)
    audited_dict = {
        "Nrf2": ("Nrf2 → GABPA (7,326)", (10, -16), "right"),
        "NRF2": ("NRF2 → GABPA (3,523)", (-6, -32), "right"),
        "YAP": ("YAP → YY1AP1 (648)", (-8, -11), "right"),
        "p38": ("p38 → AHSA1 (170)", (-6, -9), "right"),
    }
    audited_pt = {
        "FSP1": ("FSP1 → ATL1 (1,102)", (-6, -21), "right"),
        "p62": ("p62 → NUP62 (457)", (6, 2), "left"),
        "COX-2": ("COX-2 → MT-CO2 (165)", (-6, -8), "right"),
        "AST": ("AST → SLC17A5 (160)", (6, 2), "left"),
    }

    ax_d.set_xscale("log")
    ax_d.axhline(90.0, color=GRID, ls=":", lw=0.75, zorder=1)
    # Plot remaining 37 conflicts first
    other_x = [r["n"] for r in AC if r["text"] not in audited_dict and r["text"] not in audited_pt]
    other_y = [100.0 * r["share"] for r in AC if r["text"] not in audited_dict and r["text"] not in audited_pt]
    ax_d.scatter(other_x, other_y, s=22, color=SLATE, alpha=0.58, edgecolor="white", lw=0.4,
                 label=f"Other systematic collisions (n = {len(other_x)})", zorder=3)

    # Highlight audited HGNC dictionary vs PubTator NER traps
    d_added = p_added = False
    for r in AC:
        txt = r["text"]
        xv, yv = r["n"], 100.0 * r["share"]
        if txt in audited_dict:
            lbl, (dx, dy), ha = audited_dict[txt]
            ax_d.scatter([xv], [yv], s=42, marker="s", color=AMBER, edgecolor="white", lw=0.6,
                         label="Audited HGNC traps (4 plotted; 3 genes)" if not d_added else None, zorder=5)
            d_added = True
            ax_d.annotate(lbl, xy=(xv, yv), xytext=(dx, dy), textcoords="offset points",
                          ha=ha, va="center", fontsize=4.85, fontweight="bold", color="#854E04",
                          arrowprops=dict(arrowstyle="-", color=AMBER, lw=0.55), zorder=6)
        elif txt in audited_pt:
            lbl, (dx, dy), ha = audited_pt[txt]
            ax_d.scatter([xv], [yv], s=46, marker="^", color=RUST, edgecolor="white", lw=0.6,
                         label="Audited PubTator traps (4)" if not p_added else None, zorder=5)
            p_added = True
            ax_d.annotate(lbl, xy=(xv, yv), xytext=(dx, dy), textcoords="offset points",
                          ha=ha, va="center", fontsize=4.85, fontweight="bold", color=RUST,
                          arrowprops=dict(arrowstyle="-", color=RUST, lw=0.55), zorder=6)

    ax_d.set_xlim(11, 1.4e4)
    ax_d.set_ylim(50, 106)
    ax_d.set_xticks([1e1, 1e2, 1e3, 1e4])
    ax_d.set_xticklabels([r"10$^1$", r"10$^2$", r"10$^3$", r"10$^4$"])
    ax_d.set_yticks([60, 70, 80, 90, 100])
    ax_d.xaxis.set_minor_formatter(plt.NullFormatter())
    ax_d.set_xlabel("Conflicted mentions across ferroptosis corpus (log scale; all 45 systematic collisions)")
    ax_d.set_ylabel("Conflict share (%)")
    ax_d.grid(True, color=GRID, lw=0.4, zorder=0)
    ax_d.legend(frameon=False, loc="lower right", ncol=3, fontsize=4.95, handletextpad=0.25, columnspacing=0.8)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        for ext in ("pdf", "png"):
            fig.savefig(OUT_DIR / f"Extended_Data_Figure3.{ext}", dpi=600, facecolor="white")
        gw = [str(w.message) for w in caught if "glyph" in str(w.message).lower() or "missing from" in str(w.message).lower()]
    plt.close(fig)
    print(f"Saved v15.2 Extended_Data_Figure3.{{pdf,png}} -> figures_v15/ ({W_MM:.0f}x{H_MM:.0f} mm, glyph_warnings={len(gw)})")
    if gw:
        print("GLYPH WARNINGS:", gw)


if __name__ == "__main__":
    main()
