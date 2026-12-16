# AIPM — HD-02 Original Database Preservation: Technical Decision Report

> **RESEARCH CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

> **R2 focused correction (2026-12-16):** clarifies Candidate A's WAL/SHM
> retirement ordering and database fingerprint, and supersedes the prior
> “no record / IDLE → normal startup” statements with a positive
> bootstrap-and-state proof. See
> `HD_02_R2_CORRECTION_SUMMARY_20261216.md` and the exact R2 diff.

Task: `HD-02` technical decision research

Date: 2026-12-16 (Asia/Shanghai)

Authority: read-only research and review-package preparation only

## 0. Recommendation at a glance

**Technically recommended direction: Candidate A — a verified pre-restore
SQLite snapshot anchor, created and validated before any destructive replace,
managed by an explicit durable restore state machine.**

This is an engineering recommendation for Human decision, not an accepted
decision. It does **not** select HD-02-M1..M6 on behalf of Human, accept
ADR-059, land a spec, or authorize implementation or A1.2.

The recommendation has two parts:

1. **Preservation anchor (Candidate A).** Before replacing the original DB,
   make a separate SQLite-consistent copy of the current original through the
   SQLite Backup API, verify it, make it durable, and record its identity.
   Also complete the original database's WAL checkpoint and explicitly
   retire/quarantine any old `-wal`/`-shm` from the canonical path before
   installing the snapshot. This is the primary recoverable original; keep
   it until explicit cleanup authority. The existing
   `os.replace(snapshot, db)` is only the final installation step, not the
   preservation mechanism.
2. **A state-machine layer independent of file-operation atomicity.** A
   restore spans multiple files (marker, preserved copy, restore snapshot,
   DB file), but filesystems do not give one atomic transaction across them.
   The design must write the intent/terminal state durably in the required
   order, detect old vs new content by recorded hashes after a crash, and
   **block service on every non-terminal or ambiguous state**. Normal startup
   requires a positive, bootstrapped, clean control record — not merely the
   absence of a record. Human authority is required before any
   post-replacement rollback or overwrite/deletion of the last recoverable
   original.

Candidate B (exact original-file inode anchor via same-filesystem
rename/hard-link, only after a fully drained WAL checkpoint) is technically
viable for byte-exact/forensic preservation, but is less portable and has
additional SQLite/WAL hazards. It is not the recommended primary design.
A raw copy of the main DB file while WAL may exist is **not** a valid
SQLite-consistent design. Details are in the candidate comparison.

The remaining required Human decisions are recorded in
`HD_02_M1_M6_DECISION_TABLE_20261216.md`. **A1.2 remains NOT READY /
NOT AUTHORIZED.**

## 1. Confirmed constraint and current source state

The confirmed HD-02 requirement, quoted from the Human task input of
2026-12-16, is:

> The pre-restore original database must be preserved and must not be
> permanently lost, even if post-replacement validation fails or the restore
> process crashes or is interrupted.

That requirement is decided. The preservation/rollback/staging/recovery
mechanism is **not** decided and is represented as OPEN in the v0.3.1 ADR
review candidate.

State used for this research, verified from the repository at commit
`5fed71d7e2a1a088ad86172e7a39c8186069390f`:

- ADR-M2-059 official source: v0.2.1, SHA-256
  `d521ca0c3dfb0f0763a2bc794aa84ac371d1cf7b268e3bfbe775518f0c816268`,
  Candidate / NOT ACCEPTED / DEFERRED.
- ADR-M2-059 v0.3.1 review candidate: SHA-256
  `323c320a28fc9becbc435844094a28ce89aa66290567326946079e1808754f62`;
  requirement added, mechanism OPEN. Not accepted / not landed.
- WAL_BACKUP_SPEC 1.0.0 (effective frozen text): SHA-256
  `0dbf67a1a63d94b2f47ef769e33666316bd4060b6e7667e2191a1020137fc38d`.
- ISOLATION 1.0.2 effective text: SHA-256
  `8fa2f36d1426ce2032a377a1ea124eb317eff61a772c0c59aa35bd548f9850da`;
  ISOLATION 1.0.3 and the doctor-lock errata are accepted design / reviewed
  candidate content, not landed baseline.
- A1 Plan v0.4.5: SHA-256
  `319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500`.
- ADR-064 D16 policy source: SHA-256
  `22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f`.
- ADR-065 v0.3.0 accepted design candidate: SHA-256
  `59a6128e19b19d45592309c01edfaebd5f189e786830e5e115f8381ef75afde3`;
  official ADR-065 source remains v0.2.1.
- A1.1 accepted code candidate: `60b8af773db9bb219df82494e69d45b68912a092`.

The official A1 Plan, WAL spec, ISOLATION, Manifest and accepted A1.1
baseline were not modified by this research. The technical sources below
are external documentation + engineering analysis, not new AIPM authority.

## 2. What “original database” must cover

### 2.1 SQLite/WAL facts that constrain the design

- SQLite documents the online backup API as copying the contents of one
  database into another database file; on completion the destination is
  “a bit-wise identical copy of the source database as it was when the
  copying commenced” — a snapshot. See
  [SQLite Backup API](https://www.sqlite.org/backup.html).
- SQLite WAL documentation states: “The WAL file is part of the persistent
  state of the database and should be kept with the database if the database
  is copied or moved.” Separating the WAL can lose committed transactions
  or corrupt the database. See
  [Write-Ahead Logging](https://www.sqlite.org/wal.html), §4.
- The `-shm` file is a wal-index shared-memory backing file; the SQLite WAL
  documentation describes it as not synced and normally deleted when the
  last connection closes. It is not an independent durable database copy.
- SQLite says the WAL “exists for as long as any database connection has the
  database open,” is “usually” deleted automatically when the last connection
  closes, but “might be retained on disk” after an unclean exit or
  `SQLITE_FCNTL_PERSIST_WAL`. A design must verify actual sidecar state, not
  assume last-close cleanup occurred
  ([Write-Ahead Logging §4](https://www.sqlite.org/wal.html)).
- `PRAGMA wal_checkpoint(TRUNCATE)` truncates the WAL to zero bytes on
  successful completion and returns `(busy, log, checkpointed)`; a return of
  `busy=1` means it was blocked, and the second/third columns report log
  frames and successfully checkpointed frames. Checkpoint success must be
  established, not assumed, before a WAL is considered retired
  ([SQLite PRAGMA Statements](https://www.sqlite.org/pragma.html#pragma_wal_checkpoint)).
- SQLite’s own transactional atomic-commit guarantees apply to SQLite
  database transactions; they do not turn a multi-file application operation
  (preserved copy + marker + DB file) into one atomic filesystem commit.
  See [Atomic Commit In SQLite](https://www.sqlite.org/atomiccommit.html).
- `PRAGMA integrity_check` validates database structure and returns `ok`
  when it finds no errors; SQLite explicitly says it **does not find FOREIGN
  KEY errors** and that `PRAGMA foreign_key_check` must be used separately.
  See [SQLite PRAGMA Statements](https://www.sqlite.org/pragma.html#pragma_integrity_check).

### 2.2 Preservation scope — answer to the “is a SQLite backup sufficient?”

**A verified SQLite backup is sufficient to preserve and recover the
logical committed database state.** It includes the database content as
seen through its WAL at the snapshot point, without requiring the caller to
copy WAL/SHM files separately. This is the basis for recommending it as the
primary preservation anchor.

This sufficiency is limited to the **preservation artifact**. The backup is
not by itself a safe replacement sequence: it does not retire an old
`-wal`/`-shm`, prove that a checkpoint completed, or establish a trustworthy
state record. Those requirements are clarified in §2.3, §2.4 and §5 below.

It is **not** a byte-identical original file and does not preserve file
identity, file-system metadata, raw WAL/SHM bytes, or forensic residue
(for example deleted page content). `VACUUM INTO` produces a vacuumed
logical copy but explicitly removes deleted content and may leave an
incomplete output on interruption ([SQLite VACUUM](https://www2.sqlite.org/lang_vacuum.html)).
If Human's “preserve original” means exact original file bytes or forensic
evidence, only a filesystem-level anchor (Candidate B) or an additional
raw copy can satisfy that interpretation. That is the core HD-02-M1
decision.

The preservation anchor must record: canonical DB path, size and SHA-256,
check identity, `integrity_check` result, `foreign_key_check` result,
`alembic_version`/head, table set and row counts, per-table row hashes and
audit-chain evidence. File SHA-256 is evidence of transfer integrity;
SQLite checks are evidence of SQLite-level consistency; neither alone
replaces the other.

### 2.3 R2 clarification — old WAL/SHM must not remain beside the new DB

The SQLite backup snapshot captures WAL content through SQLite; it does not
by itself remove or displace the original `-wal`/`-shm` names. A remaining
old `-wal` is in the same canonical namespace where SQLite will open the
newly installed database. SQLite documents the WAL as part of persistent
state; leaving the old file at that name would make it part of the new
database's state view. This is an **engineering conclusion from the WAL
documentation**, not a claim that SQLite ignores every such file.

Recommended conceptual order:

1. Anchor the original, verifying and flushing its SQLite-consistent copy
   first. The anchor is the preservation artifact, independent of later
   checkpoint/sidecar handling.
2. With the restore process's own connection and no other connection, run a
   full original-database WAL checkpoint (`PRAGMA wal_checkpoint(TRUNCATE)`)
   and require its documented successful result (not busy, all frames
   checkpointed), then close all connections.
3. Inspect actual `-wal`/`-shm` files at the canonical path. Do not assume the
   last-close auto-checkpoint/deletion happened. If a non-empty WAL or
   unverifiable sidecar remains, **do not install the snapshot**. Either
   repeat safe complete checkpoint handling within an authorised state, or
   quarantine the old sidecar by rename to a unique restore-id evidence
   path (never by blind deletion) and flush the directory.
4. Only after the canonical path is proven free of the old `-wal`/`-shm`
   names may the state become `REPLACING` and `os.replace` install the
   restore snapshot. A new `-wal`/`-shm` created later from the new database
   is a new lifecycle, not the old file reused.

Sidecar retirement is not a simple `rm`. Deletion is allowed only if a
completed checkpoint plus no-connection verification proves there are no
uncheckpointed frames; any ambiguity blocks installation. Rename/quarantine
is the conservative default because it also retains evidence and keeps the
old files associated with their preserved meaning.

Three viable sidecar policies remain for Human choice:

- **S1 — checkpoint, then quarantine leftovers** (recommended): complete the
  original checkpoint, close, verify actual sidecars and move any leftovers
  to restore-id quarantine paths, flush the directory, then install.
- **S2 — checkpoint, then delete after proof**: the same complete-checkpoint
  and no-connection proof is required; deletion leaves less evidence and
  needs a stricter retention/access rationale. It is never an unconditional
  “remove WAL” step.
- **S3 — quarantine the whole old file set without a checkpoint**: after the
  logical anchor is durable and with all connections closed, rename the old
  main DB plus its WAL/SHM as one coherent evidence set, then install. It
  avoids mutating the main file but introduces three-way rename crash states
  and requires proof that the set is complete. It is viable only with the
  same state-machine and HD-03 boundary.

### 2.4 R2 clarification — identity classification needs a composite state fingerprint

**The main DB file hash alone is not a sufficient startup classifier while
WAL may exist.** The same main-DB bytes can accompany different committed
logical states when a WAL is present. The classification fingerprint must
include the exact canonical main DB SHA-256 and the recorded state of its
sidecars: `-wal` presence, size and SHA-256 (when present), plus `-shm`
presence/identity metadata. `-shm` bytes are transient and not durable
logical content, but an unexpected old `-shm` beside the new path is still a
blocking state anomaly.

A logical database fingerprint (head, schema/table set, row counts, per-table
row hashes and audit-chain evidence) is required as validation evidence. It
is not a substitute for the pre-open file/sidecar classification: computing
it by opening the uncertain live path can itself create or recover sidecars.
The classifier should use recorded hashes plus actual file metadata before
any SQLite open; only after a recognized safe state may the normal
verification open occur. After a validated terminal state and normal operation
resumes, later normal WAL activity is a new lifecycle and must be recorded as
the new baseline fingerprint.

## 3. Candidate designs

### Candidate A — Verified pre-restore SQLite snapshot anchor (recommended)

**Concept.** Before the destructive installation of the restore snapshot,
take an independent, SQLite-consistent backup of the *current original* DB
and make it durable and verified. Install the restore snapshot only after
that anchor exists. Preserve the anchor after replacement so it remains
available if post-replacement checks fail or the process crashes.

**Conceptual sequence** (names below are descriptive, not a landed file
layout):

1. **Bootstrap control-record precondition:** a durable positive
   initialization record and a recognized clean terminal state exist before
   the restore is launched. A missing/lost/invalid record is not “normal”
   (see §5 and the R2 record-ambiguity correction).
2. Under the still-OPEN HD-03 lock decision, confirm no connection other
   than the restore process's own connection.
3. Validate the restore snapshot with the ADR-059 check set; failure means
   **no replacement**.
4. Create a new pre-restore original backup of the current DB through the
   SQLite Backup API into a fresh same-filesystem temp path. Close the
   destination; flush the file; validate the copy; atomically rename it to
   a final preserved path; flush the directory; record its lookup path,
   SHA-256 and check results. This is the original-preservation anchor.
   It captures committed WAL content through SQLite but does not retire
   the original sidecar files.
5. With no other connection, run `PRAGMA wal_checkpoint(TRUNCATE)` on the
   original and require documented success: not busy and all log frames
   checkpointed. Then close all connections. Verify the actual canonical
   `-wal`/`-shm` state — last-connection deletion is “usual”, not guaranteed.
6. **Retire old sidecars before installation:** quarantine any remaining old
   `-wal`/`-shm` by rename to unique restore-id evidence paths and flush the
   directory (conservative), or remove only after the completed checkpoint
   and no-connection check proves no uncheckpointed WAL frames remain. If a
   non-empty or unverifiable sidecar remains, **do not replace**; record the
   blocked state. Only after the canonical path is proven free of the old
   sidecar names may `REPLACING` be recorded.
7. Call `os.replace(restore_snapshot, db)` and flush the directory. This
   step installs the candidate; it does **not** preserve the old DB by
   itself.
8. Re-open/read-validate the installed DB. On success record a validated
   state and proceed through the normal Runtime Gate. On failure or
   interruption, stop, do not start the service, preserve all available
   evidence, and follow the state machine’s blocked path.
9. A rollback path, if Human authorises it, must create a fresh safety copy
   of the current state before any further destructive replace and must
   never overwrite the last preserved original.

**State/crash summary.** The anchor is complete while the original `-wal` may
still exist. Before replacement the design must record checkpoint results and
the original sidecar fingerprint; a crash during checkpoint or sidecar
retirement is a distinct state, never “normal”. Before install, all old
`-wal`/`-shm` names must be absent from the canonical path or quarantined.
After `os.replace`, the verified preserved snapshot remains an independent
file. Between every pair of filesystem operations there is an unavoidable
non-atomic window. The durable state record plus the composite main-DB +
sidecar fingerprint is how startup distinguishes “not replaced”, “replaced
but not validated”, “validated”, and “unresolved”. See the state diagrams
and crash matrix.

**Strengths.**

- Uses SQLite's own consistent-read path; it handles WAL content without
  unsafe raw copying of a live DB/WAL pair. It still requires the explicit
  old-sidecar retirement sequence above; the backup alone does not remove
  `-wal`/`-shm` from the canonical path.
- A verified backup is an independently testable artifact; the same check
  suite applies to the original and restore snapshots.
- Portable to normal local filesystems (no hard-link assumption); no
  inode-sharing entanglement with SQLite.
- Extra space is bounded by a database copy (plus temp); operational
  complexity is moderate.

**Costs / limitations.**

- The original anchor is a separate file requiring space and time
  proportional to the DB; creating it can fail on disk-full or corrupt
  source. On failure before replacement, fail closed; the original remains.
- It preserves logical committed state, not raw original file identity or
  deleted-page forensic content (HD-02-M1 decision).
- It requires careful ordering of file and directory flushes; raw
  `fsync()` on macOS does not by itself guarantee drive-cache persistence
  per the local FSYNC(2) manual — `F_FULLFSYNC` (via `fcntl`) is the
  stronger platform primitive documented for APFS/HFS. This must be a
  platform-plan decision, not assumed.
- It adds a WAL-checkpoint and sidecar-retirement phase with its own crash
  ambiguity. The exact lock lifecycle for those operations and the choice to
  quarantine vs delete remain HD-03/HD-02 decisions; no assumption is made.

### Candidate B — Quiescent exact-inode anchor (rename-aside or hard-link)

**Concept.** Preserve the exact original database file by retaining its
inode before the candidate is installed. After a clean close and full WAL
checkpoint (WAL empty/absent), either hard-link the original DB to an
anchor path and then replace the DB name with the snapshot, or rename the
original file aside and rename the snapshot into the DB name. The anchor
is never opened as a live SQLite database; if verification is needed,
copy it to a temporary working file first.

**Strengths.** Cheap, exact original-file bytes and metadata; no logical
copy cost; direct fallback evidence for byte-level forensic questions.

**Costs / limitations.**

- `-wal` is part of persistent state. This design is valid only after a
  confirmed clean checkpoint with no remaining WAL content; otherwise the
  main file alone is not the database state.
- Rename/hard links need the same mounted filesystem; hard links can fail
  or be unsupported; rename has a two-step window where the DB path may be
  absent unless an atomic-exchange primitive is available. These require
  explicit platform tests/decisions.
- SQLite's atomic-commit documentation warns that with multiple hard links
  a hot rollback journal is found by the name used to open the database;
  opening an anchor under another name can miss needed recovery. The anchor
  must be treated as evidence, not as a normal live DB open.
- It is therefore not the recommended portable baseline. It may be added
  later as optional forensic evidence if HD-02-M1 decides byte-exact
  preservation is required.

### Screened alternative — raw copy of DB, WAL and SHM

Copying the main DB without its WAL while a WAL exists is explicitly unsafe
per the SQLite WAL documentation. Copying a live file set is not one atomic
multi-file operation; a crash can leave a partial set. Only a strictly
quiesced, successfully checkpointed file set plus a separately designed
atomicity protocol could be considered. This is more fragile than Candidate
A and adds no recovery capability; it is not recommended as the primary
design. `VACUUM INTO` is also not a byte-exact original copy: it removes
deleted content and its interrupted output can be incomplete/corrupt, though
it is a valid alternative for a logical snapshot.

## 4. Comparison summary and chosen direction

The detailed scorecard is
`HD_02_CANDIDATE_COMPARISON_20261216.md`. The decisive trade-off:

| Requirement | Candidate A — backup anchor | Candidate B — inode anchor |
| --- | --- | --- |
| Captures committed WAL state | **Yes**, through SQLite backup snapshot | Only after confirmed full checkpoint/empty WAL |
| Exact original bytes/forensics | No (logical snapshot) | **Yes** (main DB inode) |
| Portability / no hard-link dependency | **Better** | Depends on same-FS rename/hard-link |
| Implementation complexity | Moderate: copy + verify + state machine | Lower data movement but higher WAL/inode edge-case complexity |
| Fits existing AIPM architecture | **Yes**, reuses SQLite API, Resolver, lock boundary | Possible, but needs new FS-specific handling |
| Recommended primary | **Yes** | No; optional forensic supplement if M1 requires it |

**Recommendation:** adopt Candidate A's verified pre-restore SQLite
backup anchor and a durable state machine as the design direction for
HD-02. The final choice remains a Human decision. None of the mechanisms
above is authorised for implementation by this report.

## 5. State machine, crash points and authority

`HD_02_ARCHITECTURE_STATE_MACHINE_20261216.md` provides Mermaid diagrams
and a transition table. The rules that must hold across any chosen design
are:

- **Before any destructive replacement**, validate the restore snapshot
  and the preservation anchor; failure means no replace.
- **No service** while restore state is non-terminal or ambiguous.
- **A normal startup needs positive evidence, not absence.** A durable
  restore-control ledger (or equally trustworthy bootstrap record) must have
  been initialized before any restore could start. Its presence and
  integrity prove that “never restored”/“terminal clean” is a known state.
  After initialization, a missing, unreadable, corrupt, partial or
  non-contiguous record is **UNRESOLVED → block**. If the initialization
  record itself cannot be proven, never-started cannot be proven either:
  block. There is no special “no record / IDLE → normal startup” path once a
  restore capability may have been active.
- Startup must inspect the ledger and validate its generation and integrity
  **before opening the DB as a normal service database**. It must compare a
  **composite state fingerprint**: canonical main-DB SHA-256 plus actual
  `-wal`/`-shm` presence, size and hash/identity metadata, not the main-file
  hash alone. The logical database fingerprint (head/schema/row/hash/audit)
  is validation evidence, not a substitute for this pre-open classification.
- At first initialization/enablement of the restore capability, a durable
  clean baseline (with the database state fingerprint) must be established
  before any restore may run. A retrofit of an existing database needs a
  controlled one-time bootstrap; if it cannot prove that no restore is in
  progress, it blocks. The exact ledger format and bootstrap mechanism are
  still a Human/HD-02-M3 decision.
- A crash between filesystem operations cannot be made atomic by `rename` or
  `fsync` alone. The state record must be written before each destructive
  step; the design must not promise “all-or-nothing” across the marker and
  DB file.
- A completed restore must leave a positive terminal record. “Clean” must
  never be represented by deleting the last record. Only old, non-last
  records may be retired under the M5 retention policy, and the bootstrap
  and current record must remain protected.
- Old `-wal`/`-shm` files must be retired from the canonical path after the
  required checkpoint and before the restore snapshot is installed; they
  must never remain for the new DB to associate. No blind sidecar deletion is
  allowed.
- **Automatic action** may include read-only classification/verification
  and blocking. **Any post-replacement rollback, overwrite of a preserved
  anchor, or cleanup of the last copy requires Human approval** (M4).
- A rollback itself must first preserve the failed current state and must
  not consume/overwrite the only preserved original.

The detailed crash-point matrix is
`HD_02_CRASH_POINT_AND_FAILURE_MODE_MATRIX_20261216.md`.

## 6. Hard constraints and residual risks

- Filesystem durability depends on the OS, drive, filesystem and whether
  synchronous settings hold. The documentation states that `fsync()` does
  not necessarily flush the directory entry (Linux man page); explicit
  directory fsync is needed. On macOS the local FSYNC(2) manual warns the
  drive may not commit to media; `F_FULLFSYNC` is the stronger documented
  primitive. Power-fail semantics cannot be proven by code review; they
  require actual crash testing.
- A verified copy is not proof against a later deletion or overwrite:
  retention/authority policy must protect the last anchor.
- A hard-link/rename design cannot safely be combined with live WAL
  without a completed checkpoint; model the WAL precondition explicitly.
- A stale `-wal`/`-shm` left at the canonical path after installing the new
  DB would be visible to that DB's SQLite open; the state classifier and
  install ordering must prevent that even after a crash. Sidecar fingerprint
  is part of the state identity; a main-file hash match with unexpected
  sidecars is UNRESOLVED.
- Last-connection cleanup of WAL/SHM is not guaranteed; actual filesystem
  state must be verified. `-shm` is transient/not synced, but its old
  presence is still a blocking state anomaly.
- SQLite recovery is an assumption on a correct OS/VFS/fsync; external
  processes or direct writers can still corrupt a database. This does not
  waive fail-closed state handling.
- The research has not executed a backup, restore, crash injection, or
  SQLite operation. All results are document/architecture analysis only.

## 7. HD-02-M1..M6 and WAL_BACKUP_SPEC

The decision table is
`HD_02_M1_M6_DECISION_TABLE_20261216.md`. It names for each of M1–M6 the
technically recommended direction, alternatives, the actual Human
decision, and whether it blocks acceptance/A1.2 admission.

The exact clause-by-clause WAL_BACKUP_SPEC impact (without modifying the
official spec) is
`HD_02_WAL_BACKUP_SPEC_IMPACT_ANALYSIS_20261216.md`. In short, §2 must add
pre-replacement validation, original-preservation, a corrected WAL/SHM
retirement order, durable bootstrap/state and post-failure rules; current
§2 steps 3–4 are not sufficient. §2's current
`-wal/-shm` line is not enough to prevent an old WAL from being associated
with the installed database.
§4 E-10 would need new test scenarios for crash points, and the ISOLATION
§9 “OPEN” line is a cross-reference that becomes stale once decisions are
made. No final text or test IDs are adopted here.

## 8. Recommended next steps

1. Human reviews the two candidate designs and decides HD-02-M1..M6, or
   asks for a further technical study — including the bootstrap-record
   design and the WAL/SHM checkpoint-retirement order now clarified.
2. Only after that, a separate ADR-059 text candidate can state the chosen
   mechanism explicitly. This report does not edit the v0.3.1 candidate.
3. The companion WAL_BACKUP_SPEC update must be drafted and approved
   separately; no official file is edited here.
4. The eventual A1.2/A1.3 acceptance must include crash-injection tests
   across every transition, pre-replacement validation ordering tests,
   durable-evidence checks, and failure/recovery authority tests. None has
   been executed.

**A1.2 remains NOT READY / NOT AUTHORIZED.** No backup/restore
implementation, SQLite operation, operator testing, acceptance or landing
was performed.

## 9. Source notes and limits

All external sources and exact quotations are listed in
`HD_02_RESEARCH_SOURCE_REFERENCES_20261216.md`; hashes and retrieval dates
are in `HD_02_RESEARCH_SOURCE_MANIFEST_20261216.md`. Directly documented
claims are separated there from engineering conclusions:

- **directly documented**: SQLite Backup API snapshot semantics, WAL
  persistent-state warning, WAL lifetime/last-close caveat and `-shm`
  transience, `wal_checkpoint(TRUNCATE)` result semantics, VACUUM INTO
  behavior, integrity_check vs foreign_key_check, `os.replace` POSIX
  atomicity, `fsync` and directory persistence caveats, macOS F_FULLFSYNC note;
- **engineering conclusion**: the proposed state-machine split, the WAL
  checkpoint/sidecar-retirement order, the composite main+sidecar fingerprint,
  the positive bootstrap requirement, which candidate is recommended, why
  Candidate B is conditional, and the requirement to block startup on
  ambiguity.

This is a technical decision support package for independent review only.
