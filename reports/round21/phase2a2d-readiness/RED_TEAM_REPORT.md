# RED_TEAM_REPORT — Round 21 Phase 2A.2D

1. Summary bypass: old independent_acceptance_status could be set without 7 validations; now derived strictly and compared to stored value for every gate.
2. Missing validation key: exposed by T4; fixed by requiring the exact set of seven validation records in derivation. Re-ran tests 10/10.
3. Spoofed PASSED: T7 shows manual PASSED rejected when validations PLANNED.
4. NA abuse: T6 requires reason; no NA without reason accepted.
5. Batch override: derivation has no batch-local parameter; T9 shows global failure remains BLOCKED.
6. Current results unchanged: 70/70 NOT_READY/BLOCKED/NOT_STARTED/NOT GRANTED; fully_verified_sites=0.
7. No source/legacy/ADR/governance change; no Batch; no PoC/SQLite.
