# HD-02 — Architecture and State-Machine Diagrams

> **RESEARCH CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

These are conceptual decision-support models. They do not choose HD-03 or
HD-04 and are not an implementation specification.

## 1. Common invariants

- The durable restore record is written **before** the action it describes
  becomes possible; file/data/state persistence is ordered with the
  documented filesystem operations (file flush before directory flush).
- A "validated" state requires the pre-replacement snapshot check and, after
  replacement, the post-replacement integrity/content-and-audit checks.
- A missing, unreadable, inconsistent or partially written state record is
  **UNRESOLVED** → block service; never infer success from the database
  merely opening.
- Any state that could consume or overwrite the last preserved original
  requires Human authority (HD-02-M4).
- "Service blocked" means no business connection, no port, no normal
  startup Gate path. The restore-state check runs before opening the DB
  for normal service use.

## 2. Candidate A — verified pre-restore SQLite backup anchor

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> INTENT: authorized restore starts; write durable intent
    INTENT --> ABORTED_PRE_REPLACE: restore snapshot validation fails
    INTENT --> PRESERVING: snapshot valid; create original backup via SQLite API
    PRESERVING --> ABORTED_PRE_REPLACE: anchor copy/verify/flush fails
    PRESERVING --> ORIGINAL_PRESERVED: anchor verified + file/dir flush
    ORIGINAL_PRESERVED --> REPLACING: write durable state; os.replace; fsync dir
    REPLACING --> REPLACED_UNVALIDATED: replacement returned and directory flushed
    REPLACED_UNVALIDATED --> VALIDATED: post-replace checks pass
    REPLACED_UNVALIDATED --> POST_REPLACE_FAILED: checks fail
    VALIDATED --> COMPLETED: normal Gate passes
    VALIDATED --> POST_REPLACE_FAILED: Gate fails
    POST_REPLACE_FAILED --> ROLLBACK_PENDING: Human approves a recovery path
    ROLLBACK_PENDING --> ROLLED_BACK: fresh safety copy then restore anchor
    ROLLBACK_PENDING --> FORWARD_FIX: Human chooses forward path
    ABORTED_PRE_REPLACE --> [*]
    COMPLETED --> [*]
    ROLLED_BACK --> [*]
    FORWARD_FIX --> [*]
```

Candidate A creates a **new** SQLite-consistent file from the current
original; the original DB itself remains at the DB path until the later
`os.replace`. The anchor is the recoverable pre-restore state.

The durable record uses states with enough fields to tell old from new
after a crash: restore id, state, canonical DB path, original snapshot
hash, restore snapshot hash, preservation-anchor path/hash, and validation
results. Exact schema is HD-04's concern.

### Transition order (conceptual)

```text
write INTENT / flush
  → validate restore snapshot (read-only)
  → create + validate original backup to fresh temp / flush file
  → rename temp→anchor / flush directory / write ORIGINAL_PRESERVED state / flush
  → write REPLACING state / flush
  → os.replace(restore_snapshot, db) / flush directory
  → validate DB / write VALIDATED or POST_REPLACE_FAILED / flush
  → normal Runtime Gate / COMPLETED
```

Each `→` is a place where crash recovery must run. No sequence of these
steps is atomic as a group. The state record plus observed content hashes
determines recovery classification.

## 3. Candidate B — quiescent exact-inode anchor

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> INTENT: authorized restore starts; write durable intent
    INTENT --> ABORTED_PRE_REPLACE: restore snapshot validation fails
    INTENT --> WAL_DRAINED: stop/no connections; checkpoint complete; WAL empty
    WAL_DRAINED --> ABORTED_PRE_REPLACE: WAL cannot be proven empty
    WAL_DRAINED --> INODE_ANCHORED: hard-link or rename-aside original; flush
    INODE_ANCHORED --> REPLACING: install restore snapshot; flush dir
    REPLACING --> REPLACED_UNVALIDATED: replacement returned; dir flushed
    REPLACED_UNVALIDATED --> VALIDATED: checks pass
    REPLACED_UNVALIDATED --> POST_REPLACE_FAILED: checks fail
    VALIDATED --> COMPLETED: normal Gate passes
    POST_REPLACE_FAILED --> ROLLBACK_PENDING: Human approves a recovery path
    ROLLBACK_PENDING --> ROLLED_BACK: copy anchor to working file then restore
    ROLLBACK_PENDING --> FORWARD_FIX: Human chooses forward path
    ABORTED_PRE_REPLACE --> [*]
    COMPLETED --> [*]
    ROLLED_BACK --> [*]
    FORWARD_FIX --> [*]
```

Candidate B's anchor is the **same original inode**. It is never opened
as a live SQLite database path; if a validation read is needed, copy the
anchor to a separate working file first. Rename-aside has a crash window
where the DB path can be absent until the next rename; a hard-link variant
avoids the path gap but carries the multi-link/journal-name hazard.

## 4. Shared startup decision (conceptual)

```mermaid
flowchart TD
    A[Startup before opening DB for service] --> B{Durable restore record present?}
    B -- No --> N[Normal startup / normal Resolver & Gate path]
    B -- Yes --> C{Record well formed and readable?}
    C -- No --> U[UNRESOLVED: block service and preserve evidence]
    C -- Yes --> D{Observed DB matches recorded original or candidate hash?}
    D -- Neither --> U
    D -- Original / pre-replace state --> P[Block service; report pre-replace state; no automatic destructive action]
    D -- Candidate / post-replace state --> Q{Recorded post-validation result?}
    Q -- Validated, checks re-confirmed --> G[May proceed to normal Runtime Gate under authorisation]
    Q -- Failed or missing --> F[Block service; report POST_REPLACE_FAILED or UNRESOLVED; Human decides]
    P --> R{Human decision required for retry, rollback, or cleanup?}
    R -- Yes --> H[Human-approved recovery path only]
```

If the state record says `COMPLETED` but the observed DB hash does not
match the recorded validated hash, that is **UNRESOLVED** (block). If the
record is missing but an original/candidate ambiguity exists, do not
start. The exact evaluator and evidence schema remain HD-04 and the
implementation design.

## 5. State interpretation table

| State | DB path normally holds | Original anchor | Startup action |
| --- | --- | --- | --- |
| IDLE / no record | Original | May not exist | Normal path |
| INTENT / PRESERVING / WAL_DRAINED / INODE_ANCHORED | Original (or temporarily absent in rename-aside) | Not proven durable yet, or already anchored | **Block**; no service; determine what happened |
| ORIGINAL_PRESERVED / pre-replace | Original | Verified durable anchor | Block; resume/abort only in authorised restore flow |
| REPLACING | Old or new depending on crash timing | Verified | Block; classify by recorded hashes |
| REPLACED_UNVALIDATED | New candidate | Verified | Block; validate read-only or report unresolved |
| VALIDATED / COMPLETED | New candidate | Verified | Only normal Gate path may open service |
| POST_REPLACE_FAILED | New candidate may be bad | Verified | **Block**; preserve evidence; Human decision |
| UNRESOLVED | Unknown | Verify existence; never delete | **Block**; Human review |
| ROLLBACK_PENDING / ROLLED_BACK | Restored original or quarantined candidate | Preserve previous anchor; no overwrite | Only Human-approved path |

## 6. Transition crash points

The full matrix is `HD_02_CRASH_POINT_AND_FAILURE_MODE_MATRIX_20261216.md`.
Both candidates must assume a crash can occur:

1. after a state is written but before its file operation;
2. after the file operation but before the next durable state record;
3. during the file operation itself;
4. after a validation begins but before its result is recorded;
5. after a successful validation but before the terminal state becomes
   durable; and
6. during cleanup or a later rollback.

The only correct response to an unresolvable state is to block service and
preserve evidence. This is an engineering conclusion from the
non-atomicity of multi-file updates; it is not itself in the base spec.
