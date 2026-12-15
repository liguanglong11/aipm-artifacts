# Doctor-Lock Errata Candidate — Source Manifest

Date: 2026-12-16 (Asia/Shanghai)

All hashes below were recomputed from the working tree at A1.2
admission-review head `060d7e4fbdfe399ba6bf7481ba84ca4a4614af80` / accepted
A1.1 review-record head `a88c582f5b48f7e21623cc2923d13bc30811a4aa`.
No accepted source ADR, spec, plan, candidate or gate record was modified.

## 1. Primary authority sources

| Role | Path | Version | SHA-256 |
| --- | --- | --- | --- |
| ADR-064 formal source | `docs/adr/ADR-M2-064.md` | 0.1.0 Candidate | `71c6199e394f8ccc3bcfcc0c11a13aad6da4aab41c414ca9ce2bb5766ef537b3` |
| ADR-064 D16 accepted policy text | `docs/reviews/ADR_064_FINAL_REVISED_CANDIDATE.md` | unversioned final revision candidate containing D01–D20 | `22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f` |
| ADR-065 deferred source | `docs/adr/ADR-M2-065.md` | 0.2.1 | `2d6de66e62d45c449ae71cb745290ad66b786210ee1ca891d95a2fb80a243b6e` |
| ADR-065 v0.3.0 review candidate | `docs/reviews/ADR_065_REVISION_CANDIDATE_20261216.md` | 0.3.0-review-candidate | `59a6128e19b19d45592309c01edfaebd5f189e786830e5e115f8381ef75afde3` |
| ISOLATION base | `docs/ISOLATION_AND_LOCK_SPEC.md` | 1.0.2 | `8fa2f36d1426ce2032a377a1ea124eb317eff61a772c0c59aa35bd548f9850da` |
| A1 Plan | `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` | 0.4.5 | `319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500` |
| ADR-065 deferral record | `docs/A1_G3_REMAINING_ADR_DEFERRED_HUMAN_DECISION_RECORD_20261215.md` | 2026-12-15 | `e5c3c71685cd02fae47d27d405f8fa0300ee6e999b13544449265767d886c3f5` |

Source-version note: the formal `docs/adr/ADR-M2-064.md` is the earlier
0.1.0 Candidate and does not contain D16. The accepted policy text for D16
is in the Human-approved final revised candidate above, lines 242–257.
This is a provenance discrepancy in the repository labels, not a basis for
changing either file here.

## 2. Related records and conflict evidence

| Role | Path | SHA-256 |
| --- | --- | --- |
| Doctor-lock reconciliation proposal | `docs/reviews/ADR_065_DOCTOR_LOCK_RECONCILIATION_PROPOSAL.md` | `9e096b0f6cfb5ddc2773c6e9f18daca91e0040e5c1497ce1dd44ce64d41f089f` |
| ADR-064 final acceptance review | `docs/reviews/ADR_064_FINAL_ACCEPTANCE_REVIEW.md` | `c9d5035dfa11e2a8436671fc4db56513c26ba853f64db7bfd1d35ddb31322e7e` |
| ADR-BATCH-1 Human decision record | `docs/ADR_BATCH_1_HUMAN_DECISION_RECORD_20261215.md` | `9f46524af1f60a29a7d9c1edc6bb03cf91953dea08696c1fdf26194f8df5caea` |
| A1.2 admission package | `docs/reviews/A1_2_ADMISSION_PACKAGE_20261216.md` | `e778ca5390829414c12f45c72a590fbb8c64f0dff8c0c69aa096b9523ec26ba9` |
| A1.2 admission source manifest | `docs/reviews/A1_2_ADMISSION_SOURCE_MANIFEST_20261216.md` | `830f845905a7e32a9bb9b5ad7a4ff47872d29a7a1a0c61df1c9f56024088988e` |
| A1.2 admission evidence index | `docs/reviews/A1_2_ADMISSION_EVIDENCE_INDEX_20261216.md` | `52df279f0ad66ead67c8b262461c095d9c286085d2d4cd6d0a5747e7ad15f768` |
| Freeze Manifest | `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` | `521eb175c489577940a1e228c12e9ca54c1cd259a5b451bf04e8403ae4c17590` |
| Freeze record | `docs/M2_1_FORMAL_DESIGN_FREEZE_RECORD.md` | `13a4b19ec17d9785731966418e7d0a21fea137a75870f0f16101c97b7985b076` |

## 3. Additional conflicting doctor-lock texts still present

These are current governing/adjacent texts contained in the accepted
baseline and are **not** modified by this errata candidate:

| File | Version | SHA-256 | Location / wording |
| --- | --- | --- | --- |
| `docs/STARTUP_GATE_SPEC.md` | 1.0.0 | `46f139b4e604c48a277490ef12abb0a3be188a28420f5f194769d8e202501958` | line 66: `doctor --read-only：不取锁…` |
| `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` | 0.4.5 | `319de008…42190500` | line 320: `doctor 只读、不取锁…` |
| `docs/adr/ADR-M2-065.md` | 0.2.1 | `2d6de66e…43b6e` | line 32: old doctor sentence; addressed only by v0.3.0 candidate |

The first two need a separate Human decision or authorised errata. They
must not be silently interpreted as changed by this ISOLATION-only document.
