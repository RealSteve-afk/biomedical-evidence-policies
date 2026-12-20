/-
  BioMechanisticLogic.lean — Layer 3: Domain-Knowledge Mechanistic Deduction in Lean 4.36.0
  Companion formal kernel to FerroKernel.lean (23 proofs) and BioEpistemicKernel.lean (19 proofs).

  Formalizes three orthogonal domain-knowledge invariants beyond single-paper control logic
  and multi-laboratory replication counting:
    1. Signed Causal-Circuit Monotonicity & Transitivity Algebra (`MechSign`, `evalChainSign`),
       proving compositional homomorphism across multi-hop chains and catching biochemical sign
       paradoxes (including hidden inversions on non-Grade-C/Q nodes and synthetic RNG fabrications).
    2. Product Lattice Certification (`Epistemic × Mechanistic`): long-horizon inference is
       certified iff BOTH joint node+edge epistemic grade clears Grade I/Core AND signed
       mechanistic deduction does not contradict direct observed polarity.
    3. Biochemical & Pharmacological Selectivity Axioms (fixed-point integer arithmetic, 0 sorry):
       - Inducer selectivity ceilings (RSL3, Erastin, IKE, FIN56, ML210) & Brequinar FSP1 off-target
         boundary (Mishima et al., Nature 2023).
       - Autophagic flux conservation (Klionsky et al., Autophagy 2021) & nutrient-rich 3-MA paradox
         (Wu et al., JBC 2010).
-/
import FerroKernel

namespace BioMechanisticLogic

open FerroKernel

/-! ### 1. Signed Causal-Circuit Algebra -/

inductive MechSign where
  | pos      : MechSign  -- activates / increases / stabilizes / promotes (+1)
  | neg      : MechSign  -- inhibits / decreases / degrades / suppresses (-1)
  | unsigned : MechSign  -- binds / modifies / ambiguous (0)
  deriving Repr, DecidableEq

def MechSign.toString : MechSign → String
  | .pos      => "+1"
  | .neg      => "-1"
  | .unsigned => "0"

def mulSign : MechSign → MechSign → MechSign
  | .pos, s         => s
  | s, .pos         => s
  | .neg, .neg      => .pos
  | .unsigned, _    => .unsigned
  | _, .unsigned    => .unsigned

def evalChainSign : List MechSign → MechSign
  | []      => .pos
  | s :: ss => mulSign s (evalChainSign ss)

inductive CoherenceVerdict where
  | concordant   : CoherenceVerdict
  | paradox      : CoherenceVerdict
  | undetermined : CoherenceVerdict
  deriving Repr, DecidableEq

def CoherenceVerdict.toString : CoherenceVerdict → String
  | .concordant   => "concordant"
  | .paradox      => "paradox"
  | .undetermined => "undetermined"

/-- Compare deduced multi-hop biochemical sign against observed direct phenotype effect. -/
def checkChainCoherence (edgeSigns : List MechSign) (targetEffect : MechSign) (directEffect : MechSign) : CoherenceVerdict :=
  let deduced := mulSign (evalChainSign edgeSigns) targetEffect
  match deduced, directEffect with
  | .unsigned, _ => .undetermined
  | _, .unsigned => .undetermined
  | d, obs       => if d == obs then .concordant else .paradox

/-! ### Core Algebraic Theorems (1–7) -/

theorem mulSign_assoc (a b c : MechSign) :
    mulSign (mulSign a b) c = mulSign a (mulSign b c) := by
  cases a <;> cases b <;> cases c <;> rfl

theorem mulSign_comm (a b : MechSign) :
    mulSign a b = mulSign b a := by
  cases a <;> cases b <;> rfl

theorem mulSign_pos_left (s : MechSign) :
    mulSign .pos s = s := by
  cases s <;> rfl

theorem mulSign_neg_involution (s : MechSign) :
    mulSign .neg (mulSign .neg s) = s := by
  cases s <;> rfl

theorem mulSign_unsigned_absorbs (s : MechSign) :
    mulSign .unsigned s = .unsigned ∧ mulSign s .unsigned = .unsigned := by
  cases s <;> exact ⟨rfl, rfl⟩

theorem evalChainSign_append (xs ys : List MechSign) :
    evalChainSign (xs ++ ys) = mulSign (evalChainSign xs) (evalChainSign ys) := by
  induction xs with
  | nil =>
    simp [evalChainSign, mulSign_pos_left]
  | cons x xs ih =>
    simp [evalChainSign, ih, mulSign_assoc]

theorem paradox_iff_opposite_signs (es : List MechSign) (tgt obs : MechSign) :
    checkChainCoherence es tgt obs = .paradox ↔
      (mulSign (evalChainSign es) tgt = .pos ∧ obs = .neg) ∨
      (mulSign (evalChainSign es) tgt = .neg ∧ obs = .pos) := by
  unfold checkChainCoherence
  cases h : mulSign (evalChainSign es) tgt <;> cases obs <;> simp

/-! ### 2. Product Lattice Certification: Epistemic × Mechanistic (Theorem 8) -/

def isMechanisticallyCertified (g : EvidenceGrade) (v : CoherenceVerdict) : Bool :=
  (match g with | .GradeI | .Core => true | _ => false) && (v != .paradox)

theorem joint_epistemic_mechanistic_soundness (g : EvidenceGrade) (es : List MechSign) (tgt obs : MechSign) :
    isMechanisticallyCertified g (checkChainCoherence es tgt obs) = true →
      (g = .GradeI ∨ g = .Core) ∧ checkChainCoherence es tgt obs ≠ .paradox := by
  intro h
  unfold isMechanisticallyCertified at h
  cases g <;> simp_all

/-! ### 3. Pharmacological Selectivity & Autophagy Flux Conservation Axioms (Theorems 9–11) -/

inductive InducerKind where
  | rsl3      : InducerKind
  | erastin   : InducerKind
  | ike       : InducerKind
  | fin56     : InducerKind
  | ml210     : InducerKind
  | brequinar : InducerKind
  deriving Repr, DecidableEq

/-- Canonical upper selectivity ceiling in nanomolar (nM = µM × 1000) to avoid floating-point drift. -/
def selectivityCeilingNm : InducerKind → Nat
  | .rsl3      => 10000   -- 10 µM covalent GPX4 window
  | .erastin   => 40000   -- 40 µM system xc- window
  | .ike       => 20000   -- 20 µM IKE window
  | .fin56     => 20000   -- 20 µM FIN56 window
  | .ml210     => 20000   -- 20 µM ML210 window
  | .brequinar => 10000   -- 10 µM DHODH-selective floor (≥50 µM off-target FSP1, Mishima 2023)

inductive DoseVerdict where
  | invalid_dose      : DoseVerdict
  | within_window     : DoseVerdict
  | supraphysiological : DoseVerdict
  | offtarget_fsp1    : DoseVerdict
  deriving Repr, DecidableEq

def DoseVerdict.toString : DoseVerdict → String
  | .invalid_dose       => "invalid_dose"
  | .within_window      => "within_window"
  | .supraphysiological => "supraphysiological"
  | .offtarget_fsp1     => "offtarget_fsp1"

def auditInducerDoseNm (kind : InducerKind) (doseNm : Nat) : DoseVerdict :=
  if doseNm == 0 then .invalid_dose
  else match kind with
  | .brequinar =>
    if doseNm ≥ 50000 then .offtarget_fsp1
    else if doseNm > selectivityCeilingNm .brequinar then .supraphysiological
    else .within_window
  | k =>
    if doseNm > selectivityCeilingNm k then .supraphysiological
    else .within_window

theorem zero_dose_rejected (k : InducerKind) :
    auditInducerDoseNm k 0 = .invalid_dose := by
  rfl

theorem brequinar_offtarget_fsp1_threshold (doseNm : Nat) (h : doseNm ≥ 50000) :
    auditInducerDoseNm .brequinar doseNm = .offtarget_fsp1 := by
  unfold auditInducerDoseNm
  have hne : (doseNm == 0) = false := by
    simp only [beq_eq_false_iff_ne]
    omega
  simp [hne, h]

theorem inducer_dose_window_soundness (k : InducerKind) (doseNm : Nat)
    (h : doseNm > selectivityCeilingNm k) :
    auditInducerDoseNm k doseNm ≠ .within_window := by
  have hne : (doseNm == 0) = false := by
    simp only [beq_eq_false_iff_ne]
    cases k <;> simp only [selectivityCeilingNm] at h <;> omega
  cases k <;> simp only [auditInducerDoseNm, selectivityCeilingNm, hne] at h ⊢
  · simp [h]
  · simp [h]
  · simp [h]
  · simp [h]
  · simp [h]
  · by_cases h50 : doseNm ≥ 50000
    · simp [h50]
    · simp [h50, h]

/-- Autophagic flux conservation (Klionsky 2021) + nutrient-rich 3-MA paradox (Wu 2010). -/
inductive FluxClaim where
  | induction : FluxClaim
  | blockade  : FluxClaim
  deriving Repr, DecidableEq

inductive FluxDeduction where
  | valid_induction          : FluxDeduction
  | valid_blockade           : FluxDeduction
  | paradox_blockade_misread : FluxDeduction  -- LC3-II rises but no BafA1 additivity
  | paradox_3ma_full_medium  : FluxDeduction  -- 3-MA prolonged nutrient-rich promotes flux (Wu 2010)
  | insufficient_contrast    : FluxDeduction
  deriving Repr, DecidableEq

def deduceAutophagyFlux (lc3DeltaT : Int) (lc3DeltaBafAdd : Int) (used3MAFullMediumLong : Bool)
    (claimed : FluxClaim) : FluxDeduction :=
  if used3MAFullMediumLong && claimed == .blockade then
    .paradox_3ma_full_medium
  else if lc3DeltaT > 0 && lc3DeltaBafAdd ≤ 0 && claimed == .induction then
    .paradox_blockade_misread
  else if lc3DeltaT > 0 && lc3DeltaBafAdd > 0 && claimed == .induction then
    .valid_induction
  else if lc3DeltaT > 0 && lc3DeltaBafAdd ≤ 0 && claimed == .blockade then
    .valid_blockade
  else
    .insufficient_contrast

theorem autophagy_contrast_rule_consistency (dt db : Int)
    (h1 : dt > 0) (h2 : db ≤ 0) :
    deduceAutophagyFlux dt db false .induction = .paradox_blockade_misread := by
  unfold deduceAutophagyFlux
  simp [h1, h2]

/-! ### 4. Constructive Endogenous Competing-Branch Witness & Universal Non-Determination (Theorems 12–13) -/

/-- Universal Theorem 12 (Competing Mechanistic Branches):
    Whenever two valid parallel mechanistic branches emanating from the same regulator carry
    opposite deduced signs (`+1` and `-1`), any non-zero net total phenotype sign (`+1` or `-1`)
    is necessarily discordant with one of the two branches—proving that single-path vs. endpoint
    sign discordance does not imply either individual edge is biologically false. -/
theorem opposing_path_signs_do_not_determine_total_effect (e_pos e_neg : List MechSign)
    (t_pos t_neg net : MechSign)
    (hpos : mulSign (evalChainSign e_pos) t_pos = .pos)
    (hneg : mulSign (evalChainSign e_neg) t_neg = .neg)
    (hnet : net = .pos ∨ net = .neg) :
    (checkChainCoherence e_pos t_pos net = .concordant ∧
     checkChainCoherence e_neg t_neg net = .paradox) ∨
    (checkChainCoherence e_pos t_pos net = .paradox ∧
     checkChainCoherence e_neg t_neg net = .concordant) := by
  unfold checkChainCoherence
  rcases hnet with rfl | rfl
  · left
    simp [hpos, hneg]
  · right
    simp [hpos, hneg]

/-- Constructive Endogenous Witness (Theorem 13):
    Real FerroAtlas Grade I/II competing branches from endogenous NFE2L2 (`-1` net tumour monolayer):
    `NFE2L2 --[+1]--> HMOX1 (+1 heme-iron release)` yields deduced `+1` (path-endpoint discordance
    against `-1`), whereas `NFE2L2 --[+1]--> FTH1/SLC7A11 (-1 protection)` yields `-1` (concordant). -/
theorem witness_nfe2l2_hmox1_competing_branches :
    checkChainCoherence [.pos] .pos .neg = .paradox ∧
    checkChainCoherence [.pos] .neg .neg = .concordant ∧
    isMechanisticallyCertified .GradeI (checkChainCoherence [.pos] .pos .neg) = false := by
  decide

/-! ### 5. Context-Typed Claim Composition & Context-Erasure Reversals (Theorems 14–16) -/

/-- Mechanism-specific ferroptosis inducer axis (separating Class I System xc- or cystine starvation
    from Class II direct GPX4 inhibition). -/
inductive InducerAxis where
  | classI_xc_cystine   : InducerAxis
  | classII_gpx4_direct : InducerAxis
  deriving Repr, DecidableEq

/-- Experimental perturbation or assay-state granularity that cannot be silently equated across studies. -/
inductive PerturbationScope where
  | chronic_mtDNA_rho0           : PerturbationScope  -- e.g. Dixon 2012 143B rho0 cells
  | organelle_ablation_mitophagy : PerturbationScope  -- e.g. Gao 2019 Parkin-mediated mitophagy
  | acute_etc_tca_block          : PerturbationScope  -- acute pharmacological/genetic ETC/TCA block
  | low_density_monolayer        : PerturbationScope  -- sparse seeding (YAP1 active)
  | high_density_confluent       : PerturbationScope  -- confluent seeding (E-cadherin/NF2 active)
  | cardiac_heme_overload_dox    : PerturbationScope  -- e.g. Fang et al. PNAS 2019 DOX cardiomyopathy
  | tumour_low_heme_monolayer    : PerturbationScope  -- canonical tumour monolayer antioxidant axis
  deriving Repr, DecidableEq

/-- A context-typed empirical claim binding polarity (`MechSign`) to its inducing axis and perturbation scope. -/
structure TypedClaim where
  axis    : InducerAxis
  scope   : PerturbationScope
  verdict : MechSign
  deriving Repr, DecidableEq

inductive TypedPairVerdict where
  | compatible_same_context          : TypedPairVerdict
  | contradiction_same_context       : TypedPairVerdict
  | context_disjoint_noncontradictory : TypedPairVerdict
  deriving Repr, DecidableEq

/-- Context-typed comparison: only claims sharing the same `(axis, scope)` can contradict each other;
    disjoint experimental contexts are preserved as non-contradictory rather than erased. -/
def compareTypedClaims (c1 c2 : TypedClaim) : TypedPairVerdict :=
  if c1.axis == c2.axis && c1.scope == c2.scope then
    if c1.verdict == c2.verdict then .compatible_same_context
    else .contradiction_same_context
  else
    .context_disjoint_noncontradictory

/-- Untyped comparison after erasing experimental context `(axis, scope)` (the failure mode behind
    apparent cross-study reversals when literature synthesis drops assay conditions). -/
def compareContextErased (c1 c2 : TypedClaim) : Bool :=
  c1.verdict == c2.verdict

/-- Universal Theorem 14: Any two claims differing in inducer axis or perturbation scope are never
    classified as a logical contradiction by the typed kernel. -/
theorem typed_disjoint_context_never_contradicts (c1 c2 : TypedClaim)
    (h : c1.axis ≠ c2.axis ∨ c1.scope ≠ c2.scope) :
    compareTypedClaims c1 c2 = .context_disjoint_noncontradictory := by
  unfold compareTypedClaims
  rcases h with hax | hsc
  · have ha : (c1.axis == c2.axis) = false := beq_false_of_ne hax
    simp [ha]
  · have hs : (c1.scope == c2.scope) = false := beq_false_of_ne hsc
    simp [hs]

/-- Universal Theorem 15: Context erasure turns any pair of disjoint-context claims with opposite
    polarities into a spurious contradiction (`false`), whereas typed comparison keeps them distinct. -/
theorem context_erasure_creates_spurious_contradiction (c1 c2 : TypedClaim)
    (hctx : c1.axis ≠ c2.axis ∨ c1.scope ≠ c2.scope)
    (hsign : c1.verdict ≠ c2.verdict) :
    compareTypedClaims c1 c2 = .context_disjoint_noncontradictory ∧
    compareContextErased c1 c2 = false := by
  constructor
  · exact typed_disjoint_context_never_contradicts c1 c2 hctx
  · unfold compareContextErased
    exact beq_false_of_ne hsign

/-- Constructive Theorem 16 (Dixon Cell 2012 vs. Gao Mol. Cell 2019 mitochondria reversal):
    Dixon 2012 (143B rho0 chronic mtDNA loss under Erastin -> dispensable [.neg]) and
    Gao 2019 (Parkin mitophagy organelle ablation under cystine/Erastin -> required [.pos],
    vs. direct GPX4i RSL3 -> dispensable [.neg]) are pairwise non-contradictory when typed,
    whereas erasing `(axis, scope)` fabricates spurious contradictions. -/
theorem dixon2012_gao2019_mitochondria_typed_reconciliation :
    let dixon2012_rho0 : TypedClaim :=
      { axis := .classI_xc_cystine, scope := .chronic_mtDNA_rho0, verdict := .neg }
    let gao2019_classI : TypedClaim :=
      { axis := .classI_xc_cystine, scope := .organelle_ablation_mitophagy, verdict := .pos }
    let gao2019_classII : TypedClaim :=
      { axis := .classII_gpx4_direct, scope := .organelle_ablation_mitophagy, verdict := .neg }
    compareTypedClaims dixon2012_rho0 gao2019_classI = .context_disjoint_noncontradictory ∧
    compareTypedClaims gao2019_classI gao2019_classII = .context_disjoint_noncontradictory ∧
    compareContextErased dixon2012_rho0 gao2019_classI = false ∧
    compareContextErased gao2019_classI gao2019_classII = false := by
  decide

/-- Constructive Theorem 17 (Fang et al. PNAS 2019 cardiac DOX NFE2L2->HMOX1 vs. tumour monolayer):
    In heme-rich myocardium under acute doxorubicin overload, NFE2L2-driven HMOX1 heme breakdown
    liberates labile Fe2+ to promote ferroptosis (.pos), whereas in canonical low-heme tumour
    monolayers NFE2L2 predominantly drives GPX4/SLC7A11/FTH1 protection (.neg). Typing tissue
    context reconciles both observations as non-contradictory, while untyped erasure fabricates
    a spurious contradiction (even as the intra-cardiac IFFL requires in vivo flux adjudication). -/
theorem fang2019_cardiac_nfe2l2_hmox1_typed_reconciliation :
    let fang2019_cardiac_nrf2 : TypedClaim :=
      { axis := .classI_xc_cystine, scope := .cardiac_heme_overload_dox, verdict := .pos }
    let tumour_monolayer_nrf2 : TypedClaim :=
      { axis := .classI_xc_cystine, scope := .tumour_low_heme_monolayer, verdict := .neg }
    compareTypedClaims fang2019_cardiac_nrf2 tumour_monolayer_nrf2 = .context_disjoint_noncontradictory ∧
    compareContextErased fang2019_cardiac_nrf2 tumour_monolayer_nrf2 = false := by
  decide

/-- Constructive Theorem 19 (Cell-contact density epistasis for NF2 -| YAP1, Wu et al. Nature 2019):
    Under sparse low-density monolayers (weak Hippo contact signaling, YAP1 active), NF2 perturbation
    has negligible protective gating (.zero / non-protective), whereas under confluent high-density
    contact inhibition, NF2-mediated YAP1 suppression actively enforces ferroptosis resistance (.neg).
    Typing `PerturbationScope` reconciles density-gated epistasis cleanly without spurious contradiction. -/
theorem nf2_yap1_density_epistasis_typed_reconciliation :
    let sparse_nf2 : TypedClaim :=
      { axis := .classII_gpx4_direct, scope := .low_density_monolayer, verdict := .unsigned }
    let confluent_nf2 : TypedClaim :=
      { axis := .classII_gpx4_direct, scope := .high_density_confluent, verdict := .neg }
    compareTypedClaims sparse_nf2 confluent_nf2 = .context_disjoint_noncontradictory ∧
    compareContextErased sparse_nf2 confluent_nf2 = false := by
  decide

end BioMechanisticLogic
