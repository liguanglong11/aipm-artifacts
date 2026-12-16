# HD-02 Technical Decision Package — R2 Focused Correction Summary

> **RESEARCH CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

## 0. Scope and predecessor

This R2 package fixes only the two findings from ChatGPT's independent review
of the published HD-02 technical decision package: (1) Candidate A's original
WAL/SHM lifecycle and identity classification, and (2) the inconsistent
`no record / IDLE → normal` versus `missing record → UNRESOLVED` startup rule.
It does not repeat the full research and does not select any HD-02-M1..M6
Human decision.

Predecessor verified before editing:

- Technical research branch: `review-aipm-hd02-technical-decision-20261216`
- Research commit: `357a180935c8b033e39dda7162a4541026961db0`
- Published artifact branch: same name, head
  `09789128499447bf3e50e6a225c9f2f3484e1e0a`
- All 12 predecessor files were verified byte-for-byte in the prior publication step.
- Pre-edit document hashes are recorded in
  `HD_02_TECHNICAL_DECISION_20261216_EVIDENCE/hd02_r2_predecessor_hashes.tsv`;
  hash verification was 16/16 for the unchanged internal source set.

This R2 branch is `review-aipm-hd02-technical-decision-r2-20261216`. Exact
document changes are in `HD_02_R2_CORRECTIONS.diff`. No official ADR, spec,
plan, Manifest, acceptance record or accepted A1.1 baseline was changed.

## 1. Finding 1 — original WAL/SHM lifecycle during Candidate A restore

### 1.1 Correction

The predecessor jumped from `ORIGINAL_PRESERVED` directly to `REPLACING`
(`os.replace`) without retiring the old sidecars. That wording is superseded.
The corrected Candidate A sequence is:

1. Positive bootstrap clean record exists (Finding 2).
2. Under HD-03's still-OPEN lock decision, no other database connection.
3. Validate the restore snapshot before any destructive change.
4. Create, verify and durably record the pre-restore original **SQLite Backup
   API anchor**. It captures committed WAL content, but does not retire the
   sidecar names.
5. With the restore process's own connection, run
   `PRAGMA wal_checkpoint(TRUNCATE)` on the original; require documented
   complete success (not busy, all log frames checkpointed). Close all
   connections.
6. Verify **actual** canonical `-wal`/`-shm` state. Last-connection deletion is
   usual but not guaranteed. Do not assume.
7. Before install, retire every old sidecar from the canonical path:
   **quarantine by rename to unique restore-id evidence paths and fsync the
   directory** is recommended; proof-backed deletion is an option; blind
   deletion is never valid. Only after the canonical path is proven clear may
   `SIDECARS_RETIRED` be recorded. A non-empty or unverifiable sidecar blocks
   replacement.
8. Only then write `REPLACING` and call `os.replace(restore_snapshot, db)` plus
   directory fsync.
9. Post-replacement validation remains required; any failure/interruption
   blocks service and retains the anchor and evidence.

New state phases cover crashes during this handling:
`WAL_CHECKPOINTING`, `WAL_CHECKPOINTED`, `WAL_RETIREMENT_BLOCKED`,
`SIDECAR_RETIRING`, `SIDECARS_RETIRED`, with their post-crash interpretation
in the updated crash matrix. A complete checkpoint changes the main-file
SHA-256 even though the logical database is unchanged; record the actual
post-checkpoint main+sidecar fingerprint before proceeding. A crash after the
checkpoint but before that record is UNRESOLVED, not success.

### 1.2 Direct answers to the five subquestions

| Question | Corrected position |
| --- | --- |
| Exact order: anchor, checkpoint/close, verify WAL state, retire sidecars, install | Anchor first (independent logical preservation) → complete original `wal_checkpoint(TRUNCATE)` → close → actual sidecar verification → retire/quarantine old sidecars → record state → install. The anchor does not need the checkpoint to be valid; the checkpoint/sidecar phase is for safe installation, not for preserving the logical original. |
| How old `-wal` cannot associate with new DB | Before install, prove the canonical path has no old `-wal`/`-shm` (or quarantine them). After install, any unexpected sidecar is unresolved; a new sidecar must be one created from the installed DB. Never leave the old name in place or assume SQLite ignores it. |
| Crash representation | New durable states: `WAL_CHECKPOINTING`, `WAL_CHECKPOINTED`, `SIDECAR_RETIRING`, `SIDECARS_RETIRED`, failure branch `WAL_RETIREMENT_BLOCKED`. All non-terminal/unknown states block service; no blind delete or install. |
| Main-DB hash alone? | **No.** Use a composite state fingerprint: canonical main-DB SHA-256 plus `-wal` presence/size/SHA-256 and `-shm` presence/identity metadata (expected absent after retirement). A logical fingerprint (head/schema/row hashes/audit) is validation evidence, not a substitute for pre-open classification. |
| HD-03 remains unresolved | HD-03 determines the exclusive lock set/acquisition order/hold points/release for opening the restore connection, checkpointing, sidecar rename/quarantine/removal, replace, validation and crash recovery; and the ledger read-before-open boundary. The report lists these interfaces but assumes no chosen lock design. |
| Other sidecar policies | **S1 checkpoint→quarantine (recommended)**; **S2 checkpoint→delete only after proof**; **S3 quarantine whole old file set without checkpoint** (viable but more multi-file rename crash states). These remain Human choices in M2/M3; none is silently selected. |

The authoritative basis: SQLite WAL documentation states the WAL is part of
persistent state, exists while a connection is open, is usually but not
always deleted at last close (unclean exit / `SQLITE_FCNTL_PERSIST_WAL`), and
describes the wal-index `-shm` as never synced. SQLite's `wal_checkpoint`
documentation states `TRUNCATE` truncates the WAL to zero on successful
completion and reports `(busy, log, checkpointed)`. The specific retirement
ordering and composite-fingerprint rule are explicitly labeled engineering
conclusions, not SQLite documentation claims.

## 2. Finding 2 — missing restore-state record ambiguity

### 2.1 Correction

The predecessor contained both:

- “no record / IDLE → normal startup”; and
- “missing, unreadable, corrupt or partial record → UNRESOLVED / block”.

R2 resolves this against the safe invariant:

> **Normal startup must be positively proved.** A durable bootstrap record,
> created before any restore could start, must exist. The latest valid,
> contiguous record must be a clean terminal state
> (`CLEAN_NEVER_RESTORED` or `CLEAN_AFTER_RESTORE`), and its composite
> main+sidecar fingerprint must match. After bootstrap, absence, loss,
> corruption, partiality or non-contiguity of the record is **UNRESOLVED and
> blocks service**. Absence is never a synonym for never-started.
>
> If bootstrap itself is missing or cannot be proven, normal startup is
> likewise blocked: the system cannot distinguish never-started from lost
> evidence.

“No record → normal” is therefore withdrawn after restore capability has
been enabled. `IDLE` is replaced by explicit positive states. A completed
restore leaves `CLEAN_AFTER_RESTORE`; clean is never represented by deleting
the last record.

### 2.2 Bootstrap options and trade-offs (all remain for Human decision)

| Option | Trade-off |
| --- | --- |
| Separate durable restore-control ledger with bootstrap record + generation (recommended) | Preserves proof outside the replaceable DB; adds persistent file(s) that must be protected and retained. |
| In-database record | No separate file, but replacing/restoring an older snapshot can revert the record; bootstrap cannot safely rely on the restored DB content. |
| Trusted external registry/supervisor record | Strong out-of-band evidence; adds an architectural dependency and must itself be proof-protected. |
| No bootstrap; block every startup for Human confirmation | Safe fallback with poor automation; normal service cannot start unassisted. |
| Absence interpreted as never-started | **Invalid**—cannot distinguish a lost record from a clean start; withdrawn. |

Required lifecycle: establish the bootstrap/clean baseline before the first
restore; write `INTENT` and every state before its action; write terminal
`CLEAN_AFTER_RESTORE` after validation and leave it; do not delete the last
valid/terminal record or bootstrap; only archive old non-last records under
M5. Startup reads the ledger before any normal DB open. Exact bootstrap
format, path, integrity/protection mechanism and cleanup remain HD-02-M3 and
HD-04/implementation decisions.

## 3. Previous statements clarified or superseded

| Predecessor location | Previous wording | R2 disposition |
| --- | --- | --- |
| Technical report §3 Candidate A steps 3–4 (predecessor lines 238–246) | Anchor verified → write restore-state record → directly `os.replace(restore_snapshot, db)` | **Superseded** by the full sequence in §1.1/§2.3: checkpoint, close, verify actual sidecars, retire/quarantine, only then install. |
| Technical report §2.2 | “A verified SQLite backup is sufficient to preserve and recover the logical committed database state” | **Clarified** in the same section: sufficient as the *preservation artifact*; not by itself a safe replacement sequence; sidecar retirement is additional. |
| Technical report §5 (predecessor lines 382–385) | Compare “recorded hashes and observed file identities” | **Clarified** to a composite main+sidecar state fingerprint; main-DB hash alone is explicitly insufficient. |
| Technical report §5 (startup wording) | “Startup must inspect a durable restore-state record … Unknown means block” | **Superseded** by positive bootstrap/clean-terminal requirement; after bootstrap missing is UNRESOLVED; missing bootstrap blocks. |
| Candidate comparison §1 Candidate A state transitions | `IDLE → … → ORIGINAL_PRESERVED → REPLACING …` | **Superseded** by positive bootstrap and WAL_CHECKPOINTING/WAL_CHECKPOINTED/SIDECAR_RETIRING/SIDECARS_RETIRED states. |
| Candidate comparison §1 Candidate B state transitions | `IDLE → … → WAL_DRAINED → INODE_ANCHORED …` | **Superseded** by `CLEAN_NEVER_RESTORED` and explicit requirement that `WAL_DRAINED` includes sidecar verification/retirement. |
| Candidate comparison comparison table | WAL correctness row only; no sidecar/bootstrap rows | **Clarified** with “Old sidecar retirement” and “Startup state proof” rows. |
| Architecture/state-machine §1 | Missing state record = UNRESOLVED (with no bootstrap distinction) | **Clarified** by positive bootstrap/current-record proof; absence is not normal. |
| Architecture/state-machine Candidate A diagram | `IDLE`, then ORIGINAL_PRESERVED → REPLACING | **Superseded** by corrected diagram with checkpoint/sidecar phases. |
| Architecture/state-machine startup decision | `Durable restore record present? No → normal` | **Superseded** by bootstrap + valid record + composite fingerprint + terminal state; all failures block. |
| Architecture/state-machine state table `IDLE / no record → Normal path` | (old row) | **Superseded**; no such normal path after capability initialization. |
| Crash matrix §1/ A-01 | “No restore record → ordinary startup path; no state mutation occurred” | **Superseded**: valid positive `CLEAN_NEVER_RESTORED` bootstrap required; a missing record is UNRESOLVED. |
| Crash matrix Candidate A rows | No checkpoint/sidecar crash rows | **Added**: A-07..A-13 checkpoint/sidecar/transition issues; no blind-sidecar deletion. |
| HD-02-M3 decision table row | Old generic state chain `INTENT → PRESERVED → REPLACING → …` and hash-based classification | **Superseded** by positive bootstrap, new state phases and composite fingerprint. |
| HD-02-M2/M3 rows | Did not name checkpoint/sidecar decision or bootstrap mechanism | **Clarified** with explicit alternatives in “R2-specific choices still OPEN under M2/M3”; M1–M6 remain Human decisions. |
| HD-02-M5 row | Retention/cleanup for anchor | **Clarified**: never delete last valid terminal/bootstrap record to manufacture a clean state; only old non-last records may be retired. |
| WAL impact row for §2 line 25 | Simply “checkpoint/delete -wal/-shm” | **Superseded** by required complete-checkpoint result, close, actual sidecar state, quarantine/safe removal proof, and post-checkpoint fingerprint. |
| WAL impact §2 tests | General crash/ambiguous tests only | **Clarified** with checkpoint/sidecar, bootstrap, composite fingerprint and stale-WAL-association test obligations. |
| Source references S2 | Persistent-state quote only | **Clarified** with last-connection/transfer/persistence-lifetime quotes and added S14 `wal_checkpoint`; non-doc claims labeled engineering conclusions. |

## 4. Not changed / still open

- HD-02 requirement remains confirmed; HD-02-M1..M6 remain **Human decisions**.
- **HD-03** restore lock lifecycle remains OPEN. This correction only identifies
  the operations that need its lock decisions (restore connection opening,
  checkpoint, sidecar path operations, replace, validation, recovery and
  ledger pre-open access). It does not choose locks.
- **HD-04** reporting/evidence schema remains OPEN. State/fingerprint field
  examples are conceptual, not a schema.
- HD-03/HD-04 are not solved by this correction; the blocking classification
  and A1.2 NOT READY / NOT AUTHORIZED status are unchanged.
- No implementation, SQLite operation, backup, restore, migration, BK/LL test,
  lock/doctor/handle work, acceptance or landing was performed.
- Document-only checks below are not operational evidence.

## 5. Validation record

- Predecessor local commit `357a180…`; artifact head `0978912…`; 16 source
  hashes matched before editing (TSV in evidence).
- Required validation: no stale WAL association path remains in Candidate A;
  WAL sidecar crash states exist; missing-record behavior is consistent;
  normal startup is impossible where prior restore state cannot be proven;
  M1–M6 remain decisions; HD-03/HD-04 remain OPEN.
- Document check scripts cover these terms; they are not operational tests.
- Existing test suite (if run) is a documentation-only check and cannot provide
  SQLite backup/restore evidence.

**No official specification/Manifest/baseline was modified. Stop after
publication; await independent ChatGPT review.**
