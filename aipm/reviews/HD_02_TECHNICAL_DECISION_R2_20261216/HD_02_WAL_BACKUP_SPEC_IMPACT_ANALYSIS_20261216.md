# HD-02 — WAL_BACKUP_SPEC Impact Analysis

> **RESEARCH CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

**R2 focused correction:** the §2 procedure must now sequence original-backup
durability, complete WAL checkpoint, actual sidecar verification/retirement,
and only then installation. §2 also has no positive bootstrap/state-record
store, so “no record” cannot identify a never-restored database. See
`HD_02_R2_CORRECTION_SUMMARY_20261216.md`.

Official source reviewed: `docs/WAL_BACKUP_SPEC.md` v1.0.0, SHA-256
`0dbf67a1a63d94b2f47ef769e33666316bd4060b6e7667e2191a1020137fc38d`.
**No official text was modified.** This is a proposed impact map for a future
authorized companion change (HD-02-M6).

The current §2 procedure is:

```text
1 stop all cooperating processes (EX lock); confirm no active connection
2 only then checkpoint/delete -wal/-shm (never active-connection files)
3 os.replace(snapshot, db); fsync(dir)
4 open and validate: integrity/FK/head/table set/row counts/hashes
5 target-version snapshot -> Runtime Gate; 0001 -> report rollback source
6 cleanup residual -wal/-shm (no connection)
```

This cannot satisfy HD-02 because it replaces the original before any
pre-restore original preservation, and it validates only after the
replacement. `os.replace` alone does not preserve the old name/inode. Its
line 25 sidecar step is also insufficient: “checkpoint/delete” is not
conditioned on a completed checkpoint, actual post-close sidecar state, or
proof that an old `-wal` cannot be associated with the new database. No
database-control ledger/bootstrap proves whether a previous restore occurred.

## 1. Required impact by current clause

| Current clause | Current issue for HD-02 | Required change (conceptual) |
| --- | --- | --- |
| §1 lines 15–20 (backup) | Defines the migration backup in sufficient detail for an ordinary backup, but no pre-restore preservation copy of the **original before restore**. | No change required just to satisfy HD-02 if the same SQLite Backup API and validation rules are reused for the new pre-restore preservation copy. If implementation uses a different preservation mechanism, add its creation/verification rules here or in a new defined subsection. |
| §2 line 24 step 1 (stop / EX lock) | Does not identify the restore-specific lock set, acquisition, hold points or release; HD-03 remains OPEN. | **HD-03 interface only.** Do not silently add lock rules. Insert state-machine/startup gate language; the lock schedule must be decided by HD-03. |
| §2 line 25 step 2 (`-wal/-shm` handling) | It is written before preservation/replacement, does not distinguish preserving an original WAL state, and gives no proof conditions for checkpoint/delete. The main DB alone while WAL exists is unsafe (SQLite WAL docs); a stale old WAL at the canonical path after install is also a hazard. | Move the WAL handling after the verified original anchor. Require a complete original checkpoint (`wal_checkpoint(TRUNCATE)`: not busy, all frames checkpointed), close connections, inspect actual `-wal`/`-shm` state (last-close deletion is usual but not guaranteed), and retire old sidecars from the canonical path by quarantine/rename or only proven-safe deletion. Record the resulting main+sidecar fingerprint. Do not delete a WAL to manufacture an unsafe state. |
| §2 line 26 step 3 (`os.replace(snapshot, db)`) | **Direct HD-02 gap:** no pre-replacement validation ordering; no preservation anchor; no write-ahead state; no WAL/sidecar retirement requirement; `os.replace` alone overwrites the original. | Replace this step with: (a) validate restore snapshot before any destructive replacement; (b) create/verify/durably record the pre-restore original preservation artifact; (c) after anchor durability, complete checkpoint + actual sidecar verification/retirement (`WAL_CHECKPOINTED` / `SIDECARS_RETIRED`); (d) persist a durable restore intent/state and composite fingerprint; (e) only then perform the replace; (f) flush file + directory as required. **No replace on failure.** |
| §2 line 27 step 4 (post-replace validation) | It validates after replacement but defines no failure state; no pre-replacement equivalent; check list omits explicit audit-chain wording. | Add explicit **pre-replacement validation** before step 3. After replacement, preserve the exact post-replacement failure boundary: stop; no service; preserve all available evidence; original must remain recoverable and not permanently lost. Re-use the full ADR-059 check set including audit chain and refer to HD-04 for evidence fields. |
| §2 line 28 step 5 (Gate) | Does not state that no Gate/service runs until post-replacement validation passed; a failed restore has no defined path; no bootstrap/terminal clean record. | Make validation success and a valid clean terminal record a precondition to this step; on any feasibility/validation ambiguity, no Gate and no service. |
| §2 line 29 step 6 (cleanup) | Can be read as permission to delete sidecar evidence after restore regardless of failure. | Only after a validated terminal state and under the approved retention decision; **never delete the last preserved original, available failure evidence, bootstrap record or last valid terminal record**. Requires HD-02-M5. |
| §3 lines 31–37 (stage boundary) | Existing S2–S4 vs S5 forward-only boundary is not changed by HD-02. | No HD-02 change required to the boundary itself. Confirm new state-machine behavior is applied only to allowed restore paths; S5 remains forward-only. |
| §4 lines 39–52 (E-10) | Tests cover backup interruption but not pre-restore anchor, WAL checkpoint/sidecar retirement, bootstrap/record absence, crash during/after replace, or ambiguous restart. E10-09 only says “at least one [snapshot] + migration pre-snapshot”; it does not define original-anchor retention. | Add dedicated future tests (not named/approved here) covering: pre-replacement validation order; anchor integrity/durability; complete checkpoint and actual sidecar state; crash in each checkpoint/retire step; stale WAL cannot sit beside new DB; bootstrap missing/complete-record deletion; composite fingerprint classification; crash at every transition; ambiguous marker block; post-replace failure leaves original recoverable; rollback authority; cleanup protection. Update E10-09 only by separate decision if its retention wording is used for the new anchor. |
| §5 lines 54–56 (status) | Current statement “design complete; E-10 unexecuted” remains correct. | After future acceptance, update version/change record; this research makes no text change and no claim of completion. |

## 2. New clauses/structures needed (conceptual)

At minimum, a future WAL_BACKUP_SPEC successor needs a new
**“HD-02 pre-restore preservation and restore state”** subsection covering:

1. **Scope/artifact definition (M1).** Whether the original preservation
   artifact is a logical SQLite snapshot and what identity/integrity/audit
   evidence accompanies it.
2. **Creation and durability (M2).** Fresh target, SQLite Backup API
   snapshot or approved alternate, verification, fsync file+directory,
   platform durability (macOS F_FULLFSYNC policy), fail-closed before
   replacement. After the anchor, complete original checkpoint, close,
   verify actual `-wal`/`-shm` state, retire them from the canonical path
   only with required proof, and record the post-checkpoint fingerprint.
3. **Bootstrap, state record and transitions (M3).** Durable positive
   bootstrap/clean record created before any restore; durable intent before
   destructive steps; state values; checkpoint/sidecar-retirement states;
   startup checks before normal DB open; missing/corrupt/partial/missing
   bootstrap → block. Composite main+sidecar fingerprint. Multi-file
   operations are **not** atomic as a group.
4. **Failure boundary and authority (M4).** Post-replacement validation
   fail/interrupt → stop, no service, preserve evidence, original remains
   recoverable; no automatic destructive rollback; Human approval before
   rollback or overwriting/quarantining the anchor.
5. **Retention/cleanup (M5).** Never delete the last recoverable original;
   cleanup only after verified newer recovery point + Human authority;
   permission/access policy follows ADR-064 and existing controls.
6. **References.** Update the source references to the accepted ADR-059
   and ISOLATION text only after the relevant acceptance/landing; do not
   cite unlanded candidates as effective norm.

## 3. Tests the future change requires

These are proposals only; no ID is formally allocated and none has run.

- Pre-replacement validation failure → no replace and original remains.
- Anchor verified, durable, hash-matched; complete checkpoint result; actual
  post-close `-wal`/`-shm`; old sidecar quarantined/absent before install;
  recomputed post-checkpoint fingerprint; crash at each transition (intent,
  anchor creation, anchor durable, checkpoint, sidecar retirement,
  before/after `os.replace`, post-check, validation terminal).
- Bootstrap/current record missing/corrupt → startup blocked; no service; no
  auto destructive action; restoring/creating an absent record is not an
  automatic escape. A valid positive clean bootstrap state permits startup.
- Composite-fingerprint tests: main-hash-only pseudo-match with unexpected
  WAL/SHM must block; expected post-checkpoint fingerprint mismatch must block.
- Post-replacement validation failure → stop/no service/evidence retained;
  original still recoverable and not permanently lost.
- Rollback path → only after Human authority; make fresh safety copy; never
  overwrite last anchor; crash during rollback handled.
- Disk-full, interrupted copy, FS rename/hard-link errors, WAL presence,
  unsupported same-FS conditions, macOS F_FULLFSYNC behavior.
- Permission/retention test: only permitted principals can read/delete the
  anchor; cleanup cannot remove the last recoverable original.

The existing E-10 entries are not sufficient substitutes for these
HD-02-specific tests; they must not be marked passed.

## 4. Cross-spec references affected (not modified)

| Source | Effect |
| --- | --- |
| ISOLATION 1.0.2 §9 line 142 | Says Migration/ISO-8/handoff/MSP recovery details OPEN. HD-02 implementation would eventually require this status/OPEN list to be updated; today stay OPEN. |
| ADR-059 v0.3.1 §8/§13/§15 | Defines requirement and OPEN mechanism. A later candidate would cite the chosen HD-02 decision; no edit by this research. |
| A1 Plan v0.4.5 §3.5 | Allowed failure actions by state; HD-02's mandatory preservation boundary may require coordinate wording in a future plan candidate. No change today. |
| STARTUP_GATE_SPEC 1.0.0 | Currently has no restore-state/bootstrap precheck. A future implementation needs a positive bootstrap/clean-ledger check and a block on missing/corrupt state before normal service DB open, coordinated with Gate authority; not done here. |
| Manifest 1.2.7 | Would require an authorized update if WAL/other official files change. Not touched here. |

**No official specification, Manifest or baseline was modified by this
impact analysis.**
