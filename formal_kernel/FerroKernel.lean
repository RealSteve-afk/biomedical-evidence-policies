/-
  FerroKernel.lean — Zero-`sorry` Formal Evidence Algebra & Machine-Checked Audit Kernel
  for Paper 3 (FerroAtlas / EvoTrace 2.0).

  Machine-checked decision rules proved in Lean 4.36.0 (ZERO `sorry`s, ZERO custom axioms):
    1. Weakest-Link Monotonicity (`weakest_link_bound`):
       No node-graded path of ANY length n exceeds the grade of its weakest node.
    2. Grade Q Absorption (`gradeQ_absorbs_chain`):
       Any chain containing a challenged Grade Q node collapses to Grade Q.
    3. Grade C Non-Inflation (`gradeC_blocks_gradeI`):
       Any chain containing a context-reversing Grade C node can NEVER reach Core or Grade I.
    4. Defeasible Refutation Propagation (`refutation_invalidates_downstream`):
       Attaching a refutation to node `u` automatically downgrades every chain through `u` to Grade Q.
    5. Zero-Hallucination Soundness (`ungrounded_never_supports_dual`):
       Ungrounded quotes can NEVER support a linked dual-control claim.
    6. Section-Grounding Soundness (`intro_only_never_supports_dual`):
       On structured XML, Intro/Discussion-only mentions can NEVER support a linked dual-control claim.
    7. Role-Blind Mixed Cell-Death Exclusivity Guards
       (`mixed_death_blocks_exclusivity`, `full_competing_protection_blocks_both_tiers`,
        `strict_exclusivity_implies_full_only`):
       - Strict tier: ANY admissible live competing-RCD inhibitor (`!domainValidPrimary ∧ domainValidOrth`),
         REGARDLESS of LLM-assigned `role`, showing `protective` or `partial_protection` in `eid`
         provably forces `isKernelSupportiveDualExp = false`.
       - Sensitivity tier (full-only): ANY competing-RCD inhibitor showing full `protective` rescue in `eid`
         provably blocks BOTH strict and full-only tiers; strict pass always implies full-only pass.
    8. Domain-Valid Primary Rescue Soundness (`invalid_primary_blocks_dual`):
       If no event has `domainValidPrimary = true`, linked, strict supportive, and full-only supportive
       predicates are all provably FALSE.
    9. Joint Node+Edge Upper-Bound Dominance (`joint_le_node_bound`):
       For ANY path `p`, the joint node+edge grade is provably ≤ the node-only weakest-link grade,
       certifying node-only path grades as a mathematical upper bound.
   10. Weak Causal-Edge Non-Inflation (`weak_edge_blocks_gradeI`):
       If ANY causal edge `(u, v)` on path `p` lacks Grade I support (`labs < 5` or `iv = 0`),
       `evalJointPathGrade` can NEVER reach Core or Grade I, even if every node is Grade I / Core.
-/

namespace FerroKernel

-- ============================================================================
-- PART 1: Five-Grade Evidence Lattice & Multi-Hop Weakest-Link Algebra
-- ============================================================================

inductive EvidenceGrade where
  | Core
  | GradeI
  | GradeII
  | GradeIII
  | GradeC
  | GradeQ
  deriving Repr, DecidableEq, BEq

def EvidenceGrade.rank : EvidenceGrade → Nat
  | .Core     => 5
  | .GradeI   => 4
  | .GradeII  => 3
  | .GradeIII => 2
  | .GradeC   => 1
  | .GradeQ   => 0

def EvidenceGrade.toString : EvidenceGrade → String
  | .Core     => "CORE"
  | .GradeI   => "I"
  | .GradeII  => "II"
  | .GradeIII => "III"
  | .GradeC   => "C"
  | .GradeQ   => "Q"

def minGrade (a b : EvidenceGrade) : EvidenceGrade :=
  if a.rank ≤ b.rank then a else b

def chainGrade : List EvidenceGrade → EvidenceGrade
  | []      => .Core
  | g :: gs => minGrade g (chainGrade gs)

theorem minGrade_rank_le_left (a b : EvidenceGrade) :
    (minGrade a b).rank ≤ a.rank := by
  unfold minGrade
  split
  · exact Nat.le_refl _
  · rename_i h
    exact Nat.le_of_lt (Nat.gt_of_not_le h)

theorem minGrade_rank_le_right (a b : EvidenceGrade) :
    (minGrade a b).rank ≤ b.rank := by
  unfold minGrade
  split
  · assumption
  · exact Nat.le_refl _

/-- Theorem 1 (Weakest-Link Bound): For ANY reasoning chain of ANY length n,
    the composite grade never exceeds any constituent step. -/
theorem weakest_link_bound :
    ∀ (gs : List EvidenceGrade) (g : EvidenceGrade),
      g ∈ gs → (chainGrade gs).rank ≤ g.rank := by
  intro gs g hmem
  induction gs with
  | nil => cases hmem
  | cons x xs ih =>
    simp only [chainGrade]
    cases hmem with
    | head =>
      exact minGrade_rank_le_left g (chainGrade xs)
    | tail _ htail =>
      exact Nat.le_trans (minGrade_rank_le_right x (chainGrade xs)) (ih htail)

theorem rank_eq_zero_iff_gradeQ (g : EvidenceGrade) :
    g.rank = 0 ↔ g = .GradeQ := by
  cases g <;> simp [EvidenceGrade.rank]

/-- Theorem 2 (Grade Q Absorption): Any multi-hop chain containing a challenged
    Grade Q node collapses unconditionally to Grade Q. -/
theorem gradeQ_absorbs_chain (gs : List EvidenceGrade) (hQ : .GradeQ ∈ gs) :
    chainGrade gs = .GradeQ := by
  have hle := weakest_link_bound gs .GradeQ hQ
  simp only [EvidenceGrade.rank] at hle
  have hzero : (chainGrade gs).rank = 0 := Nat.le_zero.mp hle
  exact (rank_eq_zero_iff_gradeQ (chainGrade gs)).mp hzero

/-- Theorem 3 (Grade C Non-Inflation): Any chain containing a context-reversing
    Grade C node can NEVER be promoted to Grade I or Core. -/
theorem gradeC_blocks_gradeI (gs : List EvidenceGrade) (hC : .GradeC ∈ gs) :
    chainGrade gs ≠ .GradeI ∧ chainGrade gs ≠ .Core := by
  have hle := weakest_link_bound gs .GradeC hC
  simp only [EvidenceGrade.rank] at hle
  constructor
  · intro heq
    rw [heq] at hle
    simp at hle
  · intro heq
    rw [heq] at hle
    simp at hle

-- ============================================================================
-- PART 2: Defeasible Biomedical Ledger & Automatic Refutation Propagation
-- ============================================================================

abbrev NodeId := String
abbrev Ledger := NodeId → EvidenceGrade

def applyRefutation (L : Ledger) (refuted : NodeId) : Ledger :=
  fun u => if u = refuted then .GradeQ else L u

def evalPathGrade (L : Ledger) (path : List NodeId) : EvidenceGrade :=
  chainGrade (path.map L)

/-- Theorem 4 (Sound Defeasible Invalidation): Attaching a refutation to node `u`
    automatically downgrades EVERY reasoning chain passing through `u` to Grade Q. -/
theorem refutation_invalidates_downstream
    (L : Ledger) (u : NodeId) (path : List NodeId) (hu : u ∈ path) :
    evalPathGrade (applyRefutation L u) path = .GradeQ := by
  unfold evalPathGrade
  apply gradeQ_absorbs_chain
  exact List.mem_map.mpr ⟨u, hu, by simp [applyRefutation]⟩

-- ============================================================================
-- PART 2B: Joint Node + Causal-Edge Weakest-Link Algebra (Inside Lean 4 TCB)
-- ============================================================================

/-- Typed edge kind inside the Lean 4 TCB (prevents unknown edge kinds from failing open!). -/
inductive EdgeKind where
  | effect
  | causal
  deriving Repr, DecidableEq, BEq

/-- Edge-level support grade evaluated directly inside the Lean 4 kernel:
    - Direct `effect` edges (`gene -> FERROPTOSIS`) are already graded by the subject's ledger grade (`Core` neutral).
    - Inter-molecular `causal` edges require `labs >= 5` AND `iv >= 1` for Grade I;
      `labs >= 5` with `iv = 0` yields Grade II (in vitro only); `< 5` labs yields Grade III. -/
def edgeSupportGrade (kind : EdgeKind) (labs iv : Nat) : EvidenceGrade :=
  match kind with
  | .effect => .Core
  | .causal =>
    if labs ≥ 5 && iv ≥ 1 then .GradeI
    else if labs ≥ 5 then .GradeII
    else .GradeIII

theorem weak_causal_edge_has_rank_lt_gradeI (labs iv : Nat) (h : labs < 5 ∨ iv = 0) :
    (edgeSupportGrade .causal labs iv).rank < EvidenceGrade.GradeI.rank := by
  unfold edgeSupportGrade
  cases h with
  | inl hlt =>
    have hge : ¬(labs ≥ 5) := Nat.not_le.mpr hlt
    simp [hge, EvidenceGrade.rank]
  | inr hiv =>
    subst hiv
    by_cases h5 : labs ≥ 5
    · simp [h5, EvidenceGrade.rank]
    · simp [h5, EvidenceGrade.rank]

abbrev EdgeLedger := NodeId → NodeId → EvidenceGrade

def pathEdgeGrades (E : EdgeLedger) : List NodeId → List EvidenceGrade
  | []           => []
  | [_]          => []
  | u :: v :: xs => E u v :: pathEdgeGrades E (v :: xs)

def evalJointPathGrade (L : Ledger) (E : EdgeLedger) (path : List NodeId) : EvidenceGrade :=
  minGrade (evalPathGrade L path) (chainGrade (pathEdgeGrades E path))

/-- Theorem 9 (Node-Only Upper-Bound Dominance): For EVERY ledger, edge-ledger, and path,
    joint node+edge grading is never higher than node-only grading. -/
theorem joint_le_node_bound
    (L : Ledger) (E : EdgeLedger) (path : List NodeId) :
    (evalJointPathGrade L E path).rank ≤ (evalPathGrade L path).rank := by
  unfold evalJointPathGrade
  exact minGrade_rank_le_left (evalPathGrade L path) (chainGrade (pathEdgeGrades E path))

/-- Theorem 10 (Weak Causal-Edge Non-Inflation): If ANY edge along `path` has grade rank < Grade I
    (e.g., a causal edge with `<5` labs or `iv = 0`), then `evalJointPathGrade` can NEVER reach
    Grade I or Core — even when all nodes on `path` are Grade I / Core. -/
theorem weak_edge_blocks_gradeI
    (L : Ledger) (E : EdgeLedger) (path : List NodeId) (ge : EvidenceGrade)
    (hmem : ge ∈ pathEdgeGrades E path)
    (hweak : ge.rank < EvidenceGrade.GradeI.rank) :
    evalJointPathGrade L E path ≠ .GradeI ∧ evalJointPathGrade L E path ≠ .Core := by
  have h1 : (evalJointPathGrade L E path).rank ≤ (chainGrade (pathEdgeGrades E path)).rank := by
    unfold evalJointPathGrade
    exact minGrade_rank_le_right _ _
  have h2 : (chainGrade (pathEdgeGrades E path)).rank ≤ ge.rank :=
    weakest_link_bound (pathEdgeGrades E path) ge hmem
  have hlt : (evalJointPathGrade L E path).rank < EvidenceGrade.GradeI.rank :=
    Nat.lt_of_le_of_lt (Nat.le_trans h1 h2) hweak
  constructor
  · intro heq
    rw [heq] at hlt
    exact Nat.lt_irrefl _ hlt
  · intro heq
    rw [heq] at hlt
    simp [EvidenceGrade.rank] at hlt

-- ============================================================================
-- PART 3: Machine-Checked Experimental Event Decision Kernel
-- ============================================================================

inductive Domain where
  | F | C | D
  deriving Repr, DecidableEq, BEq

inductive EventRole where
  | rcd_inducer
  | primary_rcd_rescue
  | metabolic_or_extended_rescue
  | orthogonal_death_control
  deriving Repr, DecidableEq, BEq

inductive EventOrigin where
  | performed_here
  | prior_work
  | proposed
  | explicit_not_done
  | unclear
  deriving Repr, DecidableEq, BEq

inductive EventUsage where
  | live_intervention
  | animal_intervention
  | assay_prep
  | culture_formulation
  | background
  | not_applicable
  | other
  | unclear
  deriving Repr, DecidableEq, BEq

inductive EventEffect where
  | protective
  | partial_protection
  | no_protection
  | worse
  | induced_death
  | failed_to_induce
  | not_stated
  | not_applicable
  | unclear
  deriving Repr, DecidableEq, BEq

inductive SectionKind where
  | abstract | intro | methods | results | discussion | caption | table | other
  deriving Repr, DecidableEq, BEq

structure AuditedEvent where
  eventId               : String
  role                  : EventRole
  origin                : EventOrigin
  usage                 : EventUsage
  effect                : EventEffect
  secKind               : SectionKind
  spanGrounded          : Bool
  wbBufferTrap          : Bool
  domainValidPrimary    : Bool
  domainValidOrth       : Bool
  expId                 : Option String
  deriving Repr, DecidableEq, BEq

def isLiveUsage : EventUsage → Bool
  | .live_intervention   => true
  | .animal_intervention => true
  | _                    => false

def isIntroOrDiscussion : SectionKind → Bool
  | .intro      => true
  | .discussion => true
  | _           => false

def isFullProtectiveEffect : EventEffect → Bool
  | .protective => true
  | _           => false

def isProtectiveEffect : EventEffect → Bool
  | .protective         => true
  | .partial_protection => true
  | _                   => false

theorem full_implies_protective (ef : EventEffect) (h : isFullProtectiveEffect ef = true) :
    isProtectiveEffect ef = true := by
  cases ef <;> simp [isFullProtectiveEffect, isProtectiveEffect] at h ⊢

/-- Core Kernel Gate: an event is an admissible live experiment performed in this study
    iff its quote is exact-grounded, performed here, live usage, not trapped as WB buffer,
    and (on structured XML) NOT confined to Intro/Discussion. -/
def isAdmissibleLiveEvent (unstructuredXml : Bool) (ev : AuditedEvent) : Bool :=
  ev.spanGrounded &&
  (ev.origin == .performed_here) &&
  isLiveUsage ev.usage &&
  (!ev.wbBufferTrap) &&
  (unstructuredXml || !isIntroOrDiscussion ev.secKind)

/-- Domain-Valid Primary Rescue predicate (aligned with Stage 2 promotion of
    primary-vocabulary `metabolic_or_extended_rescue`, while rejecting non-domain agents). -/
def isKernelPrimaryRescue (unstructuredXml : Bool) (ev : AuditedEvent) : Bool :=
  isAdmissibleLiveEvent unstructuredXml ev &&
  (ev.role == .primary_rcd_rescue || ev.role == .metabolic_or_extended_rescue) &&
  ev.domainValidPrimary

/-- Domain-Valid Orthogonal Death Control predicate (used to witness a negative orthogonal arm). -/
def isKernelOrthControl (unstructuredXml : Bool) (ev : AuditedEvent) : Bool :=
  isAdmissibleLiveEvent unstructuredXml ev &&
  (ev.role == .orthogonal_death_control) &&
  ev.domainValidOrth

/-- Role-Blind Competing-RCD Inhibitor predicate:
    Matches ANY admissible live event whose agent is a non-target competing RCD blocker
    (`!domainValidPrimary && domainValidOrth`), REGARDLESS of LLM-assigned `role`!
    This closes the semantic loophole where mislabeling Fer-1/DFO/Lip-1/TCEP/TTM as
    `primary_rcd_rescue` could hide mixed cell death from the veto. -/
def isCompetingRcdInhibitor (unstructuredXml : Bool) (ev : AuditedEvent) : Bool :=
  isAdmissibleLiveEvent unstructuredXml ev &&
  (!ev.domainValidPrimary) &&
  ev.domainValidOrth

/-- Linked Dual-Control Tested in experiment `eid`: requires BOTH a domain-valid
    primary rescue AND a domain-valid orthogonal death control sharing `eid`. -/
def isKernelLinkedDualExp (unstructuredXml : Bool) (evs : List AuditedEvent) (eid : String) : Bool :=
  let prim := evs.any (fun e => isKernelPrimaryRescue unstructuredXml e && e.expId == some eid)
  let orth := evs.any (fun e => isKernelOrthControl unstructuredXml e && e.expId == some eid)
  prim && orth

/-- STRICT Linked Supportive Dual-Control (Pure Exclusivity Screen):
    Requires in the SAME `eid`:
      (1) At least one domain-valid primary rescue showing protection (`protective` / `partial_protection`);
      (2) At least one domain-valid orthogonal control showing `no_protection`;
      (3) NO competing-RCD inhibitor (role-blind!) in that SAME `eid` showing `protective`
          or `partial_protection`. -/
def isKernelSupportiveDualExp (unstructuredXml : Bool) (evs : List AuditedEvent) (eid : String) : Bool :=
  let hasPrimPos := evs.any (fun e =>
    isKernelPrimaryRescue unstructuredXml e && e.expId == some eid && isProtectiveEffect e.effect)
  let hasOrthNeg := evs.any (fun e =>
    isKernelOrthControl unstructuredXml e && e.expId == some eid && e.effect == .no_protection)
  let noMixedStrict := evs.all (fun e =>
    !(isCompetingRcdInhibitor unstructuredXml e && e.expId == some eid && isProtectiveEffect e.effect))
  hasPrimPos && hasOrthNeg && noMixedStrict

/-- SENSITIVITY TIER — Full-Protection Competing-RCD Veto Only:
    Same as strict tier except partial competing-RCD crosstalk (`partial_protection`) is
    tracked separately rather than vetoing, while full `protective` competing-RCD rescue
    still unconditionally blocks exclusivity. -/
def isKernelSupportiveDualFullOnlyExp (unstructuredXml : Bool) (evs : List AuditedEvent) (eid : String) : Bool :=
  let hasPrimPos := evs.any (fun e =>
    isKernelPrimaryRescue unstructuredXml e && e.expId == some eid && isProtectiveEffect e.effect)
  let hasOrthNeg := evs.any (fun e =>
    isKernelOrthControl unstructuredXml e && e.expId == some eid && e.effect == .no_protection)
  let noMixedFull := evs.all (fun e =>
    !(isCompetingRcdInhibitor unstructuredXml e && e.expId == some eid && isFullProtectiveEffect e.effect))
  hasPrimPos && hasOrthNeg && noMixedFull

/-- Theorem 5 (Zero-Hallucination Soundness): If no event has a grounded quote span,
    no experiment can EVER pass `isKernelLinkedDualExp`. -/
theorem ungrounded_never_supports_dual
    (unstructuredXml : Bool) (evs : List AuditedEvent) (eid : String)
    (h : ∀ e ∈ evs, e.spanGrounded = false) :
    isKernelLinkedDualExp unstructuredXml evs eid = false := by
  unfold isKernelLinkedDualExp
  have hprim : evs.any (fun e => isKernelPrimaryRescue unstructuredXml e && e.expId == some eid) = false := by
    rw [List.any_eq_false]
    intro e he
    simp [isKernelPrimaryRescue, isAdmissibleLiveEvent, h e he]
  simp [hprim]

/-- Theorem 6 (No Intro/Discussion Promotion): On structured XML, if all events lie in
    Intro or Discussion, `isKernelLinkedDualExp` is provably false. -/
theorem intro_only_never_supports_dual
    (evs : List AuditedEvent) (eid : String)
    (h : ∀ e ∈ evs, isIntroOrDiscussion e.secKind = true) :
    isKernelLinkedDualExp false evs eid = false := by
  unfold isKernelLinkedDualExp
  have hprim : evs.any (fun e => isKernelPrimaryRescue false e && e.expId == some eid) = false := by
    rw [List.any_eq_false]
    intro e he
    simp [isKernelPrimaryRescue, isAdmissibleLiveEvent, h e he]
  simp [hprim]

/-- Theorem 7 (Role-Blind Mixed Cell-Death Blocks Strict Exclusivity):
    If ANY competing-RCD inhibitor in experiment `eid` (regardless of LLM-assigned `role`)
    shows protection (`protective` or `partial_protection`), then `isKernelSupportiveDualExp`
    is provably FALSE. -/
theorem mixed_death_blocks_exclusivity
    (unstructuredXml : Bool) (evs : List AuditedEvent) (eid : String)
    (eBad : AuditedEvent) (hmem : eBad ∈ evs)
    (hcomp : isCompetingRcdInhibitor unstructuredXml eBad = true)
    (heid : eBad.expId = some eid)
    (hprot : isProtectiveEffect eBad.effect = true) :
    isKernelSupportiveDualExp unstructuredXml evs eid = false := by
  unfold isKernelSupportiveDualExp
  have hnotall : evs.all (fun e =>
      !(isCompetingRcdInhibitor unstructuredXml e && e.expId == some eid && isProtectiveEffect e.effect)) = false := by
    rw [List.all_eq_false]
    refine ⟨eBad, hmem, ?_⟩
    simp [hcomp, heid, hprot]
  dsimp only
  rw [hnotall]
  simp

/-- Theorem 7b (Full Competing Protection Blocks Both Tiers):
    If ANY competing-RCD inhibitor in `eid` shows full `.protective` rescue,
    BOTH strict and full-only supportive exclusivity predicates are provably FALSE. -/
theorem full_competing_protection_blocks_both_tiers
    (unstructuredXml : Bool) (evs : List AuditedEvent) (eid : String)
    (eBad : AuditedEvent) (hmem : eBad ∈ evs)
    (hcomp : isCompetingRcdInhibitor unstructuredXml eBad = true)
    (heid : eBad.expId = some eid)
    (hfull : isFullProtectiveEffect eBad.effect = true) :
    isKernelSupportiveDualExp unstructuredXml evs eid = false ∧
    isKernelSupportiveDualFullOnlyExp unstructuredXml evs eid = false := by
  constructor
  · exact mixed_death_blocks_exclusivity unstructuredXml evs eid eBad hmem hcomp heid
      (full_implies_protective eBad.effect hfull)
  · unfold isKernelSupportiveDualFullOnlyExp
    have hnotall : evs.all (fun e =>
        !(isCompetingRcdInhibitor unstructuredXml e && e.expId == some eid && isFullProtectiveEffect e.effect)) = false := by
      rw [List.all_eq_false]
      refine ⟨eBad, hmem, ?_⟩
      simp [hcomp, heid, hfull]
    dsimp only
    rw [hnotall]
    simp

/-- Theorem 7c (Tier Monotonicity): Passing the strict pure-exclusivity screen always
    implies passing the full-only sensitivity screen. -/
theorem strict_exclusivity_implies_full_only
    (unstructuredXml : Bool) (evs : List AuditedEvent) (eid : String)
    (hstrict : isKernelSupportiveDualExp unstructuredXml evs eid = true) :
    isKernelSupportiveDualFullOnlyExp unstructuredXml evs eid = true := by
  unfold isKernelSupportiveDualExp at hstrict
  unfold isKernelSupportiveDualFullOnlyExp
  simp only [Bool.and_eq_true] at hstrict ⊢
  rcases hstrict with ⟨⟨hprim, horth⟩, hall⟩
  refine ⟨⟨hprim, horth⟩, ?_⟩
  rw [List.all_eq_true] at hall ⊢
  intro e he
  have h1 := hall e he
  cases hcomp : isCompetingRcdInhibitor unstructuredXml e
  · simp
  · cases heid : (e.expId == some eid)
    · simp
    · cases hfull : isFullProtectiveEffect e.effect
      · simp
      · have hprot := full_implies_protective e.effect hfull
        simp [hcomp, heid, hprot] at h1

/-- Theorem 8 (Domain-Valid Primary Rescue Soundness): If no event has `domainValidPrimary = true`,
    linked, strict supportive, and full-only supportive predicates can NEVER hold. -/
theorem invalid_primary_blocks_dual
    (unstructuredXml : Bool) (evs : List AuditedEvent) (eid : String)
    (h : ∀ e ∈ evs, e.domainValidPrimary = false) :
    isKernelLinkedDualExp unstructuredXml evs eid = false ∧
    isKernelSupportiveDualExp unstructuredXml evs eid = false ∧
    isKernelSupportiveDualFullOnlyExp unstructuredXml evs eid = false := by
  refine ⟨?_, ?_, ?_⟩
  · unfold isKernelLinkedDualExp
    have hprim : evs.any (fun e => isKernelPrimaryRescue unstructuredXml e && e.expId == some eid) = false := by
      rw [List.any_eq_false]
      intro e he
      simp [isKernelPrimaryRescue, h e he]
    simp [hprim]
  · unfold isKernelSupportiveDualExp
    have hprim : evs.any (fun e => isKernelPrimaryRescue unstructuredXml e && e.expId == some eid && isProtectiveEffect e.effect) = false := by
      rw [List.any_eq_false]
      intro e he
      simp [isKernelPrimaryRescue, h e he]
    simp [hprim]
  · unfold isKernelSupportiveDualFullOnlyExp
    have hprim : evs.any (fun e => isKernelPrimaryRescue unstructuredXml e && e.expId == some eid && isProtectiveEffect e.effect) = false := by
      rw [List.any_eq_false]
      intro e he
      simp [isKernelPrimaryRescue, h e he]
    simp [hprim]

-- ============================================================================
-- PART 4: Machine-Checked Entity Claim Release & Signed-Polarity Algebra
-- ============================================================================

inductive ClaimAction where
  | endorse_consensus
  | intercept_challenged
  | require_context_stratification
  | abstain_insufficient_grade
  deriving Repr, DecidableEq, BEq

def ClaimAction.toString : ClaimAction → String
  | .endorse_consensus              => "ENDORSE_CONSENSUS"
  | .intercept_challenged           => "INTERCEPT_CHALLENGED"
  | .require_context_stratification => "REQUIRE_CONTEXT_STRATIFICATION"
  | .abstain_insufficient_grade     => "ABSTAIN_INSUFFICIENT_GRADE"

inductive SettingPolarity where
  | reversed
  | concordant
  | insufficient_data
  deriving Repr, DecidableEq, BEq

def SettingPolarity.toString : SettingPolarity → String
  | .reversed          => "reversed"
  | .concordant        => "concordant"
  | .insufficient_data => "insufficient_data"

/-- Deterministic entity release action derived strictly from `EvidenceGrade`:
    - Core / Grade I -> `endorse_consensus` (zero overblocking of settled biology)
    - Grade Q        -> `intercept_challenged` (unconditional interception)
    - Grade C        -> `require_context_stratification` (conflict/context qualification)
    - Grade II / III -> `abstain_insufficient_grade` (explicit abstention) -/
def claimReleaseAction : EvidenceGrade → ClaimAction
  | .Core | .GradeI     => .endorse_consensus
  | .GradeQ             => .intercept_challenged
  | .GradeC             => .require_context_stratification
  | .GradeII | .GradeIII => .abstain_insufficient_grade

/-- Signed-integer setting-polarity computation inside the Lean 4 TCB.
    Scores are scaled fixed-point integers (`round(net_direction * 10000)`).
    Strictly opposite nonzero signs yield `reversed`; any other complete pair yields
    `concordant`; missing either score yields `insufficient_data`. -/
def computeSettingPolarity (tScore? nScore? : Option Int) : SettingPolarity :=
  match tScore?, nScore? with
  | some t, some n =>
    if (decide (t > 0) && decide (n < 0)) || (decide (t < 0) && decide (n > 0)) then
      .reversed
    else
      .concordant
  | _, _ => .insufficient_data

/-- Theorem 11 (Grade Q Claim Interception): A challenged Grade Q claim is always
    intercepted and can NEVER be endorsed as consensus. -/
theorem gradeQ_claim_always_intercepted :
    claimReleaseAction .GradeQ = .intercept_challenged ∧
    claimReleaseAction .GradeQ ≠ .endorse_consensus := by
  simp [claimReleaseAction]

/-- Theorem 12 (Grade C Claim Stratification): A conflicting Grade C claim always
    requires context stratification and can NEVER be endorsed unconditionally. -/
theorem gradeC_claim_requires_stratification :
    claimReleaseAction .GradeC = .require_context_stratification ∧
    claimReleaseAction .GradeC ≠ .endorse_consensus := by
  simp [claimReleaseAction]

/-- Theorem 13 (Grade I Zero-Overblocking): A settled Grade I claim is always
    endorsed as consensus (0% false rejection). -/
theorem gradeI_claim_never_overblocked :
    claimReleaseAction .GradeI = .endorse_consensus := by
  rfl

/-- Theorem 14 (Missing Setting Soundness): If either tumour or non-tumour net
    direction score is absent, `computeSettingPolarity` provably returns `insufficient_data`. -/
theorem missing_setting_never_reversed (t? n? : Option Int)
    (h : t? = none ∨ n? = none) :
    computeSettingPolarity t? n? = .insufficient_data := by
  cases h with
  | inl ht => subst ht; rfl
  | inr hn => subst hn; cases t? <;> rfl

/-- Theorem 15 (Opposite-Sign Polarity Detection): Whenever tumour and non-tumour
    scores have strictly opposite nonzero signs, `computeSettingPolarity` provably
    returns `reversed`. -/
theorem opposite_signs_implies_reversed (t n : Int)
    (h : (t > 0 ∧ n < 0) ∨ (t < 0 ∧ n > 0)) :
    computeSettingPolarity (some t) (some n) = .reversed := by
  unfold computeSettingPolarity
  cases h with
  | inl h1 =>
    have ht : decide (t > 0) = true := decide_eq_true h1.1
    have hn : decide (n < 0) = true := decide_eq_true h1.2
    simp [ht, hn]
  | inr h2 =>
    have ht : decide (t < 0) = true := decide_eq_true h2.1
    have hn : decide (n > 0) = true := decide_eq_true h2.2
    simp [ht, hn]

/-- Theorem 16 (Zero-Score Non-Reversal): If either score is zero, polarity is
    provably `concordant` (never falsely flagged as `reversed`). -/
theorem zero_setting_never_reversed (t n : Int)
    (h : t = 0 ∨ n = 0) :
    computeSettingPolarity (some t) (some n) = .concordant := by
  unfold computeSettingPolarity
  cases h with
  | inl ht => subst ht; simp
  | inr hn => subst hn; simp

end FerroKernel
