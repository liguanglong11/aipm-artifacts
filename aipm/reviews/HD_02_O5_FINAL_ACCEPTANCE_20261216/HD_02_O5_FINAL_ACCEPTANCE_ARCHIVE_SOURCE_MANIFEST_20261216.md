# HD-02-O5 P1 Fix — Final Acceptance Archive Source Manifest

> **ACCEPTED: DOCUMENT CANDIDATES ONLY — NOT LANDED — NOT EFFECTIVE AS A FORMAL RELEASE**

Date: 2026-12-16 (Asia/Shanghai)
Revision: **1.1-correction** (2026-12-17)

> **2026-12-17 correction:** clarifies inventory scope and path context
> following the AIPM-20261217-09 review. It does not change the
> 2026-12-16 Human decision, acceptance status, candidate content or O5
> boundaries.

## 1. Decision and archive anchors

| Anchor | Value |
| --- | --- |
| Decision authority | Human |
| Decision date | 2026-12-16 (Asia/Shanghai) |
| Decision source | direct Human decision message: "HD-02-O5 P1 Fix — Human Final Acceptance Decision" |
| Decision record | `HD_02_O5_P1_FIX_HUMAN_FINAL_ACCEPTANCE_DECISION_RECORD_20261216.md`, record version 1.0 — final |
| Accepted review branch | `review-aipm-hd02-o5-p1-fix-20261216` |
| Accepted artifact head | `58789a990ea73c7fcb52e4fe5a4ea79016d94d34` |
| Candidate path | `aipm/reviews/HD_02_O5_ACCEPTED_POLICY_P1_FIX_20261216/` |
| Predecessor accepted-policy head | `681380bbc66ef87615c226027e364cb06ad22e5c` |
| Archive review branch | `review-aipm-hd02-o5-final-acceptance-archive-20261216` |
| Source main | `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182` (unchanged) |
| Artifact main | `e1f535d2ead62532a37300e24c160a1ea94bae7f` (unchanged) |

### 1.1 Path context

- Paths beginning with `docs/reviews/` identify the **AIPM source repository**
  checkout (source main `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182`);
  they are LOCAL_ONLY source locations, not paths in the artifact repository.
- The accepted P1 package is in the artifact repository at accepted artifact
  head `58789a990ea73c7fcb52e4fe5a4ea79016d94d34`:
  `aipm/reviews/HD_02_O5_ACCEPTED_POLICY_P1_FIX_20261216/`.
- The final acceptance archive is in the artifact repository at
  `aipm/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216/` on archive review branch
  `review-aipm-hd02-o5-final-acceptance-archive-20261216`.
- The artifact branch has no `docs/reviews/` directory. Its archived evidence
  is `aipm/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216/HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE.zip`;
  the paths inside that ZIP are ZIP-internal paths (see Archive README).

## 2. Accepted candidate artifacts

**Scope:** the six rows below are the **core candidate inventory**, not the
complete accepted P1 package. The complete 18-file package inventory follows
in §2.1.

| File in accepted candidate path | Artifact commit | SHA-256 |
| --- | --- | --- |
| `ADR_M2_059_v0_5_1_REVIEW_CANDIDATE_20261216.md` | `c5a1e0f97ed73e635930338deec363b8e96b681b` | `33d81a1e54ed94acff7d1124a1932f5fff2a8a56dca941b3bc676749ec88ec47` |
| `WAL_BACKUP_SPEC_1_2_1_REVIEW_CANDIDATE_20261216.md` | `1b18df32b4a27056994fd63e2762f50590ce40e0` | `5e55abf2f3cca4d0ae804e6860a9970fbaef8d04b60b5dffd2299974737f10d2` |
| `HD_02_V0_5_1_CRASH_POINT_FAILURE_MODE_MATRIX_20261216.md` | `51ab9c87e6035fe336a6e496b7b1eb17eb87dbea` | `301773d051e422f817702d45bf5221d410ea8f5a540261ff8b620f28c7c1a04c` |
| `HD_02_O5_CRASH_POINT_MATRIX_20261216.md` | `9cde9b553ff61d4c93e3f9ecb1ff97ff07448eab` | `df127adc710794a0729b9bcfb129f7cbf32520c74d3316b66c6430cf84d5c064` |
| `HD_02_O5_P1_FIX_README_20261216.md` | `c40ff0f9e9a17c5f09114463787cf5eee7d93cef` | `bc54719b5e81beb904228b6baa12496c3fa3cd10da912610c10370f73c3de7a5` |
| `HD_02_O5_P1_FIX_SOURCE_MANIFEST_20261216.md` | `2b61d100b0c8aec467c1eb8625031ab6a911682c` | `408b402c282395ad21e68c8239dcd829e7ff6ffe5660173a4faf2791b53a33e0` |

### 2.1 Complete accepted P1 package inventory (18 files)

All 18 files exist at accepted artifact head
`58789a990ea73c7fcb52e4fe5a4ea79016d94d34` under
`aipm/reviews/HD_02_O5_ACCEPTED_POLICY_P1_FIX_20261216/`. Paths below are
relative to that candidate path. SHA-256 values were recomputed from that
fixed Git tree on 2026-12-17 and match the package `SHA256SUMS` for its 17
listed files.

| File | SHA-256 |
| --- | --- |
| `ADR_M2_059_v0_5_0_TO_v0_5_1_P1_FIX_20261216.diff` | `238230d2f7fcff6f307c42825dc54a9dfaf356334c7f57ccbe7d2ae85d44cad9` |
| `ADR_M2_059_v0_5_1_REVIEW_CANDIDATE_20261216.md` | `33d81a1e54ed94acff7d1124a1932f5fff2a8a56dca941b3bc676749ec88ec47` |
| `HD_02_O5_CRASH_POINT_MATRIX_20261216.md` | `df127adc710794a0729b9bcfb129f7cbf32520c74d3316b66c6430cf84d5c064` |
| `HD_02_O5_P1_FIX_20261216_EVIDENCE.zip` | `c3b6665a9b79549edcdde890b5ef3c75c31edd8f39a31ccb0ff6cb7dc926b968` |
| `HD_02_O5_P1_FIX_CHANGE_RECORD_20261216.md` | `b3fbb599df4004bccd92e7860dc3b8a41c23a62b1f730f1c7bef7acad38164bc` |
| `HD_02_O5_P1_FIX_README_20261216.md` | `bc54719b5e81beb904228b6baa12496c3fa3cd10da912610c10370f73c3de7a5` |
| `HD_02_O5_P1_FIX_SOURCE_MANIFEST_20261216.md` | `408b402c282395ad21e68c8239dcd829e7ff6ffe5660173a4faf2791b53a33e0` |
| `HD_02_V0_5_0_TO_v0_5_1_CRASH_POINT_FAILURE_MODE_MATRIX_20261216.diff` | `2cb255a18eb178534c878d04174e33bf20af945c479fbc9fc92fa23af3e1b7b6` |
| `HD_02_V0_5_1_CRASH_POINT_FAILURE_MODE_MATRIX_20261216.md` | `301773d051e422f817702d45bf5221d410ea8f5a540261ff8b620f28c7c1a04c` |
| `HD_02_V0_5_1_NORMATIVE_CROSS_REFERENCE_AND_CONSISTENCY_20261216.md` | `e871309a3fa850de9723067e4c6509aa94b601fa494f24b33f47db140615d4b8` |
| `HD_02_V0_5_1_OPEN_ITEM_REGISTER_20261216.md` | `39066bb0d68cc84e305e08aa3d831ca4002e1583b3bf4e7776dde8e53f5186cd` |
| `HD_02_V0_5_1_VALIDATION_AND_LIMITATIONS_20261216.md` | `0ab579d55d26765127e5fe89ce511ea7b94b17241c145faebd223c48335e1f78` |
| `README.md` | `bc54719b5e81beb904228b6baa12496c3fa3cd10da912610c10370f73c3de7a5` |
| `SHA256SUMS` | `f1e0289584f20be391a96d2891a310cdee6c70a609e8082aec54462af38269f8` |
| `WAL_BACKUP_SPEC_1_2_0_TO_1_2_1_P1_FIX_20261216.diff` | `4beda71d8c0b9c45580ba0f9beb7a262a8e5bda0eaefb02e300ed5af9508cbbe` |
| `WAL_BACKUP_SPEC_1_2_1_REVIEW_CANDIDATE_20261216.md` | `5e55abf2f3cca4d0ae804e6860a9970fbaef8d04b60b5dffd2299974737f10d2` |
| `hd02_o5_p1_fix_candidate_hashes.tsv` | `03ea28c7a48a18e224b333a204c44c7aeb987f9bd0454ab4f120ac57aab9c521` |
| `hd02_o5_p1_fix_source_hashes.tsv` | `9bd1e066e4238bc2479324033dace8b15877483aa00ee6bd7b2c71391c957b0e` |

The integrated R2-B03A Crash Matrix at
`aipm/reviews/HD_02_O5_ACCEPTED_POLICY_P1_FIX_20261216/HD_02_O5_CRASH_POINT_MATRIX_20261216.md`
has source commit `bc58b1164441205b5dae5cc5d20c02d647b92a3a`, source path
`aipm/reviews/HD_02_O5_R2_B03A_ROW_REPAIR_20261216/HD_02_O5_CRASH_POINT_MATRIX_20261216.md`,
and SHA-256 `df127adc710794a0729b9bcfb129f7cbf32520c74d3316b66c6430cf84d5c064`.
The 2026-12-16 status is recorded by the acceptance decision record and the
`HD_02_O5_FINAL_ACCEPTANCE_STATUS_INDEX_20261216.md`; prior candidate banners
remain historical snapshots.

## 3. Prior acceptance record (unchanged)

- `docs/reviews/HD_02_O5_ACCEPTED_DECISIONS_RECORD_20261216.md`
  — Human acceptance of HD-02-O5-N1..N6 (design policy only);
  SHA-256 `bf8bf7e0121c99b23ab6b3bc2903724e3444b6a7bed480707afe5b1ff6e1a69f`.
- The 2026-12-16 P1 review branch, its artifact head and prior candidate files
  were not modified by this archive. This archive adds the acceptance record,
  status index, README, this manifest, validation record and evidence files.
- No code, database, tests, official specification, Manifest or main branch
  was changed. No Landing, merge, tag, PR or implementation occurred.
