# Round 21 Phase 2A.2G — Strict Per-Record Semantic Binding Closure

**Status: SEMANTIC_BINDING_CLOSURE_PASS** (design + GATE_HARNESS fix + tests; no C3/C4 source change, no Batch, no legacy deletion, no implementation authorization)
**Input baseline**: Phase 2A.2F commit b1f744a26965bba860aafac51815d067ef0bc12c (files reused; hashes matched 2A.2F)
**Evidence fixture commit**: bc97d2e95c59be3e0ffc5bcaae4c651980fc56f3 (2A.2F evidence files)
**Version**: v1.0 — 2026-12-14 18:34 +0800

## R16 — Strict record-level binding (fixed)

`semantic_ok()` previously accepted a file if at least one record matched. Now for normal validation EVERY record must: be an object; have non-empty record_id and evidence; source_id == current source_id; validation_id == current validation_id; result == PASSED. Any bad record rejects the whole file.

For independent acceptance: every record source_id == current source_id; record_id/evidence non-empty; result PASSED; the list of validation_id values must be exactly the seven-ID set with no missing, duplicate or extra validation_id.

## R17 — External/internal consistency and evidence_ref

- external `evidence_result` must equal the file-internal `validation_result`; mismatch rejected (external PASSED cannot override internal FAILED, and external FAILED cannot be silently accepted for internal PASSED).
- `evidence_ref` must be the canonical `{evidence_commit}:{evidence_path}` string for this exact commit+path. Aliases, symbolic names, or refs pointing to another path are rejected by artifact_verify.
- Artifact integrity (Git object resolution + SHA-256 from 2A.2F R13) unchanged; semantic/binding now verified per record.

## Tests (42/42 PASS; 17 mechanical checks, errors=[])

Previous 30 tests (R13 10, R14 12, R15 5, gate 3) rerun and pass. New 12 negative tests:
R16-1 normal records mixed other source_id; R16-2 correct record + extra other-source record; R16-3 acceptance mixed other source; R16-4 normal records mixed other validation_id; R16-5 acceptance duplicate validation_id; R16-6 missing record_id; R16-7 missing evidence; R16-8 empty record_id; R16-9 empty evidence; R17-10 external PASSED/internal FAILED; R17-11 external FAILED/internal PASSED; R17-12 evidence_ref != commit:path.
Positive retained: real PASSED evidence accepted; real FAILED rejected; seven-validation acceptance accepted; S900 full positive reaches READY only with its synthetic fixtures and human GRANTED; all 70 real gates remain BLOCKED.

## Current state (unchanged)

70/70 NOT_READY; legacy_deletion_gate BLOCKED; independent_acceptance_status NOT_STARTED; human_authorization_status NOT GRANTED; 490 validation slots PLANNED; fully_verified_sites=0; sites_with_at_least_one_verified_field=12. Test fixture S900 is not among the 70.

## Preserved rules
R13 Git resolver unchanged; R11 all seven REQUIRED / NA rejected; R12 17-check count consistency maintained (report/JSON/RedTeam/Manifest all 17). 42 adversarial tests.

## Governance
ADR DRAFT / NOT ACCEPTED; Implementation NOT GRANTED; B-1/B-2 BLOCKING; C2-F NOT APPROVED; PoC-1B NOT AUTHORIZED; SQLite runtime SPECIFICATION_REVIEW_ONLY; Phase 3 NOT AUTHORIZED; Batch A–E NOT AUTHORIZED. No source/legacy/ADR/Review Notes change; no PoC/SQLite.


## R18/R19 — Phase identity & cross-file consistency correction (2A.2G-R1)

The internal `phase` fields of GATE_LOGIC_TEST_RESULTS.json, MECHANICAL_VALIDATION.json and UPDATED_TEST_GATE_MATRIX.json were previously carried over as "Round 21 Phase 2A.2F". They are corrected to "Round 21 Phase 2A.2G" by re-running GATE_HARNESS/RUN_TESTS (not string-only edit): 42/42 tests PASS, 17/17 mechanical checks PASS, errors=[].

Added R19 cross-file automated checks: phase marker is present in gate matrix (phase field), report, semantic evidence spec, test report, RED_TEAM_REPORT, and GATE_HARNESS marker; adversarial_count == adversarial_passed == 42; check_count == len(checks) == 17; 70 gates NOT_READY/BLOCKED/NOT_STARTED/NOT GRANTED; 490 validation slots PLANNED; fully_verified_sites=0. Manifest files/bytes/SHA-256 are verified by PHASE_CONSISTENCY_CHECK.json (generated after the manifest; the check file is then included in the manifest). Old commit 61a44ce9… is untouched; a new commit publishes these corrected files.
