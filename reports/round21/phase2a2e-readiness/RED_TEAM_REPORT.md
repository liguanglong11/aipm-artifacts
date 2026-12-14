# RED_TEAM_REPORT — Round 21 Phase 2A.2E

1. R10: evidence_ref alone would previously be enough; now full ref structure + immutable commit + path + SHA + subject + validation id + result is required. Empty/forged/mismatched refs blocked.
2. R11: NA could previously pass with a reason; now all seven validations are REQUIRED for every site, so NA is blocked; missing assessment/evidence also blocked. NA cannot replace FAILED/PLANNED.
3. R12 count: initial harness counted 18 while claiming 17; fixed to 17 and verified report/JSON/RedTeam/Manifest all state 17 checks. Adversarial 16/16 pass.
4. Current states unchanged: 70 NOT_READY/BLOCKED/NOT_STARTED/NOT GRANTED; fully_verified_sites=0.
5. No C3/C4 source, legacy, ADR, Review Notes or governance change; no Batch/PoC/SQLite.
