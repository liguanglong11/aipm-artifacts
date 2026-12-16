# HD-02-O5 — Proposed ADR-059 / WAL_BACKUP_SPEC Changes (Option B)

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**
>
> **PROPOSAL ONLY — NOT APPLIED.** No official or existing review-candidate
> text was edited by this HD-02-O5 research. These changes require a new
> Human decision and then a new candidate revision.

Date: 2026-12-16 (Asia/Shanghai)

If Human accepts Option B (clean-shutdown baseline reseal), the following are
the exact changes required. References are to:

- ADR-M2-059 **v0.4.0-review-candidate**, §8.1 M3 clauses and §15 O5 line.
- WAL_BACKUP_SPEC **1.1.0-review-candidate**, §2.2, §2.9 and §4.2.

No other accepted HD-02-M1..M6 clause changes.

## 1. ADR-M2-059 §8.1 — add a new M3.9 after M3.8

**Add (exact proposed text, after the current M3.8 bullet):**

> - **M3.9 (HD-02-O5, pending Human acceptance) — clean-session baseline
>   advancement:** After a positively verified `CLEAN_NEVER_RESTORED` or
>   `CLEAN_AFTER_RESTORE` startup, the system must durably record the
>   non-startup state `NORMAL_SESSION_ACTIVE` before opening the database for
>   normal service. While this state is active, no clean-baseline match is
>   claimed and normal startup is not permitted. After a controlled shutdown
>   procedure — writers stopped, all database connections closed, no new
>   connection permitted, actual main/WAL/SHM state observed — the system may
>   record a new clean baseline of the same class with the next baseline
>   generation and the recomputed full composite fingerprint. Any crash,
>   power loss, failed/ambiguous shutdown, or fingerprint mismatch leaves
>   `NORMAL_SESSION_ACTIVE` or `UNRESOLVED` and blocks startup. No automatic
>   reseal, recovery or rollback may clear it; a separate explicit Human
>   decision is required. Baseline advancement is not a recovery or rollback.

**Replace the current ADR §15 line** (`HD-02-O5 OPEN — clean-baseline
fingerprint advancement …`) with:

> - **HD-02-O5 — closed by accepted M3.9 (Option B)** after Human acceptance of
>   this O5 proposal; until that acceptance it remains OPEN.

**Also add to ADR §13 (implementation boundary), after the current HD-02
boundary bullet, one sentence:**

> HD-02-O5 compliance also requires the clean-session model of M3.9: a
> verified clean state is sealed; normal writes require a durable
> `NORMAL_SESSION_ACTIVE` record; only a verified quiescent shutdown may
> advance the clean baseline.

## 2. WAL_BACKUP_SPEC §2.2 — replace point 7 and add the O5 gate

**Replace the current §2.2 point 7** (“How a clean-baseline composite
fingerprint advances after ordinary non-restore writes is still OPEN
(HD-02-O5)…” ) with the following four points:

> 7. A state that passes the startup check of §2.2.2 is **sealed**. Before
>    opening the database for any normal service connection, persist
>    `NORMAL_SESSION_ACTIVE` (§2.9) in the durable state record. A failure to
>    persist it blocks normal startup. While active, no clean-baseline match
>    is claimed and `CLEAN_NEVER_RESTORED`/`CLEAN_AFTER_RESTORE` are not valid
>    startup states.
>
> 8. A clean baseline may advance only during a controlled shutdown: stop
>    accepting new work; ensure every SQLite connection is closed and no
>    writer or new connection can start; verify actual canonical main,
>    `-wal`, and `-shm` state; compute the full composite fingerprint;
>    write and durably sync a new clean terminal record of the same
>    `CLEAN_NEVER_RESTORED` or `CLEAN_AFTER_RESTORE` class with baseline
>    generation incremented by one; then flush its parent directory. Only
>    after this may the database be sealed clean again. A checkpoint after
>    the fingerprint invalidates the baseline; any later write or checkpoint
>    requires a new seal.
>
> 9. An unclean exit, power loss, failed or ambiguous shutdown, a missing or
>    corrupt record, or any composite-fingerprint mismatch leaves
>    `NORMAL_SESSION_ACTIVE` or `UNRESOLVED` and blocks startup. There is no
>    automatic reseal. No automatic recovery or rollback may clear such a
>    state; a separate explicit Human decision is required.
>
> 10. Baseline advancement is not recovery or rollback. It may not alter the
>     original preservation copy, the bootstrap record, or any M4/M5
>     protection.

## 3. WAL_BACKUP_SPEC §2.9 — add the state and lifecycle

**Add to the state table:**

> | `NORMAL_SESSION_ACTIVE` | Clean startup verified; ordinary service operation in progress; no clean-baseline claim | **No** |

**Add after the current success-path / outcome bullets:**

> - Clean-session transition: after positive verification of
>   `CLEAN_NEVER_RESTORED` or `CLEAN_AFTER_RESTORE` and before opening a
>   normal service connection, record `NORMAL_SESSION_ACTIVE`. After a
>   controlled shutdown and successful new clean baseline record, return to
>   the same clean class with baseline generation advanced by one.
> - An ordinary committed write or checkpoint during `NORMAL_SESSION_ACTIVE`
>   does not trigger a clean-baseline claim. A crash in that state leaves
>   `NORMAL_SESSION_ACTIVE` → UNRESOLVED at startup. It does not automatically
>   re-seal.
> - All earlier state-table rules for `CLEAN_NEVER_RESTORED`,
>   `CLEAN_AFTER_RESTORE` and `UNRESOLVED` remain unchanged; the new state
>   is never eligible for normal startup.

## 4. WAL_BACKUP_SPEC §4.2 — add O5 acceptance points

**Add to §4.2 (candidate IDs; not existing official test IDs):**

- `HD-02-E16`: clean startup verification transitions to
  `NORMAL_SESSION_ACTIVE` before any normal connection; no normal startup
  while active.
- `HD-02-E17`: after a verified quiescent shutdown, the new main+sidecar
  fingerprint is recomputed; the new clean baseline matches actual state and
  has generation +1.
- `HD-02-E18`: crash/power loss at any point during an active session or
  shutdown leaves active/UNRESOLVED; it never produces a clean false
  positive and never auto-reseals.
- `HD-02-E19`: ordinary writes/checkpoints in an active session do not
  falsely match the previous sealed fingerprint; a stale clean record is
  UNRESOLVED.
- `HD-02-E20`: if a new connection appears before fingerprint capture, the
  shutdown is invalid and does not seal clean.
- `HD-02-E21`: no clean reseal may overwrite the original preservation copy
  or clear an UNRESOLVED state without separate Human authority.

## 5. WAL_BACKUP_SPEC §2.10 / dependencies — no change to lock or staging rules

The existing HD-03 OPEN, HD-04 OPEN, doctor-lock boundary and A1 Plan
boundaries are unchanged. A clean-shutdown reseal must still satisfy HD-03
(lock lifecycle for closure/quiescence), HD-04 (report/evidence schema),
HD-02-O1/O4 (storage/implementation), HD-02-O2 (sidecar mechanics) and
HD-02-O3 (durability). This proposal does not choose those items.

## 6. Status and what would not change

- All accepted HD-02-M1..M6 requirements remain byte-for-byte in intent;
  their clause IDs are not renumbered. M3.9 is an additive new decision.
- No removal or weakening of M3.4/M3.5; no automatic recovery/rollback; no
  cleanup of original preservation copy.
- Without acceptance of this proposal, HD-02-O5 stays OPEN and a legitimate
  ordinary write followed by a clean startup remains blocked by the current
  M3.4 fingerprint-mismatch rule. The current safe failure behavior is not to
  ignore the mismatch.
- Proposed ADR v0.4.0 and WAL 1.1.0 files themselves are unchanged by this
  research.
