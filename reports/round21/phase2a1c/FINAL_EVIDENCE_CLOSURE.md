# Round 21 / Phase 2A.1C — Final Evidence Closure

**Status**: EVIDENCE_CLOSURE_PASS（只读证据闭合；未修改 C3/C4 源码、未执行 Batch、未开始 Phase 2A.2）
**Baseline C4**: /tmp/verify_r21_c4.py 71413 B sha256 940d567394b91702dece35ec1b3834a6819afcea2ac4334a746b40d707181854
**Baseline C3**: /tmp/r21_checkpoint/verify_r21_c3.py 68875 B sha256 0d540860cd95136f5eb7465e20ce0f643c35380690ae2da85ba2087ecc47a023

## R1 — sites_v2.json 字段一致性（机械核验）

- 70 条记录，**唯一字段集 1 套，共 18 个字段**（此前计划文本称 "20 fields" — 错误，已在此更正；sites_v3 新增 migration_precondition 共 19 字段，新增理由：记录每站迁移前置条件，直接服务 R4）。
- 字段：actual_source, condition_source, current_output, dependencies, duplicate_risk, evidence_origin, expected_source, func, inheritance_source, line, migration_target, primary_batch, rule, source_id, source_token_source, test_coverage, unknowns（v2 全 18）+ v3 的 migration_precondition。
- 类型一致（source_id str, line int, unknowns list，其余 str）；无缺失字段、无额外字段。
- source_id 唯一 70/70；primary_batch 唯一每站一个；A/B/C/D = 6/10/39/15。
- migration_target 全 70 非空；unknowns 全 70 非空（含 'expected/actual provenance UNKNOWN' 或 S002 特例）。

## R2 — 六个 dup_report（详见 DUP_REPORT_DATAFLOW.md）

S007–S012 均已逐点追踪（输入对象、行号、IR 记录构造、IR 重复检测位置、finding rule、双发/漏检分析）。关键结论：dup_report 仅在字符串列表内查重（定义 line 118–123），同一重复会由 IR `duplicates`（line 428–438）与 `ir_dups`（line 441–448）在记录层再次检出 → 双发；唯一责任主体拟为 IR，但**是否每个站点 IR 都能覆盖（尤其 §43 inherited/expand 是否可能去重消失）需逐点反例测试证明后才能退休**；目前 S007–S012 全部保留 legacy。

## R3 — Finding ID 规范（详见 FINDING_ID_SPEC.md）

提案：内部身份用完整 SHA-256，短 ID 16 hex 仅用于展示；payload 规范化字段 rule/section/role/operation/field/expected/actual/condition_expression/inheritance_origin/source_token（排除 explanation/severity/category/comparison_result）；null 与 NA/MISSING 编码用 value_state 区分（待实施）；数组顺序有语义保持不变；短 ID 冲突时所有冲突成员统一切换到 32 hex（或更长），不合并；跨运行/遍历顺序稳定。测试设计 6 项（重复运行、顺序变化、explanation 改变、expected/actual 改变、短 ID 冲突扩展、展示字段相同不合并）。**上述为提案，未修改源码；当前实现仅 SH-256(canonical JSON)[:16] 无碰撞检测。**

## R4 — 最终迁移前置条件

1. **S002**：在 IR/provenance canonical finding 实现并测试通过之前，不得删除 legacy（当前 line 733 是唯一输出）。
2. **S007–S012**：只有在逐点证明 IR ir_dups/duplicates 覆盖（含 §43 继承展开、§51.2 forbidden 为空等边界）后才能退休 legacy dup_report；在此之前保留。
3. **Batch A–D**：每站唯一 primary_batch 与唯一责任主体（见 sites_v3.json）。
4. **Batch E 前置**：70 路径全迁移、无信息丢失、无重复（G01/G04 单条）、无 legacy 输出旁路、grep `diffs.append(` = 0 且 `make_findings(` = 0、全套测试通过。
5. **value_state 与 source_evidence 尚未实现**：不得宣称已具备；当前 mk_finding 的 source_evidence 恒 null、schema 无 value_state。

## Files (this round)
- FINAL_EVIDENCE_CLOSURE.md — this file
- sites_v3.json — 70 records, 19 fields
- DUP_REPORT_DATAFLOW.md
- FINDING_ID_SPEC.md
- RED_TEAM_REPORT.md
- MANIFEST.json — bytes/SHA-256 for all files

## Governance
未修改任何源码/测试/正式 ADR/Review Notes；未发布技术实现；未执行 PoC、SQLite、DB writes、migration、recovery/WAL、多进程、fencing、old-FD。ADR DRAFT / NOT ACCEPTED；NOT GRANTED；B-1/B-2 BLOCKING；C2-F NOT APPROVED；PoC-1B NOT AUTHORIZED；SQLite runtime SPECIFICATION_REVIEW_ONLY；Phase 2A.2 NOT AUTHORIZED。
