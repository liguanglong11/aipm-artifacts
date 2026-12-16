# HD-02 — Technical Source References

> **RESEARCH CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

**R2 focused correction:** adds the official WAL lifetime and
`wal_checkpoint` citations needed for sidecar retirement, and labels the
composite-fingerprint/bootstrap rules as engineering conclusions. See
`HD_02_R2_CORRECTION_SUMMARY_20261216.md`.

All external pages were accessed on 2026-12-16. They are externally
authored documentation, not AIPM governance decisions.

## 1. External technical sources

| ID | Source | Page date / version | Exact statement used | Used for |
| --- | --- | --- | --- | --- |
| S1 | [SQLite Backup API](https://www.sqlite.org/backup.html) | last updated 2025-11-13 | “The effect of completing the backup call sequence is to make the destination a bit-wise identical copy of the source database as it was when the copying commenced. (The destination becomes a ‘snapshot.’)” Also: the API copies one DB into another and copes with concurrent users. | Candidate A snapshot semantics; does not claim raw file identity. |
| S2 | [Write-Ahead Logging](https://www.sqlite.org/wal.html) | last updated 2026-08-25 | “The WAL file is part of the persistent state of the database and should be kept with the database if the database is copied or moved.” If separated, committed transactions may be lost or database corrupted; only safe removal is open + close. The WAL file exists while any connection has the DB open; it is “usually” deleted at last close but “might be retained on disk” after an unclean exit or `SQLITE_FCNTL_PERSIST_WAL`. The wal-index (`-shm` backing file) “is never synced” and is deleted when the last connection disconnects. WAL does not work over a network filesystem. | WAL/SHM scope; main-DB-only raw copy unsafe; last-close deletion is not guaranteed; actual sidecar verification and drain precondition. |
| S3 | [SQLite VACUUM — INTO clause](https://www2.sqlite.org/lang_vacuum.html) (canonical: [sqlite.org](https://www.sqlite.org/lang_vacuum.html); main host returned transient TLS reset, mirror fetched) | last updated 2025-07-12 | With INTO the original is unchanged and a new database is created with the same logical content, fully vacuumed; output may be incomplete/corrupt if interrupted; output file must not exist/be empty; with synchronous NORMAL/FULL SQLite syncs the output. | Alternative logical snapshot; why VACUUM INTO is not byte-exact/forensic. |
| S4 | [Atomic Commit In SQLite](https://www.sqlite.org/atomiccommit.html) | last updated 2026-04-21 | Explains SQLite's transactional atomic-commit model and its assumptions; with multiple hard links the journal is sought using the name used to open the DB. It also says SQLite opens and syncs the directory containing the rollback journal. | DB-transaction atomicity ≠ multi-file app atomicity; hard-link/journal-name hazard; directory-sync practice. |
| S5 | [SQLite PRAGMA Statements — integrity_check](https://www.sqlite.org/pragma.html#pragma_integrity_check) and [foreign_key_check](https://www.sqlite.org/pragma.html#pragma_foreign_key_check) | last updated 2026-12-04 | `integrity_check` returns the single value `ok` when no errors are found. It “does not find FOREIGN KEY errors”; use `PRAGMA foreign_key_check` for violations. | Verification requirements for preserved original and restored DB. |
| S6 | [Python os — os.replace](https://docs.python.org/3/library/os.html#os.replace) | Python 3.15.3 docs, accessed 2026-12-16 | “If dst exists and is a file, it will be replaced silently if the user has permission. The operation may fail if src and dst are on different filesystems. If successful, the renaming will be an atomic operation (this is a POSIX requirement).” | Atomic name replacement only; not preservation and not multi-file atomicity. |
| S7 | [Python os — os.fsync](https://docs.python.org/3/library/os.html#os.fsync) | Python 3.15.3 docs, accessed 2026-12-16 | “Force write of file with filedescriptor fd to disk. On Unix, this calls the native fsync() function; on Windows, the MS _commit() function.” Flush buffered object first. | Durability primitive and platform-stub caveat. |
| S8 | [Linux man-pages fsync(2)](https://man7.org/linux/man-pages/man2/fsync.2.html) | Linux man-pages 6.20, page dated 2026-02-08 | “Calling fsync() does not necessarily ensure that the entry in the directory containing the file has also reached disk. For that an explicit fsync() on a file descriptor for the directory is also needed.” | Directory-entry durability requirement; why file-only fsync is insufficient. |
| S9 | [Linux man-pages rename(2)](https://man7.org/linux/man-pages/man2/rename.2.html) | Linux man-pages 6.20, page dated 2026-02-08 | If newpath exists it is atomically replaced; there may be a window where both names exist. `EXDEV` for different mounted filesystems. Linux `RENAME_EXCHANGE` exists (filesystem support required). | Atomic replace constraints; same-filesystem and platform caveats. |
| S10 | [Linux man-pages link(2)](https://man7.org/linux/man-pages/man2/link.2.html) | Linux man-pages 6.20, page dated 2026-02-11 | A hard link creates another name for the same file; if newpath exists it is not overwritten; `EXDEV` across filesystems; filesystems may not support hard links. | Candidate B hard-link feasibility and compatibility limits. |
| S11 | macOS `FSYNC(2)` manual | local `man 2 fsync`, retrieved 2026-12-16 | `fsync()` flushes host data but “the drive itself may not physically write the data to the platters for quite some time”; for tighter guarantees macOS provides `F_FULLFSYNC` via `fcntl`. | macOS durability caveat. |
| S12 | macOS `FCNTL(2)` manual — `F_FULLFSYNC` | local `man 2 fcntl`, retrieved 2026-12-16 | `F_FULLFSYNC` “does the same thing as fsync(2) then asks the drive to flush all buffered data to the permanent storage device”; currently implemented on HFS and APFS. | Platform durability primitive decision. |
| S13 | [Python sqlite3 — Connection.backup](https://docs.python.org/3/library/sqlite3.html#sqlite3.Connection.backup) | Python 3.15.3 docs, accessed 2026-12-16 | “Create a backup of an SQLite database. Works even if the database is being accessed by other clients or concurrently by the same connection.” | Implementation-level feasibility of the SQLite snapshot path. |
| S14 | [SQLite PRAGMA Statements — wal_checkpoint](https://www.sqlite.org/pragma.html#pragma_wal_checkpoint) | last updated 2026-12-04 | `TRUNCATE`: “the WAL file is truncated to zero bytes upon successful completion.” The pragma returns three integers: first is 1 if a FULL/RESTART/TRUNCATE checkpoint was blocked (else 0); second is pages written to WAL; third is pages successfully moved into the DB. | Complete original checkpoint precondition, `(busy, log, checkpointed)` result, checkpoint changing the main file. |

Local runtime context recorded for this research: Python `3.12.16`, SQLite
`3.55.0` in the repository virtual environment; system Python `3.9.6`,
system SQLite `3.54.0`. The online SQLite pages may describe newer releases;
their documented primitives used here (Backup API, WAL, PRAGMA) predate these
runtimes. This is a version-context note, not a runtime validation of AIPM.

## 2. Direct documentation vs engineering conclusions

| Claim | Basis | Class |
| --- | --- | --- |
| An online SQLite backup is a consistent, bitwise source snapshot at the copying point. | S1 | **Directly documented**. |
| WAL is part of persistent state; losing/separating it after a copy can lose committed transactions or corrupt the DB. | S2 | **Directly documented**. |
| Last-connection WAL deletion is usual but not guaranteed; unclean exit or PERSIST_WAL may retain it, and `-shm` has no durable content. | S2 | **Directly documented**. |
| `wal_checkpoint(TRUNCATE)` success truncates WAL to zero; blocked result is reported in the first returned column. | S14 | **Directly documented**. |
| `os.replace` yields an atomic single-name operation when same-filesystem; not a multi-file transaction. | S6, S9 | **Directly documented**. |
| File `fsync` alone does not ensure the directory entry is durable; directory fsync is needed. | S8 | **Directly documented** (Linux man page; adopted conservatively for the design). |
| macOS `fsync` can stop before media persistence; F_FULLFSYNC is the documented stronger primitive for supported filesystems. | S11, S12 | **Directly documented**. |
| `integrity_check` and `foreign_key_check` check different things; both are required. | S5 | **Directly documented**. |
| A successful SQLite Backup API copy is a valid primary **logical** recovery anchor for this use case. | S1 + S2 + S5 + the AIPM check list | **Engineering conclusion**. |
| A raw copy of the main DB while WAL exists is not a complete original-state preservation. | S2 | **Directly documented** (the consequence follows directly). |
| An old WAL left at the canonical name after installing a new DB would be in that DB's persistent-state view; a design must retire it before install and treat unexpected sidecars as unresolved. | S2 → engineering implication | **Engineering conclusion** from WAL's persistent-state semantics; cautious fail-closed design choice. |
| Main-DB SHA-256 alone cannot identify the committed state while WAL may exist; a composite main+sidecar fingerprint is required for classification. | S2, S14 | **Engineering conclusion** from the documented state composition. |
| Positive bootstrap/initialized clean record is required to distinguish never-started from lost/corrupt evidence. | HD-02 requirement + state-integrity reasoning | **Engineering design conclusion**, not an external documentation claim. |
| Candidate A is preferable to Candidate B as the portable primary design. | S1/S2/S6/S8/S9/S10 + architecture compatibility | **Engineering recommendation**, not a fact asserted by the docs. |
| The proposed restore state machine and block-on-ambiguity startup behavior are correct. | Multi-file atomicity reasoning from S4/S6/S8/S9 | **Engineering design conclusion**; not in SQLite docs or accepted AIPM spec. |
| The last preserved original must never be auto-deleted, and rollback needs Human authorization. | HD-02 requirement + AIPM governance context | **Engineering / governance recommendation**, not a SQLite documentation claim. |

## 3. AIPM internal sources used as requirements, not external facts

- `docs/adr/ADR-M2-059.md` v0.2.1 official (Candidate / NOT ACCEPTED).
- `docs/reviews/ADR_M2_059_v0_3_1_REVIEW_CANDIDATE_20261216.md` v0.3.1
  review candidate.
- `docs/WAL_BACKUP_SPEC.md` v1.0.0.
- `docs/ISOLATION_AND_LOCK_SPEC.md` v1.0.2 and reviewed 1.0.3 candidate.
- `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` v0.4.5.
- ADR-064 D16 policy source.
- ADR-065 v0.3.0 accepted design candidate.

No unlanded candidate is cited here as an effective specification. Their
exact hashes are in `HD_02_RESEARCH_SOURCE_MANIFEST_20261216.md`.
