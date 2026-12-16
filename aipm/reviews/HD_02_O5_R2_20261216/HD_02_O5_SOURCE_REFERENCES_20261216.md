# HD-02-O5 — Source References

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

**R2 minimal clarification:** adds O5-S10, the official checkpoint API contract;
clarifies that a checkpoint call is not proof of completion or lifecycle
stability, and labels the HD-03 exclusive-reseal property and the generation
semantics as engineering/governance proposals.

All external pages below were accessed 2026-12-16. They are external
technical documentation, not AIPM governance decisions. Prior HD-02 source
references (`HD_02_RESEARCH_SOURCE_REFERENCES_20261216.md`) remain applicable
for backup API, WAL persistence, fsync/directory durability, `os.replace`,
and macOS F_FULLFSYNC.

## 1. External sources used for O5

| ID | Source / page date | Exact statement used | Used for |
| --- | --- | --- | --- |
| O5-S1 | [Write-Ahead Logging](https://www.sqlite.org/wal.html), last updated 2026-08-25 | “The WAL file is part of the persistent state of the database and should be kept with the database if the database is copied or moved.” WAL is usually deleted on last clean close but can remain after an unclean exit; a checkpoint transfers WAL content into the main DB. | WAL bytes are state; ordinary checkpoints change main/WAL representation. |
| O5-S2 | [SQLite Database File Format §1.3.6 File change counter](https://www.sqlite.org/fileformat2.html#file_change_counter), page last updated 2025-12-25 | “The file change counter is a 4-byte big-endian integer at offset 24 that is incremented whenever the database file is unlocked after having been modified. … In WAL mode, changes to the database are detected using the wal-index and so the change counter is not needed. Hence, the change counter might not be incremented on each transaction in WAL mode.” | Rejecting file change counter as a per-commit durable generation. |
| O5-S3 | [WAL-Index Format — wal-index header](https://www.sqlite.org/walformat.html), last updated 2025-05-10 | `iChange` is an “Unsigned integer counter, incremented with each transaction.” “The shm file does not contain any database content and is not required to recover the database following a crash.” “the shm file is never fsync()-ed to disk.” | `iChange` is a runtime index, not a durable O5 baseline anchor. |
| O5-S4 | [PRAGMA Statements — data_version](https://www.sqlite.org/pragma.html#pragma_data_version), last updated 2026-12-04 | “The integer values returned by two invocations of ‘PRAGMA data_version’ from the same connection will be different if changes were committed to the database by any other connection in the interim. … unchanged for commits made on the same database connection. … a local property of each database connection … It is only meaningful to compare the ‘PRAGMA data_version’ values returned by the same database connection at two different points in time.” | Rejecting `data_version` as a persistent cross-restart generation. |
| O5-S5 | [PRAGMA Statements — schema_version](https://www.sqlite.org/pragma.html#pragma_schema_version), last updated 2026-12-04 | “SQLite automatically increments the schema-version whenever the schema changes.” | Rejecting `schema_version` as an ordinary-write generation. |
| O5-S6 | [PRAGMA Statements — wal_checkpoint](https://www.sqlite.org/pragma.html#pragma_wal_checkpoint), last updated 2026-12-04 | The `wal_checkpoint` pragma returns `(busy, log, checkpointed)`; TRUNCATE truncates the WAL to zero bytes on successful completion; the first column reports blocked checkpoints. | Checkpoint completion/proof and why checkpoint can change byte fingerprint without a logical commit. |
| O5-S7 | [Write-Ahead Logging — limitations](https://www.sqlite.org/wal.html), last updated 2026-08-25 | “Transactions that involve changes against multiple ATTACHed databases are atomic for each individual database, but are not atomic across all databases as a set.” WAL does not work over a network filesystem. | Rejecting a per-commit atomic state update in a separately attached SQLite state DB. |
| O5-S8 | [Atomic Commit In SQLite](https://www.sqlite.org/atomiccommit.html), last updated 2026-04-21 | SQLite describes its atomic-commit/crash-recovery model and its assumptions (OS/file locking, sync). | SQLite DB transaction atomicity is not an external multi-file transaction guarantee. |
| O5-S9 | [Python os — os.replace](https://docs.python.org/3/library/os.html#os.replace) | rename is atomic on POSIX for one file name; this says nothing about atomically committing a SQLite transaction plus a separate file. | External record writes are single-file atomics only. |
| O5-S10 | [sqlite3_wal_checkpoint_v2 — Checkpoint a database](https://www.sqlite.org/c3ref/wal_checkpoint_v2.html) (accessed 2026-12-16; page date not captured) | PASSIVE may leave a checkpoint unfinished if readers/writers; FULL/RESTART/TRUNCATE block for readers/writers and can return `SQLITE_BUSY`; `pnLog`/`pnCkpt` report total WAL frames/checkpointed frames (or -1 on error/not WAL); TRUNCATE truncates the log on successful completion; checkpointing does not hold off new readers in FULL/RESTART modes. | A checkpoint call or success status alone is not proof of a full sidecar lifecycle, no concurrent access, or a durable state record. |

## 2. Documented vs engineering conclusions

**Directly documented** (quotes above):

- WAL state is part of the database state; checkpoints move it into the main
  DB and change files; WAL/SHM may persist or be transient.
- File change counter is updated on unlock-after-modification and might not
  increment on each WAL transaction.
- `PRAGMA data_version` is connection-local and only meaningful within the
  same connection; it is not a persistent restart baseline.
- `schema_version` increments when schema changes, not for every ordinary DML.
- wal-index `iChange` increments per transaction but the SHM is not durable
  database content and is not fsync'ed.
- Multi-database changes in WAL are not atomic across the set.
- Checkpoint modes can block or leave a checkpoint incomplete because of
  concurrent readers/writers; its return counts and actual file state matter.
- A normal last-connection close may checkpoint/delete WAL/SHM, but an unclean
  exit or read-only last client may leave them; SHM is not crash-recovery
  content and is never fsync'ed.
- `os.replace` gives atomic name replacement for one file, not a multi-file
  transaction.

**Engineering conclusions** in the O5 report:

- A static whole-state fingerprint becomes stale after legitimate writes;
  advancement must be anchored at a quiescent, controlled boundary.
- The clean-shutdown reseal model (Option B) preserves the accepted M3
  fail-closed rule if `NORMAL_SESSION_ACTIVE` is durably recorded before any
  normal DB open and if crash leaves that state blocking.
- The clean-shutdown reseal requires a continuously held HD-03 application-
  layer exclusion from before final state observation through durable
  verification; closing app connections alone is not process-wide exclusivity.
  This is a required safety property and a pending HD-03 dependency, not a
  chosen lock design.
- `baseline_generation` is an ordinal within a database lineage, not content
  proof, a record sequence, or a restore identity; monotonicity alone does not
  authorize startup.
- Option A (per-commit external reseal) is safe only with an enforced
  transaction boundary and is operationally impractical.
- Option C (transactional generation) is atomic with SQLite commits only if
  the generation update is inside the same SQLite transaction; it does not
  by itself prove a content fingerprint and requires new Human definition.
- No alternative was found that both keeps the accepted current definition
  of the composite content fingerprint and avoids a full verification pass at
  each normal startup boundary.
