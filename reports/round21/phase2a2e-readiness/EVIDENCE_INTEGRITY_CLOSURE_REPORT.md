# Round 21 Phase 2A.2E — Evidence Reference Integrity & NA Applicability Closure

**Status: EVIDENCE_INTEGRITY_CLOSURE_PASS** (design/JSON correction only; no C3/C4 source change, no Batch, no legacy deletion, no implementation authorization)
**Input baseline**: Phase 2A.2D commit 8be98cd083fea74f5d52a4c94733d297ec5f0672 (files fetched from that commit; hashes matched 2A.2D records)
**Version**: v1.0 — 2026-12-14 18:19 +0800

## R10 — Evidence reference integrity

Each PASSED validation record must carry a machine-verifiable evidence structure (all required):
`evidence_ref`, `evidence_commit`, `evidence_path`, `evidence_sha256`, `evidence_subject_source_id`, `evidence_validation_id`, plus `evidence_result`.
Mechanical verification requires: ref non-empty; commit exactly 40 lowercase hex; path resolvable; SHA-256 of the resolved file bytes equals `evidence_sha256`; subject equals current source_id; validation id equals current validation id; result is PASSED. Empty ref, forged path, wrong commit, wrong SHA, wrong subject/validation, or content result not PASSED ⇒ BLOCKED. `evidence_ref` non-empty alone is NOT sufficient.
Current dataset: all validation records are PLANNED with all evidence fields null → no PASSED evidence exists; 70 gates remain blocked. Test fixture for positive case uses the immutable 2A.2D file: commit `8be98cd…`, path `reports/round21/phase2a2d-readiness/EVIDENCE_GATE_CLOSURE_REPORT.md`, sha256 `64454ab62727bfc4180f3134b1b5284194b3d6e9a844f1d4a5b13cf8d9a04413`.

## R11 — NOT_APPLICABLE applicability integrity

Each validation record has `applicability_status`, `applicability_reason`, `applicability_evidence_ref`, `applicability_reviewer`, `applicability_decision_id`.
Policy for this migration gate: **all seven validations are REQUIRED for every source_id** (every site has a legacy finding to map), so NOT_APPLICABLE is rejected for all seven; an NA claim cannot replace PASSED, PLANNED or FAILED. In any future policy where a check is optional, NA would additionally require an assessed status, reason, applicability evidence reference, reviewer and decision id; a mere textual reason is insufficient. Current dataset: applicability_status = NOT_ASSESSED for all 490 validation slots; no NA present.

## R12 — Count consistency

- This report claims **17 mechanical checks**; MECHANICAL_VALIDATION.json `check_count` = 17 and `len(checks)` = 17; Red Team report states 17; Manifest includes `check_count: 17`.
- Adversarial tests: **16**, all pass (see GATE_LOGIC_TEST_RESULTS.json).
- A dedicated check verifies the count claim; initial harness inconsistency (18 vs 17) was found and fixed before publication.

## Current state (unchanged from 2A.2D)

70/70: site_readiness NOT_READY; legacy_deletion_gate BLOCKED; independent_acceptance_status NOT_STARTED; human_authorization_status NOT GRANTED. fully_verified_sites=0; sites_with_at_least_one_verified_field=12. No READY/ALLOWED/DELETE_ALLOWED.

## Adversarial tests (16/16 PASS)

R10: valid full evidence positive; empty ref; SHA mismatch; commit mismatch; subject mismatch; validation-id mismatch; forged path; content result FAILED. R11: NA without reason/assessment; applicable check marked NA with fake assessment; NA instead of FAILED; NA without applicability evidence. Gate: Human NOT GRANTED; batch-local override; manual independent PASSED rejected; JSON/human consistency.

## Files

EVIDENCE_INTEGRITY_CLOSURE_REPORT.md; UPDATED_TEST_GATE_MATRIX.json; UPDATED_EVIDENCE_REFERENCE_SPEC.md; UPDATED_NA_APPLICABILITY_SPEC.md; MECHANICAL_VALIDATION.json; TEST_AND_ADVERSARIAL_REPORT.md; RED_TEAM_REPORT.md; GATE_LOGIC_TEST_RESULTS.json; GATE_HARNESS.py; MANIFEST.json.

## Governance

ADR DRAFT / NOT ACCEPTED; Implementation NOT GRANTED; B-1/B-2 BLOCKING; C2-F NOT APPROVED; PoC-1B NOT AUTHORIZED; SQLite runtime SPECIFICATION_REVIEW_ONLY; Phase 3 NOT AUTHORIZED; Batch A–E NOT AUTHORIZED. No source, legacy, ADR, Review Notes or governance change.
