# A1.2 Pre-Admission Normative Alignment — Source Manifest

> **REVIEW CANDIDATE — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

## 1. Snapshot and commit anchors

| Anchor | Value |
| --- | --- |
| Source snapshot local commit | `1eb28cc8a701a81818d9c020149df5de15a13330` (branch `review-a1-2-normative-alignment-20261216`, created from this commit) |
| Parent local commit | `060d7e4fbdfe399ba6bf7481ba84ca4a4614af80` (A1.2 admission package) |
| Accepted A1.1 code candidate | `60b8af773db9bb219df82494e69d45b68912a092` |
| Accepted A1.1 review-record head | `a88c582f5b48f7e21623cc2923d13bc30811a4aa` |
| Local main / Manifest baseline | `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182` |
| Prior artifact branch head `review-a1-2-admission-20261216` | `bc040ec670c26a0e994908ba4db80f9f4268ccd3` |
| Prior artifact branch head `review-a1-2-doctor-errata-20261216` | `94146447d536175a4014e634d82edbe7d76ca295` |
| Artifact main (unchanged) | `e1f535d2ead62532a37300e24c160a1ea94bae7f` |

All source hashes below were recomputed on this snapshot. All 18 Manifest
1.2.7 frozen-file hashes matched their entries (`18/18`).

## 2. Primary authority files

| Role | Path | Version | SHA-256 |
| --- | --- | --- | --- |
| A1 plan | `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` | 0.4.5 | `319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500` |
| ISOLATION base | `docs/ISOLATION_AND_LOCK_SPEC.md` | 1.0.2 | `8fa2f36d1426ce2032a377a1ea124eb317eff61a772c0c59aa35bd548f9850da` |
| Startup Gate base | `docs/STARTUP_GATE_SPEC.md` | 1.0.0 | `46f139b4e604c48a277490ef12abb0a3be188a28420f5f194769d8e202501958` |
| Freeze Manifest base | `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` | 1.2.7 | `521eb175c489577940a1e228c12e9ca54c1cd259a5b451bf04e8403ae4c17590` |
| Freeze record | `docs/M2_1_FORMAL_DESIGN_FREEZE_RECORD.md` | 2026-12-13 | `13a4b19ec17d9785731966418e7d0a21fea137a75870f0f16101c97b7985b076` |
| ADR-064 D16 policy source | `docs/reviews/ADR_064_FINAL_REVISED_CANDIDATE.md` | unversioned final revision candidate | `22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f` |
| ADR-064 formal source | `docs/adr/ADR-M2-064.md` | 0.1.0 Candidate | `71c6199e394f8ccc3bcfcc0c11a13aad6da4aab41c414ca9ce2bb5766ef537b3` |
| ADR-065 deferred base | `docs/adr/ADR-M2-065.md` | 0.2.1 | `2d6de66e62d45c449ae71cb745290ad66b786210ee1ca891d95a2fb80a243b6e` |
| ADR-065 v0.3.0 accepted review candidate | `docs/reviews/ADR_065_REVISION_CANDIDATE_20261216.md` | 0.3.0-review-candidate | `59a6128e19b19d45592309c01edfaebd5f189e786830e5e115f8381ef75afde3` |
| Accepted doctor-lock errata candidate | `docs/reviews/A1_2_DOCTOR_LOCK_ERRATA_CANDIDATE_20261216.md` | ISO-1.0.2-DOCTOR-LOCK-ERRATA-01 | `6d3ec6d2ce4897011af029408ab4cfedbe281cbb0d88854f26002ac5f4e73a7c` |
| Errata traceability record | `docs/reviews/A1_2_DOCTOR_LOCK_ERRATA_TRACEABILITY_20261216.md` | 2026-12-16 | `89c965d705797cfea342867a33137145dd95ae9f02db13d611aeef32a7a56d51` |
| ADR-065 deferral record | `docs/A1_G3_REMAINING_ADR_DEFERRED_HUMAN_DECISION_RECORD_20261215.md` | 2026-12-15 | `e5c3c71685cd02fae47d27d405f8fa0300ee6e999b13544449265767d886c3f5` |
| A1.2 admission package | `docs/reviews/A1_2_ADMISSION_PACKAGE_20261216.md` | 2026-12-16 | `e778ca5390829414c12f45c72a590fbb8c64f0dff8c0c69aa096b9523ec26ba9` |
| A1.2 admission source manifest | `docs/reviews/A1_2_ADMISSION_SOURCE_MANIFEST_20261216.md` | 2026-12-16 | `830f845905a7e32a9bb9b5ad7a4ff47872d29a7a1a0c61df1c9f56024088988e` |

Source-version note: the formal ADR-064 file is the old Candidate and does not
contain D16. D16 appears in the Human-approved final revised candidate. Both
files remain unchanged. The prior candidate/errata records were re-read for
this alignment; their hashes match the versions published in the preceding
review branches.

The full 18-row recomputation table (path, expected SHA-256, computed
SHA-256, match) is:
`docs/reviews/A1_2_NORMATIVE_ALIGNMENT_20261216_EVIDENCE/a1_2_normative_alignment_source_hash_verification.tsv`.

## 3. 2026-12-16 Human decision input

The review request states that Human accepted, on 2026-12-16:

1. ADR-M2-065 v0.3.0 design direction and revised content.
2. `ISO-1.0.2-DOCTOR-LOCK-ERRATA-01` doctor-lock normative correction.

The request explicitly says these are design decisions, not authorization to
modify or land official baseline files. No separately issued acceptance-record
file for these decisions was found in the inspected repository; the direct
Human statement in the review request is the source used here. This packet
does not fabricate or replace an acceptance record.

## 4. Candidate output hashes

Candidate copies, diffs, Manifest candidate, record candidate, matrix and
reports are listed with SHA-256 in:
`docs/reviews/A1_2_NORMATIVE_ALIGNMENT_20261216_EVIDENCE/a1_2_normative_alignment_candidate_hashes.tsv`.

No source file used for the baselines was edited. No real database, migration,
implementation, Gate, acceptance or landing was executed.
