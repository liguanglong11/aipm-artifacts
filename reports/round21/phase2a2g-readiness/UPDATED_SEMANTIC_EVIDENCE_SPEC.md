# UPDATED_SEMANTIC_EVIDENCE_SPEC — Round 21 Phase 2A.2G

## Strict record-level binding (R16)
For normal validation evidence, EVERY record in records[] must satisfy:
- object; record_id non-empty string; evidence non-empty string;
- source_id == current source_id; validation_id == current validation_id; result == PASSED.
Any single record that fails rejects the entire evidence file (no "at least one matching record" acceptance).

For independent_acceptance:
- every record: object; record_id and evidence non-empty; source_id == current source_id; result == PASSED; validation_id is one of the seven;
- validation_id multiset must be exactly the seven-item set (length 7, set equal; no missing/duplicate/extra);
- no records from other source_ids allowed.

## External/internal consistency (R17)
- external evidence_result must equal the internal document validation_result (both directions checked); mismatch rejected.
- evidence_ref must equal evidence_commit + ":" + evidence_path exactly (canonical ref for this immutable commit/path). Symbolic names, aliases, or a ref pointing at another file are rejected by artifact_verify.
- Evidence semantic content protocol unchanged (EVIDENCE-v1: protocol_version, source_id, validation_id, validation_result, scope, basis, records[], execution_record_id). External evidence_result remains only a consistency field; PASSED is determined by internal content and artifact resolution.

## Effected function semantics
artifact_verify(e, sid, vid): required VKEYS fields; git blob resolve at commit; sha256 match; external subject/validation binding; canonical evidence_ref match.
semantic_ok(data, sid, vid, acceptance): strict record checks above.
evidence_verify(e, sid, vid, acceptance): artifact_verify AND external/internal result equality AND semantic_ok.
