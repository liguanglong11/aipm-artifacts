# HD-02 Candidate Comparison — Original Database Preservation

> **RESEARCH CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

Two technically viable designs are compared under the same assumed interface:
the future HD-03 locks have been acquired and no database connection remains.
Neither candidate decides HD-03 or HD-04.

Source tags refer to `HD_02_RESEARCH_SOURCE_REFERENCES_20261216.md`.

**R2 common state-record rule.** Both candidates require a durable positive
initialization/clean state created before any restore can start. After that
initialization there is no “no record → normal” path: missing, corrupt, partial
or ambiguous record is UNRESOLVED and blocks. A main-DB hash alone is not a
sufficient classifier while WAL/SHM may exist; use the composite main+sides
fingerprint in the report §2.4. This applies to both candidates.

## 1. Candidates

### Candidate A — Verified pre-restore SQLite snapshot anchor

**Architecture.** Before replacing the DB, create a separate consistent
SQLite backup of the *current original* through the SQLite Backup API;
validate it, flush it to durable storage, record its hash and state. Then
checkpoint the original, close connections, verify whether old WAL/SHM
remain, retire/quarantine them from the canonical path, and only then install
the restore snapshot. The verified backup is the primary preservation
anchor. A durable operation record is written before every destructive step.

**State transitions.**
`CLEAN_NEVER_RESTORED → INTENT → RESTORE_SNAPSHOT_VALIDATED →
ORIGINAL_PRESERVED → WAL_CHECKPOINTING → WAL_CHECKPOINTED →
SIDECAR_RETIRING → SIDECARS_RETIRED → REPLACING → REPLACED_UNVALIDATED →
VALIDATED → CLEAN_AFTER_RESTORE`, with `WAL_RETIREMENT_BLOCKED`,
`ABORTED_PRE_REPLACE`, `POST_REPLACE_FAILED`, and `UNRESOLVED` branches.
`UNRESOLVED`, non-terminal and blocked states block service.
`CLEAN_NEVER_RESTORED` must be a positive durable bootstrap record, not the
absence of a file. A complete checkpoint changes the main file's SHA-256;
record the actual post-checkpoint main+sidecar fingerprint before proceeding.
A crash after checkpoint but before that record is UNRESOLVED; block.

**SQLite consistency.** The completed destination is a
SQLite-consistent snapshot as of copying commencement (S1). Opening the
source in WAL mode and using the backup API reads the WAL through SQLite,
so no raw WAL/SHM copy is required for the anchor. The anchor alone does not
retire the old sidecar names. After it is durable, a complete original
checkpoint (`PRAGMA wal_checkpoint(TRUNCATE)`, result not busy and all
frames checkpointed) and actual post-close `-wal`/`-shm` verification are
required; any stale sidecar must be quarantined/retired before the new DB is
installed. A complete checkpoint changes the main file's SHA-256 even though
the logical database is unchanged; recompute and record the post-checkpoint
composite fingerprint. The backup is validated using the accepted check set. It is a
logical database snapshot, not byte-identical to the original file.

**Filesystem assumptions.** New file can be created in the same directory
or same filesystem; file flush plus directory flush are performed; state
record can be read after a crash. `os.replace` is atomic only as a
same-filesystem name operation (S6), which does not itself make the
multi-file restore atomic. On macOS, ordinary `fsync` may stop at the
drive cache; F_FULLFSYNC is the stronger documented primitive (S11, S12).

**Recovery guarantee.** If the original-backup file was completely written,
validated, and directory-entry-flushed before replacement, the original
logical state remains recoverable after a post-replacement failure,
crash, or interruption, provided the old WAL/SHM retirement step was
completed and the new database cannot associate old sidecars. It is not
recoverable from the anchor if the anchor creation itself was not confirmed
durable; the design must block and never replace in that case. It does not
guarantee byte-exact original file identity or deleted-page forensic content
(M1 decides).

**Operational complexity.** Moderate: a full database copy plus
validation and state record; time/space approximately proportional to DB
size; no hard-link/rename assumptions; benefits from SQLite's own API.

**Failure modes / residual risks.** Disk-full or I/O failure while creating
the anchor; source DB malformed so backup cannot complete; crash during
copy before state is durable; fsync/hardware lies; operator deletes last
anchor; state marker damaged, lost, corrupt or absent after bootstrap;
incomplete WAL checkpoint or residual stale sidecar; main-hash match with
unexpected WAL/SHM; SQLite bug. A missing record is not normal. Fail closed;
original remains at the DB path if no replacement occurred. Need independent
crash tests.

**Required tests/evidence (not executed):** pre-replacement validation
rejects a bad snapshot with no DB change; anchor integrity and checks
match; checkpoint result and actual old-sidecar state; crash during
checkpoint, sidecar quarantine/removal, and every later transition;
no old `-wal`/`-shm` beside the new DB; composite fingerprint classification;
bootstrap/clean-record existence and missing/corrupt-record blocking;
restart classification old/new/unknown; no service from non-terminal states;
post-replace failure blocks service and retains original; authority prevents
unapproved rollback; clean retention/deletion; macOS/APFS F_FULLFSYNC behavior.

**Compatibility.** Uses `ResolvedDatabase` and the same `lock_path`
object (ADR-064 D05/D16), same-directory local files and parent-directory
permission checks (D13/D14/D15); no new database schema. It adds a new
startup pre-check/state machine requirement. It does not change
G0–G9 semantics, but the startup flow must run the restore-state check
before normal service opens the DB. This is an implementation boundary,
not authorised here.

### Candidate B — Quiescent exact-inode anchor

**Architecture.** After stopping all collaboration and proving a clean,
complete WAL checkpoint with empty/absent WAL, preserve the exact original
DB inode by either a same-filesystem hard link or a rename-aside to an
anchor, then install the restore snapshot. `WAL_DRAINED` also requires the
old sidecars be absent from the canonical path or quarantined; mere
checkpoint completion does not prevent stale-name association. Never open
the anchor path as a live SQLite DB; if needed, copy it to a working file
first. State record and flush ordering are still required.

**State transitions.**
`CLEAN_NEVER_RESTORED → INTENT → RESTORE_SNAPSHOT_VALIDATED → WAL_DRAINED →
INODE_ANCHORED → REPLACING → REPLACED_UNVALIDATED → VALIDATED →
`CLEAN_AFTER_RESTORE`, with `ABORTED_PRE_REPLACE`, `POST_REPLACE_FAILED`, and
`UNRESOLVED` branches. A rename-aside variant has an extra window between
renaming the original and installing the snapshot; a hard-link variant
avoids that gap but adds inode-alias hazards. `WAL_DRAINED` includes actual
sidecar retirement/proof, not just a checkpoint call.

**SQLite consistency.** Preserves exact main-DB bytes only after WAL has
been fully drained. WAL is persistent state and must not be separated
from the database (S2); a complete checkpoint/clean close is required to
make the main file the whole state. WAL-index `-shm` is not a persistent
data copy. This design does not validate WAL content by itself.

**Filesystem assumptions.** Same mounted filesystem required for rename
and hard link (S9, S10); hard links can be unsupported; rename is a
name-level atomic operation but multi-file steps are not atomic; directory
flush is required. Rename-aside has a missing-DB window; hard-link anchor
shares an inode with the original and is not a durable separate file.

**Recovery guarantee.** The exact original main-DB inode remains
recoverable after replacement and after crashes, provided the WAL
precondition was met and the anchor operation completed. It can provide
byte-level forensic evidence. It cannot be called safe if a non-empty WAL
exists, because copying only the main DB could lose committed data.

**Operational complexity.** Lower data movement, but higher edge-case
complexity: WAL drain verification, same-FS support, hard-link sharing,
journal-lookup behaviour with multiple names, and platform-specific
rename/hard-link semantics. On Windows/network filesystem or read-only
FS it is not generally applicable.

**Failure modes / residual risks.** WAL not fully drained; hard link
unsupported or link-count limits; crash between rename steps; hard-link
alias opened as a DB causes SQLite to use the wrong journal name (S4);
filesystem may not provide expected durability; external deletion of
anchor; confused inode identity after reboot. The anchor must never be
silently overwritten or opened as the active DB.

**Required tests/evidence (not executed):** successful full checkpoint to
empty WAL; refusal if WAL/connection remains; hard-link unsupported and
different-filesystem paths; crash at each rename/link step; restart old/new
classification; proof that the anchor is not opened as a normal DB and
hot-journal lookup is never broken; byte-hash and identity evidence;
permission and parent-directory security; storage/FS capability matrix.

**Compatibility.** Also uses `ResolvedDatabase` and same lock object.
Requires stricter WAL/precondition handling and cross-platform filesystem
capability tests. It may be a useful forensic *supplement* to A, not a
portable primary mechanism.

## 2. Comparison table

| Criterion | Candidate A — verified SQLite backup anchor | Candidate B — quiescent inode anchor |
| --- | --- | --- |
| Primary artifact | Independent SQLite snapshot file from current original | Original DB file inode via same-FS link/rename |
| Captures committed WAL content | **Yes**, SQLite backup API | Only after proven full WAL drain/checkpoint |
| Preserves exact raw file bytes | No (logical snapshot) | **Yes** for main DB, but WAL rules are strict |
| Captures `-shm` | No need; transient WAL index | No need; not persistent data |
| Pre-replacement validation | Same full SQLite + row/audit checks on anchor | Validate source before checkpoint/anchor; anchor needs independent evidence |
| Crash safety before replacement | Original at DB path remains | Original inode in anchor remains (subject to prior steps) |
| Crash safety after replacement | Anchor file remains | Anchor inode remains |
| Multi-file atomicity | Not assumed; state machine handles | Not assumed; rename sequence harder |
| Extra disk | Approximately one DB copy + temp | Little/no copy; only directory entries |
| Portability | Higher: normal files, SQLite API | Lower: same-FS rename/hard-link, WAL-drain precondition |
| Implementation complexity | Moderate | Lower data movement / higher edge case complexity |
| WAL correctness risk | Lower (SQLite API deals with WAL) | Higher (must prove checkpoint and empty WAL) |
| Old sidecar retirement | explicit checkpoint → actual sidecar check → quarantine/remove → only then install | must be proven drained; same hazard plus link/rename edges |
| Startup state proof | positive bootstrap/clean record; absent record is UNRESOLVED | same common record invariant |
| Failure modes | copy/disk/fsync, state corruption | WAL, link, alias, FS feature, journal-name issues |
| Recovery meaningfulness | Restores logical original state and audit tables | Restores exact original file at checkpoint state |
| Evidence value | Strong SQLite consistency + hash/audit evidence | Strong byte/forensic evidence, but WAL caveat |
| Compatibility | Direct fit with existing SQLite/Resolver boundary | Possible; requires stricter environment/platform support |
| Recommended primary | **Yes** | **No**; optional forensic supplement if M1 requires byte-exact |

## 3. Screened alternatives (not recommended as primary)

- **Raw main-DB copy while WAL may exist** — invalid: SQLite documents WAL
  as persistent state; separating/losing it can lose committed
  transactions or corrupt the DB (S2). This is not a candidate.
- **VACUUM INTO as the sole preservation copy** — consistent logical
  snapshot, but it removes deleted content; an interrupted VACUUM output
  may be incomplete/corrupt and the target must not already exist (S3).
  It is an option for a backup artifact but not byte-exact preservation.
- **A simple `os.replace` plus fsync only** — the replacement wins, but
  the old DB no longer has a separate durable name/reference. It cannot
  meet HD-02 even though the name swap is atomic (S6).

## 4. Decision

**Recommend Candidate A.** It is the simplest portable way to preserve a
verified, recoverable original state with SQLite's own WAL-aware machinery
and an explicit state machine. Candidate B remains available as an
additional byte-exact/forensic artifact only if HD-02-M1 requires exact
original bytes; it is not recommended as the sole primary design.

This comparison is engineering research, not a Human decision; all
mechanism choices remain in HD-02-M1..M6.
