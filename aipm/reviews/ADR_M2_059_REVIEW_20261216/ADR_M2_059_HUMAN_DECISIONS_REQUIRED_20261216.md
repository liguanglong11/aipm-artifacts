# ADR-M2-059 — Exact Unresolved Human Decisions

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

These are the decisions that the existing accepted sources do not make and
that this review must not fill by inference.

## Required before accepting a revised ADR-059 design

### HD-01 — Choose the revision path

Will Human (a) reject v0.2.1 pending the proposed v0.3.0-review-candidate,
(b) accept v0.2.1 unchanged despite its defect, or (c) direct another review?
This independent review recommends **(a): revision before acceptance**.

### HD-02 — Restore failure / original-DB preservation

Decide the mechanism and permitted result for a restore that fails after
the point where the snapshot could overwrite the DB:

- is a pre-restore checkpoint/rollback copy required before `os.replace`?
- if the post-replace verification or `fsync` fails, does the prior database
  remain available, and how is it restored or quarantined?
- what is the crash/interruption behavior after replacement (marker, blocked
  service, checklist, who decides)?
- under what conditions, if any, is returning to the old DB permitted versus
  forward fixing?

Until this is decided, “失败保持原库不变” cannot be asserted. The candidate
removes that assertion and records the issue as OPEN; it does not invent a
solution.

### HD-03 — Restore lock set and lifecycle

Decide the exact lock set, acquisition order, and holding/release points for a
restore operation. The accepted sources define the general legacy→db protocol;
they do not say whether restore requires only `db_lock` or both locks, or the
specific restore sequence. The phrase “EX 锁” in v0.2.1 is not an answer.
Do not add locks beyond the accepted protocol without this decision.

### HD-04 — Restore reporting/evidence format

Decide the report fields and evidence format for backup and restore outcomes
- including success/failure, checks, timestamps, operator, artifact path,
  failure reason, and retention. The existing §6.1 field table is only for
  handle-Gate records and cannot be reused as a generic evidence format.
`A1.2 evidence format` remains listed OPEN in ISOLATION §9.

### HD-05 — Accept the source-reference correction

Confirm the minimal v0.3.0 correction updates the current-citation instances
from A1 v0.4.3 to **v0.4.5** (SHA `319de008…190500`). The historical 0.2.1
revision-history row stays as historical record. This is an editorial
provenance correction, not new policy.

### HD-06 — Acceptance record wording

If Human accepts the revised text, record: the exact version and SHA-256;
that it is a **Reconstructed Draft because the original is MISSING**; that
acceptance is a design decision only, not proof of implementation; and that
all BK/E-10/A1.3-PROD-BACKUP evidence is still pending. It must not imply
that A1.2 or later work is authorized.

## Decisions that are NOT created or resolved here

The following remain part of the existing, independent governance record and
must not be counted as closed by ADR-059 acceptance:

- ADR-059 acceptance itself;
- H-1..H-7 and handle capability;
- old-CLI residual and non-atomic handoff acceptance;
- BK-01..BK-06, LL-01..LL-08 basics, and §6.1 evidence;
- the reviewed ADR-065 v0.3.0 / ISOLATION 1.0.3 / STARTUP_GATE 1.0.1 / Plan
  0.4.6 alignment landings;
- E-10 and A1.3-PROD-BACKUP dependencies; and
- A1.2 implementation authorization.
