# HD-02 v0.5.0 Accepted-O5 Integration — Source Manifest

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

## 1. Branch and predecessor anchors

| Anchor | Value |
| --- | --- |
| Successor review branch | `review-aipm-hd02-o5-accepted-policy-20261216` |
| Local predecessor commit | `df2d10a899e81ceb583c0f05d14d56674e0cf1d2` |
| Artifact base (B03A row-repair head) | `0a15a67d2b50efbbaf5ffaf0e21988768549b3c8` |
| O5 R2 research branch | `review-aipm-hd02-o5-r2-20261216` @ `25ab63bd638617b494d735e866621312aab36017` |
| O5 R2 crash-matrix branch | `review-aipm-hd02-o5-r2-crash-matrix-20261216` @ `085416c9e1f4d06d8c5d2a62d1a11ebc160cb512` |
| B03A row-repair branch | `review-aipm-hd02-o5-r2-b03a-row-repair-20261216` @ `0a15a67d2b50efbbaf5ffaf0e21988768549b3c8` |
| ADR v0.4 candidate branch | `review-aipm-hd02-adr059-v0-4-0-20261216` @ `de941e13e9e25195d72ab061207072a750f9aacd` |
| Source local main | `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182` |
| Artifact main (last observed) | `e1f535d2ead62532a37300e24c160a1ea94bae7f` |
| Effective official ADR | `docs/adr/ADR-M2-059.md` v0.2.1 |
| Effective official WAL spec | `docs/WAL_BACKUP_SPEC.md` v1.0.0 |
| Effective Manifest | `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` 1.2.7 |

Historical branches and files were not modified. The successor branch is new
and is based on the latest O5-complete predecessor commit shown above.

## 2. Verified input source hashes

`HD_02_V0_5_0_INTEGRATION_20261216_EVIDENCE/hd02_v0_5_0_source_hashes.tsv`
lists path and SHA-256 for 18 verified inputs: official baseline documents,
the v0.4.0/v1.1.0 predecessor candidates, the O5 R2 semantics/HD-03/WAL
clarifications, the final R2 crash matrix, the accepted decision material
predecessors, and the v0.4.0 state/crash/OPEN support documents. The source
hashes were recorded from the working tree and the official baseline hashes
(ADR `d521…`, WAL `0dbf…`, Manifest `521e…`) are unchanged from the prior
v0.4.0 integration record.

## 3. Candidate outputs and hashes

The complete SHA-256 list for all new successor candidates and evidence is
`HD_02_V0_5_0_INTEGRATION_20261216_EVIDENCE/hd02_v0_5_0_candidate_hashes.tsv`.

Primary successors:

- `ADR_M2_059_v0_5_0_REVIEW_CANDIDATE_20261216.md`
- `WAL_BACKUP_SPEC_1_2_0_REVIEW_CANDIDATE_20261216.md`

Exact predecessor diffs:

- `ADR_M2_059_v0_4_0_TO_v0_5_0_REVIEW_CANDIDATE_20261216.diff`
- `WAL_BACKUP_SPEC_1_1_0_TO_1_2_0_REVIEW_CANDIDATE_20261216.diff`

Supporting review candidates: O5 accepted-decision record, O5-N1–N6
traceability matrix, v0.5.0 state machine, v0.5.0 crash matrix, v0.5.0
OPEN-item register, normative consistency report, validation/limitations,
change record, this manifest, and the review-package README.

## 4. Boundary statement

No official ADR, WAL spec, Manifest, ISOLATION, A1 Plan, source description
or implementation was edited. No implementation, SQLite operation,
backup/restore, migration/schema change, lock, handle, BK/LL/E-10 test or
A1.2 work was performed. The successor candidates are not effective until a
separate governed acceptance/landing path is completed.
