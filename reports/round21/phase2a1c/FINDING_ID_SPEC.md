# FINDING_ID_SPEC — Round 21 Phase 2A.1C (proposal, not implemented)

## Payload / canonicalization
- Stable identity fields: rule, section, role, operation, field, expected, actual, condition_expression, inheritance_origin, source_token.
- Excluded display-only: explanation, severity, category, comparison_result, source_evidence pointer.
- Serialization: JSON with sort_keys=True, ensure_ascii=False, separators=(',',':'), Unicode strings NFC before compare; None encoded as JSON null; missing vs NA via value_state (pending) — never conflate None with '' (empty string is a value).
- Arrays: order significant where the IR preserves order (condition token list); else sort before hash only if IR semantics declares unordered (currently tokens order preserved → do not sort).
- Future: add `value_state` to payload so NA/MISSING/PARSE_ERROR/INSUFFICIENT differ.
- Internal identity: full SHA-256 hex over canonical payload. Display short id: first 16 hex; if two different payloads share short id, extend all members of collision set to 32 hex (deterministic), record collision set in report; never merge findings. Currently code uses only [:16] and has no collision detection.

## Tests
1. same finding two runs → same id.
2. change traversal order of source dict/records → same id (sorted canonical).
3. change explanation only → same id.
4. change expected/actual → id changes.
5. synthetic collision on 16-hex prefix (two payloads) → deterministic extension to 32 hex for both.
6. two distinct findings with same display text but different provenance/field → different payload/id, not merged.

## Status
Design proposal only; C4 remains mk_finding with sha256(json sort_keys)[:16], no collision handling; value_state/source_evidence unimplemented.
