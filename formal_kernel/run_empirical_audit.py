#!/usr/bin/env python3
"""Empirical Stress-Test Bridge: Feeds real Batch 1 (1,923 C+D domain records, domain-keyed)
& real FerroAtlas 484-node exported main network into the compiled native Lean 4 binary
(`ferro_audit`), asserting schema integrity and exporting structured per-tier & per-hop JSON.
"""
from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(REPO / "paper3_resource" / "llm_audit_v2"))

from schema_v2 import DOMAIN_PRIMARY_RESCUES, ORTHOGONAL_CONTROL_FAMILIES  # noqa: E402

BIN = HERE / ".lake" / "build" / "bin" / "ferro_audit"
BATCH1_P = REPO / "paper3_resource/data/llm_audit_v2/batch1_cd_verified_v2.jsonl"
ATLAS_P = REPO / "web_atlas/data/atlas_data.json"
TMP_OUT = HERE / "audit_outputs"
TMP_OUT.mkdir(parents=True, exist_ok=True)

NON_INHIBITOR_ASSAY_RE = re.compile(
    r"(\btunel\b|annexin|\bihc\b|immunofluorescen|western\s+blot|staining|\bassay\b|\bkit\b|"
    r"cleaved[-\s]?caspase|gpx4_dlat|propidium\s+iodide|\bpi\s+stain)",
    re.I,
)
EXPLICIT_INHIBITOR_RE = re.compile(
    r"(inhibitor|blocker|antagonist|z-?vad|ac-?devd|ac-?yvad|q-?vd|emricasan|"
    r"nec-?1|necrostatin|gsk872|nsa\b|necrosulfonamide|vx-?765|mcc950|disulfiram|"
    r"3-?ma\b|3-methyladenine|bafilomycin|chloroquine|\bcq\b|spautin|"
    r"fer-?1|ferrostatin|lip-?1|liproxstatin|\bdfo\b|deferoxamine|desferrioxamine|"
    r"deferiprone|deferasirox|\bttm\b|attm|tetrathiomolybdate|\bbcs\b|bathocuproine|"
    r"teta\b|trientine|methanobactin|\bsb2\b|\btcep\b|\bdtt\b|dithiothreitol|"
    r"2-?me\b|beta-?me\b|beta-?mercaptoethanol|penicillamine)",
    re.I,
)


def norm(s: str | None) -> str:
    b = re.sub(r"\s+", " ", (s or "").strip().lower())
    return b.replace("β", "beta").replace("α", "alpha").replace("‐", "-").replace("–", "-").replace("—", "-")


def is_valid_primary(domain: str, agent_blob: str) -> bool:
    b = norm(agent_blob)
    if NON_INHIBITOR_ASSAY_RE.search(b) and not EXPLICIT_INHIBITOR_RE.search(b):
        return False
    vocab = {norm(tok) for tok in DOMAIN_PRIMARY_RESCUES.get(domain, set())}
    if any(tok and tok in b for tok in vocab):
        return True
    if domain == "C" and re.search(
        r"(copper\s+chelat|cu\s+chelat|\bteta\b|trientine|d-penicillamine|penicillamine|methanobactin|\bsb2\b)",
        b,
    ):
        return True
    if domain == "D" and re.search(
        r"(reducing\s+agent|disulfide\s+reduc|thiol\s+reduc|beta-me\b|beta-mercaptoethanol|d-penicillamine|penicillamine)",
        b,
    ):
        return True
    return False


def is_valid_orth(domain: str, agent_blob: str) -> bool:
    b = norm(agent_blob)
    # Never accept pure staining/readout kits (e.g., TUNEL apoptosis assay, IHC markers) as orthogonal blockers!
    if NON_INHIBITOR_ASSAY_RE.search(b) and not EXPLICIT_INHIBITOR_RE.search(b):
        return False
    allowed = set()
    for fam, agents in ORTHOGONAL_CONTROL_FAMILIES.items():
        if domain == "F" and fam == "ferroptosis":
            continue
        allowed.update(norm(tok) for tok in agents)
    # Cross-domain competing RCD blockers (C <-> D mutual orthogonal controls!)
    if domain != "C":
        allowed.update(norm(tok) for tok in DOMAIN_PRIMARY_RESCUES.get("C", set()))
        allowed.update({"methanobactin", "tetrathiomolybdate", "attm", "ttm", "bcs", "bathocuproine", "trientine"})
    if domain != "D":
        allowed.update(norm(tok) for tok in DOMAIN_PRIMARY_RESCUES.get("D", set()))
        allowed.update({"tcep", "dtt", "dithiothreitol", "2-me", "beta-me", "beta-mercaptoethanol"})
    if any(tok and tok in b for tok in allowed):
        return True
    # Only accept generic pathway wording when paired with inhibitor/blocker/knockout/antagonist semantics
    if re.search(r"(caspase|ripk[13]|mlkl|bax|bak|bcl[-\s]?2|gsdmd|atg[57]|beclin|autophag|apoptos|necroptos|pyroptos)", b):
        if re.search(r"(inhib|block|antagon|knockout|knockdown|sirna|shrna|\bko\b|\bkd\b|z-?vad|ac-?devd|ac-?yvad|nec-?1|3-?ma)", b):
            return True
    return False


def export_events_tsv() -> tuple[pathlib.Path, dict[str, dict], dict[str, int]]:
    out_tsv = TMP_OUT / "batch1_events.tsv"
    paper_map: dict[str, dict] = {}
    unique_works: set[str] = set()
    lines = [
        "paper_domain_key\tdomain\tunstruct\tpy_linked\tpy_supp\tevent_id\trole\torigin\t"
        "usage\teffect\tsection\tgrounded\twb_trap\tdom_valid_prim\tdom_valid_orth\texp_id"
    ]
    n_ok_records = 0
    valid_usages = {
        "live_intervention", "animal_intervention", "assay_prep",
        "culture_formulation", "background", "not_applicable", "other", "unclear",
    }
    noncanonical_usage_rows = 0
    for raw in BATCH1_P.open(encoding="utf-8"):
        if not raw.strip():
            continue
        r = json.loads(raw)
        if r.get("status") != "OK":
            continue
        n_ok_records += 1
        pmcid = r.get("pmcid") or r["work_id"]
        dom = r["domain"]
        dkey = f"{dom}:{pmcid}"
        unique_works.add(r["work_id"])
        paper_map[dkey] = r
        dm = r["derived_metrics"]
        evs = r["verified_output"]["events"]
        # Respect unstructured PDF / unstructured XML flag faithfully
        unstruct_flag = (r.get("source_type") in ("local_pdf", "pdf", "local_pdf_txt")) or any(
            (e.get("evidence") or {}).get("verifier_actual_section") in ("intro", "discussion")
            and e.get("origin") == "performed_here"
            and e.get("usage") in ("live_intervention", "animal_intervention")
            and e.get("verifier_decision") == "supported"
            for e in evs
        )
        for ev in evs:
            sp = ev.get("evidence") or {}
            grounded = sp.get("verifier_match_type") in ("exact", "case_insensitive_exact", "normalized_exact")
            sec = sp.get("verifier_actual_section") or "other"
            wb_trap = "polysemy_wb_buffer_trap" in (ev.get("verifier_reasons") or [])
            ablob = f"{ev.get('agent_canonical') or ''} {ev.get('agent_raw') or ''}"
            dvp = is_valid_primary(dom, ablob)
            dvo = is_valid_orth(dom, ablob)
            eid = (ev.get("experiment_id") or "NONE").replace("\t", " ").replace("\n", " ")
            raw_usage = str(ev.get("usage") or "unclear")
            if raw_usage not in valid_usages:
                noncanonical_usage_rows += 1
                raw_usage = "other"
            lines.append("\t".join([
                dkey,
                dom,
                "1" if unstruct_flag else "0",
                "1" if dm["dual_tested_linked"] else "0",
                "1" if dm["dual_supportive_linked"] else "0",
                str(ev.get("event_id") or "e0"),
                str(ev.get("role") or ""),
                str(ev.get("origin") or ""),
                raw_usage,
                str(ev.get("effect") or ""),
                str(sec),
                "1" if grounded else "0",
                "1" if wb_trap else "0",
                "1" if dvp else "0",
                "1" if dvo else "0",
                eid,
            ]))
    out_tsv.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out_tsv, paper_map, {
        "n_ok_records": n_ok_records,
        "n_unique_works": len(unique_works),
        "noncanonical_usage_rows_normalized": noncanonical_usage_rows,
    }


def export_graph_tsvs() -> tuple[pathlib.Path, pathlib.Path]:
    net = json.loads(ATLAS_P.read_text(encoding="utf-8"))["network"]
    nodes_tsv = TMP_OUT / "atlas_nodes.tsv"
    edges_tsv = TMP_OUT / "atlas_edges.tsv"
    nlines = ["id\tgrade"] + [f"{n['id']}\t{n['grade']}" for n in net["nodes"]]
    elines = ["s\tt\trel\tkind\tlabs\tiv"] + [
        f"{e['s']}\t{e['t']}\t{e.get('rel', '')}\t{e.get('kind', 'effect')}\t{int(e.get('labs', 0))}\t{int(e.get('iv', 0))}"
        for e in net["edges"]
    ]
    nodes_tsv.write_text("\n".join(nlines) + "\n", encoding="utf-8")
    edges_tsv.write_text("\n".join(elines) + "\n", encoding="utf-8")
    return nodes_tsv, edges_tsv


def parse_kv_stdout(stdout: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in stdout.splitlines():
        if ":" in line and not line.startswith("==="):
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def parse_hop_line(val: str) -> dict[str, int]:
    d: dict[str, int] = {}
    for tok in val.split():
        if "=" in tok:
            k, v = tok.split("=", 1)
            d[k] = int(v)
    assert d["total"] == d["I_or_Core"] + d["II"] + d["III"] + d["C"] + d["Q"], f"Hop sum mismatch: {d}"
    return d


def main() -> None:
    ev_tsv, paper_map, corpus_meta = export_events_tsv()
    n_tsv, e_tsv = export_graph_tsvs()

    res_ev = subprocess.check_output([str(BIN), "events", str(ev_tsv)], text=True)
    print(res_ev)

    res_gr = subprocess.check_output([str(BIN), "graph", str(n_tsv), str(e_tsv)], text=True)
    print(res_gr)

    ev_kv = parse_kv_stdout(res_ev)
    gr_kv = parse_kv_stdout(res_gr)

    assert int(ev_kv["MALFORMED_ROWS"]) == 0, f"Malformed TSV rows: {ev_kv['MALFORMED_ROWS']}"
    assert int(ev_kv["METADATA_CONFLICTS"]) == 0, f"Metadata conflicts: {ev_kv['METADATA_CONFLICTS']}"
    if int(gr_kv["MALFORMED_NODES"]) != 0 or int(gr_kv["DUPLICATE_NODES"]) != 0:
        raise RuntimeError(f"Invalid nodes: malformed={gr_kv['MALFORMED_NODES']} dup={gr_kv['DUPLICATE_NODES']}")
    if int(gr_kv["MALFORMED_EDGES"]) != 0 or int(gr_kv["DUPLICATE_EDGES"]) != 0:
        raise RuntimeError(f"Invalid edges: malformed={gr_kv['MALFORMED_EDGES']} dup={gr_kv['DUPLICATE_EDGES']}")
    if int(gr_kv["UNKNOWN_ENDPOINTS"]) != 0:
        raise RuntimeError(f"Unknown graph endpoints: {gr_kv['UNKNOWN_ENDPOINTS']}")

    def split_keys(s: str) -> list[str]:
        return [x for x in s.split(",") if x]

    part_full = int(ev_kv["PART_FULL_MIXED"])
    part_partial = int(ev_kv["PART_PARTIAL_ONLY_MIXED"])
    part_no_arm = int(ev_kv["PART_NO_QUALIFYING_ARM"])
    delta_supp_strict_lost = int(ev_kv["DELTA_SUPP_STRICT_LOST"])
    assert part_full + part_partial + part_no_arm == delta_supp_strict_lost, (
        f"Disjoint partition mismatch: {part_full}+{part_partial}+{part_no_arm} != {delta_supp_strict_lost}"
    )

    events_audit = {
        "unit": "domain_record",
        "n_ok_domain_records": corpus_meta["n_ok_records"],
        "n_unique_works": corpus_meta["n_unique_works"],
        "records_with_events": int(ev_kv["RECORDS_WITH_EVENTS"]),
        "malformed_rows": int(ev_kv["MALFORMED_ROWS"]),
        "metadata_conflicts": int(ev_kv["METADATA_CONFLICTS"]),
        "noncanonical_usage_rows_normalized": corpus_meta["noncanonical_usage_rows_normalized"],
        "py_linked": int(ev_kv["PY_LINKED"]),
        "lean_linked": int(ev_kv["LEAN_LINKED"]),
        "delta_linked_lost": int(ev_kv["DELTA_LINKED_LOST"]),
        "delta_linked_gained": int(ev_kv["DELTA_LINKED_GAINED"]),
        "py_supp": int(ev_kv["PY_SUPP"]),
        "lean_supp_strict": int(ev_kv["LEAN_SUPP_STRICT"]),
        "lean_supp_full_only": int(ev_kv["LEAN_SUPP_FULL_ONLY"]),
        "delta_supp_strict_lost": delta_supp_strict_lost,
        "delta_supp_strict_gained": int(ev_kv["DELTA_SUPP_STRICT_GAINED"]),
        "delta_supp_full_only_lost": int(ev_kv["DELTA_SUPP_FULL_ONLY_LOST"]),
        "disjoint_supp_strict_partition": {
            "full_competing_rcd_protection": part_full,
            "partial_only_competing_rcd_protection": part_partial,
            "no_qualifying_primary_or_orth_arm": part_no_arm,
        },
        "caught_by_role_blind_upgrade": int(ev_kv["CAUGHT_BY_ROLE_BLIND_UPGRADE"]),
        "keys_linked_lost": split_keys(ev_kv["KEYS_LINKED_LOST"]),
        "keys_linked_gained": split_keys(ev_kv["KEYS_LINKED_GAINED"]),
        "keys_supp_strict_lost": split_keys(ev_kv["KEYS_SUPP_STRICT_LOST"]),
        "keys_supp_strict_gained": split_keys(ev_kv["KEYS_SUPP_STRICT_GAINED"]),
        "keys_part_full_mixed": split_keys(ev_kv["KEYS_PART_FULL_MIXED"]),
        "keys_part_partial_only_mixed": split_keys(ev_kv["KEYS_PART_PARTIAL_ONLY_MIXED"]),
        "keys_part_no_qualifying_arm": split_keys(ev_kv["KEYS_PART_NO_QUALIFYING_ARM"]),
        "keys_role_blind_caught": split_keys(ev_kv["KEYS_ROLE_BLIND_CAUGHT"]),
    }

    # Structured graph paths directly from Lean 4 stdout + concrete examples + node-bound edge caveat
    hop1 = parse_hop_line(gr_kv["HOP1"])
    hop2 = parse_hop_line(gr_kv["HOP2"])
    hop3 = parse_hop_line(gr_kv["HOP3"])
    jhop1 = parse_hop_line(gr_kv["JOINT_HOP1"])
    jhop2 = parse_hop_line(gr_kv["JOINT_HOP2"])
    jhop3 = parse_hop_line(gr_kv["JOINT_HOP3"])
    # Assert Lean Theorem 9 empirically: joint I/Core <= node-only I/Core at every hop!
    assert jhop1["I_or_Core"] <= hop1["I_or_Core"]
    assert jhop2["I_or_Core"] <= hop2["I_or_Core"]
    assert jhop3["I_or_Core"] <= hop3["I_or_Core"]

    net = json.loads(ATLAS_P.read_text(encoding="utf-8"))["network"]
    gmap = {n["id"]: n["grade"] for n in net["nodes"]}
    adj = {}
    edge_meta = {}
    for e in net["edges"]:
        s, t = e["s"], e["t"]
        if s == t:
            continue
        adj.setdefault(s, []).append((t, e.get("rel", "")))
        edge_meta[(s, t)] = e

    hidden_2hop_examples = []
    hidden_3hop_examples = []
    h2_I_with_weak_edge = 0
    h3_I_with_weak_edge = 0

    def is_weak_causal_edge(u: str, v: str) -> bool:
        em = edge_meta.get((u, v), {})
        if em.get("kind") != "causal":
            return False
        return (em.get("labs", 0) < 5) or (em.get("iv", 0) == 0)

    for u, outs in adj.items():
        gu = gmap.get(u, "III")
        for v, r1 in outs:
            gv = gmap.get(v, "III")
            for w, r2 in adj.get(v, []):
                if w == u or w == v:
                    continue
                gw = gmap.get(w, "III")
                if gu in ("CORE", "I") and gw in ("CORE", "I") and gv in ("C", "Q"):
                    hidden_2hop_examples.append({
                        "u": u, "gu": gu, "r1": r1, "v": v, "gv": gv, "r2": r2, "w": w, "gw": gw,
                        "text": f"{u}({gu}) --[{r1}]--> {v}({gv}) --[{r2}]--> {w}({gw})",
                    })
                if gu in ("CORE", "I") and gv in ("CORE", "I") and gw in ("CORE", "I"):
                    if is_weak_causal_edge(u, v) or is_weak_causal_edge(v, w):
                        h2_I_with_weak_edge += 1
                for z, r3 in adj.get(w, []):
                    if z in (u, v, w):
                        continue
                    gz = gmap.get(z, "III")
                    if gu in ("CORE", "I") and gz in ("CORE", "I") and (gv in ("C", "Q") or gw in ("C", "Q")):
                        hidden_3hop_examples.append({
                            "path": [u, v, w, z],
                            "grades": [gu, gv, gw, gz],
                            "rels": [r1, r2, r3],
                            "text": f"{u}({gu}) --[{r1}]--> {v}({gv}) --[{r2}]--> {w}({gw}) --[{r3}]--> {z}({gz})",
                        })
                    if gu in ("CORE", "I") and gv in ("CORE", "I") and gw in ("CORE", "I") and gz in ("CORE", "I"):
                        if is_weak_causal_edge(u, v) or is_weak_causal_edge(v, w) or is_weak_causal_edge(w, z):
                            h3_I_with_weak_edge += 1

    assert len(hidden_2hop_examples) == hop2["hidden_cq"]
    assert len(hidden_3hop_examples) == hop3["hidden_cq"]

    graph_audit = {
        "scope": "exported_main_network_node_and_joint_node_edge",
        "nodes": int(gr_kv["NODES"]),
        "edges": int(gr_kv["EDGES"]),
        "malformed_nodes": int(gr_kv["MALFORMED_NODES"]),
        "duplicate_nodes": int(gr_kv["DUPLICATE_NODES"]),
        "malformed_edges": int(gr_kv["MALFORMED_EDGES"]),
        "duplicate_edges": int(gr_kv["DUPLICATE_EDGES"]),
        "unknown_endpoints": int(gr_kv["UNKNOWN_ENDPOINTS"]),
        "hop1": hop1,
        "hop2": hop2,
        "hop3": hop3,
        "joint_hop1": jhop1,
        "joint_hop2": jhop2,
        "joint_hop3": jhop3,
        "top_hidden_bridge_hubs": gr_kv.get("TOP_HIDDEN_BRIDGE_HUBS", ""),
        "hidden_2hop_examples": sorted(hidden_2hop_examples, key=lambda x: x["text"]),
        "hidden_3hop_examples": sorted(hidden_3hop_examples, key=lambda x: x["text"]),
        "node_bound_edge_caveat": {
            "h2_I_or_Core_paths_with_weak_causal_edge_lt5labs_or_iv0": h2_I_with_weak_edge,
            "h2_I_or_Core_total": hop2["I_or_Core"],
            "h3_I_or_Core_paths_with_weak_causal_edge_lt5labs_or_iv0": h3_I_with_weak_edge,
            "h3_I_or_Core_total": hop3["I_or_Core"],
        },
    }

    report = {
        "schema_version": "lean4_empirical_audit_v2_domain_keyed",
        "events_audit": events_audit,
        "graph_audit": graph_audit,
        "events_stdout": res_ev,
        "graph_stdout": res_gr,
    }
    out_json = TMP_OUT / "lean4_empirical_audit_report.json"
    out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\n=== STRUCTURED REPORT WRITTEN TO", out_json, "===")
    print(json.dumps({"events_audit": {k: v for k, v in events_audit.items() if not k.startswith("keys_")},
                      "graph_audit": {k: v for k, v in graph_audit.items() if not k.endswith("_examples")}}, indent=2))


if __name__ == "__main__":
    main()
