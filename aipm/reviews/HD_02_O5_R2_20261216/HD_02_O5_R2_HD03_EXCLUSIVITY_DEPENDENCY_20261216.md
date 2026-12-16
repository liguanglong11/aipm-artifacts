# HD-02-O5 R2 — HD-03 Exclusive-Lifecycle Dependency for Clean-Shutdown Resealing

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**
>
> **NEW POLICY PROPOSAL — HUMAN DECISION REQUIRED.** This document states a
> required safety property only. It does not decide HD-03's lock design,
> acquisition order, ownership, lifecycle, timeout or legacy compatibility.

Date: 2026-12-16 (Asia/Shanghai)

## 1. The required safety property

A clean-shutdown baseline reseal (HD-02-O5 Option B) must **not become
available** unless HD-03 supplies an exclusion capability that guarantees all
of the following for the whole reseal boundary:

1. All normal-service writers are stopped.
2. All SQLite database connections are closed.
3. No new database connection can be opened by another process or code path.
4. The required database-lifecycle/application-layer exclusion is held
   **continuously** from before final state observation/fingerprint
   calculation through the durable clean-baseline publication and durability
   verification.
5. Only after the clean record is durably verified may the exclusion be
   released.

This is one continuous **Exclusive Reseal Window**: there must be no gap —
including between "all connections closed" and "exclusion established" — in
which another connection could open, or the database/WAL/SHM could be changed.
Closing our own application connections and then checking whether the path
looks quiet is **not** proof of process-wide or code-path-wide exclusion.
An attempted open that the exclusion successfully denies does not itself
invalidate the window if continuity and no-effect can be proved; an actual
open or any doubt invalidates it.

The exclusion must cover all database access paths that the accepted threat
model requires, including read-only connections (they can still participate
in WAL/SHM/checkpoint lifecycle). The known non-cooperating old CLI and
direct SQLite access cannot be assumed excluded by an advisory lock; HD-03
must say how the required property is met or whether it is unavailable.

## 2. Property vs mechanism

| Layer | Status / content |
| --- | --- |
| **Safety property** | Defined here: no connection/access or file change across the full interval from quiescence through durable verification; hold continuously; release only after verified. Required by O5-N3 if Option B is adopted. |
| **Lock/capability mechanism** | **HD-03 OPEN.** The candidate does not choose lock names, lock type, implementation or whether existing locks are sufficient. The accepted general legacy→db dual-lock and doctor rules are not amended. |
| **Open design questions** | lock set; acquisition order; lifecycle/hold points; ownership; release; timeout; failure/abort behavior; legacy CLI compatibility; coverage of direct SQLite access and read-only connections; handoff; proof/capability evidence. |

The property does **not** create a new lock type or lock protocol. If HD-03
declares the currently available mechanism cannot guarantee it, the permitted
result is simply: no clean-shutdown reseal exists yet.

## 3. Required sequence (conceptual)

1. State is `NORMAL_SESSION_ACTIVE`; service is stopping. Stop accepting new
   normal-service work and wait for writers to stop.
2. Wait until every SQLite connection is closed.
3. Establish/hold the HD-03-required application-layer lifecycle exclusion
   that implements §1. The pre-exclusion period must still be proven free of
   intervening access; otherwise this reseal attempt is invalid.
4. With exclusion continuously held, confirm no active connection and observe
   actual main/WAL/SHM state (see the R2 WAL consistency clarification).
5. Compute the full composite fingerprint. Do not claim clean yet.
6. Persist the next clean record with the next `baseline_generation`; write and
   durably verify the record and its parent-directory state. No clean baseline
   exists before this verification completes.
7. Only after successful durable verification may the exclusion be released.
8. Any crash, loss/uncertainty of exclusion, access attempt that actually
   opens the DB, timeout, validation failure or fingerprint mismatch leaves
   the state ACTIVE/UNRESOLVED, blocks startup and prohibits reseal. Human
   handling is required; there is no automatic recovery.

The exact ordering of HD-03 acquisition, what locks are held, and how release
is audited remain HD-03 decisions. This list is the O5-side dependency, not a
new dual-lock design.

## 4. If HD-03 cannot yet guarantee the property

- **Clean-shutdown resealing remains unavailable.**
- A state that would otherwise proceed from normal operation stays
  `NORMAL_SESSION_ACTIVE` (or `UNRESOLVED`); normal startup remains blocked.
- No new generation may be published and the last sealed generation is not
  considered current.
- The same applies if the capability is lost mid-window: do not publish, do
  not call it clean, block and require Human handling.
- This does not change M3's independently evaluated positive startup from an
  existing verified sealed clean state; but without HD-03 no new clean
  baseline can be produced after a normal session, so such a session cannot
  be cleanly resealed.

## 5. Boundary against other accepted rules

- HD-03 is still OPEN: lock set, acquisition order, lifecycle, ownership and
  release rules are **not** selected here.
- HD-04 remains OPEN: evidence/report schema is not defined here.
- Existing `doctor` boundary (accepted 2026-12-16 direction): `doctor --env`
  (no DB access) takes no DB lock; any `doctor --db` that actually reads the
  database must acquire the applicable AIPM application-level DB lock before
  opening SQLite; otherwise it must not access DB and its output is not
  authoritative for Gate, backup, migration or restore. It cannot grant the
  O5 exclusion or replace HD-03.
- The A1 Plan stages and OP/ISO boundaries are unchanged. No new stage or
  authorization is created.
- No accepted requirement is weakened: all connections closing remains an
  event to verify, never sufficient evidence of exclusivity.
