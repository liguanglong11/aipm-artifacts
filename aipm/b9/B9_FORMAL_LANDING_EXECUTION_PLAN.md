# B9 Formal Landing Execution Plan

| 字段 | 值 |
| --- | --- |
| 性质 | **PREP ONLY — execution plan；不执行** |
| 日期 | 2026-12-13 |
| 前置 | B9 规则/ID/版本批准；Human 正式写入授权 |
| 范围 | ADR-064 接受落地（不含 065/ISO/A1 计划） |
| 状态 | **NOT AUTHORIZED / BLOCKED_BY_HUMAN_DECISION** |

---

## 1. 阶段 0 — 授权与冻结

| 项 | 要求 |
| --- | --- |
| 进入 | Human 批准 B9 规则、Change ID、ADR 版本、Manifest 版本、Record 路径 |
| 允许 | 只读快照；准备 staging |
| 禁止 | 写正式文件；改 18 冻结；A1.1 |
| 证据 | 批准记录；pre-hash；Git HEAD/status |
| 退出 | 授权包完整；所有版本/ID 已分配 |
| 失败 | 停止；`BLOCKED_BY_HUMAN_DECISION` |

## 2. 阶段 1 — 预检与快照

- 记录 Git HEAD `ebf898a4…`、branch、staged、6 diff。
- 记录 ADR-064/065、A1、Manifest、ISOLATION、18 文件、freeze record hashes。
- 复制 ADR-064/Manifest 原文件至受控备份目录（临时）。
- 建立 Change Journal：`prepared`、expected pre/post hashes。
- 校验候选 hash `22d680e9…` 与 WP4-R1 接受对象一致。
- 失败：不写入；清理临时；报告。

## 3. 阶段 2 — ADR-064 正式文件

- 将 `ADR_064_FINAL_REVISED_CANDIDATE.md` 转为正式 ADR-064 内容。
- 头部：`Decision Status: Accepted`；正式版本（Human 分配）；`Historical Original: MISSING`；Human decision source；accepted candidate hash；acceptance conditions。
- 保留 D01–D20/HDC 状态、残余风险、D16/D17。
- 写入前备份原 ADR；写入后 hash；更新 journal `applied:adr`。
- 禁止修改 ADR-065/ISOLATION/A1 计划。

## 4. 阶段 3 — Acceptance Record

- 新文件（路径 Human 批准）；内容：
  - Human decision ACCEPT WITH CONDITIONS；
  - accepted candidate URL/hash `22d680e9…`；
  - D01–D20/HDC；
  - residuals；
  - D16/D17；
  - ADR version/hash；
  - Change ID；
  - approver/date；
  - rollback reference。
- 写入；hash；journal `applied:record`。

## 5. 阶段 4 — Manifest overlay

- 基于 Manifest 1.2.5 新增 overlay（版本 Human 批准，建议 1.2.6）。
- 记录 Change ID、ADR-064 accepted version/hash、Acceptance Record hash、pre/post Manifest hash。
- **不修改 18 份冻结文件**；不修改 ADR 索引 #16。
- Manifest 最后写；hash；journal `applied:manifest`。
- 若 Manifest 已变但 Record/ADR 未完成 → 回滚，不得保留半状态。

## 6. 阶段 5 — 校验与结束

| 校验 | 成功标准 |
| --- | --- |
| ADR-064 | Accepted；hash 与 Manifest 一致 |
| Acceptance Record | 存在；hash 与 Manifest 一致 |
| Manifest | 新版本；18 文件 hash 不变；记录一致 |
| 18 冻结/record | 18/18 不变；freeze record 不变 |
| 6 diff/staged | 不变/空 |
| Git HEAD | `ebf898a4…` 不变 |
| A1/065/ISO | 未修改 |
| 正式 ID/版本 | 与 Human 批准一致 |

- 全部通过：`LANDED`（但 A1.1 仍未授权）。
- 任一失败：`PARTIAL`，按 journal 逆序恢复；不得宣布完成。

## 7. 回滚

1. 停止写入。
2. 读取 journal。
3. 逆序恢复 Manifest → Record → ADR 备份。
4. 校验 pre-hash。
5. 18 文件/record unchanged。
6. 记录失败原因；`ROLLED_BACK` 或 `PARTIAL_BLOCKED`。
7. 不自动重试正式写入；需 Human 授权。

## 8. 并发/部分状态

- 单写者；文件锁/变更锁（应用层）；
- 禁止并行修改 ADR/Manifest；
- 若发现外部写者 → 停止；
- 部分状态用 hash 判定，不靠时间戳。

## 9. 非本变更

- ADR-065 接受/ doctor 修订；
- ISOLATION errata；
- A1 计划同步；
- ADR 索引更新；
- D17 runtime 规范；
- A1.1 授权；
- Git commit（本任务禁止）。

## 10. 结论

- 方案可执行但**未授权**。
- 需要 Human 先批准 B9 规则/ID/版本/路径/写入。
- 不得把本方案当正式落地。
