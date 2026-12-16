# ADR-M2-059 — HD-02 Revision Final Report (v0.3.1)

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

## 1. Result

The requested HD-02 revision is incorporated in
`ADR_M2_059_v0_3_1_REVIEW_CANDIDATE_20261216.md`.

**Status: review candidate for ChatGPT independent review — not accepted, not
landed, not effective.**

**A1.2 remains NOT READY / NOT AUTHORIZED.**

The earlier v0.3.0 Option B finding on HD-02 is addressed at the **requirement
level**: the next ADR candidate now contains the confirmed binding
requirement that the pre-restore original database must be preserved and must
not be permanently lost even after a post-replacement validation failure,
crash, or interruption. The specific preservation/rollback/staging/recovery
mechanism is **not decided** and is explicitly OPEN.

The candidate is not declared acceptable by this revision. HD-02 mechanism
decisions (HD-02-M1..M6), HD-03 (restore lock lifecycle), and HD-04
(reporting/evidence schema) remain OPEN and block design acceptance under
the completeness standard used in the v0.3.0 review. Whether Human accepts
those as permitted OPEN constraints is a later Human decision.

## 2. Exact v0.3.1 changes

1. **Mandatory HD-02 requirement** added to §8 and §13 using binding “must”
   language: pre-restore original database must be preserved and must not be
   permanently lost, even if post-replacement validation fails or the restore
   process crashes or is interrupted.
2. **Pre-replacement validation explicitly ordered before any destructive
   replacement** (§8 “恢复前预检（HD-02）”): `mode=ro` snapshot checks for
   integrity, foreign keys, head, table set, row counts, per-table row hash,
   audit chain. Failure must not replace the original; original stays intact.
3. **Unambiguous failure boundaries:** pre-replacement validation failure →
   no replacement; post-replacement validation failure or interruption →
   stop, do not start the service, preserve all available recovery evidence;
   original DB remains recoverable and must not be permanently lost.
4. **No false implementation claim:** the candidate explicitly states
   `os.replace(snapshot, db)` alone is not sufficient and may not be claimed
   to implement the guarantee.
5. **Mechanism OPEN:** HD-02-M1..M6 identify the exact unresolved choices
   (coverage, durable creation/verification, crash state, rollback path,
   retention, companion WAL update); no mechanism is selected.
6. **HD-03 and HD-04 remain OPEN** with their previous meaning.
7. Candidate version, HD-02 decision-input row, and revision history updated.

The exact v0.3.0 → v0.3.1 unified diff is
`ADR_M2_059_v0_3_0_TO_v0_3_1_REVIEW_CANDIDATE_20261216.diff`.

## 3. Consistency and boundaries

- **WAL_BACKUP_SPEC 1.0.0** still prescribes post-replacement validation and
  does not define pre-replacement validation or original-DB preservation.
  v0.3.1 adds the requirement; the needed WAL companion update is OPEN
  (HD-02-M6). The current WAL procedure alone does not satisfy HD-02.
- **ADR-064 D16** is respected: same `ResolvedDatabase` identity and
  application-layer lock boundary, no new path or lock semantics.
- **ADR-065 v0.3.0 accepted design content** fixes doctor handling; it does
  not supply a restore lock sequence. HD-03 remains OPEN.
- **ISOLATION 1.0.2 plus accepted errata design** is unaffected for the
  ADR-059-cited §1/§3/§5; reviews of ISOLATION 1.0.3 remain non-effective
  candidates.
- **A1 Plan v0.4.5** still states the A1.2 precondition and test structure;
  the Plan alignment candidate is not landed and does not supply HD-02.
- **The 2026-12-16 design decisions** are accepted content, not effective
  baseline changes. Official files remain unchanged.

ADR-059 can still be decided independently of the unlanded doctor/alignment
candidates; that independence does not accept v0.3.1 or close its OPEN
decisions.

## 4. Admission / evidence status

**A1.2 NOT READY.** ADR-059 is not accepted. ADR-065 is accepted design
content but remains unlanded; alignment is not landed. H-1..H-7 and handle
capability remain OPEN/BLOCKED; old-CLI and non-atomic handoff remain.
BK-01..06, LL-01..08 basics, and §6.1 evidence are in-stage evidence not yet
produced. E-10 and A1.3-PROD-BACKUP remain later obligations. A1.2
authorization is not granted.

## 5. Deliverables

| Deliverable | File |
| --- | --- |
| v0.3.1 candidate | `docs/reviews/ADR_M2_059_v0_3_1_REVIEW_CANDIDATE_20261216.md` |
| Exact v0.3.0 → v0.3.1 diff | `docs/reviews/ADR_M2_059_v0_3_0_TO_v0_3_1_REVIEW_CANDIDATE_20261216.diff` |
| HD-02 confirmed requirement record | `docs/reviews/ADR_M2_059_HD_02_CONFIRMED_REQUIREMENT_RECORD_20261216.md` |
| Updated Human decisions | `docs/reviews/ADR_M2_059_HUMAN_DECISIONS_REQUIRED_V0_3_1_20261216.md` |
| Updated design completeness matrix | `docs/reviews/ADR_M2_059_DESIGN_COMPLETENESS_MATRIX_V0_3_1_20261216.md` |
| Updated cross-document consistency | `docs/reviews/ADR_M2_059_CROSS_DOCUMENT_CONSISTENCY_V0_3_1_20261216.md` |
| Updated A1.2 admission impact | `docs/reviews/A1_2_ADMISSION_IMPACT_UPDATE_ADR_059_V0_3_1_20261216.md` |
| Source/hash manifest | `docs/reviews/ADR_M2_059_REVIEW_SOURCE_MANIFEST_V0_3_1_20261216.md` |
| Evidence index | `docs/reviews/ADR_M2_059_REVIEW_EVIDENCE_INDEX_V0_3_1_20261216.md` |

## 6. Validation

- v0.3.0 hash confirmed before edit:
  `87d43bef1057c950417f79e29d5af2bbd2e635a02d98fb8cbba2b9b43027a724`.
- v0.3.1 candidate SHA-256:
  `323c320a28fc9becbc435844094a28ce89aa66290567326946079e1808754f62`.
- Exact diff generated from immutable v0.3.0; candidate cross-checks and
  source-hash verification recorded under
  `docs/reviews/ADR_M2_059_V0_3_1_20261216_EVIDENCE/`.
- Documentation-only validation; no backup/restore, SQLite, migration,
  implementation, BK/LL run, or Gate execution. No result is operational
  evidence.

This report returns the v0.3.1 candidate for independent review. It does not
accept ADR-059, does not land it, and does not authorize A1.2.
