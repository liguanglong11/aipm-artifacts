# UPDATED_CANONICAL_FINDING_SPEC — Round 21 Phase 2A.2B

## A. Field-level value_state
Allowed values for expected/actual evidence values: PRESENT, NA, MISSING, INSUFFICIENT. **PARSE_ERROR is NOT a field-level value_state.**
- PRESENT: value exists; value may be "" (empty string is a valid present value, not null).
- NA: field not applicable (must record reason).
- MISSING: source value required but absent.
- INSUFFICIENT: evidence exists but insufficient to compare.
- null is used only when state != PRESENT.

## B. Document-level parse_errors (exit 2 diagnostics)
- Parse errors are NOT canonical findings and MUST NOT be counted in findings_count/differences.
- Unified target: JSON envelope includes `parse_errors: [{rule_id:"PARSE_ERROR", message, source_token, section}]`, `findings: []`, `findings_count: 0`, exit_code 2; human output renders the same parse_errors set (e.g. `PARSE_ERROR: ...` lines); JSON/human diagnostic sets must match exactly.
- Current reality: exit-2 path prints plain text only and emits no JSON — design target only, not implemented. Must be implemented/tested in migration (not by counting as findings).
- Tests must distinguish field-level value_state tests from document-level parse-error tests; no double counting. Test examples: malformed OPT token → parse error exit 2 findings empty; field expected missing → finding with expected.state=MISSING (counts as one finding).

## C. Identity
- stable identity payload: rule, section, role, operation, field, expected (state+value), actual (state+value), condition_expression, inheritance_origin, source_token.
- Excluded: explanation, severity, category, comparison_result, source_evidence pointer list.
- source_evidence and identity: semantic provenance fields ARE in identity; pointer evidence (ir_index, logical_row) is audit-only. Different section/role/operation/field/source_token/condition/inheritance_origin → never merge. Identity same but pointer evidence differs → one logical finding, source_evidence = sorted union; not emitted twice.
- Full SHA-256 identity, 16-hex display, deterministic prefix-collision extension algorithm (as in 2A.2 spec); NFC canonical JSON sort_keys; arrays order semantic (do not sort); no NaN.

## D. Example (finding)
{"full_identity":"<64 hex>","difference_id":"<16 hex>","rule":"IR/duplicate","section":"§51.2","role":"authoritative","operation":"recovery_complete","field":"approval_id","expected":{"state":"PRESENT","value":"CONDITIONAL"},"actual":{"state":"PRESENT","value":"CONDITIONAL"},"condition_expression":"OPT(approval_id)","inheritance_origin":null,"source_token":"approval_id","source_evidence":[{"ir_index":123,"source_section":"§51.2","source_role":"authoritative","logical_row":5,"source_token":"approval_id"}],"comparison_result":"MISMATCH","explanation":"..."}

## E. Parse error example (not a finding)
{"exit_code":2,"findings":[],"findings_count":0,"parse_errors":[{"rule_id":"PARSE_ERROR","message":"duplicate conditional field: approval_id","source_token":"OPT(approval_id)+PAIR(approval_id,evidence_hash)","section":"§51.2"}]}

## F. Implementation status
value_state, source_evidence, parse_errors JSON envelope are NOT implemented yet (design only).
