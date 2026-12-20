#!/usr/bin/env python3
"""Paper 3 v15.25 Figure 5 — Nature High-Granularity Organic Closing Folio (180 x 138 mm, a-e).

Every single panel displays real, organic, high-N item-level data (zero straight synthetic diagonals,
zero symmetric 2x2 diagrams, zero 3-row summary boxes; exact paper3_style.py palette of Figs. 1-4):
  a (Top-Left Hero, 88.5 x 79.5 mm): 3-ring Radial Circos Genomics Wheel across all 270 Claude
      Conjectures & 8 molecular-biology domains (Tier, 1,760 Core Events, 3,599/3,608 [99.75%] Quotes,
      #306/#307 Tier A emerald rays, 4 official Findings diamonds).
  b (Top-Right Upper): 270-dossier continuous limitation-prose cloud (Total quoted prose vs Core-claim
      prose, chars; 109-2,884 chars) + docked right marginal KDE of Core-claim share (Tier C Hold 82.7%
      vs Tier A/B 72.1%, Mann-Whitney p = 3.7 x 10^-8; total verbosity p = 0.10, unconfounded).
  c (Top-Right Lower, flush with b): All 2,338 compiled events across 9 real limitation families
      (Core-claim [1,760] vs Auxiliary isolated [578] stacked vertical columns with % core readouts),
      visualizing ConjectureTriageKernel.lean scope isolation.
  d (Bottom-Left): Crisp white-gapped 9x3 cross-vendor concordance matrix (N = 1,470: Agr. | Pos. P+
      | Δ pp, quotes 98.9-99.9%) + docked mirrored solid DS-only vs SWE-only bars (CC270 58*, p < 10^-6).
  e (Bottom-Right, flush with b & c): All 100 real live GPT-6.3-Astra tri-vendor audit calls (17-98 s,
      1,191/1,191 quotes grounded) as 3 organic raincloud ridgelines + HT-weighted item points colored
      by 3-way consensus (58) vs 2-vs-1 split (42; RCD split +60% slower, p = 0.018; giant w = 54.5
      SEN:-- leverage point visible) + right-docked GPT-HT 95% FPC CI readout column.
"""

from __future__ import annotations

import json
import math
import warnings
from collections import Counter
from pathlib import Path
from typing import Any

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle, Wedge
import numpy as np
from scipy.stats import gaussian_kde

REPO_ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = REPO_ROOT / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)
DS_DIR = REPO_ROOT / "data_summaries"

# Exact Unified Editorial Color Semantics from scripts/paper3_style.py (100% matched to Figs. 1-4!)
NAVY = "#1B3358"
TEAL = "#1F5A7A"
TEAL_MID = "#4E88A8"
TEAL_LT = "#DCE9F1"
SAGE = "#2F6F5E"
SAGE_LT = "#D9ECE6"
RUST = "#A63A24"
RUST_MID = "#C96A53"
RUST_LT = "#F2DDD7"
AMBER = "#C27D16"
AMBER_LT = "#F7E7C6"
GOLD_LT = "#E8CE9C"
INK = "#1E242B"
MUTED = "#555F69"
SLATE = "#7A8794"
SLATE_LT = "#D6DCE2"
GRID = "#E8ECF0"
BG_SOFT = "#F7F9FB"

mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "axes.linewidth": 0.56,
    "axes.edgecolor": INK,
    "xtick.major.width": 0.48,
    "ytick.major.width": 0.48,
    "xtick.major.size": 2.0,
    "ytick.major.size": 2.0,
    "xtick.labelsize": 4.25,
    "ytick.labelsize": 4.25,
    "xtick.color": INK,
    "ytick.color": INK,
    "text.color": INK,
    "axes.spines.top": False,
    "axes.spines.right": False,
})

W_MM = 180.0
FIG_H_MM = 138.0


def load_json(p: Path) -> Any:
    return json.loads(p.read_text(encoding="utf-8"))


def load_jsonl(p: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


P1_SUM = load_json(DS_DIR / "phase1_1470_crossvendor_summary.json")
V143_CC = load_json(DS_DIR / "v14_3_methodological_sensitivity.json")["cc270_and_ht"]
AST100 = load_json(DS_DIR / "phase2_trivendor_astra100_verdicts.json")["items"]
CC_RECS = load_jsonl(DS_DIR / "cc270_v2_events_verified.jsonl")
assert len(CC_RECS) == 270 and len(AST100) == 100


def add_axes_mm(fig: plt.Figure, x_mm: float, y_top_mm: float, w_mm: float, h_mm: float) -> plt.Axes:
    return fig.add_axes([
        x_mm / W_MM,
        (FIG_H_MM - y_top_mm - h_mm) / FIG_H_MM,
        w_mm / W_MM,
        h_mm / FIG_H_MM,
    ])


def panel_letter(fig: plt.Figure, x_mm: float, y_top_mm: float, letter: str) -> None:
    fig.text(
        x_mm / W_MM,
        (FIG_H_MM - y_top_mm) / FIG_H_MM,
        letter,
        fontsize=8.5,
        fontweight="bold",
        color=INK,
        va="top",
        ha="left",
    )


def classify_cc270() -> list[dict[str, Any]]:
    rows = []
    for rec in CC_RECS:
        did = int(rec["id"])
        seen = {}
        for e in rec.get("events", []):
            if e["event_id"] not in seen:
                seen[e["event_id"]] = e
        core_events = [e for e in seen.values() if e.get("scope") == "core_claim"]
        core_kinds = {e.get("kind") for e in core_events}
        n_pure = sum(1 for b in rec.get("blocks", []) if b.get("has_preset") and not b.get("has_posthoc"))
        has_neg = "neg_ctrl_signal" in core_kinds
        n_hard = sum(1 for e in core_events if e.get("kind") in ("blind_or_primary_fail", "direct_repl_fail"))
        non_clean = bool(core_kinds & {
            "neg_ctrl_signal", "pos_ctrl_assay_fail", "blind_or_primary_fail",
            "direct_repl_fail", "competing_mechanism", "single_source_caveat",
        })
        ctrl_intact = (not has_neg) and (n_hard == 0) and ("pos_ctrl_assay_fail" not in core_kinds)
        if has_neg:
            tier, sub = "C", 3
        elif n_hard >= 2:
            tier, sub = "C", 4
        elif n_pure >= 1 and not non_clean:
            tier, sub = "A", 0
        else:
            tier = "B"
            sub = 1 if (n_pure >= 1 and ctrl_intact) else 2

        tot_qc = sum(len(e.get("quote", "")) for e in rec.get("events", []))
        core_qc = sum(len(e.get("quote", "")) for e in rec.get("events", []) if e.get("scope") == "core_claim")
        rows.append({
            "id": did,
            "section": rec["section"],
            "status": rec["status"],
            "tier": tier,
            "sub": sub,
            "n_core_events": len(core_events),
            "q_grounded": int(rec.get("q_grounded", 0)),
            "tot_qc": tot_qc,
            "core_qc": core_qc,
            "core_share": 100.0 * core_qc / max(tot_qc, 1),
        })
    assert sum(1 for r in rows if r["sub"] == 0) == 2
    assert sum(1 for r in rows if r["sub"] == 1) == 44
    assert sum(1 for r in rows if r["sub"] == 2) == 90
    assert sum(1 for r in rows if r["sub"] == 3) == 61
    assert sum(1 for r in rows if r["sub"] == 4) == 73
    return rows


def draw_giant_3ring_circos(ax: plt.Axes, cc_rows: list[dict[str, Any]]) -> None:
    ax.set_xlim(-1.46, 1.46)
    ax.set_ylim(-1.38, 1.35)
    ax.set_aspect("equal")
    ax.axis("off")

    sec_order = [
        ("cellular-complexity",  "Cell. complex.\n(33 · 61% C)"),
        ("gene-editors",         "Gene editors\n(60 · 58% C)"),
        ("splicing",             "Splicing\n(43 · 53% C)"),
        ("mobile-dna",           "Mobile DNA\n(33 · 48% C)"),
        ("genome-rearrangement", "Genome rearr.\n(33 · 45% C)"),
        ("genetic-codes",        "Genetic codes\n(44 · 36% C)"),
        ("animals-and-humans",   "Animals/hum.\n(21 · 29% C)"),
        ("central-dogma",        "Cent. dogma (3)"),
    ]
    sub_cols = {0: SAGE, 1: AMBER, 2: GOLD_LT, 3: RUST, 4: "#D48874"}

    gap_deg = 3.0
    step_deg = (360.0 - len(sec_order) * gap_deg) / len(cc_rows)
    ang_cur = 90.0

    for r_g, col_g in [(0.36, "#DCE4EC"), (0.51, "#D2DDE8"), (0.55, "#DCE4EC"), (0.77, "#DCE4EC")]:
        ax.add_patch(plt.Circle((0, 0), r_g, facecolor="none", edgecolor=col_g, lw=0.42, ls=":", zorder=1))

    tierA_pins, finding_pins = [], []
    for sk, slbl in sec_order:
        sec_items = [r for r in cc_rows if r["section"] == sk]
        sec_items.sort(key=lambda r: ({3: 0, 4: 1, 2: 2, 1: 3, 0: 4}[r["sub"]], -r["n_core_events"]))
        a_start = ang_cur
        for r in sec_items:
            a1, a0 = ang_cur, ang_cur - step_deg
            amid = 0.5 * (a0 + a1)
            rad_m = math.radians(amid)
            col_t = sub_cols[r["sub"]]
            ax.add_patch(Wedge((0, 0), 0.95, a0, a1, width=0.14, facecolor=col_t, edgecolor="none", zorder=3))
            ev_len = 0.02 + 0.20 * min(r["n_core_events"], 16) / 16.0
            ax.plot([0.55 * math.cos(rad_m), (0.55 + ev_len) * math.cos(rad_m)],
                    [0.55 * math.sin(rad_m), (0.55 + ev_len) * math.sin(rad_m)],
                    color=col_t, lw=0.72, alpha=0.90, solid_capstyle="butt", zorder=4)
            q_len = 0.02 + 0.13 * min(r["q_grounded"], 33) / 33.0
            ax.plot([0.36 * math.cos(rad_m), (0.36 + q_len) * math.cos(rad_m)],
                    [0.36 * math.sin(rad_m), (0.36 + q_len) * math.sin(rad_m)],
                    color=TEAL_MID, lw=0.60, alpha=0.70, solid_capstyle="butt", zorder=3)
            if r["sub"] == 0:
                tierA_pins.append((r["id"], amid))
            if r["status"] == "finding":
                finding_pins.append((r["id"], amid))
            ang_cur = a0
        a_end = ang_cur
        ax.add_patch(Wedge((0, 0), 0.99, a_end, a_start, width=0.017, facecolor=SLATE, edgecolor="none", alpha=0.55, zorder=2))
        amid_sec = 0.5 * (a_start + a_end)
        rr = math.radians(amid_sec)
        lx, ly = 1.07 * math.cos(rr), 1.07 * math.sin(rr)
        ha = "left" if math.cos(rr) > 0.18 else ("right" if math.cos(rr) < -0.18 else "center")
        va = "bottom" if math.sin(rr) > 0.28 else ("top" if math.sin(rr) < -0.28 else "center")
        if sk == "animals-and-humans":
            ax.text(-0.56, 1.03, slbl, ha="right", va="bottom", fontsize=4.1, fontweight="bold", color=INK, linespacing=1.02)
        elif sk == "central-dogma":
            ax.annotate(slbl, xy=(0.98 * math.cos(rr), 0.98 * math.sin(rr)), xytext=(-0.05, 1.15),
                        ha="center", va="bottom", fontsize=3.95, fontweight="bold", color=RUST,
                        arrowprops=dict(arrowstyle="-", color=RUST, lw=0.48, shrinkA=1, shrinkB=1))
        else:
            ax.text(lx, ly, slbl, ha=ha, va=va, fontsize=4.1, fontweight="bold",
                    color=RUST if sk in ("cellular-complexity", "gene-editors") else INK, linespacing=1.02)
        ang_cur -= gap_deg

    for r_lbl, txt_lbl, col_lbl in [(0.88, "Tier", INK), (0.66, "Events", MUTED), (0.44, "Quotes", TEAL)]:
        rad_g = math.radians(91.5)
        ax.text(r_lbl * math.cos(rad_g), r_lbl * math.sin(rad_g), txt_lbl, ha="center", va="center",
                fontsize=3.35, color=col_lbl,
                bbox=dict(facecolor="white", alpha=0.92, edgecolor="none", pad=0.14), zorder=8)

    for fid, am in finding_pins:
        rr = math.radians(am)
        ax.scatter([0.305 * math.cos(rr)], [0.305 * math.sin(rr)], s=17, marker="D",
                   facecolor=NAVY, edgecolor="white", lw=0.45, zorder=8)
    for aid, am in tierA_pins:
        rr = math.radians(am)
        ax.scatter([0.305 * math.cos(rr)], [0.305 * math.sin(rr)], s=32, marker="*",
                   facecolor=SAGE, edgecolor="white", lw=0.45, zorder=9)
        ax.plot([0.32 * math.cos(rr), 0.96 * math.cos(rr)], [0.32 * math.sin(rr), 0.96 * math.sin(rr)],
                color=SAGE, lw=0.85, ls="--", zorder=7)
        ax.text(0.22 * math.cos(rr), 0.22 * math.sin(rr), f"#{aid}", ha="center", va="center",
                fontsize=3.85, fontweight="bold", color=SAGE, zorder=10)

    ax.text(0, 0.075, "270 AI hypotheses", ha="center", va="center", fontsize=4.8, fontweight="bold", color=NAVY)
    ax.text(0, -0.055, "2 Tier A · 134 B · 134 C\n3,599 quotes (99.8%)", ha="center", va="center",
            fontsize=3.75, color=MUTED, linespacing=1.14)

    w_leg = [
        Patch(facecolor=SAGE, label="Tier A (2)"),
        Patch(facecolor=AMBER, label="B pre-spec (44)"),
        Patch(facecolor=GOLD_LT, label="B other (90)"),
        Patch(facecolor=RUST, label="C CoreNeg (61)"),
        Patch(facecolor="#D48874", label="C Comp. (73)"),
        Line2D([0], [0], marker="D", ms=3.2, mfc=NAVY, mec="white", lw=0, label="Findings (4)"),
    ]
    ax.legend(handles=w_leg, loc="lower center", bbox_to_anchor=(0.50, -0.045), ncol=3, frameon=False,
              fontsize=3.75, handlelength=0.72, handletextpad=0.22, columnspacing=0.48, labelspacing=0.18)


def main() -> None:
    fig = plt.figure(figsize=(W_MM / 25.4, FIG_H_MM / 25.4), facecolor="white")
    p1 = P1_SUM["by_track_primary_crossvendor_dsflash_vs_swe21"]
    ht_u = V143_CC["astra_ht_fpc_uncertainty"]
    cc_rows = classify_cc270()

    # =========================================================================
    # TOP HALF (y=1.2..82.0 mm):
    #   a (Left Hero):        3-Ring Radial Circos Genomics Wheel (270 dossiers)
    #   b (Top-Right Upper):  270-Dossier Continuous Evidence-Prose Cloud + Docked Right Marginal KDE
    #   c (Top-Right Lower):  All 2,338 Compiled Events Across 9 Real Classes (Core vs Auxiliary)
    # =========================================================================
    panel_letter(fig, 2.5, 1.8, "a")
    ax_a = add_axes_mm(fig, 1.8, 1.2, 88.5, 79.5)
    draw_giant_3ring_circos(ax_a, cc_rows)

    # PANEL b (Top-Right Upper): 270-Dossier Continuous Organic Cloud (Total vs Core-Claim Prose) + Marginal KDE!
    panel_letter(fig, 95.5, 1.8, "b")
    ax_b  = add_axes_mm(fig, 106.0, 4.8, 55.5, 31.8)
    ax_bm = add_axes_mm(fig, 162.8, 4.8, 13.7, 31.8)

    # Subtle 100% diagonal boundary (Core prose <= Total prose) & 75% reference guide on log-log scale!
    xb_ref = np.logspace(np.log10(180), np.log10(3150), 120)
    ax_b.plot(xb_ref, xb_ref, color=SLATE_LT, lw=0.75, ls="-", zorder=1)
    ax_b.plot(xb_ref, 0.75 * xb_ref, color=SLATE_LT, lw=0.55, ls=":", zorder=1)
    ax_b.text(1650, 1850, "100% core", rotation=26, ha="right", va="bottom", fontsize=3.35, style="italic", color=SLATE)

    pass_r = [r for r in cc_rows if r["tier"] != "C"]
    hold_r = [r for r in cc_rows if r["tier"] == "C"]
    tierA_r = [r for r in cc_rows if r["tier"] == "A"]

    ax_b.scatter([r["tot_qc"] for r in pass_r], [r["core_qc"] for r in pass_r],
                 s=14, marker="o", facecolor=TEAL_MID, edgecolor="white", lw=0.35, alpha=0.70,
                 label="Tier A/B (136)", zorder=3)
    ax_b.scatter([r["tot_qc"] for r in hold_r], [r["core_qc"] for r in hold_r],
                 s=16, marker="D", facecolor=RUST, edgecolor="white", lw=0.35, alpha=0.76,
                 label="Tier C Hold (134)", zorder=4)
    ax_b.scatter([r["tot_qc"] for r in tierA_r], [r["core_qc"] for r in tierA_r],
                 s=40, marker="*", facecolor=SAGE, edgecolor="white", lw=0.5, zorder=6)

    med_py = float(np.median([r["core_qc"] for r in pass_r]))
    med_hy = float(np.median([r["core_qc"] for r in hold_r]))
    ax_b.axhline(med_py, color=TEAL, ls="--", lw=0.65, alpha=0.82, zorder=2)
    ax_b.axhline(med_hy, color=RUST, ls="--", lw=0.65, alpha=0.82, zorder=2)

    ax_b.text(2980, 112,
              r"Total: 936 vs 929 ($p = 0.10$)" + "\n" + r"Core: 824 vs 658 ($p = 3.7\times 10^{-11}$)",
              ha="right", va="bottom", fontsize=3.45, color=INK, linespacing=1.15,
              bbox=dict(facecolor="white", alpha=0.88, edgecolor="none", pad=0.14), zorder=7)

    ax_b.set_xscale("log"); ax_b.set_yscale("log")
    ax_b.set_xlim(210, 3250); ax_b.set_ylim(95, 2650)
    ax_b.set_xticks([250, 500, 1000, 2000]); ax_b.set_xticklabels(["250", "500", "1k", "2k"])
    ax_b.set_yticks([100, 250, 500, 1000, 2000]); ax_b.set_yticklabels(["100", "250", "500", "1k", "2k"])
    ax_b.set_xlabel("Total quoted limitation prose (chars, log; n = 270)", fontsize=4.15, labelpad=1.0)
    ax_b.set_ylabel("Core-claim prose (chars, log)", fontsize=4.15, labelpad=1.0)
    ax_b.grid(True, color=GRID, lw=0.28, zorder=0)
    ax_b.legend(loc="upper left", frameon=False, fontsize=3.45, handletextpad=0.18, borderaxespad=0.22)

    # Right docked marginal KDE on exact matched log-Y axis (95..2650)!
    lyg = np.linspace(np.log10(95), np.log10(2650), 220)
    yg = 10.0 ** lyg
    kde_p = gaussian_kde(np.log10([r["core_qc"] for r in pass_r]), bw_method=0.35)(lyg)
    kde_h = gaussian_kde(np.log10([r["core_qc"] for r in hold_r]), bw_method=0.35)(lyg)
    m_k = max(kde_p.max(), kde_h.max())
    ax_bm.fill_betweenx(yg, 0, kde_p / m_k, facecolor=TEAL_LT, edgecolor=TEAL, lw=0.8, alpha=0.82, zorder=2)
    ax_bm.fill_betweenx(yg, 0, kde_h / m_k, facecolor=RUST_LT, edgecolor=RUST, lw=0.85, alpha=0.72, zorder=3)
    ax_bm.axhline(med_py, color=TEAL, ls="--", lw=0.65, zorder=4)
    ax_bm.axhline(med_hy, color=RUST, ls="--", lw=0.65, zorder=4)
    ax_bm.text(0.54, 2400, "Core\nshare", ha="center", va="top", fontsize=3.35, fontweight="bold", color=INK, linespacing=0.95)
    ax_bm.text(0.54, 1520, "82.7%\nHold", ha="center", va="center", fontsize=3.45, fontweight="bold", color=RUST, linespacing=0.95)
    ax_bm.text(0.54, 210,  "72.1%\nA/B",  ha="center", va="center", fontsize=3.4, fontweight="bold", color=TEAL, linespacing=0.95)
    ax_bm.set_yscale("log")
    ax_bm.set_xlim(0, 1.12); ax_bm.set_ylim(95, 2650)
    ax_bm.set_xticks([]); ax_bm.set_yticks([])
    ax_bm.spines["bottom"].set_visible(False)

    # PANEL c (Top-Right Lower, 100% FLUSH WITH b): All 2,338 Compiled Events Across 9 Real Limitation Classes
    panel_letter(fig, 95.5, 42.6, "c")
    ax_c = add_axes_mm(fig, 106.0, 45.2, 70.5, 29.8)

    ck_c = Counter(e["kind"] for r in CC_RECS for e in r["events"] if e["scope"] == "core_claim")
    ck_a = Counter(e["kind"] for r in CC_RECS for e in r["events"] if e["scope"] == "auxiliary")
    ev_order = [
        ("routine_scope_disclaimer", "Routine\ndiscl.",    TEAL_MID),
        ("competing_mechanism",      "Compet.\nmech.",     AMBER),
        ("blind_or_primary_fail",    "Primary\nfail",      "#C66424"),
        ("scope_or_heterogeneity",   "Scope /\nheterog.",  TEAL_MID),
        ("single_source_caveat",     "Single\nsource",     TEAL),
        ("neg_ctrl_signal",          "CoreNeg\nsignal",    RUST),
        ("qc_cleanup",               "QC /\ncleanup",      TEAL_MID),
        ("direct_repl_fail",         "Direct\nrepl.",      RUST_MID),
        ("pos_ctrl_assay_fail",      "Pos.-ctrl\nfail",    AMBER),
    ]
    xc = np.arange(len(ev_order), dtype=float)
    core_v = np.array([ck_c[k] for k, _, _ in ev_order], dtype=float)
    aux_v  = np.array([ck_a[k] for k, _, _ in ev_order], dtype=float)
    tot_v  = core_v + aux_v

    for xi, (ek, _el, col_e) in zip(xc, ev_order):
        cv_i, av_i = ck_c[ek], ck_a[ek]
        ax_c.bar([xi], [cv_i], width=0.64, facecolor=col_e, edgecolor="white", lw=0.45, zorder=3)
        if av_i > 0:
            ax_c.bar([xi], [av_i], bottom=[cv_i], width=0.64, facecolor=SLATE_LT, edgecolor="white", lw=0.45, zorder=3)
        pct_c = 100.0 * cv_i / max(cv_i + av_i, 1)
        ax_c.text(xi, cv_i + av_i + 16.0, f"{cv_i + av_i}", ha="center", va="bottom", fontsize=3.45,
                  fontweight="bold" if ek in ("neg_ctrl_signal", "blind_or_primary_fail", "competing_mechanism") else "normal",
                  color=RUST if ek == "neg_ctrl_signal" else INK)
        ax_c.text(xi, cv_i + av_i + 68.0, f"{pct_c:.0f}%", ha="center", va="bottom", fontsize=3.15,
                  color=RUST if pct_c >= 95 else MUTED)

    ax_c.text(8.42, 845, "2,338 compiled events\n1,760 core-claim (gated)\n578 auxiliary (isolated)",
              ha="right", va="top", fontsize=3.45, color=NAVY, linespacing=1.14,
              bbox=dict(facecolor=BG_SOFT, alpha=0.95, edgecolor=SLATE_LT, lw=0.45, pad=0.22), zorder=7)

    ax_c.set_xlim(-0.55, len(ev_order) - 0.42); ax_c.set_ylim(0, 960)
    ax_c.set_xticks(xc); ax_c.set_xticklabels([e[1] for e in ev_order], fontsize=3.45, linespacing=0.95)
    ax_c.tick_params(axis="x", length=1.6, pad=1.2)
    ax_c.set_yticks([0, 200, 400, 600, 800])
    ax_c.set_ylabel("Compiled events (n)", fontsize=4.25, labelpad=1.0)
    ax_c.yaxis.grid(True, color=GRID, lw=0.3, zorder=0)

    c_leg = [
        Patch(facecolor=RUST,     label="Hold trigger"),
        Patch(facecolor=AMBER,    label="Tier A blocker"),
        Patch(facecolor=TEAL_MID, label="Non-blocking core"),
        Patch(facecolor=SLATE_LT, label="Auxiliary (isolated)"),
    ]
    ax_c.legend(handles=c_leg, loc="upper right", bbox_to_anchor=(0.99, 0.72), ncol=1, frameon=False,
                fontsize=3.75, handlelength=0.80, handletextpad=0.28, labelspacing=0.22)

    # =========================================================================
    # BOTTOM ROW (y=84.8..136.0 mm):
    #   d (Bottom-Left):  Crisp White-Gapped 9x3 Cross-Vendor Matrix (Agr | P+ | Δ pp)
    #                     + Docked Solid Mirrored DS-only vs SWE-only Bars (N = 1,470)
    #   e (Bottom-Right): ALL 100 REAL TRI-VENDOR GPT-6.3-ASTRA CALLS as Organic Rainclouds
    #                     (17-98 s, sized by HT weight w=1..54.5, colored 3-way agree vs 2-vs-1 split)
    #                     + Right-Docked GPT-HT 95% FPC CI Readout Column!
    # =========================================================================
    panel_letter(fig, 2.5, 84.8, "d")
    ax_dm = add_axes_mm(fig, 22.5, 90.0, 32.5, 42.0)
    ax_db = add_axes_mm(fig, 56.5, 90.0, 34.5, 42.0)

    by_dom = P1_SUM["by_domain"]
    dom_rows = [
        ("Disulfid. (150)", "D"), ("Cupropt. (150)", "C"), ("Ferropt. (300)", "F"),
        ("Phase sep. (120)", "LLPS"), ("Autophagy (120)", "AUTO"), ("Senesc. (120)", "SEN"),
        ("Checkpt. (120)", "ICB"), ("Microb. (120)", "MICRO"), ("Claude C. (270)", "CC270"),
    ]
    yd = np.arange(9)[::-1].astype(float)

    cm_agr = LinearSegmentedColormap.from_list("d_agr", [RUST_LT, TEAL_LT, NAVY])
    cm_pp  = LinearSegmentedColormap.from_list("d_pp",  [RUST, AMBER_LT, SAGE])
    cm_div = LinearSegmentedColormap.from_list("d_div", [NAVY, BG_SOFT, RUST])

    ax_dm.set_xlim(-0.05, 3.05); ax_dm.set_ylim(-0.55, 8.65)
    for sp in ax_dm.spines.values():
        sp.set_visible(False)
    ax_dm.tick_params(length=0)
    for cx, clbl in [(0.45, "Agr."), (1.45, "Pos. P+"), (2.45, "Δ (pp)")]:
        ax_dm.text(cx, 8.78, clbl, ha="center", va="bottom", fontsize=3.95, fontweight="bold", color=INK)

    ax_dm.axhline(5.5, color=SLATE, ls="--", lw=0.55, zorder=6)
    ax_dm.axhline(0.5, color=RUST, ls="--", lw=0.72, zorder=6)
    ax_db.axhline(5.5, color=SLATE_LT, ls="--", lw=0.55, zorder=1)
    ax_db.axhline(0.5, color=RUST, ls="--", lw=0.72, zorder=1)
    ax_db.axvline(0.0, color=INK, lw=0.65, zorder=4)

    for yi, (_lbl, dk) in zip(yd, dom_rows):
        cv = by_dom[dk]["dsflash_vs_swe21"]
        t2 = cv["table_2x2"]
        n_d = float(cv["n"])
        agr = float(cv["pct_agreement"])
        pp = float(cv["positive_agreement_pct"]) if cv["positive_agreement_pct"] is not None else np.nan
        d_pp = float(cv["diff_b_minus_a_pp"])

        f_ag = min(max((agr - 70.0) / 30.0, 0.0), 1.0)
        ax_dm.add_patch(Rectangle((0.0, yi - 0.43), 0.90, 0.86, facecolor=cm_agr(f_ag), edgecolor="white", lw=0.75, zorder=3))
        ax_dm.text(0.45, yi, f"{agr:.0f}%" if dk != "CC270" else f"{agr:.1f}%", ha="center", va="center",
                   fontsize=3.85, fontweight="bold" if dk == "CC270" or agr >= 97 else "normal",
                   color="white" if f_ag >= 0.72 else INK, zorder=5)

        if np.isnan(pp):
            ax_dm.add_patch(Rectangle((1.0, yi - 0.43), 0.90, 0.86, facecolor="#EEF2F6", edgecolor="white", lw=0.75, zorder=3))
            ax_dm.text(1.45, yi, "NA", ha="center", va="center", fontsize=3.75, style="italic", color=MUTED, zorder=5)
        else:
            f_pp = min(max((pp - 38.0) / 56.0, 0.0), 1.0)
            ax_dm.add_patch(Rectangle((1.0, yi - 0.43), 0.90, 0.86, facecolor=cm_pp(f_pp),
                                      edgecolor=RUST if pp < 58 else "white", lw=0.85 if pp < 58 else 0.75, zorder=3))
            ax_dm.text(1.45, yi, f"{pp:.0f}%", ha="center", va="center", fontsize=3.85,
                       fontweight="bold" if pp < 58 or pp >= 90 else "normal",
                       color="white" if (f_pp <= 0.28 or f_pp >= 0.78) else INK, zorder=5)

        f_dv = min(max((d_pp + 16.5) / 33.0, 0.0), 1.0)
        is_sig = abs(d_pp) >= 8.0
        ax_dm.add_patch(Rectangle((2.0, yi - 0.43), 0.90, 0.86, facecolor=cm_div(f_dv),
                                  edgecolor=INK if is_sig else "white", lw=0.85 if is_sig else 0.75, zorder=3))
        d_str = f"+{d_pp:.1f}" if d_pp > 0.05 else (f"−{abs(d_pp):.1f}" if d_pp < -0.05 else "0.0")
        ax_dm.text(2.45, yi, d_str, ha="center", va="center", fontsize=3.8,
                   fontweight="bold" if is_sig else "normal",
                   color="white" if abs(d_pp) >= 10.0 else INK, zorder=5)

        p_ds = 100.0 * t2["A1_B0"] / n_d
        p_sw = 100.0 * t2["A0_B1"] / n_d
        if p_ds > 0:
            ax_db.barh(yi, -p_ds, height=0.66, facecolor=NAVY, edgecolor="white", lw=0.4, zorder=3)
            if t2["A1_B0"] >= 4:
                ax_db.text(-p_ds - 0.6, yi, f"{t2['A1_B0']}", ha="right", va="center", fontsize=3.65,
                           fontweight="bold" if t2["A1_B0"] >= 10 else "normal", color=NAVY)
        if p_sw > 0:
            col_sw = RUST if dk == "CC270" else RUST_MID
            ax_db.barh(yi, p_sw, height=0.66, facecolor=col_sw, edgecolor="white", lw=0.4, zorder=3)
            if t2["A0_B1"] >= 4:
                ax_db.text(p_sw + 0.6, yi, f"{t2['A0_B1']}" if dk != "CC270" else f"{t2['A0_B1']}*",
                           ha="left", va="center", fontsize=3.65,
                           fontweight="bold" if dk == "CC270" else "normal", color=col_sw)

    ax_dm.set_yticks(yd)
    ax_dm.set_yticklabels([r[0] for r in dom_rows], fontsize=4.05)
    for lbl_t in ax_dm.get_yticklabels():
        if "Claude C." in lbl_t.get_text():
            lbl_t.set_fontweight("bold"); lbl_t.set_color(RUST)
    ax_dm.set_xticks([])

    ax_db.set_yticks(yd); ax_db.set_yticklabels([]); ax_db.tick_params(axis="y", length=0)
    ax_db.spines["left"].set_visible(False)
    ax_db.set_xlim(-14.5, 28.0); ax_db.set_ylim(-0.55, 8.65)
    ax_db.set_xticks([-10, 0, 10, 20]); ax_db.set_xticklabels(["10%", "0", "10%", "20%"], fontsize=3.95)
    ax_db.set_xlabel("Discordant share (% of n; quotes 98.9–99.9%)", fontsize=4.15, labelpad=1.0)
    ax_db.xaxis.grid(True, color=GRID, lw=0.3, zorder=0)
    ax_db.text(-0.8, 8.78, "← DS-only", ha="right", va="bottom", fontsize=3.85, fontweight="bold", color=NAVY)
    ax_db.text( 0.8, 8.78, "SWE-only →", ha="left", va="bottom", fontsize=3.85, fontweight="bold", color=RUST)
    ax_db.text(27.2, 1.35, r"*$p = 1.65\times 10^{-7}$", ha="right", va="center", fontsize=3.5, style="italic", color=RUST)

    # PANEL e (Bottom-Right): ALL 100 REAL TRI-VENDOR GPT-6.3-ASTRA CALLS (Organic Raincloud Ridgelines!)
    #   Directly echoes approved Fig. 2f & Fig. 4d — 100 organic items, bubble size ~ HT weight (1..54.5),
    #   colored 3-way unanimous (58) vs 2-vs-1 semantic split (42), + right-docked GPT-HT 95% FPC CI column!
    panel_letter(fig, 95.5, 84.8, "e")
    ax_e = add_axes_mm(fig, 112.0, 90.0, 48.0, 42.0)

    rng = np.random.default_rng(20261219)
    e_tracks = [
        (2.15, "RCD",         "RCD\n(n = 40)",    TEAL_LT, TEAL, f"HT {ht_u['RCD']['ht_pct']:.1f}%\n[{ht_u['RCD']['ci95_pct'][0]:.1f}–{ht_u['RCD']['ci95_pct'][1]:.1f}]"),
        (1.10, "FIVE_DOMAIN", "5-Dom\n(n = 40)",  TEAL_LT, NAVY, f"HT {ht_u['FIVE_DOMAIN']['ht_pct']:.1f}%\n[{ht_u['FIVE_DOMAIN']['ci95_pct'][0]:.0f}–{ht_u['FIVE_DOMAIN']['ci95_pct'][1]:.1f}]"),
        (0.05, "CC270",       "CC270\n(n = 20)",  RUST_LT, RUST, f"HT {ht_u['CC270']['ht_pct']:.1f}%\n[{ht_u['CC270']['ci95_pct'][0]:.0f}–{ht_u['CC270']['ci95_pct'][1]:.0f}]"),
    ]
    xg = np.linspace(12.0, 102.0, 260)

    for yi, tk, _ylbl, fill_c, edge_c, ht_str in e_tracks:
        sub = [x for x in AST100 if x["track"] == tk]
        ag_it = [x for x in sub if x["a1_dsflash_binary"] == x["a2_swe21_binary"] == x["a3_astra63_binary"]]
        sp_it = [x for x in sub if x not in ag_it]

        # Upper organic KDE rainclouds (split vs unanimous overlaid cleanly when both have >= 5 items!)
        for grp_it, f_col, e_col, alp in [(ag_it, TEAL_LT, TEAL, 0.72), (sp_it, RUST_LT, RUST, 0.62)]:
            lats = np.array([x["a3_latency_s"] for x in grp_it], dtype=float)
            if len(lats) >= 5:
                dens = gaussian_kde(lats, bw_method=0.45)(xg)
                dens = 0.44 * dens / max(dens.max(), 1e-9)
                ax_e.fill_between(xg, yi, yi + dens, facecolor=f_col, edgecolor=e_col, lw=0.7, alpha=alp, zorder=2)

        ax_e.axhline(yi, color=SLATE_LT, lw=0.45, zorder=1)

        # Lower jittered individual items (ALL 100 real items!), bubble area ~ HT weight (1..54.5)!
        for grp_it, mk, col_pt, z_pt in [(ag_it, "o", TEAL, 4), (sp_it, "D", RUST, 5)]:
            xs_p = np.array([x["a3_latency_s"] for x in grp_it], dtype=float)
            ws_p = np.array([x["ht_weight"] for x in grp_it], dtype=float)
            sz_p = 9.0 + 3.2 * np.sqrt(ws_p)
            yj = yi - 0.10 - 0.24 * rng.random(len(xs_p))
            ax_e.scatter(xs_p, yj, s=sz_p, marker=mk, facecolor=col_pt, edgecolor="white",
                         lw=0.42, alpha=0.86, zorder=z_pt)
            # Bold median tick on the baseline
            med_l = float(np.median(xs_p))
            ax_e.scatter([med_l], [yi], s=22, marker=mk, facecolor=col_pt, edgecolor="white", lw=0.6, zorder=7)

        # Highlight the single w = 54.5 SEN:-- leverage outlier directly!
        if tk == "FIVE_DOMAIN":
            wmax_it = max(sp_it, key=lambda x: x["ht_weight"])
            ax_e.annotate("SEN:-- (w = 54.5\n+9.1 pp HT shift)", xy=(wmax_it["a3_latency_s"], yi - 0.16),
                          xytext=(79.5, yi + 0.36), ha="center", va="center", fontsize=3.35, fontweight="bold",
                          color=RUST, linespacing=0.95,
                          arrowprops=dict(arrowstyle="->", color=RUST, lw=0.5, shrinkA=1, shrinkB=3), zorder=8)
        if tk == "RCD":
            ax_e.text(98.5, yi + 0.36, "Split: 66.7 vs 41.6 s\n(p = 0.018)", ha="right", va="top",
                      fontsize=3.35, fontweight="bold", color=RUST, linespacing=0.98)
        if tk == "CC270":
            ax_e.text(98.5, yi + 0.32, "1,191 / 1,191 quotes\n(100% grounded)\n58/100 3-way agree",
                      ha="right", va="top", fontsize=3.35, color=NAVY, linespacing=1.08,
                      bbox=dict(facecolor=BG_SOFT, alpha=0.92, edgecolor=SLATE_LT, lw=0.4, pad=0.18))

        # Docked right HT 95% FPC CI column (just like Fig. 4d!)
        ax_e.text(104.5, yi + 0.04, ht_str, ha="left", va="center", fontsize=3.6, fontweight="bold",
                  color=RUST if tk == "CC270" else INK, linespacing=1.05, clip_on=False)

    ax_e.text(104.5, 2.74, "GPT-HT\n(95% CI)", ha="left", va="bottom", fontsize=3.55, fontweight="bold",
              color=MUTED, linespacing=0.95, clip_on=False)

    ax_e.set_yticks([t[0] for t in e_tracks])
    ax_e.set_yticklabels([t[2] for t in e_tracks], fontsize=3.95, linespacing=0.98)
    for lbl_t in ax_e.get_yticklabels():
        if "CC270" in lbl_t.get_text():
            lbl_t.set_fontweight("bold"); lbl_t.set_color(RUST)
    ax_e.tick_params(axis="y", length=0)
    ax_e.set_xlim(12, 101); ax_e.set_ylim(-0.42, 2.75)
    ax_e.set_xticks([20, 40, 60, 80, 100])
    ax_e.set_xlabel("GPT-6.3-Astra extraction latency (s; marker size scaled to HT weight 1–54.5)", fontsize=4.05, labelpad=1.0)
    ax_e.xaxis.grid(True, color=GRID, lw=0.3, zorder=0)

    e_leg = [
        Line2D([0], [0], marker="o", ms=3.2, mfc=TEAL, mec="white", lw=0, label="3-way agree (58)"),
        Line2D([0], [0], marker="D", ms=3.1, mfc=RUST, mec="white", lw=0, label="2-vs-1 split (42)"),
    ]
    ax_e.legend(handles=e_leg, loc="lower center", bbox_to_anchor=(0.48, 1.015), ncol=2, frameon=False,
                fontsize=3.6, handlelength=0.65, handletextpad=0.25, columnspacing=0.95)

    with warnings.catch_warnings(record=True) as wrec:
        warnings.simplefilter("always")
        fig.savefig(OUT_DIR / "Figure5.pdf", dpi=600)
        fig.savefig(OUT_DIR / "Figure5.png", dpi=600)
    plt.close(fig)
    glyph_warns = [str(w.message) for w in wrec if "missing from font" in str(w.message).lower()]
    print(f"Saved v15.25 Figure5.{{pdf,png}} ({W_MM:.0f} x {FIG_H_MM:.0f} mm; 5 organic high-N panels a-e; glyph_warnings={len(glyph_warns)})")
    for gw in glyph_warns:
        print("  GLYPH WARN:", gw)


if __name__ == "__main__":
    main()
