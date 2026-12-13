# B9 Human Decision and Authorization List

| 字段 | 值 |
| --- | --- |
| 性质 | **PREP ONLY — Human decisions/authorizations** |
| 日期 | 2026-12-13 |
| 版本 | R4 |
| 当前 | B9 规则未批准；正式落地未授权；R4 主链/完整 DAG 已定义 |
| 结论 | 需 Human 决策/授权；不得自行分配 ID/版本 |

---

## 1. 已批准，不再询问

| 项 | 状态 |
| --- | --- |
| ADR-064 D01–D20 | **HUMAN APPROVED / ACCEPT WITH CONDITIONS** |
| HDC-1…5 | approved |
| HDC-6 | DEFERRED SPEC GAP |
| D16 锁边界 | approved；065/ISO 外部修订待办 |
| D17 边界 | approved；参数值 gap |
| D02/D06/D09 | approved/closed |

## 2. 待 Human 决策

| ID | 决策 | 推荐 | 影响 |
| --- | --- | --- | --- |
| H-B9-1 | 批准 B9 规则文本（Change ID 格式、版本递增、无环记录/状态机/回滚） | 批准 R4 提案 | 解锁正式落地 |
| H-B9-2 | 批准具体 Change ID | 待规则后分配；本报告不分配 | 记录/Manifest |
| H-B9-3 | 批准 ADR-064 正式版本 | 建议 1.0.0；待批 | ADR/Manifest |
| H-B9-4 | 批准 Manifest 新版本 | 建议 1.2.6 overlay；待批 | Manifest |
| H-B9-5 | 批准 Acceptance Record / Change Record Core / Landing Receipt 路径与格式 | 需明确三个路径 | 正式记录 |
| H-B9-6 | 冻结 ADR 索引 #16 处理 | 保留历史 + Acceptance Record 权威，或另立 freeze errata | 18 基线 |
| H-B9-7 | 正式写入授权 | 明确文件/顺序/回滚 | 执行 |
| H-B9-8 | ADR-065/ISOLATION 独立变更时点 | A1.2 前 | A1.2 |
| H-B9-9 | A1 计划同步（如需） | 独立变更；不捆绑 | A1 计划 |
| H-B9-10 | D17 runtime spec 所有者/时点 | 独立规范 | A1.1/A1.2 |

## 3. 授权边界

- 本任务 **不授权** 正式写入 ADR/Manifest/A1/ISO。
- 本任务 **不授权** A1.1。
- 本任务 **不授权** ADR-065 接受。
- 本任务 **不授权** Change ID/版本分配。

## 4. 结论

- 包已可审议；执行 blocked by Human decision/authorization.
- 不得将本报告视为正式变更完成。
