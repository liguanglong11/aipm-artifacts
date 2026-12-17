# Project Workbench handoff — AIPM-20261217-12

> 固定版本审查页。请只审查本页指向的 commit；分支名只是导航，不是版本依据。

| Field | Value |
|---|---|
| Project | AIPM |
| Repository | liguanglong11/aipm-artifacts |
| Round | AIPM-20261217-12 |
| Commit | `998956af2d527303232d67e3a1ad5c8a80269325` · [commit](https://github.com/liguanglong11/aipm-artifacts/commit/998956af2d527303232d67e3a1ad5c8a80269325) |
| Base | `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182` · [compare](https://github.com/liguanglong11/aipm-artifacts/compare/ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182...998956af2d527303232d67e3a1ad5c8a80269325) |
| Branch | review-aipm-20261217-12-source-manifest-fixes |
| Mode | delivery |
| Generated | 2026-12-17T13:00:02.116Z |

## Ask

请独立复核 AIPM-20261217-12 对 Round09 F-SRC-01..04 的最小修复：Manifest 是否已明确 6 个 core 文件与完整 18 文件 accepted P1 package 的关系、每项路径和 SHA 是否正确；F-SRC-02 的原 24 PASS 是否恰当地标为 historical assertion，重建 checker 是否真正执行并保存 24/24，新的 2026-12-17 结果是否未被冒充原始结果；README 是否准确区分 source repo / artifact branch / ZIP internal；current T-O5-SRC-REVIEW=completed 与 evidence 是否只表示事实记账、没有提升 Human acceptance/O5/A1.2/HD 状态。F-SRC 只记录为已修复待复核，不自行关闭。

## This Round's changed files

| File | Change | Lines | Bytes | SHA-256 | Links |
|---|---|---:|---:|---|---|
| [`docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_ARCHIVE_SOURCE_MANIFEST_20261216.md`](https://github.com/liguanglong11/aipm-artifacts/blob/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_ARCHIVE_SOURCE_MANIFEST_20261216.md) | added | 107 | 7284 | `0dfab92ea8ef563b51c320117b420c75bcef381edc8a62be1406beaa2bde0cbf` | [blob](https://github.com/liguanglong11/aipm-artifacts/blob/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_ARCHIVE_SOURCE_MANIFEST_20261216.md) · [raw](https://raw.githubusercontent.com/liguanglong11/aipm-artifacts/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_ARCHIVE_SOURCE_MANIFEST_20261216.md) |
| [`docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_ARCHIVE_README_20261216.md`](https://github.com/liguanglong11/aipm-artifacts/blob/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_ARCHIVE_README_20261216.md) | added | 59 | 2814 | `5dec1509e52fa30c6a001836875a139accf7e01327ee817d1d2ac3498d537a8a` | [blob](https://github.com/liguanglong11/aipm-artifacts/blob/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_ARCHIVE_README_20261216.md) · [raw](https://raw.githubusercontent.com/liguanglong11/aipm-artifacts/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_ARCHIVE_README_20261216.md) |
| [`docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_ARCHIVE_VALIDATION_20261216.md`](https://github.com/liguanglong11/aipm-artifacts/blob/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_ARCHIVE_VALIDATION_20261216.md) | added | 65 | 3096 | `373c3ee97066194d175591368e68951f65fffb9569fa75308ec23fa3165c0992` | [blob](https://github.com/liguanglong11/aipm-artifacts/blob/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_ARCHIVE_VALIDATION_20261216.md) · [raw](https://raw.githubusercontent.com/liguanglong11/aipm-artifacts/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_ARCHIVE_VALIDATION_20261216.md) |
| [`docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE/hd02_o5_final_acceptance_document_checks.txt`](https://github.com/liguanglong11/aipm-artifacts/blob/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE/hd02_o5_final_acceptance_document_checks.txt) | added | 28 | 1243 | `04f908552075aa7c3b76f85796892dc08552a61841c1b2366f9119bc0057da21` | [blob](https://github.com/liguanglong11/aipm-artifacts/blob/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE/hd02_o5_final_acceptance_document_checks.txt) · [raw](https://raw.githubusercontent.com/liguanglong11/aipm-artifacts/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE/hd02_o5_final_acceptance_document_checks.txt) |
| [`docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE/hd02_o5_final_acceptance_document_checks_method_20261217.md`](https://github.com/liguanglong11/aipm-artifacts/blob/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE/hd02_o5_final_acceptance_document_checks_method_20261217.md) | added | 56 | 2818 | `ecd0f8c3f93b17b7548867aad0cc3f12138da435ebd2ba4265ec8bc4e4d0f27b` | [blob](https://github.com/liguanglong11/aipm-artifacts/blob/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE/hd02_o5_final_acceptance_document_checks_method_20261217.md) · [raw](https://raw.githubusercontent.com/liguanglong11/aipm-artifacts/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE/hd02_o5_final_acceptance_document_checks_method_20261217.md) |
| [`docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE/hd02_o5_final_acceptance_document_checks_round12.py`](https://github.com/liguanglong11/aipm-artifacts/blob/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE/hd02_o5_final_acceptance_document_checks_round12.py) | added | 117 | 6369 | `9e0103d2a72494167898bd1dc8e6daa63ff121823a1c0aac6609325143d6958f` | [blob](https://github.com/liguanglong11/aipm-artifacts/blob/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE/hd02_o5_final_acceptance_document_checks_round12.py) · [raw](https://raw.githubusercontent.com/liguanglong11/aipm-artifacts/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE/hd02_o5_final_acceptance_document_checks_round12.py) |
| [`docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE/hd02_o5_final_acceptance_document_checks_round12.txt`](https://github.com/liguanglong11/aipm-artifacts/blob/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE/hd02_o5_final_acceptance_document_checks_round12.txt) | added | 26 | 768 | `bcb90fd530c39534670e1aff43c586edc9bb7f6ae55b5b20b07c1b084a0e8dfd` | [blob](https://github.com/liguanglong11/aipm-artifacts/blob/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE/hd02_o5_final_acceptance_document_checks_round12.txt) · [raw](https://raw.githubusercontent.com/liguanglong11/aipm-artifacts/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE/hd02_o5_final_acceptance_document_checks_round12.txt) |
| [`docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE/hd02_o5_final_acceptance_candidate_hashes.tsv`](https://github.com/liguanglong11/aipm-artifacts/blob/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE/hd02_o5_final_acceptance_candidate_hashes.tsv) | added | 10 | 1973 | `f80b40846341479a41e8cb1372c6be6a08f9fe923647865383e2b00061fc5c55` | [blob](https://github.com/liguanglong11/aipm-artifacts/blob/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE/hd02_o5_final_acceptance_candidate_hashes.tsv) · [raw](https://raw.githubusercontent.com/liguanglong11/aipm-artifacts/998956af2d527303232d67e3a1ad5c8a80269325/docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE/hd02_o5_final_acceptance_candidate_hashes.tsv) |

## Change scope

- This Round's declared changes: **8** file(s) (table above).
- Cumulative base → commit delta: **512** file(s) — [compare](https://github.com/liguanglong11/aipm-artifacts/compare/ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182...998956af2d527303232d67e3a1ad5c8a80269325). This includes earlier Rounds and is **not** this Round's change list.
- Mode: **delivery**

## Validation / checks

1) F-SRC01: accepted artifact head 58789a990ea73c7fcb52e4fe5a4ea79016d94d34 package count=18; manifest table 18 out of 18 SHA match actual files; six core hashes retained. 2) F-SRC02: old doc_checks marked historical; new checker source/hash recorded; run output 24 PASS lines + overall=true + RECONSTRUCTED RERUN 2026-12-17; no 2026-12-16 date forging. 3) F-SRC03: source docs vs artifact docs byte-identical; artifact tree has EVIDENCE.zip only (no EVIDENCE dir); ZIP entries all under docs/reviews/.../EVIDENCE; 4) F-SRC04: state current revision 3, task_status T-O5-SRC-REVIEW=completed, evidence list includes round:AIPM-20261217-09, publication:ea97645..., commit:8034ced..., L1/L2/L3, review R-01; next action awaiting review; 5) workbench_memory_validate PASSED 0 warnings; 6) source main ebf898a unchanged, artifact main e1f535d unchanged; A1.2 not_started / NOT AUTHORIZED, HD-03/HD-04 OPEN, O5 document candidates only still in technical_state and blocker state; 7) source commit 998956a; artifact branch 3c046ec (remote), archive SHA256SUMS 9/9 OK; 8) source worktree shows only untracked state/ and handoff/ after commit.

## Reply format

先给 verdict（PASS / PASS_WITH_FINDINGS / FAIL），再逐条列出 findings：

- F-01: …（文件路径 + 行号）
- F-02: …

## Report files in this publication

| Layer | Report | SHA-256 |
|---|---|---|
| L1 | [L1.md](./L1.md) | `5d43308b71700ca1142ed177b77105097533e17282c505ee1beecb045470e89c` |
| L2 | [L2.md](./L2.md) | `4742f74c13f936af9f3cd946ac40f60225260be251a940735a45d20e508796a8` |
| L3 | [L3.json](./L3.json) | `e4bfa38ca6090f1fcb102bfdefd6f51ede40e3d0822966e2dc4a29b9934903b4` |

These files are siblings of this page in the same Round directory. The displayed SHA-256 values are the fixed report hashes for this publication; use them to verify the files you read.
