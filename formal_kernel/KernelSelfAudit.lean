/-
  KernelSelfAudit.lean — Genuine Universal Kernel Invariants & Boundary Certificates (Lean 4.36.0)

  Certifies structural invariants across `BioEpistemicKernel.lean`, `FerroKernel.lean`,
  and `BioMechanisticLogic.lean` with ZERO `sorry` and ZERO custom axioms:
    1. `all_six_instantiated_policies_nonempty_obligations`: None of the six instantiated
       domain policies (`AUTO`, `ICB`, `SEN`, `LLPS`, `MICRO`, `RCD`) can vacuously pass on [].
    2. `nonempty_policy_blocks_empty_facts`: Universal theorem blocking empty-fact pass.
    3. `micro_single_cage_blocks_strict_preserves_relaxed`: Certifies the fixed `classifyClaim`
       precedence: strict-only confounders block `.strict_pass` without shadowing `.relaxed_only`.
    4. `stepwise_detects_double_cancellation`: Proves endpoint-only 3-hop parity misses
       double-cancellation (`(-1)*(-1) = +1`), whereas stepwise checking catches it.
    5. `zero_dose_always_rejected`: Certifies fail-closed rejection of `doseNm = 0`.
    6. `kitagawa_stratum_exact_identity` & `kitagawa_list_exact_identity`: Universal exact
       integer Kitagawa decomposition identity across any finite stratification.
    7. `xor_parity_3hop_characterization`: Universal 3-hop XOR edge-parity law over nonzero signs.
-/

import FerroKernel
import BioEpistemicKernel
import BioMechanisticLogic

namespace KernelSelfAudit

open FerroKernel
open BioEpistemicKernel
open BioMechanisticLogic

/-- Well-formedness predicate banning empty routes and empty obligation lists. -/
def policyHasNonemptyObligations (pol : ClaimPolicy) : Bool :=
  !pol.strictRoutes.isEmpty &&
  !pol.relaxedRoutes.isEmpty &&
  pol.strictRoutes.all (fun r => !r.obligations.isEmpty) &&
  pol.relaxedRoutes.all (fun r => !r.obligations.isEmpty)

/-- All six instantiated domain policies satisfy non-empty obligation well-formedness. -/
theorem all_six_instantiated_policies_nonempty_obligations :
    policyHasNonemptyObligations autoPolicy = true ∧
    policyHasNonemptyObligations icbPolicy = true ∧
    policyHasNonemptyObligations senPolicy = true ∧
    policyHasNonemptyObligations llpsPolicy = true ∧
    policyHasNonemptyObligations microPolicy = true ∧
    policyHasNonemptyObligations (rcdPolicy .F) = true ∧
    policyHasNonemptyObligations (rcdPolicy .C) = true ∧
    policyHasNonemptyObligations (rcdPolicy .D) = true := by
  decide

/-- Under any well-formed policy, zero facts never pass `evalSupport` (strict or relaxed). -/
theorem nonempty_policy_blocks_empty_facts
    (u : Bool) (tier : PolicyTier) (pol : ClaimPolicy) (eid : String)
    (hwf : policyHasNonemptyObligations pol = true) :
    evalSupport u tier pol [] eid = false := by
  unfold evalSupport policyHasNonemptyObligations at *
  cases tier <;>
  · dsimp only
    simp only [List.all_nil, Bool.true_and, List.any_eq_false]
    intro r hr
    have hne : (!r.obligations.isEmpty) = true := by
      simp only [Bool.and_eq_true, List.all_eq_true] at hwf
      first
      | exact hwf.1.2 r hr
      | exact hwf.2 r hr
    cases hobs : r.obligations with
    | nil => simp [hobs] at hne
    | cons req rest =>
      simp [routeValid, hobs, obligationCovered]

/-- Fixed `classifyClaim` precedence certificate: on a `MICRO` study with confirmed `FMT`
    and `micro_single_cage_confound` (no non-viable phenocopy), strict support is blocked
    while valid relaxed support is preserved as `.relaxed_only` (no longer shadowed). -/
theorem micro_single_cage_blocks_strict_preserves_relaxed :
    let fFmt : AtomicFact :=
      { factId := "f1", scopeId := some "E1", atom := .micro_transfer_fmt_gf, outcome := .confirmed,
        secKind := .results, spanGrounded := true, performedHere := true,
        lexicalTrap := false, suggestedRole := "any" }
    let fCage : AtomicFact :=
      { factId := "f2", scopeId := some "E1", atom := .micro_single_cage_confound, outcome := .confirmed,
        secKind := .results, spanGrounded := true, performedHere := true,
        lexicalTrap := false, suggestedRole := "any" }
    let fs := [fFmt, fCage]
    evalSupport false .strict microPolicy fs "E1" = false ∧
    evalSupport false .relaxed microPolicy fs "E1" = true ∧
    classifyClaim false microPolicy fs "E1" true = .relaxed_only := by
  decide

/-- Stepwise 3-hop checker catching double-cancellation missed by endpoint-only parity. -/
def checkStepwise3Hop (s1 s2 uDir vDir wDir : MechSign) : Bool :=
  (checkChainCoherence [s1] vDir uDir != .paradox) &&
  (checkChainCoherence [s2] wDir vDir != .paradox)

theorem stepwise_detects_double_cancellation :
    checkChainCoherence [.pos] .neg .pos = .paradox ∧
    checkChainCoherence [.pos] .pos .neg = .paradox ∧
    checkChainCoherence [.pos, .pos] .pos .pos = .concordant ∧
    checkStepwise3Hop .pos .pos .pos .neg .pos = false := by
  decide

/-- Fail-closed zero-dose rejection across all six modeled inducers. -/
theorem zero_dose_always_rejected (k : InducerKind) :
    auditInducerDoseNm k 0 = .invalid_dose := by
  cases k <;> rfl

/-- Exact integer Kitagawa identity for a single stratum (no floating-point error). -/
theorem kitagawa_stratum_exact_identity (p0 p1 w0 w1 : Int) :
    2 * (p1 * w1 - p0 * w0) = (p1 - p0) * (w1 + w0) + (w1 - w0) * (p1 + p0) := by
  simp only [Int.mul_sub, Int.sub_mul, Int.mul_add]
  have h1 : w1 * p1 = p1 * w1 := Int.mul_comm w1 p1
  have h2 : w1 * p0 = p0 * w1 := Int.mul_comm w1 p0
  have h3 : w0 * p1 = p1 * w0 := Int.mul_comm w0 p1
  have h4 : w0 * p0 = p0 * w0 := Int.mul_comm w0 p0
  omega

def sumTotal2 : List (Int × Int × Int × Int) → Int
  | [] => 0
  | (p0, p1, w0, w1) :: tl => 2 * (p1 * w1 - p0 * w0) + sumTotal2 tl

def sumWithin2 : List (Int × Int × Int × Int) → Int
  | [] => 0
  | (p0, p1, w0, w1) :: tl => (p1 - p0) * (w1 + w0) + sumWithin2 tl

def sumComp2 : List (Int × Int × Int × Int) → Int
  | [] => 0
  | (p0, p1, w0, w1) :: tl => (w1 - w0) * (p1 + p0) + sumComp2 tl

theorem kitagawa_list_exact_identity (strata : List (Int × Int × Int × Int)) :
    sumTotal2 strata = sumWithin2 strata + sumComp2 strata := by
  induction strata with
  | nil => rfl
  | cons s tl ih =>
    rcases s with ⟨p0, p1, w0, w1⟩
    simp only [sumTotal2, sumWithin2, sumComp2]
    have h1 := kitagawa_stratum_exact_identity p0 p1 w0 w1
    omega

def isNonzeroSign : MechSign → Bool
  | .pos => true
  | .neg => true
  | .unsigned => false

/-- Complete 3-hop XOR edge-parity characterization over nonzero signs. -/
theorem xor_parity_3hop_characterization
    (s1 s2 u v w : MechSign)
    (hs1 : isNonzeroSign s1 = true) (hs2 : isNonzeroSign s2 = true)
    (hu : isNonzeroSign u = true) (hv : isNonzeroSign v = true) (hw : isNonzeroSign w = true) :
    (checkChainCoherence [s1, s2] w u == .paradox) =
      xor (checkChainCoherence [s1] v u == .paradox) (checkChainCoherence [s2] w v == .paradox) := by
  cases s1 <;> cases s2 <;> cases u <;> cases v <;> cases w <;> simp_all [isNonzeroSign, checkChainCoherence, evalChainSign, mulSign]

#print axioms all_six_instantiated_policies_nonempty_obligations
#print axioms nonempty_policy_blocks_empty_facts
#print axioms micro_single_cage_blocks_strict_preserves_relaxed
#print axioms stepwise_detects_double_cancellation
#print axioms zero_dose_always_rejected
#print axioms kitagawa_stratum_exact_identity
#print axioms kitagawa_list_exact_identity
#print axioms xor_parity_3hop_characterization

end KernelSelfAudit
