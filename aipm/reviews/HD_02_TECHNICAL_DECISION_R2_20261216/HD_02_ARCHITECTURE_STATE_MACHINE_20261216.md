# HD-02 — Architecture and State-Machine Diagrams

> **RESEARCH CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

**R2 correction:** this revision adds the WAL checkpoint/sidecar-retirement
states and replaces “no record / IDLE → normal” with a positive bootstrapped
control record. It supersedes the predecessor state-machine statements listed
in `HD_02_R2_CORRECTION_SUMMARY_20261216.md`.

These are conceptual decision-support models. They do not choose HD-03 or
HD-04 and are not an implementation specification.

## 1. Common invariants

- The durable restore record is written **before** the action it describes
  becomes possible; file/data/state persistence is ordered with the
  documented filesystem operations (file flush before directory flush).
- A "validated" state requires the pre-replacement snapshot check and, after
  replacement, the post-replacement integrity/content-and-audit checks.
- **Normal startup needs positive evidence.** A durable control ledger with a
  bootstrap record must exist before any restore can start (the bootstrap is
  created at restore-capability initialization). The latest record must be a
  valid, contiguous, terminal clean state (`CLEAN_NEVER_RESTORED` or
  `CLEAN_AFTER_RESTORE`) and its composite fingerprint must match.
- A missing, unreadable, inconsistent or partially written record **after**
  bootstrap is `UNRESOLVED` → block service. A missing bootstrap is also
  block: never-started cannot be proved from absence. There is no
  “no record / IDLE → normal startup” rule.
- The state fingerprint is **main DB SHA-256 plus actual sidecar state**
  (`-wal` presence/size/hash and `-shm` presence/identity metadata) and
  expected sidecar-absence where applicable. Main-DB hash alone is
  insufficient while WAL may exist. A logical fingerprint (head/schema/
  rows/hashes/audit) is validation evidence after a safe open, not a
  substitute for pre-open classification.
- Any state that could consume or overwrite the last preserved original
  requires Human authority (HD-02-M4).
- "Service blocked" means no business connection, no port, no normal
  startup Gate path. The restore-state check runs before opening the DB
  for normal service use.

## 2. Candidate A — verified pre-restore SQLite backup anchor

```mermaid
stateDiagram-v2
    [*] --> CLEAN_NEVER_RESTORED: positive bootstrap record before any restore
    CLEAN_NEVER_RESTORED --> INTENT: authorized restore starts; durable intent
    INTENT --> ABORTED_PRE_REPLACE: restore snapshot validation fails
    INTENT --> PRESERVING: snapshot valid; backup original via SQLite API
    PRESERVING --> ABORTED_PRE_REPLACE: anchor copy/verify/flush fails
    PRESERVING --> ORIGINAL_PRESERVED: anchor verified + file/dir flush
    ORIGINAL_PRESERVED --> WAL_CHECKPOINTING: record checkpoint intent; checkpoint original
    WAL_CHECKPOINTING --> WAL_CHECKPOINTED: complete checkpoint + close + actual state recorded
    WAL_CHECKPOINTING --> WAL_RETIREMENT_BLOCKED: checkpoint incomplete or state not provable
    WAL_CHECKPOINTED --> SIDECAR_RETIRING: record retirement intent; quarantine or safe removal
    SIDECAR_RETIRING --> SIDECARS_RETIRED: old sidecars proven absent or quarantined + dir flush
    SIDECAR_RETIRING --> WAL_RETIREMENT_BLOCKED: sidecar handling fails or cannot be proven
    WAL_RETIREMENT_BLOCKED --> ABORTED_PRE_REPLACE: authorized abort; no replacement
    SIDECARS_RETIRED --> REPLACING: write durable state; os.replace; fsync dir
    REPLACING --> REPLACED_UNVALIDATED: replacement returned and directory flushed
    REPLACED_UNVALIDATED --> VALIDATED: post-replace checks pass
    REPLACED_UNVALIDATED --> POST_REPLACE_FAILED: checks fail
    VALIDATED --> CLEAN_AFTER_RESTORE: normal Gate passes
    VALIDATED --> POST_REPLACE_FAILED: Gate fails
    CLEAN_AFTER_RESTORE --> INTENT: later authorized restore (new generation)
    POST_REPLACE_FAILED --> ROLLBACK_PENDING: Human approves a recovery path
    ROLLBACK_PENDING --> ROLLED_BACK: fresh safety copy then restore anchor
    ROLLBACK_PENDING --> FORWARD_FIX: Human chooses forward path
    ABORTED_PRE_REPLACE --> [*]
    ROLLED_BACK --> CLEAN_AFTER_RESTORE: validation and Gate pass
    FORWARD_FIX --> CLEAN_AFTER_RESTORE: approved forward validation passes
```

Candidate A creates a **new** SQLite-consistent file from the current
original. The anchor captures committed WAL content, but it does not itself
retire the old `-wal`/`-shm` names. The old original remains at the DB path
until the later `os.replace`; before that install, the old sidecars must be
proven safe and retired.

The durable record uses states with enough fields to classify a crash:
restore id, state, canonical DB path, original snapshot hash, restore snapshot
hash, preservation-anchor path/hash, main+sidecar state fingerprint,
checkpoint result, sidecar-retirement evidence, and validation results. Exact
schema is HD-04's concern.

### Transition order (conceptual)

```text
bootstrap positive clean record + fingerprint / flush
  → write INTENT / flush
  → validate restore snapshot (read-only)
  → create + validate original backup to fresh temp / flush file
  → rename temp→anchor / flush directory / write ORIGINAL_PRESERVED / flush
  → write WAL_CHECKPOINTING / flush
  → full original wal_checkpoint(TRUNCATE) / verify result + close
  → recompute actual main+sidecar fingerprint; write WAL_CHECKPOINTED / flush
  → write SIDECAR_RETIRING / flush
  → inspect actual -wal/-shm state; quarantine them out of canonical path / flush
  → write SIDECARS_RETIRED only after canonical path proven clear / flush
  → write REPLACING / flush
  → os.replace(restore_snapshot, db) / flush directory
  → validate DB / write VALIDATED or POST_REPLACE_FAILED / flush
  → normal Runtime Gate / CLEAN_AFTER_RESTORE
```

Each `→` is a place where crash recovery must run. No sequence of these
steps is atomic as a group. The state record plus the composite state
fingerprint determines recovery classification.

### Sidecar-retirement invariants

- After the original-backup anchor is verified and durable, run a full
  checkpoint on the original while it is the only connection: use
  `PRAGMA wal_checkpoint(TRUNCATE)` and require the documented success result
  (`busy = 0`; all log frames checkpointed). Close the connection(s).
- **Verify actual filesystem state after close.** Last-connection WAL
  deletion is “usual” but SQLite documents that an unclean exit or
  `SQLITE_FCNTL_PERSIST_WAL` may retain it. Do not assume.
- Before installing the snapshot, every old `-wal`/`-shm` cannot remain at
  the canonical path. Conservative default: quarantine them by rename to
  unique restore-id evidence paths, then flush the directory. Deletion is
  allowed only after completed checkpoint + no-connection proof that there
  are no uncheckpointed frames and only under the retention decision.
- If checkpoint or sidecar proof fails: `WAL_RETIREMENT_BLOCKED`; do not
  replace; anchor stays.
- Checkpointing relocates WAL frames into the main DB file, so the main-file
  SHA-256 changes even though the logical database is the same. After a
  complete checkpoint + close, record the actual new main+sidecar fingerprint.
  A crash after the checkpoint but before that record leaves the prior state
  and a non-matching fingerprint → **UNRESOLVED**: block and use the verified
  anchor, never assume the mutated main is safe.
- After `os.replace`, a `-wal`/`-shm` newly created by the installed DB is a
  new lifecycle. It must never be confused with an old sidecar.

## 3. Candidate B — quiescent exact-inode anchor

```mermaid
stateDiagram-v2
    [*] --> CLEAN_NEVER_RESTORED: positive bootstrap record before any restore
    CLEAN_NEVER_RESTORED --> INTENT: authorized restore starts; durable intent
    INTENT --> ABORTED_PRE_REPLACE: restore snapshot validation fails
    INTENT --> RESTORE_SNAPSHOT_VALIDATED: snapshot valid
    RESTORE_SNAPSHOT_VALIDATED --> WAL_DRAINED: complete checkpoint; no connections; WAL empty
    WAL_DRAINED --> ABORTED_PRE_REPLACE: WAL cannot be proven empty
    WAL_DRAINED --> INODE_ANCHORED: hard-link or rename-aside original; flush
    INODE_ANCHORED --> REPLACING: install restore snapshot; flush dir
    REPLACING --> REPLACED_UNVALIDATED: replacement returned; dir flushed
    REPLACED_UNVALIDATED --> VALIDATED: checks pass
    REPLACED_UNVALIDATED --> POST_REPLACE_FAILED: checks fail
    VALIDATED --> CLEAN_AFTER_RESTORE: normal Gate passes
    CLEAN_AFTER_RESTORE --> INTENT: later authorized restore (new generation)
    POST_REPLACE_FAILED --> ROLLBACK_PENDING: Human approves a recovery path
    ROLLBACK_PENDING --> ROLLED_BACK: copy anchor to working file then restore
    ROLLBACK_PENDING --> FORWARD_FIX: Human chooses forward path
    ABORTED_PRE_REPLACE --> [*]
    ROLLED_BACK --> CLEAN_AFTER_RESTORE: validation and Gate pass
    FORWARD_FIX --> CLEAN_AFTER_RESTORE: approved forward validation passes
```

Candidate B's anchor is the **same original inode**. It is never opened
as a live SQLite database path; if a validation read is needed, copy the
anchor to a separate working file first. Rename-aside has a crash window
where the DB path can be absent until the next rename; a hard-link variant
avoids the path gap but carries the multi-link/journal-name hazard.
`WAL_DRAINED` includes proof that the old `-wal`/`-shm` are absent from the
canonical path or quarantined — a checkpoint call alone is not enough.

## 4. Shared startup decision (conceptual)

```mermaid
flowchart TD
    A[Startup before opening DB for service] --> B{Bootstrap record exists and validates?}
    B -- No --> U[UNRESOLVED: block; preserve evidence]
    B -- Yes --> C{Current record valid, contiguous and complete?}
    C -- No --> U
    C -- Yes --> D{Composite main+sidecar fingerprint matches expected state?}
    D -- No --> U
    D -- Yes --> E{Recorded state clean terminal?}
    E -- No --> P[Block service; state-aware recovery path]
    P --> H[Human-approved actions only for mutation or cleanup]
    E -- Yes --> N[Normal Resolver / Runtime Gate path]
```

- `CLEAN_NEVER_RESTORED` is a **positive bootstrap record**, created before
  the first restore can start. It is not the absence of a file.
- After bootstrap, missing/corrupt/partial records → `UNRESOLVED` → block.
  Missing bootstrap also blocks; “never started” cannot be proved from
  absence alone.
- A main-DB hash match with an unexpected `-wal`/`-shm` is `UNRESOLVED`, not a
  successful classification.
- If the state record says a clean terminal state but the composite
  fingerprint does not match, block.
- A completed restore leaves `CLEAN_AFTER_RESTORE`; “clean” is never restored
  by deleting the last record. The exact ledger format and bootstrap
  mechanism are an HD-02-M3 decision.

## 5. State interpretation table

| State | DB path normally holds | Original anchor | Startup action |
| --- | --- | --- | --- |
| `CLEAN_NEVER_RESTORED` (bootstrap) | Original | Not yet required | Normal path after fingerprint validation |
| Missing/invalid bootstrap or record | Unknown / original | May or may not exist | **UNRESOLVED — block** |
| `INTENT` / `PRESERVING` / `RESTORE_SNAPSHOT_VALIDATED` | Original | Not proven durable yet | **Block**; no service; determine what happened |
| `ORIGINAL_PRESERVED` | Original (+ possible WAL) | Verified durable anchor | **Block**; continue only in authorized restore flow |
| `WAL_CHECKPOINTING` | Original; checkpoint may be partially applied | Verified | **Block**; unresolved unless result + new fingerprint verify |
| `WAL_CHECKPOINTED` | Original main after complete checkpoint; sidecars may remain | Verified | **Block** until retire path recorded |
| `SIDECAR_RETIRING` | Old sidecar may be partially moved/quarantined | Verified | **Block**; inspect actual files; never install on ambiguity |
| `SIDECARS_RETIRED` | Old sidecars gone from canonical path | Verified | **Block** until install path allowed |
| `WAL_RETIREMENT_BLOCKED` | Original; sidecar state uncertain | Verified | **Block**; no replacement; Human decision |
| `REPLACING` | Old or new depending on crash timing | Verified | **Block**; classify by composite fingerprint |
| `REPLACED_UNVALIDATED` | New candidate | Verified | **Block**; validate read-only or report unresolved |
| `VALIDATED` / `CLEAN_AFTER_RESTORE` | New candidate | Verified | Only normal Gate path may open service |
| `POST_REPLACE_FAILED` | New candidate may be bad | Verified | **Block**; preserve evidence; Human decision |
| `UNRESOLVED` | Unknown | Verify existence; never delete | **Block**; Human review |
| `ROLLBACK_PENDING` / `ROLLED_BACK` | Restored original or quarantined candidate | Preserve previous anchor; no overwrite | Only Human-approved path |

## 6. Transition crash points

The full matrix is `HD_02_CRASH_POINT_AND_FAILURE_MODE_MATRIX_20261216.md`.
Both candidates must assume a crash can occur:

1. after a state is written but before its file operation;
2. after the file operation but before the next durable state record;
3. during the file operation itself;
4. after a validation begins but before its result is recorded;
5. during checkpoint, connection close, or sidecar quarantine/removal;
6. after a successful validation but before the terminal state becomes
   durable; and
7. during cleanup or a later rollback.

The only correct response to an unresolvable state is to block service and
preserve evidence. This is an engineering conclusion from the
non-atomicity of multi-file updates; it is not itself in the base spec.
