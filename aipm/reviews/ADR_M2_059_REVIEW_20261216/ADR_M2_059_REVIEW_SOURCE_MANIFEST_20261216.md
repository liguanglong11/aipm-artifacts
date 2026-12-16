# ADR-M2-059 Independent Re-Review — Source Manifest

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

## 1. Snapshot and commit identifiers

| Anchor | Value |
| --- | --- |
| Local review branch | `review-adr-m2-059-20261216` |
| Source snapshot commit | `0cea80f8e29c5bcd520d5edbf02b7902b5df9e6a` |
| Previous local commit | `1eb28cc8a701a81818d9c020149df5de15a13330` |
| Accepted A1.1 code candidate | `60b8af773db9bb219df82494e69d45b68912a092` |
| Accepted A1.1 review-record head | `a88c582f5b48f7e21623cc2923d13bc30811a4aa` |
| Local main | `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182` |
| Prior admission artifact branch head | `bc040ec670c26a0e994908ba4db80f9f4268ccd3` |
| Prior errata artifact branch head | `94146447d536175a4014e634d82edbe7d76ca295` |
| Prior normative-alignment artifact head | `ae9156cd34f664203e4c9bbee25ae6025fad5d39` |
| Artifacts main (observed last) | `e1f535d2ead62532a37300e24c160a1ea94bae7f` |

## 2. Primary source files (recomputed SHA-256)

| Role | Path | Version | SHA-256 |
| --- | --- | --- | --- |
| ADR under review | `docs/adr/ADR-M2-059.md` | 0.2.1 | `d521ca0c3dfb0f0763a2bc794aa84ac371d1cf7b268e3bfbe775518f0c816268` |
| Deferral Human decision | `docs/A1_G3_REMAINING_ADR_DEFERRED_HUMAN_DECISION_RECORD_20261215.md` | 2026-12-15 record | `e5c3c71685cd02fae47d27d405f8fa0300ee6e999b13544449265767d886c3f5` |
| Governing A1 Plan | `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` | 0.4.5 | `319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500` |
| WAL backup/restore authority | `docs/WAL_BACKUP_SPEC.md` | 1.0.0 | `0dbf67a1a63d94b2f47ef769e33666316bd4060b6e7667e2191a1020137fc38d` |
| Isolation/lock authority | `docs/ISOLATION_AND_LOCK_SPEC.md` | 1.0.2 | `8fa2f36d1426ce2032a377a1ea124eb317eff61a772c0c59aa35bd548f9850da` |
| Migration state/revision authority | `docs/MIGRATION_ARCHITECTURE_SPEC.md` | 1.0.1 | `924ba0fa2f69e76f2eb9ba53c3f697cf9bd246022de37d7b5feb61bcf2907fee` |
| ADR-064 D16 accepted policy source | `docs/reviews/ADR_064_FINAL_REVISED_CANDIDATE.md` | unversioned final revised candidate | `22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f` |
| ADR-064 formal candidate file | `docs/adr/ADR-M2-064.md` | 0.1.0 Candidate | `71c6199e394f8ccc3bcfcc0c11a13aad6da4aab41c414ca9ce2bb5766ef537b3` |
| ADR-065 deferred base | `docs/adr/ADR-M2-065.md` | 0.2.1 | `2d6de66e62d45c449ae71cb745290ad66b786210ee1ca891d95a2fb80a243b6e` |
| ADR-065 v0.3.0 accepted review candidate | `docs/reviews/ADR_065_REVISION_CANDIDATE_20261216.md` | 0.3.0-review-candidate | `59a6128e19b19d45592309c01edfaebd5f189e786830e5e115f8381ef75afde3` |
| Accepted doctor-lock errata candidate | `docs/reviews/A1_2_DOCTOR_LOCK_ERRATA_CANDIDATE_20261216.md` | ISO-1.0.2-DOCTOR-LOCK-ERRATA-01 | `6d3ec6d2ce4897011af029408ab4cfedbe281cbb0d88854f26002ac5f4e73a7c` |
| Reviewed ISOLATION 1.0.3 candidate | `docs/reviews/ISOLATION_AND_LOCK_SPEC_1_0_3_CANDIDATE_20261216.md` | 1.0.3-review-candidate | `93e48e16fd8af45bac5eef78fa7db200e946fb021cf12b992cb5bc640f565022` |
| A1 Plan alignment review candidate | `docs/reviews/A1_PLAN_0_4_5_DOCTOR_LOCK_ALIGNMENT_CANDIDATE_20261216.md` | proposed 0.4.6-review-candidate | `6256cb5bf066dbb55dbdb1be160fa41c03a34104f1c54a3274bc6912d2a91ad0` |
| Effective Manifest | `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` | 1.2.7 | `521eb175c489577940a1e228c12e9ca54c1cd259a5b451bf04e8403ae4c17590` |
| Manifest 1.2.8 candidate | `docs/reviews/M2_1_DESIGN_FREEZE_MANIFEST_1_2_8_CANDIDATE_20261216.md` | 1.2.8-review-candidate | `a6445e1dc9e976b1384368fa2cfa8af4bfc141c92b1f1988b38dd8ee40427af2` |

## 3. Prior review inputs (read and rechecked)

| File | SHA-256 |
| --- | --- |
| `docs/reviews/A1_2_ADMISSION_PACKAGE_20261216.md` | `e778ca5390829414c12f45c72a590fbb8c64f0dff8c0c69aa096b9523ec26ba9` |
| `docs/reviews/A1_2_ADMISSION_SOURCE_MANIFEST_20261216.md` | `830f845905a7e32a9bb9b5ad7a4ff47872d29a7a1a0c61df1c9f56024088988e` |
| `docs/reviews/A1_2_ADMISSION_EVIDENCE_INDEX_20261216.md` | `52df279f0ad66ead67c8b262461c095d9c286085d2d4cd6d0a5747e7ad15f768` |
| `docs/reviews/A1_2_ADMISSION_ASSESSMENT_UPDATE_20261216.md` | `7fd9819080647f0a221d2e2a44e7456c528073fc244466fd7a64aa8a66cfb2bd` |
| `docs/reviews/A1_2_NORMATIVE_ALIGNMENT_FINAL_REPORT_20261216.md` | `0da48397bd86cbf65a3231cac8c3807754f6f7b270dd1ca6467fec8c649abcc3` |
| `docs/reviews/A1_2_NORMATIVE_ALIGNMENT_IMPACT_AND_OPEN_ISSUES_20261216.md` | `8f7fa02588c97a12c5d2cf9e7cad42d9e21c589c58dbb90e206be73e8bfd0152` |
| `docs/reviews/A1_2_PREADMISSION_NORMATIVE_ALIGNMENT_MATRIX_20261216.md` | `e3113f6f775566b4ffa5244638fb5a5d5f516cd0cbd0b6a1295c5758f3c481d2` |
| `docs/reviews/A1_1_IMPLEMENTATION_REPORT_20261216.md` | `57df93b5fe92b36ea58273054b719d5594e71fafc58adae2e0e2dbeae5412c0a` |
| `docs/reviews/A1_1_ACCEPTANCE_EVIDENCE_INDEX_20261216.md` | `9c32cd49aab9f1d7628e534e628396081a1817b3d3f898b9d7112beabde5acff` |

The source-hash verification table with expected and computed values is
`docs/reviews/ADR_M2_059_REVIEW_20261216_EVIDENCE/a1_2_adr_059_source_hash_verification.tsv`.
Candidate-file hashes are in
`docs/reviews/ADR_M2_059_REVIEW_20261216_EVIDENCE/a1_2_adr_059_candidate_hashes.tsv`.

## 4. Provenance and limits

- ADR-059 v0.2.1 is a **Reconstructed Draft**, not the historical original
  (original MISSING). Acceptance may only be of this exact reconstructed text.
- No original alternatives/decision-maker/approval time are recoverable.
- The 2026-12-16 accepted design decisions are design content; the effective
  files remained ISOLATION 1.0.2, STARTUP_GATE 1.0.0, Plan 0.4.5, Manifest
  1.2.7, ADR-065 v0.2.1.
- This review authorized only source inspection, local document validation
  and review-artifact publication. No implementation, SQLite operation,
  backup, restore, migration, acceptance or landing occurred.
