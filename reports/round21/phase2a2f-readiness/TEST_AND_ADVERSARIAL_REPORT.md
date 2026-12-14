# TEST_AND_ADVERSARIAL_REPORT — Round 21 Phase 2A.2F

All 30 tests executed locally against real Git objects; all PASS.

## R13 resolver tests (10/10)
T1 real immutable evidence resolve/SHA; T2 same ADR path at commits 3642d68… and ba0dea3… differs; T3 nonexistent commit; T4 wrong path; T5 directory; T6 traversal; T7 absolute path; T8 worktree mutation does not change object bytes; T9 malformed commit; T10 wrong SHA.

## R14 semantic tests (12/12)
T11 real PASSED accepted; T12 real FAILED rejected; T13 external source mismatch; T14 external validation mismatch; T15 external PASSED/internal FAILED; T16 missing validation_result; T17 missing scope; T18 plain document; T19 wrong internal source; T20 wrong internal validation; T21 mixed FAILED record; T22 other-site records only.

## R15 acceptance tests (5/5)
T23 real acceptance valid; T24 external covered_validations missing one; T25 internal records missing one; T26 acceptance other source; T27 acceptance internal FAILED.

## Gate tests (3/3)
T28 full seven real evidence + acceptance + human GRANTED → READY/ALLOWED (S900 synthetic only); T29 any PLANNED → BLOCKED; T30 human NOT GRANTED → BLOCKED.

## Mechanical validation
17 checks, errors = []; includes state 70 NOT_READY/BLOCKED/NOT_STARTED/NOT_GRANTED and count consistency (17).
