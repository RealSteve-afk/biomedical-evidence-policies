#!/usr/bin/env python3
"""Paper 3 v15.6 Main Figure 2 (180 x 136 mm -> figures_v15/Figure2.{pdf,png}).

Nature Print-Production Swiss-Grid Master (6 panels a-f, ZERO panel subtitles, 0.00 mm rail alignment):
  - Vertical Swiss rails:
      * Left letters (a, d): x = 2.5 mm  |  Left spines (ax_a, ax_d1): x = 13.8 mm
      * Mid divider right edge (ax_am, ax_e): x = 102.5 mm
      * Right letters (b, c, f): x = 106.5 mm  |  Right-col left spines (ax_b, ax_c, ax_f): x = 119.5 mm
      * Outer right edge (ax_b_cb, ax_c, ax_f_num): x = 176.5 mm
  - Panels:
      * a: 483-node cross-laboratory ferroptosis evidence landscape + docked marginal opp_share histogram
      * b: White-gapped FerrDb v2 concordance matrix (n = 528)
      * c: Independent setting polarity shift panel (Tumour vs Non-tumour; small mol. Delta -51.9 pp)
      * d: Dual-column Observed vs Year-Expected dual-control (%) docked to O/E (95% CI, excl. + all-paper)
      * e: All 8 challenged Grade Q targets with first-year tags, lab splits & concise biological rebuttal reasons
      * f: Log-scale raincloud ridgelines + 2,034 real jittered doses & Brequinar IQR
"""
from __future__ import annotations

import json
import pathlib
import sys
import warnings

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))

from paper3_style import (  # noqa: E402
    AMBER, GRID, INK, MUTED, NAVY, PAPER3_HEAT_CMAP,
    PLUM, RUST, SAGE, SLATE, SLATE_LT, TEAL,
    apply_nature_rcparams,
)

DS = REPO / "data_summaries"
OUT_DIR = REPO / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

ATLAS = json.loads((DS / "atlas_data.json").read_text(encoding="utf-8"))
LS = json.loads((DS / "ledger_stats.json").read_text(encoding="utf-8"))
GQ = json.loads((DS / "grade_q_year_stratified.json").read_text(encoding="utf-8"))
DOSES = json.loads((DS / "compound_doses_2034.json").read_text(encoding="utf-8"))
MECH = json.loads((DS / "bio_mechanistic_audit_report.json").read_text(encoding="utf-8"))

apply_nature_rcparams()
W_MM = 180.0
FIG_H_MM = 136.0


def add_axes_mm(fig, x: float, y_top: float, w: float, h: float):
    return fig.add_axes([x / W_MM, 1.0 - (y_top + h) / FIG_H_MM, w / W_MM, h / FIG_H_MM])


def panel_letter(fig, x_mm: float, y_top_mm: float, letter: str) -> None:
    fig.text(x_mm / W_MM, 1.0 - y_top_mm / FIG_H_MM, letter,
             fontsize=8.6, fontweight="bold", color=INK, ha="left", va="top")


def kde_log10(vals: np.ndarray, grid: np.ndarray, bw: float = 0.22) -> np.ndarray:
    lv = np.log10(np.clip(vals, 1e-3, 1e5))
    diffs = (grid[:, None] - lv[None, :]) / bw
    dens = np.exp(-0.5 * diffs * diffs).mean(axis=1)
    mx = float(dens.max()) if dens.size else 1.0
    return dens / mx if mx > 0 else dens


def main() -> None:
    fig = plt.figure(figsize=(W_MM / 25.4, FIG_H_MM / 25.4), facecolor="white")

    # =========================================================================
    # ROW 1 (y=1.6..70.5 mm): PANEL a (Left, 483-Node Landscape + Dist.)
    #                       & PANEL b (Top-Right, FerrDb v2) + PANEL c (Mid-Right, Setting Shift)
    # =========================================================================
    panel_letter(fig, 2.5, 1.6, "a")
    ax_a = add_axes_mm(fig, 13.8, 6.8, 80.2, 57.5)
    ax_am = add_axes_mm(fig, 94.8, 6.8, 7.7, 57.5)

    nodes = [n for n in ATLAS["network"]["nodes"] if n["grade"] != "CORE"]
    rng = np.random.default_rng(202612)

    ax_a.axhspan(25.0, 54.5, color="#FDF6E9", alpha=0.85, zorder=0)
    ax_a.axvspan(5.0, 480.0, ymin=0.0, ymax=(25.0 + 3.2) / (54.5 + 3.2), color="#F3F7FB", alpha=0.75, zorder=0)
    ax_a.axhline(25.0, color=AMBER, ls="--", lw=0.85, zorder=2)
    ax_a.axvline(5.0, color=NAVY, ls=":", lw=0.8, zorder=2)
    ax_a.text(3.1, 52.8, "Grade C conflict zone (≥25% opposing)", ha="left", va="top",
              fontsize=4.8, fontweight="bold", color="#8F510D")
    ax_a.text(425.0, 52.8, "Defeasible lattice\nCore > I > II > III > C > Q\nC caps ≤ C · Q absorbs",
              ha="right", va="top", fontsize=4.4, color=MUTED, linespacing=1.18)
    ax_a.text(425.0, 23.4, "Grade Q hides inside\nlow-opposition Grade I zone", ha="right", va="top",
              fontsize=4.5, style="italic", color=NAVY, linespacing=1.1)

    for gr, col, mk, alp, zord in [
        ("III", "#9FB0C2", "o", 0.58, 3),
        ("II", TEAL, "o", 0.72, 4),
        ("C", AMBER, "o", 0.82, 5),
        ("I", NAVY, "o", 0.85, 6),
        ("Q", RUST, "D", 0.98, 8),
    ]:
        sub = [n for n in nodes if n["grade"] == gr]
        xs = np.array([max(float(n["groups"]), 3.0) for n in sub], dtype=float)
        ys = np.array([float(n["opp_share"]) for n in sub], dtype=float)
        ps = np.array([max(float(n.get("papers", n["groups"])), 3.0) for n in sub], dtype=float)
        yj = ys + np.where(ys == 0.0, rng.uniform(-0.8, 0.8, size=len(ys)), rng.uniform(-0.35, 0.35, size=len(ys)))
        xj = xs * np.exp(rng.uniform(-0.025, 0.025, size=len(xs)))
        sz = (19.0 if gr == "Q" else 7.0) + 2.9 * np.sqrt(ps)
        ax_a.scatter(xj, yj, s=sz, marker=mk, facecolor=col, edgecolor="white",
                     lw=0.45 if gr != "Q" else 0.75, alpha=alp, zorder=zord)

    node_by_id = {n["id"]: n for n in nodes}
    callouts = [
        ("GPX4", "GPX4", (355, 8.5), NAVY, "center"),
        ("NFE2L2", "NFE2L2", (205, 13.8), NAVY, "center"),
        ("SLC7A11", "SLC7A11", (175, -2.0), NAVY, "center"),
        ("ACSL4", "ACSL4", (150, 8.2), NAVY, "center"),
        ("NCOA4", "NCOA4", (116, 12.2), NAVY, "center"),
        ("AIFM2", "AIFM2", (66, -2.0), NAVY, "center"),
        ("sorafenib", "Sorafenib (Q)", (84, 15.8), RUST, "center"),
        ("TP53", "TP53 (Q)", (56, 17.5), RUST, "right"),
        ("ALOX15", "ALOX15 (Q)", (43, 9.6), RUST, "center"),
        ("DHODH", "DHODH (Q)", (16.5, 11.2), RUST, "right"),
        ("curcumin", "Curcumin*", (74, 34.0), "#8F510D", "left"),
        ("METTL3", "METTL3*", (62, 41.2), "#8F510D", "left"),
        ("LCN2", "LCN2", (60, 37.5), "#8F510D", "left"),
        ("metformin", "Metformin*", (58, 30.2), "#8F510D", "left"),
        ("YAP1", "YAP1", (36, 48.0), "#8F510D", "left"),
        ("HIF1A", "HIF1A", (15.5, 48.0), "#8F510D", "right"),
    ]
    for nid, txt, (tx, ty), col, ha in callouts:
        nd = node_by_id[nid]
        ax_a.annotate(txt, xy=(max(float(nd["groups"]), 3.0), float(nd["opp_share"])), xytext=(tx, ty),
                      ha=ha, va="center", fontsize=4.55, fontweight="bold" if col == RUST or nid in ("GPX4", "NFE2L2") else "normal",
                      color=col, bbox=dict(facecolor="white", alpha=0.80, edgecolor="none", pad=0.28),
                      arrowprops=dict(arrowstyle="-", color=col, lw=0.48, alpha=0.8, shrinkA=1, shrinkB=2.4),
                      zorder=10)

    ax_a.set_xscale("log")
    ax_a.set_xlim(2.7, 445)
    ax_a.set_ylim(-3.2, 54.5)
    ax_a.set_xticks([3, 5, 10, 30, 100, 300])
    ax_a.set_xticklabels(["3", "5", "10", "30", "100", "300"], fontsize=4.9)
    ax_a.set_yticks([0, 10, 20, 25, 30, 40, 50])
    ax_a.set_xlabel(r"Independent supporting laboratories (n, log; area $\propto \sqrt{\mathrm{papers}}$)", fontsize=5.5, labelpad=1.4)
    ax_a.set_ylabel("Opposing-laboratory share (%)", fontsize=5.6)
    ax_a.grid(True, color=GRID, lw=0.32, zorder=0)

    a_leg = [
        Line2D([0], [0], marker="o", color="none", mfc=NAVY, mec="white", ms=3.9, label="I (140)"),
        Line2D([0], [0], marker="o", color="none", mfc=TEAL, mec="white", ms=3.8, label="II (137)"),
        Line2D([0], [0], marker="o", color="none", mfc="#9FB0C2", mec="white", ms=3.6, label="III (53)"),
        Line2D([0], [0], marker="o", color="none", mfc=AMBER, mec="white", ms=3.8, label="C (145)"),
        Line2D([0], [0], marker="D", color="none", mfc=RUST, mec="white", ms=4.1, label="Q (8)"),
    ]
    ax_a.legend(handles=a_leg, loc="lower center", bbox_to_anchor=(0.50, 1.015), ncol=5, frameon=False,
                fontsize=4.7, handletextpad=0.14, columnspacing=0.65)

    bins_m = np.linspace(0, 52, 22)
    yc_m = 0.5 * (bins_m[:-1] + bins_m[1:])
    bw_m = bins_m[1] - bins_m[0]
    h_nonc, _ = np.histogram([float(n["opp_share"]) for n in nodes if n["grade"] != "C"], bins=bins_m)
    h_c, _ = np.histogram([float(n["opp_share"]) for n in nodes if n["grade"] == "C"], bins=bins_m)
    l_nonc, l_c = np.log1p(h_nonc), np.log1p(h_c)
    ax_am.axhline(25.0, color=AMBER, ls="--", lw=0.75, zorder=2)
    ax_am.barh(yc_m, l_nonc, height=bw_m * 0.82, color="#8DA5BD", edgecolor="white", lw=0.3, zorder=3)
    ax_am.barh(yc_m, l_c, left=l_nonc, height=bw_m * 0.82, color=AMBER, edgecolor="white", lw=0.3, zorder=3)
    ax_am.set_ylim(-3.2, 54.5)
    ax_am.set_xlim(0, float((l_nonc + l_c).max()) * 1.12)
    ax_am.set_xticks([]); ax_am.set_yticks([])
    for sp in ("top", "right", "bottom"):
        ax_am.spines[sp].set_visible(False)
    ax_am.spines["left"].set_color(SLATE_LT); ax_am.spines["left"].set_linewidth(0.45)
    ax_am.text(0.5, 1.015, "Dist.", ha="center", va="bottom", fontsize=4.4, color=MUTED, transform=ax_am.transAxes)

    # PANEL b (Top-Right): FerrDb v2 Concordance Heatmap (independent panel b!)
    panel_letter(fig, 106.5, 1.6, "b")
    fdb = LS["ferrdb"]
    f_grades = ["I", "II", "III", "C", "Q"]
    f_keys = [("agree", "Agree"), ("both", "Both"), ("opposite", "Opp."), ("marker only", "Mark."), ("absent", "Abs.")]
    totals_f = np.array([sum(fdb[g].values()) for g in f_grades], dtype=int)

    ax_b = add_axes_mm(fig, 119.5, 6.8, 53.5, 34.5)
    ax_b_cb = add_axes_mm(fig, 174.3, 6.8, 2.2, 34.5)
    mat_pct = np.zeros((5, 5), dtype=float)
    mat_cnt = np.zeros((5, 5), dtype=int)
    for i, g in enumerate(f_grades):
        for j, (k, _) in enumerate(f_keys):
            cv = int(fdb[g].get(k, 0))
            mat_cnt[i, j] = cv
            mat_pct[i, j] = 100.0 * cv / totals_f[i]
    im_b = ax_b.imshow(mat_pct, cmap=PAPER3_HEAT_CMAP, vmin=0, vmax=80, aspect="auto")
    for i in range(5):
        for j in range(5):
            pv, cv = mat_pct[i, j], mat_cnt[i, j]
            tc = "white" if pv >= 42 else (MUTED if cv == 0 else INK)
            ax_b.text(j, i, "0" if cv == 0 else f"{pv:.0f}%\n({cv})", ha="center", va="center",
                      fontsize=4.6, fontweight="bold" if (i == 4 and j == 0) else "normal", color=tc, linespacing=1.04)
    for xg in np.arange(-0.5, 5, 1):
        ax_b.axvline(xg, color="white", lw=1.35, zorder=4)
        ax_b.axhline(xg, color="white", lw=1.35, zorder=4)
    ax_b.axhline(3.5, color=SLATE, lw=0.85, ls="--", zorder=5)
    ax_b.add_patch(Rectangle((-0.44, 3.56), 0.88, 0.88, facecolor="none", edgecolor=RUST, lw=1.1, zorder=6))
    ax_b.set_xticks(range(5))
    ax_b.set_xticklabels([x[1] for x in f_keys], fontsize=4.75)
    ax_b.set_yticks(range(5))
    ax_b.set_yticklabels([f"Gr. {g} ({totals_f[i]})" for i, g in enumerate(f_grades)], fontsize=4.8)
    ax_b.tick_params(length=0)
    for sp in ("top", "right", "bottom", "left"):
        ax_b.spines[sp].set_visible(False)
    ax_b.text(0.5, 1.02, "FerrDb v2 status (n = 528)", ha="center", va="bottom",
              fontsize=4.75, fontweight="bold", color=MUTED, transform=ax_b.transAxes)
    cb_b = fig.colorbar(im_b, cax=ax_b_cb)
    cb_b.set_ticks([0, 40, 80])
    cb_b.ax.tick_params(labelsize=4.5, length=1.3, pad=0.8)
    cb_b.outline.set_linewidth(0.35)

    # PANEL c (Mid-Right): INDEPENDENT Setting Polarity Shift Panel!
    panel_letter(fig, 106.5, 45.8, "c")
    ax_c = add_axes_mm(fig, 119.5, 49.8, 57.0, 14.5)
    dd, gd = LS["drug_direction_by_setting"], LS["gene_direction_by_setting"]
    dt_p = 100.0 * dd["tumour|promotes_ferroptosis"] / (dd["tumour|promotes_ferroptosis"] + dd["tumour|suppresses_ferroptosis"])
    dn_p = 100.0 * dd["non-tumour|promotes_ferroptosis"] / (dd["non-tumour|promotes_ferroptosis"] + dd["non-tumour|suppresses_ferroptosis"])
    gt_p = 100.0 * gd["tumour|promotes_ferroptosis"] / (gd["tumour|promotes_ferroptosis"] + gd["tumour|suppresses_ferroptosis"])
    gn_p = 100.0 * gd["non-tumour|promotes_ferroptosis"] / (gd["non-tumour|promotes_ferroptosis"] + gd["non-tumour|suppresses_ferroptosis"])
    col_tum, col_non = PLUM, "#4A6FA5"
    yc_set = np.array([1.0, 0.0])
    ax_c.axvline(50.0, color=SLATE_LT, ls="--", lw=0.65, zorder=1)
    ax_c.barh(yc_set + 0.18, [dt_p, gt_p], height=0.31, color=col_tum, edgecolor="white", lw=0.45, label="Tumour", zorder=3)
    ax_c.barh(yc_set - 0.18, [dn_p, gn_p], height=0.31, color=col_non, edgecolor="white", lw=0.45, label="Non-tumour", zorder=3)
    ax_c.text(dt_p + 1.8, 1.18, f"{dt_p:.1f}%", va="center", ha="left", fontsize=4.6, fontweight="bold", color=col_tum)
    ax_c.text(dn_p + 1.8, 0.82, f"{dn_p:.1f}%  (Δ −51.9 pp)", va="center", ha="left", fontsize=4.55, fontweight="bold", color=col_non)
    ax_c.text(gt_p + 1.8, 0.18, f"{gt_p:.1f}%", va="center", ha="left", fontsize=4.55, color=col_tum)
    ax_c.text(gn_p + 1.8, -0.18, f"{gn_p:.1f}%", va="center", ha="left", fontsize=4.55, color=col_non)
    ax_c.set_yticks(yc_set)
    ax_c.set_yticklabels(["Small mol.", "Genetic"], fontsize=4.8)
    ax_c.set_xlim(0, 108)
    ax_c.set_ylim(-0.48, 1.55)
    ax_c.set_xticks([0, 25, 50, 75, 100])
    ax_c.set_xlabel("Promoting ferroptosis (%)", fontsize=5.4, labelpad=1.2)
    ax_c.legend(loc="lower center", bbox_to_anchor=(0.48, 1.02), ncol=2, frameon=False,
                fontsize=4.65, handlelength=0.85, columnspacing=0.8)

    # =========================================================================
    # ROW 2 (y=73.5..133.0 mm): PANEL d (Rich 2-Col Obs% vs Exp% + O/E),
    #                           PANEL e (Rich Annotated 8 Grade Q Targets),
    #                           PANEL f (2,034-Dose Raincloud Ridgeline)
    # =========================================================================
    panel_letter(fig, 2.5, 73.5, "d")
    ax_d1 = add_axes_mm(fig, 13.8, 79.5, 15.2, 46.5)  # Observed % bar vs Year-expected tick!
    ax_d2 = add_axes_mm(fig, 30.8, 79.5, 22.8, 46.5)  # Year-standardised O/E (exclusive + all-paper)!

    oe_map = GQ["age_standardised_O_over_E"]
    oe_rows = [
        ("I (780)", oe_map["I:exclusive"], oe_map["I:all"], NAVY),
        ("II (751)", oe_map["II:exclusive"], oe_map["II:all"], TEAL),
        ("III (713)", oe_map["III:exclusive"], oe_map["III:all"], SLATE),
        ("C (490)", oe_map["C:exclusive"], oe_map["C:all"], AMBER),
        ("Q (60)", oe_map["Q:exclusive"], oe_map["Q:all"], RUST),
    ][::-1]
    yd_oe = np.arange(len(oe_rows), dtype=float)

    # Left sub-axis d1: Observed dual-control (%) vs Year-Expected tick!
    for yi, (_lbl, rec, _rec_all, col) in enumerate(oe_rows):
        obs_p = 100.0 * rec["O"] / rec["n"]
        exp_p = 100.0 * rec["E"] / rec["n"]
        ax_d1.barh(yi, obs_p, height=0.52, color=col, alpha=0.85, edgecolor="white", lw=0.4, zorder=3)
        ax_d1.plot([exp_p, exp_p], [yi - 0.33, yi + 0.33], color=INK, lw=1.15, zorder=5)
        ax_d1.text(obs_p + 1.0, yi, f"{obs_p:.1f}%", va="center", ha="left", fontsize=4.35,
                   fontweight="bold" if yi == 0 else "normal", color=col if yi == 0 else INK)
    ax_d1.set_yticks(yd_oe)
    ax_d1.set_yticklabels([r[0] for r in oe_rows], fontsize=4.85)
    ax_d1.set_xlim(0, 34.5)
    ax_d1.set_ylim(-0.55, 4.72)
    ax_d1.set_xticks([0, 15, 30])
    ax_d1.set_xlabel("Obs. (%)", fontsize=5.3, labelpad=1.4)
    ax_d1.xaxis.grid(True, color=GRID, lw=0.35, zorder=0)
    ax_d1.text(0.5, 1.015, "Obs. vs exp. |", ha="center", va="bottom", fontsize=4.35, color=MUTED, transform=ax_d1.transAxes)

    # Right sub-axis d2: Exclusive (solid) & All-paper (open) O/E against Gr. I 95% CI reference band!
    i_lo, i_hi = oe_map["I:exclusive"]["ci95"]
    ax_d2.axvspan(i_lo, i_hi, color="#E9F0F7", alpha=0.88, zorder=0)
    ax_d2.axvline(1.0, color=SLATE, ls="--", lw=0.75, zorder=1)
    for yi, (lbl, rec, rec_all, col) in enumerate(oe_rows):
        est, lo, hi = rec["O/E"], rec["ci95"][0], rec["ci95"][1]
        est_a = rec_all["O/E"]
        ax_d2.plot([lo, hi], [yi, yi], color=col, lw=1.45, solid_capstyle="round", zorder=3)
        ax_d2.scatter([est], [yi], s=23, marker="D" if lbl.startswith("Q") else "o",
                      color=col, edgecolor="white", lw=0.45, zorder=4)
        # All-paper sensitivity marker (open circle) — shows Q:all = 2.09 even higher!
        ax_d2.scatter([est_a], [yi + 0.24], s=12, marker="o", facecolor="white", edgecolor=col, lw=0.85, zorder=5)
        ax_d2.text(hi + 0.08, yi, f"{est:.2f}", va="center", ha="left",
                   fontsize=4.65, fontweight="bold" if lbl.startswith("Q") else "normal", color=col)
    ax_d2.text(1.70, 4.46, "Gr. I CI", ha="center", va="bottom", fontsize=4.25, color=NAVY)
    ax_d2.text(3.01, 0.56, "Excl. Q vs other: p = 0.61\nAll Q vs other: p = 0.009", ha="right", va="center",
               fontsize=3.75, style="italic", color=MUTED, linespacing=1.08)
    ax_d2.set_yticks(yd_oe)
    ax_d2.set_yticklabels([])
    ax_d2.tick_params(axis="y", length=0)
    ax_d2.set_xlim(0.7, 3.05)
    ax_d2.set_ylim(-0.55, 4.72)
    ax_d2.set_xticks([1.0, 2.0, 3.0])
    ax_d2.set_xlabel("O/E (95% CI)", fontsize=5.3, labelpad=1.4)
    ax_d2.xaxis.grid(True, color=GRID, lw=0.35, zorder=0)
    d2_leg = [
        Line2D([0], [0], marker="o", color="none", mfc=NAVY, mec="white", ms=3.5, label="Excl."),
        Line2D([0], [0], marker="o", color="none", mfc="white", mec=NAVY, mew=0.85, ms=3.3, label="All"),
    ]
    ax_d2.legend(handles=d2_leg, loc="lower center", bbox_to_anchor=(0.50, 1.005), ncol=2, frameon=False,
                 fontsize=4.3, handletextpad=0.15, columnspacing=0.45)

    # PANEL e (Row 2 Middle): Rich Annotated Grade Q Targets (n = 8) — first-year + lab split + biological challenge!
    panel_letter(fig, 56.5, 73.5, "e")
    ax_e = add_axes_mm(fig, 71.2, 79.5, 31.3, 46.5)
    pharm_set = {"sorafenib", "DHODH"}
    q_all = [n for n in ATLAS["network"]["nodes"] if n["grade"] == "Q"]
    q_ord = sorted([n for n in q_all if n["id"] in pharm_set], key=lambda x: -x["groups"]) + \
            sorted([n for n in q_all if n["id"] not in pharm_set], key=lambda x: -x["groups"])
    ye_q = np.array([7.5, 6.5, 5.0, 4.0, 3.0, 2.0, 1.0, 0.0])

    q_reason = {
        "sorafenib": "System x_c⁻ rebuttal",
        "DHODH": "FSP1 off-target",
        "TP53": "Bidirectional",
        "ALOX15": "Model-scoped",
        "ALOX5": "Model-scoped",
        "PTGS2": "PD marker only",
        "ALOX12": "Model-scoped",
        "PEBP1": "15-LOX partner",
    }

    # Subtle group tint bands behind Attribution (top 2) & Context/role (bottom 6)
    ax_e.axhspan(5.98, 8.48, color="#FDF4F2", alpha=0.72, zorder=0)
    ax_e.axhline(5.88, color=SLATE_LT, lw=0.65, ls="--", zorder=1)
    for yi, n in zip(ye_q, q_ord):
        nid = n["id"]
        s, o = int(n["groups"]), int(n["groups_opp"])
        ax_e.barh(yi, s, height=0.54, color=NAVY, edgecolor="white", lw=0.45, zorder=3,
                  label="Support" if yi == 7.5 else None)
        if o > 0:
            ax_e.barh(yi, o, left=s, height=0.54, color=RUST, edgecolor="white", lw=0.45, zorder=3,
                      label="Oppose" if yi == 7.5 else None)
            ax_e.text(s + o + 2.2, yi, f"{s}/{o}", va="center", ha="left", fontsize=4.5, fontweight="bold", color=INK)
        else:
            ax_e.text(s + 2.2, yi, f"{s}  ·  {q_reason[nid]}", va="center", ha="left",
                      fontsize=4.25, color=RUST if nid == "DHODH" else MUTED)
    ax_e.text(126.0, 8.36, "Attribution (n = 2)", ha="right", va="top", fontsize=4.35, fontweight="bold", color=RUST)
    ax_e.text(126.0, 5.76, "Context / role (n = 6)", ha="right", va="top", fontsize=4.35, fontweight="bold", color="#7A4806")
    y_lbls_q = [f"{'Sorafenib' if n['id'].lower() == 'sorafenib' else n['id']} ('{str(n['y0'])[-2:]})" for n in q_ord]
    ax_e.set_yticks(ye_q)
    ax_e.set_yticklabels(y_lbls_q, fontsize=4.65)
    ax_e.set_xlim(0, 128)
    ax_e.set_ylim(-0.6, 8.55)
    ax_e.set_xticks([0, 50, 100])
    ax_e.set_xlabel("Independent labs (n)", fontsize=5.3, labelpad=1.4)
    ax_e.xaxis.grid(True, color=GRID, lw=0.35, zorder=0)
    ax_e.legend(loc="lower center", bbox_to_anchor=(0.45, 1.005), ncol=2, frameon=False,
                fontsize=4.35, handlelength=0.8, columnspacing=0.6)

    # PANEL f (Row 2 Right): 2,034-Dose Log-Scale Raincloud Ridgeline — locked x_letter=106.5, left=119.5, right=176.5!
    panel_letter(fig, 106.5, 73.5, "f")
    inds = ["Brequinar", "FIN56", "IKE", "RSL3", "ML210", "Erastin"]
    ceils = {"Brequinar": 10.0, "FIN56": 20.0, "IKE": 20.0, "RSL3": 10.0, "ML210": 20.0, "Erastin": 40.0}
    dmap = {k: np.array(DOSES[k], dtype=float) for k in inds}
    dcmp = MECH["deep_reads_dose_audit"]["by_compound"]

    ax_f = add_axes_mm(fig, 119.5, 79.5, 42.5, 46.5)
    ax_f_num = add_axes_mm(fig, 162.8, 79.5, 13.7, 46.5)
    yf = np.arange(len(inds))[::-1].astype(float)
    ax_f.set_xscale("log")
    grid_log = np.linspace(-2.1, 4.4, 240)
    grid_x = 10.0 ** grid_log
    rng_d = np.random.default_rng(77)

    ax_f.plot([50.0, 50.0], [4.62, 5.42], color=RUST, lw=0.95, ls=":", zorder=3)

    for idx, ind in enumerate(inds):
        yy = yf[idx]
        c_v = ceils[ind]
        vals = dmap[ind]
        ax_f.axhline(yy - 0.03, color="#E8EEF4", lw=0.55, zorder=0)

        if len(vals) >= 20:
            dens = kde_log10(vals, grid_log, bw=0.22)
            ok_m, hi_m = grid_x <= c_v, grid_x >= c_v
            ax_f.fill_between(grid_x[ok_m], yy, yy + 0.48 * dens[ok_m], color="#C8D8E8", alpha=0.82, zorder=2)
            ax_f.fill_between(grid_x[hi_m], yy, yy + 0.48 * dens[hi_m], color="#F2C88B", alpha=0.90, zorder=2)
            ax_f.plot(grid_x, yy + 0.48 * dens, color="#4E6A85", lw=0.55, zorder=3)
        else:
            q25, q50, q75 = np.percentile(vals, [25, 50, 75])
            ax_f.plot([float(vals.min()), float(vals.max())], [yy + 0.14, yy + 0.14], color=SLATE_LT, lw=1.0, zorder=2)
            ax_f.add_patch(Rectangle((q25, yy + 0.04), q75 - q25, 0.20, facecolor="#EBF0F5", edgecolor=SLATE, lw=0.55, zorder=3))
            ax_f.plot([q50, q50], [yy + 0.04, yy + 0.24], color=NAVY, lw=1.0, zorder=4)

        under = vals[vals < 0.01]
        ok = vals[(vals >= 0.01) & (vals <= c_v)]
        hi = vals[vals > c_v]
        if len(under) > 0:
            ax_f.scatter([0.0055], [yy - 0.15], s=11, marker="<", facecolor="white", edgecolor=SLATE, lw=0.75, zorder=5)
            ax_f.text(0.0115, yy + 0.30, f"×{len(under)}", ha="left", va="bottom", fontsize=4.35, color=MUTED)
        if len(ok) > 0:
            y_j = yy - 0.08 - rng_d.uniform(0.0, 0.19, size=len(ok))
            ax_f.scatter(ok, y_j, s=3.0 if len(ok) > 100 else 6.0, color=TEAL, alpha=0.30 if len(ok) > 100 else 0.68,
                         edgecolor="none", zorder=4)
        if ind == "Brequinar":
            hi_lo, hi_50 = hi[hi < 50.0], hi[hi >= 50.0]
            if len(hi_lo) > 0:
                ax_f.scatter(hi_lo, np.full(len(hi_lo), yy - 0.14), s=13, color=AMBER, edgecolor="white", lw=0.35, zorder=6)
            if len(hi_50) > 0:
                ax_f.scatter(hi_50, np.full(len(hi_50), yy - 0.14), s=15, marker="D", color=RUST, edgecolor="white", lw=0.4, zorder=7)
        elif len(hi) > 0:
            y_jh = yy - 0.08 - rng_d.uniform(0.0, 0.19, size=len(hi))
            ax_f.scatter(hi, y_jh, s=6.5, color=AMBER, alpha=0.88, edgecolor="#7A4806", lw=0.25, zorder=6)

        ax_f.plot([c_v, c_v], [yy - 0.30, yy + 0.46], color=NAVY, lw=1.25, zorder=8)

    ax_f.axvline(0.01, color=SLATE_LT, ls="--", lw=0.55, zorder=1)
    ax_f.set_yticks(yf)
    ax_f.set_yticklabels(inds, fontsize=4.95)
    ax_f.set_xlim(0.0038, 45000)
    ax_f.set_ylim(-0.55, 5.65)
    ax_f.set_xticks([0.01, 0.1, 1, 10, 100, 1000, 10000])
    ax_f.set_xticklabels(["0.01", "0.1", "1", "10", "100", "1k", "10k"], fontsize=4.65)
    ax_f.set_xlabel("Working concentration (µM, log)", fontsize=5.5, labelpad=1.4)
    f_leg = [
        Line2D([0], [0], marker="o", color="none", mfc=TEAL, mec="none", ms=3.7, label="≤ Ceiling"),
        Line2D([0], [0], marker="o", color="none", mfc=AMBER, mec="#7A4806", ms=3.7, label="> Ceiling"),
        Line2D([0], [0], marker="D", color="none", mfc=RUST, mec="white", ms=3.9, label="≥50 µM"),
        Line2D([0], [0], color=NAVY, lw=1.25, label="Ceiling"),
    ]
    ax_f.legend(handles=f_leg, loc="lower center", bbox_to_anchor=(0.56, 1.015), ncol=4, frameon=False,
                fontsize=4.4, handlelength=0.85, handletextpad=0.18, columnspacing=0.45)

    ax_f_num.set_xlim(0, 1)
    ax_f_num.set_ylim(-0.55, 5.65)
    ax_f_num.axis("off")
    ax_f_num.text(1.0, 5.62, "Flagged", ha="right", va="bottom", fontsize=4.65, fontweight="bold", color=MUTED, clip_on=False)
    for idx, ind in enumerate(inds):
        yy = yf[idx]
        rec = dcmp[ind]
        fl_n = int(rec["n"]) - int(rec["within_window"])
        pct = float(rec["flagged_pct"])
        col = RUST if pct >= 40 else INK
        ax_f_num.text(1.0, yy, f"{pct:.1f}% ({fl_n}/{rec['n']:,})", ha="right", va="center",
                      fontsize=4.45, fontweight="bold" if pct >= 40 else "normal", color=col)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        for ext in ("pdf", "png"):
            fig.savefig(OUT_DIR / f"Figure2.{ext}", dpi=600, facecolor="white")
        gw = [str(w.message) for w in caught if "glyph" in str(w.message).lower() or "missing from" in str(w.message).lower()]
    plt.close(fig)
    print(f"Saved v15.6 Figure2.{{pdf,png}} (180 x {FIG_H_MM:.0f} mm; glyph_warnings={len(gw)})")


if __name__ == "__main__":
    main()
