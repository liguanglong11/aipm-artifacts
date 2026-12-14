# UPDATED_TEST_AND_ADVERSARIAL_MATRIX — Round 21 Phase 2A.2B

## Test categories (per-site gate, R8)
For each of 70 source_ids: (1) static source mapping; (2) dataflow source verification; (3) positive behavior; (4) negative behavior; (5) JSON output; (6) human output; (7) dedup check; (8) independent legacy-deletion acceptance. `TEST_GATE_MATRIX.json` has the 70 per-site rows (test_id GATE-Sxxx, expected_input, expected_canonical_finding, expected_source_status, actual_source_status, expected_exit_code=1, stop_condition, canonical_rule_status, status=PLANNED).

## Gate rule (must not be weakened)
- If any of the 7 source fields has status UNKNOWN or PROPOSED → site NOT implementation ready, legacy deletion BLOCKED.
- `expected_canonical_rule != UNKNOWN` is NOT sufficient for passing.
- 65/70 sites still have ≥1 UNKNOWN/PROPOSED field (VERIFIED sites: S001–S012 only) → NO sites cleared for deletion yet.
- S001 (A1b), S002 (A2), S007–S012 (C2) special gates retained.

## Test statuses
| Test | Status | Expectation |
|---|---|---|
| C3 13 adversarial matrix | EXECUTED (earlier phase) | PASS |
| 87 historical injections + baseline | EXECUTED (earlier phase) | 1×65,2×20,0×2; baseline 0 |
| G01/G04 (earlier) | EXECUTED (earlier phase) | exit 1 |
| POSITIVE_reorder_std / reorder43 | PLANNED | exit 0 |
| 70-site gate matrix (TEST_GATE_MATRIX.json) | PLANNED | all defined per site; currently 0 cleared |
| S001 T1/T2 | PLANNED | IR/duplicate 1:1 / conflict negative |
| G1 missing-row suite | PLANNED | absent key → MISSING finding not KeyError; None/0/1/2/non-int/bool |
| 70-point dataflow assertions | PLANNED | status == VERIFIED for all fields before readiness |
| Parse error boundary tests | PLANNED | exit 2; findings []; findings_count 0; JSON parse_errors == human diagnostics |
| value_state tests | PLANNED | PRESENT/NA/MISSING/INSUFFICIENT distinct; PARSE_ERROR not field state; "" != null |
| provenance identity | PLANNED | differing semantic provenance never merged; same identity pointer-different aggregated once |
| JSON/human consistency | PLANNED | same ids/count/order; parse_errors same set |
| dedup tests | PLANNED | exactly one finding per logical issue |
