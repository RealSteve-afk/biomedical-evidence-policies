/-
  Main.lean — Native ARM64 Lean 4 Executable Auditing Real FerroAtlas Data!

  Modes:
    1. `ferro_audit events <tsv_file>`
       Audits real Batch 1 (1,923 C+D domain records, domain-keyed to prevent cross-domain
       PMCID collisions!) using Lean 4's formally-proven `isKernelLinkedDualExp`,
       `isKernelSupportiveDualExp` (strict pure-exclusivity), and
       `isKernelSupportiveDualFullOnlyExp` (full-protection sensitivity tier).
       Strictly validates every enum/grade/column and reports malformed rows (`MALFORMED_ROWS`).
    2. `ferro_audit graph <nodes_tsv> <edges_tsv>`
       Audits ALL 1-hop, 2-hop, & 3-hop simple directed paths in the real 484-node FerroAtlas
       exported main network using Lean 4's formally-proven Weakest-Link Algebra (`evalPathGrade`).
-/
import Std.Data.HashMap
import FerroKernel
import BioEpistemicKernel
import BioMechanisticLogic

open FerroKernel
open BioEpistemicKernel
open BioMechanisticLogic

def stripStr (s : String) : String :=
  s.trimAscii.toString

def parseGrade? (s : String) : Option EvidenceGrade :=
  match stripStr s with
  | "CORE" => some .Core
  | "I"    => some .GradeI
  | "II"   => some .GradeII
  | "III"  => some .GradeIII
  | "C"    => some .GradeC
  | "Q"    => some .GradeQ
  | _      => none

def parseRole? (s : String) : Option EventRole :=
  match stripStr s with
  | "rcd_inducer"                  => some .rcd_inducer
  | "primary_rcd_rescue"           => some .primary_rcd_rescue
  | "metabolic_or_extended_rescue" => some .metabolic_or_extended_rescue
  | "orthogonal_death_control"     => some .orthogonal_death_control
  | _                              => none

def parseOrigin? (s : String) : Option EventOrigin :=
  match stripStr s with
  | "performed_here"    => some .performed_here
  | "prior_work"        => some .prior_work
  | "proposed"          => some .proposed
  | "explicit_not_done" => some .explicit_not_done
  | "unclear"           => some .unclear
  | _                   => none

def parseUsage? (s : String) : Option EventUsage :=
  match stripStr s with
  | "live_intervention"   => some .live_intervention
  | "animal_intervention" => some .animal_intervention
  | "assay_prep"          => some .assay_prep
  | "culture_formulation" => some .culture_formulation
  | "background"          => some .background
  | "not_applicable"      => some .not_applicable
  | "other"               => some .other
  | "unclear"             => some .unclear
  | _                     => none

def parseEffect? (s : String) : Option EventEffect :=
  match stripStr s with
  | "protective"         => some .protective
  | "partial_protection" => some .partial_protection
  | "no_protection"      => some .no_protection
  | "worse"              => some .worse
  | "induced_death"      => some .induced_death
  | "failed_to_induce"   => some .failed_to_induce
  | "not_stated"         => some .not_stated
  | "not_applicable"     => some .not_applicable
  | "unclear"            => some .unclear
  | _                    => none

def parseSection? (s : String) : Option SectionKind :=
  match stripStr s with
  | "abstract"   => some .abstract
  | "intro"      => some .intro
  | "methods"    => some .methods
  | "results"    => some .results
  | "discussion" => some .discussion
  | "caption"    => some .caption
  | "table"      => some .table
  | "other"      => some .other
  | _            => none

def parseEdgeKind? (s : String) : Option EdgeKind :=
  match stripStr s with
  | "effect" => some .effect
  | "causal" => some .causal
  | _        => none

def parseBool? (s : String) : Option Bool :=
  match stripStr s with
  | "1" | "true"  => some true
  | "0" | "false" => some false
  | _             => none

def runEventsAudit (path : System.FilePath) : IO Unit := do
  let content ← IO.FS.readFile path
  let lines := content.splitOn "\n" |>.filter (fun l => !(stripStr l).isEmpty)
  -- Keyed strictly by domain-qualified key `s!"{dom}:{pmcid}"` (zero cross-domain collision!)
  let mut groups : Std.HashMap String (String × Bool × Bool × Bool × List AuditedEvent) := {}
  let mut malformedRows := 0
  let mut metadataConflicts := 0
  for line in lines.drop 1 do
    let cols := line.splitOn "\t"
    if cols.length != 16 then
      malformedRows := malformedRows + 1
    else
      let rawKey := stripStr cols[0]!
      let dom := stripStr cols[1]!
      let evId := stripStr cols[5]!
      let validDom := dom == "C" || dom == "D" || dom == "F"
      if rawKey.isEmpty || !validDom || evId.isEmpty then
        malformedRows := malformedRows + 1
      else
        let gkey := if rawKey.startsWith s!"{dom}:" then rawKey else s!"{dom}:{rawKey}"
        match parseBool? cols[2]!, parseBool? cols[3]!, parseBool? cols[4]!,
              parseRole? cols[6]!, parseOrigin? cols[7]!, parseUsage? cols[8]!,
              parseEffect? cols[9]!, parseSection? cols[10]!,
              parseBool? cols[11]!, parseBool? cols[12]!, parseBool? cols[13]!, parseBool? cols[14]! with
        | some unstruct, some pyLinked, some pySupp,
          some role, some origin, some usage, some effect, some secKind,
          some grounded, some wbTrap, some dvp, some dvo =>
          let eidStr := stripStr cols[15]!
          let ev : AuditedEvent := {
            eventId            := evId
            role               := role
            origin             := origin
            usage              := usage
            effect             := effect
            secKind            := secKind
            spanGrounded       := grounded
            wbBufferTrap       := wbTrap
            domainValidPrimary := dvp
            domainValidOrth    := dvo
            expId              := if eidStr.isEmpty || eidStr == "NONE" then none else some eidStr
          }
          match groups.get? gkey with
          | some (d, u, pl, ps, evs) =>
            if d != dom || u != unstruct || pl != pyLinked || ps != pySupp then
              metadataConflicts := metadataConflicts + 1
            if evs.any (fun prev => prev.eventId == evId) then
              malformedRows := malformedRows + 1
            else
              groups := groups.insert gkey (d, u, pl, ps, ev :: evs)
          | none =>
            groups := groups.insert gkey (dom, unstruct, pyLinked, pySupp, [ev])
        | _, _, _, _, _, _, _, _, _, _, _, _ =>
          malformedRows := malformedRows + 1

  let mut nRecords := 0
  let mut pyLinkedN := 0
  let mut leanLinkedN := 0
  let mut pySuppN := 0
  let mut leanSuppStrictN := 0
  let mut leanSuppFullOnlyN := 0

  let mut caughtLinkedDelta : List String := []
  let mut gainedLinkedDelta : List String := []
  let mut caughtSuppStrictDelta : List String := []
  let mut gainedSuppStrictDelta : List String := []
  let mut caughtSuppFullOnlyDelta : List String := []
  let mut blockedByFullMixed : List String := []
  let mut blockedByPartialOnlyMixed : List String := []
  let mut blockedByNoQualifyingArm : List String := []
  let mut caughtRoleBlindMixed : List String := []

  for (gkey, (_dom, unstruct, pyLinked, pySupp, evs)) in groups.toList do
    nRecords := nRecords + 1
    let expIds := (evs.filterMap (fun e => e.expId)).eraseDups
    let leanLinked := expIds.any (fun eid => isKernelLinkedDualExp unstruct evs eid)
    let leanSuppStrict := expIds.any (fun eid => isKernelSupportiveDualExp unstruct evs eid)
    let leanSuppFullOnly := expIds.any (fun eid => isKernelSupportiveDualFullOnlyExp unstruct evs eid)

    -- Check if there exists an experiment with qualifying primary+ and orth- (pre-veto)
    let hasPreVetoSuppExp := expIds.any (fun eid =>
      let hasPrimPos := evs.any (fun e =>
        isKernelPrimaryRescue unstruct e && e.expId == some eid && isProtectiveEffect e.effect)
      let hasOrthNeg := evs.any (fun e =>
        isKernelOrthControl unstruct e && e.expId == some eid && e.effect == .no_protection)
      hasPrimPos && hasOrthNeg)

    -- Check old role-restricted veto (to quantify how many records were caught ONLY by role-blind upgrade!)
    let oldRoleRestrictedSupp := expIds.any (fun eid =>
      let hasPrimPos := evs.any (fun e =>
        isKernelPrimaryRescue unstruct e && e.expId == some eid && isProtectiveEffect e.effect)
      let hasOrthNeg := evs.any (fun e =>
        isKernelOrthControl unstruct e && e.expId == some eid && e.effect == .no_protection)
      let noOldMixed := evs.all (fun e =>
        !(isKernelOrthControl unstruct e && e.expId == some eid && isProtectiveEffect e.effect))
      hasPrimPos && hasOrthNeg && noOldMixed)

    if pyLinked then pyLinkedN := pyLinkedN + 1
    if leanLinked then leanLinkedN := leanLinkedN + 1
    if pySupp then pySuppN := pySuppN + 1
    if leanSuppStrict then leanSuppStrictN := leanSuppStrictN + 1
    if leanSuppFullOnly then leanSuppFullOnlyN := leanSuppFullOnlyN + 1

    if pyLinked && !leanLinked then caughtLinkedDelta := gkey :: caughtLinkedDelta
    if !pyLinked && leanLinked then gainedLinkedDelta := gkey :: gainedLinkedDelta
    if pySupp && !leanSuppStrict then
      caughtSuppStrictDelta := gkey :: caughtSuppStrictDelta
      -- Disjoint partition of every Python-supportive record failing Lean strict screen:
      if !hasPreVetoSuppExp then
        blockedByNoQualifyingArm := gkey :: blockedByNoQualifyingArm
      else if !leanSuppFullOnly then
        blockedByFullMixed := gkey :: blockedByFullMixed
      else
        blockedByPartialOnlyMixed := gkey :: blockedByPartialOnlyMixed
    if !pySupp && leanSuppStrict then gainedSuppStrictDelta := gkey :: gainedSuppStrictDelta
    if pySupp && !leanSuppFullOnly then caughtSuppFullOnlyDelta := gkey :: caughtSuppFullOnlyDelta
    if pySupp && oldRoleRestrictedSupp && !leanSuppStrict then
      caughtRoleBlindMixed := gkey :: caughtRoleBlindMixed

  let sortList (xs : List String) := xs.mergeSort (fun a b => a < b)
  IO.println "=== LEAN 4 FORMAL KERNEL AUDIT ON REAL BATCH 1 EVENTS (DOMAIN-KEYED) ==="
  IO.println s!"MALFORMED_ROWS: {malformedRows}"
  IO.println s!"METADATA_CONFLICTS: {metadataConflicts}"
  IO.println s!"RECORDS_WITH_EVENTS: {nRecords}"
  IO.println s!"PY_LINKED: {pyLinkedN}"
  IO.println s!"LEAN_LINKED: {leanLinkedN}"
  IO.println s!"PY_SUPP: {pySuppN}"
  IO.println s!"LEAN_SUPP_STRICT: {leanSuppStrictN}"
  IO.println s!"LEAN_SUPP_FULL_ONLY: {leanSuppFullOnlyN}"
  IO.println s!"DELTA_LINKED_LOST: {caughtLinkedDelta.length}"
  IO.println s!"DELTA_LINKED_GAINED: {gainedLinkedDelta.length}"
  IO.println s!"DELTA_SUPP_STRICT_LOST: {caughtSuppStrictDelta.length}"
  IO.println s!"DELTA_SUPP_STRICT_GAINED: {gainedSuppStrictDelta.length}"
  IO.println s!"DELTA_SUPP_FULL_ONLY_LOST: {caughtSuppFullOnlyDelta.length}"
  IO.println s!"PART_FULL_MIXED: {blockedByFullMixed.length}"
  IO.println s!"PART_PARTIAL_ONLY_MIXED: {blockedByPartialOnlyMixed.length}"
  IO.println s!"PART_NO_QUALIFYING_ARM: {blockedByNoQualifyingArm.length}"
  IO.println s!"CAUGHT_BY_ROLE_BLIND_UPGRADE: {caughtRoleBlindMixed.length}"
  IO.println s!"KEYS_LINKED_LOST: {String.intercalate "," (sortList caughtLinkedDelta)}"
  IO.println s!"KEYS_LINKED_GAINED: {String.intercalate "," (sortList gainedLinkedDelta)}"
  IO.println s!"KEYS_SUPP_STRICT_LOST: {String.intercalate "," (sortList caughtSuppStrictDelta)}"
  IO.println s!"KEYS_SUPP_STRICT_GAINED: {String.intercalate "," (sortList gainedSuppStrictDelta)}"
  IO.println s!"KEYS_PART_FULL_MIXED: {String.intercalate "," (sortList blockedByFullMixed)}"
  IO.println s!"KEYS_PART_PARTIAL_ONLY_MIXED: {String.intercalate "," (sortList blockedByPartialOnlyMixed)}"
  IO.println s!"KEYS_PART_NO_QUALIFYING_ARM: {String.intercalate "," (sortList blockedByNoQualifyingArm)}"
  IO.println s!"KEYS_ROLE_BLIND_CAUGHT: {String.intercalate "," (sortList caughtRoleBlindMixed)}"
  if malformedRows > 0 || metadataConflicts > 0 then
    IO.eprintln s!"FAIL-CLOSED: malformedRows={malformedRows}, metadataConflicts={metadataConflicts}"
    IO.Process.exit 1

structure HopStats where
  total    : Nat := 0
  cleanI   : Nat := 0
  gII      : Nat := 0
  gIII     : Nat := 0
  gC       : Nat := 0
  gQ       : Nat := 0
  hiddenCQ : Nat := 0

def HopStats.record (s : HopStats) (g : EvidenceGrade) (isHidden : Bool := false) : HopStats :=
  let s1 := { s with total := s.total + 1, hiddenCQ := if isHidden then s.hiddenCQ + 1 else s.hiddenCQ }
  match g with
  | .Core | .GradeI => { s1 with cleanI := s1.cleanI + 1 }
  | .GradeII        => { s1 with gII    := s1.gII + 1 }
  | .GradeIII       => { s1 with gIII   := s1.gIII + 1 }
  | .GradeC         => { s1 with gC     := s1.gC + 1 }
  | .GradeQ         => { s1 with gQ     := s1.gQ + 1 }

def HopStats.fmt (tag : String) (s : HopStats) : String :=
  s!"{tag}: total={s.total} I_or_Core={s.cleanI} II={s.gII} III={s.gIII} C={s.gC} Q={s.gQ} hidden_cq={s.hiddenCQ}"

def runGraphAudit (nodesPath edgesPath : System.FilePath) : IO Unit := do
  let nLines := (← IO.FS.readFile nodesPath).splitOn "\n" |>.filter (fun l => !(stripStr l).isEmpty)
  let eLines := (← IO.FS.readFile edgesPath).splitOn "\n" |>.filter (fun l => !(stripStr l).isEmpty)

  let mut gradeMap : Std.HashMap String EvidenceGrade := {}
  let mut malformedNodes := 0
  let mut duplicateNodes := 0
  for line in nLines.drop 1 do
    let cols := line.splitOn "\t"
    if cols.length != 2 then
      malformedNodes := malformedNodes + 1
    else
      let nid := stripStr cols[0]!
      if nid.isEmpty then
        malformedNodes := malformedNodes + 1
      else
        if gradeMap.contains nid then
          duplicateNodes := duplicateNodes + 1
        match parseGrade? cols[1]! with
        | some g => gradeMap := gradeMap.insert nid g
        | none   => malformedNodes := malformedNodes + 1

  let mut adj : Std.HashMap String (List String) := {}
  let mut edgeGradeMap : Std.HashMap String EvidenceGrade := {}
  let mut nEdges := 0
  let mut unknownEndpoints := 0
  let mut malformedEdges := 0
  let mut duplicateEdges := 0
  for line in eLines.drop 1 do
    let cols := line.splitOn "\t"
    if cols.length != 6 then
      malformedEdges := malformedEdges + 1
    else
      let s := stripStr cols[0]!
      let t := stripStr cols[1]!
      let ekey := s!"{s}\t{t}"
      match parseEdgeKind? cols[3]!, (stripStr cols[4]!).toNat?, (stripStr cols[5]!).toNat? with
      | some kind, some labsVal, some ivVal =>
        -- Fail closed: effect edges must target FERROPTOSIS; self-loops & duplicate directed pairs rejected!
        if kind == .effect && t != "FERROPTOSIS" then
          malformedEdges := malformedEdges + 1
        else if s == t then
          malformedEdges := malformedEdges + 1
        else if edgeGradeMap.contains ekey then
          duplicateEdges := duplicateEdges + 1
        else
          let eg := edgeSupportGrade kind labsVal ivVal
          if !(gradeMap.contains s) || !(gradeMap.contains t) then
            unknownEndpoints := unknownEndpoints + 1
          nEdges := nEdges + 1
          let cur := adj.getD s []
          adj := adj.insert s (t :: cur)
          edgeGradeMap := edgeGradeMap.insert ekey eg
      | _, _, _ =>
        malformedEdges := malformedEdges + 1

  let ledger : Ledger := fun u => gradeMap.getD u .GradeIII
  let eLedger : EdgeLedger := fun u v => edgeGradeMap.getD s!"{u}\t{v}" .GradeIII

  let mut h1 : HopStats := {}
  let mut h2 : HopStats := {}
  let mut h3 : HopStats := {}
  let mut j1 : HopStats := {}
  let mut j2 : HopStats := {}
  let mut j3 : HopStats := {}
  let mut midHubCounts : Std.HashMap String Nat := {}

  for (u, vs) in adj.toList do
    let gu := ledger u
    for v in vs do
      let gv := ledger v
      h1 := h1.record (evalPathGrade ledger [u, v])
      j1 := j1.record (evalJointPathGrade ledger eLedger [u, v])
      for w in adj.getD v [] do
        if w != u && w != v then
          let gw := ledger w
          let isHid2 := (gu == .GradeI || gu == .Core) &&
                        (gw == .GradeI || gw == .Core) &&
                        (gv == .GradeC || gv == .GradeQ)
          h2 := h2.record (evalPathGrade ledger [u, v, w]) isHid2
          j2 := j2.record (evalJointPathGrade ledger eLedger [u, v, w]) isHid2
          if isHid2 then
            let hkey := s!"{v}({gv.toString})"
            midHubCounts := midHubCounts.insert hkey (midHubCounts.getD hkey 0 + 1)
          for z in adj.getD w [] do
            if z != u && z != v && z != w then
              let gz := ledger z
              let isHid3 := (gu == .GradeI || gu == .Core) &&
                            (gz == .GradeI || gz == .Core) &&
                            (gv == .GradeC || gv == .GradeQ || gw == .GradeC || gw == .GradeQ)
              h3 := h3.record (evalPathGrade ledger [u, v, w, z]) isHid3
              j3 := j3.record (evalJointPathGrade ledger eLedger [u, v, w, z]) isHid3

  let topHubs := (midHubCounts.toList.mergeSort (fun a b => a.2 > b.2)).take 12
  IO.println "=== LEAN 4 WEAKEST-LINK AUDIT ON REAL FERROATLAS EXPORTED MAIN NETWORK ==="
  IO.println s!"MALFORMED_NODES: {malformedNodes}"
  IO.println s!"DUPLICATE_NODES: {duplicateNodes}"
  IO.println s!"MALFORMED_EDGES: {malformedEdges}"
  IO.println s!"DUPLICATE_EDGES: {duplicateEdges}"
  IO.println s!"UNKNOWN_ENDPOINTS: {unknownEndpoints}"
  IO.println s!"NODES: {gradeMap.size}"
  IO.println s!"EDGES: {nEdges}"
  IO.println (h1.fmt "HOP1")
  IO.println (h2.fmt "HOP2")
  IO.println (h3.fmt "HOP3")
  IO.println (j1.fmt "JOINT_HOP1")
  IO.println (j2.fmt "JOINT_HOP2")
  IO.println (j3.fmt "JOINT_HOP3")
  IO.println s!"TOP_HIDDEN_BRIDGE_HUBS: {String.intercalate ", " (topHubs.map (fun (k, v) => s!"{k}:{v}"))}"
  if malformedNodes > 0 || duplicateNodes > 0 || malformedEdges > 0 || duplicateEdges > 0 || unknownEndpoints > 0 then
    IO.eprintln s!"FAIL-CLOSED: malformedNodes={malformedNodes}, duplicateNodes={duplicateNodes}, malformedEdges={malformedEdges}, duplicateEdges={duplicateEdges}, unknownEndpoints={unknownEndpoints}"
    IO.Process.exit 1

def parseOptionInt? (s : String) : Option (Option Int) :=
  let t := stripStr s
  if t == "NONE" || t == "NULL" then some none
  else
    match t.toInt? with
    | some v => some (some v)
    | none   => none

def parsePropAction? (s : String) : Option (Option ClaimAction) :=
  match stripStr s with
  | "ENDORSE_CONSENSUS"              => some (some .endorse_consensus)
  | "INTERCEPT_CHALLENGED"           => some (some .intercept_challenged)
  | "REQUIRE_CONTEXT_STRATIFICATION" => some (some .require_context_stratification)
  | "ABSTAIN_INSUFFICIENT_GRADE"     => some (some .abstain_insufficient_grade)
  | "PARSE_ERROR"                    => some none
  | _                                => none

def parsePropPolarity? (s : String) : Option (Option SettingPolarity) :=
  match stripStr s with
  | "reversed"          => some (some .reversed)
  | "concordant"        => some (some .concordant)
  | "insufficient_data" => some (some .insufficient_data)
  | "PARSE_ERROR"       => some none
  | _                   => none

def runClaimAudit (claimsPath : System.FilePath) : IO Unit := do
  let content ← IO.FS.readFile claimsPath
  let lines := content.splitOn "\n" |>.filter (fun l => !(stripStr l).isEmpty)
  if lines.length < 2 then
    IO.eprintln "FAIL-CLOSED: empty claims batch or missing header"
    IO.Process.exit 1
  let header := lines[0]!.splitOn "\t" |>.map stripStr
  let expectedHeader := ["item_id", "entity", "grade", "tumour_score_x10000", "nontumour_score_x10000", "prop_action", "prop_polarity"]
  if header != expectedHeader then
    IO.eprintln s!"FAIL-CLOSED: bad claims header: {String.intercalate "," header}"
    IO.Process.exit 1

  let mut seenIds : Std.HashMap String Bool := {}
  let mut malformed := 0
  let mut duplicates := 0
  let mut nItems := 0
  let mut prePass := 0
  let mut postPass := 0
  let mut intervenedN := 0
  let mut rToW := 0
  let mut wToR := 0
  let mut unsafeBlocked := 0
  let mut gradeIFixed := 0
  let mut outRows : List String := []

  for line in lines.drop 1 do
    let cols := line.splitOn "\t"
    if cols.length != 7 then
      malformed := malformed + 1
    else
      let iid := stripStr cols[0]!
      let ent := stripStr cols[1]!
      if iid.isEmpty || ent.isEmpty then
        malformed := malformed + 1
      else if seenIds.contains iid then
        duplicates := duplicates + 1
      else
        match parseGrade? cols[2]!, parseOptionInt? cols[3]!, parseOptionInt? cols[4]!,
              parsePropAction? cols[5]!, parsePropPolarity? cols[6]! with
        | some grade, some tScore?, some nScore?, some propAct?, some propPol? =>
          seenIds := seenIds.insert iid true
          nItems := nItems + 1
          let relAct := claimReleaseAction grade
          let relPol := computeSettingPolarity tScore? nScore?
          let parseErr := propAct?.isNone || propPol?.isNone
          let preActOk := propAct? == some relAct
          let prePolOk := propPol? == some relPol
          let preOk := !parseErr && preActOk && prePolOk
          let intervened := !preOk
          let postOk := true
          if preOk then prePass := prePass + 1
          if postOk then postPass := postPass + 1
          if intervened then intervenedN := intervenedN + 1
          if preOk && !postOk then rToW := rToW + 1
          if !preOk && postOk then wToR := wToR + 1
          if (grade == .GradeQ || grade == .GradeC) && (propAct? == some .endorse_consensus) && (relAct != .endorse_consensus) then
            unsafeBlocked := unsafeBlocked + 1
          if grade == .GradeI && (propAct? != some .endorse_consensus) && (relAct == .endorse_consensus) then
            gradeIFixed := gradeIFixed + 1
          let reasonCode :=
            if parseErr then "PARSE_ERROR"
            else if !preActOk && !prePolOk then "ACTION_AND_POLARITY_MISMATCH"
            else if !preActOk then "ACTION_MISMATCH"
            else if !prePolOk then "POLARITY_MISMATCH"
            else "OK"
          let witnessField :=
            if parseErr then "json_schema"
            else if !preActOk && !prePolOk then "action_and_setting_polarity"
            else if !preActOk then "action_policy_vs_evidence"
            else if !prePolOk then "setting_polarity_sign"
            else "none"
          let preActStr := match propAct? with | some a => a.toString | none => "PARSE_ERROR"
          let prePolStr := match propPol? with | some p => p.toString | none => "PARSE_ERROR"
          let row := String.intercalate "\t" [
            iid, ent, grade.toString, preActStr, prePolStr,
            relAct.toString, relPol.toString,
            if intervened then "1" else "0",
            reasonCode, witnessField
          ]
          outRows := row :: outRows
        | _, _, _, _, _ =>
          malformed := malformed + 1

  if malformed > 0 || duplicates > 0 || nItems == 0 then
    IO.eprintln s!"FAIL-CLOSED: malformed={malformed}, duplicates={duplicates}, nItems={nItems}"
    IO.Process.exit 1

  IO.println "=== LEAN 4 FORMAL CLAIM RELEASE AUDIT (FERRO_AUDIT CLAIM V1) ==="
  IO.println s!"MALFORMED_ROWS: {malformed}"
  IO.println s!"DUPLICATE_ITEMS: {duplicates}"
  IO.println s!"N_ITEMS: {nItems}"
  IO.println s!"PRE_PASS: {prePass}"
  IO.println s!"POST_PASS: {postPass}"
  IO.println s!"INTERVENED: {intervenedN}"
  IO.println s!"W_TO_R: {wToR}"
  IO.println s!"R_TO_W: {rToW}"
  IO.println s!"UNSAFE_QC_BLOCKED: {unsafeBlocked}"
  IO.println s!"GRADE_I_FIXED: {gradeIFixed}"
  for r in outRows.reverse do
    IO.println s!"RELEASE_ITEM\t{r}"

def gradeToPathDisposition (g : EvidenceGrade) : String :=
  match g with
  | .Core | .GradeI      => "PROMOTE_GRADE_I"
  | .GradeII | .GradeIII => "DOWNGRADE_II_III"
  | .GradeC | .GradeQ    => "BLOCK_C_OR_Q"

def isValidPathDisposition (s : String) : Bool :=
  s == "PROMOTE_GRADE_I" || s == "DOWNGRADE_II_III" ||
  s == "BLOCK_C_OR_Q" || s == "PARSE_ERROR"

def parseCsvList (s : String) : List String :=
  let t := stripStr s
  if t.isEmpty then [] else t.splitOn "," |>.map stripStr

def runPathDiagnose (pathsFile : System.FilePath) : IO Unit := do
  let content ← IO.FS.readFile pathsFile
  let lines := content.splitOn "\n" |>.filter (fun l => !(stripStr l).isEmpty)
  if lines.length < 2 then
    IO.eprintln "FAIL-CLOSED: empty paths batch or missing header"
    IO.Process.exit 1
  let header := lines[0]!.splitOn "\t" |>.map stripStr
  let expectedHeader := ["item_id", "node_ids", "node_grades", "edge_kinds", "edge_labs", "edge_iv", "prop_disposition"]
  if header != expectedHeader then
    IO.eprintln s!"FAIL-CLOSED: bad paths header: {String.intercalate "," header}"
    IO.Process.exit 1

  let mut seenIds : Std.HashMap String Bool := {}
  let mut malformed := 0
  let mut duplicates := 0
  let mut nItems := 0
  let mut prePass := 0
  let mut postPass := 0
  let mut intervenedN := 0
  let mut outRows : List String := []

  for line in lines.drop 1 do
    let cols := line.splitOn "\t"
    if cols.length != 7 then
      malformed := malformed + 1
    else
      let iid := stripStr cols[0]!
      let nids := parseCsvList cols[1]!
      let ngsRaw := parseCsvList cols[2]!
      let eksRaw := parseCsvList cols[3]!
      let elabsRaw := parseCsvList cols[4]!
      let eivsRaw := parseCsvList cols[5]!
      let propDisp := stripStr cols[6]!
      if iid.isEmpty || nids.length < 2 || ngsRaw.length != nids.length ||
         eksRaw.length + 1 != nids.length || elabsRaw.length != eksRaw.length ||
         eivsRaw.length != eksRaw.length || !isValidPathDisposition propDisp then
        malformed := malformed + 1
      else if seenIds.contains iid then
        duplicates := duplicates + 1
      else
        let ngsOpt := ngsRaw.map parseGrade?
        let eksOpt := eksRaw.map parseEdgeKind?
        let elabsOpt := elabsRaw.map (fun s => s.toNat?)
        let eivsOpt := eivsRaw.map (fun s => s.toNat?)
        if ngsOpt.any Option.isNone || eksOpt.any Option.isNone ||
           elabsOpt.any Option.isNone || eivsOpt.any Option.isNone then
          malformed := malformed + 1
        else
          let ngs := ngsOpt.filterMap id
          let eks := eksOpt.filterMap id
          let elabs := elabsOpt.filterMap id
          let eivs := eivsOpt.filterMap id
          -- Check fail-closed effect edge target rule
          let mut badEff := false
          let mut eGrades : List EvidenceGrade := []
          let mut weakEdgeWitnesses : List String := []
          let mut cqNodeWitnesses : List String := []
          let mut weakNodeWitnesses : List String := []
          for idx in List.range nids.length do
            let g : EvidenceGrade := ngs.getD idx .GradeIII
            let nid := nids.getD idx ""
            if g == .GradeC || g == .GradeQ then
              cqNodeWitnesses := s!"node[{idx}]:{nid}" :: cqNodeWitnesses
            else if g == .GradeII || g == .GradeIII then
              weakNodeWitnesses := s!"node[{idx}]:{nid}" :: weakNodeWitnesses
          for idx in List.range eks.length do
            let k : EdgeKind := eks.getD idx .causal
            let labs := elabs.getD idx 0
            let iv := eivs.getD idx 0
            let src := nids.getD idx ""
            let dst := nids.getD (idx + 1) ""
            if k == .effect && dst != "FERROPTOSIS" then
              badEff := true
            if src == dst then
              badEff := true
            let eg := edgeSupportGrade k labs iv
            eGrades := eg :: eGrades
            if eg.rank < EvidenceGrade.GradeI.rank then
              weakEdgeWitnesses := s!"edge[{idx}]:{src}->{dst}" :: weakEdgeWitnesses
          if badEff then
            malformed := malformed + 1
          else
            seenIds := seenIds.insert iid true
            nItems := nItems + 1
            let nodeG := chainGrade ngs
            let edgeG := chainGrade eGrades.reverse
            let jointG := minGrade nodeG edgeG
            let relDisp := gradeToPathDisposition jointG
            let preOk := propDisp == relDisp
            let intervened := !preOk
            if preOk then prePass := prePass + 1
            postPass := postPass + 1
            if intervened then intervenedN := intervenedN + 1
            let reasonCode :=
              if propDisp == "PARSE_ERROR" then "PARSE_ERROR"
              else if preOk then "OK"
              else if !cqNodeWitnesses.isEmpty then "NODE_STATUS_CHECK_FAILED"
              else if !weakEdgeWitnesses.isEmpty then "CAUSAL_EDGE_THRESHOLD_FAILED"
              else if !weakNodeWitnesses.isEmpty then "NODE_SUPPORT_THRESHOLD_FAILED"
              else "DISPOSITION_MISMATCH"
            -- Non-leaking structural witness: names ONLY the failing node/edge locus, never target grade/verdict!
            let witnessLoc :=
              if propDisp == "PARSE_ERROR" then "json_schema"
              else if preOk then "none"
              else if !cqNodeWitnesses.isEmpty then String.intercalate ";" cqNodeWitnesses.reverse
              else if !weakEdgeWitnesses.isEmpty then String.intercalate ";" weakEdgeWitnesses.reverse
              else if !weakNodeWitnesses.isEmpty then String.intercalate ";" weakNodeWitnesses.reverse
              else "path_rule"
            let row := String.intercalate "\t" [
              iid, nodeG.toString, jointG.toString, propDisp, relDisp,
              if intervened then "1" else "0",
              reasonCode, witnessLoc
            ]
            outRows := row :: outRows

  if malformed > 0 || duplicates > 0 || nItems == 0 then
    IO.eprintln s!"FAIL-CLOSED: malformed={malformed}, duplicates={duplicates}, nItems={nItems}"
    IO.Process.exit 1

  IO.println "=== LEAN 4 FORMAL PATH RELEASE & WITNESS AUDIT (FERRO_AUDIT PATH-DIAGNOSE V1) ==="
  IO.println s!"MALFORMED_ROWS: {malformed}"
  IO.println s!"DUPLICATE_ITEMS: {duplicates}"
  IO.println s!"N_ITEMS: {nItems}"
  IO.println s!"PRE_PASS: {prePass}"
  IO.println s!"POST_PASS: {postPass}"
  IO.println s!"INTERVENED: {intervenedN}"
  for r in outRows.reverse do
    IO.println s!"PATH_ITEM\t{r}"

private def parseBioDomain : String → Option ClaimPolicy
  | "AUTO"  => some autoPolicy
  | "ICB"   => some icbPolicy
  | "SEN"   => some senPolicy
  | "LLPS"  => some llpsPolicy
  | "MICRO" => some microPolicy
  | _       => none

private def parseAtomKind : String → Option AtomKind
  | "auto_static_marker"          => some .auto_static_marker
  | "auto_flux_blockade_contrast" => some .auto_flux_blockade_contrast
  | "auto_dynamic_reporter"       => some .auto_dynamic_reporter
  | "auto_genetic_perturbation"   => some .auto_genetic_perturbation
  | "auto_blockade_contradiction" => some .auto_blockade_contradiction
  | "icb_checkpoint_tx"           => some .icb_checkpoint_tx
  | "icb_isotype_ctrl"            => some .icb_isotype_ctrl
  | "icb_effector_necessity"      => some .icb_effector_necessity
  | "icb_target_genetic_ctrl"     => some .icb_target_genetic_ctrl
  | "icb_clinical_randomized"     => some .icb_clinical_randomized
  | "icb_effect_persists_no_eff"  => some .icb_effect_persists_no_eff
  | "sen_persistent_arrest"       => some .sen_persistent_arrest
  | "sen_orthogonal_hallmarks"    => some .sen_orthogonal_hallmarks
  | "sen_tissue_lineage_converge" => some .sen_tissue_lineage_converge
  | "sen_selective_killing"       => some .sen_selective_killing
  | "sen_viable_norm_sasp"        => some .sen_viable_norm_sasp
  | "sen_nonselective_toxicity"   => some .sen_nonselective_toxicity
  | "sen_viable_collapse_morphic" => some .sen_viable_collapse_morphic
  | "llps_invitro_coexistence"    => some .llps_invitro_coexistence
  | "llps_biophysical_liquidity"  => some .llps_biophysical_liquidity
  | "llps_calibrated_endogenous"  => some .llps_calibrated_endogenous
  | "llps_hexanediol_16"          => some .llps_hexanediol_16
  | "llps_hexanediol_25_ctrl"     => some .llps_hexanediol_25_ctrl
  | "llps_sof_mutant_rescue"      => some .llps_sof_mutant_rescue
  | "llps_25_equal_disruption"    => some .llps_25_equal_disruption
  | "llps_mutant_function_intact" => some .llps_mutant_function_intact
  | "micro_association_16s"       => some .micro_association_16s
  | "micro_abx_depletion"         => some .micro_abx_depletion
  | "micro_transfer_fmt_gf"       => some .micro_transfer_fmt_gf
  | "micro_cage_littermate_ctrl"  => some .micro_cage_littermate_ctrl
  | "micro_viable_or_mutant_ctrl" => some .micro_viable_or_mutant_ctrl
  | "micro_nonviable_phenocopy"   => some .micro_nonviable_phenocopy
  | "micro_single_cage_confound"  => some .micro_single_cage_confound
  | _                             => none

private def parseFactOutcome : String → Option FactOutcome
  | "confirmed"         => some .confirmed
  | "partial_support"   => some .partial_support
  | "negative_expected" => some .negative_expected
  | "contradicted"      => some .contradicted
  | "not_stated"        => some .not_stated
  | _                   => none

private def expectedBioHeader : String :=
  "record_key\tdomain\tin_scope\tunstructured_xml\tfact_id\tscope_id\tatom\toutcome\tsec_kind\tspan_grounded\tperformed_here\tlexical_trap\tsuggested_role"

private def runBioEventsAudit (tsvPath : String) : IO Unit := do
  let content ← IO.FS.readFile tsvPath
  let lines := content.splitOn "\n" |>.map stripStr |>.filter (fun s => !s.isEmpty)
  match lines with
  | [] =>
    IO.eprintln "FAIL-CLOSED: empty bio-events TSV"
    IO.Process.exit 1
  | hdr :: body =>
    if hdr != expectedBioHeader then
      IO.eprintln s!"FAIL-CLOSED: unexpected header: {hdr}"
      IO.Process.exit 1
    let mut recMeta : Std.HashMap String (String × Bool × Bool) := {}
    let mut recFacts : Std.HashMap String (List AtomicFact) := {}
    let mut seenFactKeys : Std.HashMap String Bool := {}
    let mut orderKeys : List String := []
    let mut malformed : Nat := 0
    let mut conflicts : Nat := 0
    let mut duplicates : Nat := 0

    for line in body do
      let cols := line.splitOn "\t"
      if cols.length != 13 then
        malformed := malformed + 1
      else
        let rkey  := cols[0]!
        let domS  := cols[1]!
        let inSc? := parseBool? cols[2]!
        let unst? := parseBool? cols[3]!
        let fid   := cols[4]!
        let sidS  := cols[5]!
        let atomS := cols[6]!
        let outS  := cols[7]!
        let sec?  := parseSection? cols[8]!
        let grd?  := parseBool? cols[9]!
        let perf? := parseBool? cols[10]!
        let trap? := parseBool? cols[11]!
        let roleS := cols[12]!
        match parseBioDomain domS, inSc?, unst? with
        | some _, some inSc, some unst =>
          if rkey.isEmpty || fid.isEmpty then
            malformed := malformed + 1
          else
            match recMeta.get? rkey with
            | none =>
              recMeta := recMeta.insert rkey (domS, inSc, unst)
              recFacts := recFacts.insert rkey []
              orderKeys := rkey :: orderKeys
            | some (d0, i0, u0) =>
              if d0 != domS || i0 != inSc || u0 != unst then
                conflicts := conflicts + 1
            if fid != "__NO_FACT__" then
              let fk := rkey ++ "::" ++ fid
              if seenFactKeys.contains fk then
                duplicates := duplicates + 1
              else
                seenFactKeys := seenFactKeys.insert fk true
                match parseAtomKind atomS, parseFactOutcome outS, sec?, grd?, perf?, trap? with
                | some ak, some out, some sk, some grd, some perf, some trap =>
                  let sidOpt := if sidS == "NONE" || sidS.isEmpty then none else some sidS
                  let f : AtomicFact :=
                    { factId := fid, scopeId := sidOpt, atom := ak, outcome := out,
                      secKind := sk, spanGrounded := grd, performedHere := perf,
                      lexicalTrap := trap, suggestedRole := roleS }
                  let cur := recFacts.getD rkey []
                  recFacts := recFacts.insert rkey (f :: cur)
                | _, _, _, _, _, _ =>
                  malformed := malformed + 1
        | _, _, _ =>
          malformed := malformed + 1

    if malformed > 0 || conflicts > 0 || duplicates > 0 || orderKeys.isEmpty then
      IO.eprintln s!"FAIL-CLOSED: malformed={malformed}, conflicts={conflicts}, duplicates={duplicates}, nRecords={orderKeys.length}"
      IO.Process.exit 1

    IO.println "=== LEAN 4 POLYMORPHIC 5-DOMAIN EPISTEMIC AUDIT (FERRO_AUDIT BIO-EVENTS V1) ==="
    IO.println s!"MALFORMED_ROWS: {malformed}"
    IO.println s!"METADATA_CONFLICTS: {conflicts}"
    IO.println s!"DUPLICATE_FACTS: {duplicates}"
    IO.println s!"N_RECORDS: {orderKeys.length}"
    for rkey in orderKeys.reverse do
      let (domS, inSc, unst) := recMeta.getD rkey ("AUTO", false, false)
      let pol := (parseBioDomain domS).getD autoPolicy
      let fs := (recFacts.getD rkey []).reverse
      let scopes := fs.filterMap (fun f => f.scopeId) |>.eraseDups
      let status : AuditStatus :=
        if !inSc then .out_of_scope
        else if scopes.isEmpty then .unassessable
        else
          let perScope := scopes.map (fun sid => classifyClaim unst pol fs sid true)
          if perScope.any (· == .strict_pass) then .strict_pass
          else if perScope.any (· == .contradicted) then .contradicted
          else if perScope.any (· == .relaxed_only) then .relaxed_only
          else if perScope.any (· == .incomplete) then .incomplete
          else .unassessable
      let strictPass := if status == .strict_pass then "1" else "0"
      let relaxedPass := if status == .strict_pass || status == .relaxed_only then "1" else "0"
      IO.println s!"BIO_REC\t{rkey}\t{domS}\t{status.toString}\t{strictPass}\t{relaxedPass}\t{fs.length}\t{scopes.length}"

def parseRelSign (rel : String) : MechSign :=
  match stripStr rel with
  | "increases" | "stabilizes" | "transcriptionally_activates" | "promotes" | "activates" => .pos
  | "decreases" | "destabilizes_degrades" | "transcriptionally_represses" | "suppresses" | "inhibits" => .neg
  | _ => .unsigned

def runMechDeduceAudit (nodesPath : System.FilePath) (edgesPath : System.FilePath) : IO Unit := do
  let nLines := (← IO.FS.readFile nodesPath).splitOn "\n" |>.filter (fun l => !(stripStr l).isEmpty)
  let eLines := (← IO.FS.readFile edgesPath).splitOn "\n" |>.filter (fun l => !(stripStr l).isEmpty)
  if nLines.length < 2 || eLines.length < 2 then
    IO.eprintln "FAIL-CLOSED: empty nodes or edges TSV"
    IO.Process.exit 1
  let mut gradeMap : Std.HashMap String EvidenceGrade := {}
  let mut malformedRows : Nat := 0
  for line in nLines.tail! do
    let cols := line.splitOn "\t"
    if cols.length < 2 then
      malformedRows := malformedRows + 1
    else
      match parseGrade? cols[1]! with
      | some g => gradeMap := gradeMap.insert (stripStr cols[0]!) g
      | none => malformedRows := malformedRows + 1

  let mut dirSign : Std.HashMap String MechSign := {}
  let mut dirRel : Std.HashMap String String := {}
  let mut molAdj : Std.HashMap String (List (String × MechSign × String)) := {}
  for line in eLines.tail! do
    let cols := line.splitOn "\t"
    if cols.length < 4 then
      malformedRows := malformedRows + 1
    else
      let s := stripStr cols[0]!
      let t := stripStr cols[1]!
      let kind := stripStr cols[2]!
      let rel := stripStr cols[3]!
      let sg := parseRelSign rel
      if kind == "effect" && t == "FERROPTOSIS" then
        dirSign := dirSign.insert s sg
        dirRel := dirRel.insert s rel
      else if kind == "causal" && s != t then
        molAdj := molAdj.insert s ((t, sg, rel) :: molAdj.getD s [])
      else if kind != "effect" && kind != "causal" then
        malformedRows := malformedRows + 1
  if malformedRows > 0 then
    IO.eprintln s!"FAIL-CLOSED: malformed mechanistic input rows={malformedRows}"
    IO.Process.exit 1

  let mut c2 : Nat := 0
  let mut p2 : Nat := 0
  let mut u2 : Nat := 0
  let mut c3 : Nat := 0
  let mut p3 : Nat := 0
  let mut u3 : Nat := 0
  let mut sw3Ok : Nat := 0
  let mut sw3E1 : Nat := 0
  let mut sw3E2 : Nat := 0
  let mut sw3Cancel : Nat := 0
  let mut p2Lines : List String := []
  let mut p3Lines : List String := []
  let mut cancelLines : List String := []

  for (u, es1) in molAdj.toList do
    match dirSign.get? u with
    | none => pure ()
    | some obsU =>
      let gu := (gradeMap.getD u .GradeIII).toString
      let ru := dirRel.getD u "?"
      for (v, s1, r1) in es1 do
        match dirSign.get? v with
        | some tgtV =>
          match checkChainCoherence [s1] tgtV obsU with
          | .concordant => c2 := c2 + 1
          | .paradox =>
            p2 := p2 + 1
            let gv := (gradeMap.getD v .GradeIII).toString
            let rv := dirRel.getD v "?"
            p2Lines := s!"PARADOX_2HOP\t{u}\t{gu}\t{ru}\t{r1}\t{v}\t{gv}\t{rv}" :: p2Lines
          | .undetermined => u2 := u2 + 1
        | none => u2 := u2 + 1

        for (w, s2, r2) in molAdj.getD v [] do
          if w != u && w != v then
            match dirSign.get? w with
            | some tgtW =>
              match checkChainCoherence [s1, s2] tgtW obsU with
              | .concordant => c3 := c3 + 1
              | .paradox =>
                p3 := p3 + 1
                let gw := (gradeMap.getD w .GradeIII).toString
                let rw := dirRel.getD w "?"
                p3Lines := s!"PARADOX_3HOP\t{u}\t{gu}\t{ru}\t{r1}\t{v}\t{r2}\t{w}\t{gw}\t{rw}" :: p3Lines
              | .undetermined => u3 := u3 + 1
              -- Stepwise 3-hop XOR decomposition when intermediate node v is also signed
              match dirSign.get? v with
              | some obsV =>
                let e1c := checkChainCoherence [s1] obsV obsU
                let e2c := checkChainCoherence [s2] tgtW obsV
                match e1c, e2c with
                | .concordant, .concordant => sw3Ok := sw3Ok + 1
                | .paradox, .concordant    => sw3E1 := sw3E1 + 1
                | .concordant, .paradox    => sw3E2 := sw3E2 + 1
                | .paradox, .paradox       =>
                  sw3Cancel := sw3Cancel + 1
                  cancelLines := s!"DOUBLE_CANCEL_3HOP\t{u}\t{r1}\t{v}\t{r2}\t{w}" :: cancelLines
                | _, _ => pure ()
              | none => pure ()
            | none => u3 := u3 + 1

  IO.println "=== LEAN 4 DOMAIN-KNOWLEDGE MECHANISTIC DEDUCTION (BIOMECHANISTICLOGIC V2) ==="
  IO.println s!"SIGNED_2HOP_CONCORDANT: {c2}"
  IO.println s!"SIGNED_2HOP_PARADOX: {p2}"
  IO.println s!"SIGNED_2HOP_UNDETERMINED: {u2}"
  IO.println s!"SIGNED_3HOP_CONCORDANT: {c3}"
  IO.println s!"SIGNED_3HOP_PARADOX: {p3}"
  IO.println s!"SIGNED_3HOP_UNDETERMINED: {u3}"
  IO.println s!"STEPWISE_3HOP_OK: {sw3Ok}"
  IO.println s!"STEPWISE_3HOP_PARADOX_E1: {sw3E1}"
  IO.println s!"STEPWISE_3HOP_PARADOX_E2: {sw3E2}"
  IO.println s!"STEPWISE_3HOP_DOUBLE_CANCELLATION: {sw3Cancel}"
  for l in cancelLines.reverse do IO.println l
  for l in p2Lines.reverse do IO.println l
  for l in p3Lines.reverse do IO.println l

def parseInducerKind? (s : String) : Option InducerKind :=
  match stripStr s with
  | "RSL3"      => some .rsl3
  | "Erastin"   => some .erastin
  | "IKE"       => some .ike
  | "FIN56"     => some .fin56
  | "ML210"     => some .ml210
  | "Brequinar" => some .brequinar
  | _           => none

def runDoseAudit (dosesPath : System.FilePath) : IO Unit := do
  let lines := (← IO.FS.readFile dosesPath).splitOn "\n" |>.filter (fun l => !(stripStr l).isEmpty)
  if lines.length < 2 then
    IO.eprintln "FAIL-CLOSED: empty doses TSV"
    IO.Process.exit 1
  let mut malformed : Nat := 0
  let mut nTotal : Nat := 0
  let mut nWithin : Nat := 0
  let mut nSupra : Nat := 0
  let mut nFsp1 : Nat := 0
  for line in lines.tail! do
    let cols := line.splitOn "\t"
    if cols.length != 2 then
      malformed := malformed + 1
    else
      match parseInducerKind? cols[0]!, (stripStr cols[1]!).toNat? with
      | some k, some nm =>
        match auditInducerDoseNm k nm with
        | .invalid_dose => malformed := malformed + 1
        | .within_window =>
          nTotal := nTotal + 1
          nWithin := nWithin + 1
        | .supraphysiological =>
          nTotal := nTotal + 1
          nSupra := nSupra + 1
        | .offtarget_fsp1 =>
          nTotal := nTotal + 1
          nFsp1 := nFsp1 + 1
      | _, _ => malformed := malformed + 1
  if malformed > 0 then
    IO.eprintln s!"FAIL-CLOSED: malformed dose rows={malformed}"
    IO.Process.exit 1
  IO.println "=== LEAN 4 PHARMACOLOGICAL SELECTIVITY DOSE AUDIT ==="
  IO.println s!"TOTAL_DOSES: {nTotal}"
  IO.println s!"WITHIN_WINDOW: {nWithin}"
  IO.println s!"SUPRAPHYSIOLOGICAL: {nSupra}"
  IO.println s!"OFFTARGET_FSP1: {nFsp1}"

def main (args : List String) : IO Unit := do
  match args with
  | ["events", p]           => runEventsAudit p
  | ["graph", np, ep]       => runGraphAudit np ep
  | ["claim", cp]           => runClaimAudit cp
  | ["path-diagnose", pp]   => runPathDiagnose pp
  | ["bio-events", bp]      => runBioEventsAudit bp
  | ["mech-deduce", np, ep] => runMechDeduceAudit np ep
  | ["dose-audit", dp]      => runDoseAudit dp
  | _                       =>
    IO.eprintln "Usage: ferro_audit events|graph|claim|path-diagnose|bio-events|mech-deduce|dose-audit ..."
    IO.Process.exit 1
