# RED_TEAM_REPORT — Round 21 Phase 2A.2G

- Fixed loose matching: semantic_ok now requires every record to match current source and validation (normal) / exactly the seven validation ids with no duplicate or other-source record (acceptance).
- External evidence_result now must equal internal validation_result; both mismatch directions tested.
- evidence_ref is canonical commit:path; mismatch path rejected.
- R13 Git resolver behavior unchanged; R11 all REQUIRED/NA rejected; R12 count = 17 checks.
- 42/42 tests pass; previous 30 retained and rerun; 12 new negatives pass.
- Current 70 gates remain NOT_READY/BLOCKED/NOT_STARTED/NOT GRANTED; 490 PLANNED; fully_verified_sites=0. S900 fixture isolated.
- No C3/C4 source, legacy, ADR, Review Notes or governance change.
