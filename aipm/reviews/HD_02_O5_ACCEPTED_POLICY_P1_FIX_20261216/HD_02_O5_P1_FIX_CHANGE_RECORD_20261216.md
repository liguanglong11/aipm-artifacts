# HD-02-O5 P1 Correction — Change Record

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

This is the minimal candidate-document repair for the two P1 gaps found by
the O5 review closure check. It is based on the P1 review branch's predecessor
`review-aipm-hd02-o5-accepted-policy-20261216` at artifact head
`681380bbc66ef87615c226027e364cb06ad22e5c` / local commit
`bbe64545f1a20865275a4e9a49cc432e3f7824d5`.

## 1. B03A evidence boundary

- **ADR-059 v0.5.1 §8.2** adds **O5-N3.1 — B03A evidence boundary** after
  O5-N3. It requires a retained, traceable, independently verifiable record
  proving the attempt occurred, the HD-03 exclusion continuously covered the
  relevant operation window, and there was no DB/WAL/SHM change. It makes
  proof conditional on an established HD-03/HD-04 evidence capability, says
  B03A is not an exception to the HD-03 Exclusive Reseal Window, and leaves
  detailed evidence mechanics OPEN.
- **WAL_BACKUP_SPEC 1.2.1 §2.12.9** adds the corresponding operational
  boundary and §2.12.8 points to it.
- **HD-02 v0.5.1 Crash Matrix §4.1** adds the same evidence boundary.
- No accepted decision, M1–M6 clause, O5-N1–N6 text, state-vocabulary row,
  acceptance requirement, A1 authorization or official norm was changed.

## 2. Crash Matrix integration

The repaired R2-B03A matrix is copied **byte-for-byte** from
`aipm/reviews/HD_02_O5_R2_B03A_ROW_REPAIR_20261216/HD_02_O5_CRASH_POINT_MATRIX_20261216.md`
at commit `bc58b1164441205b5dae5cc5d20c02d647b92a3a`, SHA-256
`df127adc710794a0729b9bcfb129f7cbf32520c74d3316b66c6430cf84d5c064`, to
`aipm/reviews/HD_02_O5_ACCEPTED_POLICY_P1_FIX_20261216/HD_02_O5_CRASH_POINT_MATRIX_20261216.md`.
The v0.5.1 crash matrix §4 now cites that exact path, source commit and
SHA-256. Its previous bare-file reference is removed. Historical branch
lineage alone is no longer the integration evidence.

## 3. Updated reports and scope

- `HD_02_V0_5_1_NORMATIVE_CROSS_REFERENCE_AND_CONSISTENCY_20261216.md`
- `HD_02_V0_5_1_VALIDATION_AND_LIMITATIONS_20261216.md`
- `HD_02_V0_5_1_OPEN_ITEM_REGISTER_20261216.md`
- this change record, P1 review index and P1 source manifest
- P1 evidence directory (document checks, source/candidate hashes)

The prior v0.5.0 documents, prior evidence and prior review branches are
unchanged and remain the historical record. No code, database, tests,
official specification, Manifest or main branch was modified.
