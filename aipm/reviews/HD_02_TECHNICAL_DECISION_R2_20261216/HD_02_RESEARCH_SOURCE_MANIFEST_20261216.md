# HD-02 Technical Decision Research — Source Manifest

> **RESEARCH CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

**R2 focused correction:** this is the corrected branch
`review-aipm-hd02-technical-decision-r2-20261216`, based on the published
technical research commit `357a180935c8b033e39dda7162a4541026961db0`.
The predecessor artifact is on
`review-aipm-hd02-technical-decision-20261216` at head
`09789128499447bf3e50e6a225c9f2f3484e1e0a`; its document hashes are in
`HD_02_TECHNICAL_DECISION_20261216_EVIDENCE/hd02_r2_predecessor_hashes.tsv`.

## 1. Local commit anchors

| Anchor | Value |
| --- | --- |
| Local research branch | `review-aipm-hd02-technical-decision-20261216` |
| R2 correction branch | `review-aipm-hd02-technical-decision-r2-20261216` |
| R2 predecessor commit | `357a180935c8b033e39dda7162a4541026961db0` |
| Predecessor artifact branch | `review-aipm-hd02-technical-decision-20261216` |
| Predecessor artifact head | `09789128499447bf3e50e6a225c9f2f3484e1e0a` |
| Source snapshot commit | `5fed71d7e2a1a088ad86172e7a39c8186069390f` |
| Parent review commit | `ef130bb8601f5fd621751b95ef4314cdf90e6287` |
| Accepted A1.1 code candidate | `60b8af773db9bb219df82494e69d45b68912a092` |
| Accepted A1.1 review-record head | `a88c582f5b48f7e21623cc2923d13bc30811a4aa` |
| Local main | `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182` |
| Prior v0.3.1 artifact branch head | `7d34ee88f38959da02bdf4f761f610e8d4ddc594` |
| Artifacts main (last observed) | `e1f535d2ead62532a37300e24c160a1ea94bae7f` |

## 2. Internal AIPM sources

| Role | Path | Version | SHA-256 |
| --- | --- | --- | --- |
| Official ADR under review | `docs/adr/ADR-M2-059.md` | 0.2.1 | `d521ca0c3dfb0f0763a2bc794aa84ac371d1cf7b268e3bfbe775518f0c816268` |
| Current requirement candidate | `docs/reviews/ADR_M2_059_v0_3_1_REVIEW_CANDIDATE_20261216.md` | 0.3.1-review-candidate | `323c320a28fc9becbc435844094a28ce89aa66290567326946079e1808754f62` |
| Previous candidate | `docs/reviews/ADR_M2_059_v0_3_0_REVIEW_CANDIDATE_20261216.md` | 0.3.0-review-candidate | `87d43bef1057c950417f79e29d5af2bbd2e635a02d98fb8cbba2b9b43027a724` |
| Official WAL backup spec | `docs/WAL_BACKUP_SPEC.md` | 1.0.0 | `0dbf67a1a63d94b2f47ef769e33666316bd4060b6e7667e2191a1020137fc38d` |
| Official ISOLATION spec | `docs/ISOLATION_AND_LOCK_SPEC.md` | 1.0.2 | `8fa2f36d1426ce2032a377a1ea124eb317eff61a772c0c59aa35bd548f9850da` |
| Reviewed ISOLATION candidate | `docs/reviews/ISOLATION_AND_LOCK_SPEC_1_0_3_CANDIDATE_20261216.md` | 1.0.3-review-candidate | `93e48e16fd8af45bac5eef78fa7db200e946fb021cf12b992cb5bc640f565022` |
| Official A1 Plan | `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` | 0.4.5 | `319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500` |
| ADR-064 D16 accepted policy source | `docs/reviews/ADR_064_FINAL_REVISED_CANDIDATE.md` | final revised candidate | `22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f` |
| ADR-065 accepted design candidate | `docs/reviews/ADR_065_REVISION_CANDIDATE_20261216.md` | 0.3.0-review-candidate | `59a6128e19b19d45592309c01edfaebd5f189e786830e5e115f8381ef75afde3` |
| Effective Manifest | `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` | 1.2.7 | `521eb175c489577940a1e228c12e9ca54c1cd259a5b451bf04e8403ae4c17590` |
| A1.1 implementation report | `docs/reviews/A1_1_IMPLEMENTATION_REPORT_20261216.md` | 2026-12-16 | `57df93b5fe92b36ea58273054b719d5594e71fafc58adae2e0e2dbeae5412c0a` |
| ADR-059 deferral record | `docs/A1_G3_REMAINING_ADR_DEFERRED_HUMAN_DECISION_RECORD_20261215.md` | 2026-12-15 | `e5c3c71685cd02fae47d27d405f8fa0300ee6e999b13544449265767d886c3f5` |

These are the exact baseline/candidate states used. The accepted design
decisions (ADR-065 v0.3.0 content, doctor-lock errata, alignment review) are
**not** effective baseline changes: ISOLATION 1.0.2, WAL_BACKUP_SPEC 1.0.0,
A1 Plan 0.4.5, Manifest 1.2.7 and official ADR-059 v0.2.1 were not edited.

## 3. External sources

External documentation is cited by exact URL, page title, page date/version,
quoted wording and retrieval date in
`HD_02_RESEARCH_SOURCE_REFERENCES_20261216.md`. It was accessed on
2026-12-16. No external document is an AIPM governance decision.

## 4. Research candidate outputs

The all-output SHA-256 list is
`docs/reviews/HD_02_TECHNICAL_DECISION_20261216_EVIDENCE/hd02_candidate_hashes.tsv`;
source-hash verification is
`.../hd02_source_hash_verification.tsv`.

R2 correction outputs include
`HD_02_R2_CORRECTION_SUMMARY_20261216.md`,
`HD_02_R2_CORRECTIONS.diff`, and the R2 validation/source-hash records
under the same evidence directory.

No official ADR, spec, plan, Manifest, acceptance record or A1.1 baseline
was modified. No implementation, backup, restore, SQLite operation,
migration, lock, handle check, BK/LL test or A1.2 work was executed.
