# ADR-M2-059 — Exact Human Decisions Required (v0.3.1 update)

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

This updates `ADR_M2_059_HUMAN_DECISIONS_REQUIRED_20261216.md` after the
confirmed HD-02 requirement. The prior v0.3.0 document is preserved; this
document states the current status.

## 1. HD-02 requirement — DECIDED

The confirmed Human requirement is:

> The pre-restore original database must be preserved and must not be
> permanently lost, even if post-replacement validation fails or the restore
> process crashes or is interrupted.

This is a **binding design requirement**. It is now stated in v0.3.1.

## 2. Still OPEN — HD-02 mechanism (six decisions)

**The requirement is decided; no specific mechanism is decided.** The
following are OPEN for a subsequent Human decision and must not be assumed:

| ID | Exact open mechanism decision | Effect on acceptance / admission |
| --- | --- | --- |
| **HD-02-M1** | What counts as the preserved pre-restore original database: DB only, or DB plus WAL/SHM state and identity/metadata; where it is kept. | **Blocks human design acceptance** under this review's completeness standard; blocks A1.2 admission while ADR-059 remains unaccepted. |
| **HD-02-M2** | How to create and durably verify that preserved state **before any destructive replacement**; what fail-closed rule applies if it cannot be created/verified. | **Blocks design acceptance**; blocks admission through the ADR gate. |
| **HD-02-M3** | The crash/interruption state machine: detection markers, blocked service, responsibility, and permitted recovery paths. | **Blocks design acceptance**; blocks admission through the ADR gate. |
| **HD-02-M4** | When/how rollback or recovery to the preserved original is permitted after a post-replacement failure, and what evidence/approval is required. | **Blocks design acceptance**; blocks admission through the ADR gate. |
| **HD-02-M5** | Retention, access and cleanup of the preserved original. | **Blocks design acceptance**; blocks admission through the ADR gate. |
| **HD-02-M6** | The necessary companion update to `WAL_BACKUP_SPEC` §2 and its post-replacement ordering. | **Blocks design acceptance** and effective use; needs authorized companion spec change. |

No marker, copy, staging, snapshot, rollback, or staging design is promoted
to an accepted decision here.

## 3. Still OPEN — HD-03 and HD-04 (unchanged)

### HD-03 — Restore lock set and lifecycle

Decide the exact lock set, acquisition order, and holding/release points for
restore. The general legacy→db protocol is defined; the accepted sources do
not give a restore-specific sequence. Do not add locks by inference.
**Blocks design acceptance? Yes. Blocks A1.2 admission? Yes (via ADR-059
acceptance precondition).**

### HD-04 — Backup/restore reporting and evidence schema

Decide reporting fields and the evidence format for backup/restore outcomes.
ISOLATION §9 still lists `A1.2 evidence format` OPEN; the §6.1 table is only
for handle-Gate records. **Blocks design acceptance? Yes. Blocks A1.2 admission?
Yes (via ADR-059 acceptance precondition); the actual evidence remains in-stage.**

## 4. Other remaining decisions / statuses

### HD-06 — Acceptance record wording (not a design blocker)

Before any acceptance, record exact version/SHA, reconstructed-draft status,
design-only meaning, and that BK/E-10/production-backup evidence remains
pending. This does not by itself block design acceptance; it is required for
an accurate record. **A1.2 admission: not itself a gate; the missing ADR
acceptance is.**

### HD-01 and HD-05

HD-01 (revision path) is being exercised by this requested v0.3.1 revision;
HD-05 (current source refs to A1 v0.4.5) is incorporated in v0.3.1. Neither
is an independent acceptance of the candidate; acceptance still remains
unmet.

### Independent, non-HD blockers (must not be waived by this revision)

| Matter | Blocks ADR-059 design acceptance? | Blocks A1.2 admission? | Note |
| --- | --- | --- | --- |
| ADR-059 acceptance itself | — | **Yes** | Still deferred; current candidate is not accepted. |
| H-1..H-7 / handle capability | **No** | **Yes** | All OPEN / BLOCKED; independent gate condition. |
| Old-CLI compatibility residual | **No** (design boundary already stated) | Remains unsatisfied | Requires explicit operational control; not cured by this revision. |
| Non-atomic release-then-acquire handoff | **No** | Remains an accepted-direction constraint, not a pass | Must not claim atomic handoff. |
| BK-01..BK-06 | **No** | **No** (not an admission prerequisite) | A1.2 in-stage evidence; NOT EVALUATED. |
| LL-01..LL-08 basics | **No** | **No** (not an admission prerequisite) | A1.2 in-stage evidence; not executed. |
| §6.1 maintenance-window / handle-Gate fields | **No** | **No** (not an admission prerequisite) | A1.2 in-stage evidence; not produced. |
| E-10 | **No** | **No** | A1.8 obligation; unexecuted. |
| A1.3-PROD-BACKUP / ISO-6 | **No** | **No** | Later A1.3 obligations; absent. |
| Unlanded ADR-065 / ISOLATION / STARTUP_GATE / Plan alignment candidates | **No** for ADR-059 design acceptance | No new precondition | Not effective; must not be described as baseline. Their landings remain governance steps. |
| A1.2 implementation authorization | **No** | **Yes** | Not granted. |

## 5. Overall classification

The HD-02 **requirement** is no longer an open question. The HD-02
**mechanism decisions**, HD-03 and HD-04 remain open and, under this
review's design-completeness standard, block Human acceptance until decided
or explicitly accepted by Human as OPEN constraints. The candidate is
submitted for independent review; it is **not** accepted, not landed, and
does not authorize A1.2.
