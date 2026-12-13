# B9 Formal Landing Execution Plan

| 字段 | 值 |
| --- | --- |
| 性质 | **PREP ONLY — R1 execution plan；不执行** |
| 日期 | 2026-12-13 |
| 前置 | B9 规则/ID/版本/路径批准 + 正式写入授权 |
| 范围 | ADR-064 接受落地（不含 065/ISO/A1 计划） |
| 状态 | **NOT AUTHORIZED / BLOCKED_BY_HUMAN_DECISION** |
| 事务模型 | staging + journal + backup；**非单一原子事务** |

---

## 1. 阶段 0 — 授权/冻结

- Human 批准 B9 规则、Change ID、ADR 版本、Manifest 版本、Record/Receipt 路径。
- 记录 Git HEAD `ebf898a4…`、branch、staged、6 diff、18 文件、freeze record hash。
- 确认候选 hash `22d680e9…` 与接受对象一致。
- 获取单写者锁（建议路径待批准）；失败 → `ABORTED`。
- 退出：`PREPARED` 条件满足；未写正式文件。

## 2. 阶段 1 — 生成 L0/L1（staging）

- L0 Acceptance Record：
  - Human decision、candidate hash、D01–D20/HDC、条件/残余、计划版本；
  - 不引用最终 ADR/Manifest/Receipt hash；
  - 计算 hash。
- L1 Change Record Core：
  - Change ID、文件清单、计划 ADR/Manifest 版本、执行/回滚；
  - 引用 L0 hash；
  - 不引用最终 Manifest/Receipt hash；
  - 计算 hash。
- 状态：`PREPARED`；所有 staging 文件/hash 在 journal。
- 失败：`ABORTED`；无正式写入。

## 3. 阶段 2 — L2 ADR final

- 将最终候选转为正式 Accepted ADR（版本待 Human）：
  - Accepted 状态、Human decision、D01–D20/HDC、残余；
  - 可引用 L0/L1 hash；
  - 不引用 Manifest/Receipt hash。
- 写入前备份原 ADR；写后 hash；journal `applied:L2`。
- 失败：`PARTIAL`；按 journal 恢复。

## 4. 阶段 3 — L3 Manifest overlay

- 基于 Manifest 1.2.5 生成 overlay（版本待 Human）：
  - 引用 L2 final hash、L0 hash、L1 hash；
  - **不引用 L4 Receipt hash**；
  - 不嵌入自身 hash。
- Manifest 最后写；写后计算外部 hash；journal `applied:L3`。
- 不得先写 Manifest；不得忽略最终 hash。
- 失败：`PARTIAL`；回滚 L2/L3。

## 5. 阶段 4 — L4 Landing Receipt

- 生成 Receipt：
  - 引用 L2/L3/L0/L1 hash；
  - 记录最终 Manifest 外部 hash；
  - 无其他文件引用 Receipt。
- 写后校验；journal `applied:L4`。
- 全部通过：`LANDED`；否则 `PARTIAL`/`BLOCKED`。
- Receipt 是终点；不得让 Manifest 反向引用。

## 6. 状态机

| 状态 | 进入条件 | 可写入 | 退出 |
| --- | --- | --- | --- |
| `DRAFT` | 准备阶段 | 否 | `PREPARED`/`ABORTED` |
| `PREPARED` | staging 完成、hash 记录 | 正式写入开始 | `APPLYING`/`ABORTED` |
| `APPLYING` | L0/L1 已 staging，开始写 | 是 | `LANDED`/`PARTIAL` |
| `PARTIAL` | 任一 hash/顺序/外部变化失败 | 停止 | `ROLLED_BACK`/`BLOCKED` |
| `LANDED` | L0–L4 全部写入且 hash 校验 | 否 | 结束 |
| `ROLLED_BACK` | 恢复 pre-hash 成功 | 否 | 结束 |
| `BLOCKED` | 无法安全恢复/校验 | 否 | Human |
| `ABORTED` | 未写正式文件 | 否 | 结束 |

## 7. 写入顺序与哈希

```text
L0 Acceptance (hash)
  → L1 Core (refs L0)
  → L2 ADR (refs L0/L1)
  → L3 Manifest (refs L2/L0/L1)
  → L4 Receipt (refs L3/L2/L0/L1)
```

- 每步 journal：`state`, `file`, `pre_hash`, `post_hash`, `timestamp`.
- 下一步前复核上一步 post_hash。
- Manifest 不包含自身 hash/Receipt hash。
- Receipt 单向引用 Manifest。
- 不存在 SHA-256 环。

## 8. 回滚

1. 停止写入；标记 `PARTIAL`。
2. 逆序恢复 L4（如存在）→ L3 → L2 → L1/L0（按实际写入）。
3. 校验 pre_hash；18 文件/record 不变。
4. 成功 `ROLLED_BACK`；失败 `BLOCKED`。
5. 不自动重试；需 Human 授权。

## 9. 单写者/外部写者

- 应用层 `flock` 锁（路径待批准）。
- 每步前/后 hash 比对；外部变化 → 停止/回滚。
- 禁止并行正式落地。
- 锁文件/实现属提案，不修改正式规范。

## 10. 成功标准

- L0–L4 全部存在且 hash 链一致；
- Manifest 无 Receipt/自身 hash；
- 18 文件/record 不变；
- 6 diff/staged 不变/空；
- Git HEAD 不变；
- A1/065/ISO 未修改；
- 正式 ID/版本与 Human 一致。

## 11. 非本变更

- ADR-065 接受/doctor 修订；
- ISOLATION errata；
- A1 计划同步；
- ADR 索引 #16 更新；
- D17 runtime 规范；
- A1.1 授权；
- Git commit（本任务禁止）。

## 12. 结论

- 方案可执行但**未授权**。
- 多文件写入不是原子事务；journal/backup 是恢复机制。
- 需 Human 批准 B9 规则/ID/版本/路径/写入。
