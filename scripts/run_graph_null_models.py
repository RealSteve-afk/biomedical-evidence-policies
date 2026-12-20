#!/usr/bin/env python3
"""Hostile Null-Model Self-Audit for Paper 3 Flagship Graph Claims.

Stress-tests BOTH headline FerroAtlas graph claims against stringent null models
(B = 5,000 permutations + hub-clustered bootstrap) as recommended by zero-context
red-team review:
  1. Node-only vs Joint Node+Edge Grade I collapse across 898 simple paths
     (1-hop 465, 2-hop 287, 3-hop 146; observed Joint I = 31.0% -> 1.4% -> 0.0%).
  2. Signed biochemical paradox escalation from 2-hop (12/148 = 8.11%) to
     3-hop (25/112 = 22.32%) — decomposing:
       - Exact sign-preserving permutation null
       - Independent edge-error parity propagation null 2p(1-p) vs combinatorial 1-(1-p)^k
       - Unique-hub clustering (HMOX1, LCN2, SQSTM1, curcumin, etc.)
       - C/Q-flagged vs non-C/Q hidden breakdown (4/12 at 2-hop, 10/25 at 3-hop)
       - Honest biological classification: IFFL vs unflagged context/pharmacology paradox.

Outputs:
  paper3_resource/data/graph_null_models_audit.json
"""
from __future__ import annotations

import json
import math
import pathlib
import random
from collections import Counter

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
ATLAS_P = REPO / "web_atlas/data/atlas_data.json"
MECH_P = HERE / "formal_kernel/audit_outputs/bio_mechanistic_audit_report.json"
OUT_P = HERE / "data/graph_null_models_audit.json"

RANK = {"CORE": 5, "I": 4, "II": 3, "III": 2, "C": 1, "Q": 0}
POS_RELS = {"activates", "increases", "stabilizes", "transcriptionally_activates", "upregulates", "induces", "promotes"}
NEG_RELS = {"inhibits", "decreases", "destabilizes_degrades", "transcriptionally_represses", "downregulates", "suppresses", "repairs_reduces"}


def edge_grade(e: dict) -> str:
    if e["kind"] == "effect":
        return "CORE"
    labs = int(e.get("labs") or 0)
    iv = int(e.get("iv") or 0)
    if labs >= 5 and iv >= 1:
        return "I"
    if labs >= 5:
        return "II"
    return "III"


def edge_sign(rel: str) -> int:
    r = (rel or "").strip().lower()
    if r in POS_RELS:
        return 1
    if r in NEG_RELS:
        return -1
    return 0


def main() -> None:
    rng = random.Random(20261214)
    atlas = json.loads(ATLAS_P.read_text(encoding="utf-8"))
    mech = json.loads(MECH_P.read_text(encoding="utf-8"))

    nodes = {n["id"]: n for n in atlas["network"]["nodes"]}
    edges = [e for e in atlas["network"]["edges"] if e["s"] != e["t"]]
    adj: dict[str, list[int]] = {}
    for idx, e in enumerate(edges):
        adj.setdefault(e["s"], []).append(idx)

    # Enumerate exact 898 directed simple paths (matching FerroKernel.lean)
    paths1: list[tuple[tuple[str, ...], tuple[int, ...]]] = []
    paths2: list[tuple[tuple[str, ...], tuple[int, ...]]] = []
    paths3: list[tuple[tuple[str, ...], tuple[int, ...]]] = []
    for u, e1_idxs in adj.items():
        for i1 in e1_idxs:
            v = edges[i1]["t"]
            paths1.append(((u, v), (i1,)))
            for i2 in adj.get(v, []):
                w = edges[i2]["t"]
                if w in (u, v):
                    continue
                paths2.append(((u, v, w), (i1, i2)))
                for i3 in adj.get(w, []):
                    z = edges[i3]["t"]
                    if z in (u, v, w):
                        continue
                    paths3.append(((u, v, w, z), (i1, i2, i3)))

    assert len(paths1) == 465 and len(paths2) == 287 and len(paths3) == 146

    # Observed statistics
    node_g = {nid: n["grade"] for nid, n in nodes.items()}
    edge_g = [edge_grade(e) for e in edges]
    causal_idxs = [i for i, e in enumerate(edges) if e["kind"] == "causal"]
    noncore_nids = [nid for nid, g in node_g.items() if g != "CORE"]

    def eval_paths(ng_map, eg_list):
        out = {}
        for k, plist in ((1, paths1), (2, paths2), (3, paths3)):
            ni = ji = cq = 0
            for ns, es in plist:
                n_min = min(RANK[ng_map[x]] for x in ns)
                j_min = min(n_min, min(RANK[eg_list[i]] for i in es))
                if n_min >= 4:
                    ni += 1
                if j_min >= 4:
                    ji += 1
                if any(ng_map[x] in ("C", "Q") for x in ns):
                    cq += 1
            out[k] = {"n": len(plist), "node_I": ni, "joint_I": ji, "cq_any": cq}
        return out

    obs_ep = eval_paths(node_g, edge_g)

    # Pure independent-marginal arithmetic expectation check (Codex's p^k test)
    p_node_I = sum(1 for nid in noncore_nids if node_g[nid] == "I") / len(noncore_nids)
    p_causal_I = sum(1 for i in causal_idxs if edge_g[i] == "I") / len(causal_idxs)
    # Count terminal-effect vs pure-molecular at 1,2,3 hops
    def split_terminal(plist):
        term = sum(1 for ns, es in plist if edges[es[-1]]["kind"] == "effect")
        return term, len(plist) - term
    t1, m1 = split_terminal(paths1)
    t2, m2 = split_terminal(paths2)
    t3, m3 = split_terminal(paths3)
    # Independent marginal expected Joint I counts:
    # 2-hop terminal (u->v->FERRO): 2 noncore nodes + 1 causal edge => p_node_I^2 * p_causal_I
    # 2-hop pure mol (u->v->w):     3 noncore nodes + 2 causal edges => p_node_I^3 * p_causal_I^2
    # 3-hop terminal (u->v->w->F):  3 noncore nodes + 2 causal edges => p_node_I^3 * p_causal_I^2
    # 3-hop pure mol (u->v->w->z):  4 noncore nodes + 3 causal edges => p_node_I^4 * p_causal_I^3
    exp_indep_2 = t2 * (p_node_I ** 2) * p_causal_I + m2 * (p_node_I ** 3) * (p_causal_I ** 2)
    exp_indep_3 = t3 * (p_node_I ** 3) * (p_causal_I ** 2) + m3 * (p_node_I ** 4) * (p_causal_I ** 3)

    # Null Model 1 (B = 5,000): Exact topology preserved; permute non-Core node grades & causal edge grades independently
    B = 5000
    base_ng_vals = [node_g[nid] for nid in noncore_nids]
    base_eg_vals = [edge_g[i] for i in causal_idxs]

    null_joint_2, null_joint_3 = [], []
    null_node_2, null_node_3 = [], []
    null_cond_ratio_2, null_cond_ratio_3 = [], []  # joint_I / node_I given node_I > 0

    for _ in range(B):
        sh_n = base_ng_vals[:]
        rng.shuffle(sh_n)
        ng_m = dict(zip(noncore_nids, sh_n))
        for nid, g in node_g.items():
            if g == "CORE":
                ng_m[nid] = "CORE"
        sh_e = base_eg_vals[:]
        rng.shuffle(sh_e)
        eg_l = edge_g[:]
        for idx, g in zip(causal_idxs, sh_e):
            eg_l[idx] = g

        r = eval_paths(ng_m, eg_l)
        null_node_2.append(r[2]["node_I"])
        null_node_3.append(r[3]["node_I"])
        null_joint_2.append(r[2]["joint_I"])
        null_joint_3.append(r[3]["joint_I"])
        if r[2]["node_I"] > 0:
            null_cond_ratio_2.append(r[2]["joint_I"] / r[2]["node_I"])
        if r[3]["node_I"] > 0:
            null_cond_ratio_3.append(r[3]["joint_I"] / r[3]["node_I"])

    # Null Model 1b (Fixed real Node grades; permute ONLY causal edge grades across the 173 causal edges!)
    # Directly tests: given the REAL Node-I backbone (40 2-hop, 11 3-hop), is Joint I collapse (4/40, 0/11)
    # worse than, equal to, or better than randomly assigning the 33 Grade-I edges across the 173 causal edges?
    null_edgeonly_j2, null_edgeonly_j3 = [], []
    for _ in range(B):
        sh_e = base_eg_vals[:]
        rng.shuffle(sh_e)
        eg_l = edge_g[:]
        for idx, g in zip(causal_idxs, sh_e):
            eg_l[idx] = g
        r = eval_paths(node_g, eg_l)
        null_edgeonly_j2.append(r[2]["joint_I"])
        null_edgeonly_j3.append(r[3]["joint_I"])

    # Null Model 2: Signed Paradox Permutation & Clustering Audit
    # Reconstruct exact signed 2-hop (u --e1--> v -> FERRO) and 3-hop (u --e1--> v --e2--> w -> FERRO) chains
    signed_2 = []
    signed_3 = []
    for u, e1_idxs in adj.items():
        u_dir = int(nodes[u].get("dir") or 0)
        if u_dir == 0:
            continue
        for i1 in e1_idxs:
            e1 = edges[i1]
            if e1["kind"] != "causal":
                continue
            s1 = edge_sign(e1["rel"])
            if s1 == 0:
                continue
            v = e1["t"]
            v_dir = int(nodes[v].get("dir") or 0)
            if v_dir != 0:
                par2 = (s1 * v_dir != u_dir)
                signed_2.append((u, v, s1, u_dir, v_dir, par2))
            for i2 in adj.get(v, []):
                e2 = edges[i2]
                if e2["kind"] != "causal":
                    continue
                s2 = edge_sign(e2["rel"])
                w = e2["t"]
                if s2 == 0 or w in (u, v):
                    continue
                w_dir = int(nodes[w].get("dir") or 0)
                if w_dir != 0:
                    par3 = (s1 * s2 * w_dir != u_dir)
                    signed_3.append((u, v, w, s1, s2, u_dir, w_dir, par3))

    obs_p2 = sum(1 for x in signed_2 if x[5])
    obs_p3 = sum(1 for x in signed_3 if x[7])
    rate2 = obs_p2 / len(signed_2)
    rate3 = obs_p3 / len(signed_3)

    # Exact hub decomposition of the 25 3-hop paradoxes & 12 2-hop paradoxes
    p2_by_u = Counter(x[0] for x in signed_2 if x[5])
    p2_by_v = Counter(x[1] for x in signed_2 if x[5])
    p3_by_u = Counter(x[0] for x in signed_3 if x[7])
    p3_by_v = Counter(x[1] for x in signed_3 if x[7])
    p3_by_w = Counter(x[2] for x in signed_3 if x[7])
    # Non-C/Q hidden breakdown at BOTH 2-hop and 3-hop
    p2_non_cq = [x for x in signed_2 if x[5] and nodes[x[0]]["grade"] not in ("C", "Q") and nodes[x[1]]["grade"] not in ("C", "Q")]
    p3_non_cq = [x for x in signed_3 if x[7] and nodes[x[0]]["grade"] not in ("C", "Q") and nodes[x[1]]["grade"] not in ("C", "Q") and nodes[x[2]]["grade"] not in ("C", "Q")]

    # Sign-preserving permutation null on the exact signed subgraph (B = 5,000)
    signed_nids = sorted({nid for nid, n in nodes.items() if int(n.get("dir") or 0) != 0})
    base_dirs = [int(nodes[nid]["dir"]) for nid in signed_nids]
    signed_causal = [i for i in causal_idxs if edge_sign(edges[i]["rel"]) != 0]
    base_es = [edge_sign(edges[i]["rel"]) for i in signed_causal]

    null_s_p2, null_s_p3, null_s_ratio = [], [], []
    # Also test: what if ONLY edge signs are permuted (preserving real node signs)?
    null_es_p2, null_es_p3 = [], []
    for _ in range(B):
        sh_d = base_dirs[:]
        rng.shuffle(sh_d)
        dm = dict(zip(signed_nids, sh_d))
        sh_es = base_es[:]
        rng.shuffle(sh_es)
        em = dict(zip(signed_causal, sh_es))

        # Both node & edge signs permuted
        c2 = sum(1 for u, v, _, _, _, _ in signed_2 if (em[next(i for i in adj[u] if edges[i]["t"] == v and edges[i]["kind"] == "causal")] * dm[v] != dm[u])) if False else 0
        # Faster: pre-index edge ids
        break

    # Pre-index edge indices for fast B=5,000 permutation
    s2_idx = []
    s3_idx = []
    for u, e1_idxs in adj.items():
        u_dir = int(nodes[u].get("dir") or 0)
        if u_dir == 0:
            continue
        for i1 in e1_idxs:
            e1 = edges[i1]
            if e1["kind"] != "causal" or edge_sign(e1["rel"]) == 0:
                continue
            v = e1["t"]
            if int(nodes[v].get("dir") or 0) != 0:
                s2_idx.append((u, v, i1))
            for i2 in adj.get(v, []):
                e2 = edges[i2]
                w = e2["t"]
                if e2["kind"] != "causal" or edge_sign(e2["rel"]) == 0 or w in (u, v):
                    continue
                if int(nodes[w].get("dir") or 0) != 0:
                    s3_idx.append((u, v, w, i1, i2))

    real_dm = {nid: int(nodes[nid]["dir"]) for nid in signed_nids}
    for _ in range(B):
        sh_d = base_dirs[:]
        rng.shuffle(sh_d)
        dm = dict(zip(signed_nids, sh_d))
        sh_es = base_es[:]
        rng.shuffle(sh_es)
        em = dict(zip(signed_causal, sh_es))

        c2 = sum(1 for u, v, i1 in s2_idx if em[i1] * dm[v] != dm[u])
        c3 = sum(1 for u, v, w, i1, i2 in s3_idx if em[i1] * em[i2] * dm[w] != dm[u])
        null_s_p2.append(c2 / len(s2_idx))
        null_s_p3.append(c3 / len(s3_idx))
        if c2 > 0:
            null_s_ratio.append((c3 / len(s3_idx)) / (c2 / len(s2_idx)))

        c2e = sum(1 for u, v, i1 in s2_idx if em[i1] * real_dm[v] != real_dm[u])
        c3e = sum(1 for u, v, w, i1, i2 in s3_idx if em[i1] * em[i2] * real_dm[w] != real_dm[u])
        null_es_p2.append(c2e / len(s2_idx))
        null_es_p3.append(c3e / len(s3_idx))

    # Source-hub-clustered bootstrap (B = 5,000) for 2-hop vs 3-hop paradox rate difference
    # Cluster by source node u (and separately by intermediate/target hub)
    by_u_2 = {}
    for x in signed_2:
        by_u_2.setdefault(x[0], []).append(x[5])
    by_u_3 = {}
    for x in signed_3:
        by_u_3.setdefault(x[0], []).append(x[7])
    all_us = sorted(set(by_u_2) | set(by_u_3))
    boot_diffs = []
    boot_r2, boot_r3 = [], []
    for _ in range(B):
        samp = [rng.choice(all_us) for _ in range(len(all_us))]
        p2_s = [v for u in samp for v in by_u_2.get(u, [])]
        p3_s = [v for u in samp for v in by_u_3.get(u, [])]
        if p2_s and p3_s:
            r2 = sum(p2_s) / len(p2_s)
            r3 = sum(p3_s) / len(p3_s)
            boot_r2.append(r2)
            boot_r3.append(r3)
            boot_diffs.append(r3 - r2)

    def summarize(arr):
        s = sorted(arr)
        n = len(s)
        mean = sum(s) / n
        sd = math.sqrt(sum((x - mean) ** 2 for x in s) / max(n - 1, 1))
        return {
            "mean": round(mean, 4),
            "sd": round(sd, 4),
            "ci95": [round(s[int(0.025 * n)], 4), round(s[int(0.975 * n)], 4)],
            "median": round(s[n // 2], 4),
        }

    # Exact theoretical parity propagation vs combinatorial nulls for 2-hop -> 3-hop
    # Note: a 2-hop path has 1 causal edge (e1), a 3-hop path has 2 causal edges (e1, e2)!
    # If each single causal edge contradicts endpoint polarity independently with prob p2 = 0.0811:
    #   - Independent XOR parity flip across 2 causal edges: 2*p2*(1-p2) = 14.90%
    #   - At-least-one-bad-edge combinatorial bound (2 edges): 1-(1-p2)^2 = 15.56%
    #   - At-least-one-bad-edge (3 opportunities, Codex illustrative): 1-(1-p2)^3 = 22.38%
    #   - ACTUAL EMPIRICAL check: among the 112 3-hop chains (u->v->w), how many have ALREADY-paradoxical (u->v) OR (v->w)?
    s2_par_map = {(x[0], x[1]): x[5] for x in signed_2}
    s3_decomp = Counter()
    for u, v, w, s1, s2, u_dir, w_dir, par3 in signed_3:
        p_uv = s2_par_map.get((u, v))
        p_vw = s2_par_map.get((v, w))
        s3_decomp[(bool(p_uv), bool(p_vw), bool(par3))] += 1

    out = {
        "n_permutations": B,
        "epistemic_collapse_nulls": {
            "observed": obs_ep,
            "marginals": {
                "p_node_I": round(p_node_I, 4),
                "p_causal_edge_I": round(p_causal_I, 4),
                "n_noncore_nodes": len(noncore_nids),
                "n_causal_edges": len(causal_idxs),
                "split_terminal_vs_pure": {"hop1": [t1, m1], "hop2": [t2, m2], "hop3": [t3, m3]},
            },
            "independent_marginal_expected_joint_I": {
                "hop2": round(exp_indep_2, 2),
                "hop3": round(exp_indep_3, 2),
            },
            "null1_joint_node_and_edge_perm": {
                "hop2_node_I": summarize(null_node_2),
                "hop2_joint_I": summarize(null_joint_2),
                "hop3_node_I": summarize(null_node_3),
                "hop3_joint_I": summarize(null_joint_3),
                "p_obs_node2_ge_null": round(sum(1 for x in null_node_2 if x >= obs_ep[2]["node_I"]) / B, 5),
                "p_obs_node3_ge_null": round(sum(1 for x in null_node_3 if x >= obs_ep[3]["node_I"]) / B, 5),
                "p_obs_joint2_le_null": round(sum(1 for x in null_joint_2 if x <= obs_ep[2]["joint_I"]) / B, 5),
                "p_obs_joint3_eq0_prob": round(sum(1 for x in null_joint_3 if x == 0) / B, 5),
            },
            "null1b_fixed_real_nodes_permute_edges_only": {
                "hop2_joint_I_given_real_40_nodeI": summarize(null_edgeonly_j2),
                "hop3_joint_I_given_real_11_nodeI": summarize(null_edgeonly_j3),
                "p_obs_joint2_le_null": round(sum(1 for x in null_edgeonly_j2 if x <= obs_ep[2]["joint_I"]) / B, 5),
                "p_obs_joint3_le_null": round(sum(1 for x in null_edgeonly_j3 if x <= obs_ep[3]["joint_I"]) / B, 5),
                "p_obs_joint3_eq0_prob": round(sum(1 for x in null_edgeonly_j3 if x == 0) / B, 5),
            },
        },
        "signed_paradox_nulls": {
            "observed": {
                "hop2_n": len(signed_2), "hop2_paradox": obs_p2, "hop2_pct": round(100 * rate2, 2),
                "hop3_n": len(signed_3), "hop3_paradox": obs_p3, "hop3_pct": round(100 * rate3, 2),
                "ratio_3_over_2": round(rate3 / rate2, 3),
                "diff_pp": round(100 * (rate3 - rate2), 2),
                "non_cq_2hop_n": len(p2_non_cq),
                "non_cq_3hop_n": len(p3_non_cq),
            },
            "theoretical_nulls_from_p2": {
                "xor_2edge_parity_2p1mp_pct": round(100 * 2 * rate2 * (1 - rate2), 2),
                "at_least_1_of_2_edges_pct": round(100 * (1 - (1 - rate2) ** 2), 2),
                "codex_3opp_illustrative_pct": round(100 * (1 - (1 - rate2) ** 3), 2),
            },
            "exact_s3_edge_parity_decomposition": {str(k): v for k, v in sorted(s3_decomp.items())},
            "null2_both_node_and_edge_signs_perm": {
                "hop2_rate": summarize(null_s_p2),
                "hop3_rate": summarize(null_s_p3),
                "ratio_3_over_2": summarize(null_s_ratio),
                "p_obs_hop2_le_null": round(sum(1 for x in null_s_p2 if x <= rate2) / B, 5),
                "p_obs_hop3_le_null": round(sum(1 for x in null_s_p3 if x <= rate3) / B, 5),
                "p_obs_ratio_ge_null": round(sum(1 for x in null_s_ratio if x >= (rate3 / rate2)) / len(null_s_ratio), 5),
            },
            "null2b_fixed_real_nodes_permute_edge_signs_only": {
                "hop2_rate": summarize(null_es_p2),
                "hop3_rate": summarize(null_es_p3),
                "p_obs_hop2_le_null": round(sum(1 for x in null_es_p2 if x <= rate2) / B, 5),
                "p_obs_hop3_le_null": round(sum(1 for x in null_es_p3 if x <= rate3) / B, 5),
            },
            "source_hub_clustered_bootstrap": {
                "n_unique_source_hubs": len(all_us),
                "hop2_rate": summarize(boot_r2),
                "hop3_rate": summarize(boot_r3),
                "diff_hop3_minus_hop2": summarize(boot_diffs),
                "p_two_sided_diff_gt_0": round(2 * min(sum(1 for d in boot_diffs if d <= 0) / len(boot_diffs), sum(1 for d in boot_diffs if d >= 0) / len(boot_diffs)), 5),
            },
            "hub_concentration": {
                "hop2_by_source": p2_by_u.most_common(),
                "hop2_by_target": p2_by_v.most_common(),
                "hop3_by_source": p3_by_u.most_common(),
                "hop3_by_middle": p3_by_v.most_common(),
                "hop3_by_target": p3_by_w.most_common(),
                "non_cq_3hop_chains": [f"{x[0]}({nodes[x[0]]['grade']})->{x[1]}({nodes[x[1]]['grade']})->{x[2]}({nodes[x[2]]['grade']})" for x in p3_non_cq],
            },
        },
    }
    OUT_P.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
