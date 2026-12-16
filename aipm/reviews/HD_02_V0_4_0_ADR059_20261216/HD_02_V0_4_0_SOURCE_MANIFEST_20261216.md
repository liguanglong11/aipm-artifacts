# HD-02 v0.4.0 Integration — Source Manifest

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

## 1. Branch and predecessor anchors

| Anchor | Value |
| --- | --- |
| Integration review branch | `review-aipm-hd02-adr059-v0-4-0-20261216` |
| R2 predecessor commit | `0597a2558980c51394d8f75c798dccf87ff84e39` |
| R2 predecessor artifact branch | `review-aipm-hd02-technical-decision-r2-20261216` |
| R2 predecessor artifact head | `3f42a46978bb33c3b902646131a853e4ad3f0497` |
| R2 base (original HD-02 research) | `357a180935c8b033e39dda7162a4541026961db0` |
| Local main | `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182` |
| Artifacts main (last observed) | `e1f535d2ead62532a37300e24c160a1ea94bae7f` |
| Prior v0.3.1 review candidate | `docs/reviews/ADR_M2_059_v0_3_1_REVIEW_CANDIDATE_20261216.md` |
| Effective official ADR | `docs/adr/ADR-M2-059.md` v0.2.1 |
| Effective WAL spec | `docs/WAL_BACKUP_SPEC.md` v1.0.0 |

## 2. Verified input source hashes

| Source | Version | SHA-256 |
| --- | --- | --- |
| `docs/WAL_BACKUP_SPEC.md` | 1.0.0 | `0dbf67a1a63d94b2f47ef769e33666316bd4060b6e7667e2191a1020137fc38d` |
| `docs/adr/ADR-M2-059.md` | 0.2.1 | `d521ca0c3dfb0f0763a2bc794aa84ac371d1cf7b268e3bfbe775518f0c816268` |
| `docs/reviews/ADR_M2_059_v0_3_1_REVIEW_CANDIDATE_20261216.md` | 0.3.1-review-candidate | `323c320a28fc9becbc435844094a28ce89aa66290567326946079e1808754f62` |
| `docs/ISOLATION_AND_LOCK_SPEC.md` | 1.0.2 | `8fa2f36d1426ce2032a377a1ea124eb317eff61a772c0c59aa35bd548f9850da` |
| `docs/reviews/ISOLATION_AND_LOCK_SPEC_1_0_3_CANDIDATE_20261216.md` | 1.0.3-review-candidate | `93e48e16fd8af45bac5eef78fa7db200e946fb021cf12b992cb5bc640f565022` |
| `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` | 0.4.5 | `319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500` |
| `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` | 1.2.7 | `521eb175c489577940a1e228c12e9ca54c1cd259a5b451bf04e8403ae4c17590` |
| `docs/reviews/ADR_064_FINAL_REVISED_CANDIDATE.md` | final revised candidate | `22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f` |
| `docs/reviews/ADR_065_REVISION_CANDIDATE_20261216.md` | 0.3.0-review-candidate | `59a6128e19b19d45592309c01edfaebd5f189e786830e5e115f8381ef75afde3` |
| `docs/reviews/HD_02_TECHNICAL_DECISION_REPORT_20261216.md` | R2 corrected | `5fbe9c94189ffa9cf03a63d06fcb0a4aef9e8701428c208c7716246217b9ad8c` |
| `docs/reviews/HD_02_R2_CORRECTION_SUMMARY_20261216.md` | R2 | `9593163b4813e25a5ce1e831b752ecd2d0ac244c0df1747287fe57953127a1bf` |

`HD_02_V0_4_0_INTEGRATION_20261216_EVIDENCE/hd02_v0_4_0_source_hashes.tsv`
contains path/expected/computed/match for this input set. All 11 matched
when verified; no official input was changed during preparation.

## 3. Candidate outputs and hashes

The complete SHA-256 list for all new/modified review candidates and
supporting artifacts is
`HD_02_V0_4_0_INTEGRATION_20261216_EVIDENCE/hd02_v0_4_0_candidate_hashes.tsv`.

Primary candidate files:

- `ADR_M2_059_v0_4_0_REVIEW_CANDIDATE_20261216.md`
- `WAL_BACKUP_SPEC_1_1_0_REVIEW_CANDIDATE_20261216.md`

Exact predecessor diffs:

- `ADR_M2_059_v0_3_1_TO_v0_4_0_REVIEW_CANDIDATE_20261216.diff`
- `WAL_BACKUP_SPEC_1_0_0_TO_1_1_0_REVIEW_CANDIDATE_20261216.diff`

Supporting review candidates: accepted-decision record, traceability matrix,
state machine, crash matrix, OPEN register, consistency report,
validation/limitations, review README, and evidence directory.

## 4. Boundary statement

No official ADR, spec, plan, Manifest, acceptance record or A1.1 baseline
was edited. No implementation, SQLite operation, backup/restore, migration,
lock, handle, BK/LL execution or A1.2 work was performed. These candidates
are not effective until a separate governed acceptance/landing path is
completed.
