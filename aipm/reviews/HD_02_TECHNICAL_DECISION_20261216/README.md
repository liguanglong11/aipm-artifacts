# HD-02 Original Database Preservation — Technical Decision Research

Date: 2026-12-16 (Asia/Shanghai)

**RESEARCH CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**
**A1.2: NOT READY / NOT AUTHORIZED**

- Local research commit: `357a180935c8b033e39dda7162a4541026961db0`
- Parent review head: `5fed71d7e2a1a088ad86172e7a39c8186069390f`
- v0.3.1 candidate hash: `323c320a28fc9becbc435844094a28ce89aa66290567326946079e1808754f62`
- Authoritative source review: ADR-059 official v0.2.1, WAL_BACKUP_SPEC 1.0.0, ISOLATION 1.0.2, ADR-064 D16, A1 Plan 0.4.5.

## Recommendation

Technically recommended direction: **Candidate A — a verified pre-restore
SQLite snapshot anchor created and validated before any destructive replace,
managed by a durable restore state machine.** This is research for Human
decision, not an accepted decision.

Candidate B — quiescent exact-inode anchor via same-filesystem link/rename —
is a secondary forensic alternative. A raw copy of the main DB while WAL may
exist is not SQLite-consistent and is not a candidate.

HD-02 requirement is confirmed: pre-restore original DB must be preserved
and must not be permanently lost, even after post-replacement validation
failure, crash or interruption. No specific preservation/rollback/staging/
recovery mechanism has been selected. HD-02-M1..M6 remain Human decisions;
HD-03 (restore locks) and HD-04 (reporting schema) remain OPEN.

The report contains: technical decision report, candidate comparison,
state-machine diagrams, crash-point/failure-mode matrix, HD-02-M1..M6
decision table, WAL_BACKUP_SPEC clause-by-clause impact, source references,
source manifest and evidence index. External sources include SQLite's
official Backup API/WAL/VACUUM/PRAGMA/atomic-commit documentation, Python
os/sqlite3 docs, Linux man pages, and macOS fsync/fcntl manuals.
