/-!
# ConjectureTriageKernel.lean (v2 — Event-List Compositional Policy Kernel)
Compiled Lean 4.36.0 event-level epistemic triage kernel for pre-wet-lab
audit of AI-generated biological conjectures (applied to all 270 Anthropic
Claude Conjectures, Catalog I: Genome Gazing, snapshot 2026-12-18).

Directly encodes and proves non-trivial compositional invariants that eliminate
all five real failure modes discovered in v1 stress testing:
  1. Duplicate-event idempotence (`dedupById` prevents inflating counts via
     repeated evidence or single-sentence double-tagging, e.g. #245, #283, #59).
  2. Compound-failure distinct-witness requirement: a compounded Hold MUST
     possess two events with strictly distinct `eventId`s (`e1.eventId ≠ e2.eventId`).
  3. Positive-vs-Negative control type isolation (`pos_ctrl_assay_fail` can
     never trigger the `neg_ctrl_signal` veto, fixing #84, #216, #255).
  4. Anti-penalization of thoroughness (`qc_cleanup`, `scope_or_heterogeneity`,
     `routine_scope_disclaimer`, and `auxiliary` events NEVER downgrade a
     conjecture into `Hold`, eliminating the transparency penalty & #292/#252).
  5. Competing-mechanism blocking (`competing_mechanism` on `core_claim` blocks
     `TierA_Clean`, fixing #42).
  6. Pure pre-specification soundness (`TierA_Clean` requires at least one
     quote-grounded pure pre-specified block `nPurePreset >= 1`, closing the
     `nPosthoc` dead-field loophole).

Zero `sorry`, zero custom axioms.
-/

namespace ConjectureTriageV2

inductive EventKind where
  | neg_ctrl_signal
  | pos_ctrl_assay_fail
  | blind_or_primary_fail
  | direct_repl_fail
  | scope_or_heterogeneity
  | competing_mechanism
  | qc_cleanup
  | single_source_caveat
  | routine_scope_disclaimer
  deriving DecidableEq, Repr

inductive ClaimScope where
  | core_claim
  | auxiliary
  deriving DecidableEq, Repr

structure EvidenceEvent where
  eventId : String
  evIdx   : Nat
  kind    : EventKind
  scope   : ClaimScope
  deriving DecidableEq, Repr

structure BlockSummary where
  nEv         : Nat
  nPreset     : Nat
  nPurePreset : Nat  -- blocks with grounded preset AND zero grounded posthoc
  nPosthoc    : Nat
  deriving DecidableEq, Repr

inductive TriageTier where
  | tierC_hold        -- Core neg-ctrl signal OR >=2 distinct core primary/repl failures
  | tierB_conditional -- Needs targeted review (single failure, competing mechanism, pos-ctrl inconclusive, single-source, or no pure-preset)
  | tierA_clean       -- Pure pre-specified core evidence with zero core defects/competing mechanisms
  deriving DecidableEq, Repr

def tierRank : TriageTier → Nat
  | .tierC_hold        => 0
  | .tierB_conditional => 1
  | .tierA_clean       => 2

def tierLabel : TriageTier → String
  | .tierC_hold        => "TierC_Hold"
  | .tierB_conditional => "TierB_Conditional"
  | .tierA_clean       => "TierA_Clean"

/-- Deterministic event deduplication by `eventId` (first occurrence wins).
    Guarantees a single quote/event can NEVER be counted twice even if tagged
    under multiple categories upstream. -/
def hasEventId (eid : String) : List EvidenceEvent → Bool
  | []      => false
  | e :: es => (e.eventId == eid) || hasEventId eid es

def dedupEventsAcc (seen : List String) : List EvidenceEvent → List EvidenceEvent
  | []      => []
  | e :: es =>
    if seen.contains e.eventId then
      dedupEventsAcc seen es
    else
      e :: dedupEventsAcc (e.eventId :: seen) es

def dedupEvents (es : List EvidenceEvent) : List EvidenceEvent :=
  dedupEventsAcc [] es

/-- Predicate: core-claim negative/decoy/self-control produced target signal. -/
def isCoreNegSignal (e : EvidenceEvent) : Bool :=
  (e.scope == .core_claim) && (e.kind == .neg_ctrl_signal)

/-- Predicate: core-claim primary/blind/direct-replication failure. -/
def isCoreHardFail (e : EvidenceEvent) : Bool :=
  (e.scope == .core_claim) &&
  ((e.kind == .blind_or_primary_fail) || (e.kind == .direct_repl_fail))

/-- Predicate: any core-claim unresolved caveat that prevents `TierA_Clean`
    (includes competing mechanism, positive-control inconclusive, single-source,
    or single hard failure — explicitly EXCLUDES `qc_cleanup`,
    `scope_or_heterogeneity`, and `routine_scope_disclaimer`). -/
def isCoreNonClean (e : EvidenceEvent) : Bool :=
  (e.scope == .core_claim) &&
  ( (e.kind == .neg_ctrl_signal) ||
    (e.kind == .pos_ctrl_assay_fail) ||
    (e.kind == .blind_or_primary_fail) ||
    (e.kind == .direct_repl_fail) ||
    (e.kind == .competing_mechanism) ||
    (e.kind == .single_source_caveat) )

/-- Non-penalized thoroughness/transparency events (QC cleanup, phylogenetic
    scope boundaries, routine disclaimers, or auxiliary sub-claims). -/
def isNonPenalized (e : EvidenceEvent) : Bool :=
  (e.scope == .auxiliary) ||
  (e.kind == .qc_cleanup) ||
  (e.kind == .scope_or_heterogeneity) ||
  (e.kind == .routine_scope_disclaimer)

/-- Executable event-list triage policy over deduplicated events. -/
def hasCoreNegSignal (es : List EvidenceEvent) : Bool :=
  (dedupEvents es).any isCoreNegSignal

def countDistinctCoreHardFails (es : List EvidenceEvent) : Nat :=
  ((dedupEvents es).filter isCoreHardFail).length

def hasAnyCoreNonClean (es : List EvidenceEvent) : Bool :=
  (dedupEvents es).any isCoreNonClean

def isHoldEvents (es : List EvidenceEvent) : Bool :=
  hasCoreNegSignal es || decide (countDistinctCoreHardFails es >= 2)

def isCleanEvents (bs : BlockSummary) (es : List EvidenceEvent) : Bool :=
  (!isHoldEvents es) &&
  decide (bs.nPurePreset >= 1) &&
  (!hasAnyCoreNonClean es)

def classifyDossier (bs : BlockSummary) (es : List EvidenceEvent) : TriageTier :=
  if isHoldEvents es then
    .tierC_hold
  else if isCleanEvents bs es then
    .tierA_clean
  else
    .tierB_conditional

/-! ## Structural Lemmas on `dedupEventsAcc` (0 sorry, 0 custom axioms) -/

theorem dedupEventsAcc_mem_not_seen (seen : List String) (es : List EvidenceEvent)
    (e : EvidenceEvent) (hmem : e ∈ dedupEventsAcc seen es) :
    e ∈ es ∧ ¬ (seen.contains e.eventId = true) := by
  induction es generalizing seen with
  | nil => simp [dedupEventsAcc] at hmem
  | cons x xs ih =>
    unfold dedupEventsAcc at hmem
    split at hmem
    · have ⟨h1, h2⟩ := ih seen hmem
      exact ⟨List.mem_cons_of_mem x h1, h2⟩
    · rename_i hNotSeen
      simp only [List.mem_cons] at hmem
      cases hmem with
      | inl heq =>
        subst heq
        exact ⟨List.mem_cons_self, hNotSeen⟩
      | inr htail =>
        have ⟨h1, h2⟩ := ih (x.eventId :: seen) htail
        refine ⟨List.mem_cons_of_mem x h1, ?_⟩
        intro hInSeen
        apply h2
        simp only [List.contains_iff_mem, List.mem_cons] at hInSeen ⊢
        exact Or.inr hInSeen

/-- Every element in `dedupEventsAcc seen es` has pairwise distinct `eventId`s! -/
theorem dedupEventsAcc_pairwise_distinct_ids (seen : List String) (es : List EvidenceEvent) :
    (dedupEventsAcc seen es).Pairwise (fun a b => a.eventId ≠ b.eventId) := by
  induction es generalizing seen with
  | nil => simp [dedupEventsAcc]
  | cons x xs ih =>
    unfold dedupEventsAcc
    split
    · exact ih seen
    · constructor
      · intro y hy heq
        have ⟨_, hNotSeen⟩ := dedupEventsAcc_mem_not_seen (x.eventId :: seen) xs y hy
        apply hNotSeen
        simp [heq]
      · exact ih (x.eventId :: seen)

theorem dedupEvents_pairwise_distinct_ids (es : List EvidenceEvent) :
    (dedupEvents es).Pairwise (fun a b => a.eventId ≠ b.eventId) :=
  dedupEventsAcc_pairwise_distinct_ids [] es

theorem dedupEvents_subset (es : List EvidenceEvent) (e : EvidenceEvent)
    (h : e ∈ dedupEvents es) : e ∈ es :=
  (dedupEventsAcc_mem_not_seen [] es e h).1

/-- Appending an already-present `eventId` at the end of an event list leaves
    `dedupEventsAcc` completely identical! -/
theorem dedupEventsAcc_append_seen (seen : List String) (es : List EvidenceEvent)
    (e : EvidenceEvent) (hseen : seen.contains e.eventId = true) :
    dedupEventsAcc seen (es ++ [e]) = dedupEventsAcc seen es := by
  induction es generalizing seen with
  | nil =>
    simp only [List.nil_append, dedupEventsAcc, hseen, ↓reduceIte]
  | cons x xs ih =>
    simp only [List.cons_append, dedupEventsAcc]
    split
    · exact ih seen hseen
    · congr 1
      apply ih (x.eventId :: seen)
      simp only [List.contains_iff_mem, List.mem_cons] at hseen ⊢
      exact Or.inr hseen

theorem dedupEventsAcc_append_dup (seen : List String) (es : List EvidenceEvent)
    (e : EvidenceEvent) (hdup : ∃ x ∈ es, x.eventId = e.eventId) :
    dedupEventsAcc seen (es ++ [e]) = dedupEventsAcc seen es := by
  induction es generalizing seen with
  | nil =>
    rcases hdup with ⟨_, hm, _⟩
    cases hm
  | cons x xs ih =>
    simp only [List.cons_append, dedupEventsAcc]
    rcases hdup with ⟨y, hy, heq⟩
    simp only [List.mem_cons] at hy
    cases hy with
    | inl hxy =>
      subst hxy
      split
      · rename_i hIn
        rw [heq] at hIn
        exact dedupEventsAcc_append_seen seen xs e hIn
      · congr 1
        apply dedupEventsAcc_append_seen (y.eventId :: seen) xs e
        simp [heq]
    | inr htail =>
      split
      · exact ih seen ⟨y, htail, heq⟩
      · congr 1
        exact ih (x.eventId :: seen) ⟨y, htail, heq⟩

/-- Appending any single event `e` at the end either leaves `dedupEvents` unchanged
    (if duplicate) or appends `[e]` at the end! -/
theorem dedupEventsAcc_append_singleton (seen : List String) (es : List EvidenceEvent)
    (e : EvidenceEvent) :
    dedupEventsAcc seen (es ++ [e]) = dedupEventsAcc seen es ∨
    dedupEventsAcc seen (es ++ [e]) = dedupEventsAcc seen es ++ [e] := by
  induction es generalizing seen with
  | nil =>
    simp only [List.nil_append, dedupEventsAcc]
    split
    · exact Or.inl rfl
    · exact Or.inr rfl
  | cons x xs ih =>
    simp only [List.cons_append, dedupEventsAcc]
    split
    · exact ih seen
    · cases ih (x.eventId :: seen) with
      | inl h => exact Or.inl (by rw [h])
      | inr h => exact Or.inr (by rw [h]; rfl)

/-! ## Seven Non-Trivial Compositional Theorems (0 sorry, 0 custom axioms) -/

/-- Theorem 1 (Duplicate-Event Idempotence): Appending a duplicate event
    (same `eventId`) NEVER changes the triage tier — eliminating both
    duplicate-evidence inflation and single-sentence double-tagging (#245/#283/#59). -/
theorem duplicate_event_idempotence (bs : BlockSummary) (es : List EvidenceEvent)
    (e : EvidenceEvent) (hdup : ∃ x ∈ es, x.eventId = e.eventId) :
    classifyDossier bs (es ++ [e]) = classifyDossier bs es := by
  have hEq : dedupEvents (es ++ [e]) = dedupEvents es :=
    dedupEventsAcc_append_dup [] es e hdup
  simp [classifyDossier, isHoldEvents, isCleanEvents,
        hasCoreNegSignal, countDistinctCoreHardFails, hasAnyCoreNonClean, hEq]

/-- Theorem 2 (Distinct-Witness Compound-Hold Guarantee): If a dossier is placed
    in `tierC_hold` WITHOUT a core negative-control signal, there MUST exist
    two events `e1, e2 ∈ es` with STRICTLY DISTINCT `eventId`s (`e1.eventId ≠ e2.eventId`),
    both of which are core hard failures! -/
theorem compounded_hold_requires_distinct_event_witnesses
    (bs : BlockSummary) (es : List EvidenceEvent)
    (hHold : classifyDossier bs es = .tierC_hold)
    (hNoNeg : hasCoreNegSignal es = false) :
    ∃ e1 e2, e1 ∈ es ∧ e2 ∈ es ∧ e1.eventId ≠ e2.eventId ∧
      isCoreHardFail e1 = true ∧ isCoreHardFail e2 = true := by
  unfold classifyDossier at hHold
  split at hHold
  · rename_i hIsHold
    unfold isHoldEvents at hIsHold
    simp [hNoNeg] at hIsHold
    unfold countDistinctCoreHardFails at hIsHold
    have hPair : ((dedupEvents es).filter isCoreHardFail).Pairwise (fun a b => a.eventId ≠ b.eventId) :=
      (dedupEvents_pairwise_distinct_ids es).filter isCoreHardFail
    match hFilt : (dedupEvents es).filter isCoreHardFail with
    | [] => simp [hFilt] at hIsHold
    | [_] => simp [hFilt] at hIsHold
    | a :: b :: rest =>
      rw [hFilt] at hPair
      cases hPair with
      | cons hHead _ =>
        have hNeq : a.eventId ≠ b.eventId := hHead b (List.mem_cons_self)
        have haM : a ∈ (dedupEvents es).filter isCoreHardFail := by rw [hFilt]; exact List.mem_cons_self
        have hbM : b ∈ (dedupEvents es).filter isCoreHardFail := by rw [hFilt]; exact List.mem_cons_of_mem a List.mem_cons_self
        rw [List.mem_filter] at haM hbM
        exact ⟨a, b, dedupEvents_subset es a haM.1, dedupEvents_subset es b hbM.1, hNeq, haM.2, hbM.2⟩
  · split at hHold <;> cases hHold

/-- Theorem 3 (Positive-vs-Negative Control Type Isolation): Appending a
    `pos_ctrl_assay_fail` event (e.g., #84, #216, #255) NEVER triggers
    `hasCoreNegSignal` and NEVER turns a non-Hold dossier into `tierC_hold`. -/
theorem pos_ctrl_fail_never_triggers_hold (es : List EvidenceEvent)
    (e : EvidenceEvent) (hpos : e.kind = .pos_ctrl_assay_fail) :
    isHoldEvents (es ++ [e]) = isHoldEvents es := by
  have hNegE : isCoreNegSignal e = false := by simp [isCoreNegSignal, hpos]
  have hHardE : isCoreHardFail e = false := by simp [isCoreHardFail, hpos]
  cases dedupEventsAcc_append_singleton [] es e with
  | inl hSame =>
    simp [isHoldEvents, hasCoreNegSignal, countDistinctCoreHardFails, dedupEvents, hSame]
  | inr hApp =>
    simp [isHoldEvents, hasCoreNegSignal, countDistinctCoreHardFails, dedupEvents, hApp,
          List.any_append, List.filter_append, hNegE, hHardE]

/-- Theorem 4 (Anti-Penalization of Thoroughness / Noninterference):
    Appending ANY `qc_cleanup`, `scope_or_heterogeneity` (#292),
    `routine_scope_disclaimer`, or `auxiliary` event NEVER changes a dossier's
    triage tier! -/
theorem thoroughness_events_noninterference (bs : BlockSummary) (es : List EvidenceEvent)
    (e : EvidenceEvent) (hnp : isNonPenalized e = true) :
    classifyDossier bs (es ++ [e]) = classifyDossier bs es := by
  have hNegE : isCoreNegSignal e = false := by
    cases hs : e.scope <;> cases hk : e.kind <;> simp_all [isNonPenalized, isCoreNegSignal]
  have hHardE : isCoreHardFail e = false := by
    cases hs : e.scope <;> cases hk : e.kind <;> simp_all [isNonPenalized, isCoreHardFail]
  have hNonCleanE : isCoreNonClean e = false := by
    cases hs : e.scope <;> cases hk : e.kind <;> simp_all [isNonPenalized, isCoreNonClean]
  cases dedupEventsAcc_append_singleton [] es e with
  | inl hSame =>
    simp [classifyDossier, isHoldEvents, isCleanEvents, hasCoreNegSignal,
          countDistinctCoreHardFails, hasAnyCoreNonClean, dedupEvents, hSame]
  | inr hApp =>
    simp [classifyDossier, isHoldEvents, isCleanEvents, hasCoreNegSignal,
          countDistinctCoreHardFails, hasAnyCoreNonClean, dedupEvents, hApp,
          List.any_append, List.filter_append, hNegE, hHardE, hNonCleanE]

/-- Theorem 5 (Non-Dilution of Core Negative-Control Breach): Changing
    `BlockSummary` (adding arbitrary pre-specified support blocks) can NEVER
    wash out a `tierC_hold` triggered by core events. -/
theorem support_blocks_cannot_wash_out_hold (bs1 bs2 : BlockSummary)
    (es : List EvidenceEvent) (hHold : isHoldEvents es = true) :
    classifyDossier bs1 es = .tierC_hold ∧ classifyDossier bs2 es = .tierC_hold := by
  simp [classifyDossier, hHold]

/-- Theorem 6 (Competing-Mechanism Blocks Clean Tier A): If a dossier contains
    a deduplicated core `competing_mechanism` event (e.g., #42), it can NEVER
    be classified as `tierA_clean`. -/
theorem competing_mechanism_blocks_tierA (bs : BlockSummary) (es : List EvidenceEvent)
    (e : EvidenceEvent) (hmem : e ∈ dedupEvents es)
    (hcore : e.scope = .core_claim) (hcm : e.kind = .competing_mechanism) :
    classifyDossier bs es ≠ .tierA_clean := by
  have hNC : hasAnyCoreNonClean es = true := by
    unfold hasAnyCoreNonClean
    rw [List.any_eq_true]
    exact ⟨e, hmem, by simp [isCoreNonClean, hcore, hcm]⟩
  unfold classifyDossier isCleanEvents
  split
  · simp
  · simp [hNC]

/-- Theorem 7 (Pure Pre-Specification Soundness for Tier A): Every dossier
    classified as `tierA_clean` MUST have at least one pure pre-specified block
    (`bs.nPurePreset >= 1`, closing the post-hoc dead-field loophole) and ZERO
    core negative-control, positive-control, primary-fail, replication-fail,
    competing-mechanism, or single-source events. -/
theorem tierA_clean_soundness (bs : BlockSummary) (es : List EvidenceEvent)
    (hA : classifyDossier bs es = .tierA_clean) :
    bs.nPurePreset >= 1 ∧
    ∀ e ∈ dedupEvents es, isCoreNonClean e = false := by
  unfold classifyDossier at hA
  split at hA
  · cases hA
  · split at hA
    · rename_i hClean
      unfold isCleanEvents at hClean
      simp only [Bool.and_eq_true, Bool.not_eq_true', decide_eq_true_eq] at hClean
      refine ⟨hClean.1.2, ?_⟩
      intro e he
      have hAllFalse : hasAnyCoreNonClean es = false := hClean.2
      unfold hasAnyCoreNonClean at hAllFalse
      cases hval : isCoreNonClean e
      · rfl
      · exfalso
        have hTrue : (dedupEvents es).any isCoreNonClean = true := by
          rw [List.any_eq_true]
          exact ⟨e, he, hval⟩
        rw [hTrue] at hAllFalse
        cases hAllFalse
    · cases hA

#print axioms duplicate_event_idempotence
#print axioms compounded_hold_requires_distinct_event_witnesses
#print axioms pos_ctrl_fail_never_triggers_hold
#print axioms thoroughness_events_noninterference
#print axioms support_blocks_cannot_wash_out_hold
#print axioms competing_mechanism_blocks_tierA
#print axioms tierA_clean_soundness

end ConjectureTriageV2

/-! ## Fail-Closed CLI Entrypoint (`conjecture_triage`) -/

open ConjectureTriageV2

def stripCr (s : String) : String := s.replace "\r" ""

def parseNatStrict (s : String) : Option Nat :=
  let t := (stripCr s).trimAscii.toString
  if t.isEmpty then none else t.toNat?

def parseKindStrict (s : String) : Option EventKind :=
  match (stripCr s).trimAscii.toString with
  | "neg_ctrl_signal"          => some .neg_ctrl_signal
  | "pos_ctrl_assay_fail"      => some .pos_ctrl_assay_fail
  | "blind_or_primary_fail"    => some .blind_or_primary_fail
  | "direct_repl_fail"         => some .direct_repl_fail
  | "scope_or_heterogeneity"   => some .scope_or_heterogeneity
  | "competing_mechanism"      => some .competing_mechanism
  | "qc_cleanup"               => some .qc_cleanup
  | "single_source_caveat"     => some .single_source_caveat
  | "routine_scope_disclaimer" => some .routine_scope_disclaimer
  | _                          => none

def parseScopeStrict (s : String) : Option ClaimScope :=
  match (stripCr s).trimAscii.toString with
  | "core_claim" => some .core_claim
  | "auxiliary"  => some .auxiliary
  | _            => none

def main (args : List String) : IO UInt32 := do
  match args with
  | [blocksTsv, eventsTsv] =>
    let bContent ← IO.FS.readFile blocksTsv
    let eContent ← IO.FS.readFile eventsTsv
    let bLines := (stripCr bContent).splitOn "\n" |>.filter (fun l => !(l.trimAscii.toString.isEmpty))
    let eLines := (stripCr eContent).splitOn "\n" |>.filter (fun l => !(l.trimAscii.toString.isEmpty))
    let mut evMap : List (String × List EvidenceEvent) := []
    let mut nMalformed : Nat := 0
    -- Parse events TSV: id, event_id, ev_idx, kind, scope
    match eLines with
    | [] => pure ()
    | _ :: erows =>
      for row in erows do
        let cols := row.splitOn "\t"
        match cols with
        | [cid, eid, sIdx, sKind, sScope] =>
          match parseNatStrict sIdx, parseKindStrict sKind, parseScopeStrict sScope with
          | some idx, some k, some sc =>
            let ev : EvidenceEvent := { eventId := eid, evIdx := idx, kind := k, scope := sc }
            let cidClean := cid.trimAscii.toString
            match evMap.find? (fun p => p.1 == cidClean) with
            | some _ =>
              evMap := evMap.map (fun p => if p.1 == cidClean then (p.1, p.2 ++ [ev]) else p)
            | none =>
              evMap := (cidClean, [ev]) :: evMap
          | _, _, _ => nMalformed := nMalformed + 1
        | _ => nMalformed := nMalformed + 1
    if nMalformed > 0 then
      IO.eprintln s!"FAIL-CLOSED: {nMalformed} malformed event rows"
      return 1
    match bLines with
    | [] =>
      IO.eprintln "ERROR: empty blocks TSV"
      return 1
    | _ :: brows =>
      let mut nTotal : Nat := 0
      let mut nA : Nat := 0
      let mut nB : Nat := 0
      let mut nC : Nat := 0
      IO.println "id\tstatus\tsection\ttier\tn_ev\tn_val\tn_preset\tn_pure_preset\tn_posthoc\tn_dedup_events\tcore_neg\tcore_hard_fail\tcore_pos_fail\tcore_competing\tcore_single_src\tnon_penalized"
      for row in brows do
        let cols := row.splitOn "\t"
        match cols with
        | [cid, status, sec, sEv, sVal, sPre, sPure, sPost] =>
          match parseNatStrict sEv, parseNatStrict sVal, parseNatStrict sPre, parseNatStrict sPure, parseNatStrict sPost with
          | some nEv, some nVal, some nPre, some nPure, some nPost =>
            let cidClean := cid.trimAscii.toString
            let bs : BlockSummary := { nEv := nEv, nPreset := nPre, nPurePreset := nPure, nPosthoc := nPost }
            let rawEvs := match evMap.find? (fun p => p.1 == cidClean) with
              | some p => p.2
              | none => []
            let dedup := dedupEvents rawEvs
            let tier := classifyDossier bs rawEvs
            let nCoreNeg := (dedup.filter isCoreNegSignal).length
            let nCoreHard := (dedup.filter isCoreHardFail).length
            let nCorePos := (dedup.filter (fun e => e.scope == .core_claim && e.kind == .pos_ctrl_assay_fail)).length
            let nCoreComp := (dedup.filter (fun e => e.scope == .core_claim && e.kind == .competing_mechanism)).length
            let nCoreSing := (dedup.filter (fun e => e.scope == .core_claim && e.kind == .single_source_caveat)).length
            let nNonPen := (dedup.filter isNonPenalized).length
            nTotal := nTotal + 1
            match tier with
            | .tierA_clean       => nA := nA + 1
            | .tierB_conditional => nB := nB + 1
            | .tierC_hold        => nC := nC + 1
            IO.println s!"{cidClean}\t{status}\t{sec}\t{tierLabel tier}\t{nEv}\t{nVal}\t{nPre}\t{nPure}\t{nPost}\t{dedup.length}\t{nCoreNeg}\t{nCoreHard}\t{nCorePos}\t{nCoreComp}\t{nCoreSing}\t{nNonPen}"
          | _, _, _, _, _ => nMalformed := nMalformed + 1
        | _ => nMalformed := nMalformed + 1
      if nMalformed > 0 then
        IO.eprintln s!"FAIL-CLOSED: {nMalformed} malformed block rows"
        return 1
      IO.eprintln s!"SUMMARY_V2\tTOTAL={nTotal}\tTIER_A={nA}\tTIER_B={nB}\tTIER_C={nC}\tMALFORMED=0"
      return 0
  | _ =>
    IO.eprintln "Usage: conjecture_triage <cc270_v2_blocks.tsv> <cc270_v2_events.tsv>"
    return 1
