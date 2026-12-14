# UPDATED_EVIDENCE_REFERENCE_SPEC — Round 21 Phase 2A.2E

## Required record structure for every PASSED validation
{"evidence_ref": str (non-empty), "evidence_commit": 40 lowercase hex, "evidence_path": str (repo-relative), "evidence_sha256": 64 lowercase hex, "evidence_subject_source_id": "Sxxx", "evidence_validation_id": one of the seven validation ids, "evidence_result": "PASSED"|"FAILED"}

## Verification algorithm (mechanical)
1. All seven fields present and non-empty; commit full 40-hex (immutable commit, not branch/tag); sha256 64-hex.
2. Resolve (commit,path) to bytes from that immutable commit; file must exist.
3. sha256(bytes) == evidence_sha256.
4. evidence_subject_source_id == current source_id.
5. evidence_validation_id == current validation id.
6. evidence_result == PASSED.
If any check fails → validation cannot be PASSED; site remains BLOCKED. `evidence_ref` being non-empty alone is explicitly insufficient.

## Independent acceptance record
Same structure with evidence_validation_id = "independent_acceptance" and covered_validations == all seven. PASSED requires all seven validation records PASSED and this record verified.

## Current status
No PASSED records; every validation record has null evidence fields and PLANNED status. Evidence fixture for tests: 2A.2D commit 8be98cd…, path reports/round21/phase2a2d-readiness/EVIDENCE_GATE_CLOSURE_REPORT.md, sha256 64454ab62727bfc4180f3134b1b5284194b3d6e9a844f1d4a5b13cf8d9a04413.
