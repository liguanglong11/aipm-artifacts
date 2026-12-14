# Round 21 Phase 2A.2B — Independent Review Findings Correction Report

**Status: READINESS_CORRECTION_PASS** (document/JSON correction only; no C3/C4 source change; no Batch executed; NOT implementation authorization)
**Version**: v1.0 — 2026-12-14 17:40 +0800
**Baseline**: Phase 2A.2A commit 6afaa7cc8f2bbe2c4991c8a3ee2058191cf09ff5 (unchanged); C3 sha 0d540860…47a023; C4 sha 940d5673…181854; sites_v3 sha 80c17113…5617a.

## R6 — Migration Plan batch allocation corrected

Independent review found the 2A.2A text used inaccurate contiguous ranges. Verified from sites_v3.json (script-computed, exactly equals review baseline):

- **A (6)**: S001–S006
- **B (10)**: S039–S044, S067–S070
- **C (39)**: S007–S013, S017–S026, S045–S066
- **D (15)**: S014–S016, S027–S038

Sub-batch (separate from primary_batch; disjoint; sum 70):
- A1 = S003, S004, S005, S006 (4)
- A1b = S001 (1)
- A2 = S002 (1)
- B = S039, S040, S041, S042, S043, S044, S067, S068, S069, S070 (10)
- C1 = S013, S017, S018, S019, S020, S021, S022, S023, S024, S025, S026, S045, S046, S047, S048, S049, S050, S051, S052, S053, S054, S055, S056, S057, S058, S059, S060, S061, S062, S063, S064, S065, S066 (33)
- C2 = S007, S008, S009, S010, S011, S012 (6)
- D = S014, S015, S016, S027, S028, S029, S030, S031, S032, S033, S034, S035, S036, S037, S038 (15)

C1/C2 disjoint and 33+6=39; A1+A1b+A2=6; B=10; D=15; union=70. E remains a global gate after all 70 source_ids pass independent acceptance. Exact lists, not ranges, are in UPDATED_MIGRATION_PLAN.md and verified by script (MECHANICAL_VALIDATION.json).

## R7 — SOURCE_DATAFLOW_MATRIX statuses

`UPDATED_SOURCE_DATAFLOW_MATRIX.json`: 70 records; each of 7 fields (ir_object_or_comparison, expected_source, actual_source, condition_source, source_token_source, source_evidence_source, expected_canonical_rule) has its own status in {VERIFIED, PROPOSED, UNKNOWN, NOT_APPLICABLE} plus evidence for VERIFIED and value.
- Status counts across 70×7=490 fields: VERIFIED 31, PROPOSED 11, UNKNOWN 436, NOT_APPLICABLE 12.
- VERIFIED only for actually source-inspected sites (S001–S012) and has evidence reference (line). PROPOSED for designed but unimplemented items (e.g. S002 IR/provenance, S007–S012 dup rule). UNKNOWN otherwise. NOT_APPLICABLE has reason in value.
- unresolved_unknowns is generated from status: exactly the UNKNOWN+PROPOSED fields; VERIFIED never listed. **65/70 sites still have at least one non-VERIFIED field → not implementation ready.**
- legacy_expression preserved verbatim from C4 source lines; no source or baseline changed.

## R8 — 70-point gate strengthened

`TEST_GATE_MATRIX.json` has 70 rows, one per source_id: test_id GATE-Sxxx, expected_input, expected_canonical_finding (PROPOSED/UNKNOWN flagged), canonical_rule_status, expected_source_status, actual_source_status, expected_exit_code=1, stop_condition, legacy_deletion_gate. All are **PLANNED** (not executed). Any UNKNOWN or PROPOSED source field ⇒ site not implementation-ready and legacy deletion BLOCKED. Passing expected_canonical_rule != UNKNOWN is NOT sufficient; gate requires static mapping, dataflow source verification, positive/negative behavior, JSON/human output, dedup, and independent acceptance before deletion. S001 (A1b), S002 (A2), S007–S012 (C2) special gates preserved. UPDATED_TEST_AND_ADVERSARIAL_MATRIX.md distinguishes test categories and statuses.

## Parse Error / value_state semantics

- Two distinct dimensions: (A) field-level value_state ∈ {PRESENT, NA, MISSING, INSUFFICIENT} — **PARSE_ERROR is NOT a field-level value_state**; (B) document-level parse_errors diagnostics for exit 2.
- Parse errors are NOT canonical findings; never counted in findings_count; exit 2; JSON `parse_errors` array and human diagnostics must be the same set (target design; current code prints plain text no JSON — gap).
- See UPDATED_CANONICAL_FINDING_SPEC.md for explicit shapes/examples and TEST_AND_ADVERSARIAL_MATRIX for tests.

## Mechanical verification

See MECHANICAL_VALIDATION.json: 70 unique source_id; batch counts 6/10/39/15; sub-batch disjoint/cover; C1/C2 disjoint; statuses valid; VERIFIED has evidence; NA has reason; unresolved_unknowns exactly UNKNOWN+PROPOSED; VERIFIED not in unresolved; 70 gates; errors = [].

## Files

READINESS_CORRECTION_REPORT.md; UPDATED_MIGRATION_PLAN.md; UPDATED_SOURCE_DATAFLOW_MATRIX.json; UPDATED_CANONICAL_FINDING_SPEC.md; UPDATED_TEST_AND_ADVERSARIAL_MATRIX.md; UPDATED_RISK_AND_ROLLBACK_PLAN.md; RED_TEAM_REPORT.md; TEST_GATE_MATRIX.json; MECHANICAL_VALIDATION.json; MANIFEST.json.

## Governance

No C3/C4 source, tests expectation, legacy, ADR, Review Notes, governance change; no Batch; no PoC/SQLite; no implementation authorization. ADR DRAFT / NOT ACCEPTED; NOT GRANTED; B-1/B-2 BLOCKING; C2-F NOT APPROVED; PoC-1B NOT AUTHORIZED; SQLite runtime SPECIFICATION_REVIEW_ONLY.
