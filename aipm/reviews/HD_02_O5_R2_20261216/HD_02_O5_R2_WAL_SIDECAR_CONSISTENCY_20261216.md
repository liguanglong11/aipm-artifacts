# HD-02-O5 R2 — WAL and Sidecar Consistency Recheck

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

Focused check of the Option B clean-shutdown reseal sequence against SQLite
WAL behavior. This does not change any accepted HD-02-M1..M6 rule. It narrows
how the proposed reseal may observe the database; it does not choose sidecar
quarantine mechanics (HD-02-O2) or locks (HD-03).

## 1. Documented SQLite behavior that constrains resealing

- **WAL commits can be in WAL, not the main file.** WAL is persistent state.
  A transaction may be committed to the WAL while the main database still
  lacks those pages until a checkpoint. A fingerprint must therefore cover
  the actual `-wal` state, not main only. (`wal.html`, O5-S1.)
- **Checkpoints may be blocked or incomplete.** SQLite's checkpoint API
  documents that modes such as FULL/RESTART/TRUNCATE wait for readers/writers
  and can return `SQLITE_BUSY`; PASSIVE may leave a checkpoint unfinished.
  Success/return values, not a call attempt, must be interpreted:
  `pnLog` reports total WAL frames and `pnCkpt` checkpointed frames (or -1 on
  error/not WAL). A `SQLITE_BUSY`/partial result is not checkpoint completion.
  See [sqlite3_wal_checkpoint_v2](https://www.sqlite.org/c3ref/wal_checkpoint_v2.html)
  (O5-S10) and PRAGMA wal_checkpoint (O5-S6).
- **Last-connection automatic checkpoint is not a guarantee to rely on.**
  SQLite documents that a normal close usually checkpoints and deletes WAL/SHM,
  but an unclean process exit or read-only last client can leave the files.
  `-shm` is not database content and is not required for crash recovery; it
  is never fsync'ed. Actual files must be observed.
- **A successful checkpoint command is not proof of a stable lifecycle.**
  It says nothing about a new connection opening afterward, an existing
  connection/reader remaining (depending on the mode/result), sidecar
  presence/identity, `-shm` state, or durability of the state record. It does
  not establish the HD-03 exclusive reseal window.

## 2. Required R2 clarifications to the Option B sequence

1. **Observe state after exclusion.** After all connections are closed and
   the HD-03-required exclusion is continuously held, inspect actual canonical
   main DB, `-wal`, and `-shm` state. Do not assume a last-close checkpoint
   happened; do not rely on SQLite's normal-close cleanup documentation.
2. **Build the fingerprint from the actual stable state.** The composite
   fingerprint includes actual main-DB SHA-256 and actual sidecar state
   (`-wal` presence/size/digest; `-shm` presence/identity metadata). Main only
   is never sufficient while WAL may exist. A clean-shutdown reseal never
   weakens §2.1 composite fingerprint.
3. **Do not call a checkpoint successful from the call alone.** If the optional
   clean-shutdown path invokes a checkpoint, its documented result must be
   checked (and actual file/sidecar state afterwards); blocked, busy,
   incomplete or unknown results prohibit publication of a clean baseline and
   leave state active/UNRESOLVED. A checkpoint is also not required merely
   because a WAL exists: if no checkpoint is made, the actual WAL is part of
   the closed state and must be fingerprinted.
4. **Apply accepted M2 sidecar protections without weakening them.** Never
   blindly delete or move live `-wal`/`-shm`. If a checkpoint was attempted
   and residual old sidecars remain, apply the accepted HD-02-M2 requirements:
   verify actual WAL/SHM, and quarantine residual sidecars rather than blindly
   deleting them, using the still-OPEN exact HD-02-O2 mechanics. A successful
   checkpoint call alone does not prove all sidecar lifecycle conditions.
5. **No clean seal on incomplete or ambiguous state.** Any checkpoint failure,
   blocked/incomplete result, residual-sidecar uncertainty, impossible
   quiescence or changed sidecar during capture blocks clean publication.
6. **Release only after full verification.** The HD-03 exclusion remains held
   through actual-state observation, fingerprint computation, state-record
   writing and durability verification (see the HD-03 clarification). Then,
   and only then, may the resealed clean baseline be current and exclusion be
   released.

## 3. What is unchanged

- The already accepted HD-02-M2 ordering remains: original preservation copy
  durable before original checkpoint, and after checkpoint verify WAL/SHM and
  quarantine residual sidecars; any validation failure blocks replacement.
  This R2 clarification does not relax those restore rules.
- Ordinary commits after a clean baseline continue to invalidate that baseline
  and require Option B's active state; no fingerprint check is waived.
- The accepted M3 missing/corrupt/mismatch → UNRESOLVED rule is unchanged.
- No storage mechanism, path naming or lock design is selected.

## 4. Required new candidate acceptance points (not official IDs)

- `HD-02-E22`: WAL-resident committed state is covered by the clean-shutdown
  fingerprint when WAL still exists after close.
- `HD-02-E23`: a checkpoint delayed/blocked by active readers cannot be called
  complete; reseal blocks rather than publishing clean.
- `HD-02-E24`: last-close automatic checkpoint is never assumed; actual
  main/WAL/SHM state is observed under exclusion.
- `HD-02-E25`: a checkpoint call's return value alone is not accepted as
  proof of sidecar lifecycle; actual files and result fields must agree.
- `HD-02-E26`: residual WAL/SHM after a checkpoint are handled by accepted M2
  verification/quarantine rules, not blind deletion.
