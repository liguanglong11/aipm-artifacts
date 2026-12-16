# HD-02 v0.5.1 P1 Correction — Normative Consistency Report

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

## 1. Scope

This is a P1-only correction of the v0.5.0 candidate and its WAL 1.2.0
companion. It examines only:

- `ADR_M2_059_v0_5_1_REVIEW_CANDIDATE_20261216.md` §8.2 O5-N3.1
- `WAL_BACKUP_SPEC_1_2_1_REVIEW_CANDIDATE_20261216.md` §2.12.9
- `HD_02_V0_5_1_CRASH_POINT_FAILURE_MODE_MATRIX_20261216.md` §4 and §4.1
- the integrated `HD_02_O5_CRASH_POINT_MATRIX_20261216.md` (R2 B03A repair)
- `HD_02_V0_5_1_OPEN_ITEM_REGISTER_20261216.md`

Prior v0.5.0 scope, reviewers and accepted decisions are unchanged.

## 2. Result

**PASS at documentation-consistency level for the P1 correction.** The new
boundary is aligned across the ADR, WAL and crash matrix: each requires an
independently verifiable, retained and traceable record proving that the open
attempt actually occurred and was denied by the HD-03 exclusion, that the
HD-03 exclusion continuously covered the relevant operation window including
fingerprint/publication/durability verification, and that DB/WAL/SHM saw no
change. Each makes proof conditional on an established HD-03/HD-04 evidence
capability, preserves HD-03/HD-04 as OPEN, and says B03A is not an independent
exception to the HD-03 Exclusive Reseal Window.

The integrated repaired matrix is the exact R2-B03A repair file at candidate
path `aipm/reviews/HD_02_O5_ACCEPTED_POLICY_P1_FIX_20261216/HD_02_O5_CRASH_POINT_MATRIX_20261216.md`:
source commit `bc58b1164441205b5dae5cc5d20c02d647b92a3a`, SHA-256
`df127adc710794a0729b9bcfb129f7cbf32520c74d3316b66c6430cf84d5c064`.
The v0.5.1 crash matrix §4 now names that path, source commit and SHA, and
§4.1 states the B03A evidence boundary. No current candidate text relies on a
bare filename alone for this matrix. The previous review branch and the
previous candidate package remain unchanged.

M1–M6 clause lines, O5-N1–N6 substance, state vocabulary and prior 19-check
conclusions are retained. No unrelated normative change is introduced.
HD-03, HD-04, O1/O2/O3/O4/O6, A1 dependencies and all other OPEN items remain
OPEN; this correction does not create new permission, acceptance or landing.
