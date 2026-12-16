# ADR-M2-059 — HD-02 Confirmed Human Requirement Record

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

## 1. Confirmed Human decision — HD-02 requirement

The user has explicitly confirmed this requirement:

> The pre-restore original database must be preserved and must not be
> permanently lost, even if post-replacement validation fails or the restore
> process crashes or is interrupted.

This is a **binding design requirement** for the next ADR candidate. It is
incorporated in
`docs/reviews/ADR_M2_059_v0_3_1_REVIEW_CANDIDATE_20261216.md`.

## 2. What is decided

- The **requirement** is accepted for incorporation: the pre-restore original
  database must be preserved; it must remain recoverable and must not be
  permanently lost after post-replacement validation failure, a crash, or an
  interruption.
- A pre-replacement snapshot-integrity validation must occur before any
  destructive replacement; if it fails, no replacement is performed and the
  original database remains.
- After a post-replacement failure or interruption: stop; do not start the
  service; preserve all available recovery evidence; the original database
  must remain recoverable and must not be permanently lost.
- The current `os.replace(snapshot, db)` sequence alone is **not** an
  implementation of this guarantee and must not be claimed as one.

## 3. What is NOT decided

The specific preservation, rollback, staging, or recovery mechanism is
**NOT decided**. This record does not select a mechanism.

The exact remaining mechanism decisions are recorded as **HD-02-M1 through
HD-02-M6** in §15 of the v0.3.1 candidate and in the updated Human Decisions
document:

1. artifact/coverage definition for the preserved original state;
2. how to durably create and verify it before any destructive replacement,
   and how to fail closed if that is impossible;
3. the crash/interruption state machine and detection/responsibility model;
4. when/how rollback or recovery to the preserved original is permitted and
   what evidence/approval is required;
5. retention, access and cleanup of the preserved original; and
6. the necessary companion update to WAL_BACKUP_SPEC §2 and ordering.

No proposed marker, copy, staging, snapshot, rollback, or staging design is
promoted to an accepted decision here.

## 4. Status boundary

This is a decision-input record for a **review candidate**, not a new formal
Acceptance Record and not an effective baseline change. ADR-M2-059 remains
v0.2.1, Candidate / NOT ACCEPTED / DEFERRED. A1.2 remains NOT READY and NOT
AUTHORIZED. No implementation or database operation is authorized.
