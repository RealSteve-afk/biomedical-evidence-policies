#!/usr/bin/env python3
"""Paper 3 v15.3 Extended Data Figure 1 -> figures_v15/Extended_Data_Figure1.{pdf,png}.

Nature print-production 180 mm edition (ZERO bar charts; 6 distinct non-repetitive visual forms; strict Swiss grid):
  - Panel a: Smooth 100% stacked-area field-maturation trajectories (Cuproptosis 2022-2026* | Disulfidptosis 2023-2026*).
  - Panel b: Shaded-CI nested enrichment ribbon slopegraph (All originals -> Mech./appl. wet-lab; 95% Wilson CIs & fold gain).
  - Panel c: Log-log cross-cohort parity bubble scatter of all 7 RCD lexical-distractor classes (Ferroptosis 35,124 vs C+D 4,578)
             around the 7.67x corpus-size parity line (reveals GPX4 vs BCS/TTM domain-specific deviations!).
  - Panel d: All three RCD domains Regex vs quote-grounded LLM 2x2 concordance matrices (F 94.9%, C 96.7%, D 97.3%).
  - Panel e: Converged ferroptosis annual dual-control OR forest across 5 specifications.
  - Panel f: Early (2017-20) vs Late (2024-26) within-stratum parity scatter across 3 journal tiers & 4 paper types
             with y = x diagonal & vertical erosion drops (Kitagawa 80.0% within-stratum).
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
    AMBER, GRID, INK, MUTED, NAVY, PAPER3_HEAT_CMAP,
    RUST, RUST_LT, RUST_MID, SAGE, SLATE, SLATE_LT,
    TEAL, TEAL_LT, TEAL_MID,
)

OUT_DIR = REPO / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR = REPO / "data_summaries"

B1 = json.loads((DATA_DIR / "batch1_cd_summary_v2.json").read_text(encoding="utf-8"))
B2 = json.loads((DATA_DIR / "batch2_f_summary_v2.json").read_text(encoding="utf-8"))
SENS = json.loads((DATA_DIR / "paper3_sensitivity_audits.json").read_text(encoding="utf-8"))
RC = json.loads((DATA_DIR / "rigor_cliff_stratified.json").read_text(encoding="utf-8"))

W_MM = 180.0
H_MM = 152.0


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

    # Swiss grid rails
    L_X, L_R = 14.0, 92.0
    R_X, R_R = 112.0, 176.0

    # =========================================================================
    # ROW 0 (y=3..46 mm): PANEL a (Smooth 100% Area Streams — ZERO BARS!) & PANEL b (Shaded-CI Ribbon Slopegraph)
    # =========================================================================
    panel_lbl(fig, 2.5, 2.5, "a")
    ax_a1 = add_ax(fig, L_X, 12.0, 41.0, 30.0)
    ax_a2 = add_ax(fig, 58.5, 12.0, L_R - 58.5, 30.0)

    seg_specs = [
        ("bioinfo_only_pct", "Bioinfo only", RUST),
        ("bioinfo_min_wet_pct", "Bioinfo + min. wet", AMBER),
        ("mechanistic_wet_pct", "Mech. wet-lab", NAVY),
        ("_other", "Applied / other", "#CBDCE8"),
    ]
    for ax_sub, dm, ttl, yrs in [
        (ax_a1, "C", "Cuproptosis (n = 1,447)", ["2022", "2023", "2024", "2025", "2026"]),
        (ax_a2, "D", "Disulfidptosis (n = 476)", ["2023", "2024", "2025", "2026"]),
    ]:
        yb = B1["domains"][dm]["yearly_breakdown"]
        xs = np.arange(len(yrs), dtype=float)
        bots = np.zeros(len(yrs))
        for sk, sl, sc in seg_specs:
            if sk == "_other":
                vals = np.array([
                    max(0.0, 100.0 - yb[y]["bioinfo_only_pct"] - yb[y]["bioinfo_min_wet_pct"] - yb[y]["mechanistic_wet_pct"])
                    for y in yrs
                ])
            else:
                vals = np.array([yb[y][sk] for y in yrs])
            tops = bots + vals
            ax_sub.fill_between(xs, bots, tops, color=sc, alpha=0.92, edgecolor="white", lw=0.65,
                                label=sl if dm == "C" else None, zorder=3)
            # Annotate start & end percentages cleanly inside prominent ribbons
            for xi_idx in (0, len(yrs) - 1):
                v = vals[xi_idx]
                if v >= 15.0:
                    tc = "white" if sc in (RUST, NAVY) else INK
                    ha = "left" if xi_idx == 0 else "right"
                    dx = 0.08 if xi_idx == 0 else -0.08
                    ax_sub.text(xs[xi_idx] + dx, bots[xi_idx] + v / 2.0, f"{v:.0f}%",
                                ha=ha, va="center", fontsize=4.9, fontweight="bold", color=tc, zorder=5)
            bots = tops
        for xi, y in zip(xs, yrs):
            ax_sub.axvline(xi, color="white", lw=0.4, alpha=0.45, zorder=4)
            ha_n = "left" if xi == 0 else ("right" if xi == len(yrs) - 1 else "center")
            ax_sub.text(xi, 102.5, f"{yb[y]['n_orig']}", ha=ha_n, va="bottom", fontsize=4.85, color=MUTED)
        ax_sub.set_xticks(xs)
        ax_sub.set_xticklabels([f"'{y[2:]}*" if y == "2026" else f"'{y[2:]}" for y in yrs], fontsize=5.45, fontweight="bold")
        ax_sub.set_xlim(0.0, len(yrs) - 1.0)
        ax_sub.set_ylim(0, 113)
        ax_sub.set_yticks([0, 25, 50, 75, 100])
        if dm == "C":
            ax_sub.set_ylabel("Share of records (%)")
        else:
            ax_sub.set_yticklabels([])
        ax_sub.set_title(ttl, fontsize=5.65, fontweight="bold", color=NAVY, pad=2.5)
    ax_a1.legend(loc="lower center", bbox_to_anchor=(0.98, 1.11), ncol=4, frameon=False,
                 fontsize=5.0, handlelength=0.85, columnspacing=0.65)

    panel_lbl(fig, 97.5, 2.5, "b")
    ax_b = add_ax(fig, R_X, 12.0, R_R - R_X, 30.0)
    c_o, c_w = B1["domains"]["C"]["orig_metrics_pct"], B1["domains"]["C"]["mechanistic_applied_wet_metrics_pct"]
    d_o, d_w = B1["domains"]["D"]["orig_metrics_pct"], B1["domains"]["D"]["mechanistic_applied_wet_metrics_pct"]

    slope_items = [
        ("Disulf. linked tested", d_o["dual_tested_linked_pct"], d_o["dual_tested_linked_ci95"],
         d_w["dual_tested_linked_pct"], d_w["dual_tested_linked_ci95"], RUST, "-", "o", -0.02, 0.02),
        ("Disulf. supportive", d_o["dual_supportive_linked_pct"], d_o["dual_supportive_linked_ci95"],
         d_w["dual_supportive_linked_pct"], d_w["dual_supportive_linked_ci95"], RUST_MID, "--", "s", 0.02, -0.02),
        ("Cupro. linked tested", c_o["dual_tested_linked_pct"], c_o["dual_tested_linked_ci95"],
         c_w["dual_tested_linked_pct"], c_w["dual_tested_linked_ci95"], TEAL, "-", "o", -0.02, 0.02),
        ("Cupro. supportive", c_o["dual_supportive_linked_pct"], c_o["dual_supportive_linked_ci95"],
         c_w["dual_supportive_linked_pct"], c_w["dual_supportive_linked_ci95"], TEAL_MID, "--", "s", 0.02, -0.02),
    ]
    for lbl, v0, ci0, v1, ci1, col, ls, mk, dx0, dx1 in slope_items:
        x0, x1 = 0.0 + dx0, 1.0 + dx1
        if ls == "-":
            ax_b.fill_between([x0, x1], [ci0[0], ci1[0]], [ci0[1], ci1[1]], color=col, alpha=0.11, zorder=1)
        ax_b.plot([x0, x1], [v0, v1], color=col, lw=1.55, ls=ls, zorder=3)
        ax_b.plot([x0, x0], ci0, color=col, lw=1.0, alpha=0.85, zorder=2)
        ax_b.plot([x1, x1], ci1, color=col, lw=1.0, alpha=0.85, zorder=2)
        ax_b.scatter([x0, x1], [v0, v1], s=23, marker=mk, color=col, edgecolor="white", lw=0.45, label=lbl, zorder=4)

    ax_b.text(-0.07, d_o["dual_tested_linked_pct"] + 2.2, f"D {d_o['dual_tested_linked_pct']:.1f}%",
              ha="right", va="bottom", fontsize=5.05, fontweight="bold", color=RUST)
    ax_b.text(-0.07, c_o["dual_tested_linked_pct"] - 1.5, f"C {c_o['dual_tested_linked_pct']:.1f}%",
              ha="right", va="top", fontsize=5.05, fontweight="bold", color=TEAL)
    ax_b.text(1.07, d_w["dual_tested_linked_pct"], "51.6% (×6.3)", ha="left", va="center",
              fontsize=5.05, fontweight="bold", color=RUST)
    ax_b.text(1.07, d_w["dual_supportive_linked_pct"], "40.3% (×6.0)", ha="left", va="center",
              fontsize=4.95, color=RUST_MID)
    ax_b.text(1.07, c_w["dual_tested_linked_pct"] + 1.1, "20.4% (×3.0)", ha="left", va="center",
              fontsize=5.05, fontweight="bold", color=TEAL)
    ax_b.text(1.07, c_w["dual_supportive_linked_pct"] - 1.3, "15.7% (×3.0)", ha="left", va="center",
              fontsize=4.95, color=TEAL_MID)

    ax_b.set_xticks([0.0, 1.0])
    ax_b.set_xticklabels(["All originals\n(C 1,447 · D 476)", "Mech./appl. wet-lab\n(C 470 · D 62)"],
                         fontsize=5.25, fontweight="bold")
    ax_b.set_xlim(-0.35, 1.52)
    ax_b.set_ylim(0, 68)
    ax_b.set_yticks([0, 20, 40, 60])
    ax_b.set_ylabel("Dual-control rate (%, 95% CI)")
    ax_b.yaxis.grid(True, color=GRID, lw=0.4, zorder=0)
    ax_b.legend(loc="upper left", frameon=False, fontsize=4.85, handlelength=1.35, labelspacing=0.2)

    # =========================================================================
    # ROW 1 (y=50..97 mm): PANEL c (Log-Log Cross-Cohort Distractor Parity Scatter!) & PANEL d (3 RCD 2x2 Matrices)
    # =========================================================================
    panel_lbl(fig, 2.5, 50.0, "c")
    ax_c = add_ax(fig, L_X, 54.5, L_R - L_X, 34.5)
    db_cd = B1["distractor_sink_grounded_breakdown"]
    db_f = B2["distractor_sink_grounded_breakdown"]
    d_pts = [
        ("Endog. selenoprotein\n(GPX4)", "selenoprotein_or_gpx4_mention", NAVY, "o", (4, -18), "right"),
        ("SDS-PAGE gel\n(stiffness)", "polyacrylamide_sds_page_gel", RUST, "o", (-10, 15), "right"),
        ("Time 'sec'\n(Se)", "sec_time_unit_seconds", AMBER, "D", (10, 2), "left"),
        ("Other polysemy", "other_polysemy", SLATE, "o", (-10, 5), "right"),
        ("WB/lysis DTT, 2-ME", "dtt_or_2me_western_blot_or_lysis_buffer", TEAL, "o", (-8, 13), "right"),
        ("Non-chelator BCS/TTM", "bcs_or_ttm_non_chelator_acronym", SAGE, "o", (7, 8), "left"),
        ("Culture 2-ME", "dtt_or_2me_routine_culture_antioxidant", TEAL_MID, "o", (7, 2), "left"),
    ]
    assert sum(db_cd[k] for _, k, *_ in d_pts) == 4578
    assert sum(db_f[k] for _, k, *_ in d_pts) == 35124

    ax_c.set_xscale("log")
    ax_c.set_yscale("log")
    # 7.67x distractor-span-total ratio (Ferroptosis 35,124 / C+D 4,578 = 7.67; article ratio = 6.43x)
    xx_p = np.logspace(1.8, 4.4, 80)
    ratio = 35124.0 / 4578.0
    ax_c.plot(xx_p, xx_p / ratio, color=SLATE, ls="--", lw=0.85, zorder=1)
    ax_c.fill_between(xx_p, xx_p / (ratio * 2.0), xx_p / (ratio / 2.0), color="#F4F7FA", zorder=0)
    ax_c.text(115, 22, "7.7× distractor-span\nratio (±2× band)", fontsize=4.5, style="italic",
              color=SLATE, rotation=24, ha="left", va="bottom", linespacing=1.05)

    for lbl, key, col, mk, (dx, dy), ha in d_pts:
        vf, vcd = db_f[key], db_cd[key]
        sz = 30 if mk == "D" else (24 + 22 * np.log10(vf + vcd))
        z = 6 if mk == "D" else 5
        ax_c.scatter([vf], [vcd], s=sz, marker=mk, color=col, edgecolor="white", lw=0.65, zorder=z)
        ax_c.annotate(lbl, xy=(vf, vcd), xytext=(dx, dy), textcoords="offset points",
                      ha=ha, va="center", fontsize=4.6, fontweight="bold", color=col, linespacing=1.05,
                      arrowprops=dict(arrowstyle="-", color=col, lw=0.5, alpha=0.8), zorder=7)

    ax_c.set_xlim(90, 6.2e4)
    ax_c.set_ylim(5, 4.2e3)
    ax_c.set_xticks([1e2, 1e3, 1e4])
    ax_c.set_xticklabels([r"10$^2$", r"10$^3$", r"10$^4$"])
    ax_c.set_yticks([1e1, 1e2, 1e3])
    ax_c.set_yticklabels([r"10$^1$", r"10$^2$", r"10$^3$"])
    ax_c.xaxis.set_minor_formatter(plt.NullFormatter())
    ax_c.yaxis.set_minor_formatter(plt.NullFormatter())
    ax_c.set_xlabel("Ferroptosis grounded spans (n = 35,124; log)")
    ax_c.set_ylabel("Cupro. + Disulf. spans (n = 4,578)")
    ax_c.grid(True, color=GRID, lw=0.35, zorder=0)

    panel_lbl(fig, 97.5, 50.0, "d")
    mat_w = 19.6
    gap_m = (R_R - R_X - 3 * mat_w) / 2.0
    cm_specs = [
        ("Ferro. (12,371)", B2["regex_vs_llm_dual_2x2"], 12371, R_X),
        ("Cupro. (1,445)", B1["domains"]["C"]["regex_vs_llm_dual_2x2"], 1445, R_X + mat_w + gap_m),
        ("Disulf. (476)", B1["domains"]["D"]["regex_vs_llm_dual_2x2"], 476, R_X + 2 * (mat_w + gap_m)),
    ]
    for idx_m, (ttl, cm, n_tot, x0) in enumerate(cm_specs):
        ax_m = add_ax(fig, x0, 61.0, mat_w, 24.5)
        mat = np.array([[cm["R+L+"], cm["R+L-"]], [cm["R-L+"], cm["R-L-"]]], dtype=float)
        agr = 100.0 * (cm["R+L+"] + cm["R-L-"]) / n_tot
        norm_mat = np.log1p(mat) / np.log1p(mat.max())
        ax_m.pcolormesh(np.arange(3) - 0.5, np.arange(3) - 0.5, norm_mat,
                        cmap=PAPER3_HEAT_CMAP, vmin=0.0, vmax=1.0)
        ax_m.invert_yaxis()
        for r_i in range(2):
            for c_i in range(2):
                v = int(mat[r_i, c_i])
                tc = "white" if norm_mat[r_i, c_i] > 0.54 else (RUST if r_i != c_i else INK)
                ax_m.text(c_i, r_i, f"{v:,}", ha="center", va="center", fontsize=5.35,
                          fontweight="bold" if (r_i == c_i or v >= 10) else "normal", color=tc)
        ax_m.axvline(0.5, color="white", lw=1.15)
        ax_m.axhline(0.5, color="white", lw=1.15)
        ax_m.set_xticks([0, 1])
        ax_m.set_xticklabels(["LLM+", "LLM−"], fontsize=5.25, fontweight="bold")
        ax_m.set_yticks([0, 1])
        ax_m.set_yticklabels(["Reg+", "Reg−"] if idx_m == 0 else [], fontsize=5.25, fontweight="bold")
        ax_m.tick_params(length=0)
        for sp in ("top", "right", "bottom", "left"):
            ax_m.spines[sp].set_visible(True)
            ax_m.spines[sp].set_color(GRID)
            ax_m.spines[sp].set_linewidth(0.6)
        ax_m.set_title(f"{ttl}\nAgree {agr:.1f}%", fontsize=5.2, fontweight="bold", color=NAVY, pad=3.0)

    # =========================================================================
    # ROW 2 (y=101..150 mm): PANEL e (5-Spec Logistic OR Forest) & PANEL f (Early vs Late Parity Scatter!)
    # =========================================================================
    panel_lbl(fig, 2.5, 100.5, "e")
    ax_e = add_ax(fig, 35.5, 105.0, L_R - 35.5, 36.0)
    flog = SENS["ferroptosis_logistic_convergence_sensitivity"]
    l1 = flog["excluding_singleton_n12263"]
    l2 = flog["excluding_singleton_and_2026_n9521"]
    or_rows = [
        ("Regex 2017–26\nexcl. sing. (12,263)", l1["adjusted_annual_or"], l1["ci95"][0], l1["ci95"][1], NAVY),
        ("Regex 2017–25\nexcl. '26 (9,521)", l2["adjusted_annual_or"], l2["ci95"][0], l2["ci95"][1], TEAL),
        ("Quote-grounded\nwet-lab (9,023)", 0.908, 0.880, 0.937, SAGE),
        ("Lean-strict\nwet-lab (9,023)", 0.910, 0.879, 0.942, RUST),
        ("Lean-strict wet-lab\nexcl. '26 (6,844)", 0.908, 0.871, 0.948, AMBER),
    ][::-1]
    ye = np.arange(len(or_rows), dtype=float)
    ax_e.set_xscale("log")
    ax_e.axvline(1.0, color=SLATE, ls="--", lw=0.8, zorder=1)
    for yi, (_lbl, est, lo, hi, col) in enumerate(or_rows):
        if yi % 2 == 0:
            ax_e.axhspan(yi - 0.45, yi + 0.45, color="#F7F9FB", zorder=0)
        ax_e.plot([lo, hi], [yi, yi], color=col, lw=1.8, solid_capstyle="round", zorder=3)
        ax_e.scatter([est], [yi], s=25, marker="D", color=col, edgecolor="white", lw=0.45, zorder=4)
        ax_e.text(1.006, yi, f"{est:.3f} ({lo:.3f}–{hi:.3f})", ha="left", va="center",
                  fontsize=4.85, fontweight="bold", color=col)
    ax_e.set_yticks(ye)
    ax_e.set_yticklabels([r[0] for r in or_rows], fontsize=5.05)
    ax_e.set_xlim(0.84, 1.14)
    ax_e.set_ylim(-0.55, len(or_rows) - 0.45)
    ax_e.set_xticks([0.85, 0.90, 0.95, 1.00])
    ax_e.set_xticklabels(["0.85", "0.90", "0.95", "1.00"])
    ax_e.xaxis.set_minor_locator(mpl.ticker.NullLocator())
    ax_e.set_xlabel("Adjusted annual dual-control OR (log, 95% CI)")
    ax_e.xaxis.grid(True, color=GRID, lw=0.4, zorder=0)

    # PANEL f (Bottom Right): Early (2017-20) vs Late (2024-26) Below-Diagonal Within-Stratum Erosion Scatter!
    panel_lbl(fig, 97.5, 100.5, "f")
    ax_f = add_ax(fig, R_X, 105.0, R_R - R_X, 36.0)
    jt = RC["within_stratum_trends"]["by_journal_tier"]
    pt = RC["within_stratum_trends"]["by_paper_type"]
    strat_pts = [
        ("Flagship CNS", jt["flagship_cns_metabolism"], NAVY, "s", (0, -13), "center"),
        ("High-imp. OA", jt["high_impact_oa_spec"], TEAL, "s", (-6, 11), "right"),
        ("Std. spec.", jt["standard_specialist"], TEAL_MID, "s", (-4, -14), "center"),
        ("Mech. orig.", pt["mechanistic_original"], RUST, "o", (7, 3), "left"),
        ("Organ/dis.", pt["organ_disease"], RUST_MID, "o", (7, -2), "left"),
        ("ncRNA/per.", pt["ncrna_peripheral"], AMBER, "o", (-6, 9), "right"),
        ("Bioinfo", pt["bioinfo_prediction"], SLATE, "o", (7, 2), "left"),
    ]
    diag = np.linspace(0, 62, 50)
    ax_f.fill_between(diag, 0, diag, color="#FDF6F4", alpha=0.72, zorder=0)
    ax_f.plot(diag, diag, color=SLATE, ls="--", lw=0.85, zorder=1)
    ax_f.text(13, 47, "No decline (y = x)", fontsize=4.65, style="italic", color=SLATE, rotation=32)
    ax_f.text(59.5, 3.0, "Kitagawa: 80.0%\nwithin-stratum\nerosion", ha="right", va="bottom",
              fontsize=4.75, fontweight="bold", color=RUST, linespacing=1.12)

    s_seen = set()
    for lbl, rec, col, mk, (dx, dy), ha in strat_pts:
        e0 = float(rec["early_2017_2020_dual_pct"])
        e1 = float(rec["late_2024_2026_dual_pct"])
        ntot = int(rec["n_total"])
        sz = 18 + 13 * np.log10(max(ntot, 10))
        grp = "Journal tier" if mk == "s" else "Paper type"
        ax_f.plot([e0, e0], [e1, e0], color=col, lw=0.75, ls=":", alpha=0.7, zorder=2)
        ax_f.scatter([e0], [e1], s=sz, marker=mk, color=col, edgecolor="white", lw=0.55,
                     label=grp if grp not in s_seen else None, zorder=5)
        s_seen.add(grp)
        ax_f.annotate(lbl, xy=(e0, e1), xytext=(dx, dy), textcoords="offset points",
                      ha=ha, va="center", fontsize=4.65, fontweight="bold", color=col,
                      arrowprops=dict(arrowstyle="-", color=col, lw=0.45, alpha=0.75), zorder=6)

    ax_f.set_xlim(-1.5, 62)
    ax_f.set_ylim(-3.5, 56)
    ax_f.set_xticks([0, 20, 40, 60])
    ax_f.set_yticks([0, 20, 40])
    ax_f.set_xlabel("Early 2017–2020 dual-control (%)")
    ax_f.set_ylabel("Late 2024–2026 (%)")
    ax_f.grid(True, color=GRID, lw=0.35, zorder=0)
    ax_f.legend(loc="upper left", frameon=False, fontsize=4.8, handletextpad=0.2)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        for ext in ("pdf", "png"):
            fig.savefig(OUT_DIR / f"Extended_Data_Figure1.{ext}", dpi=600, facecolor="white")
        gw = [str(w.message) for w in caught if "glyph" in str(w.message).lower() or "missing from" in str(w.message).lower()]
    plt.close(fig)
    print(f"Saved v15.3 Extended_Data_Figure1.{{pdf,png}} -> figures_v15/ ({W_MM:.0f}x{H_MM:.0f} mm, glyph_warnings={len(gw)})")
    if gw:
        print("GLYPH WARNINGS:", gw)


if __name__ == "__main__":
    main()
