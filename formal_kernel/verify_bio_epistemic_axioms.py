import os
#!/usr/bin/env python3
"""Live `#print axioms` Inventory & Differential CLI Fixture Verification for BioEpistemicKernel.lean.

Verifies:
  1. All 19 public theorems in `BioEpistemicKernel.lean` via live `lake env lean --stdin` (`0 sorryAx`, `0 custom axioms`).
  2. Fail-closed CLI validation (`exit 1` on bad header, duplicate fact_id, unknown atom enum).
  3. Exact 6-state classification + LLPS route-isolation fixture on compiled `ferro_audit bio-events`.
"""
from __future__ import annotations

import json
import pathlib
import re
import subprocess
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
LAKE = os.path.expanduser("~/.elan/bin/lake")
BIN = HERE / ".lake/build/bin/ferro_audit"
OUT_JSON = HERE / "audit_outputs/bio_epistemic_axioms_inventory.json"
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def verify_axioms() -> dict:
    src = (HERE / "BioEpistemicKernel.lean").read_text(encoding="utf-8")
    decls = []
    for idx, ln in enumerate(src.splitlines(), 1):
        m = re.match(r"^theorem\s+([A-Za-z0-9_']+)", ln)
        if m:
            decls.append({"name": m.group(1), "line": idx})
    assert len(decls) == 20, f"Expected 20 public theorems, found {len(decls)}"
    stdin_lean = "import BioEpistemicKernel\nopen BioEpistemicKernel\n" + "\n".join(
        f"#print axioms {d['name']}" for d in decls
    ) + "\n"
    proc = subprocess.run([LAKE, "env", "lean", "--stdin"], cwd=str(HERE), input=stdin_lean, capture_output=True, text=True, check=True)
    out_text = proc.stdout + "\n" + proc.stderr
    ax_map: dict[str, list[str]] = {}
    for m in re.finditer(r"'BioEpistemicKernel\.([A-Za-z0-9_']+)'\s+depends on axioms:\s*\[([^\]]*)\]", out_text, re.S):
        ax_list = [a.strip() for a in m.group(2).split(",") if a.strip()]
        ax_map[m.group(1)] = ax_list
    for d in decls:
        if d["name"] not in ax_map:
            if f"'BioEpistemicKernel.{d['name']}' does not depend on any axioms" in out_text:
                ax_map[d["name"]] = []
            else:
                raise RuntimeError(f"Missing axiom output for {d['name']}")
        d["axioms"] = ax_map[d["name"]]

    n_sorry = sum(1 for d in decls if "sorryAx" in d["axioms"])
    n_custom = sum(1 for d in decls if any(a not in ALLOWED_AXIOMS for a in d["axioms"]))
    assert n_sorry == 0 and n_custom == 0, f"Axiom violation: sorry={n_sorry}, custom={n_custom}"
    return {
        "lean_toolchain": (HERE / "lean-toolchain").read_text(encoding="utf-8").strip(),
        "module": "BioEpistemicKernel.lean",
        "n_declarations": len(decls),
        "n_sorry": n_sorry,
        "n_custom_axioms": n_custom,
        "declarations": decls,
    }


def verify_cli_fixtures() -> dict:
    hdr = "record_key\tdomain\tin_scope\tunstructured_xml\tfact_id\tscope_id\tatom\toutcome\tsec_kind\tspan_grounded\tperformed_here\tlexical_trap\tsuggested_role"
    good_rows = [
        hdr,
        # 1. LLPS route isolation: 2,5-HD equal disruption kills alcohol route, yet SOF mutant route STILL strict_pass!
        "LLPS:F1\tLLPS\t1\t0\tf1\tE1\tllps_biophysical_liquidity\tconfirmed\tresults\t1\t1\t0\tu",
        "LLPS:F1\tLLPS\t1\t0\tf2\tE1\tllps_hexanediol_16\tconfirmed\tresults\t1\t1\t0\tu",
        "LLPS:F1\tLLPS\t1\t0\tf3\tE1\tllps_25_equal_disruption\tconfirmed\tresults\t1\t1\t0\tu",
        "LLPS:F1\tLLPS\t1\t0\tf4\tE1\tllps_sof_mutant_rescue\tconfirmed\tresults\t1\t1\t0\tu",
        # 2. AUTO relaxed_only (static marker + genetic KO without flux)
        "AUTO:F2\tAUTO\t1\t0\tf1\tE1\tauto_static_marker\tconfirmed\tresults\t1\t1\t0\tu",
        "AUTO:F2\tAUTO\t1\t0\tf2\tE1\tauto_genetic_perturbation\tconfirmed\tresults\t1\t1\t0\tu",
        # 3. ICB contradicted (role-blind claim defeater)
        "ICB:F3\tICB\t1\t0\tf1\tE1\ticb_checkpoint_tx\tconfirmed\tresults\t1\t1\t0\tu",
        "ICB:F3\tICB\t1\t0\tf2\tE1\ticb_isotype_ctrl\tconfirmed\tresults\t1\t1\t0\tu",
        "ICB:F3\tICB\t1\t0\tf3\tE1\ticb_effector_necessity\tconfirmed\tresults\t1\t1\t0\tu",
        "ICB:F3\tICB\t1\t0\tf4\tE1\ticb_effect_persists_no_eff\tconfirmed\tresults\t1\t1\t0\tpositive_hit",
        # 4. SEN incomplete (single-marker SA-beta-gal / Intro-only rejected)
        "SEN:F4\tSEN\t1\t0\tf1\tE1\tsen_persistent_arrest\tconfirmed\tresults\t1\t1\t0\tu",
        # 5. MICRO out_of_scope (pure 16S correlative study)
        "MICRO:F5\tMICRO\t0\t0\t__NO_FACT__\tNONE\tauto_static_marker\tnot_stated\tother\t0\t0\t0\tnone",
        # 6. AUTO unassessable (zero facts)
        "AUTO:F6\tAUTO\t1\t0\t__NO_FACT__\tNONE\tauto_static_marker\tnot_stated\tother\t0\t0\t0\tnone",
    ]
    with tempfile.TemporaryDirectory() as td:
        p_ok = pathlib.Path(td) / "good.tsv"
        p_ok.write_text("\n".join(good_rows) + "\n", encoding="utf-8")
        proc = subprocess.run([str(BIN), "bio-events", str(p_ok)], capture_output=True, text=True, check=True)
        got = {}
        for ln in proc.stdout.splitlines():
            if ln.startswith("BIO_REC\t"):
                parts = ln.split("\t")
                got[parts[1]] = parts[3]
        expected = {
            "LLPS:F1": "strict_pass",
            "AUTO:F2": "relaxed_only",
            "ICB:F3": "contradicted",
            "SEN:F4": "incomplete",
            "MICRO:F5": "out_of_scope",
            "AUTO:F6": "unassessable",
        }
        assert got == expected, f"Mismatch: got={got}, expected={expected}"

        # Fail-closed negative CLI fixtures
        for label, bad_lines in [
            ("bad_header", ["wrong_header", good_rows[1]]),
            ("dup_fact", [hdr, good_rows[1], good_rows[1]]),
            ("bad_atom", [hdr, good_rows[1].replace("llps_biophysical_liquidity", "bogus_atom")]),
        ]:
            pb = pathlib.Path(td) / f"{label}.tsv"
            pb.write_text("\n".join(bad_lines) + "\n", encoding="utf-8")
            res = subprocess.run([str(BIN), "bio-events", str(pb)], capture_output=True, text=True)
            assert res.returncode != 0, f"Expected fail-closed exit!=0 for {label}"
    return {"positive_6state_fixtures": "6/6 PASS", "fail_closed_fixtures": "3/3 PASS"}


def main() -> None:
    ax = verify_axioms()
    fx = verify_cli_fixtures()
    ax["cli_fixture_verification"] = fx
    OUT_JSON.write_text(json.dumps(ax, indent=2), encoding="utf-8")
    print(f"VERIFIED BioEpistemicKernel: {ax['n_declarations']} theorems, 0 sorryAx, 0 custom axioms | CLI fixtures: {fx}")


if __name__ == "__main__":
    main()
