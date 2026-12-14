# TEST_AND_ADVERSARIAL_REPORT — Round 21 Phase 2A.2D

## Adversarial gate tests (executed in this phase, synthetic fixtures)

| ID | Scenario | Expected | Observed | Pass |
|---|---|---|---|---|
| T1 | all 7 validations PASSED + fields ok + acceptance record + human GRANTED | READY/ALLOWED | READY/ALLOWED | PASS |
| T2 | one validation PLANNED | BLOCKED | BLOCKED | PASS |
| T3 | one validation FAILED | BLOCKED | BLOCKED | PASS |
| T4 | one validation record missing | BLOCKED | BLOCKED (after requiring all 7 keys; initial gap found/fixed) | PASS |
| T5 | validation PASSED without evidence | BLOCKED | BLOCKED | PASS |
| T6 | NOT_APPLICABLE without reason | BLOCKED | BLOCKED | PASS |
| T7 | manual independent_acceptance=PASSED while validations PLANNED | rejected, NOT_READY | NOT_STARTED/NOT_READY | PASS |
| T8 | Human NOT GRANTED with otherwise all pass | BLOCKED | BLOCKED | PASS |
| T9 | batch-local precondition pass, global gate fail | BLOCKED | BLOCKED | PASS |
| T10 | JSON vs human status rendering | identical | identical | PASS |

Result: 10/10 PASS. These are **synthetic logic tests**, not C3/C4 implementation tests; no source or legacy was changed. GATE_LOGIC_TEST_RESULTS.json records each case.

## Current gate state
All 70 gates: seven validations PLANNED, independent NOT_STARTED, readiness NOT_READY, deletion BLOCKED, human NOT GRANTED. No real acceptance executed.
