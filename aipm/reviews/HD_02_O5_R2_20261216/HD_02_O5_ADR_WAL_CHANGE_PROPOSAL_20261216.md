# HD-02-O5 — Proposed ADR-059 / WAL_BACKUP_SPEC Changes (Option B, R2)

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**
>
> **PROPOSAL ONLY — NOT APPLIED.** No official or existing review-candidate
> text was edited by this HD-02-O5 research. These changes require a new
> Human decision and then a new candidate revision.

Date: 2026-12-16 (Asia/Shanghai)

**R2 minimal clarification:** this replaces the earlier O5 proposal's wording
for M3.9 and WAL §§2.2/2.9 with text that names the HD-03 exclusive-lifecycle
precondition and defines baseline generation per the R2 N5 proposal. It does
not rewrite the full O5 research or change the recommended Option B.

References are to ADR-M2-059 **v0.4.0-review-candidate** and
WAL_BACKUP_SPEC **1.1.0-review-candidate**. No other accepted HD-02-M1..M6
clause changes.

## 1. ADR-M2-059 §8.1 — add exactly this M3.9 after M3.8

> - **M3.9 (HD-02-O5; only after Human accepts O5-N1..N6) — clean-session
>   baseline advancement:** After a positively verified `CLEAN_NEVER_RESTORED`
>   or `CLEAN_AFTER_RESTORE` startup, the system must durably record the
>   non-startup state `NORMAL_SESSION_ACTIVE` before opening the database for
>   normal service. While active, no clean-baseline match is claimed and
>   normal startup is not permitted. A clean baseline may advance only through
>   a clean-shutdown reseal performed with all normal-service writers stopped,
>   all SQLite connections closed, and the **HD-03 Exclusive Reseal Window**
>   held continuously from before final state observation through fingerprint
>   calculation, durable clean-record publication and durability verification,
>   so that no other process or code path can open a database connection or
>   change DB/WAL/SHM. The exclusion may be released only after durable
>   verification. If HD-03 cannot guarantee this property, resealing is
>   unavailable; the state remains `NORMAL_SESSION_ACTIVE` or `UNRESOLVED` and
>   startup is blocked. A successful reseal records the next
>   `baseline_generation` and recomputed full composite fingerprint.
>   `baseline_generation` is the positive ordinal of a successfully sealed
>   clean baseline within an immutable `database_lineage_id`: Bootstrap
>   creates generation 1; each successful clean-shutdown reseal and each
>   successful restore completion that publishes a clean baseline increment
>   exactly one; it is strictly monotonic and contiguous, and never reset,
>   reused or decremented within the lineage. It is not content proof, a
>   restore identity or a record sequence. Duplicate, stale, missing, corrupt,
>   discontinuous generation records or a composite fingerprint mismatch are
>   UNRESOLVED. A clean baseline must not be published before its complete
>   fingerprint and durable state record are verified.

**Replace the current ADR §15 line** (`HD-02-O5 OPEN — clean-baseline
fingerprint advancement …`) with:

> - **HD-02-O5 — closed by accepted M3.9 (Option B)** after Human acceptance of
>   this O5 proposal; until that acceptance it remains OPEN.

**Add to ADR §13 (implementation boundary), after the current HD-02 boundary
bullet:**

> HD-02-O5 compliance also requires the clean-session model of M3.9 and the
> HD-03 Exclusive Reseal Window property. All lock design details remain
> HD-03 OPEN; if HD-03 cannot guarantee that property, clean-shutdown
> resealing is unavailable and startup remains blocked in active/unresolved
> state.

## 2. WAL_BACKUP_SPEC §2.1 — add these terms

> - **database_lineage_id** — immutable identity for the database under the
>   protection regime; established with the Bootstrap record, independent of
>   content, unchanged by ordinary writes, clean-shutdown reseals or restores
>   of that database. It is not a path/hash and does not prove content.
> - **bootstrap_id** — unique identity of the one durable positive Bootstrap
>   record for the lineage, created before first restore-capable startup; it
>   is not renewed by normal restarts or restores. A new Bootstrap requires a
>   new `database_lineage_id`.
> - **restore_lineage_id** — unique identifier for one authorized restore
>   episode, allocated at durable INTENT, carried through that restore's
>   records and linked from its successful `CLEAN_AFTER_RESTORE` baseline;
>   each later restore gets a new id.
> - **clean-baseline generation / `baseline_generation`** — a positive
>   integer identifying the ordinal of a successfully sealed clean baseline
>   within the `database_lineage_id`; see §2.11.
> - **state_record_sequence** — strictly increasing ordinal of durable
>   state-record transitions, independent of `baseline_generation`; see §2.11.

## 3. WAL_BACKUP_SPEC §2.2 — replace point 7 with points 7–11

> 7. After startup verification passes, the state is sealed. Before opening
>    the database for any normal service connection, persist
>    `NORMAL_SESSION_ACTIVE` (§2.9) with the next `state_record_sequence` and
>    the last sealed `baseline_generation`. A failure to persist blocks normal
>    startup. While active, no clean-baseline match is claimed and the clean
>    states are not valid startup states.
>
> 8. A clean baseline may advance only during a clean-shutdown reseal that
>    satisfies the HD-03 **Exclusive Reseal Window** of §2.12. Before any
>    fingerprint/publication, stop accepting new work; all SQLite connections
>    must be closed; the HD-03-required application-layer exclusion must be
>    held continuously from before final state observation through record
>    publication and durability verification; only after that may it be
>    released. All connections closed is not proof that no other process or
>    code path can open a connection or change main/WAL/SHM.
>
> 9. If HD-03 cannot guarantee this property, clean-shutdown resealing is
>    unavailable. The state remains `NORMAL_SESSION_ACTIVE` or UNRESOLVED and
>    normal startup remains blocked. No lock design is chosen by this
>    candidate.
>
> 10. Any unclean exit, power loss, failed/ambiguous shutdown, missing or
>     corrupt record, or composite fingerprint mismatch leaves
>     `NORMAL_SESSION_ACTIVE` or UNRESOLVED and blocks startup. No automatic
>     reseal, recovery or rollback may clear it; a separate explicit Human
>     decision is required.
>
> 11. Baseline advancement is not recovery or rollback and may not alter the
>     original preservation copy, the Bootstrap record, or M4/M5 protections.

## 4. WAL_BACKUP_SPEC §2.9 — add state and transition notes

**Add to the state table:**

> | `NORMAL_SESSION_ACTIVE` | Clean startup verified; ordinary service operation in progress; no clean-baseline claim | **No** |

**Add after the existing outcome bullets:**

> - Clean-session transition: after positive verification of
>   `CLEAN_NEVER_RESTORED` or `CLEAN_AFTER_RESTORE` and before opening a normal
>   service connection, record `NORMAL_SESSION_ACTIVE`. After a clean-shutdown
>   reseal under §2.12 and a successful new clean baseline record, return to
>   the same clean class with baseline generation advanced by one.
> - A normal write or checkpoint during `NORMAL_SESSION_ACTIVE` does not
>   trigger a clean-baseline claim. A crash leaves `NORMAL_SESSION_ACTIVE` →
>   UNRESOLVED at startup; it never auto-reseals.
> - The clean-shutdown reseal must observe actual main/WAL/SHM state under the
>   §2.12 exclusion. A checkpoint call or its success return alone is not
>   sufficient evidence of complete checkpointing or steady sidecar lifecycle.

## 5. WAL_BACKUP_SPEC §2.11 — add baseline identity and generation

> ### 2.11 Baseline identity, restore lineage and generation
>
> - `database_lineage_id` identifies the database lineage and is immutable for
>   its lifetime. `(database_lineage_id, baseline_generation)` identifies one
>   successfully sealed clean-baseline slot.
> - `bootstrap_id` identifies the single initial Bootstrap record for the
>   lineage. It does not change on restart, reseal or restore. A new Bootstrap
>   starts a new lineage and must not reuse an old lineage/bootstrap id.
> - `restore_lineage_id` identifies one authorized restore episode. It is not
>   a database lineage and not a generation. On successful completion its
>   resulting `CLEAN_AFTER_RESTORE` baseline links to it.
> - `baseline_generation` is a positive ordinal of a successfully sealed clean
>   baseline within the database lineage. The initial Bootstrap, after the
>   initial clean state and its complete composite fingerprint are verified and
>   the durable record exists, creates generation 1. Each successful
>   clean-shutdown reseal and each successful restore completion that publishes
>   a clean baseline increment the prior valid generation by exactly one.
>   Within a lineage it is strictly increasing, contiguous and never reset,
>   reused or decremented — including after a restore. No increment occurs for
>   a failed/interrupted attempt, ordinary writes, checkpointing or a restart.
> - `state_record_sequence` is the separate contiguous ordinal of durable
>   state-record transitions. It establishes M3 record continuity and is not
>   `baseline_generation`.
> - `baseline_generation` is not proof of content integrity. Startup also
>   requires the valid latest clean record and a composite fingerprint match.
>   Missing, corrupt, partial, non-contiguous, duplicate or stale generation
>   records are UNRESOLVED and block; no "highest wins" guess is allowed.
> - A clean baseline must not be published before the complete fingerprint is
>   computed from actual quiescent main/WAL/SHM state and the state record is
>   durably verified under §2.12. A partially verified/unverified record is
>   not a clean baseline.

## 6. WAL_BACKUP_SPEC §2.12 — add HD-03 Exclusive Reseal Window and WAL check

> ### 2.12 Clean-shutdown reseal, HD-03 Exclusive Reseal Window and WAL state
>
> 1. This section applies only after Human accepts O5-N1..N6. It does not
>    choose the HD-03 lock design, ownership, acquisition order, timeout,
>    release/wake-up protocol, lock set or legacy-CLI coverage.
> 2. Required safety property: (a) normal-service writers stopped; (b) all
>    SQLite connections closed; (c) no new database connection can be opened
>    by another process or code path; (d) the HD-03-required database-
>    lifecycle/application-layer exclusion is held continuously from before
>    final state observation through fingerprint calculation, state-record
>    publication and durability verification; (e) it may be released only
>    after the clean record is durably verified. The interval from last close
>    to established exclusion must be proven free of intervening access; an
>    unproved gap or actual open invalidates the attempt.
> 3. With exclusion continuously held, inspect actual canonical main, `-wal`
>    and `-shm` state. Never assume a last-connection checkpoint deleted the
>    WAL/SHM; an unclean exit or read-only last client may leave them.
>    `-shm` is not database content, but its actual presence is part of sidecar
>    state. The composite fingerprint includes actual main DB plus actual
>    sidecars; main-only is never sufficient while WAL may exist.
> 4. WAL commits may exist only in the WAL until a checkpoint. If a checkpoint
>    is attempted during shutdown, its documented result (e.g. `SQLITE_BUSY`
>    versus complete; `pnLog`/`pnCkpt`) must be evaluated and actual post-
>    checkpoint state then observed. A checkpoint call or success return alone
>    is not proof that all sidecar-lifecycle conditions are satisfied. If no
>    checkpoint is made, actual WAL state is included in the fingerprint.
> 5. Residual `-wal`/`-shm` after a checkpoint remain subject to accepted
>    HD-02-M2: verify and quarantine residual sidecars rather than blindly
>    deleting them (HD-02-O2 mechanics remain OPEN). Never move/delete a live
>    WAL/SHM.
> 6. Only after the complete fingerprint is computed and the new clean record
>    (next `baseline_generation`, next state sequence) is written and durably
>    verified may exclusion be released and the clean baseline be current.
>    Any failure leaves active/UNRESOLVED and blocks startup; no automatic
>    reseal, recovery or rollback.
> 7. If HD-03 cannot yet guarantee this property, clean-shutdown resealing is
>    unavailable. The state stays `NORMAL_SESSION_ACTIVE`/UNRESOLVED and
>    normal startup remains blocked.

## 7. WAL_BACKUP_SPEC §2.10.1 and §4.2 — cross references and acceptance points

In §2.10.1 add:

> Clean-shutdown resealing additionally depends on the HD-03 Exclusive Reseal
> Window of §2.12. Until HD-03 supplies that capability, it must remain
> unavailable.

Add to §4.2 (candidate-only IDs; not official IDs):

- `HD-02-E16` .. `HD-02-E21`: O5 baseline advancement cases from the original O5 proposal.
- `HD-02-E22`: WAL-resident committed state is covered by the closed-state fingerprint.
- `HD-02-E23`: checkpoint blocked/incomplete due to active readers → no clean seal.
- `HD-02-E24`: last-close auto checkpoint is not assumed; actual main/WAL/SHM observed.
- `HD-02-E25`: checkpoint return alone not accepted as sidecar-lifecycle proof.
- `HD-02-E26`: residual sidecars use accepted M2 verification/quarantine, not blind delete.
- `HD-02-E27`: reseal unavailable without the continuous HD-03 exclusive window.
- `HD-02-E28`: generation values are 1 at Bootstrap, +1 exactly at valid clean publication, never reset; duplicate/stale/gap → UNRESOLVED.
- `HD-02-E29`: crash after publication but before durability verification does not permit clean startup.
- `HD-02-E30`: after successful verified publication before exclusion release, standard startup re-verification may proceed; no new reseal is needed.

## 8. Status

- This R2 text remains a proposal. ADR-059 v0.4.0, WAL 1.1.0 and the earlier
  O5 candidate files are unchanged unless a later accepted change revision
  adopts this wording.
- HD-03, HD-04, HD-02-O1..O4, HD-02-O6 and O5-N1..N6 remain unresolved unless
  separately accepted by Human.
