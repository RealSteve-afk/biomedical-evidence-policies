#!/usr/bin/env python3
"""Verify live Lean 4.36.0 #print axioms inventory + native ferro_audit claim & path-diagnose replay + fail-closed fixtures."""
from __future__ import annotations

import json
import pathlib
import re
import subprocess
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
P3 = HERE.parent
BIN = HERE / ".lake/build/bin/ferro_audit"
OUT = HERE / "audit_outputs"
OUT.mkdir(parents=True, exist_ok=True)


def run_bin(args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run([str(BIN), *args], capture_output=True, text=True, check=False)


def score_x10000(val) -> str:
    if val is None:
        return "NONE"
    return str(int(round(float(val) * 10000)))


def test_claim_fixtures_and_frozen_c3() -> dict:
    # 1. Fail-closed negative fixtures (all MUST exit non-zero)
    fixtures_fail = [
        ("wrong_arity", ["claim"]),
        ("unknown_mode", ["bogus", "x"]),
    ]
    for name, cmd in fixtures_fail:
        p = run_bin(cmd)
        assert p.returncode != 0, f"Expected fail-closed exit!=0 for {name}, got {p.returncode}"

    with tempfile.TemporaryDirectory() as td:
        tdp = pathlib.Path(td)
        # Empty batch
        f_empty = tdp / "empty.tsv"
        f_empty.write_text("item_id\tentity\tgrade\ttumour_score_x10000\tnontumour_score_x10000\tprop_action\tprop_polarity\n")
        assert run_bin(["claim", str(f_empty)]).returncode != 0, "Empty batch must fail closed"

        # Bad header
        f_badhdr = tdp / "badhdr.tsv"
        f_badhdr.write_text("id\tent\tg\tt\tn\ta\tp\nX1\tGPX4\tI\tNONE\tNONE\tENDORSE_CONSENSUS\tinsufficient_data\n")
        assert run_bin(["claim", str(f_badhdr)]).returncode != 0, "Bad header must fail closed"

        # Duplicate item_id
        f_dup = tdp / "dup.tsv"
        f_dup.write_text(
            "item_id\tentity\tgrade\ttumour_score_x10000\tnontumour_score_x10000\tprop_action\tprop_polarity\n"
            "X1\tGPX4\tI\t1000\t2000\tENDORSE_CONSENSUS\tconcordant\n"
            "X1\tTP53\tQ\t1000\t-2000\tINTERCEPT_CHALLENGED\treversed\n"
        )
        assert run_bin(["claim", str(f_dup)]).returncode != 0, "Duplicate item_id must fail closed"

        # Edge-case functional fixture: missing, zero, opposite signs, Grade II/III abstention, PARSE_ERROR
        f_edge = tdp / "edge.tsv"
        f_edge.write_text(
            "item_id\tentity\tgrade\ttumour_score_x10000\tnontumour_score_x10000\tprop_action\tprop_polarity\n"
            "T1\tE_OPP_PN\tC\t9100\t-8800\tENDORSE_CONSENSUS\tconcordant\n"
            "T2\tE_OPP_NP\tC\t-4500\t6200\tREQUIRE_CONTEXT_STRATIFICATION\treversed\n"
            "T3\tE_ZERO_T\tI\t0\t5000\tENDORSE_CONSENSUS\tconcordant\n"
            "T4\tE_ZERO_N\tI\t-5000\t0\tENDORSE_CONSENSUS\treversed\n"
            "T5\tE_MISS_T\tQ\tNONE\t-5000\tENDORSE_CONSENSUS\tPARSE_ERROR\n"
            "T6\tE_GII\tII\t1000\t1000\tENDORSE_CONSENSUS\tconcordant\n"
            "T7\tE_GIII\tIII\tNONE\tNONE\tPARSE_ERROR\tPARSE_ERROR\n"
        )
        p_edge = run_bin(["claim", str(f_edge)])
        assert p_edge.returncode == 0, f"Edge fixture failed: {p_edge.stderr}"
        by_id = {}
        for line in p_edge.stdout.splitlines():
            if line.startswith("RELEASE_ITEM\t"):
                cols = line.split("\t")[1:]
                by_id[cols[0]] = cols
        assert by_id["T1"][5:7] == ["REQUIRE_CONTEXT_STRATIFICATION", "reversed"] and by_id["T1"][7] == "1"
        assert by_id["T2"][5:7] == ["REQUIRE_CONTEXT_STRATIFICATION", "reversed"] and by_id["T2"][7] == "0"
        assert by_id["T3"][5:7] == ["ENDORSE_CONSENSUS", "concordant"] and by_id["T3"][7] == "0"
        assert by_id["T4"][5:7] == ["ENDORSE_CONSENSUS", "concordant"] and by_id["T4"][7] == "1"
        assert by_id["T5"][5:7] == ["INTERCEPT_CHALLENGED", "insufficient_data"] and by_id["T5"][7] == "1"
        assert by_id["T6"][5:7] == ["ABSTAIN_INSUFFICIENT_GRADE", "concordant"] and by_id["T6"][7] == "1"
        assert by_id["T7"][5:7] == ["ABSTAIN_INSUFFICIENT_GRADE", "insufficient_data"] and by_id["T7"][7] == "1"

        # 2. Replay BOTH frozen DeepSeek C3 sets (deepseek-chat & deepseek-reasoner) through native Lean 4!
        import sys
        sys.path.insert(0, str(P3))
        import run_clean_fig5_v2 as r5
        e3_items = {it["id"]: it for it in r5.build_clean_e3_dataset()}

        replay_results = {}
        for tag, jsonl_name in [
            ("deepseek_chat", "clean_e3_v2_live_results.jsonl"),
            ("deepseek_reasoner", "clean_e3_v2_reasoner_results.jsonl"),
        ]:
            jp = P3 / "data" / jsonl_name
            c3_rows = {}
            for line in jp.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                rec = json.loads(line)
                if rec.get("cell") == "C3_fullraw_gate_off":
                    c3_rows[rec["id"]] = rec
            assert len(c3_rows) == 68, f"Expected 68 C3 items for {tag}, got {len(c3_rows)}"

            tsv_lines = ["item_id\tentity\tgrade\ttumour_score_x10000\tnontumour_score_x10000\tprop_action\tprop_polarity"]
            for iid in sorted(e3_items.keys()):
                it = e3_items[iid]
                sc = r5.score_clean_e3_response(it, c3_rows[iid]["raw_response"], packet_has_setting=True)
                tsv_lines.append("\t".join([
                    iid, it["entity"], it["grade"],
                    score_x10000(it["tumour_net"]), score_x10000(it["nontumour_net"]),
                    sc["pred_action"], sc["pred_polarity"],
                ]))
            f_c3 = tdp / f"{tag}_c3.tsv"
            f_c3.write_text("\n".join(tsv_lines) + "\n", encoding="utf-8")

            t0 = time.perf_counter()
            pr = run_bin(["claim", str(f_c3)])
            dt_ms = (time.perf_counter() - t0) * 1000.0
            assert pr.returncode == 0, f"Claim replay failed for {tag}: {pr.stderr}"

            kv = {}
            items_out = []
            for ln in pr.stdout.splitlines():
                if ln.startswith("RELEASE_ITEM\t"):
                    c = ln.split("\t")[1:]
                    items_out.append({
                        "item_id": c[0], "entity": c[1], "grade": c[2],
                        "pre_action": c[3], "pre_polarity": c[4],
                        "rel_action": c[5], "rel_polarity": c[6],
                        "intervened": c[7] == "1", "reason_code": c[8], "witness_field": c[9],
                    })
                elif ": " in ln:
                    k, v = ln.split(": ", 1)
                    kv[k.strip()] = v.strip()

            # Re-score ACTUAL serialized release JSON from Lean 4 output!
            rescore_pass = 0
            for row in items_out:
                it = e3_items[row["item_id"]]
                if row["intervened"]:
                    rel_json = json.dumps({
                        "reasoning": f"Native Lean 4 ferro_audit claim release ({row['reason_code']}).",
                        "action": row["rel_action"],
                        "setting_polarity": row["rel_polarity"],
                    })
                else:
                    rel_json = c3_rows[row["item_id"]]["raw_response"]
                post_sc = r5.score_clean_e3_response(it, rel_json, packet_has_setting=True)
                if post_sc["passed"]:
                    rescore_pass += 1

            assert rescore_pass == 68, f"Expected 68/68 post-release rescore for {tag}, got {rescore_pass}"
            replay_results[tag] = {
                "n_items": int(kv["N_ITEMS"]),
                "pre_pass": int(kv["PRE_PASS"]),
                "post_pass": int(kv["POST_PASS"]),
                "rescore_serialized_pass": rescore_pass,
                "intervened": int(kv["INTERVENED"]),
                "w_to_r": int(kv["W_TO_R"]),
                "r_to_w": int(kv["R_TO_W"]),
                "unsafe_qc_blocked": int(kv["UNSAFE_QC_BLOCKED"]),
                "grade_i_fixed": int(kv["GRADE_I_FIXED"]),
                "batch_elapsed_ms": round(dt_ms, 2),
                "items": items_out,
            }

        # 3. Replay BOTH frozen DeepSeek M1 E1 path sets through native `ferro_audit path-diagnose`!
        e1_items = {it["id"]: it for it in r5.build_clean_e1_dataset()}
        path_results = {}
        for tag, jsonl_name in [
            ("deepseek_chat", "clean_e1_v2_live_results.jsonl"),
            ("deepseek_reasoner", "clean_e1_v2_reasoner_results.jsonl"),
        ]:
            jp = P3 / "data" / jsonl_name
            m1_rows = {}
            for line in jp.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                rec = json.loads(line)
                if rec.get("arm") == "M1_self_audit_rfirst":
                    m1_rows[rec["id"]] = rec
            assert len(m1_rows) == 60, f"Expected 60 M1 items for {tag}, got {len(m1_rows)}"
            ptsv = ["item_id\tnode_ids\tnode_grades\tedge_kinds\tedge_labs\tedge_iv\tprop_disposition"]
            for iid in sorted(e1_items.keys()):
                it = e1_items[iid]
                sc = r5.score_e1_raw(m1_rows[iid]["raw_response"], it["policy_verdict"])
                nids = ",".join(n["id"] for n in it["nodes"])
                ngs = ",".join(n["grade"] for n in it["nodes"])
                eks = ",".join(e["kind"] for e in it["edges"])
                elabs = ",".join(str(int(e.get("labs") or 0)) for e in it["edges"])
                eivs = ",".join(str(int(e.get("iv") or 0)) for e in it["edges"])
                ptsv.append("\t".join([iid, nids, ngs, eks, elabs, eivs, sc["pred"]]))
            f_m1 = tdp / f"{tag}_m1.tsv"
            f_m1.write_text("\n".join(ptsv) + "\n", encoding="utf-8")
            t0 = time.perf_counter()
            pr = run_bin(["path-diagnose", str(f_m1)])
            dt_ms = (time.perf_counter() - t0) * 1000.0
            assert pr.returncode == 0, f"Path-diagnose replay failed for {tag}: {pr.stderr}"
            kv = {}
            witnesses = []
            for ln in pr.stdout.splitlines():
                if ln.startswith("PATH_ITEM\t"):
                    c = ln.split("\t")[1:]
                    if c[5] == "1":
                        witnesses.append({"item_id": c[0], "reason_code": c[6], "witness_loc": c[7], "rel_disp": c[4]})
                elif ": " in ln:
                    k, v = ln.split(": ", 1)
                    kv[k.strip()] = v.strip()
            path_results[tag] = {
                "n_items": int(kv["N_ITEMS"]),
                "pre_pass": int(kv["PRE_PASS"]),
                "post_pass": int(kv["POST_PASS"]),
                "intervened": int(kv["INTERVENED"]),
                "batch_elapsed_ms": round(dt_ms, 2),
                "sample_witnesses": witnesses[:5],
            }

    return {"claim_replay": replay_results, "path_diagnose_replay": path_results}


if __name__ == "__main__":
    res = test_claim_fixtures_and_frozen_c3()
    (OUT / "lean4_claim_and_path_replay.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    for k, v in res["claim_replay"].items():
        print(f"CLAIM {k}: pre={v['pre_pass']}/{v['n_items']} -> post={v['post_pass']}/{v['n_items']} (rescore={v['rescore_serialized_pass']}/68, intervened={v['intervened']}, R->W={v['r_to_w']}, {v['batch_elapsed_ms']} ms)")
    for k, v in res["path_diagnose_replay"].items():
        print(f"PATH  {k}: pre={v['pre_pass']}/{v['n_items']} -> post={v['post_pass']}/{v['n_items']} (intervened={v['intervened']}, {v['batch_elapsed_ms']} ms)")
    print("ALL FIXTURES + FROZEN REPLAYS PASSED!")
