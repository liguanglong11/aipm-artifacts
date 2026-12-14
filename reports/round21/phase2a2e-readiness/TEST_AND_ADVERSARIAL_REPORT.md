# TEST_AND_ADVERSARIAL_REPORT — Round 21 Phase 2A.2E

## R10 evidence-reference tests
| Test | Result |
|---|---|
| T01 valid full evidence (positive) → candidate READY/ALLOWED | PASS |
| T02 empty evidence reference → BLOCKED | PASS |
| T03 SHA mismatch → BLOCKED | PASS |
| T04 commit mismatch → BLOCKED | PASS |
| T05 subject source_id mismatch → BLOCKED | PASS |
| T06 validation_id mismatch → BLOCKED | PASS |
| T07 forged path → BLOCKED | PASS |
| T08 evidence result FAILED (content not supporting PASSED) → BLOCKED | PASS |

## R11 NA applicability tests
| Test | Result |
|---|---|
| T09 NA without reason/assessment → BLOCKED | PASS |
| T10 applicable check marked NA (fake assessment) → BLOCKED | PASS |
| T11 NA used instead of FAILED → BLOCKED | PASS |
| T12 NA missing applicability evidence → BLOCKED | PASS |

## Gate summary tests
| Test | Result |
|---|---|
| T13 Human NOT GRANTED despite all pass → BLOCKED | PASS |
| T14 batch-local pass cannot override global failure → BLOCKED | PASS |
| T15 manual independent PASSED rejected → NOT_READY | PASS |
| T16 JSON/human status identical | PASS |

16/16 PASS. These are synthetic logic tests using a real immutable evidence fixture; they are not C3/C4 implementation tests. Current 70 gates remain NOT_READY/BLOCKED/NOT_STARTED/NOT GRANTED.
