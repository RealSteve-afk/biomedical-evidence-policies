#!/usr/bin/env python3
"""Paper 3 v15.2 Extended Data Figure 6 -> figures_v15/Extended_Data_Figure6.{pdf,png}.

Nature print-production 180 mm Swiss-Grid edition (ZERO trivial plumbing bars; Nature Computational Science architecture):
  - Strict vertical rail alignment across ALL 3 rows:
      Left column:  a (14.5..76.0), c1 (14.5..55.5), e1 (14.5..98.0) -> EXACT left rail 14.5 mm!
      Right column: b right (176.0), d right (176.0), e2 right (176.0) -> EXACT right rail 176.0 mm!
  - Substantive non-trivial panels:
      a: Claude Conjectures block-exposure confounding curve (exact all-subset mean k=1..4 across n=241 four-block
         conjectures: Tier C Hold 7.6%->50.6%, CoreNeg 7.3%->23.2%, Naive block-count 13.7%->59.3%).
      b: Layered Lean 4.36.0 Formal-Verification Architecture Stack (5 modules, 77 audited declarations with real
         axiom-footprint micro-barcodes, cubic-Bezier import ribbons, #print axioms zero-sorryAx gate, 2 native CLIs).
      c: Batch 1 policy transition (109->90->77) + disjoint 32-record / 30-work exclusions (paired dot-dumbbells).
      d: Exp. 2 structured-event agreement (n = 60, SWE-2.1 98.3% vs strict).
      e: Log-log algorithmic scaling scatter (Items evaluated vs compiled Lean 4 runtime with iso-throughput diagonals)
         docked alongside the 240-trial adversarial fault-injection matrix (12 fault classes across 4 kernel layers:
         Lean 4 240/240 [100%] vs Naive heuristic 0/240 [0%], 0/40 false rejects).
"""
from __future__ import annotations

import itertools
import json
import pathlib
import sys
import warnings

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, PathPatch, Rectangle
from matplotlib.path import Path

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))

from paper3_style import (  # noqa: E402
    AMBER, AMBER_LT, GRID, INK, MUTED, NAVY,
    RUST, RUST_LT, RUST_MID, SAGE, SAGE_LT, SLATE, SLATE_LT,
    TEAL, TEAL_LT, TEAL_MID,
)

OUT_DIR = REPO / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR = REPO / "data_summaries"

L4 = json.loads((DATA_DIR / "lean4_empirical_audit_report.json").read_text(encoding="utf-8"))
E2_WRAP = json.loads((DATA_DIR / "matched_counterfactual_e1_e2_e3_summary.json").read_text(encoding="utf-8"))
SWE_P2 = json.loads((DATA_DIR / "phase2_multivendor/summary_swe-2-1-high.json").read_text(encoding="utf-8"))
FI = json.loads((DATA_DIR / "lean4_fault_injection_240.json").read_text(encoding="utf-8"))
AX_FK = json.loads((DATA_DIR / "lean4_axioms_inventory.json").read_text(encoding="utf-8"))
AX_BEK = json.loads((DATA_DIR / "bio_epistemic_axioms_inventory.json").read_text(encoding="utf-8"))
AX_BML = json.loads((DATA_DIR / "bio_mechanistic_axioms_inventory.json").read_text(encoding="utf-8"))

W_MM = 180.0
H_MM = 158.0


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


def compute_cc270_exposure():
    rows = [json.loads(ln) for ln in (DATA_DIR / "cc270_v2_events_verified.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    four = [r for r in rows if r["n_evidence_blocks"] == 4 and r["status"] == "conjecture"]
    n4 = len(four)
    assert n4 == 241
    ks = [1, 2, 3, 4]
    cn_pcts, hd_pcts, nv_pcts = [], [], []
    for k in ks:
        combos = list(itertools.combinations([1, 2, 3, 4], k))
        cn_s = hd_s = nv_s = 0.0
        for r in four:
            r_cn = r_hd = r_nv = 0
            for comb in combos:
                cset = set(comb)
                evs_core = [e for e in r["events"] if e["ev_idx"] in cset and e["scope"] == "core_claim"]
                evs_all = [e for e in r["events"] if e["ev_idx"] in cset]
                kinds_c = {e["kind"] for e in evs_core}
                seen_hard_c = {e["event_id"] for e in evs_core if e["kind"] in ("blind_or_primary_fail", "direct_repl_fail")}
                if "neg_ctrl_signal" in kinds_c:
                    r_cn += 1
                if "neg_ctrl_signal" in kinds_c or len(seen_hard_c) >= 2:
                    r_hd += 1
                # Naive un-deduplicated / un-scoped block-counting rule
                kinds_a = {e["kind"] for e in evs_all}
                n_hard_a = sum(1 for e in evs_all if e["kind"] in ("blind_or_primary_fail", "direct_repl_fail"))
                if "neg_ctrl_signal" in kinds_a or "pos_ctrl_assay_fail" in kinds_a or n_hard_a >= 2:
                    r_nv += 1
            cn_s += r_cn / len(combos)
            hd_s += r_hd / len(combos)
            nv_s += r_nv / len(combos)
        cn_pcts.append(100.0 * cn_s / n4)
        hd_pcts.append(100.0 * hd_s / n4)
        nv_pcts.append(100.0 * nv_s / n4)
    assert abs(hd_pcts[0] - 7.57) < 0.05 and abs(hd_pcts[3] - 50.62) < 0.05
    assert abs(cn_pcts[0] - 7.26) < 0.05 and abs(cn_pcts[3] - 23.24) < 0.05
    return ks, cn_pcts, hd_pcts, nv_pcts


def draw_bezier_ribbon(ax: plt.Axes, x0: float, y0: float, x1: float, y1: float, col: str, lw: float = 1.25) -> None:
    xm = 0.5 * (x0 + x1)
    verts = [(x0, y0), (xm, y0), (xm, y1), (x1, y1)]
    codes = [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4]
    ax.add_patch(PathPatch(Path(verts, codes), facecolor="none", edgecolor=col, lw=lw, zorder=2))
    ax.scatter([x1], [y1], s=14, marker=">", color=col, zorder=3)


def draw_module_chip(ax: plt.Axes, x: float, y: float, w: float, h: float, title: str, subtitle: str,
                     accent: str, bg: str, axiom_tiers: list[int] | None = None) -> None:
    # Subtle soft drop plate
    ax.add_patch(FancyBboxPatch((x + 0.45, y - 0.45), w, h, boxstyle="round,pad=0.15,rounding_size=1.3",
                                facecolor="#E6EBF0", edgecolor="none", alpha=0.65, zorder=2))
    # Main crisp architectural block
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.15,rounding_size=1.3",
                                facecolor=bg, edgecolor=accent, lw=0.9, zorder=3))
    # Left solid color accent spine
    ax.add_patch(FancyBboxPatch((x, y), 2.1, h, boxstyle="round,pad=0.15,rounding_size=0.9",
                                facecolor=accent, edgecolor="none", zorder=4))
    ax.text(x + 3.4, y + h - 2.3, title, ha="left", va="top", fontsize=5.0, fontweight="bold", color=INK, zorder=5)
    ax.text(x + 3.4, y + h - 5.4, subtitle, ha="left", va="top", fontsize=4.35, color=MUTED, zorder=5)

    # Embedded real theorem axiom-footprint micro-barcode (one tiny tick per proved theorem!)
    if axiom_tiers:
        n_t = len(axiom_tiers)
        bx0, bw = x + 3.4, w - 4.8
        by0, bh = y + 1.1, 2.0
        step = bw / max(n_t, 1)
        tier_cols = {0: SAGE, 1: TEAL, 2: NAVY}
        for i, t in enumerate(axiom_tiers):
            ax.add_patch(Rectangle((bx0 + i * step, by0), max(step * 0.72, 0.35), bh,
                                   facecolor=tier_cols.get(t, NAVY), edgecolor="none", zorder=5))


def main() -> None:
    setup_rc()
    fig = plt.figure(figsize=(W_MM / 25.4, H_MM / 25.4), facecolor="white")

    L_X = 14.5
    R_R = 176.0

    # =========================================================================
    # ROW 0 (y=3..55 mm): PANEL a (CC270 Block-Exposure Curve) & PANEL b (Layered Lean 4 Architecture Stack!)
    # =========================================================================
    panel_lbl(fig, 2.5, 2.5, "a")
    ks, cn_pcts, hd_pcts, nv_pcts = compute_cc270_exposure()
    ax_a = add_ax(fig, L_X, 9.5, 58.0, 38.0)

    ax_a.fill_between(ks, cn_pcts, hd_pcts, color=RUST_LT, alpha=0.45, zorder=1)
    ax_a.fill_between(ks, hd_pcts, nv_pcts, color=AMBER_LT, alpha=0.35, zorder=1)
    ax_a.plot(ks, nv_pcts, color=AMBER, lw=1.35, ls=":", marker="^", ms=4.5, markeredgecolor="white",
              markeredgewidth=0.4, label="Unscoped naive", zorder=4)
    ax_a.plot(ks, hd_pcts, color=RUST, lw=1.7, marker="o", ms=4.6, markeredgecolor="white",
              markeredgewidth=0.45, label="Lean Tier C Hold", zorder=5)
    ax_a.plot(ks, cn_pcts, color=NAVY, lw=1.45, ls="--", marker="s", ms=4.2,
              markerfacecolor="white", markeredgecolor=NAVY, markeredgewidth=1.1, label="CoreNeg only", zorder=5)
    for xk, yn, yh, yc in zip(ks, nv_pcts, hd_pcts, cn_pcts):
        ax_a.text(xk, yn + (3.2 if xk == 1 else 2.2), f"{yn:.1f}", ha="center", va="bottom",
                  fontsize=4.65, color="#8C5808", fontweight="bold")
        if xk == 1:
            ax_a.annotate(f"{yh:.1f}", xy=(1.0, yh), xytext=(0.76, yh + 7.2),
                          ha="left", va="center", fontsize=4.8, fontweight="bold", color=RUST,
                          arrowprops=dict(arrowstyle="-", color=RUST, lw=0.55))
            ax_a.text(1.0, yc - 3.6, f"{yc:.1f}", ha="center", va="top", fontsize=4.7, fontweight="bold", color=NAVY)
        else:
            ax_a.text(xk, yh - (3.6 if xk == 4 else 2.4), f"{yh:.1f}", ha="center", va="top",
                      fontsize=4.8, fontweight="bold", color=RUST)
            ax_a.text(xk, yc - 2.8, f"{yc:.1f}", ha="center", va="top", fontsize=4.7, fontweight="bold", color=NAVY)
    ax_a.set_xlim(0.72, 4.35)
    ax_a.set_ylim(0, 72)
    ax_a.set_xticks([1, 2, 3, 4])
    ax_a.set_xticklabels(["k = 1", "k = 2", "k = 3", "k = 4"], fontsize=5.4, fontweight="bold")
    ax_a.set_yticks([0, 20, 40, 60])
    ax_a.set_ylabel("Flagged 4-block dossiers (%, n = 241)")
    ax_a.set_xlabel("Evidence blocks retained (all-subset mean)")
    ax_a.yaxis.grid(True, color=GRID, lw=0.4, zorder=0)
    ax_a.legend(loc="upper left", frameon=False, fontsize=4.75, handlelength=1.4, labelspacing=0.22)

    # PANEL b (Top Right): NATURE-GRADE LAYERED FORMAL-VERIFICATION ARCHITECTURE STACK!
    panel_lbl(fig, 78.5, 2.5, "b")
    ax_b = add_ax(fig, 80.5, 5.5, R_R - 80.5, 47.0)
    ax_b.set_xlim(0, 95.5)
    ax_b.set_ylim(0, 47.0)
    ax_b.axis("off")

    # Subtle 3-layer background column bands (Layer 1 | Layer 2 | Layer 3)
    band_specs = [
        (0.8, 25.0, "1. Core Policy Axioms"),
        (30.5, 31.5, "2. Domain & Logic Engines"),
        (67.2, 27.6, "3. Audit Gate & Binaries"),
    ]
    for bx, bw, bttl in band_specs:
        ax_b.add_patch(FancyBboxPatch((bx, 1.0), bw, 44.5, boxstyle="round,pad=0.1,rounding_size=1.6",
                                      facecolor="#F8FAFC", edgecolor=GRID, lw=0.6, zorder=0))
        ax_b.text(bx + bw / 2, 44.2, bttl, ha="center", va="top", fontsize=4.7, fontweight="bold", color=SLATE, zorder=1)

    ax77 = json.loads((DATA_DIR / "lean4_all77_axioms_inventory.json").read_text(encoding="utf-8"))["declarations"]
    def classify_mod(mod_file: str) -> list[int]:
        out = []
        for d in ax77:
            if d["module"] != mod_file:
                continue
            axs = set(d.get("axioms", []))
            if not axs:
                out.append(0)
            elif axs <= {"propext"}:
                out.append(1)
            else:
                out.append(2)
        return out

    t_fk = classify_mod("FerroKernel.lean")
    t_bek = classify_mod("BioEpistemicKernel.lean")
    t_bml = classify_mod("BioMechanisticLogic.lean")
    t_ksa = classify_mod("KernelSelfAudit.lean")
    t_ctk = classify_mod("ConjectureTriageKernel.lean")
    assert (len(t_fk), len(t_bek), len(t_bml), len(t_ksa), len(t_ctk)) == (23, 20, 19, 8, 7)

    # Track divider for standalone prospective triage kernel
    ax_b.plot([1.5, 94.0], [14.8, 14.8], color=SLATE_LT, lw=0.7, ls="--", zorder=1)
    ax_b.text(2.2, 13.7, "Standalone prospective triage", fontsize=4.25, style="italic", color=MUTED, va="top")

    # Module chips with real theorem micro-barcodes!
    draw_module_chip(ax_b, 2.2, 23.0, 22.2, 11.2, "FerroKernel", "23 proved decls", NAVY, "white", t_fk)
    draw_module_chip(ax_b, 32.0, 30.2, 28.5, 10.6, "BioEpistemicKernel", "20 decls · role-blind veto", TEAL, "white", t_bek)
    draw_module_chip(ax_b, 32.0, 17.0, 28.5, 10.6, "BioMechanisticLogic", "19 decls · XOR polarity", TEAL_MID, "white", t_bml)
    draw_module_chip(ax_b, 68.8, 30.2, 24.4, 10.6, "KernelSelfAudit", "8 decls · #print axioms", AMBER, "#FFFBF2", t_ksa)
    draw_module_chip(ax_b, 68.8, 18.2, 24.4, 8.6, "ferro_audit", "Native compiled CLI", SAGE, "#F2FAF7", None)
    draw_module_chip(ax_b, 32.0, 2.5, 28.5, 9.8, "ConjectureTriageKernel", "7 decls · dup-ID idempotent", RUST, "white", t_ctk)
    draw_module_chip(ax_b, 68.8, 3.1, 24.4, 8.6, "conjecture_triage", "Native compiled CLI", SAGE, "#F2FAF7", None)

    # Smooth cubic-Bezier dependency ribbons
    draw_bezier_ribbon(ax_b, 24.5, 30.5, 31.6, 35.5, NAVY, 1.2)
    draw_bezier_ribbon(ax_b, 24.5, 26.8, 31.6, 22.3, NAVY, 1.2)
    draw_bezier_ribbon(ax_b, 60.6, 36.2, 68.4, 36.2, TEAL, 1.1)
    draw_bezier_ribbon(ax_b, 60.6, 33.4, 68.4, 24.0, TEAL, 1.0)
    draw_bezier_ribbon(ax_b, 60.6, 24.2, 68.4, 33.5, TEAL_MID, 1.0)
    draw_bezier_ribbon(ax_b, 60.6, 21.0, 68.4, 21.5, TEAL_MID, 1.1)
    draw_bezier_ribbon(ax_b, 60.6, 7.4, 68.4, 7.4, RUST, 1.2)

    # Axiom-barcode micro-legend in lower-left corner of Tier 1
    ax_b.text(2.4, 10.6, "Lean 4.36.0 · 77 decls\n0 sorryAx · 0 custom", fontsize=4.35, fontweight="bold",
              color=NAVY, va="top", linespacing=1.18)
    for idx_l, (lc, lt) in enumerate([(SAGE, "Axiom-free"), (TEAL, "propext"), (NAVY, "Classical/Quot")]):
        ly = 4.6 - idx_l * 1.65
        ax_b.add_patch(Rectangle((2.4, ly), 2.2, 1.1, facecolor=lc, edgecolor="none", zorder=5))
        ax_b.text(5.2, ly + 0.55, lt, va="center", ha="left", fontsize=4.05, color=MUTED)

    # =========================================================================
    # ROW 1 (y=58..102 mm): PANEL c (Batch 1 Transition & 32 Exclusions) & PANEL d (Exp. 2 Agreement)
    # =========================================================================
    panel_lbl(fig, 2.5, 57.5, "c")
    ax_c1 = add_ax(fig, L_X, 62.5, 41.0, 31.0)
    ev = L4["events_audit"]
    c_py, d_py = 77, 32
    c_fo = c_py - sum(1 for k in ev["keys_part_full_mixed"] + ev["keys_part_no_qualifying_arm"] if k.startswith("C:"))
    d_fo = d_py - sum(1 for k in ev["keys_part_full_mixed"] + ev["keys_part_no_qualifying_arm"] if k.startswith("D:"))
    c_st = c_fo - sum(1 for k in ev["keys_part_partial_only_mixed"] if k.startswith("C:"))
    d_st = d_fo - sum(1 for k in ev["keys_part_partial_only_mixed"] if k.startswith("D:"))
    assert c_fo + d_fo == 90 and c_st + d_st == 77
    c_vals, d_vals = [c_py, c_fo, c_st], [d_py, d_fo, d_st]
    xc = np.arange(3, dtype=float)
    ax_c1.bar(xc, c_vals, width=0.52, color=TEAL, edgecolor="white", lw=0.45, label="Cupro. (C)", zorder=3)
    ax_c1.bar(xc, d_vals, bottom=c_vals, width=0.52, color=RUST, edgecolor="white", lw=0.45, label="Disulf. (D)", zorder=3)
    for i in range(3):
        tot = c_vals[i] + d_vals[i]
        ax_c1.text(i, c_vals[i] / 2, str(c_vals[i]), ha="center", va="center", fontsize=5.2, fontweight="bold", color="white")
        ax_c1.text(i, c_vals[i] + d_vals[i] / 2, str(d_vals[i]), ha="center", va="center", fontsize=5.2, fontweight="bold", color="white")
        ax_c1.text(i, tot + 2.5, f"{tot}", ha="center", va="bottom", fontsize=5.3, fontweight="bold", color=INK)
    ax_c1.set_xticks(xc)
    ax_c1.set_xticklabels(["Initial\nsupp.", "Full-only\ntier", "Strict\ntier"], fontsize=5.2, fontweight="bold")
    ax_c1.set_ylim(0, 126)
    ax_c1.set_yticks([0, 40, 80, 120])
    ax_c1.set_ylabel("Qualifying records (n)")
    ax_c1.yaxis.grid(True, color=GRID, lw=0.4, zorder=0)
    ax_c1.legend(loc="upper right", frameon=False, fontsize=4.95, handlelength=0.8)

    # c2: Disjoint 32-record / 30-work exclusions as crisp dot-dumbbells (NO bars!)
    ax_c2 = add_ax(fig, 78.5, 62.5, 36.5, 31.0)
    excl_c = [
        ("Partial mixed", 13, 13, AMBER),
        ("Full (role-blind)", 9, 7, RUST),
        ("No qual. arm/kit", 8, 8, NAVY),
        ("Full (role-tag)", 2, 2, RUST_MID),
    ][::-1]
    yc2 = np.arange(len(excl_c), dtype=float)
    for yi, (_lbl, n_rec, n_wrk, col) in enumerate(excl_c):
        if yi % 2 == 0:
            ax_c2.axhspan(yi - 0.45, yi + 0.45, color="#F7F9FB", zorder=0)
        ax_c2.plot([0, n_rec], [yi, yi], color=GRID, lw=1.2, zorder=1)
        if n_rec != n_wrk:
            ax_c2.plot([n_wrk, n_rec], [yi, yi], color=col, lw=2.0, zorder=2)
        ax_c2.scatter([n_rec], [yi], s=30, color=col, edgecolor="white", lw=0.45, zorder=4)
        ax_c2.scatter([n_wrk], [yi], s=26, marker="D", facecolor="white", edgecolor=col, lw=1.1, zorder=5)
        lbl_cnt = f"{n_rec} rec / {n_wrk} wrk" if n_rec != n_wrk else f"{n_rec}"
        ax_c2.text(n_rec + 0.8, yi, lbl_cnt, va="center", ha="left", fontsize=4.9, fontweight="bold", color=INK)
    ax_c2.set_yticks(yc2)
    ax_c2.set_yticklabels([r[0] for r in excl_c], fontsize=5.05)
    ax_c2.set_xlim(0, 21.0)
    ax_c2.set_ylim(-0.6, 3.6)
    ax_c2.set_xticks([0, 5, 10, 15])
    ax_c2.set_xlabel("Excluded count (n)")
    ax_c2.xaxis.grid(True, color=GRID, lw=0.4, zorder=0)
    leg_c2 = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor=SLATE, markeredgecolor="white", ms=5.0, label="Records (32)"),
        Line2D([0], [0], marker="D", color="none", markerfacecolor="white", markeredgecolor=SLATE, markeredgewidth=1.1, ms=4.5, label="Works (30)"),
    ]
    ax_c2.legend(handles=leg_c2, loc="lower right", frameon=False, fontsize=4.75, handletextpad=0.2)

    panel_lbl(fig, 121.0, 57.5, "d")
    ax_d = add_ax(fig, 138.0, 62.5, R_R - 138.0, 31.0)
    e2_swe = SWE_P2["E2_cross_vendor_clean"]
    e2_arms = E2_WRAP["E2_verbatim_exclusivity"]["arms"]
    rows_d = [
        ("Stage 2\nheuristic", float(e2_arms["E2_2_python_stage2_heuristic"]["strict_accuracy_pct"]),
         float(e2_arms["E2_2_python_stage2_heuristic"]["full_only_accuracy_pct"])),
        ("DS-v4-flash\n(same-mod.)", float(e2_arms["E2_1_llm_self_judge"]["strict_accuracy_pct"]),
         float(e2_arms["E2_1_llm_self_judge"]["full_only_accuracy_pct"])),
        ("SWE-2.1\n(cross-vend.)", float(e2_swe["agree_strict_pct"]), float(e2_swe["agree_full_only_pct"])),
    ]
    yd = np.arange(len(rows_d), dtype=float)
    for yi, (_lbl, st_p, fo_p) in enumerate(rows_d):
        if yi % 2 == 0:
            ax_d.axhspan(yi - 0.45, yi + 0.45, color="#F7F9FB", zorder=0)
        ax_d.plot([min(st_p, fo_p), max(st_p, fo_p)], [yi, yi], color=SLATE_LT, lw=1.7, zorder=2)
        ax_d.scatter([st_p], [yi], s=28, color=NAVY, edgecolor="white", lw=0.45, zorder=4, label="vs Strict" if yi == 0 else None)
        ax_d.scatter([fo_p], [yi], s=28, marker="D", facecolor="white", edgecolor=TEAL, lw=1.15, zorder=5, label="vs Full-only" if yi == 0 else None)
        ax_d.text(st_p, yi + 0.22, f"{st_p:.1f}%", ha="center", va="bottom", fontsize=5.0, fontweight="bold", color=NAVY)
        ax_d.text(fo_p, yi - 0.24, f"{fo_p:.1f}%", ha="center", va="top", fontsize=4.95, color=TEAL)
    ax_d.set_yticks(yd)
    ax_d.set_yticklabels([r[0] for r in rows_d], fontsize=5.05)
    ax_d.set_xlim(34, 110)
    ax_d.set_ylim(-0.65, 2.65)
    ax_d.set_xticks([40, 60, 80, 100])
    ax_d.set_xlabel("Agreement (%, n = 60)")
    ax_d.xaxis.grid(True, color=GRID, lw=0.4, zorder=0)
    ax_d.legend(loc="lower right", frameon=False, fontsize=4.75, handletextpad=0.2)

    # =========================================================================
    # ROW 2 (y=106..156 mm): PANEL e — Log-Log Throughput Scaling & 240-Trial Fault-Injection Matrix (ZERO BARS!)
    # =========================================================================
    panel_lbl(fig, 2.5, 106.0, "e")
    ax_e1 = add_ax(fig, L_X, 111.5, 81.5, 36.0)
    scale_pts = [
        ("Path diag. (60)", 60, 2.51, TEAL, "o", (5, -6), "left"),
        ("Claim verif. (68)", 68, 4.15, TEAL, "o", (5, 4), "left"),
        ("CC270 triage (270)", 270, 11.08, TEAL, "o", (5, -5), "left"),
        ("5-domain (600)", 600, 14.06, TEAL, "o", (5, 4), "left"),
        ("Dose audit (2,034)", 2034, 2.96, SAGE, "s", (0, 6), "center"),
        ("3-domain RCD (14,294)", 14294, 155.9, NAVY, "o", (-6, 3), "right"),
        ("Signed chains (260)", 260, 684.0, AMBER, "D", (6, -2), "left"),
    ]
    ax_e1.set_xscale("log")
    ax_e1.set_yscale("log")
    xx_iso = np.logspace(1.4, 4.6, 80)
    for rate, rlbl, y_anchor in [(1e3, r"10$^3$ s$^{-1}$", 220), (1e4, r"10$^4$ s$^{-1}$", 22), (1e5, r"10$^5$ s$^{-1}$", 2.2)]:
        yy_iso = 1000.0 * xx_iso / rate
        ax_e1.plot(xx_iso, yy_iso, color=GRID, lw=0.75, ls="--", zorder=1)
        x_a = rate * y_anchor / 1000.0
        if 35 < x_a < 28000:
            ax_e1.text(x_a, y_anchor, rlbl, fontsize=4.35, color=SLATE, rotation=22, ha="center", va="bottom")

    for lbl, n_it, ms, col, mk, (dx, dy), ha in scale_pts:
        ax_e1.scatter([n_it], [ms], s=36, marker=mk, color=col, edgecolor="white", lw=0.55, zorder=5)
        ax_e1.annotate(f"{lbl}\n{ms:.1f} ms" if ms < 200 else f"{lbl}\n{int(round(ms))} ms",
                       xy=(n_it, ms), xytext=(dx, dy), textcoords="offset points",
                       ha=ha, va="center", fontsize=4.55, fontweight="bold", color=col, linespacing=1.05, zorder=6)
    ax_e1.set_xlim(30, 3.8e4)
    ax_e1.set_ylim(1.2, 1600)
    ax_e1.set_xticks([1e2, 1e3, 1e4])
    ax_e1.set_xticklabels([r"10$^2$", r"10$^3$", r"10$^4$"])
    ax_e1.set_yticks([1, 10, 100, 1000])
    ax_e1.set_yticklabels(["1", "10", "100", "1,000"])
    ax_e1.xaxis.set_minor_formatter(plt.NullFormatter())
    ax_e1.yaxis.set_minor_formatter(plt.NullFormatter())
    ax_e1.set_xlabel("Evaluated items (records, doses, dossiers, or chains; log)")
    ax_e1.set_ylabel("Compiled Lean 4 runtime (ms)")
    ax_e1.grid(True, color=GRID, lw=0.35, zorder=0)

    # e2 (Bottom Right): Honest 3-Tier Verification-Layer Attribution of 240 Fault Injections + 40 Controls!
    ax_e2 = add_ax(fig, 127.0, 111.5, R_R - 127.0, 36.0)
    tiers_fi = [
        ("Schema / IR guards\n(F01–04,07,12; n=120)", 120, TEAL, "Typed Python / Lean"),
        ("Domain-rule guards\n(F05,08,09,11; n=80)", 80, NAVY, "Unit-tested / Lean"),
        ("Compositional inv.\n(F06,F10; n=40)", 40, RUST, "Proved in Lean 4"),
        ("Clean controls\n(false rejects; n=40)", 0, SAGE, "0/40 false rejects"),
    ][::-1]
    assert sum(c["lean4_caught"] for c in FI["classes"]) == 240
    assert sum(c["naive_heuristic_caught"] for c in FI["classes"]) == 0
    ye2 = np.arange(len(tiers_fi), dtype=float)
    for yi, (_lbl, l_val, col, scope_txt) in enumerate(tiers_fi):
        is_ctrl = (yi == 0)
        if yi % 2 == 1:
            ax_e2.axhspan(yi - 0.45, yi + 0.45, color="#F7F9FB", zorder=0)
        if is_ctrl:
            ax_e2.scatter([0], [yi], s=32, marker="s", color=SAGE, edgecolor="white", lw=0.5, zorder=4)
            ax_e2.text(6.0, yi, "0/40 false rejects (0.0%)", va="center", ha="left",
                       fontsize=4.75, fontweight="bold", color=SAGE)
        else:
            ax_e2.plot([0, 100], [yi, yi], color=GRID, lw=2.4, solid_capstyle="round", zorder=2)
            ax_e2.scatter([0], [yi], s=26, facecolor="white", edgecolor=SLATE, lw=1.1, zorder=4,
                          label="Unguarded naive (0/240)" if yi == 3 else None)
            ax_e2.scatter([100], [yi], s=30, color=col, edgecolor="white", lw=0.45, zorder=5,
                          label="Compiled Lean 4 (240/240)" if yi == 3 else None)
            ax_e2.text(50, yi + 0.16, f"{l_val}/{l_val} · {scope_txt}", ha="center", va="bottom",
                       fontsize=4.35, fontweight="bold", color=col)
    ax_e2.axhline(0.55, color=SLATE_LT, lw=0.7, ls=":")
    ax_e2.set_yticks(ye2)
    ax_e2.set_yticklabels([r[0] for r in tiers_fi], fontsize=4.65)
    ax_e2.set_xlim(-10, 114)
    ax_e2.set_ylim(-0.6, 3.7)
    ax_e2.set_xticks([0, 50, 100])
    ax_e2.set_xlabel("Fault-injection catch rate (%)")
    ax_e2.xaxis.grid(True, color=GRID, lw=0.4, zorder=0)
    ax_e2.legend(loc="lower center", bbox_to_anchor=(0.45, 1.02), ncol=2, frameon=False,
                 fontsize=4.5, handletextpad=0.2, columnspacing=0.45)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        for ext in ("pdf", "png"):
            fig.savefig(OUT_DIR / f"Extended_Data_Figure6.{ext}", dpi=600, facecolor="white")
        gw = [str(w.message) for w in caught if "glyph" in str(w.message).lower() or "missing from" in str(w.message).lower()]
    plt.close(fig)
    print(f"Saved v15.2 Extended_Data_Figure6.{{pdf,png}} -> figures_v15/ ({W_MM:.0f}x{H_MM:.0f} mm, glyph_warnings={len(gw)})")
    if gw:
        print("GLYPH WARNINGS:", gw)


if __name__ == "__main__":
    main()
