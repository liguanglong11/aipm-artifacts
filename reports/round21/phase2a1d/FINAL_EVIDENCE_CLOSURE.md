# Round 21 / Phase 2A.1D — Final Evidence Closure (documentation correction)

**Status**: EVIDENCE_CLOSURE_PASS · **DOCUMENTATION_CORRECTION_PASS**
**Base document**: Round 21 / Phase 2A.1C commit `7d02df59998bfef28117cdd451265c933a5527ac` (reports/round21/phase2a1c/)
**This directory**: reports/round21/phase2a1d/ (new; original 2A.1C files unchanged)
**Baseline C4**: /tmp/verify_r21_c4.py 71413 B sha256 940d567394b91702dece35ec1b3834a6819afcea2ac4334a746b40d707181854
**Baseline C3**: /tmp/r21_checkpoint/verify_r21_c3.py 68875 B sha256 0d540860cd95136f5eb7465e20ce0f643c35380690ae2da85ba2087ecc47a023

> Correction scope: field-name listing only (omitted `risk`). No source code, no test expectation, no migration action, no governance change. sites_v3.json in this directory is byte-identical to the 2A.1C commit copy.

## R1 — sites_v2.json / sites_v3.json 字段一致性（机械核验，实测）

- sites_v3.json: **70 条记录，唯一字段集 1 套，19 个字段**（v2 为 18 字段；v3 新增 `migration_precondition`，同理直接服务 R4）。
- **完整 19 字段清单**：`actual_source`, `condition_source`, `current_output`, `dependencies`, `duplicate_risk`, `evidence_origin`, `expected_source`, `func`, `inheritance_source`, `line`, `migration_precondition`, `migration_target`, `primary_batch`, `risk`, `rule`, `source_id`, `source_token_source`, `test_coverage`, `unknowns`.
- 更正：Phase 2A.1C 的字段清单遗漏了 **`risk`**（该字段在 JSON 中实际存在于全部 70 条，值均为字符串 `'UNKNOWN'`）。此处补全，未修改 JSON。
- 每条记录字段集合与上述 19 字段完全一致（无缺失、无额外）。
- `source_id` 唯一：70/70；`primary_batch` 每站恰好一个：A=6、B=10、C=39、D=15。
- 类型一致：`line` 为 int，`unknowns` 为 list，其余 17 字段均为 str；无类型不一致项。
- `migration_precondition` 存在 70/70 且非空 70/70。
- `migration_target` 70/70 非空；`unknowns` 70/70 非空。

## R2 — 六个 dup_report 状态（统一表述）

- 逐点对象：S007（line 742，§51.2 intent）、S008（743，§51.2 onlysig）、S009（745，§43 intent）、S010（746，§43 onlysig）、S011（747，§43 forbidden）、S012（749，§51.2 forbidden）。
- **IR 覆盖尚未得到完整证明**：普通重复 token 可由 `duplicates`/`ir_dups` 在记录层检出（双发/三发风险已记录），但 §43 `expand()` 边界与 §51.2 forbidden 边界、`duplicates` 与 `ir_dups` 对同一重复的双报尚未逐点证明闭合。
- **六个 legacy 检测点（S007–S012）全部保留，未删除、未退休**。
- **不得提前退休 legacy**；只有逐点证明 IR 覆盖且验证不存在重复或遗漏之后才可讨论退休。
- 目前状态**不是迁移完成**；保留 legacy 仅表示未迁移。
- 未来必须逐点证明覆盖，并验证不存在重复（双发）或遗漏。

## R3 — Finding ID 状态（实现 vs 提案，严格区分）

**已实现（现状）**：
- 当前 `mk_finding()` 的 ID 生成机制：`difference_id = sha256(canonical JSON, sort_keys=True)` 的前 16 个十六进制字符（即 SHA-256 前缀生成机制）。

**尚未实现（仅为设计提案，见 FINDING_ID_SPEC.md）**：
- 以完整 SHA-256 作为内部身份；
- 短 ID 碰撞检测；
- 碰撞后的确定性扩展（如 32 hex）；
- `value_state`（区分 NA/MISSING/PARSE_ERROR/INSUFFICIENT）；
- `source_evidence` 的填充（当前 `mk_finding` 中恒为 null）。

不得把上述提案当作已实现能力；当前实现无碰撞检测。

## R4 — 最终迁移前置条件（不变）

1. **S002**：在 IR/provenance canonical finding 实现并测试通过之前，不得删除 legacy（当前 line 733 是唯一输出）。
2. **S007–S012**：只有在逐点证明 IR ir_dups/duplicates 覆盖后才能退休 legacy dup_report；在此之前全部保留。
3. **Batch A–D**：每站唯一 primary_batch 与唯一责任主体（见 sites_v3.json）。
4. **Batch E 前置**：70 路径全迁移、无信息丢失、无重复（G01/G04 单条）、无 legacy 输出旁路、grep `diffs.append(` = 0 且 `make_findings(` = 0、全套测试通过。
5. **value_state 与 source_evidence 尚未实现**：当前 mk_finding 的 source_evidence 恒 null、schema 无 value_state。

## Files (this directory)

- FINAL_EVIDENCE_CLOSURE.md — this corrected document
- sites_v3.json — byte-identical copy from commit 7d02df59… (70 records, 19 fields)
- DOCUMENTATION_CORRECTION_REPORT.md — what was wrong, what changed, verification
- RED_TEAM_REPORT.md — Phase 2A.1D red-team checks
- MANIFEST.json — bytes/SHA-256 for all files

## Governance (unchanged)

ADR DRAFT / NOT ACCEPTED；Implementation Authorization NOT GRANTED；B-1/B-2 BLOCKING；C2-F NOT APPROVED；PoC-1B NOT AUTHORIZED；SQLite runtime SPECIFICATION_REVIEW_ONLY；Phase 2A.2 NOT AUTHORIZED。未修改 C3/C4 源码、未执行 Batch A–E、未修改 ADR/Review Notes、未改变治理状态；未执行 PoC、SQLite 运行、DB 写入、迁移、恢复/WAL、多进程、fencing、旧 FD 实验。
