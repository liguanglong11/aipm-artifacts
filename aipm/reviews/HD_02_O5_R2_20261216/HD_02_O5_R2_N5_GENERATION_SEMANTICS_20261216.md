# HD-02-O5 R2 — O5-N5 Clean-Baseline Generation Semantics

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**
>
> **NEW POLICY PROPOSAL — HUMAN DECISION REQUIRED.** This document clarifies
> the meaning of O5-N5. It does not accept O5-N5, Option B, ADR-059 or
> WAL_BACKUP_SPEC, and chooses no storage format or database schema.

Date: 2026-12-16 (Asia/Shanghai)

This is the minimal R2 clarification of the predecessor's O5-N5. It adds no
new accepted requirement. The predecessor recommendation of Option B is
unchanged, but the HD-03 precondition in
`HD_02_O5_R2_HD03_EXCLUSIVITY_DEPENDENCY_20261216.md` additionally applies.

## 1. Recommended normative definition

**`baseline_generation` is a positive integer that identifies the ordinal of
a successfully sealed clean baseline within one `database_lineage_id`.**
It is metadata about the baseline publication event, not a hash of database
content and not a substitute for the composite-fingerprint match.

The conceptual identity relations are:

- **database lineage** = `database_lineage_id`, an immutable identity for the
  logical database under this protection regime. It is established with the
  Bootstrap record, is independent of database contents, and does not change
  on ordinary writes, clean-shutdown reseals or restores of that database.
  It is not a filename/hash of the database and does not prove content.
- **Bootstrap identity** = `bootstrap_id`, the unique identity of the one
  durable positive Bootstrap record that starts the lineage, created before
  the first restore-capable startup. It remains immutable for the lineage.
  A new Bootstrap requires a new `database_lineage_id`; it is not a reset of
  the existing lineage. Bootstrap creation also establishes the first clean
  baseline (generation 1) after its initial clean state and full fingerprint
  are verified and the record is durably recorded.
- **restore lineage** = `restore_lineage_id`, a unique identifier for one
  authorized restore episode. It is allocated at the restore's durable INTENT
  and is carried through that restore's state records and, on success, the
  resulting `CLEAN_AFTER_RESTORE` baseline. A later restore gets a new id. It
  is not a database lineage and is not a generation.
- **clean-baseline generation** = `baseline_generation`, described above.
  `(database_lineage_id, baseline_generation)` identifies one baseline slot.
  It is not computed from the fingerprint and does not prove it.
- **state-record sequence** = `state_record_sequence`, a separate
  monotonically increasing ordinal of durable state-record transitions. It
  detects missing, duplicate, reordered or non-contiguous records. It is not
  `baseline_generation` and must not be used interchangeably with it.

The full **content identity** of a baseline is provided only by its recorded
**composite fingerprint** (canonical main DB SHA-256 plus actual WAL/SHM
state, WAL_BACKUP_SPEC §2.1) together with the record's valid state context.
Generation, Bootstrap identity, restore lineage and record sequence are
identity/bookkeeping fields, not content-integrity evidence.

### 1.1 Answers to the nine questions

1. **What does a generation number identify?** It identifies one successfully
   sealed clean baseline in one `database_lineage_id` (the ordinal). It does
   not identify database contents, a Bootstrap, a restore attempt or a record
   transition.
2. **What event creates the first generation?** Bootstrap creation, once the
   initial clean state and its complete composite fingerprint are verified
   and the durable Bootstrap/clean record is recorded. That first sealed
   baseline has generation **1**; before Bootstrap there is no valid
   generation and startup is blocked.
3. **Does each successful clean-shutdown reseal increment it exactly once?**
   Yes. One certified clean-shutdown reseal publication = exactly one
   `baseline_generation` increment. Successful restore completion also
   produces a new clean baseline and increments exactly once. No increment
   occurs for a failed, interrupted, aborted or unverified attempt, ordinary
   writes, checkpoints, a restart into an active session, or a normal startup
   by itself.
4. **Is monotonicity required within a database lineage?** Yes. The published
   sequence is strictly increasing and contiguous: each new published clean
   baseline increments the preceding published value by exactly one (1, 2,
   3, …). No gaps are allowed. The number is not a timestamp.
5. **Can a generation be reused, reset or decremented?** No within a database
   lineage. It is never reset after restore, never reused for another
   baseline, and never decremented. Only an explicitly new database lineage
   (new `database_lineage_id` and new Bootstrap) starts its own first
   generation 1; that is a new identity, not a reuse of the old one. Deleting
   the record does not reset the lineage; it makes it UNRESOLVED.
6. **What happens after a restore creates a new clean baseline?** When the
   restore passes all post-validation/Gate requirements and publishes
   `CLEAN_AFTER_RESTORE`, it records the next generation from the prior
   successfully sealed baseline (previous generation + 1), the recomputed
   fingerprint, and the new restore lineage id. The number is **not reset**
   because source bytes came from an older snapshot. If the restore cannot
   complete, no new generation is published.
7. **How does generation relate to M3 record continuity and fingerprint
   matching?** They are separate checks. Record continuity is established by
   `state_record_sequence` (plus the linked record identity required by the
   chosen state mechanism), not by generation. Fingerprint matching compares
   the recorded composite fingerprint with the observed actual main+sidecar
   state. Normal startup additionally requires that the record is the valid
   latest record for this lineage, is in `CLEAN_NEVER_RESTORED` or
   `CLEAN_AFTER_RESTORE`, its `baseline_generation` is the valid current
   sequence value, and its fingerprint matches. Generation alone, fingerprint
   alone, Bootstrap id alone or record sequence alone is insufficient.
8. **How are duplicate, stale, missing, corrupt or discontinuous generation
   records handled?** All are **UNRESOLVED → block startup**; no selection of
   a “best” record, no auto-repair, no reset. A repeated observation of the
   exact same already-published clean record is not a new generation; a
   conflicting second record claiming the same generation is unresolved. A
   record below the latest valid generation is stale and must not authorize
   startup. A gap, unknown lineage/bootstrap, missing predecessor or a
   record claiming a generation without a valid publication event is
   unresolved. Human handling is required.
9. **Can a clean baseline be published before its complete fingerprint and
   durable state record are verified?** No. The complete composite fingerprint
   must be computed from the actual quiescent main/WAL/SHM state, and the new
   state record must be written and durably verified (including its parent
   directory), while the HD-03 exclusion of
   `HD_02_O5_R2_HD03_EXCLUSIVITY_DEPENDENCY_20261216.md` is held. Only then is
   the new generation published. A partially written or unverified record
   never permits clean startup and is not a published baseline.

**Do not conflate a monotonically increasing generation with proof of content
integrity.** A counter can be incremented without the data being correct; the
accepted M3 rule still requires a matching composite fingerprint, and both
conditions are required.

## 2. State-transition examples

These examples use conceptual state names; storage format is OPEN (HD-02-O4).

| Event | Durable record after the event | Generation meaning |
| --- | --- | --- |
| No Bootstrap | none / invalid | No valid generation; startup blocked |
| Bootstrap establishes initial clean state | `bootstrap_id=B`, lineage `L`, sequence `1`, `CLEAN_NEVER_RESTORED`, baseline generation **1**, fingerprint F1 | First generation created |
| Verified startup enters normal operation | `NORMAL_SESSION_ACTIVE`, same lineage/bootstrap, next sequence, last-sealed generation 1, no clean claim | No increment |
| Ordinary writes/checkpoint | `NORMAL_SESSION_ACTIVE` remains; bytes change | No increment; old clean fingerprint is not valid during active state |
| Clean shutdown, HD-03 exclusion held, new record verified | `CLEAN_NEVER_RESTORED`, generation **2**, new fingerprint F2, new sequence | +1 for successful clean-shutdown reseal |
| Successful restore from generation 2 baseline | During restore: new `restore_lineage_id` and restore state records; on success: `CLEAN_AFTER_RESTORE`, generation **3**, fingerprint F3, linked restore id | +1; no reset to 1, still lineage L |
| Crash during active session / interrupted shutdown | persisted `NORMAL_SESSION_ACTIVE`; no new clean publication | Last sealed generation remains the last successful value only; startup blocked. No increment on failure |
| Clean-shutdown reseal crashed before durable verification | no valid new clean record (or an unverified/partial record) | No baseline is published; state active/unresolved, startup blocked |
| New database lineage after separate explicit Bootstrap | new lineage `L2`, new Bootstrap, `CLEAN_NEVER_RESTORED`, generation 1 | New identity; not reuse of L's generation |

A record for a previous generation with matching old fingerprints is still
stale if the lineage has a newer valid clean baseline; it cannot authorize
startup. If the state record itself is lost together with all its history,
the required result is UNRESOLVED, not a fresh lineage by default.

## 3. Alternative definition

**Alternative — restore-scoped generation under a new restore epoch.**
After each successful restore, start a new `restore_epoch_id` and set
`baseline_generation = 1` inside that epoch, so the full baseline identity is
`(database_lineage_id, restore_epoch_id, baseline_generation)`.

- It is technically meaningful for counting reseals since the last restore and
  for attaching a per-restore provenance boundary.
- It is **not recommended** as the default: generation is no longer monotonic
  within the database lineage; a stale pre-restore baseline record may look
  numerically valid unless the epoch is independently and correctly tracked;
  it adds another identifier and validation path; and it sits close to the
  prohibited reset semantics. If Human chooses it, the epoch must be treated
  as an identity (not a generation), never reused, and older-epoch records
  must be rejected except as evidence; this needs additional specification.
- A second alternative — using only `state_record_sequence` as the baseline
  generation — is rejected: it conflates record continuity with baseline
  publication and makes a gap in ordinary transition records look like a
  generation gap (and vice versa). A timestamp or content hash as the
  generation is also rejected: neither is an ordinal and both have different
  failure semantics.

## 4. Exact proposed O5-N5 decision text

> **HD-02-O5-N5 (proposed; requires Human acceptance):** Define
> `baseline_generation` as a positive integer identifying the ordinal of a
> successfully sealed clean baseline within an immutable
> `database_lineage_id`. The initial Bootstrap, after verification of the
> initial clean state and composite fingerprint, creates generation 1. Each
> successful clean-shutdown reseal and each successful restore completion
> that publishes a clean baseline increments the prior valid generation by
> exactly one; the sequence is strictly increasing and contiguous within the
> lineage and is never reset, reused or decremented within it. A fresh
> database lineage starts at generation 1 with a new lineage/Bootstrap
> identity. A separate `restore_lineage_id` identifies each authorized
> restore attempt and a separate `state_record_sequence` establishes M3
> record continuity. `baseline_generation` is not a content proof; normal
> startup still requires a valid latest clean record and a matching
> composite fingerprint. Duplicate, stale, missing, corrupt, discontinuous or
> unverified generation records are UNRESOLVED and block. A baseline must not
> be published before its complete fingerprint and durable state record are
> verified.

## 5. Exact ADR/WAL clauses to add

The exact clause text is in the revised
`HD_02_O5_ADR_WAL_CHANGE_PROPOSAL_20261216.md`: ADR §8.1 proposed **M3.9**
(and §15 O5 removal after acceptance), WAL §2.11 (lineage and generation),
WAL §2.2 startup checks and §2.9 state row. This research does not edit any
candidate or official document.
