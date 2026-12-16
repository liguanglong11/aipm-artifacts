# HD-02-O5 Focused Research — Source Manifest

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

**R2 minimal clarification:** revised on branch
`review-aipm-hd02-o5-r2-20261216`, based on O5 predecessor commit
`82e72d7eb232ebfdc35bff7a3031f0f8035d675f`. It preserves the original O5
package as predecessor and adds only the O5-N5, HD-03 dependency and WAL
clarification plus the associated artifacts/diffs.

## Flagship anchors

| Anchor | Value |
| --- | --- |
| O5 research branch | `review-aipm-hd02-o5-20261216` |
| O5 R2 review branch | `review-aipm-hd02-o5-r2-20261216` |
| O5 predecessor commit | `82e72d7eb232ebfdc35bff7a3031f0f8035d675f` |
| O5 predecessor artifact head | `8aa8a70ebfb86af7d95d1582ca241cae301dceda` |
| Predecessor integration commit | `916846b790cdfa9792da74f370de36e77a66e9fe` |
| Predecessor integration branch | `review-aipm-hd02-adr059-v0-4-0-20261216` |
| Predecessor artifact head | `de941e13e9e25195d72ab061207072a750f9aacd` |
| Local main | `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182` |
| Artifact main (last observed) | `e1f535d2ead62532a37300e24c160a1ea94bae7f` |
| Accepted-decision source | `HD_02_V0_4_0_ACCEPTED_DECISIONS_RECORD_20261216.md` |
| ADR candidate inspected | `ADR_M2_059_v0_4_0_REVIEW_CANDIDATE_20261216.md` |
| WAL candidate inspected | `WAL_BACKUP_SPEC_1_1_0_REVIEW_CANDIDATE_20261216.md` |

## Input hashes (verified before drafting)

| Input | SHA-256 |
| --- | --- |
| `docs/WAL_BACKUP_SPEC.md` v1.0.0 | `0dbf67a1a63d94b2f47ef769e33666316bd4060b6e7667e2191a1020137fc38d` |
| `docs/adr/ADR-M2-059.md` v0.2.1 | `d521ca0c3dfb0f0763a2bc794aa84ac371d1cf7b268e3bfbe775518f0c816268` |
| `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` v1.2.7 | `521eb175c489577940a1e228c12e9ca54c1cd259a5b451bf04e8403ae4c17590` |
| `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` v0.4.5 | `319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500` |
| `docs/ISOLATION_AND_LOCK_SPEC.md` v1.0.2 | `8fa2f36d1426ce2032a377a1ea124eb317eff61a772c0c59aa35bd548f9850da` |
| `docs/reviews/ADR_M2_059_v0_4_0_REVIEW_CANDIDATE_20261216.md` | `68097a4e7bcc8e2648e2217f5f4fd1d550574c3dba8fff39c454bd0a51775659` |
| `docs/reviews/WAL_BACKUP_SPEC_1_1_0_REVIEW_CANDIDATE_20261216.md` | `3bbde50dea51ff12a7cfda9a43993d3f890a2eb39fce51ded383b922faf007b4` |
| `docs/reviews/HD_02_V0_4_0_OPEN_ITEM_REGISTER_20261216.md` | `e649d510085f81efa67887cbb91b30c6e8d159b29e244ae5bbad8b3f3e4c4245` |

The input verification table is
`HD_02_O5_20261216_EVIDENCE/hd02_o5_source_hashes.tsv` and was rechecked
unchanged for R2. The existing candidate documents and official sources were
not modified.

## Candidate outputs

O5 research artifacts (new in this package):

- `HD_02_O5_TECHNICAL_DECISION_REPORT_20261216.md`
- `HD_02_O5_CRASH_POINT_MATRIX_20261216.md`
- `HD_02_O5_ADR_WAL_CHANGE_PROPOSAL_20261216.md`
- `HD_02_O5_NEW_DECISIONS_AND_TRACEABILITY_20261216.md`
- `HD_02_O5_SOURCE_REFERENCES_20261216.md`
- `HD_02_O5_VALIDATION_AND_LIMITATIONS_20261216.md`
- `HD_02_O5_REVIEW_PACKAGE_README_20261216.md`
- this manifest.

**R2 additions/changes** (same top-level directory):

- `HD_02_O5_R2_N5_GENERATION_SEMANTICS_20261216.md`
- `HD_02_O5_R2_HD03_EXCLUSIVITY_DEPENDENCY_20261216.md`
- `HD_02_O5_R2_WAL_SIDECAR_CONSISTENCY_20261216.md`
- `HD_02_O5_OPEN_ITEM_REGISTER_20261216.md`
- `HD_02_O5_R2_CORRECTION_SUMMARY_20261216.md`
- `HD_02_O5_R2_CORRECTIONS.diff`
- the updated O5 report/crash/change proposal/decisions/source refs/README/validation/manifest.

The full SHA-256 list is
`HD_02_O5_20261216_EVIDENCE/hd02_o5_candidate_hashes.tsv`.

## Boundary

No official ADR/spec/Manifest/baseline was edited. No code, database, SQLite
operation, backup/restore, lock, handle, BK-01..06, LL or E-10 execution
occurred. No candidate acceptance or implementation authorization is implied.
