# ADR-M2-059 v0.3.1 — Source and Hash Manifest

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

## 1. Commit anchors / source snapshot

| Anchor | Value |
| --- | --- |
| Local review branch | `review-adr-m2-059-v0-3-1-20261216` |
| Source snapshot commit | `ef130bb8601f5fd621751b95ef4314cdf90e6287` |
| Earlier v0.3.0 review commit | `ef130bb8601f5fd621751b95ef4314cdf90e6287` |
| Prior parent | `0cea80f8e29c5bcd520d5edbf02b7902b5df9e6a` |
| Accepted A1.1 code candidate | `60b8af773db9bb219df82494e69d45b68912a092` |
| Accepted A1.1 review-record head | `a88c582f5b48f7e21623cc2923d13bc30811a4aa` |
| Local main | `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182` |
| Prior v0.3.0 artifact branch head | `263c946bbf80e7723e843a708cfb5daed586d0d6` |
| Artifacts main (observed last) | `e1f535d2ead62532a37300e24c160a1ea94bae7f` |

## 2. Immutable inputs for the revision

| Role | Path | Version | SHA-256 |
| --- | --- | --- | --- |
| Immediate predecessor candidate | `docs/reviews/ADR_M2_059_v0_3_0_REVIEW_CANDIDATE_20261216.md` | 0.3.0-review-candidate | `87d43bef1057c950417f79e29d5af2bbd2e635a02d98fb8cbba2b9b43027a724` |
| ADR under revision | `docs/adr/ADR-M2-059.md` | 0.2.1 official | `d521ca0c3dfb0f0763a2bc794aa84ac371d1cf7b268e3bfbe775518f0c816268` |
| Deferral record | `docs/A1_G3_REMAINING_ADR_DEFERRED_HUMAN_DECISION_RECORD_20261215.md` | 2026-12-15 | `e5c3c71685cd02fae47d27d405f8fa0300ee6e999b13544449265767d886c3f5` |
| A1 Plan | `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` | 0.4.5 | `319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500` |
| WAL backup/restore authority | `docs/WAL_BACKUP_SPEC.md` | 1.0.0 | `0dbf67a1a63d94b2f47ef769e33666316bd4060b6e7667e2191a1020137fc38d` |
| Isolation/lock authority | `docs/ISOLATION_AND_LOCK_SPEC.md` | 1.0.2 | `8fa2f36d1426ce2032a377a1ea124eb317eff61a772c0c59aa35bd548f9850da` |
| Migration state authority | `docs/MIGRATION_ARCHITECTURE_SPEC.md` | 1.0.1 | `924ba0fa2f69e76f2eb9ba53c3f697cf9bd246022de37d7b5feb61bcf2907fee` |
| ADR-064 D16 policy source | `docs/reviews/ADR_064_FINAL_REVISED_CANDIDATE.md` | final revised candidate | `22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f` |
| ADR-065 accepted design candidate | `docs/reviews/ADR_065_REVISION_CANDIDATE_20261216.md` | 0.3.0-review-candidate | `59a6128e19b19d45592309c01edfaebd5f189e786830e5e115f8381ef75afde3` |
| ADR-065 deferred official | `docs/adr/ADR-M2-065.md` | 0.2.1 | `2d6de66e62d45c449ae71cb745290ad66b786210ee1ca891d95a2fb80a243b6e` |
| ISOLATION 1.0.3 review candidate | `docs/reviews/ISOLATION_AND_LOCK_SPEC_1_0_3_CANDIDATE_20261216.md` | 1.0.3-review-candidate | `93e48e16fd8af45bac5eef78fa7db200e946fb021cf12b992cb5bc640f565022` |
| Plan 0.4.6 alignment candidate | `docs/reviews/A1_PLAN_0_4_5_DOCTOR_LOCK_ALIGNMENT_CANDIDATE_20261216.md` | proposed 0.4.6-review-candidate | `6256cb5bf066dbb55dbdb1be160fa41c03a34104f1c54a3274bc6912d2a91ad0` |
| Effective Manifest | `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` | 1.2.7 | `521eb175c489577940a1e228c12e9ca54c1cd259a5b451bf04e8403ae4c17590` |

## 3. v0.3.1 candidate outputs and hash

| Candidate output | SHA-256 |
| --- | --- |
| `docs/reviews/ADR_M2_059_v0_3_1_REVIEW_CANDIDATE_20261216.md` | `323c320a28fc9becbc435844094a28ce89aa66290567326946079e1808754f62` |
| `docs/reviews/ADR_M2_059_v0_3_0_TO_v0_3_1_REVIEW_CANDIDATE_20261216.diff` | `a9ebd590f2add931d30c7e7be48a1f7b3bb493ae4c2cbb07019daec4d92ceaad` |
| `docs/reviews/ADR_M2_059_HD_02_CONFIRMED_REQUIREMENT_RECORD_20261216.md` | recorded in candidate hash manifest below |

The full expected-vs-computed source table is
`docs/reviews/ADR_M2_059_V0_3_1_20261216_EVIDENCE/a1_2_adr_059_v0_3_1_source_hash_verification.tsv`.
The candidate hash manifest is
`docs/reviews/ADR_M2_059_V0_3_1_20261216_EVIDENCE/a1_2_adr_059_v0_3_1_candidate_hashes.tsv`.

## 4. HD-02 decision provenance

The HD-02 requirement was explicitly confirmed in the direct Human request of
2026-12-16:

> The pre-restore original database must be preserved and must not be
> permanently lost, even if post-replacement validation fails or the restore
> process crashes or is interrupted.

This is a design requirement input only. No separately issued source file
exists; no official baseline, Manifest, acceptance record, or change record
was modified. The specific mechanism, rollback, staging, or recovery choice
is not decided and is recorded as HD-02-M1..M6 OPEN in v0.3.1.
