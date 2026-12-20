#!/usr/bin/env python3
"""Paper 3 v15.3 Extended Data Figure 5 -> figures_v15/Extended_Data_Figure5.{pdf,png}.

Nature print-production 180 mm Swiss-Grid edition (ZERO cramped whiskers, ZERO stubby bars!):
  - Row 0: 1:1 row-aligned 6-model visual triptych across ALL 6 frontier models:
      a: Crisp white-gapped 6x5 pair-accuracy heatmaps (Decisive flips n=40 | Invariance pairs n=10) with exact % & k/n.
      b: Crisp 6x3 retry-transition tile matrix (G, S, W relative to frozen policy arm P: Repaired / Regressed / Ceiling).
  - Row 1: Strict rail-aligned diagnostic panels:
      c: 5x4 2D joint contingency bubble-matrix (|Net relation-count diff| x Multiset semantic edits, n=40; 6 zero-diff highlighted).
      d: Archived confounded Exp. 1 paired slopegraph (Generic retry -> Witness retry, line weight proportional to n; McNemar p=0.004).
"""
from __future__ import annotations

import collections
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
    RUST, RUST_LT, SAGE, SAGE_LT, SLATE, SLATE_LT, TEAL, TEAL_LT,
)

OUT_DIR = REPO / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR = REPO / "data_summaries"
EXP4_DIR = DATA_DIR / "exp4_runs"
P2_DIR = DATA_DIR / "phase2_multivendor"

CARDS_SPEC = json.loads((DATA_DIR / "exp4_100_cards.json").read_text(encoding="utf-8"))

W_MM = 180.0
H_MM = 122.0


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


def load_exp4():
    order = [
        ("deepseek-chat", "DS-chat", TEAL),
        ("deepseek-reasoner", "DS-CoT", AMBER),
        ("swe-2-1-high", "SWE-2.1", NAVY),
        ("gemini-4-neon-medium", "Gem-4N", SLATE),
        ("claude-opus-5-5-medium", "Opus-5.5", RUST),
        ("gpt-6.3-astra", "GPT-6.3A", SAGE),
    ]
    out = []
    for uid, short, col in order:
        sm = json.loads((EXP4_DIR / f"summary_exp4_{uid}.json").read_text(encoding="utf-8"))
        out.append({"uid": uid, "short": short, "color": col, "summary": sm})
    return out


def compute_twin_joint() -> dict[tuple[int, int], int]:
    by_pair = collections.defaultdict(list)
    for c in CARDS_SPEC["cards"]:
        if c["pair_type"] == "decisive_flip":
            by_pair[c["pair_id"]].append(c)
    assert len(by_pair) == 40
    joint = collections.Counter()
    for pair in by_pair.values():
        assert len(pair) == 2
        c0 = collections.Counter(
            (r.get("atom"), r.get("scope_id"), r.get("outcome"), r.get("sec_kind"),
             r.get("span_grounded"), r.get("performed_here"), r.get("lexical_trap"))
            for r in pair[0]["relations"]
        )
        c1 = collections.Counter(
            (r.get("atom"), r.get("scope_id"), r.get("outcome"), r.get("sec_kind"),
             r.get("span_grounded"), r.get("performed_here"), r.get("lexical_trap"))
            for r in pair[1]["relations"]
        )
        nd = abs(len(pair[0]["relations"]) - len(pair[1]["relations"]))
        me = sum((c0 - c1).values()) + sum((c1 - c0).values())
        joint[(nd, me)] += 1
    assert sum(joint.values()) == 40 and sum(v for (nd, _), v in joint.items() if nd == 0) == 6
    return dict(joint)


def main() -> None:
    setup_rc()
    mods = load_exp4()
    n_m = len(mods)
    assert n_m == 6
    arms = ["U", "P", "G", "S", "W"]

    fig = plt.figure(figsize=(W_MM / 25.4, H_MM / 25.4), facecolor="white")

    # Swiss grid rails
    L_X, L_R = 20.5, 114.0
    R_X, R_R = 123.0, 176.0

    # =========================================================================
    # ROW 0 (y=3..55 mm): 1:1 ROW-ALIGNED 6-MODEL HEATMAP TRIPTYCH (Panel a | Panel b)
    # =========================================================================
    panel_lbl(fig, 2.5, 2.5, "a")
    ax_a1 = add_ax(fig, L_X, 11.5, 45.0, 39.0)
    ax_a2 = add_ax(fig, L_X + 48.5, 11.5, L_R - (L_X + 48.5), 39.0)

    for idx_sub, (ax_sub, key_n, denom, ttl) in enumerate([
        (ax_a1, "flip_pair_both_ok_n", 40, "Decisive flips (n = 40)"),
        (ax_a2, "inv_pair_both_ok_n", 10, "Invariance pairs (n = 10)"),
    ]):
        mat = np.zeros((n_m, 5), dtype=float)
        cnt_mat = np.zeros((n_m, 5), dtype=int)
        for m_i, m in enumerate(mods):
            for a_i, arm in enumerate(arms):
                k = int(m["summary"]["arms"][arm][key_n])
                cnt_mat[m_i, a_i] = k
                mat[m_i, a_i] = 100.0 * k / denom

        ax_sub.pcolormesh(np.arange(6) - 0.5, np.arange(n_m + 1) - 0.5, mat,
                          cmap=PAPER3_HEAT_CMAP, vmin=15, vmax=100)
        ax_sub.invert_yaxis()
        for m_i in range(n_m):
            for a_i in range(5):
                v = mat[m_i, a_i]
                k = cnt_mat[m_i, a_i]
                tc = "white" if v >= 72.0 else INK
                v_str = f"{v:.0f}%" if abs(v - round(v)) < 1e-6 else f"{v:.1f}%"
                ax_sub.text(a_i, m_i - 0.10, v_str, ha="center", va="center",
                            fontsize=4.95, fontweight="bold", color=tc)
                ax_sub.text(a_i, m_i + 0.25, f"{k}/{denom}", ha="center", va="center",
                            fontsize=4.15, color=tc, alpha=0.88)
        for gx in range(1, 5):
            ax_sub.axvline(gx - 0.5, color="white", lw=1.15)
        for gy in range(1, n_m):
            ax_sub.axhline(gy - 0.5, color="white", lw=1.15)
        # Visual policy-boundary divider between U (arm 0) and P/G/S/W (arms 1..4)
        ax_sub.axvline(0.5, color="white", lw=2.3)
        ax_sub.set_xticks(range(5))
        ax_sub.set_xticklabels(arms, fontsize=5.5, fontweight="bold")
        ax_sub.set_yticks(range(n_m))
        ax_sub.set_yticklabels([m["short"] for m in mods] if idx_sub == 0 else [], fontsize=5.35, fontweight="bold")
        ax_sub.tick_params(length=0)
        ax_sub.set_title(ttl, fontsize=5.65, fontweight="bold", color=NAVY, pad=3.5)
        for sp in ("top", "right", "bottom", "left"):
            ax_sub.spines[sp].set_visible(True)
            ax_sub.spines[sp].set_color(GRID)
            ax_sub.spines[sp].set_linewidth(0.6)

    # PANEL b (Top Right): 1:1 Row-Aligned 6 Models x 3 Retry Arms (G, S, W vs frozen P) Transition Matrix!
    panel_lbl(fig, 117.5, 2.5, "b")
    ax_b = add_ax(fig, R_X, 11.5, R_R - R_X, 39.0)
    ax_b.set_xlim(-0.5, 2.5)
    ax_b.set_ylim(n_m - 0.5, -0.5)
    retry_arms = ["G", "S", "W"]
    for m_i, m in enumerate(mods):
        a = m["summary"]["arms"]
        p_ok = int(a["P"]["flip_pair_both_ok_n"]) == 40 and int(a["P"]["inv_pair_both_ok_n"]) == 10
        for r_i, ar in enumerate(retry_arms):
            rep_n = int(a[ar]["w_to_r_from_P"])
            reg_n = int(a[ar]["r_to_w_from_P"])
            if rep_n > 0 and reg_n == 0:
                fc = TEAL if rep_n >= 5 else TEAL_LT
                tc = "white" if rep_n >= 5 else NAVY
                txt = f"+{rep_n}"
            elif rep_n > 0 and reg_n > 0:
                fc = AMBER_LT
                tc = "#7A4806"
                txt = f"+{rep_n} / −{reg_n}"
            elif p_ok:
                fc = SAGE_LT
                tc = SAGE
                txt = "0 (ceil.)"
            else:
                fc = "#F4F6F8"
                tc = MUTED
                txt = "0"
            ax_b.add_patch(Rectangle((r_i - 0.46, m_i - 0.44), 0.92, 0.88, facecolor=fc, edgecolor="white", lw=1.0, zorder=2))
            ax_b.text(r_i, m_i, txt, ha="center", va="center", fontsize=5.0, fontweight="bold", color=tc, zorder=3)

    ax_b.set_xticks(range(3))
    ax_b.set_xticklabels(["G vs P", "S vs P", "W vs P"], fontsize=5.3, fontweight="bold")
    ax_b.set_yticks(range(n_m))
    ax_b.set_yticklabels([])
    ax_b.tick_params(length=0)
    ax_b.set_title("Card flips vs frozen P", fontsize=5.65, fontweight="bold", color=NAVY, pad=3.5)
    for sp in ("top", "right", "bottom", "left"):
        ax_b.spines[sp].set_visible(True)
        ax_b.spines[sp].set_color(GRID)
        ax_b.spines[sp].set_linewidth(0.6)

    leg_b = [
        Patch(facecolor=TEAL, label="Net repair"),
        Patch(facecolor=AMBER_LT, edgecolor=AMBER, lw=0.5, label="Mixed (+1/−1)"),
        Patch(facecolor=SAGE_LT, edgecolor=SAGE, lw=0.5, label="At 100% ceiling"),
    ]
    ax_b.legend(handles=leg_b, loc="upper center", bbox_to_anchor=(0.48, -0.14), ncol=3, frameon=False,
                fontsize=4.4, handlelength=0.75, columnspacing=0.45)

    # =========================================================================
    # ROW 1 (y=61..120 mm): PANEL c (5x4 2D Contingency Bubble-Matrix) & PANEL d (Paired Retry Slopegraph!)
    # =========================================================================
    panel_lbl(fig, 2.5, 61.5, "c")
    joint = compute_twin_joint()
    ax_c = add_ax(fig, L_X, 68.5, L_R - L_X, 42.0)

    ax_c.plot([0.5, 4.45], [0.5, 4.45], color=SLATE_LT, lw=0.85, ls=":", zorder=1)
    ax_c.text(3.92, 1.25, "Impossible\n(edits < |Δ|)", ha="center", va="center",
              fontsize=4.7, style="italic", color=SLATE, linespacing=1.1)

    ax_c.add_patch(FancyBboxPatch((-0.44, 0.54), 0.88, 3.92, boxstyle="round,pad=0.02,rounding_size=0.14",
                                  facecolor="#FDF4F2", edgecolor=RUST, lw=0.9, ls="--", zorder=1))
    ax_c.text(0.0, 4.58, "6 zero-Δ pairs\n(2–4 real edits)", ha="center", va="bottom",
              fontsize=4.7, fontweight="bold", color=RUST, linespacing=1.05, clip_on=False)

    for nd in range(5):
        for me in range(1, 5):
            cnt = joint.get((nd, me), 0)
            if cnt > 0:
                col = RUST if nd == 0 else PAPER3_HEAT_CMAP(0.32 + 0.65 * (cnt / 10.0))
                sz = 125 + 50 * cnt
                ax_c.scatter([nd], [me], s=sz, color=col, edgecolor="white", lw=0.8, zorder=4)
                ax_c.text(nd, me, f"{cnt}", ha="center", va="center", fontsize=6.0,
                          fontweight="bold", color="white", zorder=5)
            elif me >= nd:
                ax_c.scatter([nd], [me], s=8, color=GRID, zorder=2)

    ax_c.set_xticks([0, 1, 2, 3, 4])
    ax_c.set_yticks([1, 2, 3, 4])
    ax_c.set_xlim(-0.62, 4.55)
    ax_c.set_ylim(0.45, 4.55)
    ax_c.set_xlabel("|Net relation-count diff| between twin cards (|Δ|)")
    ax_c.set_ylabel("True multiset semantic edits (add + remove)")
    ax_c.grid(True, color=GRID, lw=0.4, zorder=0)

    # PANEL d (Bottom Right): Paired Before->After Retry Slopegraph (n-weighted lines; ZERO horizontal dumbbell!)
    panel_lbl(fig, 117.5, 61.5, "d")
    ax_d = add_ax(fig, R_X + 6.0, 68.5, R_R - (R_X + 6.0), 42.0)
    p2_specs = [
        ("swe-2-1-high", "SWE-2.1", NAVY),
        ("gemini-4-neon-medium", "Gem-4N", SLATE),
        ("claude-opus-5-5-medium", "Opus-5.5", RUST),
        ("gpt-6-3-astra-medium", "GPT-6.3A", SAGE),
    ]
    rep_rows = []
    generic = witness = failures = 0
    for uid, short, col in p2_specs:
        sm = json.loads((P2_DIR / f"summary_{uid}.json").read_text(encoding="utf-8"))
        paired = sm["closed_loop_1turn_repair"]["E1_M1"]
        g, w = paired["failed__ctrl_retry"], paired["failed__kernel_witness_retry"]
        n = int(g["n"])
        assert n == int(w["n"])
        gk, wk = int(g["post_ok"]), int(w["post_ok"])
        generic += gk
        witness += wk
        failures += n
        rep_rows.append((short, n, 100.0 * gk / n, 100.0 * wk / n, f"{gk}/{n}", f"{wk}/{n}", col))
    assert (generic, witness, failures) == (9, 18, 21)

    for nm, n, gp, wp, gl, wl, col in rep_rows:
        lw = 0.85 + 0.14 * n
        ax_d.plot([0.0, 1.0], [gp, wp], color=col, lw=lw, alpha=0.82, zorder=3)
        ax_d.scatter([0.0], [gp], s=18 + 2.5 * n, facecolor="white", edgecolor=col, lw=1.1, zorder=4)
        ax_d.scatter([1.0], [wp], s=18 + 2.5 * n, color=col, edgecolor="white", lw=0.45, zorder=5)

    # Bold Pooled slope (42.9% -> 85.7%)
    p_g, p_w = 100.0 * generic / failures, 100.0 * witness / failures
    ax_d.plot([0.0, 1.0], [p_g, p_w], color=TEAL, lw=2.3, ls="--", zorder=4)
    ax_d.scatter([0.0], [p_g], s=36, marker="D", facecolor="white", edgecolor=TEAL, lw=1.35, zorder=6)
    ax_d.scatter([1.0], [p_w], s=38, marker="D", color=TEAL, edgecolor="white", lw=0.5, zorder=6)

    # Clean non-overlapping side annotations
    ax_d.text(-0.07, 60.0, "Gem-4N (3/5)", ha="right", va="bottom", fontsize=4.65, color=SLATE, fontweight="bold")
    ax_d.text(-0.07, 52.0, "SWE-2.1 (6/11)", ha="right", va="top", fontsize=4.65, color=NAVY, fontweight="bold")
    ax_d.text(-0.07, p_g - 4.5, "Pooled 43%", ha="right", va="top", fontsize=4.8, color=TEAL, fontweight="bold")
    ax_d.text(-0.07, 4.5, "GPT (0/2)", ha="right", va="bottom", fontsize=4.6, color=SAGE, fontweight="bold")
    ax_d.text(-0.07, -3.5, "Opus (0/3)", ha="right", va="top", fontsize=4.6, color=RUST, fontweight="bold")

    ax_d.text(1.07, 100.0, "SWE 11/11\nGem 5/5\nGPT 2/2", ha="left", va="top", fontsize=4.55,
              color=NAVY, fontweight="bold", linespacing=1.15)
    ax_d.text(1.07, p_w - 3.0, "Pooled 86%\n(18/21)", ha="left", va="top", fontsize=4.85,
              color=TEAL, fontweight="bold", linespacing=1.1)
    ax_d.text(1.07, 0.0, "Opus 0/3", ha="left", va="center", fontsize=4.65, color=RUST, fontweight="bold")
    ax_d.text(0.5, 105.0, "McNemar p = 0.004", ha="center", va="bottom", fontsize=4.85, fontweight="bold", color=NAVY)

    ax_d.set_xticks([0.0, 1.0])
    ax_d.set_xticklabels(["Generic\nretry", "Witness\nretry"], fontsize=5.35, fontweight="bold")
    ax_d.set_xlim(-0.68, 1.58)
    ax_d.set_ylim(-10, 114)
    ax_d.set_yticks([0, 25, 50, 75, 100])
    ax_d.set_ylabel("Repaired failures (%)")
    ax_d.yaxis.grid(True, color=GRID, lw=0.4, zorder=0)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        for ext in ("pdf", "png"):
            fig.savefig(OUT_DIR / f"Extended_Data_Figure5.{ext}", dpi=600, facecolor="white")
        gw = [str(w.message) for w in caught if "glyph" in str(w.message).lower() or "missing from" in str(w.message).lower()]
    plt.close(fig)
    print(f"Saved v15.3 Extended_Data_Figure5.{{pdf,png}} -> figures_v15/ ({W_MM:.0f}x{H_MM:.0f} mm, glyph_warnings={len(gw)})")
    if gw:
        print("GLYPH WARNINGS:", gw)


if __name__ == "__main__":
    main()
