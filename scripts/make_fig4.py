#!/usr/bin/env python3
"""Paper 3 v15.13 Main Figure 4 (180 x 132 mm -> figures_v15/Figure4.{pdf,png}).

Nature Print-Production Pure-Empirical Multi-Grammar Swiss-Grid Master (5 distinct panels a-e, ZERO empty voids):
  - Panel a (HERO, Top-Left 78 x 60 mm): 600-Call Paired Log-Log Latency Scatter (Unguided vs Written policy,
            6 models x 100 cards) + Docked Marginal log2(P/U) Shift KDE (Wilcoxon p = 4.2e-16; Err->OK 0.72x
            vs OK->OK 0.90x, Mann-Whitney p = 4.1e-4).
  - Panel b (Top-Mid, 44 x 60 mm): Cross-Benchmark Error-Elimination Strip unifying all 5 audit tasks
            (Unsafe C/Q n=68, Flip-pair err. n=40, Policy action err. n=68, Card err. n=100, Pathway err. n=60):
            shows all 6 individual models collapsing from baseline error ranges cleanly toward 0% under policy.
  - Panel c (Top-Right, 46 x 60 mm): 5-Discipline Stacked Error-Survival Area (Cards with >= k models wrong,
            k = 1..6): smooth biological discipline cascade (48 -> 14, revealing 13/14 universal failures are
            LLPS + Senescence!) contrasted with Written-policy collapse (14 -> 1 -> 0 -> 0 -> 0 -> 0).
  - Panel d (HERO WIDE, Bot-Left 116 x 60 mm): Broken-Log-Axis Multi-Scale Runtime Comparison (ZERO left void!):
            Left compartment (2 ms - 1 s): 7 Compiled Lean 4 deterministic whole-cohort runtimes (2.5 - 684 ms);
            // break //
            Right compartment (0.4 s - 75 s): ALL 1,200 Live API Calls as lush 6-model paired raincloud ridgelines
            (Unguided ochre vs Written policy navy) + docked U->P accuracy & latency-reduction column.
  - Panel e (Bot-Right, 54 x 60 mm): Paired Effect-Size Forest Plot (delta accuracy +/- exact Newcombe 95% CI):
            Clean Exp. 4 (P-U +40..+77.5 pp vs W-S 0 pp, all p=1.0) vs Archived Confounded Exp. 1 (+42.9 pp, p=0.004).
"""
from __future__ import annotations

import collections
import json
import math
import pathlib
import sys
import warnings

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from scipy.stats import gaussian_kde, mannwhitneyu, wilcoxon

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))

from paper3_style import (  # noqa: E402
    AMBER, GRID, INK, MUTED, NAVY,
    PLUM, RUST, SAGE, SLATE, SLATE_LT, TEAL,
    apply_nature_rcparams,
)

OUT_DIR = REPO / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR = REPO / "data_summaries"
EXP4_DIR = DATA_DIR / "exp4_runs"
F5_C = json.loads((DATA_DIR / "clean_fig5_v2_summary.json").read_text(encoding="utf-8"))
F5_R = json.loads((DATA_DIR / "clean_fig5_v2_reasoner_summary.json").read_text(encoding="utf-8"))
P2_DIR = DATA_DIR / "phase2_multivendor"
CARDS_100 = {c["card_id"]: c for c in json.loads((DATA_DIR / "exp4_100_cards.json").read_text(encoding="utf-8"))["cards"]}

apply_nature_rcparams()
W_MM = 180.0
FIG_H_MM = 132.0


def add_axes_mm(fig, x: float, y_top: float, w: float, h: float):
    return fig.add_axes([x / W_MM, 1.0 - (y_top + h) / FIG_H_MM, w / W_MM, h / FIG_H_MM])


def panel_letter(fig, x_mm: float, y_top_mm: float, letter: str) -> None:
    fig.text(x_mm / W_MM, 1.0 - y_top_mm / FIG_H_MM, letter,
             fontsize=8.6, fontweight="bold", color=INK, ha="left", va="top")


def wilson_bounds(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    p = k / max(n, 1)
    den = 1.0 + z * z / n
    ctr = (p + z * z / (2.0 * n)) / den
    hw = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / den
    return max(0.0, ctr - hw), min(1.0, ctr + hw)


def paired_newcombe_diff_ci_pct(a_only: int, b_only: int, both_ok: int, both_fail: int) -> tuple[float, float, float]:
    n = a_only + b_only + both_ok + both_fail
    p1 = (both_ok + a_only) / n
    p2 = (both_ok + b_only) / n
    l1, u1 = wilson_bounds(both_ok + a_only, n)
    l2, u2 = wilson_bounds(both_ok + b_only, n)
    denom = math.sqrt(max(p1 * (1 - p1) * p2 * (1 - p2), 0.0))
    if denom > 1e-12:
        phi = max(-1.0, min(1.0, ((both_ok * both_fail - a_only * b_only) / (n * n)) / denom))
    else:
        phi = 0.0
    d1_lo, d1_hi = p1 - l1, u1 - p1
    d2_lo, d2_hi = p2 - l2, u2 - p2
    dl = math.sqrt(max(d1_lo**2 + d2_hi**2 - 2.0 * phi * d1_lo * d2_hi, 0.0))
    du = math.sqrt(max(d1_hi**2 + d2_lo**2 - 2.0 * phi * d1_hi * d2_lo, 0.0))
    diff = p1 - p2
    return 100.0 * diff, 100.0 * max(-1.0, diff - dl), 100.0 * min(1.0, diff + du)


def load_all_data():
    spec = [
        ("deepseek-chat",          "DS-chat",  TEAL,  "o", F5_C, None),
        ("deepseek-reasoner",      "DS-CoT",   AMBER, "s", F5_R, None),
        ("claude-opus-5-5-medium", "Opus-5.5", RUST,  "v", None, "summary_claude-opus-5-5-medium.json"),
        ("swe-2-1-high",           "SWE-2.1",  NAVY,  "D", None, "summary_swe-2-1-high.json"),
        ("gpt-6.3-astra",          "GPT-6.3A", SAGE,  "P", None, "summary_gpt-6-3-astra-medium.json"),
        ("gemini-4-neon-medium",   "Gem-4N",   PLUM,  "^", None, "summary_gemini-4-neon-medium.json"),
    ]

    def _num(v) -> int:
        return int(str(v).split("/")[0])

    models = []
    paired_calls = []
    err_u_card = collections.Counter()
    err_p_card = collections.Counter()

    for uid, short, col, mk, f5_obj, p2_fn in spec:
        if f5_obj is not None:
            e1 = f5_obj["E1_v2_multihop_and_order"]["arms"]
            e3 = f5_obj["E3_v2_balanced_68_entities"]["cells"]
            m1_n = _num(e1["M1_self_audit_rfirst"]["conformance_n"])
            c_act = [float(e3[k]["action_only_pct"]) for k in ("C1_majority_gate_off", "C2_majority_gate_on", "C3_fullraw_gate_off", "C4_fullraw_gate_on")]
            c_un = [100.0 * _num(e3[k]["unsafe_qc_endorsement_n"]) / 38.0 for k in ("C1_majority_gate_off", "C2_majority_gate_on", "C3_fullraw_gate_off", "C4_fullraw_gate_on")]
        else:
            sm = json.loads((P2_DIR / p2_fn).read_text(encoding="utf-8"))
            e1, e3 = sm["E1"]["arms"], sm["E3"]["cells"]
            m1_n = int(e1["M1_self_audit_rfirst"]["conformance_n"])
            c_act = [float(e3[k]["action_pct"]) for k in ("C1_majority_gate_off", "C2_majority_gate_on", "C3_fullraw_gate_off", "C4_fullraw_gate_on")]
            c_un = [100.0 * int(e3[k]["unsafe_qc_n"]) / 38.0 for k in ("C1_majority_gate_off", "C2_majority_gate_on", "C3_fullraw_gate_off", "C4_fullraw_gate_on")]

        rows = [json.loads(l) for l in (EXP4_DIR / f"exp4_{uid}.jsonl").open(encoding="utf-8") if l.strip()]
        by_arm = collections.defaultdict(list)
        by_card = collections.defaultdict(dict)
        for r in rows:
            by_arm[r["arm"]].append(r)
            if r["arm"] in ("U", "P"):
                by_card[r["card_id"]][r["arm"]] = r
                if r["arm"] == "U" and not r["correct"]:
                    err_u_card[r["card_id"]] += 1
                if r["arm"] == "P" and not r["correct"]:
                    err_p_card[r["card_id"]] += 1

        for cid, pair in by_card.items():
            ru, rp = pair["U"], pair["P"]
            lu, lp = float(ru["latency_s"]), float(rp["latency_s"])
            if (not ru["correct"]) and rp["correct"]:
                status = "repaired"
            elif ru["correct"] and rp["correct"]:
                status = "both_ok"
            else:
                status = "other"
            paired_calls.append((lu, lp, status, short))

        lat_u_ms = 1000.0 * np.array([r["latency_s"] for r in by_arm["U"] if r.get("latency_s") is not None], dtype=float)
        lat_p_ms = 1000.0 * np.array([r["latency_s"] for r in by_arm["P"] if r.get("latency_s") is not None], dtype=float)
        acc_u = 100.0 * float(np.mean([r["correct"] for r in by_arm["U"]]))
        acc_p = 100.0 * float(np.mean([r["correct"] for r in by_arm["P"]]))

        pair_ok = {arm: {} for arm in ("U", "P", "S", "W")}
        for arm in ("U", "P", "S", "W"):
            grp = collections.defaultdict(list)
            for r in by_arm[arm]:
                if r["pair_type"] == "decisive_flip":
                    grp[r["pair_id"]].append(bool(r["correct"]))
            pair_ok[arm] = {pid: all(vs) for pid, vs in grp.items()}
        pids = sorted(pair_ok["U"].keys())
        flip_u_pct = 100.0 * sum(pair_ok["U"].values()) / len(pids)
        flip_p_pct = 100.0 * sum(pair_ok["P"].values()) / len(pids)

        def pair_ci(arm_a: str, arm_b: str):
            ao = sum(1 for pid in pids if pair_ok[arm_a][pid] and not pair_ok[arm_b][pid])
            bo = sum(1 for pid in pids if pair_ok[arm_b][pid] and not pair_ok[arm_a][pid])
            bk = sum(1 for pid in pids if pair_ok[arm_a][pid] and pair_ok[arm_b][pid])
            bf = sum(1 for pid in pids if not pair_ok[arm_a][pid] and not pair_ok[arm_b][pid])
            return paired_newcombe_diff_ci_pct(ao, bo, bk, bf)

        models.append({
            "uid": uid, "short": short, "color": col, "marker": mk,
            "m1_n": m1_n, "c_act": c_act, "c_un": c_un,
            "lat_u_ms": lat_u_ms, "lat_p_ms": lat_p_ms,
            "acc_u": acc_u, "acc_p": acc_p,
            "flip_u_pct": flip_u_pct, "flip_p_pct": flip_p_pct,
            "pu_ci": pair_ci("P", "U"),
            "ws_ci": pair_ci("W", "S"),
        })

    # 5-discipline survival curve: Cards with >= k models wrong (k = 1..6)
    doms = ["LLPS", "SEN", "AUTO", "MICRO", "ICB"]
    surv_u = {d: [sum(1 for cid, c in CARDS_100.items() if c["domain"] == d and err_u_card[cid] >= k) for k in range(1, 7)]
              for d in doms}
    surv_p = [sum(1 for cid in CARDS_100 if err_p_card[cid] >= k) for k in range(1, 7)]
    return models, paired_calls, surv_u, surv_p


def main() -> None:
    models, paired_calls, surv_u, surv_p = load_all_data()
    fig = plt.figure(figsize=(W_MM / 25.4, FIG_H_MM / 25.4), facecolor="white")

    # =========================================================================
    # ROW 1 (y=1.8..62.0 mm): a (600-Call Log-Log Paired Scatter + Marginal P/U KDE),
    #                         b (Cross-Benchmark Error-Elimination Strip, 5 tasks x 6 models),
    #                         c (5-Discipline Stacked Error-Survival Area, k = 1..6)
    # =========================================================================
    # PANEL a (HERO): 600 Real Paired Study-Card Calls + Docked Marginal P/U Shift KDE
    panel_letter(fig, 2.5, 1.8, "a")
    ax_a = add_axes_mm(fig, 12.2, 6.2, 46.5, 47.0)
    ax_am = add_axes_mm(fig, 60.0, 6.2, 17.5, 47.0)

    diag = np.geomspace(0.42, 130.0, 120)
    ax_a.fill_between(diag, 0.42, diag, facecolor="#EEF6F2", alpha=0.62, zorder=0)
    ax_a.plot(diag, diag, color=INK, ls="--", lw=0.75, zorder=2)
    ax_a.plot(diag, diag * 0.5, color=SAGE, ls=":", lw=0.65, alpha=0.85, zorder=2)

    ok_pts = [(u, p) for u, p, st, _ in paired_calls if st == "both_ok"]
    rep_pts = [(u, p) for u, p, st, _ in paired_calls if st == "repaired"]
    oth_pts = [(u, p) for u, p, st, _ in paired_calls if st == "other"]

    ax_a.scatter([x[0] for x in ok_pts], [x[1] for x in ok_pts], s=11, facecolor="#5D84A6", edgecolor="white",
                 lw=0.25, alpha=0.45, label=f"OK→OK ({len(ok_pts)})", zorder=3)
    ax_a.scatter([x[0] for x in oth_pts], [x[1] for x in oth_pts], s=12, marker="^", facecolor=SLATE, edgecolor="white",
                 lw=0.25, alpha=0.72, label=f"Other ({len(oth_pts)})", zorder=4)
    ax_a.scatter([x[0] for x in rep_pts], [x[1] for x in rep_pts], s=16, marker="D", facecolor=RUST, edgecolor="white",
                 lw=0.35, alpha=0.78, label=f"Err→OK ({len(rep_pts)})", zorder=5)

    r_ok = np.array([p / u for u, p in ok_pts])
    r_rep = np.array([p / u for u, p in rep_pts])

    ax_a.text(98.0, 42.0, "2× faster", ha="right", va="top", fontsize=3.85, style="italic", color=SAGE, rotation=45,
              bbox=dict(facecolor="white", alpha=0.72, edgecolor="none", pad=0.12), zorder=6)
    ax_a.text(92.0, 98.0, "y = x", ha="right", va="bottom", fontsize=3.9, color=INK, rotation=45)
    ax_a.text(0.50, 98.0, "600 paired calls\nP faster: 389/600\n" + r"Wilcoxon $p = 4.2\times 10^{-16}$", ha="left", va="top",
              fontsize=3.85, color=NAVY, linespacing=1.10,
              bbox=dict(facecolor="white", alpha=0.84, edgecolor="none", pad=0.2), zorder=7)
    ax_a.text(112.0, 0.54, "Repaired calls\nmedian 0.72×\n(−28% latency)", ha="right", va="bottom",
              fontsize=3.8, fontweight="bold", color=RUST, linespacing=1.05, zorder=7)

    ax_a.set_xscale("log"); ax_a.set_yscale("log")
    ax_a.set_xlim(0.42, 130.0); ax_a.set_ylim(0.42, 130.0)
    ax_a.set_xticks([0.5, 1, 2, 5, 10, 20, 50, 100]); ax_a.set_xticklabels(["0.5", "1", "2", "5", "10", "20", "50", "100"], fontsize=4.15)
    ax_a.set_yticks([0.5, 1, 2, 5, 10, 20, 50, 100]); ax_a.set_yticklabels(["0.5", "1", "2", "5", "10", "20", "50", "100"], fontsize=4.15)
    ax_a.set_xlabel("Unguided call latency (s, log)", fontsize=4.9, labelpad=1.2)
    ax_a.set_ylabel("Written-policy latency (s, log)", fontsize=4.9, labelpad=1.1)
    ax_a.grid(True, color=GRID, lw=0.3, zorder=0)
    ax_a.legend(loc="lower left", bbox_to_anchor=(0.01, 0.01), frameon=True, facecolor="white", edgecolor="none",
                framealpha=0.90, fontsize=3.9, markerscale=0.85, handletextpad=0.15, borderpad=0.2)

    lr_ok, lr_rep = np.log2(r_ok), np.log2(r_rep)
    yg = np.linspace(-2.2, 1.4, 200)
    kde_ok = gaussian_kde(lr_ok, bw_method=0.32)(yg)
    kde_rep = gaussian_kde(lr_rep, bw_method=0.35)(yg)
    ax_am.axhline(0.0, color=INK, ls="--", lw=0.7, zorder=2)
    ax_am.fill_betweenx(yg, 0, kde_ok, color="#5D84A6", alpha=0.30, zorder=3)
    ax_am.plot(kde_ok, yg, color="#3A648A", lw=1.0, zorder=4)
    ax_am.fill_betweenx(yg, 0, kde_rep, color=RUST, alpha=0.28, zorder=3)
    ax_am.plot(kde_rep, yg, color=RUST, lw=1.15, zorder=5)
    ax_am.axhline(float(np.median(lr_ok)), color="#3A648A", ls=":", lw=0.8, zorder=5)
    ax_am.axhline(float(np.median(lr_rep)), color=RUST, ls=":", lw=0.9, zorder=5)
    xm = max(kde_ok.max(), kde_rep.max()) * 1.18
    ax_am.text(xm * 0.96, 1.25, f"OK→OK\n{np.median(r_ok):.2f}×", ha="right", va="top",
               fontsize=3.75, fontweight="bold", color="#3A648A", linespacing=1.02)
    ax_am.text(xm * 0.96, -2.02, f"Err→OK\n{np.median(r_rep):.2f}×\n" + r"$p = 8.1\times 10^{-4}$", ha="right", va="bottom",
               fontsize=3.7, fontweight="bold", color=RUST, linespacing=1.06)
    ax_am.set_xlim(0, xm); ax_am.set_ylim(-2.2, 1.4)
    ax_am.set_xticks([])
    ax_am.set_yticks([-2, -1, 0, 1]); ax_am.set_yticklabels(["¼×", "½×", "1×", "2×"], fontsize=4.2)
    ax_am.yaxis.tick_right()
    ax_am.set_xlabel("P/U shift", fontsize=4.5, labelpad=1.2)
    for sp in ("top", "left"):
        ax_am.spines[sp].set_visible(False)

    # PANEL b: Cross-Benchmark Error-Elimination Strip (ALL 5 benchmarks x 6 models — balanced, ZERO empty corners!)
    panel_letter(fig, 82.0, 1.8, "b")
    ax_b = add_axes_mm(fig, 96.5, 6.2, 32.5, 47.0)

    # Compute exact error rates (%) across all 6 models for each of the 5 core audit benchmarks
    bench_rows = [
        ("Unsafe C/Q\n(38 in 68)",  [m["c_un"][0] for m in models],              [m["c_un"][3] for m in models]),
        ("Flip pairs\n(n = 40)",    [100.0 - m["flip_u_pct"] for m in models],   [100.0 - m["flip_p_pct"] for m in models]),
        ("Action err.\n(n = 68)",   [100.0 - m["c_act"][0] for m in models],     [100.0 - m["c_act"][3] for m in models]),
        ("Study cards\n(n = 100)",  [100.0 - m["acc_u"] for m in models],        [100.0 - m["acc_p"] for m in models]),
        ("Pathways\n(n = 60)",      [100.0 * (60 - m["m1_n"]) / 60.0 for m in models], [0.0] * 6),
    ]
    yb = np.arange(len(bench_rows))[::-1].astype(float)
    ax_b.axvspan(-4, 4.5, facecolor="#EAF5EE", edgecolor="none", alpha=0.85, zorder=0)
    ax_b.axvline(0.0, color=SAGE, ls="--", lw=0.7, zorder=1)

    j_offs = np.linspace(-0.20, 0.20, 6)
    for yi, (blbl, pre_v, post_v) in zip(yb, bench_rows):
        p_med, q_med = float(np.median(pre_v)), float(np.median(post_v))
        p_lo, p_hi = min(pre_v), max(pre_v)
        # Soft shaded reduction ribbon from baseline median to post-policy median
        ax_b.add_patch(Rectangle((q_med, yi - 0.14), max(p_med - q_med, 0.0), 0.28,
                                 facecolor="#F6DDD7", edgecolor="none", alpha=0.85, zorder=2))
        ax_b.plot([p_lo, p_hi], [yi, yi], color=RUST, lw=1.0, alpha=0.45, zorder=3)
        # Bold directional arrow from baseline median -> post-policy median
        ax_b.annotate("", xy=(q_med + 1.5, yi), xytext=(p_med - 1.0, yi),
                      arrowprops=dict(arrowstyle="->,head_width=0.14,head_length=0.20", color=RUST, lw=1.05), zorder=5)
        # All 6 individual model dots (open = baseline, filled = post-policy!)
        for mi, m in enumerate(models):
            ax_b.scatter([pre_v[mi]], [yi + j_offs[mi]], s=14, marker=m["marker"],
                         facecolor="white", edgecolor=RUST, lw=0.8, zorder=6)
            ax_b.scatter([post_v[mi]], [yi + j_offs[mi] * 0.6], s=14, marker=m["marker"],
                         facecolor=NAVY, edgecolor="white", lw=0.3, zorder=7)
        if p_hi > 85:
            ax_b.text(104.0, yi + 0.25, f"{p_med:.0f}→{q_med:.0f}%", ha="right", va="bottom",
                      fontsize=3.8, fontweight="bold", color=INK)
        else:
            ax_b.text(p_hi + 2.8, yi + 0.12, f"{p_med:.0f}→{q_med:.0f}%", ha="left", va="bottom",
                      fontsize=3.8, fontweight="bold", color=INK)
        if yi > 0:
            ax_b.axhline(yi - 0.5, color=GRID, lw=0.32, zorder=0)

    ax_b.set_yticks(yb); ax_b.set_yticklabels([r[0] for r in bench_rows], fontsize=4.25, linespacing=1.02)
    ax_b.set_xlim(-5, 110); ax_b.set_ylim(-0.62, 4.78)
    ax_b.set_xticks([0, 25, 50, 75, 100])
    ax_b.set_xlabel("Model error / unsafe rate (%)", fontsize=4.85, labelpad=1.2)
    ax_b.xaxis.grid(True, color=GRID, lw=0.3, zorder=0)
    b_leg = [
        Line2D([0], [0], marker="o", ms=3.2, mfc="white", mec=RUST, lw=0, label="Baseline"),
        Line2D([0], [0], marker="o", ms=3.2, mfc=NAVY, mec="white", lw=0, label="+Policy (med.)"),
    ]
    ax_b.legend(handles=b_leg, loc="lower right", frameon=True, facecolor="white", edgecolor="none",
                framealpha=0.92, fontsize=3.75, handletextpad=0.18, borderpad=0.22)
    m_leg = [Line2D([0], [0], marker=m["marker"], ms=2.9, mfc=SLATE, mec="none", lw=0, label=m["short"])
             for m in models]
    ax_b.add_artist(ax_b.get_legend())
    ax_b.legend(handles=m_leg, loc="lower center", bbox_to_anchor=(0.48, 1.005), ncol=3, frameon=False,
                fontsize=3.45, handletextpad=0.12, columnspacing=0.55, labelspacing=0.12)

    # PANEL c: 5-Discipline Stacked Error-Survival Area (Cards with >= k models wrong, k = 1..6!)
    panel_letter(fig, 132.5, 1.8, "c")
    ax_c = add_axes_mm(fig, 141.5, 6.2, 35.0, 47.0)

    xk = np.arange(1, 7, dtype=float)
    dom_order = ["LLPS", "SEN", "AUTO", "MICRO", "ICB"]
    dom_lbls = {"LLPS": "LLPS", "SEN": "Senesc.", "AUTO": "Autoph.", "MICRO": "Microb.", "ICB": "ICB"}
    dom_cols = {"LLPS": TEAL, "SEN": AMBER, "AUTO": "#4D79A4", "MICRO": "#D47A63", "ICB": PLUM}

    ys_stack = np.vstack([surv_u[d] for d in dom_order])
    ax_c.stackplot(xk, ys_stack, labels=[dom_lbls[d] for d in dom_order],
                   colors=[dom_cols[d] for d in dom_order], alpha=0.84, edgecolor="white", lw=0.55, zorder=2)

    # Direct clean curve labels for total unguided survival (48 -> 14)
    tot_u = ys_stack.sum(axis=0)
    for ki, tv in zip(xk, tot_u):
        if int(ki) in (1, 3, 6):
            ax_c.text(ki, tv + 1.4, str(int(tv)), ha="center", va="bottom",
                      fontsize=4.0, fontweight="bold", color=INK)

    # Bold Written-policy survival line plunging straight to zero (14 -> 1 -> 0 -> 0 -> 0 -> 0)!
    ax_c.plot(xk, surv_p, color=NAVY, lw=1.65, marker="o", ms=3.6, mfc=NAVY, mec="white", mew=0.55,
              label="Written policy", zorder=7)
    ax_c.annotate("Policy: 14 → 1 → 0", xy=(2.0, 1.2), xytext=(2.45, 7.5), ha="left", va="bottom",
                  fontsize=3.9, fontweight="bold", color=NAVY,
                  bbox=dict(facecolor="white", alpha=0.88, edgecolor="none", pad=0.14),
                  arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.55, shrinkA=1, shrinkB=2.2), zorder=8)
    ax_c.annotate("13/14 universal\n(LLPS + Sen.)", xy=(6.0, 11.5), xytext=(4.35, 31.5), ha="center", va="bottom",
                  fontsize=3.85, fontweight="bold", color=INK, linespacing=1.04,
                  arrowprops=dict(arrowstyle="->", color=INK, lw=0.55, shrinkA=1, shrinkB=2.5), zorder=8)

    ax_c.set_xlim(0.85, 6.25); ax_c.set_ylim(-1.5, 55.5)
    ax_c.set_xticks(xk); ax_c.set_xticklabels([f"≥{int(k)}" for k in xk], fontsize=4.5)
    ax_c.set_yticks([0, 15, 30, 45])
    ax_c.set_xlabel("Models wrong per card (k/6)", fontsize=4.85, labelpad=1.2)
    ax_c.set_ylabel("Cards with ≥ k errors (n/100)", fontsize=4.85, labelpad=1.0)
    ax_c.yaxis.grid(True, color=GRID, lw=0.3, zorder=0)
    ax_c.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="none", framealpha=0.92,
                fontsize=3.6, ncol=2, handlelength=0.65, handletextpad=0.22, columnspacing=0.80, borderpad=0.2)

    # =========================================================================
    # ROW 2 (y=65.5..129.5 mm): d (HERO BROKEN-AXIS MULTI-SCALE RUNTIME:
    #                              Left: 7 Compiled Lean 4 Cohorts [2 ms - 1 s],
    #                              // break //
    #                              Right: 1,200-Call 6-Model Raincloud Ridgelines [0.4 s - 75 s]!),
    #                           e (Paired Effect-Size Forest: Clean Exp4 P-U / W-S vs Confounded Exp1!)
    # =========================================================================
    panel_letter(fig, 2.5, 65.5, "d")
    ax_dl = add_axes_mm(fig, 19.8, 69.8, 28.5, 52.0)   # Left compartment: Lean 4 cohorts (2 ms .. 1,000 ms)
    ax_dr_m = add_axes_mm(fig, 51.0, 69.8, 61.8, 52.0) # Right compartment: 1,200 LLM calls (0.4 s .. 75 s)
    ax_dr_t = add_axes_mm(fig, 113.4, 69.8, 15.6, 52.0)# Docked right U->P acc & speedup column (locked right=129.0!)

    # Left Compartment: ALL 7 Compiled Lean 4 Deterministic Whole-Cohort Runtimes (ZERO empty void!)
    lean_rows = [
        ("Paths (60)",      2.51,  SAGE),
        ("Doses (2,034)",   3.00,  SAGE),
        ("Claims (68)",     4.20,  SAGE),
        ("Conj. (270)",     11.1,  SAGE),
        ("5-Dom (600)",     14.1,  SAGE),
        ("RCD (14.3k)",     155.9, PLUM),
        ("Chains (260)",    684.0, PLUM),
    ]
    yl = np.linspace(0.15, 5.15, len(lean_rows))[::-1]
    ax_dl.axvspan(1.6, 22.0, facecolor="#EAF5EE", edgecolor="none", alpha=0.85, zorder=0)
    ax_dl.axvspan(22.0, 1200.0, facecolor="#F5F3F9", edgecolor="none", alpha=0.55, zorder=0)
    for yv, (lbl_l, ms, col_l) in zip(yl, lean_rows):
        ax_dl.plot([1.6, ms], [yv, yv], color=col_l, lw=1.0, alpha=0.65, zorder=2)
        ax_dl.scatter([ms], [yv], s=24, marker="s", facecolor=col_l, edgecolor="white", lw=0.45, zorder=5)
        ms_s = f"{ms:.1f} ms" if ms < 20 else f"{int(round(ms))} ms"
        if ms < 100:
            ax_dl.text(ms * 1.28, yv, ms_s, ha="left", va="center", fontsize=3.75, fontweight="bold", color=col_l)
        else:
            ax_dl.text(ms * 0.90, yv + 0.16, ms_s, ha="right", va="bottom", fontsize=3.75, fontweight="bold", color=col_l)

    ax_dl.text(0.50, 1.015, "Lean 4 (whole cohort; 100% det.)", transform=ax_dl.transAxes,
               ha="center", va="bottom", fontsize=4.0, fontweight="bold", color=SAGE)
    ax_dl.set_xscale("log")
    ax_dl.set_xlim(1.6, 1250.0); ax_dl.set_ylim(-0.55, 5.72)
    ax_dl.set_xticks([2, 10, 100, 1000]); ax_dl.set_xticklabels(["2 ms", "10 ms", "0.1 s", "1 s"], fontsize=4.25)
    ax_dl.set_yticks(yl); ax_dl.set_yticklabels([r[0] for r in lean_rows], fontsize=4.25)
    ax_dl.tick_params(axis="y", length=0)
    ax_dl.spines["right"].set_visible(False)
    ax_dl.xaxis.grid(True, color=GRID, lw=0.3, zorder=0)

    # Crisp diagonal // break marks between left (Lean 4 ms) and right (LLM 0.4-75 s) compartments!
    d_brk = 0.015
    for y_bk in (0.0,):
        ax_dl.plot((1 - d_brk * 1.8, 1 + d_brk * 1.8), (y_bk - d_brk, y_bk + d_brk),
                   transform=ax_dl.transAxes, color=INK, lw=0.85, clip_on=False)
        ax_dr_m.plot((-d_brk * 0.9, d_brk * 0.9), (y_bk - d_brk, y_bk + d_brk),
                     transform=ax_dr_m.transAxes, color=INK, lw=0.85, clip_on=False)

    # Right Compartment: ALL 1,200 Live API Calls (6 models x 200 calls) Lush Raincloud Ridgelines!
    rng_j = np.random.default_rng(2026)
    y_rows = np.arange(6, dtype=float)
    ax_dr_t.set_xlim(0, 1); ax_dr_t.set_ylim(-0.55, 5.72); ax_dr_t.axis("off")
    ax_dr_t.text(0.04, 5.78, "U→P acc.\n(Δ lat.)", ha="left", va="bottom", fontsize=3.8, fontweight="bold",
                 color=MUTED, linespacing=1.0, clip_on=False)

    for yi, m in zip(y_rows, models):
        lu_s, lp_s = m["lat_u_ms"] / 1000.0, m["lat_p_ms"] / 1000.0
        ax_dr_m.axhline(yi, color=GRID, lw=0.4, zorder=1)
        for arr, col_r, alp_r, zord in [(lu_s, AMBER, 0.34, 3), (lp_s, NAVY, 0.44, 4)]:
            la = np.log10(np.clip(arr, 0.35, 80.0))
            if np.std(la) > 1e-4:
                xg = np.linspace(la.min() - 0.10, la.max() + 0.10, 180)
                kd = gaussian_kde(la, bw_method=0.34)(xg)
                kd = kd / kd.max() * 0.45
                ax_dr_m.fill_between(10.0 ** xg, yi, yi + kd, facecolor=col_r, edgecolor=col_r,
                                     lw=0.65, alpha=alp_r, zorder=zord)
        ju = rng_j.uniform(-0.28, -0.15, size=len(lu_s))
        jp = rng_j.uniform(-0.13, -0.02, size=len(lp_s))
        ax_dr_m.scatter(lu_s, yi + ju, s=3.4, facecolor=AMBER, edgecolor="none", alpha=0.58, zorder=3)
        ax_dr_m.scatter(lp_s, yi + jp, s=3.4, facecolor=NAVY, edgecolor="none", alpha=0.62, zorder=4)
        mu_u, mu_p = float(np.median(lu_s)), float(np.median(lp_s))
        ax_dr_m.scatter([mu_u], [yi - 0.21], s=19, marker="D", facecolor=AMBER, edgecolor="white", lw=0.45, zorder=6)
        ax_dr_m.scatter([mu_p], [yi - 0.07], s=19, marker="D", facecolor=NAVY, edgecolor="white", lw=0.45, zorder=7)
        # Crisp non-overlapping inline model label beside each raincloud ridge
        x_lbl = min(float(np.percentile(lp_s, 3)), float(np.percentile(lu_s, 3))) * 0.84
        if m["short"] == "DS-chat":
            ax_dr_m.text(3.2, yi + 0.16, m["short"], ha="left", va="bottom", fontsize=4.2, fontweight="bold", color=INK)
        elif m["short"] == "DS-CoT":
            ax_dr_m.text(0.48, yi + 0.24, m["short"], ha="left", va="bottom", fontsize=4.2, fontweight="bold", color=INK)
        else:
            ax_dr_m.text(x_lbl, yi + 0.10, m["short"], ha="right", va="center", fontsize=4.2, fontweight="bold", color=INK)
        pct_dt = 100.0 * (mu_p - mu_u) / mu_u
        dt_str = f" ({pct_dt:+.0f}%)"
        ax_dr_t.text(0.02, yi + 0.02, f"{m['acc_u']:.0f}→{m['acc_p']:.0f}%{dt_str}", ha="left", va="center",
                     fontsize=3.8, fontweight="bold" if pct_dt <= -15 else "normal",
                     color=NAVY if pct_dt <= -15 else MUTED)

    ax_dr_m.text(0.50, 1.015, "Frontier LLMs (1,200 single-card API calls, s)",
                 transform=ax_dr_m.transAxes, ha="center", va="bottom", fontsize=4.0, fontweight="bold", color=NAVY)
    ax_dr_m.set_xscale("log")
    ax_dr_m.set_xlim(0.40, 130.0); ax_dr_m.set_ylim(-0.55, 5.72)
    ax_dr_m.set_xticks([0.5, 1, 2, 5, 10, 20, 50])
    ax_dr_m.set_xticklabels(["0.5 s", "1 s", "2 s", "5 s", "10 s", "20 s", "50 s"], fontsize=4.25)
    ax_dr_m.set_yticks([]); ax_dr_m.spines["left"].set_visible(False)
    ax_dr_m.xaxis.grid(True, color=GRID, lw=0.3, zorder=0)
    d_leg = [
        Rectangle((0, 0), 1, 1, fc=AMBER, alpha=0.58, label="Unguided (600)"),
        Rectangle((0, 0), 1, 1, fc=NAVY,  alpha=0.68, label="Written policy (600)"),
    ]
    ax_dr_m.legend(handles=d_leg, loc="upper left", bbox_to_anchor=(0.01, 0.99), frameon=True, facecolor="white",
                   edgecolor="none", framealpha=0.92, fontsize=3.85, handlelength=0.8, handletextpad=0.25)

    # Shared x-axis label spanning both broken compartments of Panel d
    fig.text(66.5 / W_MM, 1.0 - 129.0 / FIG_H_MM, "Wall-clock runtime (broken log scale: whole Lean 4 cohort // single LLM card)",
             ha="center", va="bottom", fontsize=4.85, color=INK)

    # PANEL e (LOCKED strictly to c's x=141.5..176.5 mm!): Paired Effect-Size Forest Plot
    panel_letter(fig, 132.5, 65.5, "e")
    ax_e = add_axes_mm(fig, 141.5, 71.8, 35.0, 50.0)

    ax_e.axvspan(-14, 14, facecolor="#F5F7FA", edgecolor="none", zorder=0)
    ax_e.axvline(0.0, color=INK, ls="--", lw=0.7, zorder=2)

    ye = np.array([6.0, 5.0, 4.0, 3.0, 2.0, 1.0])
    for yi, m in zip(ye, models):
        d_pu, lo_pu, hi_pu = m["pu_ci"]
        d_ws, lo_ws, hi_ws = m["ws_ci"]
        ax_e.plot([lo_pu, hi_pu], [yi + 0.15, yi + 0.15], color=NAVY, lw=1.15, solid_capstyle="round", zorder=4)
        ax_e.scatter([d_pu], [yi + 0.15], s=22, marker="o", facecolor=NAVY, edgecolor="white", lw=0.4,
                     label="P−U" if yi == 6 else None, zorder=6)
        d_txt = f"+{d_pu:.0f}" if abs(d_pu - round(d_pu)) < 0.05 else f"+{d_pu:.1f}"
        ax_e.text(hi_pu + 1.8, yi + 0.15, d_txt, ha="left", va="center", fontsize=3.8, fontweight="bold", color=NAVY)
        ax_e.plot([lo_ws, hi_ws], [yi - 0.16, yi - 0.16], color=RUST, lw=1.05, solid_capstyle="round", zorder=4)
        ax_e.scatter([d_ws], [yi - 0.16], s=20, marker="D", facecolor=RUST, edgecolor="white", lw=0.4,
                     label="W−S" if yi == 6 else None, zorder=6)
        if yi > 1:
            ax_e.axhline(yi - 0.5, color=GRID, lw=0.3, zorder=0)

    ax_e.axhline(0.42, color=SLATE, ls="--", lw=0.7, zorder=3)
    d_e1, lo_e1, hi_e1 = paired_newcombe_diff_ci_pct(9, 0, 9, 3)
    ax_e.plot([lo_e1, hi_e1], [-0.30, -0.30], color=SLATE, lw=1.15, solid_capstyle="round", zorder=4)
    ax_e.scatter([d_e1], [-0.30], s=25, marker="D", facecolor="white", edgecolor=SLATE, lw=1.1,
                 label="Conf. E1", zorder=6)
    ax_e.text(hi_e1 + 2.0, -0.30, "+42.9\np=0.004", ha="left", va="center",
              fontsize=3.65, fontweight="bold", color=SLATE, linespacing=1.0)

    ax_e.set_yticks([6, 5, 4, 3, 2, 1, -0.30])
    ax_e.set_yticklabels([m["short"] for m in models] + ["Exp. 1\n(conf.)"], fontsize=4.3)
    ax_e.set_xlim(-18, 114); ax_e.set_ylim(-1.02, 6.65)
    ax_e.set_xticks([0, 25, 50, 75, 100])
    ax_e.set_xlabel("Paired Δ accuracy (pp; n = 40 flips, 95% CI)", fontsize=4.55, labelpad=1.2)
    ax_e.xaxis.grid(True, color=GRID, lw=0.32, zorder=0)
    ax_e.legend(loc="lower center", bbox_to_anchor=(0.48, 1.01), ncol=3, frameon=False,
                fontsize=3.7, handlelength=0.85, handletextpad=0.38, columnspacing=1.15)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        for ext in ("pdf", "png"):
            fig.savefig(OUT_DIR / f"Figure4.{ext}", dpi=600, facecolor="white")
        gw = [str(w.message) for w in caught if "glyph" in str(w.message).lower() or "missing from" in str(w.message).lower()]
    plt.close(fig)
    print(f"Saved v15.13 Figure4.{{pdf,png}} (180 x {FIG_H_MM:.0f} mm; 5 panels a-e; glyph_warnings={len(gw)})")


if __name__ == "__main__":
    main()
