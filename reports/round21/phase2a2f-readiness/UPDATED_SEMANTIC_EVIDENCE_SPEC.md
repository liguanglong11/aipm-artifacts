# UPDATED_SEMANTIC_EVIDENCE_SPEC — Round 21 Phase 2A.2F

## Evidence document protocol (EVIDENCE-v1 JSON)

A PASSED-supporting evidence file must be JSON and contain:
- protocol_version: "EVIDENCE-v1"
- source_id: e.g. "S900"
- validation_id: one of the seven validation ids (or "independent_acceptance")
- validation_result: "PASSED" or "FAILED"
- scope: non-empty description of the validated object/check scope
- basis: non-empty statement/list of concrete evidence relied on
- records: non-empty array; each record has record_id, source_id, validation_id, result, evidence
- execution_record_id: non-empty identifier of the execution/review record

## Verification algorithm
1. Resolve artifact bytes from the immutable commit/path; verify SHA-256 and external subject/validation binding.
2. Parse JSON; require protocol_version, non-empty scope/basis/execution_record_id.
3. Require internal source_id == external subject_source_id == current source_id; internal validation_id == external validation_id == current validation_id.
4. Require internal validation_result == "PASSED".
5. Require records non-empty and EVERY record.result == "PASSED"; at least one record with current source_id and (normal) validation_id. If any record is FAILED, aggregate must not be PASSED.
6. For independent acceptance: records must cover all seven validation_ids (set equality) with source_id == current source_id; external covered_validations must also list all seven.
7. External evidence_result is only a consistency field; proof comes from internal content + artifact resolution.

## Real fixtures at commit bc97d2e95c59be3e0ffc5bcaae4c651980fc56f3
- PASSED: reports/round21/phase2a2f-readiness/evidence/S900_static_mapping_PASSED.json (sha256 ad289c461d003f03cbeda11b991a90e3d19d665c29ad108874ac80e43c909fa0)
- FAILED: reports/round21/phase2a2f-readiness/evidence/S900_static_mapping_FAILED.json (sha256 b3208a5e8386b2a5ed45c1260bf83c11cce40c6985386deee68b5f09b4ca57d2)
- Acceptance: S900_independent_acceptance_PASSED.json (sha256 1b5da4e031d92c0d3c9ba3c3e9ee9ee86ca7fe915400052bdfbcb2727c54ade9)
These are explicitly TEST FIXTURES for S900 (not one of the 70 sites) and do not change gate state.
