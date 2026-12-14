# CANONICAL_FINDING_SPEC — Round 21 Phase 2A.2 (design; not implemented)

## 1. Schema
difference_id (display), full_identity (internal, 64 hex), rule, category, severity, section, role, operation, field, expected, actual, condition_expression, inheritance_origin, source_token, source_evidence, comparison_result, explanation.
Value states: each expected/actual is `{state: PRESENT|NA|MISSING|PARSE_ERROR|INSUFFICIENT, value: <value or null>}`. Null value allowed only when state != PRESENT; MISSING means source absent; NA genuinely inapplicable; PARSE_ERROR parse failed (exit 2 path, finding may only report separately); INSUFFICIENT unresolved evidence. (Current schema uses bare null; value_state NOT implemented.)

## 2. Provenance
source_token = exact original token from the source cell (IR record source_token). source_evidence = ordered list of {ir_index, source_section, source_role, logical_row, source_token, inheritance_origin}; IR record positions must be stable per run. Provenance participates in identity: same human text from different section/role/op/field/token must not merge. source_evidence currently null — must be populated in migration; fields may be null if genuinely absent.

## 3. Identity algorithm (concrete)
- Identity payload fields (stable): rule, section, role, operation, field, expected, actual, condition_expression, inheritance_origin, source_token, states of expected/actual.
- Exclude display-only: explanation, severity, category, comparison_result, source_evidence pointer, difference_id.
- Canonicalization: strings → Unicode NFC; `json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(',',':'), allow_nan=False)`; encode as UTF-8; sha256 hexdigest full (64 hex) → full_identity.
- Arrays: condition token arrays keep source order (order is semantic per R20-C2); do NOT sort arrays; if any future unordered list is hashed it must be stored already sorted by its producer (explicit flag).
- Display short id: first 16 hex of full_identity.
- Collision algorithm: compute `short_to_full`; collision set = any prefix with >1 distinct full_identity. For each collision set: choose L = the smallest integer ≥17 such that all full ids in the set have distinct prefixes of length L and none collide with any other finding's prefix of length L; assign that extended prefix to every member of the set; record `id_prefix_len`. Deterministic because depends on set of all full ids only. If two different payloads hash to identical full sha256 → fatal error abort (do not merge). Same full ids with different display text → same logical finding, render once; never merge different full ids.
- Ordering: sort canonical findings by (rule, section or '', role or '', operation or '', field or '', full_identity). Deterministic; JSON array order = human order.

## 4. JSON / human rendering
Both consume the same canonical list, same length; human lines `DIFF: [difference_id] rule: explanation` in exactly array order; summary differences count == len(list).

## 5. Tests required for G3
(repeat-run stability; traversal order; explanation change; expected change; actual change; null vs MISSING; Unicode NFC equivalent; array order change; synthetic short-ID collision; extension order change; same text diff source; full-id duplicate display diff). See TEST_AND_ADVERSARIAL_MATRIX.
