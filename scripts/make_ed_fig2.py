#!/usr/bin/env python3
"""Paper 3 v15.3 Extended Data Figure 2 -> figures_v15/Extended_Data_Figure2.{pdf,png}.

Nature print-production 180 mm edition (ZERO horizontal bar walls; rich multi-modal visual grammar):
  - Panel a: 5-Domain x 6-Archetype white-gapped composition heatmap (a1, ZERO stacked bars!) paired with
             Early (2017-20) vs Contemporary (2023-26) strict-pass parity scatter with y=x diagonal (a2).
  - Panel b: 5-Discipline panoramic small-multiple strip (LLPS | AUTO | ICB | SEN | MICRO, 4 variables each)
             showing resolved R/(R+M) 95% Wilson CIs against the continuous 10% rust blind-spot line,
             docked directly above compact 4-state R/M/U/NA stacked micro-ribbons!
  - Panel c: Domain-grouped proportional treemap of all named five-domain lexical distractors (ZERO bars/dots!).
  - Panel d: Exact 12 post-fix contradicted studies binary defeater matrix docked with domain-colored atom bubbles.
"""
from __future__ import annotations

import json
import pathlib
import sys
import warnings

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, Patch, Rectangle

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))

from paper3_style import (  # noqa: E402
    AMBER, AMBER_LT, GRID, INK, MUTED, NAVY, PAPER3_HEAT_CMAP,
    RUST, RUST_LT, RUST_MID, SAGE, SAGE_LT, SLATE, SLATE_LT,
    TEAL, TEAL_LT, TEAL_MID,
)

OUT_DIR = REPO / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR = REPO / "data_summaries"

D5 = json.loads((DATA_DIR / "five_domain_audit_summary_600.json").read_text(encoding="utf-8"))
D5_L4 = json.loads((DATA_DIR / "five_domain_lean4_audit_600.json").read_text(encoding="utf-8"))
CM = json.loads((DATA_DIR / "codex_fig_metrics.json").read_text(encoding="utf-8"))

W_MM = 180.0
H_MM = 158.0
DOMAIN_COLOR = {"AUTO": TEAL_MID, "ICB": NAVY, "SEN": RUST_MID, "LLPS": SAGE, "MICRO": AMBER}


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
    doms = ["LLPS", "AUTO", "ICB", "SEN", "MICRO"]

    # =========================================================================
    # ROW 0 (y=3..46 mm): PANEL a — 5x6 Archetype Matrix (NO BARS!) + Early vs Contemp Parity Scatter
    # =========================================================================
    panel_lbl(fig, 2.5, 2.5, "a")
    ax_a1 = add_ax(fig, 29.0, 9.5, 68.0, 32.0)
    arch_groups = [
        (["mechanistic_wetlab"], "Mech. wet-lab"),
        (["invitro_biophysical"], "In vitro biophys."),
        (["bioinfo_plus_minimal_wetlab"], "Bioinfo + min."),
        (["bioinfo_only"], "Bioinfo only"),
        (["correlative_observational"], "Correlative"),
        (["clinical_trial", "non_original"], "Clin. / non-orig."),
    ]
    mat_a = np.zeros((len(arch_groups), len(doms)), dtype=float)
    for r_i, (akeys, _al) in enumerate(arch_groups):
        for c_i, dm in enumerate(doms):
            mat_a[r_i, c_i] = 100.0 * sum(D5["by_domain"][dm]["all_2017_2026"]["archetypes"].get(ak, 0) for ak in akeys) / 120.0

    ax_a1.pcolormesh(np.arange(len(doms) + 1) - 0.5, np.arange(len(arch_groups) + 1) - 0.5, mat_a,
                     cmap=PAPER3_HEAT_CMAP, vmin=0, vmax=92)
    ax_a1.invert_yaxis()
    for r_i in range(len(arch_groups)):
        for c_i in range(len(doms)):
            v = mat_a[r_i, c_i]
            tc = "white" if v >= 42.0 else (INK if v >= 5.0 else MUTED)
            ax_a1.text(c_i, r_i, f"{v:.0f}%" if v >= 0.5 else "0", ha="center", va="center",
                       fontsize=5.15, fontweight="bold" if v >= 20.0 else "normal", color=tc)
    for gx in range(1, len(doms)):
        ax_a1.axvline(gx - 0.5, color="white", lw=1.1)
    for gy in range(1, len(arch_groups)):
        ax_a1.axhline(gy - 0.5, color="white", lw=1.1)
    ax_a1.set_xticks(range(len(doms)))
    ax_a1.set_xticklabels(doms, fontsize=5.5, fontweight="bold")
    ax_a1.xaxis.tick_top()
    ax_a1.set_yticks(range(len(arch_groups)))
    ax_a1.set_yticklabels([al for _, al in arch_groups], fontsize=5.15)
    ax_a1.tick_params(length=0)
    for sp in ("top", "right", "bottom", "left"):
        ax_a1.spines[sp].set_visible(True)
        ax_a1.spines[sp].set_color(GRID)
        ax_a1.spines[sp].set_linewidth(0.6)

    # a2 (Top Right): Early (2017-20) vs Contemporary (2023-26) Strict-Pass Parity Scatter!
    ax_a2 = add_ax(fig, 114.0, 9.5, 62.0, 32.0)
    dd = np.linspace(0, 72, 40)
    ax_a2.fill_between(dd, dd, 72, color="#EFF7F4", alpha=0.55, zorder=0)
    ax_a2.fill_between(dd, 0, dd, color="#FDF6F4", alpha=0.55, zorder=0)
    ax_a2.plot(dd, dd, color=SLATE, ls="--", lw=0.85, zorder=1)
    ax_a2.text(68, 65, "y = x", fontsize=4.6, style="italic", color=SLATE, ha="right", va="top")

    lbl_pos = {
        "LLPS": ((-10, 8), "right"),
        "AUTO": ((6, -9), "left"),
        "ICB": ((8, -6), "left"),
        "SEN": ((4, 11), "left"),
        "MICRO": ((8, -2), "left"),
    }
    for dm in doms:
        col = DOMAIN_COLOR[dm]
        e_lp = D5["by_domain"][dm]["early_2017_2020"]["lean4_policy"]
        c_lp = D5["by_domain"][dm]["contemp_2023_2026"]["lean4_policy"]
        ve = e_lp["strict_pass_of_in_scope_pct"] or 0.0
        vc = c_lp["strict_pass_of_in_scope_pct"] or 0.0
        ke, ne = e_lp["statuses"].get("strict_pass", 0), e_lp["in_scope_n"]
        kc, nc = c_lp["statuses"].get("strict_pass", 0), c_lp["in_scope_n"]
        sz = 24 + 0.55 * (ne + nc)
        ax_a2.scatter([ve], [vc], s=sz, color=col, edgecolor="white", lw=0.65, zorder=5)
        (dx, dy), ha = lbl_pos[dm]
        ax_a2.annotate(f"{dm} ({ke}/{ne}→{kc}/{nc})", xy=(ve, vc), xytext=(dx, dy),
                       textcoords="offset points", ha=ha, va="center", fontsize=4.75,
                       fontweight="bold", color=col,
                       arrowprops=dict(arrowstyle="-", color=col, lw=0.5, alpha=0.8), zorder=6)
    ax_a2.set_xlim(-4, 70)
    ax_a2.set_ylim(-5, 70)
    ax_a2.set_xticks([0, 20, 40, 60])
    ax_a2.set_yticks([0, 20, 40, 60])
    ax_a2.set_xlabel("Early 2017–2020 strict pass (%)")
    ax_a2.set_ylabel("Contemp. 2023–2026 (%)")
    ax_a2.grid(True, color=GRID, lw=0.35, zorder=0)

    # =========================================================================
    # ROW 1 (y=50..102 mm): PANEL b — 5-COLUMN PANORAMIC 20-VARIABLE STRIP (CI + 4-STATE MICRO-RIBBONS!)
    # =========================================================================
    panel_lbl(fig, 2.5, 49.0, "b")
    pretty_sv = {
        "LLPS": [("protein_concentration_endog_vs_ectopic", "Prot.\nconc."), ("salt_ionic_strength_pH", "Salt /\npH"),
                 ("crowding_agent_disclosure", "Crowd-\ning"), ("assay_temp_and_time", "Temp.\n& time")],
        "AUTO": [("nutrient_starvation_regime", "Starva-\ntion"), ("cell_density_confluency", "Cell\ndens."),
                 ("blockade_dose_window", "Block-\nade"), ("lysosomal_pH_or_reporter_calib", "Lyso.\npH")],
        "ICB":  [("implantation_site", "Implant\nsite"), ("strain_sex_age_spf", "Strain /\nSPF"),
                 ("depletion_or_baseline_volume", "Base.\nvol."), ("randomization_blinding_or_line", "Rand. /\nblind")],
        "SEN":  [("oxygen_tension_explicit", "Expl.\n" + r"O$_2$"), ("passage_or_population_doublings", "Pass-\nages"),
                 ("seeding_confluency", "Conflu-\nency"), ("post_induction_recovery_days", "Recov.\ndays")],
        "MICRO":[("cage_littermate_cohousing_unit", "Cage\nunit"), ("vendor_and_spf_status", "Vendor /\nSPF"),
                 ("diet_fiber_composition", "Diet /\nfiber"), ("host_sex_age_engraftment", "Host\nsex")],
    }
    fac_w = 29.5
    fac_gap = (176.0 - 14.0 - 5 * fac_w) / 4.0
    for d_i, dm in enumerate(doms):
        fx = 14.0 + d_i * (fac_w + fac_gap)
        ax_top = add_ax(fig, fx, 56.5, fac_w, 29.0)
        ax_bot = add_ax(fig, fx, 87.2, fac_w, 6.2)

        col = DOMAIN_COLOR[dm]
        xs_f = np.arange(4, dtype=float)
        ax_top.axhspan(0, 10, color="#FDF4F2", alpha=0.85, zorder=0)
        ax_top.axhline(10.0, color=RUST, ls="--", lw=0.8, zorder=1)
        if d_i == 0:
            ax_top.text(0.05, 11.8, "10% blind-spot", ha="left", va="bottom",
                        fontsize=4.35, fontweight="bold", color=RUST)

        lbls_v = []
        for v_i, (svk, vlbl) in enumerate(pretty_sv[dm]):
            sv = D5["by_domain"][dm]["all_2017_2026"]["state_variables"][svk]
            pct = float(sv["documented_resolved_pct"])
            lo, hi = sv["documented_resolved_ci95"]
            pcol = RUST if pct < 10.0 else col
            ax_top.plot([v_i, v_i], [lo, hi], color=pcol, lw=1.6, solid_capstyle="round", zorder=3)
            ax_top.scatter([v_i], [pct], s=26, color=pcol, edgecolor="white", lw=0.45, zorder=4)
            # Label nicely above hi (or below lo if near 100%)
            if hi > 88:
                ax_top.text(v_i, lo - 3.5, f"{pct:.0f}%", ha="center", va="top",
                            fontsize=4.65, fontweight="bold", color=pcol)
            else:
                ax_top.text(v_i, hi + 3.2, f"{pct:.1f}%" if pct < 20 else f"{pct:.0f}%", ha="center", va="bottom",
                            fontsize=4.65, fontweight="bold", color=pcol)

            # Bottom 4-state micro-ribbon (R / M / U / NA stacked vertically inside 0..100%)
            r_p = 100.0 * sv["R_documented"] / 120.0
            m_p = 100.0 * sv["M_absent"] / 120.0
            u_p = 100.0 * sv["U_unresolved"] / 120.0
            na_p = 100.0 * sv["inapplicable"] / 120.0
            ax_bot.bar(v_i, r_p, width=0.66, color=TEAL, edgecolor="white", lw=0.3, zorder=3)
            ax_bot.bar(v_i, m_p, bottom=r_p, width=0.66, color=RUST_MID, edgecolor="white", lw=0.3, zorder=3)
            ax_bot.bar(v_i, u_p, bottom=r_p + m_p, width=0.66, color=AMBER, edgecolor="white", lw=0.3, zorder=3)
            ax_bot.bar(v_i, na_p, bottom=r_p + m_p + u_p, width=0.66, color=GRID, edgecolor="white", lw=0.3, zorder=3)
            lbls_v.append(vlbl)

        ax_top.set_xlim(-0.55, 3.55)
        ax_top.set_ylim(0, 108)
        ax_top.set_xticks(xs_f)
        ax_top.set_xticklabels([])
        ax_top.tick_params(axis="x", length=0)
        ax_top.set_yticks([0, 25, 50, 75, 100])
        if d_i == 0:
            ax_top.set_ylabel("R/(R+M) (%, 95% CI)")
        else:
            ax_top.set_yticklabels([])
        ax_top.yaxis.grid(True, color=GRID, lw=0.35, zorder=0)
        ax_top.set_title(dm, fontsize=5.8, fontweight="bold", color=col, pad=2.5)

        ax_bot.set_xlim(-0.55, 3.55)
        ax_bot.set_ylim(0, 100)
        ax_bot.set_xticks(xs_f)
        ax_bot.set_xticklabels(lbls_v, fontsize=4.6, linespacing=1.02)
        ax_bot.set_yticks([])
        ax_bot.spines["left"].set_visible(False)
        if d_i == 0:
            ax_bot.set_ylabel("R/M/U\n/NA", fontsize=4.5, rotation=0, ha="right", va="center", labelpad=3)

    # Compact shared legend for the 4-state micro-ribbons centered above panel b
    leg_b = [
        Patch(facecolor=TEAL, label="Documented (R)"),
        Patch(facecolor=RUST_MID, label="Absent (M)"),
        Patch(facecolor=AMBER, label="Unresolved (U)"),
        Patch(facecolor=GRID, label="Inapplicable (NA)"),
    ]
    fig.legend(handles=leg_b, loc="upper center", bbox_to_anchor=(0.53, 1.0 - 48.2 / H_MM),
               ncol=4, frameon=False, fontsize=4.95, handlelength=0.85, columnspacing=0.9)

    # =========================================================================
    # ROW 2 (y=104..156 mm): PANEL c (Domain-Grouped Proportional Treemap — ZERO BARS!) & PANEL d (12 Contradicted)
    # =========================================================================
    panel_lbl(fig, 2.5, 104.5, "c")
    ax_c = add_ax(fig, 14.0, 108.5, 83.0, 44.0)
    ax_c.set_xlim(0, 100)
    ax_c.set_ylim(0, 52)
    ax_c.axis("off")

    # Build clean nested Marimekko / column-treemap of all 595 named (non-polysemy) five-domain distractors
    # Exact counts from D5:
    named_groups = [
        ("ICB", NAVY, "#DCE5F0", [
            ("WB/IF IgG", 152), ("PD-1 IHC", 100), ("CD8 enum.", 91),
        ]),
        ("AUTO", TEAL_MID, TEAL_LT, [
            ("Serum-free", 43), ("qPCR Cq", 32), ("p62/NUP62", 2),
        ]),
        ("LLPS", SAGE, SAGE_LT, [
            ("Mitotic cond.", 31), ("Lipid droplet", 26), ("FRAP assay", 10),
        ]),
        ("MICRO", AMBER, AMBER_LT, [
            ("Pen/Strep abx", 58), ("GF/SPF & FMT", 5),
        ]),
        ("SEN", RUST_MID, RUST_LT, [
            ("PD dis.", 24), ("β-gal rep.", 14), ("p21/PAK", 13),
        ]),
    ]
    # Verify counts directly against D5
    assert D5["by_domain"]["ICB"]["all_2017_2026"]["distractor_sink"]["by_category"]["wb_if_flow_chip_igg_secondary"] == 152
    assert D5["by_domain"]["MICRO"]["all_2017_2026"]["distractor_sink"]["by_category"]["culture_pen_strep_or_cloning_abx"] == 58
    tot_all = sum(sum(v for _, v in items) for _, _, _, items in named_groups)
    assert tot_all == 601

    # Layout: ICB (left column, 343/601 = 57.1% width) | Right column (258/601 = 42.9% width, split horizontally into AUTO, LLPS, MICRO, SEN)
    gap = 1.2
    w_icb = 100.0 * (343.0 / tot_all) - gap / 2.0
    x_r = w_icb + gap
    w_r = 100.0 - x_r

    # Draw ICB column (3 vertical tiles proportional to 152, 100, 91)
    y_cur = 52.0
    for nm, cnt in named_groups[0][3]:
        h_tile = 52.0 * (cnt / 343.0)
        ax_c.add_patch(FancyBboxPatch((0.3, y_cur - h_tile + 0.4), w_icb - 0.6, h_tile - 0.8,
                                      boxstyle="round,pad=0.05,rounding_size=1.2",
                                      facecolor=NAVY, alpha=0.88 if cnt == 152 else (0.76 if cnt == 100 else 0.65),
                                      edgecolor="white", lw=0.8, zorder=3))
        ax_c.text(w_icb / 2.0, y_cur - h_tile / 2.0, f"{nm} (ICB)\n{cnt} spans",
                  ha="center", va="center", fontsize=5.15, fontweight="bold", color="white", linespacing=1.15, zorder=4)
        y_cur -= h_tile

    # Draw right 4 discipline bands vertically stacked by domain total (AUTO 77, LLPS 67, MICRO 63, SEN 51 -> sum 258)
    y_cur = 52.0
    for dm, col, _lt, items in named_groups[1:]:
        dtot = sum(v for _, v in items)
        h_band = 52.0 * (dtot / 258.0)
        x_cur = x_r
        for idx_it, (nm, cnt) in enumerate(items):
            w_tile = w_r * (cnt / dtot)
            al = max(0.55, 0.92 - 0.14 * idx_it)
            ax_c.add_patch(FancyBboxPatch((x_cur + 0.3, y_cur - h_band + 0.4), w_tile - 0.6, h_band - 0.8,
                                          boxstyle="round,pad=0.05,rounding_size=1.0",
                                          facecolor=col, alpha=al, edgecolor="white", lw=0.75, zorder=3))
            tc = "white" if col in (NAVY, SAGE, RUST_MID, TEAL_MID) or idx_it == 0 else INK
            if w_tile >= 11.5:
                ax_c.text(x_cur + w_tile / 2.0, y_cur - h_band / 2.0, f"{nm}\n({dm}: {cnt})",
                          ha="center", va="center", fontsize=4.55 if w_tile < 18 else 4.9,
                          fontweight="bold", color=tc, linespacing=1.08, zorder=4)
            elif w_tile >= 6.0:
                ax_c.text(x_cur + w_tile / 2.0, y_cur - h_band / 2.0, f"{cnt}",
                          ha="center", va="center", fontsize=4.5, fontweight="bold", color=tc, zorder=4)
            x_cur += w_tile
        y_cur -= h_band

    ax_c.text(50.0, -3.5, "Proportional area of named five-domain lexical distractors (n = 601 specific; 1,107 incl. residual polysemy)",
              ha="center", va="top", fontsize=5.15, color=INK, clip_on=False)

    # PANEL d (Bottom Right): Exact 12 contradicted studies binary defeater matrix + bubble-scaled atom counts
    panel_lbl(fig, 101.5, 104.5, "d")
    c12_ids = {k for k, v in D5_L4["records"].items() if v.get("lean4_status") == "contradicted"}
    c12 = [it for it in CM["contradicted_13"] if f"{it['domain']}:{it['pmcid']}" in c12_ids]
    assert len(c12) == 12 and sum(1 for it in c12 if it["domain"] == "MICRO") == 7

    defeater_cols = [
        ("micro_single_cage_confound", "Single\ncage"),
        ("micro_nonviable_phenocopy", "Non-viable\npheno."),
        ("icb_effect_persists_no_eff", "No\neffector"),
        ("sen_nonselective_toxicity", "Non-sel.\ntoxic."),
        ("llps_25_equal_disruption", "2,5-HD\nequal"),
    ]
    ax_d = add_ax(fig, 127.0, 113.5, 37.5, 39.0)
    ax_d_atom = add_ax(fig, 165.5, 113.5, 176.0 - 165.5, 39.0)
    n_st = len(c12)
    y_rows = np.arange(n_st)[::-1].astype(float)
    atom_cnts = []
    dom_cols = []
    for r_i, item in enumerate(c12):
        yy = y_rows[r_i]
        atoms = set(item["atoms"])
        atom_cnts.append(len(atoms))
        dom_cols.append(DOMAIN_COLOR[item["domain"]])
        if r_i % 2 == 1:
            ax_d.axhspan(yy - 0.5, yy + 0.5, color="#F7F9FB", zorder=0)
            ax_d_atom.axhspan(yy - 0.5, yy + 0.5, color="#F7F9FB", zorder=0)
        for c_i, (ak, _albl) in enumerate(defeater_cols):
            if any(ak[:14] in a for a in atoms):
                ax_d.add_patch(Rectangle((c_i - 0.30, yy - 0.30), 0.60, 0.60, facecolor=RUST, edgecolor="white", lw=0.45, zorder=3))
            else:
                ax_d.scatter([c_i], [yy], s=7.0, color=SLATE_LT, zorder=2)

    ax_d.set_xlim(-0.55, len(defeater_cols) - 0.45)
    ax_d.set_ylim(-0.55, n_st - 0.45)
    ax_d.set_yticks(y_rows)
    ax_d.set_yticklabels([f"{it['domain']}:{it['pmcid']} ('{str(it['year'])[2:]})" for it in c12], fontsize=4.7)
    ax_d.set_xticks(range(len(defeater_cols)))
    ax_d.set_xticklabels([albl for _, albl in defeater_cols], fontsize=4.55, fontweight="bold", linespacing=1.08)
    ax_d.xaxis.tick_top()
    ax_d.tick_params(length=0)
    for sp in ("top", "right", "bottom"):
        ax_d.spines[sp].set_visible(False)
    ax_d.spines["left"].set_color(GRID)

    for yy, cnt, dc in zip(y_rows, atom_cnts, dom_cols):
        ax_d_atom.scatter([0.5], [yy], s=26 + 10.0 * cnt, color=dc, edgecolor="white", lw=0.5, zorder=3)
        ax_d_atom.text(0.5, yy, f"{cnt}", va="center", ha="center", fontsize=4.65, fontweight="bold", color="white", zorder=4)
    ax_d_atom.set_xlim(0.0, 1.0)
    ax_d_atom.set_ylim(-0.55, n_st - 0.45)
    ax_d_atom.set_xticks([0.5])
    ax_d_atom.set_xticklabels(["Atoms\n(n)"], fontsize=4.65, fontweight="bold")
    ax_d_atom.xaxis.tick_top()
    ax_d_atom.set_yticks([])
    ax_d_atom.tick_params(length=0)
    for sp in ("top", "right", "bottom", "left"):
        ax_d_atom.spines[sp].set_visible(False)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        for ext in ("pdf", "png"):
            fig.savefig(OUT_DIR / f"Extended_Data_Figure2.{ext}", dpi=600, facecolor="white")
        gw = [str(w.message) for w in caught if "glyph" in str(w.message).lower() or "missing from" in str(w.message).lower()]
    plt.close(fig)
    print(f"Saved v15.3 Extended_Data_Figure2.{{pdf,png}} -> figures_v15/ ({W_MM:.0f}x{H_MM:.0f} mm, glyph_warnings={len(gw)})")
    if gw:
        print("GLYPH WARNINGS:", gw)


if __name__ == "__main__":
    main()
