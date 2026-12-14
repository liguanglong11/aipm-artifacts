# Round 21 Phase 2A.2F — Evidence Resolver Generalization & Semantic Evidence Verification

**Status: EVIDENCE_RESOLVER_CLOSURE_PASS** (design + resolver harness + tests only; no C3/C4 source change, no Batch, no legacy deletion, no implementation authorization)
**Input baseline**: Phase 2A.2E commit 6371e2d68625cce6a90fdbca2b4970f458e18b09 (files reused from that commit; hashes matched 2A.2E)
**Evidence fixture commit**: bc97d2e95c59be3e0ffc5bcaae4c651980fc56f3 (9 files under reports/round21/phase2a2f-readiness/evidence/)
**Version**: v1.0 — 2026-12-14 18:27 +0800

## R13 — General immutable Git evidence resolver

`GATE_HARNESS.py` now resolves evidence with git object database commands in a real clone (`/tmp/aipm-evidence-repo`); no FIX dict, no worktree content substitute:
- validates 40-hex commit via `git rev-parse --verify <commit>^{commit}`;
- rejects absolute path, backslash, colon, empty/`.`/`..` path components; requires repository-relative path;
- checks `git cat-file -t <commit>:<path>` == `blob` (rejects missing path, tree/dir);
- reads bytes with `git cat-file -p <commit>:<path>`; SHA-256 computed over those blob bytes;
- the worktree file may be mutated with resolver result unchanged (tested).

R13 tests 10/10 PASS: real resolve; same path `reports/ADR_B2_PES_V3_DRAFT.md` at commits 3642d68… and ba0dea3… returns different bytes; nonexistent commit; wrong path; directory; traversal; absolute path; worktree mutation isolation; malformed commit; wrong SHA.
**Git object availability**: verified — cloned the artifacts repository, both historic ADR blobs and all evidence fixtures are present as real Git objects; no dependency gap.

## R14 — Semantic evidence content verification

Artifact integrity, semantic evidence and binding are separate checks:
- **Artifact**: commit/path resolvable, blob SHA-256 matches.
- **Semantic**: JSON content protocol `EVIDENCE-v1`: source_id, validation_id, validation_result, scope, basis, records[], execution_record_id; every record must have result PASSED, matching source_id, and (for normal validation) validation_id; any FAILED record rejects an aggregate PASSED.
- **Binding**: external `evidence_subject_source_id`/`evidence_validation_id` must equal file-internal source_id/validation_id and SHA must match resolved blob.

The external `evidence_result` string is NOT a proof; verifier reads the internal validation_result + records. Real immutable PASSED evidence: `evidence/S900_static_mapping_PASSED.json`; real immutable FAILED: `evidence/S900_static_mapping_FAILED.json` (both at commit bc97d2e…). R14 tests 12/12 PASS: missing validation_result/scope, plain doc, wrong source_id/validation_id, mixed PASSED+FAILED records, other-site records only, external/internal mismatch all rejected; real PASSED accepted, real FAILED rejected.

## R15 — Independent acceptance evidence

Acceptance record uses same R13/R14 checks with validation_id `independent_acceptance`; external covered_validations must be all seven; internal records must cover all seven validation_ids and all PASSED; bound to current source_id. R15 tests 5/5 PASS including external coverage missing one, internal records missing one, wrong source, internal FAILED.
Positive gate path test T28 uses 7 real evidence files + acceptance + human GRANTED ⇒ READY/ALLOWED (synthetic S900 fixture only); T29 any PLANNED ⇒ BLOCKED; T30 human NOT GRANTED ⇒ BLOCKED.

## Current state (unchanged)

70/70: site_readiness NOT_READY; legacy_deletion_gate BLOCKED; independent_acceptance_status NOT_STARTED; human_authorization_status NOT GRANTED. All 490 validation slots PLANNED. fully_verified_sites=0; sites_with_at_least_one_verified_field=12. Test fixture S900 is not part of the 70 sites and does not change them.

## Counts (R12 preserved)

17 mechanical checks (MECHANICAL_VALIDATION.json check_count=17, len(checks)=17; Red Team report states 17; manifest check_count=17; a check verifies the count claim). 30 adversarial tests, all PASS. R11 policy preserved: all seven validations REQUIRED, NA always rejected.

## Files

EVIDENCE_RESOLVER_CLOSURE_REPORT.md; UPDATED_EVIDENCE_REFERENCE_SPEC.md; UPDATED_SEMANTIC_EVIDENCE_SPEC.md; UPDATED_TEST_GATE_MATRIX.json; MECHANICAL_VALIDATION.json; GATE_LOGIC_TEST_RESULTS.json; GATE_HARNESS.py; TEST_AND_ADVERSARIAL_REPORT.md; RED_TEAM_REPORT.md; MANIFEST.json; evidence/ (9 fixtures, commit bc97d2e…).

## Governance

ADR DRAFT / NOT ACCEPTED; Implementation NOT GRANTED; B-1/B-2 BLOCKING; C2-F NOT APPROVED; PoC-1B NOT AUTHORIZED; SQLite runtime SPECIFICATION_REVIEW_ONLY; Phase 3 NOT AUTHORIZED; Batch A–E NOT AUTHORIZED. No source, legacy, ADR, Review Notes or governance change; no PoC/SQLite.
