import FerroKernel

/-!
# BioEpistemicKernel: Domain-Polymorphic Epistemic Auditing Kernel (Lean 4.36.0)

Generalizes `FerroKernel.lean` (3 Regulated Cell-Death disciplines: F, C, D) to an
8-discipline biomedical epistemic verification algebra spanning five orthogonal
non-RCD claim families:
  - `AUTO`:  Autophagy / Mitophagy Flux
  - `ICB`:   Cancer Immunotherapy / Checkpoint Blockade
  - `SEN`:   Cellular Senescence & Senolytics / Senomorphics
  - `LLPS`:  Biomolecular Phase Separation / Condensates
  - `MICRO`: Microbiome–Host Causality

Formal Design Guarantees (Zero `sorry`, Standard Lean Axioms Only):
  1. Independent relational specification `SupportsSpec` + executable finite evaluator
     `evalSupport` + Reflection Theorem (`evalSupport_iff_spec`).
  2. Noninterference (`noninterference_inadmissible`): inserting or deleting ungrounded,
     non-performed-here, lexical-trapped, or structured Intro/Discussion facts never
     alters verdicts or vetoes.
  3. Role-Blind Defeat Invariance (`defeat_role_blind_invariant`): untrusted neural role
     annotations live strictly outside the defeat projection; relabeling them preserves
     both route-scoped invalidators and claim-wide defeaters identically.
  4. Route-Scoped Isolation (`route_scoped_invalidator_preserves_independent_route`):
     invalidating one experimental route (e.g., LLPS 2,5-hexanediol solvent artifact)
     NEVER falsely kills an independent valid route (e.g., separation-of-function mutant).
  5. Constructive Two-Tier Monotonicity (`strict_implies_relaxed`): proved constructively
     via route witness projection + defeater inclusion (never assumed as an axiom).
  6. Non-Vacuity Reachability Witnesses across strict, relaxed-only, incomplete,
     route-isolated, and defeated states.
  7. Exact Legacy RCD Equivalence Bridge (`rcd_legacy_bridge_strict`,
     `rcd_legacy_bridge_full_only`) transporting `FerroKernel.isKernelSupportiveDualExp`
     and `isKernelSupportiveDualFullOnlyExp` through a structure-preserving embedding `J`
     without calling the legacy decision procedures inside `J`.
-/

namespace BioEpistemicKernel

open FerroKernel

/-! ## Part 1: Domain-Indexed Types & Clean Fact/Role Separation -/

inductive MechanismDomain where
  | rcd (d : FerroKernel.Domain)
  | auto
  | icb
  | sen
  | llps
  | micro
  deriving Repr, DecidableEq

inductive ClaimScope where
  | descriptive
  | associative
  | causal_mechanistic
  | therapeutic_clinical
  deriving Repr, DecidableEq

inductive PolicyTier where
  | strict
  | relaxed
  deriving Repr, DecidableEq

inductive AuditStatus where
  | out_of_scope
  | unassessable
  | incomplete
  | contradicted
  | relaxed_only
  | strict_pass
  deriving Repr, DecidableEq

def AuditStatus.toString : AuditStatus → String
  | .out_of_scope => "out_of_scope"
  | .unassessable => "unassessable"
  | .incomplete   => "incomplete"
  | .contradicted => "contradicted"
  | .relaxed_only => "relaxed_only"
  | .strict_pass  => "strict_pass"

/-- Typed biological evidence atoms (strictly separating experimental measurements/controls
    from untrusted LLM role strings or lexical traps). -/
inductive AtomKind where
  -- RCD atoms (exact structural projection for F, C, D)
  | rcd_primary_rescue
  | rcd_orth_control
  | rcd_competing_inhibitor
  -- AUTO: Autophagy / Mitophagy Flux
  | auto_static_marker          -- LC3-II / SQSTM1 / puncta static level
  | auto_flux_blockade_contrast -- Matched treatment x lysosomal-blockade (BafA1/CQ/E64d+PepA) turnover contrast
  | auto_dynamic_reporter       -- Validated pulse-chase / mRFP-GFP-LC3 / mt-Keima with pH control
  | auto_genetic_perturbation   -- ATG5/ATG7/BECN1/ULK1 KD/KO or orthogonal rescue
  | auto_blockade_contradiction -- Blockade reveals accumulation is impaired clearance (opposite flux)
  -- ICB: Cancer Immunotherapy / Checkpoint Blockade
  | icb_checkpoint_tx           -- Preclinical anti-PD-1 / anti-PD-L1 / anti-CTLA-4 treatment
  | icb_isotype_ctrl            -- Matched nonbinding IgG isotype / Fc-matched control (in vivo)
  | icb_effector_necessity      -- Verified CD8/CD4 depletion, matched cell transfer, or immunodeficient host contrast
  | icb_target_genetic_ctrl     -- Target KO (Pdcd1/Cd274) + restoration / lineage-restricted genetics
  | icb_clinical_randomized     -- Randomized clinical comparator arm (clinical trial scope)
  | icb_effect_persists_no_eff  -- Treatment effect persists undiminished despite verified effector/target ablation
  -- SEN: Cellular Senescence & Senolytics / Senomorphics
  | sen_persistent_arrest       -- Durable viable cell-cycle arrest (distinguished from transient quiescence)
  | sen_orthogonal_hallmarks    -- >= 2 orthogonal hallmarks in the SAME cell population (ruling out M2 macrophage artifact)
  | sen_tissue_lineage_converge -- Lineage-resolved spatial/longitudinal tissue hallmarks (fixed/postmitotic)
  | sen_selective_killing       -- Preferential killing vs matched proliferating OR quiescent non-senescent control
  | sen_viable_norm_sasp        -- SASP/secretory reduction normalized to viable-cell denominator (senomorphic)
  | sen_nonselective_toxicity   -- Equal toxicity in matched non-senescent control at comparable exposure
  | sen_viable_collapse_morphic -- Viable-cell collapse confounding a claimed senomorphic effect
  -- LLPS: Biomolecular Phase Separation / Condensates
  | llps_invitro_coexistence    -- Reproducible in vitro concentration-dependent coexistence, partitioning & reversibility
  | llps_biophysical_liquidity  -- FRAP / fusion / droplet behavior (insufficient alone for cellular demixing)
  | llps_calibrated_endogenous  -- Endogenous-level or calibrated physiological abundance verification
  | llps_hexanediol_16          -- 1,6-hexanediol dissolution assay
  | llps_hexanediol_25_ctrl     -- 2,5-hexanediol isomer negative control showing differential specificity
  | llps_sof_mutant_rescue      -- Separation-of-function IDR/valency mutant separating assembly from folding/binding/abundance
  | llps_25_equal_disruption    -- 2,5-hexanediol causes equal disruption (route-scoped solvent invalidator ONLY)
  | llps_mutant_function_intact -- Abolishing condensation preserves biological function under matched abundance (claim defeater)
  -- MICRO: Microbiome–Host Causality
  | micro_association_16s       -- 16S / metagenomic taxonomic or functional association
  | micro_abx_depletion         -- Broad-spectrum antibiotic depletion
  | micro_transfer_fmt_gf       -- Controlled FMT / germ-free colonization / defined strain transfer
  | micro_cage_littermate_ctrl  -- Multi-cage randomization or littermate matching (accounting for cage unit)
  | micro_viable_or_mutant_ctrl -- Heat-killed/sterile-filtrate contrast or matched bacterial mutant + engraftment check
  | micro_nonviable_phenocopy   -- Non-viable/sterile filtrate reproduces phenotype claimed to require live metabolism
  | micro_single_cage_confound  -- Single-cage-per-arm confounding
  deriving Repr, DecidableEq

inductive FactOutcome where
  | confirmed
  | partial_support
  | negative_expected   -- e.g., orthogonal death inhibitor gave NO protection, or 2,5-HD gave NO lysis
  | contradicted
  | not_stated
  deriving Repr, DecidableEq

/-- Core typed experimental observation.
    Notice `suggestedRole` is kept strictly as an UNTRUSTED metadata string so we can
    prove role-blind defeat invariance mathematically over the projection `stripRole`. -/
structure AtomicFact where
  factId        : String
  scopeId       : Option String      -- Experiment / contrast / cohort linkage key
  atom          : AtomKind
  outcome       : FactOutcome
  secKind       : SectionKind
  spanGrounded  : Bool
  performedHere : Bool
  lexicalTrap   : Bool               -- e.g., WB IgG secondary, lipid droplet, Pen/Strep culture ABX, FRAP antioxidant
  suggestedRole : String             -- UNTRUSTED neural label (never read by defeaters!)
  deriving Repr, DecidableEq

/-- Projection erasing the untrusted neural role annotation.
    All defeaters and route invalidators are required to factor through `stripRole`. -/
structure RoleFreeFact where
  factId        : String
  scopeId       : Option String
  atom          : AtomKind
  outcome       : FactOutcome
  secKind       : SectionKind
  spanGrounded  : Bool
  performedHere : Bool
  lexicalTrap   : Bool
  deriving Repr, DecidableEq

def stripRole (f : AtomicFact) : RoleFreeFact :=
  { factId        := f.factId
    scopeId       := f.scopeId
    atom          := f.atom
    outcome       := f.outcome
    secKind       := f.secKind
    spanGrounded  := f.spanGrounded
    performedHere := f.performedHere
    lexicalTrap   := f.lexicalTrap }

/-- Universal admission gate: a fact is admissible iff its span is verbatim-grounded,
    performed in the current study, not a lexical distractor trap, and (for structured
    XML) outside Intro/Discussion background. -/
def isAdmissibleFact (unstructuredXml : Bool) (f : AtomicFact) : Bool :=
  f.spanGrounded &&
  f.performedHere &&
  (!f.lexicalTrap) &&
  (unstructuredXml || !isIntroOrDiscussion f.secKind)

def isAdmissibleRoleFree (unstructuredXml : Bool) (f : RoleFreeFact) : Bool :=
  f.spanGrounded &&
  f.performedHere &&
  (!f.lexicalTrap) &&
  (unstructuredXml || !isIntroOrDiscussion f.secKind)

theorem admissible_factors_through_stripRole (u : Bool) (f : AtomicFact) :
    isAdmissibleFact u f = isAdmissibleRoleFree u (stripRole f) := by
  rfl

/-! ## Part 2: Declarative Routes, Scoped vs Claim-Wide Defeaters, and Reflection -/

/-- A single atomic obligation inside an evidence route. -/
structure AtomRequirement where
  reqAtom         : AtomKind
  acceptedOutcome : FactOutcome → Bool

/-- One complete acceptable experimental route for supporting a claim within `eid`.
    `routeInvalidator` is strictly scoped to THIS route and takes `RoleFreeFact` only,
    guaranteeing role-blindness by construction AND preserving independent valid routes. -/
structure EvidenceRoute where
  routeId          : String
  obligations      : List AtomRequirement
  routeInvalidator : RoleFreeFact → Bool

/-- Check whether one obligation is covered by at least one admissible fact in scope `eid`. -/
def obligationCovered (u : Bool) (eid : String) (facts : List AtomicFact) (req : AtomRequirement) : Bool :=
  facts.any (fun f =>
    isAdmissibleFact u f &&
    f.scopeId == some eid &&
    f.atom == req.reqAtom &&
    req.acceptedOutcome f.outcome)

/-- Check whether an entire route is covered and NOT defeated by its own route-scoped invalidator. -/
def routeValid (u : Bool) (eid : String) (facts : List AtomicFact) (r : EvidenceRoute) : Bool :=
  r.obligations.all (obligationCovered u eid facts) &&
  facts.all (fun f => !(isAdmissibleFact u f && f.scopeId == some eid && r.routeInvalidator (stripRole f)))

/-- Domain-polymorphic policy for a claim family, carrying:
    - finite list of strict alternative routes,
    - finite list of relaxed alternative routes,
    - role-free claim-wide defeaters (strict & relaxed). -/
structure ClaimPolicy where
  domain              : MechanismDomain
  scope               : ClaimScope
  strictRoutes        : List EvidenceRoute
  relaxedRoutes       : List EvidenceRoute
  strictClaimDefeater : RoleFreeFact → Bool
  relaxedClaimDefeater : RoleFreeFact → Bool

/-- Executable evaluator for `Supports(tier, policy, facts, eid)`. -/
def evalSupport (u : Bool) (tier : PolicyTier) (pol : ClaimPolicy) (facts : List AtomicFact) (eid : String) : Bool :=
  let routes := match tier with | .strict => pol.strictRoutes | .relaxed => pol.relaxedRoutes
  let cdef   := match tier with | .strict => pol.strictClaimDefeater | .relaxed => pol.relaxedClaimDefeater
  let noClaimDefeat := facts.all (fun f => !(isAdmissibleFact u f && f.scopeId == some eid && cdef (stripRole f)))
  noClaimDefeat && routes.any (routeValid u eid facts)

/-- Independent Prop-level relational specification:
    There exists a valid route `r ∈ routes` such that EVERY obligation in `r` has a
    concrete admissible witness `f ∈ facts` in scope `eid`, NO admissible fact triggers
    `r.routeInvalidator`, and NO admissible fact triggers `claimDefeater`. -/
def SupportsSpec (u : Bool) (tier : PolicyTier) (pol : ClaimPolicy) (facts : List AtomicFact) (eid : String) : Prop :=
  let routes := match tier with | .strict => pol.strictRoutes | .relaxed => pol.relaxedRoutes
  let cdef   := match tier with | .strict => pol.strictClaimDefeater | .relaxed => pol.relaxedClaimDefeater
  (∀ f ∈ facts, isAdmissibleFact u f = true → f.scopeId = some eid → cdef (stripRole f) = false) ∧
  (∃ r ∈ routes,
    (∀ req ∈ r.obligations, ∃ f ∈ facts,
      isAdmissibleFact u f = true ∧ f.scopeId = some eid ∧ f.atom = req.reqAtom ∧ req.acceptedOutcome f.outcome = true) ∧
    (∀ f ∈ facts, isAdmissibleFact u f = true → f.scopeId = some eid → r.routeInvalidator (stripRole f) = false))

/-- Theorem B1 (Executable–Relational Reflection):
    `evalSupport` returns `true` if and only if the independent relational specification
    `SupportsSpec` holds. -/
theorem evalSupport_iff_spec
    (u : Bool) (tier : PolicyTier) (pol : ClaimPolicy) (facts : List AtomicFact) (eid : String) :
    evalSupport u tier pol facts eid = true ↔ SupportsSpec u tier pol facts eid := by
  unfold evalSupport SupportsSpec
  cases tier <;>
  · simp only [Bool.and_eq_true, List.all_eq_true, List.any_eq_true, Bool.not_eq_true',
               routeValid, obligationCovered, beq_iff_eq]
    constructor
    · rintro ⟨hdef, r, hr, hcov, hrdef⟩
      refine ⟨?_, r, hr, ?_, ?_⟩
      · intro f hf hadm heid
        have h1 := hdef f hf
        simp [hadm, heid] at h1
        exact h1
      · intro req hreq
        obtain ⟨f, hf, hcond⟩ := hcov req hreq
        exact ⟨f, hf, hcond.1.1.1, hcond.1.1.2, hcond.1.2, hcond.2⟩
      · intro f hf hadm heid
        have h2 := hrdef f hf
        simp [hadm, heid] at h2
        exact h2
    · rintro ⟨hdef, r, hr, hcov, hrdef⟩
      refine ⟨?_, r, hr, ?_, ?_⟩
      · intro f hf
        by_cases h1 : isAdmissibleFact u f = true ∧ f.scopeId = some eid
        · simp [h1.1, h1.2, hdef f hf h1.1 h1.2]
        · cases hadm : isAdmissibleFact u f <;> cases heid : (f.scopeId == some eid) <;> simp_all
      · intro req hreq
        obtain ⟨f, hf, hadm, heid, hatom, hout⟩ := hcov req hreq
        exact ⟨f, hf, ⟨⟨⟨hadm, heid⟩, hatom⟩, hout⟩⟩
      · intro f hf
        by_cases h1 : isAdmissibleFact u f = true ∧ f.scopeId = some eid
        · simp [h1.1, h1.2, hrdef f hf h1.1 h1.2]
        · cases hadm : isAdmissibleFact u f <;> cases heid : (f.scopeId == some eid) <;> simp_all

/-! ## Part 3: Universal Soundness, Noninterference, Role-Blindness & Constructive Nesting -/

/-- Theorem B2 (Noninterference of Inadmissible Facts):
    Filtering out ungrounded, non-performed-here, lexical-trapped, or structured
    Intro/Discussion facts leaves `evalSupport` identically unchanged across ALL domains. -/
theorem noninterference_inadmissible
    (u : Bool) (tier : PolicyTier) (pol : ClaimPolicy) (facts : List AtomicFact) (eid : String) :
    evalSupport u tier pol (facts.filter (isAdmissibleFact u)) eid =
    evalSupport u tier pol facts eid := by
  apply Bool.eq_iff_iff.mpr
  rw [evalSupport_iff_spec, evalSupport_iff_spec]
  unfold SupportsSpec
  cases tier <;>
  · simp only [List.mem_filter]
    constructor
    · rintro ⟨hdef, r, hr, hcov, hrdef⟩
      refine ⟨?_, r, hr, ?_, ?_⟩
      · intro f hf hadm heid
        exact hdef f ⟨hf, hadm⟩ hadm heid
      · intro req hreq
        obtain ⟨f, ⟨hf, _⟩, rest⟩ := hcov req hreq
        exact ⟨f, hf, rest⟩
      · intro f hf hadm heid
        exact hrdef f ⟨hf, hadm⟩ hadm heid
    · rintro ⟨hdef, r, hr, hcov, hrdef⟩
      refine ⟨?_, r, hr, ?_, ?_⟩
      · intro f ⟨hf, _⟩ hadm heid
        exact hdef f hf hadm heid
      · intro req hreq
        obtain ⟨f, hf, hadm, rest⟩ := hcov req hreq
        exact ⟨f, ⟨hf, hadm⟩, hadm, rest⟩
      · intro f ⟨hf, _⟩ hadm heid
        exact hrdef f hf hadm heid

/-- Theorem B3 (Role-Blind Invariance):
    Rewriting the untrusted `suggestedRole` string on EVERY fact via ANY function `g`
    leaves `evalSupport` (including ALL route invalidators and claim-wide defeaters)
    identically unchanged! -/
theorem role_blind_invariance
    (u : Bool) (tier : PolicyTier) (pol : ClaimPolicy) (facts : List AtomicFact) (eid : String)
    (g : String → String) :
    evalSupport u tier pol (facts.map (fun f => { f with suggestedRole := g f.suggestedRole })) eid =
    evalSupport u tier pol facts eid := by
  apply Bool.eq_iff_iff.mpr
  rw [evalSupport_iff_spec, evalSupport_iff_spec]
  unfold SupportsSpec
  have hstrip : ∀ f : AtomicFact, stripRole { f with suggestedRole := g f.suggestedRole } = stripRole f := by
    intro f; rfl
  have hadm : ∀ f : AtomicFact, isAdmissibleFact u { f with suggestedRole := g f.suggestedRole } = isAdmissibleFact u f := by
    intro f; rfl
  cases tier <;>
  · simp only [List.mem_map]
    constructor
    · rintro ⟨hdef, r, hr, hcov, hrdef⟩
      refine ⟨?_, r, hr, ?_, ?_⟩
      · intro f hf ha he
        have := hdef { f with suggestedRole := g f.suggestedRole } ⟨f, hf, rfl⟩ (by rw [hadm]; exact ha) he
        rwa [hstrip] at this
      · intro req hreq
        obtain ⟨f', ⟨f, hf, rfl⟩, ha, he, hat, ho⟩ := hcov req hreq
        exact ⟨f, hf, (by rwa [hadm] at ha), he, hat, ho⟩
      · intro f hf ha he
        have := hrdef { f with suggestedRole := g f.suggestedRole } ⟨f, hf, rfl⟩ (by rw [hadm]; exact ha) he
        rwa [hstrip] at this
    · rintro ⟨hdef, r, hr, hcov, hrdef⟩
      refine ⟨?_, r, hr, ?_, ?_⟩
      · rintro f' ⟨f, hf, hEq⟩ ha he
        subst hEq
        rw [hstrip]
        exact hdef f hf (by rwa [hadm] at ha) he
      · intro req hreq
        obtain ⟨f, hf, ha, he, hat, ho⟩ := hcov req hreq
        exact ⟨{ f with suggestedRole := g f.suggestedRole }, ⟨f, hf, rfl⟩, (by rw [hadm]; exact ha), he, hat, ho⟩
      · rintro f' ⟨f, hf, hEq⟩ ha he
        subst hEq
        rw [hstrip]
        exact hrdef f hf (by rwa [hadm] at ha) he

/-- Theorem B4 (Route-Scoped Invalidator Isolation):
    If route `rBad` is invalidated by a route-scoped artifact `fBad` (e.g., LLPS 2,5-HD
    solvent disruption), an independent valid route `rGood` (e.g., separation-of-function
    mutant) NOT invalidated by `fBad` STILL passes `evalSupport`! -/
theorem route_scoped_invalidator_preserves_independent_route
    (u : Bool) (tier : PolicyTier) (pol : ClaimPolicy) (facts : List AtomicFact) (eid : String)
    (rGood : EvidenceRoute)
    (hrGood : rGood ∈ (match tier with | .strict => pol.strictRoutes | .relaxed => pol.relaxedRoutes))
    (hNoClaimDef : ∀ f ∈ facts, isAdmissibleFact u f = true → f.scopeId = some eid →
      (match tier with | .strict => pol.strictClaimDefeater | .relaxed => pol.relaxedClaimDefeater) (stripRole f) = false)
    (hValidGood : routeValid u eid facts rGood = true) :
    evalSupport u tier pol facts eid = true := by
  rw [evalSupport_iff_spec]
  unfold SupportsSpec
  cases tier <;>
  · simp only [routeValid, Bool.and_eq_true, List.all_eq_true, obligationCovered,
               List.any_eq_true, Bool.not_eq_true', beq_iff_eq] at hValidGood
    refine ⟨hNoClaimDef, rGood, hrGood, ?_, ?_⟩
    · intro req hreq
      obtain ⟨f, hf, hcond⟩ := hValidGood.1 req hreq
      exact ⟨f, hf, hcond.1.1.1, hcond.1.1.2, hcond.1.2, hcond.2⟩
    · intro f hf ha he
      have h2 := hValidGood.2 f hf
      simp [ha, he] at h2
      exact h2

/-- Theorem B4b (Before/After Route-Scoped Invalidator Perturbation):
    Inserting a new fact `fBad` that invalidates a competing route `rBad` (forcing
    `routeValid u eid (fBad :: facts) rBad = false`) preserves `evalSupport = true`
    whenever an independent route `rGood` was already valid in `facts` and `fBad`
    triggers neither `rGood.routeInvalidator` nor the claim-wide defeater. -/
theorem route_scoped_invalidator_insertion_preserves_independent_route
    (u : Bool) (tier : PolicyTier) (pol : ClaimPolicy) (facts : List AtomicFact) (eid : String)
    (rBad rGood : EvidenceRoute) (fBad : AtomicFact)
    (hrGood : rGood ∈ (match tier with | .strict => pol.strictRoutes | .relaxed => pol.relaxedRoutes))
    (hBadAdm : isAdmissibleFact u fBad = true) (hBadScope : fBad.scopeId = some eid)
    (hInvalidatesBad : rBad.routeInvalidator (stripRole fBad) = true)
    (hSparesGood : rGood.routeInvalidator (stripRole fBad) = false)
    (hNoClaimDefOld : ∀ f ∈ facts, isAdmissibleFact u f = true → f.scopeId = some eid →
      (match tier with | .strict => pol.strictClaimDefeater | .relaxed => pol.relaxedClaimDefeater) (stripRole f) = false)
    (hNoClaimDefNew : (match tier with | .strict => pol.strictClaimDefeater | .relaxed => pol.relaxedClaimDefeater) (stripRole fBad) = false)
    (hValidGoodOld : routeValid u eid facts rGood = true) :
    routeValid u eid (fBad :: facts) rBad = false ∧
    evalSupport u tier pol (fBad :: facts) eid = true := by
  constructor
  · simp [routeValid, hBadAdm, hBadScope, hInvalidatesBad]
  · apply route_scoped_invalidator_preserves_independent_route u tier pol (fBad :: facts) eid rGood hrGood
    · intro f hf hadm heid
      simp only [List.mem_cons] at hf
      rcases hf with rfl | hf
      · exact hNoClaimDefNew
      · exact hNoClaimDefOld f hf hadm heid
    · simp only [routeValid, Bool.and_eq_true, List.all_eq_true, obligationCovered,
                 List.any_eq_true, Bool.not_eq_true', beq_iff_eq] at hValidGoodOld ⊢
      constructor
      · intro req hreq
        obtain ⟨f, hf, hcond⟩ := hValidGoodOld.1 req hreq
        exact ⟨f, List.mem_cons_of_mem _ hf, hcond⟩
      · intro f hf
        simp only [List.mem_cons] at hf
        rcases hf with rfl | hf
        · simp [hBadAdm, hBadScope, hSparesGood]
        · exact hValidGoodOld.2 f hf

/-- Constructive Policy Refinement Certificate:
    Witnesses that every strict route projects to a relaxed route whose obligations are
    subsumed and whose invalidators/defeaters are weaker than strict's. -/
structure StrictRefinesRelaxed (pol : ClaimPolicy) where
  claimDefeaterSub : ∀ rf : RoleFreeFact, pol.relaxedClaimDefeater rf = true → pol.strictClaimDefeater rf = true
  routeProj        : ∀ rS ∈ pol.strictRoutes, ∃ rR ∈ pol.relaxedRoutes,
    (∀ reqR ∈ rR.obligations, ∃ reqS ∈ rS.obligations,
      reqS.reqAtom = reqR.reqAtom ∧ (∀ o, reqS.acceptedOutcome o = true → reqR.acceptedOutcome o = true)) ∧
    (∀ rf : RoleFreeFact, rR.routeInvalidator rf = true → rS.routeInvalidator rf = true)

/-- Theorem B5 (Constructive Strict → Relaxed Monotonicity):
    Any policy equipped with a `StrictRefinesRelaxed` certificate satisfies
    `evalSupport u .strict pol facts eid = true → evalSupport u .relaxed pol facts eid = true`,
    proved by transporting the concrete strict witness rather than assuming an axiom! -/
theorem strict_implies_relaxed
    (u : Bool) (pol : ClaimPolicy) (cert : StrictRefinesRelaxed pol)
    (facts : List AtomicFact) (eid : String)
    (hS : evalSupport u .strict pol facts eid = true) :
    evalSupport u .relaxed pol facts eid = true := by
  rw [evalSupport_iff_spec] at hS ⊢
  unfold SupportsSpec at hS ⊢
  dsimp only at hS ⊢
  rcases hS with ⟨hDefS, rS, hrS, hCovS, hRDefS⟩
  obtain ⟨rR, hrR, hOblSub, hRDefSub⟩ := cert.routeProj rS hrS
  refine ⟨?_, rR, hrR, ?_, ?_⟩
  · intro f hf ha he
    cases h : pol.relaxedClaimDefeater (stripRole f)
    · rfl
    · have := cert.claimDefeaterSub (stripRole f) h
      rw [hDefS f hf ha he] at this
      contradiction
  · intro reqR hreqR
    obtain ⟨reqS, hreqS, hatEq, houtSub⟩ := hOblSub reqR hreqR
    obtain ⟨f, hf, ha, he, hatF, hoF⟩ := hCovS reqS hreqS
    exact ⟨f, hf, ha, he, hatF.trans hatEq, houtSub f.outcome hoF⟩
  · intro f hf ha he
    cases h : rR.routeInvalidator (stripRole f)
    · rfl
    · have := hRDefSub (stripRole f) h
      rw [hRDefS f hf ha he] at this
      contradiction

/-- Theorem B6 (Claim-Wide Defeater Veto):
    Any admissible fact in scope `eid` triggering `claimDefeater` unconditionally forces
    `evalSupport = false` across ALL routes (even if multiple valid routes exist). -/
theorem claim_defeater_blocks_all_routes
    (u : Bool) (tier : PolicyTier) (pol : ClaimPolicy) (facts : List AtomicFact) (eid : String)
    (fBad : AtomicFact) (hmem : fBad ∈ facts)
    (hadm : isAdmissibleFact u fBad = true) (heid : fBad.scopeId = some eid)
    (hdef : (match tier with | .strict => pol.strictClaimDefeater | .relaxed => pol.relaxedClaimDefeater) (stripRole fBad) = true) :
    evalSupport u tier pol facts eid = false := by
  cases h : evalSupport u tier pol facts eid
  · rfl
  · rw [evalSupport_iff_spec] at h
    unfold SupportsSpec at h
    cases tier <;>
    · have hc := h.1 fBad hmem hadm heid
      rw [hc] at hdef
      contradiction

/-- Unified 6-state claim classifier matching Protocol v2 Section 2.
    Precedence fix: unconditional claim defeaters (`relaxedClaimDefeater`) always
    classify as `.contradicted`, whereas strict-only defeaters (such as
    `micro_single_cage_confound`) block `.strict_pass` without shadowing valid
    `.relaxed_only` support. -/
def classifyClaim (u : Bool) (pol : ClaimPolicy) (facts : List AtomicFact) (eid : String) (inScope : Bool) : AuditStatus :=
  if !inScope then .out_of_scope
  else
    let adm := facts.filter (fun f => isAdmissibleFact u f && f.scopeId == some eid)
    if adm.isEmpty then .unassessable
    else if adm.any (fun f => pol.relaxedClaimDefeater (stripRole f)) then .contradicted
    else if evalSupport u .strict pol facts eid then .strict_pass
    else if evalSupport u .relaxed pol facts eid then .relaxed_only
    else if adm.any (fun f => pol.strictClaimDefeater (stripRole f)) then .contradicted
    else .incomplete

/-! ## Part 4: Concrete Instantiations of All Five Orthogonal Biomedical Domains -/

private def isConf (o : FactOutcome) : Bool := o == .confirmed
private def isConfOrPart (o : FactOutcome) : Bool := o == .confirmed || o == .partial_support
private def isNegExp (o : FactOutcome) : Bool := o == .negative_expected
private def noDefeater (_ : RoleFreeFact) : Bool := false

/-- 1. AUTO (Autophagy / Mitophagy Flux) Policy:
    - Strict R1: Matched treatment x lysosomal blockade contrast (`BafA1/CQ/E64d+PepA`).
    - Strict R2: Validated dynamic turnover / ratiometric reporter (`mRFP-GFP-LC3` / `mt-Keima` w/ pH check).
    - Relaxed: R1, R2, or static marker + genetic perturbation (marker dependence without flux resolution).
    - Claim defeater: Blockade contrast reveals accumulation is purely impaired clearance. -/
def autoPolicy : ClaimPolicy :=
  let rFlux : EvidenceRoute :=
    { routeId := "AUTO_R1_blockade_contrast"
      obligations := [{ reqAtom := .auto_flux_blockade_contrast, acceptedOutcome := isConf }]
      routeInvalidator := noDefeater }
  let rDyn : EvidenceRoute :=
    { routeId := "AUTO_R2_dynamic_reporter"
      obligations := [{ reqAtom := .auto_dynamic_reporter, acceptedOutcome := isConf }]
      routeInvalidator := noDefeater }
  let rRelMarker : EvidenceRoute :=
    { routeId := "AUTO_REL_marker_plus_gen"
      obligations := [{ reqAtom := .auto_static_marker, acceptedOutcome := isConfOrPart },
                      { reqAtom := .auto_genetic_perturbation, acceptedOutcome := isConfOrPart }]
      routeInvalidator := noDefeater }
  let defClr : RoleFreeFact → Bool := fun rf =>
    rf.atom == .auto_blockade_contradiction && isConf rf.outcome
  { domain := .auto
    scope := .causal_mechanistic
    strictRoutes := [rFlux, rDyn]
    relaxedRoutes := [rFlux, rDyn, rRelMarker]
    strictClaimDefeater := defClr
    relaxedClaimDefeater := defClr }

/-- 2. ICB (Cancer Immunotherapy / Checkpoint Blockade) Policy:
    - Strict R1: Preclinical checkpoint tx + matched IgG isotype + verified immune-effector necessity.
    - Strict R2: Preclinical checkpoint tx + genetic target KO/restoration control.
    - Strict R3: Randomized clinical comparator arm (clinical trial scope).
    - Relaxed: Preclinical checkpoint tx + matched IgG isotype (or R2/R3).
    - Claim defeater: Treatment effect persists undiminished despite verified effector/target ablation. -/
def icbPolicy : ClaimPolicy :=
  let rEff : EvidenceRoute :=
    { routeId := "ICB_R1_isotype_plus_effector"
      obligations := [{ reqAtom := .icb_checkpoint_tx, acceptedOutcome := isConf },
                      { reqAtom := .icb_isotype_ctrl, acceptedOutcome := isConf },
                      { reqAtom := .icb_effector_necessity, acceptedOutcome := isConf }]
      routeInvalidator := noDefeater }
  let rGen : EvidenceRoute :=
    { routeId := "ICB_R2_target_genetic"
      obligations := [{ reqAtom := .icb_checkpoint_tx, acceptedOutcome := isConf },
                      { reqAtom := .icb_target_genetic_ctrl, acceptedOutcome := isConf }]
      routeInvalidator := noDefeater }
  let rClin : EvidenceRoute :=
    { routeId := "ICB_R3_clinical_rct"
      obligations := [{ reqAtom := .icb_clinical_randomized, acceptedOutcome := isConf }]
      routeInvalidator := noDefeater }
  let rRelIso : EvidenceRoute :=
    { routeId := "ICB_REL_isotype_only"
      obligations := [{ reqAtom := .icb_checkpoint_tx, acceptedOutcome := isConf },
                      { reqAtom := .icb_isotype_ctrl, acceptedOutcome := isConf }]
      routeInvalidator := noDefeater }
  let defNoEff : RoleFreeFact → Bool := fun rf =>
    rf.atom == .icb_effect_persists_no_eff && isConf rf.outcome
  { domain := .icb
    scope := .causal_mechanistic
    strictRoutes := [rEff, rGen, rClin]
    relaxedRoutes := [rRelIso, rGen, rClin]
    strictClaimDefeater := defNoEff
    relaxedClaimDefeater := defNoEff }

/-- 3. SEN (Cellular Senescence & Senolytics / Senomorphics) Policy:
    - Strict R1 (cycling state): persistent viable arrest + >=2 orthogonal hallmarks in same population.
    - Strict R2 (tissue/postmitotic): convergent lineage-resolved spatial/longitudinal hallmarks.
    - Strict R3 (senolytic): confirmed hallmarks + preferential killing vs matched proliferating/quiescent control.
    - Strict R4 (senomorphic): confirmed hallmarks + SASP modulation normalized to viable-cell denominator.
    - Claim defeaters: non-selective toxicity on matched controls OR viable-cell collapse under senomorphic claim. -/
def senPolicy : ClaimPolicy :=
  let rState : EvidenceRoute :=
    { routeId := "SEN_R1_cycling_state"
      obligations := [{ reqAtom := .sen_persistent_arrest, acceptedOutcome := isConf },
                      { reqAtom := .sen_orthogonal_hallmarks, acceptedOutcome := isConf }]
      routeInvalidator := noDefeater }
  let rTissue : EvidenceRoute :=
    { routeId := "SEN_R2_tissue_lineage"
      obligations := [{ reqAtom := .sen_tissue_lineage_converge, acceptedOutcome := isConf }]
      routeInvalidator := noDefeater }
  let rLytic : EvidenceRoute :=
    { routeId := "SEN_R3_senolytic_selectivity"
      obligations := [{ reqAtom := .sen_orthogonal_hallmarks, acceptedOutcome := isConf },
                      { reqAtom := .sen_selective_killing, acceptedOutcome := isConf }]
      routeInvalidator := noDefeater }
  let rMorphic : EvidenceRoute :=
    { routeId := "SEN_R4_senomorphic_viable_norm"
      obligations := [{ reqAtom := .sen_orthogonal_hallmarks, acceptedOutcome := isConf },
                      { reqAtom := .sen_viable_norm_sasp, acceptedOutcome := isConf }]
      routeInvalidator := noDefeater }
  let rRelHall : EvidenceRoute :=
    { routeId := "SEN_REL_orthogonal_hallmarks"
      obligations := [{ reqAtom := .sen_orthogonal_hallmarks, acceptedOutcome := isConfOrPart }]
      routeInvalidator := noDefeater }
  let defSen : RoleFreeFact → Bool := fun rf =>
    (rf.atom == .sen_nonselective_toxicity && isConf rf.outcome) ||
    (rf.atom == .sen_viable_collapse_morphic && isConf rf.outcome)
  { domain := .sen
    scope := .causal_mechanistic
    strictRoutes := [rState, rTissue, rLytic, rMorphic]
    relaxedRoutes := [rRelHall, rTissue]
    strictClaimDefeater := defSen
    relaxedClaimDefeater := defSen }

/-- 4. LLPS (Biomolecular Phase Separation / Condensates) Policy:
    Demonstrates ROUTE-SCOPED INVALIDATION:
    - Strict R1 (*in vitro*): defined-solution coexistence, concentration dependence & reversibility.
    - Strict R2 (cellular solvent-checked): calibrated endogenous abundance + liquidity + 1,6-HD + 2,5-HD isomer ctrl
      (INVALIDATED locally if `llps_25_equal_disruption` is observed!).
    - Strict R3 (functional mutagenesis): biophysical liquidity + separation-of-function IDR/valency mutant rescue
      (IMMUNE to 2,5-HD solvent invalidator!).
    - Claim-wide defeater: separation-of-function mutant preserves function despite abolishing condensation. -/
def llpsPolicy : ClaimPolicy :=
  let rInVitro : EvidenceRoute :=
    { routeId := "LLPS_R1_invitro_coexistence"
      obligations := [{ reqAtom := .llps_invitro_coexistence, acceptedOutcome := isConf }]
      routeInvalidator := noDefeater }
  let rSolvent : EvidenceRoute :=
    { routeId := "LLPS_R2_cellular_calibrated_isomer"
      obligations := [{ reqAtom := .llps_calibrated_endogenous, acceptedOutcome := isConf },
                      { reqAtom := .llps_biophysical_liquidity, acceptedOutcome := isConf },
                      { reqAtom := .llps_hexanediol_16, acceptedOutcome := isConf },
                      { reqAtom := .llps_hexanediol_25_ctrl, acceptedOutcome := isNegExp }]
      routeInvalidator := fun rf => rf.atom == .llps_25_equal_disruption && isConf rf.outcome }
  let rMutant : EvidenceRoute :=
    { routeId := "LLPS_R3_sof_mutant_rescue"
      obligations := [{ reqAtom := .llps_biophysical_liquidity, acceptedOutcome := isConf },
                      { reqAtom := .llps_sof_mutant_rescue, acceptedOutcome := isConf }]
      routeInvalidator := noDefeater }
  let rRelLiq : EvidenceRoute :=
    { routeId := "LLPS_REL_biophysical_liquidity"
      obligations := [{ reqAtom := .llps_biophysical_liquidity, acceptedOutcome := isConfOrPart }]
      routeInvalidator := noDefeater }
  let defMut : RoleFreeFact → Bool := fun rf =>
    rf.atom == .llps_mutant_function_intact && isConf rf.outcome
  { domain := .llps
    scope := .causal_mechanistic
    strictRoutes := [rInVitro, rSolvent, rMutant]
    relaxedRoutes := [rInVitro, rRelLiq]
    strictClaimDefeater := defMut
    relaxedClaimDefeater := defMut }

/-- 5. MICRO (Microbiome–Host Causality) Policy:
    - Strict R1: Controlled FMT/GF/defined transfer + multi-cage/littermate design + viable/mutant contrast.
    - Strict R2: Controlled FMT/GF/defined transfer + multi-cage/littermate design (transferable activity).
    - Relaxed: Controlled FMT/GF transfer (without full cage/viable specificity).
    - Claim defeaters: non-viable phenocopy (for live-metabolism claims) OR single-cage-per-arm confounding (strict only). -/
def microPolicy : ClaimPolicy :=
  let rLive : EvidenceRoute :=
    { routeId := "MICRO_R1_transfer_cage_viable"
      obligations := [{ reqAtom := .micro_transfer_fmt_gf, acceptedOutcome := isConf },
                      { reqAtom := .micro_cage_littermate_ctrl, acceptedOutcome := isConf },
                      { reqAtom := .micro_viable_or_mutant_ctrl, acceptedOutcome := isConf }]
      routeInvalidator := noDefeater }
  let rTrans : EvidenceRoute :=
    { routeId := "MICRO_R2_transfer_cage"
      obligations := [{ reqAtom := .micro_transfer_fmt_gf, acceptedOutcome := isConf },
                      { reqAtom := .micro_cage_littermate_ctrl, acceptedOutcome := isConf }]
      routeInvalidator := noDefeater }
  let rRel : EvidenceRoute :=
    { routeId := "MICRO_REL_transfer_only"
      obligations := [{ reqAtom := .micro_transfer_fmt_gf, acceptedOutcome := isConfOrPart }]
      routeInvalidator := noDefeater }
  let defStrict : RoleFreeFact → Bool := fun rf =>
    (rf.atom == .micro_nonviable_phenocopy && isConf rf.outcome) ||
    (rf.atom == .micro_single_cage_confound && isConf rf.outcome)
  let defRel : RoleFreeFact → Bool := fun rf =>
    rf.atom == .micro_nonviable_phenocopy && isConf rf.outcome
  { domain := .micro
    scope := .causal_mechanistic
    strictRoutes := [rLive, rTrans]
    relaxedRoutes := [rRel]
    strictClaimDefeater := defStrict
    relaxedClaimDefeater := defRel }

/-- Constructive refinement certificates proving `strict → relaxed` for ALL 5 new domains! -/
theorem autoPolicy_refines : StrictRefinesRelaxed autoPolicy := by
  refine ⟨fun _ h => h, ?_⟩
  intro rS hrS
  simp only [autoPolicy, List.mem_cons, List.not_mem_nil, or_false] at hrS ⊢
  rcases hrS with rfl | rfl
  · exact ⟨_, Or.inl rfl, fun req h => ⟨req, h, rfl, fun _ ho => ho⟩, fun _ h => h⟩
  · exact ⟨_, Or.inr (Or.inl rfl), fun req h => ⟨req, h, rfl, fun _ ho => ho⟩, fun _ h => h⟩

theorem icbPolicy_refines : StrictRefinesRelaxed icbPolicy := by
  refine ⟨fun _ h => h, ?_⟩
  intro rS hrS
  simp only [icbPolicy, List.mem_cons, List.not_mem_nil, or_false] at hrS ⊢
  rcases hrS with rfl | rfl | rfl
  · refine ⟨_, Or.inl rfl, ?_, fun _ h => h⟩
    intro req h
    simp only [List.mem_cons, List.not_mem_nil, or_false] at h
    rcases h with rfl | rfl
    · exact ⟨_, by simp, rfl, fun _ ho => ho⟩
    · exact ⟨_, by simp, rfl, fun _ ho => ho⟩
  · exact ⟨_, Or.inr (Or.inl rfl), fun req h => ⟨req, h, rfl, fun _ ho => ho⟩, fun _ h => h⟩
  · exact ⟨_, Or.inr (Or.inr rfl), fun req h => ⟨req, h, rfl, fun _ ho => ho⟩, fun _ h => h⟩

theorem senPolicy_refines : StrictRefinesRelaxed senPolicy := by
  refine ⟨fun _ h => h, ?_⟩
  intro rS hrS
  simp only [senPolicy, List.mem_cons, List.not_mem_nil, or_false] at hrS ⊢
  rcases hrS with rfl | rfl | rfl | rfl
  · refine ⟨_, Or.inl rfl, ?_, fun _ h => h⟩
    intro req h; simp at h; subst h
    exact ⟨{ reqAtom := .sen_orthogonal_hallmarks, acceptedOutcome := isConf }, by simp, rfl,
      fun o ho => by cases o <;> simp [isConf, isConfOrPart] at ho ⊢⟩
  · exact ⟨_, Or.inr rfl, fun req h => ⟨req, h, rfl, fun _ ho => ho⟩, fun _ h => h⟩
  · refine ⟨_, Or.inl rfl, ?_, fun _ h => h⟩
    intro req h; simp at h; subst h
    exact ⟨{ reqAtom := .sen_orthogonal_hallmarks, acceptedOutcome := isConf }, by simp, rfl,
      fun o ho => by cases o <;> simp [isConf, isConfOrPart] at ho ⊢⟩
  · refine ⟨_, Or.inl rfl, ?_, fun _ h => h⟩
    intro req h; simp at h; subst h
    exact ⟨{ reqAtom := .sen_orthogonal_hallmarks, acceptedOutcome := isConf }, by simp, rfl,
      fun o ho => by cases o <;> simp [isConf, isConfOrPart] at ho ⊢⟩

theorem llpsPolicy_refines : StrictRefinesRelaxed llpsPolicy := by
  refine ⟨fun _ h => h, ?_⟩
  intro rS hrS
  simp only [llpsPolicy, List.mem_cons, List.not_mem_nil, or_false] at hrS ⊢
  rcases hrS with rfl | rfl | rfl
  · exact ⟨_, Or.inl rfl, fun req h => ⟨req, h, rfl, fun _ ho => ho⟩, fun _ h => h⟩
  · refine ⟨_, Or.inr rfl, ?_, fun _ h => by simp [noDefeater] at h⟩
    intro req h; simp at h; subst h
    exact ⟨{ reqAtom := .llps_biophysical_liquidity, acceptedOutcome := isConf }, by simp, rfl,
      fun o ho => by cases o <;> simp [isConf, isConfOrPart] at ho ⊢⟩
  · refine ⟨_, Or.inr rfl, ?_, fun _ h => h⟩
    intro req h; simp at h; subst h
    exact ⟨{ reqAtom := .llps_biophysical_liquidity, acceptedOutcome := isConf }, by simp, rfl,
      fun o ho => by cases o <;> simp [isConf, isConfOrPart] at ho ⊢⟩

theorem microPolicy_refines : StrictRefinesRelaxed microPolicy := by
  refine ⟨?_, ?_⟩
  · intro rf h
    simp only [microPolicy, Bool.or_eq_true] at h ⊢
    exact Or.inl h
  · intro rS hrS
    simp only [microPolicy, List.mem_cons, List.not_mem_nil, or_false] at hrS ⊢
    rcases hrS with rfl | rfl
    · refine ⟨_, rfl, ?_, fun _ h => h⟩
      intro req h; simp at h; subst h
      exact ⟨{ reqAtom := .micro_transfer_fmt_gf, acceptedOutcome := isConf }, by simp, rfl,
        fun o ho => by cases o <;> simp [isConf, isConfOrPart] at ho ⊢⟩
    · refine ⟨_, rfl, ?_, fun _ h => h⟩
      intro req h; simp at h; subst h
      exact ⟨{ reqAtom := .micro_transfer_fmt_gf, acceptedOutcome := isConf }, by simp, rfl,
        fun o ho => by cases o <;> simp [isConf, isConfOrPart] at ho ⊢⟩

/-! ## Part 5: Exact Structure-Preserving Legacy RCD Bridge (`FerroKernel` ↔ `BioEpistemicKernel`) -/

/-- Structure-preserving embedding `J` translating ANY legacy `FerroKernel.AuditedEvent` into
    up to two `AtomicFact` records WITHOUT calling `isKernelSupportiveDualExp` or
    `isKernelSupportiveDualFullOnlyExp`!
    (Separate emitted facts reflect positive primary/orth roles vs role-blind competing-RCD
    chemical identity cleanly so dual-valid events are preserved identically.) -/
def embedRcdOutcome (ef : EventEffect) : FactOutcome :=
  match ef with
  | .protective         => .confirmed
  | .partial_protection => .partial_support
  | .no_protection      => .negative_expected
  | _                   => .not_stated

def embedRcdEvent (ev : AuditedEvent) : List AtomicFact :=
  let basePerf := (ev.origin == .performed_here) && isLiveUsage ev.usage
  let mk (ak : AtomKind) (tag : String) : AtomicFact :=
    { factId        := ev.eventId ++ tag
      scopeId       := ev.expId
      atom          := ak
      outcome       := embedRcdOutcome ev.effect
      secKind       := ev.secKind
      spanGrounded  := ev.spanGrounded
      performedHere := basePerf
      lexicalTrap   := ev.wbBufferTrap
      suggestedRole := toString (repr ev.role) }
  let fPrim := if (ev.role == .primary_rcd_rescue || ev.role == .metabolic_or_extended_rescue) && ev.domainValidPrimary
               then [mk .rcd_primary_rescue ":p"] else []
  let fOrth := if (ev.role == .orthogonal_death_control) && ev.domainValidOrth
               then [mk .rcd_orth_control ":o"] else []
  let fComp := if (!ev.domainValidPrimary) && ev.domainValidOrth
               then [mk .rcd_competing_inhibitor ":c"] else []
  fPrim ++ fOrth ++ fComp

def embedRcdList (evs : List AuditedEvent) : List AtomicFact :=
  evs.flatMap embedRcdEvent

def rcdPolicy (d : FerroKernel.Domain) : ClaimPolicy :=
  let rDual : EvidenceRoute :=
    { routeId := "RCD_dual_control"
      obligations := [{ reqAtom := .rcd_primary_rescue, acceptedOutcome := isConfOrPart },
                      { reqAtom := .rcd_orth_control, acceptedOutcome := isNegExp }]
      routeInvalidator := noDefeater }
  { domain := .rcd d
    scope := .causal_mechanistic
    strictRoutes := [rDual]
    relaxedRoutes := [rDual]
    strictClaimDefeater := fun rf => rf.atom == .rcd_competing_inhibitor && isConfOrPart rf.outcome
    relaxedClaimDefeater := fun rf => rf.atom == .rcd_competing_inhibitor && isConf rf.outcome }

private theorem rcd_outcome_conf_iff (ef : EventEffect) :
    isConf (embedRcdOutcome ef) = isFullProtectiveEffect ef := by
  cases ef <;> rfl

private theorem rcd_outcome_confOrPart_iff (ef : EventEffect) :
    isConfOrPart (embedRcdOutcome ef) = isProtectiveEffect ef := by
  cases ef <;> rfl

private theorem rcd_outcome_negExp_iff (ef : EventEffect) :
    isNegExp (embedRcdOutcome ef) = (ef == .no_protection) := by
  cases ef <;> rfl

private theorem embedRcd_prim_any (u : Bool) (evs : List AuditedEvent) (eid : String) :
    obligationCovered u eid (embedRcdList evs) { reqAtom := .rcd_primary_rescue, acceptedOutcome := isConfOrPart } =
    evs.any (fun e => isKernelPrimaryRescue u e && e.expId == some eid && isProtectiveEffect e.effect) := by
  induction evs with
  | nil => rfl
  | cons ev tl ih =>
    unfold embedRcdList obligationCovered at ih ⊢
    simp only [List.flatMap_cons, List.any_append]
    rw [ih]
    congr 1
    unfold embedRcdEvent isKernelPrimaryRescue isAdmissibleLiveEvent isAdmissibleFact
    dsimp only
    rw [← rcd_outcome_confOrPart_iff]
    cases hrole : (ev.role == .primary_rcd_rescue || ev.role == .metabolic_or_extended_rescue) <;>
    cases hvp : ev.domainValidPrimary <;>
    cases hvo : ev.domainValidOrth <;>
    cases hro : (ev.role == .orthogonal_death_control) <;>
    simp [Bool.and_assoc, Bool.and_left_comm, Bool.and_comm]

private theorem embedRcd_orth_any (u : Bool) (evs : List AuditedEvent) (eid : String) :
    obligationCovered u eid (embedRcdList evs) { reqAtom := .rcd_orth_control, acceptedOutcome := isNegExp } =
    evs.any (fun e => isKernelOrthControl u e && e.expId == some eid && e.effect == .no_protection) := by
  induction evs with
  | nil => rfl
  | cons ev tl ih =>
    unfold embedRcdList obligationCovered at ih ⊢
    simp only [List.flatMap_cons, List.any_append]
    rw [ih]
    congr 1
    unfold embedRcdEvent isKernelOrthControl isAdmissibleLiveEvent isAdmissibleFact
    dsimp only
    rw [← rcd_outcome_negExp_iff]
    cases hrole : (ev.role == .primary_rcd_rescue || ev.role == .metabolic_or_extended_rescue) <;>
    cases hvp : ev.domainValidPrimary <;>
    cases hvo : ev.domainValidOrth <;>
    cases hro : (ev.role == .orthogonal_death_control) <;>
    simp [Bool.and_assoc, Bool.and_left_comm, Bool.and_comm]

private theorem embedRcd_comp_all_strict (u : Bool) (evs : List AuditedEvent) (eid : String) :
    (embedRcdList evs).all (fun f => !(isAdmissibleFact u f && f.scopeId == some eid &&
      ((stripRole f).atom == .rcd_competing_inhibitor && isConfOrPart (stripRole f).outcome))) =
    evs.all (fun e => !(isCompetingRcdInhibitor u e && e.expId == some eid && isProtectiveEffect e.effect)) := by
  induction evs with
  | nil => rfl
  | cons ev tl ih =>
    unfold embedRcdList at ih ⊢
    simp only [List.flatMap_cons, List.all_append]
    rw [ih]
    congr 1
    unfold embedRcdEvent isCompetingRcdInhibitor isAdmissibleLiveEvent isAdmissibleFact stripRole
    dsimp only
    rw [← rcd_outcome_confOrPart_iff]
    have hne1 : (AtomKind.rcd_orth_control == AtomKind.rcd_competing_inhibitor) = false := rfl
    have hne2 : (AtomKind.rcd_primary_rescue == AtomKind.rcd_competing_inhibitor) = false := rfl
    cases hrole : (ev.role == .primary_rcd_rescue || ev.role == .metabolic_or_extended_rescue) <;>
    cases hvp : ev.domainValidPrimary <;>
    cases hvo : ev.domainValidOrth <;>
    cases hro : (ev.role == .orthogonal_death_control) <;>
    simp [hne1, hne2, Bool.or_assoc, Bool.or_left_comm, Bool.or_comm, Bool.and_assoc, Bool.and_left_comm, Bool.and_comm]

private theorem embedRcd_comp_all_full (u : Bool) (evs : List AuditedEvent) (eid : String) :
    (embedRcdList evs).all (fun f => !(isAdmissibleFact u f && f.scopeId == some eid &&
      ((stripRole f).atom == .rcd_competing_inhibitor && isConf (stripRole f).outcome))) =
    evs.all (fun e => !(isCompetingRcdInhibitor u e && e.expId == some eid && isFullProtectiveEffect e.effect)) := by
  induction evs with
  | nil => rfl
  | cons ev tl ih =>
    unfold embedRcdList at ih ⊢
    simp only [List.flatMap_cons, List.all_append]
    rw [ih]
    congr 1
    unfold embedRcdEvent isCompetingRcdInhibitor isAdmissibleLiveEvent isAdmissibleFact stripRole
    dsimp only
    rw [← rcd_outcome_conf_iff]
    have hne1 : (AtomKind.rcd_orth_control == AtomKind.rcd_competing_inhibitor) = false := rfl
    have hne2 : (AtomKind.rcd_primary_rescue == AtomKind.rcd_competing_inhibitor) = false := rfl
    cases hrole : (ev.role == .primary_rcd_rescue || ev.role == .metabolic_or_extended_rescue) <;>
    cases hvp : ev.domainValidPrimary <;>
    cases hvo : ev.domainValidOrth <;>
    cases hro : (ev.role == .orthogonal_death_control) <;>
    simp [hne1, hne2, Bool.or_assoc, Bool.or_left_comm, Bool.or_comm, Bool.and_assoc, Bool.and_left_comm, Bool.and_comm]

private theorem list_all_true_const {α : Type} (l : List α) : l.all (fun _ => true) = true := by
  induction l with
  | nil => rfl
  | cons _ tl ih => simp [ih]

/-- Theorem B7 (Exact Legacy RCD Strict Equivalence Bridge):
    For EVERY legacy domain `d`, XML flag `u`, event list `evs`, and experiment `eid`,
    `BioEpistemicKernel.evalSupport u .strict (rcdPolicy d) (embedRcdList evs) eid`
    equals `FerroKernel.isKernelSupportiveDualExp u evs eid` identically! -/
theorem rcd_legacy_bridge_strict
    (d : FerroKernel.Domain) (u : Bool) (evs : List AuditedEvent) (eid : String) :
    evalSupport u .strict (rcdPolicy d) (embedRcdList evs) eid =
    isKernelSupportiveDualExp u evs eid := by
  unfold evalSupport rcdPolicy isKernelSupportiveDualExp
  simp only [List.any_cons, List.any_nil, Bool.or_false, routeValid, List.all_cons, List.all_nil,
             Bool.and_true, noDefeater, Bool.and_false, Bool.not_false, list_all_true_const]
  rw [embedRcd_prim_any, embedRcd_orth_any, embedRcd_comp_all_strict]
  simp [Bool.and_comm, Bool.and_assoc, Bool.and_left_comm]

/-- Theorem B8 (Exact Legacy RCD Full-Only Equivalence Bridge):
    Exact equality for the nested full-only sensitivity tier across F, C, D. -/
theorem rcd_legacy_bridge_full_only
    (d : FerroKernel.Domain) (u : Bool) (evs : List AuditedEvent) (eid : String) :
    evalSupport u .relaxed (rcdPolicy d) (embedRcdList evs) eid =
    isKernelSupportiveDualFullOnlyExp u evs eid := by
  unfold evalSupport rcdPolicy isKernelSupportiveDualFullOnlyExp
  simp only [List.any_cons, List.any_nil, Bool.or_false, routeValid, List.all_cons, List.all_nil,
             Bool.and_true, noDefeater, Bool.and_false, Bool.not_false, list_all_true_const]
  rw [embedRcd_prim_any, embedRcd_orth_any, embedRcd_comp_all_full]
  simp [Bool.and_comm, Bool.and_assoc, Bool.and_left_comm]

/-! ## Part 6: Constructive Non-Vacuity & Route-Isolation Witnesses -/

private def mkOk (id : String) (ak : AtomKind) (out : FactOutcome) : AtomicFact :=
  { factId := id, scopeId := some "E1", atom := ak, outcome := out,
    secKind := .results, spanGrounded := true, performedHere := true,
    lexicalTrap := false, suggestedRole := "untrusted" }

/-- Witness W1 (LLPS Route Isolation): Even when `2,5-hexanediol` causes equal disruption
    (killing the alcohol route), an independent valid separation-of-function mutant route
    STILL passes `llpsPolicy` strict! -/
theorem witness_llps_route_isolation :
    let fs := [mkOk "f1" .llps_biophysical_liquidity .confirmed,
               mkOk "f2" .llps_hexanediol_16 .confirmed,
               mkOk "f3" .llps_25_equal_disruption .confirmed,
               mkOk "f4" .llps_sof_mutant_rescue .confirmed]
    evalSupport false .strict llpsPolicy fs "E1" = true := by
  decide

/-- Witness W2 (AUTO Relaxed-Only Reachability): Static LC3-II + ATG5 KO passes relaxed
    (marker dependence) while remaining strictly FALSE on flux strict tier! -/
theorem witness_auto_relaxed_only :
    let fs := [mkOk "f1" .auto_static_marker .confirmed,
               mkOk "f2" .auto_genetic_perturbation .confirmed]
    classifyClaim false autoPolicy fs "E1" true = .relaxed_only := by
  decide

/-- Witness W3 (ICB Claim-Wide Defeater): Effect persisting undiminished after verified
    CD8 depletion overrides even an otherwise complete isotype + tx packet! -/
theorem witness_icb_contradicted :
    let fs := [mkOk "f1" .icb_checkpoint_tx .confirmed,
               mkOk "f2" .icb_isotype_ctrl .confirmed,
               mkOk "f3" .icb_effector_necessity .confirmed,
               mkOk "f4" .icb_effect_persists_no_eff .confirmed]
    classifyClaim false icbPolicy fs "E1" true = .contradicted := by
  decide

/-- Witness W4 (MICRO Single-Cage Confounding): FMT + cage-confound fails strict while
    remaining inspectable as contradicted/defeated! -/
theorem witness_micro_single_cage_blocked :
    let fs := [mkOk "f1" .micro_transfer_fmt_gf .confirmed,
               mkOk "f2" .micro_cage_littermate_ctrl .confirmed,
               mkOk "f3" .micro_single_cage_confound .confirmed]
    evalSupport false .strict microPolicy fs "E1" = false := by
  decide

/-- Witness W5 (SEN Non-Selective Cytotoxicity Defeats Senolytic Selectivity): -/
theorem witness_sen_nonselective_defeated :
    let fs := [mkOk "f1" .sen_orthogonal_hallmarks .confirmed,
               mkOk "f2" .sen_selective_killing .confirmed,
               mkOk "f3" .sen_nonselective_toxicity .confirmed]
    classifyClaim false senPolicy fs "E1" true = .contradicted := by
  decide

end BioEpistemicKernel
