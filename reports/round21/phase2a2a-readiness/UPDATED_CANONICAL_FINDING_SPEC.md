# UPDATED_CANONICAL_FINDING_SPEC — Round 21 Phase 2A.2A

## Additions to Phase 2A.2 CANONICAL_FINDING_SPEC
### Parse errors
- PARSE_ERROR is NOT a canonical finding; it is a diagnostic and MUST NOT be counted in findings/differences.
- Unified shape (target, not implemented): JSON envelope `parse_errors: [{rule_id:"PARSE_ERROR", message: str, source_token: str|null, section: str|null}]`; human output renders same objects; exit code 2. Currently exit-2 path prints plain text only (no JSON) — gap.
- Boundary tests: malformed OPT token; duplicate same conditional field; missing header; every parse error → JSON envelope + human same set, findings empty, count excludes diagnostics.

### source_evidence and identity
- Identity payload: rule, section, role, operation, field, expected, actual, condition_expression, inheritance_origin, source_token (+ value_state when implemented).
- NOT in identity: explanation, severity, category, comparison_result, source_evidence pointer list, display short id, ir_index.
- source_evidence = ordered list of {ir_index, source_section, source_role, logical_row, source_token, inheritance_origin}; audit pointer only.
- Never merge if semantic provenance differs (section, role, operation, field, condition_expression, inheritance_origin, source_token).
- Identity same, pointer list differs (same logical finding seen via two aggregates): one logical finding; source_evidence = sorted union; not emitted twice (test).
- Full SHA-256 identity; 16 hex display; collision algorithm per Phase 2A.2 spec; value_state PRESENT/NA/MISSING/PARSE_ERROR/INSUFFICIENT; null only when state != PRESENT; NFC; arrays order semantic (no sorting).
- Null vs empty string: "" is a present value; null only for absent with explicit state.

### Example finding (JSON, illustrative)
{"full_identity":"<64hex>","difference_id":"<16hex>","rule":"IR/duplicate","category":"INTEGRITY","severity":"ERROR","section":"§51.2","role":"authoritative","operation":"recovery_complete","field":"approval_id","expected":{"state":"PRESENT","value":"CONDITIONAL"},"actual":{"state":"PRESENT","value":"CONDITIONAL"},"condition_expression":"OPT(approval_id)","inheritance_origin":null,"source_token":"approval_id","source_evidence":[{"ir_index":123,"source_section":"§51.2","source_role":"authoritative","logical_row":5,"source_token":"approval_id"}],"comparison_result":"MISMATCH","explanation":"..."}
