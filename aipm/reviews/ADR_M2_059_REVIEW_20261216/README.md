# ADR-M2-059 Backup/Restore Independent Re-Review — Review Packet

Date: 2026-12-16 (Asia/Shanghai)

**Status: REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**
**Recommendation: Option B — REVISION REQUIRED BEFORE HUMAN ACCEPTANCE**
**A1.2: NOT READY / NOT AUTHORIZED**

- Task: `ADR-M2-059-REVIEW-20261216`
- Local review commit: `ef130bb8601f5fd621751b95ef4314cdf90e6287`
- Parent: `0cea80f8e29c5bcd520d5edbf02b7902b5df9e6a`
- ADR under review: `docs/adr/ADR-M2-059.md` v0.2.1,
  SHA-256 `d521ca0c3dfb0f0763a2bc794aa84ac371d1cf7b268e3bfbe775518f0c816268`

Key finding: v0.2.1 claims a failed restore leaves the original DB unchanged,
but its WAL-grounded procedure does `os.replace(snapshot, db)` before
verification and defines no pre-restore checkpoint/rollback. Restore-specific
lock lifecycle and reporting format are also undefined. The minimal v0.3.0
review candidate corrects the unsupported claim, marks the unresolved Human
decisions OPEN, and syncs stale A1 references from v0.4.3 to v0.4.5.

A1.1 acceptance, ADR-065 v0.3.0 accepted design content and the doctor-lock
errata are context only; they do not prove backup/restore correctness. BK-01..06,
E-10, A1.3-PROD-BACKUP/ISO-6, LL-01..08, H-1..H-7 and A1.2 authorization remain
separate objects/statuses. The alignment candidates are not landed and remain
non-effective.

Contents: final report, source/provenance verification, deferral closure matrix,
design completeness matrix, cross-document consistency, evidence separation,
Human decisions, admission impact, source manifest, evidence index, candidate
and exact diff, evidence ZIP and SHA256SUMS.
