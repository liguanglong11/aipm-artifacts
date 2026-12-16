# HD-02-O5 P1 Corrective Review Candidate — README

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

This is a **minimal P1 documentation correction** to the accepted-policy
O5 candidate at branch `review-aipm-hd02-o5-accepted-policy-20261216`
(artifact head `681380bbc66ef87615c226027e364cb06ad22e5c`). The prior branch,
prior candidate files and prior evidence remain unchanged.

## What this correction changes

1. Adds B03A evidence boundary clauses:
   ADR v0.5.1 §8.2 **O5-N3.1**, WAL 1.2.1 §2.12.9, Crash Matrix v0.5.1 §4.1.
   They require an independently verifiable, retained and traceable record
   showing the attempt occurred, the HD-03 exclusion continuously covered the
   relevant operation window, and there was no DB/WAL/SHM side effect. If
   HD-03/HD-04 is unimplemented or unverified, or the required evidence
   capability is not established, B03A may not be used. B03A is not an
   independent HD-03 exception.
2. Incorporates the repaired R2-B03A crash matrix into this candidate package
   as `HD_02_O5_CRASH_POINT_MATRIX_20261216.md`, byte-identical to source
   commit `bc58...` / SHA-256 `df127...`; v0.5.1 Crash Matrix §4 cites the
   package path, commit and SHA.
3. Updates only the affected consistency report, validation report,
   OPEN-item register, source manifest and this index.

## Files for review

- `ADR_M2_059_v0_5_1_REVIEW_CANDIDATE_20261216.md` — ADR candidate with O5-N3.1
- `WAL_BACKUP_SPEC_1_2_1_REVIEW_CANDIDATE_20261216.md` — WAL candidate with §2.12.9
- `HD_02_V0_5_1_CRASH_POINT_FAILURE_MODE_MATRIX_20261216.md` — §4/§4.1 update
- `HD_02_O5_CRASH_POINT_MATRIX_20261216.md` — integrated repaired R2 matrix
- `HD_02_V0_5_1_NORMATIVE_CROSS_REFERENCE_AND_CONSISTENCY_20261216.md`
- `HD_02_V0_5_1_VALIDATION_AND_LIMITATIONS_20261216.md`
- `HD_02_V0_5_1_OPEN_ITEM_REGISTER_20261216.md`
- `HD_02_O5_P1_FIX_CHANGE_RECORD_20261216.md`
- `HD_02_O5_P1_FIX_SOURCE_MANIFEST_20261216.md`
- `HD_02_O5_P1_FIX_20261216_EVIDENCE/`
- `ADR_M2_059_v0_5_0_TO_v0_5_1_P1_FIX_20261216.diff`
- `WAL_BACKUP_SPEC_1_2_0_TO_1_2_1_P1_FIX_20261216.diff`
- `HD_02_V0_5_0_TO_v0_5_1_CRASH_POINT_FAILURE_MODE_MATRIX_20261216.diff`

## Status boundary

HD-03 (including B03A proof/capability evidence and lock design), HD-04,
HD-02-O1/O2/O3/O4/O6 and A1 dependencies remain OPEN. Automatic reseal is
unavailable until HD-03 is implemented and verified. No implementation,
SQLite operation, BK/LL/E-10 test, A1.2 work, acceptance or landing occurred.
The prior v0.5.0 documents and evidence remain the historical reference.
