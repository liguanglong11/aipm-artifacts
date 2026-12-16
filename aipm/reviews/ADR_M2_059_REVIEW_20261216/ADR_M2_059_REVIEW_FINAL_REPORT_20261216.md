# ADR-M2-059 Backup/Restore Independent Re-Review — Final Report

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Task: `ADR-M2-059-REVIEW-20261216`

Date: 2026-12-16 (Asia/Shanghai)

## Final conclusion

### Option B — REVISION REQUIRED BEFORE HUMAN ACCEPTANCE

**ADR-M2-059 v0.2.1 is not sufficiently complete and consistent to accept
unchanged.** A minimal reconstructed review candidate v0.3.0 is supplied.
The official ADR file remains unchanged (v0.2.1, Candidate / NOT ACCEPTED /
DEFERRED).

### A1.2 status: NOT READY / NOT AUTHORIZED

Even if a future revised ADR-059 design is accepted, A1.2 remains blocked by
the independent prerequisites and evidence listed below. This review does
not authorize implementation, testing, landing, or Human acceptance.

## Why Option B

1. **Unsupported restore-failure guarantee.** ADR-059 §13 line67 says a
   failed restore keeps the original database unchanged, but its §8 restore
   procedure (and WAL §2) `os.replace(snapshot, db)` first and validates
   afterward. No pre-restore checkpoint, rollback path, marker, or settled
   post-replace crash behavior is defined. This is a design-text defect,
   not an evidence gap.
2. **Restore lock lifecycle is undefined.** v0.2.1 says only “停止协作进程
   （EX 锁）”. It does not resolve the exact lock set, acquisition order,
   hold points, or release rule for restore. The general legacy→db protocol
   is defined for migration; the accepted sources do not resolve its
   restore-specific application.
3. **Restore reporting/evidence format is undefined.** ISOLATION §9 leaves
   `A1.2 evidence format` OPEN, and the §6.1 field table applies only to
   handle-Gate records. It cannot be reused as a backup/restore report schema.
4. **Stale provenance citations.** v0.2.1 cites A1 Plan v0.4.3 at lines 15,
   74 and 91; the current governing Plan is v0.4.5 (SHA
   `319de008…190500`). The minimal candidate corrects these to v0.4.5 while
   retaining the historical v0.2.1 revision-history entry.

The minimal candidate does not invent a solution to the Open items: it
records them as Human decisions, removes the unsupported guarantee, and
qualifies the restore step. See
`docs/reviews/ADR_M2_059_v0_3_0_REVIEW_CANDIDATE_20261216.md` and the exact
unified diff.

## What was closed / what remains

- **A1.1 accepted:** useful as accepted Resolver/transaction foundation,
  **not** proof of backup/restore correctness. Its local
  `migration_recovery.py` helper explicitly disclaims production protocol
  or evidence status.
- **ADR-057 / ADR-064** accepted baseline: no remaining design dependency.
- **ADR-065 v0.3.0** design content accepted 2026-12-16: removes the
  doctor-lock design conflict; it does **not** define restore lock details.
- **Accepted doctor-lock errata design:** affects ISOLATION §2 doctor only,
  not ADR-059's cited §1/§3/§5; not yet landed.
- **Still absent/independent:** BK-01..06, E-10, A1.3-PROD-BACKUP, LL-01..08,
  §6.1 evidence, H-1..H-7, handle capability, ADR-059 acceptance, and A1.2
  implementation authorization. None is a substitute for another.

**ADR-059 can be decided independently of the unlanded alignment
candidates**: its content and cited ISOLATION clauses are unaffected by the
doctor clause, and accepted design decisions suffice as design context.
Unlanded candidates must not be described as effective baseline, and this
independence does not make v0.2.1 acceptable.

## Deliverables

| Deliverable | File |
| --- | --- |
| Source and provenance verification | `docs/reviews/ADR_M2_059_SOURCE_PROVENANCE_20261216.md` |
| Original deferral closure matrix | `docs/reviews/ADR_M2_059_DEFERRAL_CLOSURE_MATRIX_20261216.md` |
| Backup/restore design completeness matrix | `docs/reviews/ADR_M2_059_DESIGN_COMPLETENESS_MATRIX_20261216.md` |
| Cross-document consistency matrix | `docs/reviews/ADR_M2_059_CROSS_DOCUMENT_CONSISTENCY_20261216.md` |
| Evidence-object separation matrix | `docs/reviews/ADR_M2_059_EVIDENCE_OBJECT_SEPARATION_20261216.md` |
| Exact unresolved Human decisions | `docs/reviews/ADR_M2_059_HUMAN_DECISIONS_REQUIRED_20261216.md` |
| A1.2 admission impact update | `docs/reviews/A1_2_ADMISSION_IMPACT_UPDATE_ADR_059_REVIEW_20261216.md` |
| Source manifest | `docs/reviews/ADR_M2_059_REVIEW_SOURCE_MANIFEST_20261216.md` |
| Evidence index | `docs/reviews/ADR_M2_059_REVIEW_EVIDENCE_INDEX_20261216.md` |
| Minimal reconstructed candidate | `docs/reviews/ADR_M2_059_v0_3_0_REVIEW_CANDIDATE_20261216.md` |
| Exact before/after unified diff | `docs/reviews/ADR_M2_059_v0_2_1_TO_v0_3_0_REVIEW_CANDIDATE_20261216.diff` |

## Validation

- ADR-059 v0.2.1 SHA-256 recomputed and equals
  `d521ca0c3dfb0f0763a2bc794aa84ac371d1cf7b268e3bfbe775518f0c816268`.
- Source hash verification: all cited source hashes matched; the full table is
  in `docs/reviews/ADR_M2_059_REVIEW_20261216_EVIDENCE/`.
- Candidate-vs-base diff and source boundaries checked by local script;
  no official baseline file was modified.
- No SQLite backup, restore, migration, BK test, lock, handle check, or
  implementation was executed.

**Stop:** this is a review/recommendation package for ChatGPT independent
review. It does not accept ADR-059, does not land the candidate, and does not
authorize A1.2.
