#!/usr/bin/env python3
"""Paper 3 v15.9 Main Figure 3 (180 x 128 mm -> figures_v15/Figure3.{pdf,png}).

Nature Print-Production Swiss-Grid Master (7 cleanly numbered panels a-g; one letter per coordinate system):
  - Panel a: Organic force-directed 110-node x 173-edge causal interactome
  - Panel b: Shared-axis 2D evidence-threshold phase surface (min_labs x min_iv: 2-hop & 3-hop facets)
  - Panel c: 8x6 counterfactual repair matrix + marginal 4/8 (+1 syn.) bars
  - Panel d: All 898 simple paths 5-grade paired composition (Node | Joint)
  - Panel e: Shared-axis 5,000-permutation Null 1b empirical distributions (2-hop & 3-hop facets, x=0..15)
  - Panel f: 3-hop anomaly ribbon + 10,000-permutation signed edge-discordance null density
  - Panel g: 10-node binomial 95% Wilson CI funnel plot (all 112 native 3-hop signed chains)
"""
from __future__ import annotations

import collections
import json
import math
import pathlib
import random
import sys
import warnings

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, Rectangle
from scipy.stats import gaussian_kde

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))

from paper3_style import (  # noqa: E402
    AMBER, GRID, INK, MUTED, NAVY,
    PLUM, RUST, SAGE, SLATE, SLATE_LT, TEAL,
    apply_nature_rcparams,
)

DS = REPO / "data_summaries"
OUT_DIR = REPO / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

ATLAS = json.loads((DS / "atlas_data.json").read_text(encoding="utf-8"))
NULLS = json.loads((DS / "graph_null_models_audit.json").read_text(encoding="utf-8"))
V143 = json.loads((DS / "v14_3_methodological_sensitivity.json").read_text(encoding="utf-8"))["signed_tension_native_lean"]

apply_nature_rcparams()
W_MM = 180.0
FIG_H_MM = 128.0


def add_axes_mm(fig, x: float, y_top: float, w: float, h: float):
    return fig.add_axes([x / W_MM, 1.0 - (y_top + h) / FIG_H_MM, w / W_MM, h / FIG_H_MM])


def panel_letter(fig, x_mm: float, y_top_mm: float, letter: str) -> None:
    fig.text(x_mm / W_MM, 1.0 - y_top_mm / FIG_H_MM, letter,
             fontsize=8.6, fontweight="bold", color=INK, ha="left", va="top")


def wilson_ci_pct(k: float, n: float, z: float = 1.959964) -> tuple[float, float]:
    p = k / max(n, 1e-9)
    den = 1.0 + z * z / n
    ctr = (p + z * z / (2.0 * n)) / den
    hw = z * np.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / den
    return 100.0 * max(0.0, ctr - hw), 100.0 * min(1.0, ctr + hw)


def compute_exact_paths_and_nulls():
    """Exact 898 paths, 2D threshold surface, Null 1b (B=5,000), and Signed 10k Perm Null."""
    nodes = {n["id"]: n["grade"] for n in ATLAS["network"]["nodes"]}
    edges = [e for e in ATLAS["network"]["edges"] if e["s"] != e["t"]]
    adj: dict[str, list[int]] = {}
    for idx, e in enumerate(edges):
        adj.setdefault(e["s"], []).append(idx)

    p1, p2, p3 = [], [], []
    for u, idxs in adj.items():
        for i1 in idxs:
            v = edges[i1]["t"]
            p1.append(((u, v), (i1,)))
            for i2 in adj.get(v, []):
                w = edges[i2]["t"]
                if w in (u, v):
                    continue
                p2.append(((u, v, w), (i1, i2)))
                for i3 in adj.get(w, []):
                    z = edges[i3]["t"]
                    if z in (u, v, w):
                        continue
                    p3.append(((u, v, w, z), (i1, i2, i3)))
    assert (len(p1), len(p2), len(p3)) == (465, 287, 146)

    # 1. Exact 5-grade compositions (Node-only vs Joint)
    rank = {"CORE": 0, "I": 1, "II": 2, "III": 3, "C": 4, "Q": 5}
    inv_r = {0: "I", 1: "I", 2: "II", 3: "III", 4: "C", 5: "Q"}
    stacks_node, stacks_joint = [], []
    for plist in (p1, p2, p3):
        cn, cj = collections.Counter(), collections.Counter()
        for nids, eidxs in plist:
            ng = max(rank[nodes[x]] for x in nids)
            cn[inv_r[ng]] += 1
            eg = 0
            for i in eidxs:
                e = edges[i]
                if e["t"] == "FERROPTOSIS":
                    continue
                l, iv = int(e.get("labs", 0)), int(e.get("iv", 0))
                if l >= 5 and iv >= 1:
                    eg = max(eg, 1)
                elif l >= 3 or iv >= 1:
                    eg = max(eg, 2)
                else:
                    eg = max(eg, 3)
            cj[inv_r[max(ng, eg)]] += 1
        stacks_node.append(cn)
        stacks_joint.append(cj)

    # 2. Exact 2D Threshold Phase Surface: min_labs in [3,4,5,6,7,8,10] x min_iv in [0,1,2,3,4]
    ml_grid = [3, 4, 5, 6, 7, 8, 10]
    iv_grid = [0, 1, 2, 3, 4]
    surf2 = np.zeros((len(iv_grid), len(ml_grid)), dtype=int)
    surf3 = np.zeros((len(iv_grid), len(ml_grid)), dtype=int)
    for ri, miv in enumerate(iv_grid):
        for ci, ml in enumerate(ml_grid):
            for plist, arr in ((p2, surf2), (p3, surf3)):
                c = 0
                for nids, eidxs in plist:
                    if not all(nodes[x] in ("I", "CORE") for x in nids):
                        continue
                    if all(edges[i]["t"] == "FERROPTOSIS" or
                           (int(edges[i].get("labs", 0)) >= ml and int(edges[i].get("iv", 0)) >= miv)
                           for i in eidxs):
                        c += 1
                arr[ri, ci] = c

    # 3. Exact Null 1b (B = 5,000): fix real node grades, permute causal edge Grade I labels!
    causal_idxs = [i for i, e in enumerate(edges) if e.get("kind") == "causal"]
    n_pass_causal = sum(1 for i in causal_idxs if int(edges[i].get("labs", 0)) >= 5 and int(edges[i].get("iv", 0)) >= 1)
    assert n_pass_causal == 33 and len(causal_idxs) == 173
    # Pre-filter node-I 2-hop (40) and 3-hop (11) paths with their causal edge index sets
    p2_nodeI_c = [[i for i in eidxs if edges[i].get("kind") == "causal"]
                  for nids, eidxs in p2 if all(nodes[x] in ("I", "CORE") for x in nids)]
    p3_nodeI_c = [[i for i in eidxs if edges[i].get("kind") == "causal"]
                  for nids, eidxs in p3 if all(nodes[x] in ("I", "CORE") for x in nids)]
    assert len(p2_nodeI_c) == 40 and len(p3_nodeI_c) == 11

    rng_n1b = random.Random(20261214)
    n1b_2, n1b_3 = [], []
    for _ in range(5000):
        pass_set = set(rng_n1b.sample(causal_idxs, n_pass_causal))
        n1b_2.append(sum(1 for es in p2_nodeI_c if all(i in pass_set for i in es)))
        n1b_3.append(sum(1 for es in p3_nodeI_c if all(i in pass_set for i in es)))

    # 4. Exact Native Signed Chains (148 2-hop, 112 3-hop), ALL 10 Middle Nodes, & 10,000-Perm Null!
    pos_rels = {"increases", "activates", "transcriptionally_activates", "stabilizes", "induces", "upregulates"}
    neg_rels = {"decreases", "inhibits", "transcriptionally_represses", "destabilizes_degrades", "suppresses", "downregulates"}
    eff_sign, causal_s = {}, []
    for e in edges:
        if e.get("kind") == "effect":
            if e.get("rel") in ("promotes_ferroptosis", "promotes"):
                eff_sign[e["s"]] = 1
            elif e.get("rel") in ("suppresses_ferroptosis", "suppresses"):
                eff_sign[e["s"]] = -1
        elif e.get("kind") == "causal":
            s = 1 if e.get("rel") in pos_rels else (-1 if e.get("rel") in neg_rels else 0)
            if s:
                causal_s.append((e["s"], e["t"], s))
    hop2 = [(u, v, (s1 * eff_sign[v]) != eff_sign[u])
            for u, v, s1 in causal_s if u in eff_sign and v in eff_sign]
    adj_s = collections.defaultdict(list)
    for u, v, s in causal_s:
        adj_s[u].append((v, s))
    hop3 = []
    for u, v, s1 in causal_s:
        if u not in eff_sign or v not in eff_sign:
            continue
        for w, s2 in adj_s[v]:
            if w in (u, v) or w not in eff_sign:
                continue
            hop3.append((u, v, w, (s1 * s2 * eff_sign[w]) != eff_sign[u]))
    assert len(hop2) == 148 and sum(x[2] for x in hop2) == 12
    assert len(hop3) == 112 and sum(x[3] for x in hop3) == 25

    mid_tot = collections.Counter(v for _, v, _, _ in hop3)
    mid_par = collections.Counter(v for _, v, _, p in hop3 if p)
    all_mids = [(nm, mid_par[nm], tot, 100.0 * mid_par[nm] / tot) for nm, tot in mid_tot.most_common()]

    edge_list = [(u, v) for u, v, _ in hop2]
    e_idx = {e: i for i, e in enumerate(edge_list)}
    h3_eidx = [(e_idx[(u, v)], e_idx[(v, w)]) for u, v, w, _ in hop3]
    rng_s = random.Random(42)
    perm_3h_pct = []
    for _ in range(10000):
        disc = set(rng_s.sample(range(len(edge_list)), 12))
        c3 = sum(1 for i1, i2 in h3_eidx if (i1 in disc) ^ (i2 in disc))
        perm_3h_pct.append(100.0 * c3 / 112.0)

    return {
        "stacks_node": stacks_node,
        "stacks_joint": stacks_joint,
        "ml_grid": ml_grid,
        "iv_grid": iv_grid,
        "surf2": surf2,
        "surf3": surf3,
        "n1b_2": np.array(n1b_2),
        "n1b_3": np.array(n1b_3),
        "all_mids": all_mids,
        "perm_3h_pct": np.array(perm_3h_pct),
    }


def draw_organic_causal_backbone(ax) -> None:
    """Organic force-directed layout of ALL 110 multi-hop nodes + 173 causal edges."""
    nodes = {n["id"]: n for n in ATLAS["network"]["nodes"]}
    im_edges = [e for e in ATLAS["network"]["edges"] if e["t"] != "FERROPTOSIS" and e["s"] != e["t"]]
    assert len(im_edges) == 173

    G = nx.Graph()
    im_nids = sorted({e["s"] for e in im_edges} | {e["t"] for e in im_edges})
    assert len(im_nids) == 110
    for nid in im_nids:
        G.add_node(nid)
    for e in im_edges:
        w = 2.2 if (int(e.get("labs", 0)) >= 5 and int(e.get("iv", 0)) >= 1) else 0.9
        G.add_edge(e["s"], e["t"], weight=w)

    # Separate main connected component (108 nodes) from the 2-node pair (MGST1-ALOX5) so LCC fills full canvas!
    comps = sorted(nx.connected_components(G), key=len, reverse=True)
    G_lcc = G.subgraph(comps[0]).copy()

    # Well-spaced biological hub anchors across the full organic plane
    hub_anchors = {
        "GPX4":    (-0.56,  0.10),
        "SLC7A11": ( 0.14,  0.34),
        "ACSL4":   ( 0.78,  0.18),
        "NFE2L2":  ( 0.08, -0.20),
        "HMOX1":   (-0.24, -0.62),
        "FTH1":    (-0.76, -0.50),
        "TFRC":    ( 0.68, -0.46),
        "SLC40A1": ( 0.36, -0.56),
        "GSK3B":   ( 0.38, -0.14),
        "SQSTM1":  ( 0.18, -0.62),
        "TP53":    ( 0.44,  0.56),
    }
    init_pos = dict(hub_anchors)
    rng = np.random.default_rng(202604)
    for nid in G_lcc.nodes():
        if nid not in init_pos:
            nbrs = list(G_lcc.neighbors(nid))
            anc = [hub_anchors[nb] for nb in nbrs if nb in hub_anchors]
            if anc:
                cx, cy = np.mean([p[0] for p in anc]), np.mean([p[1] for p in anc])
                ang = rng.uniform(0, 2 * np.pi)
                rad = rng.uniform(0.24, 0.56)
                init_pos[nid] = (cx + rad * np.cos(ang), cy + rad * np.sin(ang))
            else:
                init_pos[nid] = (rng.uniform(-0.9, 0.9), rng.uniform(-0.7, 0.7))

    fixed_hubs = ["GPX4", "SLC7A11", "ACSL4", "NFE2L2", "HMOX1", "FTH1", "TFRC"]
    pos_lcc = nx.spring_layout(
        G_lcc, pos=init_pos, fixed=fixed_hubs,
        k=0.22, iterations=220, weight="weight", seed=202604,
    )
    coords = {k: np.array(v, dtype=float) for k, v in pos_lcc.items()}
    fixed_set = set(fixed_hubs)
    # Place key causal actors organically near their real neighbors
    for nid, tgt in [("GSK3B", (0.42, -0.18)), ("SQSTM1", (0.28, -0.52)), ("SLC40A1", (0.46, -0.44)), ("TP53", (0.42, 0.56))]:
        if nid in coords:
            coords[nid] = 0.40 * coords[nid] + 0.60 * np.array(tgt)

    # Organic soft-elliptical gravity + smooth pairwise repulsion (ZERO rectangular wall clipping!)
    rng_rad = np.random.default_rng(77)
    rad_cap = {k: rng_rad.uniform(0.86, 1.04) for k in coords}
    keys_lcc = list(coords.keys())
    for _ in range(55):
        for i in range(len(keys_lcc)):
            ki = keys_lcc[i]
            for j in range(i + 1, len(keys_lcc)):
                kj = keys_lcc[j]
                d = coords[ki] - coords[kj]
                dist = float(np.hypot(d[0], d[1]))
                min_d = 0.115 if (ki in fixed_set or kj in fixed_set) else 0.088
                if 1e-6 < dist < min_d:
                    push = 0.45 * (min_d - dist) * (d / dist)
                    if ki not in fixed_set:
                        coords[ki] += push
                    if kj not in fixed_set:
                        coords[kj] -= push
        # Gentle hub-tether & organic radial envelope (different soft radius per node -> no flat rim!)
        for k in keys_lcc:
            if k in fixed_set:
                continue
            ex, ey = coords[k][0] / 1.18, coords[k][1] / 0.80
            er = float(np.hypot(ex, ey))
            lim = rad_cap[k]
            if er > lim:
                scale = (0.85 * er + 0.15 * lim) / er
                coords[k][0] *= scale
                coords[k][1] *= scale

    # Place the 2-node disconnected pair (MGST1-ALOX5) organically in the outer right-bottom lipid margin
    if len(comps) > 1:
        extra = sorted(comps[1])
        coords[extra[0]] = np.array([0.88, -0.60])
        coords[extra[1]] = np.array([1.02, -0.50])

    ax.set_xlim(-1.32, 1.28)
    ax.set_ylim(-0.96, 0.92)
    ax.axis("off")

    repair_pair = {("GSK3B", "NFE2L2"), ("SLC7A11", "GPX4")}
    other_btl = {("ATF3", "SLC7A11"), ("OTUB1", "SLC7A11"), ("BECN1", "SLC7A11"), ("NFE2L2", "SLC40A1")}
    xor_edges = {("SQSTM1", "NFE2L2"), ("NFE2L2", "HMOX1")}

    # Soft organic biological cluster halos around the 4 major signaling hubs
    hub_halos = [
        ("GPX4",    0.50, "#EAF1F8"),
        ("SLC7A11", 0.34, "#EBF5F3"),
        ("ACSL4",   0.32, "#FBF2EA"),
        ("HMOX1",   0.30, "#F3EEF7"),
    ]
    for hid, rad_h, fc_h in hub_halos:
        cx, cy = coords[hid]
        ax.add_patch(plt.Circle((cx, cy), rad_h, facecolor=fc_h, edgecolor="none", alpha=0.52, zorder=0))

    # Layer 1: ALL 173 real inter-molecular edges
    for idx_e, e in enumerate(im_edges):
        s, t = e["s"], e["t"]
        if (s, t) in repair_pair or (s, t) in other_btl or (s, t) in xor_edges:
            continue
        x0, y0 = coords[s]
        x1, y1 = coords[t]
        is_jp = int(e.get("labs", 0)) >= 5 and int(e.get("iv", 0)) >= 1
        rad_c = 0.10 if (idx_e % 2 == 0) else -0.10
        if is_jp:
            ax.add_patch(FancyArrowPatch(
                (x0, y0), (x1, y1), connectionstyle=f"arc3,rad={rad_c}",
                arrowstyle="-|>,head_length=2.1,head_width=1.15",
                color=NAVY, lw=0.82, alpha=0.72, zorder=4, shrinkA=3.0, shrinkB=5.0,
            ))
        else:
            ax.add_patch(FancyArrowPatch(
                (x0, y0), (x1, y1), connectionstyle=f"arc3,rad={rad_c}",
                arrowstyle="-", color="#9CB0C4", lw=0.40, alpha=0.42, zorder=2,
            ))

    # Layer 2: Highlighted causal repair levers, iv=0 bottlenecks, & purple XOR chain
    for (s, t), col, lw, ls, rad_c in [
        (("GSK3B", "NFE2L2"), RUST, 1.75, "--", -0.22),
        (("SLC7A11", "GPX4"), RUST, 1.75, "--", 0.25),
        (("ATF3", "SLC7A11"), AMBER, 1.15, "--", 0.18),
        (("OTUB1", "SLC7A11"), AMBER, 1.15, "--", -0.18),
        (("BECN1", "SLC7A11"), AMBER, 1.15, "--", 0.22),
        (("NFE2L2", "SLC40A1"), AMBER, 1.15, "--", -0.20),
        (("SQSTM1", "NFE2L2"), PLUM, 1.50, "-", -0.22),
        (("NFE2L2", "HMOX1"), PLUM, 1.50, "-", 0.24),
    ]:
        x0, y0 = coords[s]
        x1, y1 = coords[t]
        ax.add_patch(FancyArrowPatch(
            (x0, y0), (x1, y1), connectionstyle=f"arc3,rad={rad_c}",
            arrowstyle="-|>,head_length=2.8,head_width=1.6",
            color=col, lw=lw, ls=ls, zorder=8, shrinkA=3.5, shrinkB=6.0,
        ))

    # Layer 3: ALL 110 multi-hop nodes colored by Grade & sized smoothly by log(groups) + degree!
    in_deg = collections.Counter(e["t"] for e in im_edges)
    out_deg = collections.Counter(e["s"] for e in im_edges)
    gr_col = {"I": "#1E4872", "II": TEAL, "III": "#9EB0C2", "C": AMBER, "Q": RUST}
    for gr, zord, mk in [("III", 4, "o"), ("II", 5, "o"), ("C", 5, "o"), ("I", 6, "o"), ("Q", 9, "D")]:
        sub = [nid for nid in im_nids if nodes[nid]["grade"] == gr]
        if not sub:
            continue
        xs = [coords[nid][0] for nid in sub]
        ys = [coords[nid][1] for nid in sub]
        sz = [18.0 + 3.8 * np.log1p(nodes[nid]["groups"]) + 2.8 * (in_deg[nid] + out_deg[nid])
              if nid in ("GPX4", "SLC7A11", "ACSL4", "NFE2L2", "HMOX1", "FTH1")
              else (22.0 if gr == "Q" else 8.5 + 2.8 * np.log1p(nodes[nid]["groups"]))
              for nid in sub]
        ax.scatter(xs, ys, s=sz, marker=mk, facecolor=gr_col[gr], edgecolor="white",
                   lw=0.45 if gr != "Q" else 0.65, alpha=0.92 if gr != "III" else 0.80, zorder=zord)

    # Borderless Nature-style halo hub labels (zero boxy rectangles!)
    for nid in ("GPX4", "SLC7A11", "ACSL4", "NFE2L2", "HMOX1"):
        cx, cy = coords[nid]
        tag = f"{nid} ({in_deg[nid]})" if nid in ("GPX4", "SLC7A11", "ACSL4") else nid
        ax.text(cx, cy, tag, ha="center", va="center", fontsize=4.45 if nid == "GPX4" else 4.05,
                fontweight="bold", color=NAVY if nid != "HMOX1" else PLUM,
                bbox=dict(facecolor="white", alpha=0.86, edgecolor="none", pad=0.18), zorder=12)

    callouts = [
        ("GSK3B",   ( 0.22, -0.02), RUST,  "left"),
        ("SQSTM1",  ( 0.14, -0.16), PLUM,  "left"),
        ("SLC40A1", ( 0.22, -0.10), AMBER, "left"),
        ("TP53",    ( 0.18,  0.12), RUST,  "left"),
        ("FTH1",    (-0.18, -0.10), NAVY,  "right"),
        ("TFRC",    ( 0.18, -0.05), NAVY,  "left"),
    ]
    for nid, (dx, dy), col, ha in callouts:
        if nid not in coords:
            continue
        cx, cy = coords[nid]
        ax.annotate(nid, xy=(cx, cy), xytext=(cx + dx, cy + dy), ha=ha, va="center",
                    fontsize=4.15, fontweight="bold", color=col,
                    bbox=dict(facecolor="white", alpha=0.86, edgecolor="none", pad=0.16),
                    arrowprops=dict(arrowstyle="-", color=col, lw=0.45, shrinkA=1, shrinkB=2.8), zorder=11)

    ax.text(0.01, 0.01, "110 multi-hop nodes · 173 causal edges (+198 1-hop leaves · 175 unlinked)", transform=ax.transAxes,
            ha="left", va="bottom", fontsize=4.0, style="italic", color=MUTED, zorder=12)

    g_leg = [
        Line2D([0], [0], color=NAVY, lw=1.0, label="33 joint pass"),
        Line2D([0], [0], color=RUST, lw=1.5, ls="--", label="2-link repair"),
        Line2D([0], [0], color=AMBER, lw=1.0, ls="--", label="4 iv=0 links"),
        Line2D([0], [0], color=PLUM, lw=1.2, label="XOR×2"),
    ]
    ax.legend(handles=g_leg, loc="lower center", bbox_to_anchor=(0.50, -0.062), ncol=4, frameon=False,
              fontsize=4.15, handlelength=0.95, handletextpad=0.22, columnspacing=0.55)


def main() -> None:
    res = compute_exact_paths_and_nulls()
    fig = plt.figure(figsize=(W_MM / 25.4, FIG_H_MM / 25.4), facecolor="white")

    # =========================================================================
    # ROW 1 (y=1.5..68.0 mm): PANEL a (Organic 110-Node Causal Backbone),
    #                         PANEL b (Shared-Axis 2D Threshold Phase Surface),
    #                         PANEL c (8x6 Counterfactual Repair Matrix + Marginal Bars)
    # =========================================================================
    panel_letter(fig, 2.5, 1.5, "a")
    ax_a = add_axes_mm(fig, 2.5, 2.0, 82.0, 61.5)
    draw_organic_causal_backbone(ax_a)

    # PANEL b: Shared-axis 2D Threshold Phase Surface (2-hop & 3-hop facets)
    panel_letter(fig, 88.0, 1.5, "b")
    ax_b1t = add_axes_mm(fig, 97.5, 6.2, 33.5, 24.5)  # 2-hop Grade I survival surface (5 x 7)
    ax_b1b = add_axes_mm(fig, 97.5, 34.2, 33.5, 24.5)  # 3-hop Grade I survival surface (5 x 7)

    cmap_ph = LinearSegmentedColormap.from_list("phase_blue", ["#F1F5F9", "#CBDCEB", "#6FA0C7", "#1B4670"])
    ml_grid, iv_grid = res["ml_grid"], res["iv_grid"]
    def_ci, def_ri = ml_grid.index(5), iv_grid.index(1)

    for ax_s, surf, vmax, tag_s, show_x in [
        (ax_b1t, res["surf2"], 40.0, "2-hop Gr. I (n/287)", False),
        (ax_b1b, res["surf3"], 12.0, "3-hop Gr. I (n/146)", True),
    ]:
        ax_s.imshow(surf, cmap=cmap_ph, vmin=0, vmax=vmax, aspect="auto", origin="lower")
        for ri in range(len(iv_grid)):
            for ci in range(len(ml_grid)):
                v = int(surf[ri, ci])
                # Crisp white cell grid
                ax_s.add_patch(Rectangle((ci - 0.5, ri - 0.5), 1.0, 1.0, facecolor="none", edgecolor="white", lw=0.8, zorder=3))
                tcol = "white" if v > 0.52 * vmax else (INK if v > 0 else "#94A3B8")
                ax_s.text(ci, ri, str(v), ha="center", va="center", fontsize=4.35,
                          fontweight="bold" if (ri == def_ri and ci == def_ci) or v > 0 else "normal",
                          color=tcol, zorder=5)
        # Highlight default (labs>=5, iv>=1) policy cell with crisp crimson frame!
        ax_s.add_patch(Rectangle((def_ci - 0.48, def_ri - 0.48), 0.96, 0.96,
                                 facecolor="none", edgecolor=RUST, lw=1.25, zorder=7))
        ax_s.set_yticks(range(len(iv_grid)))
        ax_s.set_yticklabels([f"≥{v}" for v in iv_grid], fontsize=4.4)
        ax_s.set_ylabel("Min in vivo", fontsize=4.75, labelpad=1.2)
        ax_s.set_xticks(range(len(ml_grid)))
        if show_x:
            ax_s.set_xticklabels([f"≥{v}" for v in ml_grid], fontsize=4.4)
            ax_s.set_xlabel("Min edge independent labs", fontsize=5.0, labelpad=1.3)
        else:
            ax_s.set_xticklabels([])
        ax_s.tick_params(length=0)
        for sp in ("top", "right", "bottom", "left"):
            ax_s.spines[sp].set_visible(False)
        ax_s.text(0.01, 1.02, tag_s, transform=ax_s.transAxes, ha="left", va="bottom",
                  fontsize=4.3, fontweight="bold", color=NAVY if not show_x else RUST)

    # PANEL c: 8x6 Counterfactual Repair Matrix + Top Marginal Bars (independent coordinate system!)
    panel_letter(fig, 134.5, 1.5, "c")
    ax_b2t = add_axes_mm(fig, 152.0, 6.2, 24.5, 8.6)
    ax_b2 = add_axes_mm(fig, 152.0, 15.8, 24.5, 36.2)

    edge_cols = [
        ("GSK3B", "NFE2L2"), ("SLC7A11", "GPX4"), ("ATF3", "SLC7A11"),
        ("BECN1", "SLC7A11"), ("OTUB1", "SLC7A11"), ("NFE2L2", "SLC40A1"),
    ]
    indiv_rec = [2, 1, 0, 0, 0, 0]
    ax_b2t.bar([0, 1], indiv_rec[:2], width=0.62, color=[TEAL, NAVY], edgecolor="white", lw=0.4, zorder=3)
    for xi, rv in enumerate(indiv_rec):
        ax_b2t.text(xi, rv + 0.18, str(rv), ha="center", va="bottom", fontsize=4.2,
                    fontweight="bold" if rv > 0 else "normal", color=TEAL if rv > 0 else MUTED)
    ax_b2t.plot([0.0, 0.0, 1.0, 1.0], [2.85, 3.3, 3.3, 2.85], color=TEAL, lw=0.7, zorder=5)
    ax_b2t.text(0.5, 3.4, "4/8 (4/146 all)", ha="center", va="bottom", fontsize=3.95, fontweight="bold", color=TEAL, clip_on=False)
    ax_b2t.text(3.7, 1.75, "0 each", ha="center", va="center", fontsize=4.15, style="italic", color=MUTED)
    ax_b2t.set_xlim(-0.5, 5.5); ax_b2t.set_ylim(0, 3.9); ax_b2t.set_xticks([]); ax_b2t.set_yticks([])
    for sp in ("top", "right", "left"):
        ax_b2t.spines[sp].set_visible(False)
    ax_b2t.spines["bottom"].set_color(SLATE_LT)

    path_rows = [
        ("GSK→NRF→GPX→F",   {("GSK3B", "NFE2L2")}, "pheno_rec"),
        ("GSK→NRF→SLC→F",   {("GSK3B", "NFE2L2")}, "pheno_rec"),
        ("NRF→SLC→GPX→F",   {("SLC7A11", "GPX4")}, "pheno_rec"),
        ("GSK→NRF→SLC→GPX", {("GSK3B", "NFE2L2"), ("SLC7A11", "GPX4")}, "mol_rec"),
        ("GSK→NRF→S40→F",   {("GSK3B", "NFE2L2"), ("NFE2L2", "SLC40A1")}, "unrec"),
        ("ATF→SLC→GPX→F",   {("ATF3", "SLC7A11"), ("SLC7A11", "GPX4")}, "unrec"),
        ("OTU→SLC→GPX→F",   {("OTUB1", "SLC7A11"), ("SLC7A11", "GPX4")}, "unrec"),
        ("BEC→SLC→GPX→F",   {("BECN1", "SLC7A11"), ("SLC7A11", "GPX4")}, "unrec"),
    ]
    short_e = ["GSK→NRF", "SLC→GPX", "ATF→SLC", "BEC→SLC", "OTU→SLC", "NRF→S40"]
    ax_b2.add_patch(Rectangle((-0.5, -0.5), 2.0, 8.0, facecolor="#EEF7F5", edgecolor="none", zorder=0))
    ax_b2.add_patch(Rectangle((-0.5, -0.5), 6.0, 4.0, facecolor="none", edgecolor=TEAL, lw=0.8, ls="--", zorder=5))
    for r_i, (_plbl, mset, kind) in enumerate(path_rows):
        for c_i, ec_pair in enumerate(edge_cols):
            ax_b2.add_patch(Rectangle((c_i - 0.5, r_i - 0.5), 1.0, 1.0, facecolor="none", edgecolor="#E6ECF2", lw=0.45, zorder=1))
            if ec_pair in mset:
                col_dot = TEAL if kind == "pheno_rec" else (NAVY if kind == "mol_rec" else RUST)
                ax_b2.scatter([c_i], [r_i], s=24, marker="s", color=col_dot, edgecolor="white", lw=0.4, zorder=4)
    ax_b2.axhline(3.5, color=TEAL, lw=0.8, ls="--", zorder=5)
    ax_b2.axvline(1.5, color=TEAL, lw=0.8, ls="-", zorder=5)
    ax_b2.set_xlim(-0.5, 5.5); ax_b2.set_ylim(7.5, -0.5)
    ax_b2.set_yticks(range(8)); ax_b2.set_yticklabels([x[0] for x in path_rows], fontsize=4.05)
    for idx_t, tlbl in enumerate(ax_b2.get_yticklabels()):
        if idx_t < 3:
            tlbl.set_color(TEAL); tlbl.set_fontweight("bold")
        elif idx_t == 3:
            tlbl.set_color(NAVY); tlbl.set_fontweight("bold")
    ax_b2.set_xticks(range(6))
    ax_b2.set_xticklabels(short_e, fontsize=4.05, rotation=40, ha="right", rotation_mode="anchor")
    ax_b2.tick_params(length=0)
    for sp in ("top", "right", "bottom", "left"):
        ax_b2.spines[sp].set_color(SLATE_LT); ax_b2.spines[sp].set_linewidth(0.45)

    # =========================================================================
    # ROW 2 (y=70.0..125.0 mm): PANEL d (898-Path 5-Grade Stacks),
    #                           PANEL e (Shared-Axis 5,000-Perm Null 1b Facets),
    #                           PANEL f (10,000-Perm Signed Null Density + Anomaly Ribbon),
    #                           PANEL g (10-Node Binomial 95% CI Funnel Plot)
    # =========================================================================
    panel_letter(fig, 2.5, 70.0, "d")
    ax_c1 = add_axes_mm(fig, 11.5, 76.0, 30.5, 42.5)   # 898 paths 5-grade paired composition

    panel_letter(fig, 44.8, 70.0, "e")
    ax_c2t = add_axes_mm(fig, 52.5, 76.0, 32.0, 20.2)  # Shared x=0..15 Null 1b: 2-hop facet
    ax_c2b = add_axes_mm(fig, 52.5, 98.3, 32.0, 20.2)  # Shared x=0..15 Null 1b: 3-hop facet

    grades_5 = ["I", "II", "III", "C", "Q"]
    g5_cols = [NAVY, TEAL, "#B6C3D0", AMBER, RUST]
    dens = [465.0, 287.0, 146.0]
    bw_c = 0.34
    for hi in range(3):
        for offset, st_dict in [(-bw_c / 2 - 0.02, res["stacks_node"][hi]), (bw_c / 2 + 0.02, res["stacks_joint"][hi])]:
            bot = 0.0
            for g, col in zip(grades_5, g5_cols):
                pct = 100.0 * st_dict[g] / dens[hi]
                ax_c1.bar(hi + offset, pct, bottom=bot, width=bw_c, color=col, edgecolor="white", lw=0.4,
                          label=f"Gr. {g}" if (hi == 0 and offset < 0) else None, zorder=3)
                bot += pct
        cq_pct = 100.0 * (res["stacks_node"][hi]["C"] + res["stacks_node"][hi]["Q"]) / dens[hi]
        ax_c1.text(hi, 102.0, f"C+Q {cq_pct:.0f}%", ha="center", va="bottom", fontsize=4.05, fontweight="bold", color="#8F510D")
    ax_c1.set_xticks([0, 1, 2])
    ax_c1.set_xticklabels(["1-hop\nN | J", "2-hop\nN | J", "3-hop\nN | J"], fontsize=4.5)
    ax_c1.set_xlim(-0.55, 2.55); ax_c1.set_ylim(0, 113)
    ax_c1.set_yticks([0, 25, 50, 75, 100])
    ax_c1.set_ylabel("All 898 paths (%)", fontsize=5.15, labelpad=1.2)
    ax_c1.legend(loc="lower center", bbox_to_anchor=(0.48, 1.015), ncol=5, frameon=False,
                 fontsize=3.95, handlelength=0.6, handletextpad=0.14, columnspacing=0.30)

    # 5,000-Permutation Empirical Null 1b: 2-hop (top) & 3-hop (bottom)
    n1b_2, n1b_3 = res["n1b_2"], res["n1b_3"]
    bins2 = np.arange(-0.5, 15.6, 1.0)
    h2, _ = np.histogram(n1b_2, bins=bins2, density=True)
    x2_c = np.arange(0, 16)
    ax_c2t.bar(x2_c, h2 * 100.0, width=0.78, color="#CBDCEB", edgecolor="white", lw=0.45, zorder=2)
    # Smooth Gaussian KDE overlay on 5,000-perm distribution
    xs_k2 = np.linspace(0, 15, 200)
    kde2 = gaussian_kde(n1b_2, bw_method=0.45)
    ax_c2t.plot(xs_k2, kde2(xs_k2) * 100.0, color=NAVY, lw=1.0, zorder=4)
    ax_c2t.axvspan(2, 11, facecolor="#E2EDF7", alpha=0.35, zorder=1)
    ax_c2t.axvline(4.0, color=RUST, lw=1.35, zorder=6)
    ax_c2t.annotate("Obs = 4\n(p = 0.26)", xy=(4.0, 17.5), xytext=(0.15, 19.5), ha="left", va="top",
                    fontsize=4.15, fontweight="bold", color=RUST, linespacing=1.04,
                    arrowprops=dict(arrowstyle="->", color=RUST, lw=0.6, shrinkA=1, shrinkB=1.5), zorder=8)
    ax_c2t.text(14.8, 19.2, f"2-hop null (5k)\nmean = {n1b_2.mean():.1f}", ha="right", va="top",
                fontsize=4.1, color=NAVY, linespacing=1.06)
    # Shared x-axis (-0.7 .. 15.2) across BOTH facets of Panel e so it reads as ONE cohesive faceted panel!
    ax_c2t.set_xlim(-0.7, 15.2); ax_c2t.set_ylim(0, 22.0)
    ax_c2t.set_xticks([0, 3, 6, 9, 12, 15]); ax_c2t.set_xticklabels([])
    ax_c2t.set_yticks([0, 10, 20])
    ax_c2t.set_ylabel("Perm. (%)", fontsize=4.65, labelpad=1.0)
    ax_c2t.yaxis.grid(True, color=GRID, lw=0.32, zorder=0)

    # Bottom facet of Panel e: 3-hop Null 1b on IDENTICAL x-axis (-0.7 .. 15.2)
    bins3 = np.arange(-0.5, 6.6, 1.0)
    h3, _ = np.histogram(n1b_3, bins=bins3, density=True)
    x3_c = np.arange(0, 7)
    ax_c2b.bar(x3_c, h3 * 100.0, width=0.78, color="#CBDCEB", edgecolor="white", lw=0.45, zorder=2)
    ax_c2b.bar([0], [h3[0] * 100.0], width=0.78, color=RUST, alpha=0.82, edgecolor="white", lw=0.45, zorder=4)
    ax_c2b.annotate("Obs = 0\n(75.5% null = 0)", xy=(0.0, h3[0] * 100.0), xytext=(2.4, 72.0), ha="left", va="center",
                    fontsize=4.1, fontweight="bold", color=RUST, linespacing=1.05,
                    arrowprops=dict(arrowstyle="->", color=RUST, lw=0.6, shrinkA=1, shrinkB=2.0), zorder=8)
    ax_c2b.text(11.4, 24.0, "Node\nonly (11)", ha="left", va="bottom", fontsize=3.85, color=SLATE, linespacing=1.02)
    ax_c2b.axvline(11.0, color=SLATE, ls="--", lw=0.85, zorder=3)
    ax_c2b.text(14.8, 86.0, "3-hop null (5k)", ha="right", va="top", fontsize=4.1, color=NAVY)
    ax_c2b.set_xlim(-0.7, 15.2); ax_c2b.set_ylim(0, 92.0)
    ax_c2b.set_xticks([0, 3, 6, 9, 12, 15]); ax_c2b.set_yticks([0, 40, 80])
    ax_c2b.set_ylabel("Perm. (%)", fontsize=4.65, labelpad=1.0)
    ax_c2b.set_xlabel("Joint Grade I surviving paths (n)", fontsize=4.95, labelpad=1.2)
    ax_c2b.yaxis.grid(True, color=GRID, lw=0.32, zorder=0)

    # PANEL f (LOCKED strictly to b's x=97.5..131.0!) & PANEL g (LOCKED strictly to c's letter/right rail 176.5!)
    panel_letter(fig, 88.0, 70.0, "f")
    ax_d1m = add_axes_mm(fig, 97.5, 75.5, 33.5, 6.2)   # Slim 25-chain mechanism + XORx2 ribbon (locked to b!)
    ax_d1 = add_axes_mm(fig, 97.5, 84.5, 33.5, 34.0)   # 10,000-perm null density (locked to b!)

    # Slim mechanism breakdown ribbon for 3-hop (112 chains: 86 OK, 15 C/Q, 8 IFFL, 2 Drug, 1 XORx2)
    segs = [(15, AMBER, "15 C/Q"), (8, PLUM, "8 IFFL"), (2, "#C95A42", "2 Drug"), (1, "#8F1D14", "1 XOR×2")]
    left_m = 0.0
    for val, col, lbl_m in segs:
        ax_d1m.barh(0, val, left=left_m, height=0.62, color=col, edgecolor="white", lw=0.5, zorder=3)
        if val >= 8:
            ax_d1m.text(left_m + val / 2.0, 0, lbl_m, ha="center", va="center", fontsize=3.9, fontweight="bold", color="white", zorder=5)
        left_m += val
    ax_d1m.text(26.6, 0.0, "2 Drug · 1 XOR×2", ha="left", va="center",
                fontsize=3.75, fontweight="bold", color="#8F1D14")
    ax_d1m.set_xlim(0, 42.0); ax_d1m.set_ylim(-0.55, 0.55)
    ax_d1m.set_xticks([]); ax_d1m.set_yticks([])
    for sp in ("top", "right", "bottom", "left"):
        ax_d1m.spines[sp].set_visible(False)
    ax_d1m.text(0.0, 0.58, "3-hop anomalies (25 + 1 XOR×2 / 112)", ha="left", va="bottom",
                fontsize=4.0, fontweight="bold", color=INK)

    # 10,000-Permutation Edge-Discordance Null Density (smooth KDE + histogram)
    perm_pct = res["perm_3h_pct"]
    xs_p = np.linspace(0, 36, 300)
    kde_p = gaussian_kde(perm_pct, bw_method=0.38)
    ys_p = kde_p(xs_p)
    ax_d1.hist(perm_pct, bins=np.arange(0, 36, 1.8), density=True, color="#D8E4F0", edgecolor="white", lw=0.35, alpha=0.85, zorder=2)
    ax_d1.fill_between(xs_p, 0, ys_p, color=NAVY, alpha=0.14, zorder=3)
    ax_d1.plot(xs_p, ys_p, color=NAVY, lw=1.05, zorder=4)

    # Key observed & sensitivity vertical markers!
    obs_2h, obs_3h = 100.0 * 12 / 148, 100.0 * 25 / 112
    loo_hmox, loo_nrf2 = 100.0 * 11 / 95, 100.0 * 9 / 44
    ym_d1 = ys_p.max() * 1.24
    ax_d1.axvline(obs_2h, color=TEAL, ls="--", lw=0.95, zorder=5)
    ax_d1.axvline(loo_hmox, color=AMBER, ls=":", lw=1.05, zorder=5)
    ax_d1.axvline(loo_nrf2, color=SLATE, ls=":", lw=0.95, zorder=5)
    ax_d1.text(loo_nrf2 - 0.5, ym_d1 * 0.88, "−NFE2L2", ha="right", va="top", fontsize=3.7, color=SLATE, rotation=90)
    ax_d1.axvline(15.1, color=NAVY, ls="--", lw=0.8, alpha=0.75, zorder=4)
    ax_d1.axvline(obs_3h, color=RUST, ls="-", lw=1.45, zorder=6)

    ax_d1.text(obs_2h - 0.6, ym_d1 * 0.96, "2h\n8.1%", ha="right", va="top", fontsize=4.0, fontweight="bold", color=TEAL, linespacing=1.0)
    ax_d1.text(loo_hmox + 0.55, ym_d1 * 0.96, "−HMOX1\n11.6%", ha="left", va="top", fontsize=3.8, color="#9A600C", linespacing=1.0)
    ax_d1.text(obs_3h + 0.8, ym_d1 * 0.96, "3h obs.\n22.3%\np=0.19\nBS p=0.28", ha="left", va="top",
               fontsize=4.0, fontweight="bold", color=RUST, linespacing=1.06)
    ax_d1.text(15.1, ym_d1 * 0.16, "10k null\n15.1%", ha="center", va="center", fontsize=3.85, color=NAVY,
               bbox=dict(facecolor="white", alpha=0.76, edgecolor="none", pad=0.12), zorder=7)
    ax_d1.set_xlim(0, 35.0); ax_d1.set_ylim(0, ym_d1)
    ax_d1.set_xticks([0, 10, 20, 30]); ax_d1.set_yticks([])
    ax_d1.set_ylabel("Null density", fontsize=4.9, labelpad=1.4)
    ax_d1.set_xlabel("Signed discordance (%)", fontsize=4.95, labelpad=1.2)
    ax_d1.spines["left"].set_visible(False)

    # PANEL g: ALL 10 Middle Nodes Binomial 95% Wilson CI Funnel Plot (locked letter to c's 134.5 & right=176.5!)
    panel_letter(fig, 134.5, 70.0, "g")
    ax_d2 = add_axes_mm(fig, 146.8, 76.0, 29.7, 42.5)
    p0 = 25.0 / 112.0
    n_curve = np.geomspace(0.9, 88.0, 220)
    lo_95 = np.array([wilson_ci_pct(p0 * nv, nv, 1.959964)[0] for nv in n_curve])
    hi_95 = np.array([wilson_ci_pct(p0 * nv, nv, 1.959964)[1] for nv in n_curve])
    lo_80 = np.array([wilson_ci_pct(p0 * nv, nv, 1.281552)[0] for nv in n_curve])
    hi_80 = np.array([wilson_ci_pct(p0 * nv, nv, 1.281552)[1] for nv in n_curve])

    ax_d2.fill_between(n_curve, lo_95, hi_95, color="#DCE7F3", alpha=0.65, label="95% funnel", zorder=1)
    ax_d2.fill_between(n_curve, lo_80, hi_80, color="#BBD1E7", alpha=0.45, zorder=2)
    ax_d2.plot(n_curve, lo_95, color="#8AA6C1", lw=0.65, ls="--", zorder=3)
    ax_d2.plot(n_curve, hi_95, color="#8AA6C1", lw=0.65, ls="--", zorder=3)
    ax_d2.axhline(100.0 * p0, color=RUST, ls="--", lw=0.85, zorder=3)

    # Plot ALL 10 middle nodes honestly (112 total chains!)
    # Slight jitter ONLY for exact overlapping small-n zero points (TP53/autophagy at (2,0); SCD/SIRT1 at (1,0))
    j_map = {"TP53": (1.92, 0.0), "autophagy": (2.15, 0.0), "SCD": (0.94, 0.0), "SIRT1": (1.08, 0.0)}
    for nm, k_par, tot_n, rate in res["all_mids"]:
        xv, yv = j_map.get(nm, (float(tot_n), float(rate)))
        if nm == "NFE2L2":
            col, sz, zord = PLUM, 44, 7
        elif nm in ("HMOX1", "LCN2"):
            col, sz, zord = AMBER, 28 if nm == "HMOX1" else 22, 7
        elif nm == "SLC7A11":
            col, sz, zord = TEAL, 34, 7
        else:
            col, sz, zord = SLATE, 16, 5
        ax_d2.scatter([xv], [yv], s=sz, facecolor=col, edgecolor="white", lw=0.55, zorder=zord)

    # Crisp non-overlapping labels on key biological nodes + honest small-n note
    ax_d2.annotate("NFE2L2\n15/66", xy=(66, 22.7), xytext=(52, 46.0), ha="center", va="bottom",
                   fontsize=4.05, fontweight="bold", color=PLUM, linespacing=1.02,
                   arrowprops=dict(arrowstyle="-", color=PLUM, lw=0.45, shrinkA=1, shrinkB=3.5), zorder=9)
    ax_d2.annotate("SLC7A11\n2/26", xy=(26, 7.7), xytext=(11.5, 13.5), ha="center", va="center",
                   fontsize=4.0, fontweight="bold", color=TEAL, linespacing=1.02,
                   arrowprops=dict(arrowstyle="-", color=TEAL, lw=0.45, shrinkA=1, shrinkB=3.2), zorder=9)
    ax_d2.annotate("HMOX1\n4/6", xy=(6, 66.7), xytext=(11.5, 74.0), ha="left", va="center",
                   fontsize=4.05, fontweight="bold", color="#9A600C", linespacing=1.02,
                   arrowprops=dict(arrowstyle="-", color="#9A600C", lw=0.45, shrinkA=1, shrinkB=2.8), zorder=9)
    ax_d2.annotate("LCN2 (3/3)", xy=(3, 100.0), xytext=(5.2, 99.5), ha="left", va="center",
                   fontsize=3.9, color="#9A600C",
                   arrowprops=dict(arrowstyle="-", color="#9A600C", lw=0.4, shrinkA=1, shrinkB=2.5), zorder=9)
    ax_d2.text(1.12, 94.0, "CHAC1\n(1/1)", ha="left", va="top", fontsize=3.65, color=MUTED, linespacing=0.98)
    ax_d2.text(1.05, 8.0, "5 hubs\n(0/1–4)", ha="left", va="bottom", fontsize=3.65, color=MUTED, linespacing=0.98)
    ax_d2.text(0.88, 25.0, "22.3%", ha="left", va="bottom", fontsize=3.85, fontweight="bold", color=RUST)

    ax_d2.set_xscale("log")
    ax_d2.set_xlim(0.78, 92.0); ax_d2.set_ylim(-6.5, 108.5)
    ax_d2.set_xticks([1, 3, 10, 30, 66]); ax_d2.set_xticklabels(["1", "3", "10", "30", "66"], fontsize=4.35)
    ax_d2.set_yticks([0, 25, 50, 75, 100])
    ax_d2.set_xlabel("Middle-node exposure (n, log)", fontsize=4.85, labelpad=1.2)
    ax_d2.set_ylabel("3-hop discordance (%)", fontsize=4.85, labelpad=1.0)
    ax_d2.yaxis.grid(True, color=GRID, lw=0.32, zorder=0)
    ax_d2.legend(loc="upper right", frameon=False, fontsize=3.9, handlelength=0.9, handletextpad=0.25)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        for ext in ("pdf", "png"):
            fig.savefig(OUT_DIR / f"Figure3.{ext}", dpi=600, facecolor="white")
        gw = [str(w.message) for w in caught if "glyph" in str(w.message).lower() or "missing from" in str(w.message).lower()]
    plt.close(fig)
    print(f"Saved v15.9 Figure3.{{pdf,png}} (180 x {FIG_H_MM:.0f} mm; 7 panels a-g; glyph_warnings={len(gw)})")
    print(f"Null 1b check: 2h mean={n1b_2.mean():.2f}, 3h zero-frac={100*(n1b_3==0).mean():.1f}% | Signed 10k mean={perm_pct.mean():.2f}%")


if __name__ == "__main__":
    main()
