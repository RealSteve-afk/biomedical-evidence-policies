# Biomedical AI fails at unwritten rules before it fails at reasoning

Formal Lean 4.36.0 executable evidence policies, frozen cross-disciplinary audit summaries, and reproducible figure/table pipelines accompanying the preprint **"Biomedical AI fails at unwritten rules before it fails at reasoning"**.

## Overview

Autonomous AI scientists and workflow engines verify downstream analytical reproducibility, yet cross-laboratory biomedical synthesis still breaks when unwritten disciplinary thresholds, gene-symbol collisions, unreported assay physics, or documented drug rebuttals enter a reasoning chain. Rather than autoformalizing individual biology papers, this repository compiles **reusable experimental evidence policies** once in Lean 4.36.0 and separates deterministic rule execution from quote-grounded fact extraction.

Across **14,894 open-access full-text records** in eight disciplines, a **38,753-paper ferroptosis evidence ledger**, **5,974 live calls** across six frontier language models, and all **270 public *Claude Conjectures* dossiers**, our evaluation establishes three central findings:

1. **Unspoken disciplinary premises dominate apparent rigor.** Disabling a single purified *in vitro* route drops strict biomolecular phase-separation compliance from **58.8% to 3.5%** (47 of 50 baseline passes rest on test-tube reconstitution alone). Across ferroptosis, challenged tool drugs (`Grade Q`) pass single-paper dual-control checklists at the same rate as validated targets (`O/E 1.68` vs. `1.69`; *p* = 0.61), and 71% (5/7) appear unflagged in FerrDb v2.
2. **Downstream rule execution is near solved.** Supplying complete counter-evidence and explicit written policies lifts flagship model compliance to **99%–100%** while accelerating inference (median `0.85×` latency; `0.72×` on repaired cards), and compiled Lean 4 binaries audit entire corpora in **2.5–684 ms**.
3. **Real fragility concentrates in upstream prose interpretation.** Even at **98.9%–100%** verbatim quote grounding, cross-vendor verdict agreement drops monotonically from **98.3%** on structured cell-death controls and **94.0%** across five disciplines to **73.3%** on open-ended *Claude Conjectures* text, shifting Hold verdicts by **16.3 percentage points** (`49.6%` vs. `65.9%`, McNemar *p* = 1.65 × 10⁻⁷).

## Repository Structure

```text
biomedical-evidence-policies/
├── formal_kernel/          # Five Lean 4.36.0 verification modules (77 proved declarations, 0 sorry, 0 custom axioms)
│   ├── BioEpistemicKernel.lean      # Tier 1: polymorphic multi-discipline study-control algebra (20 declarations)
│   ├── FerroKernel.lean             # Tier 2: six-level defeasible lattice & refutation absorption (23 declarations)
│   ├── BioMechanisticLogic.lean     # Tier 3: signed Jacobian monoid, exposure ceilings, context typing (19 declarations)
│   ├── KernelSelfAudit.lean         # Universal kernel invariants & three-hop XOR parity (8 declarations)
│   ├── ConjectureTriageKernel.lean  # Event-list portfolio triage for Claude Conjectures (7 declarations)
│   └── Main.lean                    # Fail-closed CLI executable (ferro_audit)
├── data_summaries/         # Frozen SHA-256-verified corpus manifests, ledgers, census outputs, and model logs
├── scripts/                # Reproducible figure-generation, Supplementary Table, null-model, and fault-injection scripts
├── figures/                # Publication-ready Main Figures 1–5 and Extended Data Figures 1–6 (PDF & PNG)
├── supplementary/          # Supplementary_Tables.xlsx (Supplementary Tables S1–S8)
└── manuscript/             # Preprint manuscript (Manuscript.md and Manuscript.docx)
```

## Verifying the Lean 4.36.0 Kernels

Install [elan](https://github.com/leanprover/elan) (which automatically fetches `leanprover/lean4:v4.36.0` from `formal_kernel/lean-toolchain`), then build and check all five modules:

```bash
cd formal_kernel
lake build
```

All 77 proved declarations compile with zero warnings, zero `sorryAx`, and zero custom axioms (live `#print axioms` inventory archived in `data_summaries/lean4_all77_axioms_inventory.json` and `supplementary/Supplementary_Tables.xlsx`, Table S3).

## Reproducing Figures & Supplementary Tables

Requires Python 3.10+ with `matplotlib`, `numpy`, `scipy`, `pandas`, `openpyxl`, and `Pillow`:

```bash
python3 scripts/make_fig1.py
python3 scripts/make_fig2.py
python3 scripts/make_fig3.py
python3 scripts/make_fig4.py
python3 scripts/make_fig5.py
```

## License

Released under the [MIT License](LICENSE).
