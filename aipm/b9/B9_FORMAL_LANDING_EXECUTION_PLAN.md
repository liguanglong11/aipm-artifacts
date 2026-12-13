# B9 Formal Landing Execution Plan

| 字段 | 值 |
| --- | --- |
| 性质 | **PREP ONLY — R4 execution plan；不执行** |
| 日期 | 2026-12-13 |
| 版本 | R4 |
| 前置 | B9 规则/ID/版本/路径批准 + 正式写入授权 |
| 范围 | ADR-064 接受落地（不含 065/ISO/A1 计划） |
| 状态 | **NOT AUTHORIZED / BLOCKED_BY_HUMAN_DECISION** |
| 事务模型 | staging + journal + backup；**非单一原子事务** |

---

> **HISTORICAL R4 DOCUMENT / CURRENT APPROVAL SNAPSHOT**
>
> 本文件保留 2026-12-13 R4 执行计划的历史语义。文件内出现的 **PROPOSAL / NOT APPROVED** 是 **R4 当时的历史快照**，不代表当前 Human 审批状态。
>
> 当前审批状态以本页下方 **Human Approval Snapshot** 为准。该历史执行计划本身不得单独构成正式写入授权。

## Human Approval Snapshot（2026-12-14）

| 项目 | 当前状态 |
| --- | --- |
| B9 Change ID / Version Governance Rules | **APPROVED** |
| Change ID `M2.1-CHG-20261214-01-ADR064` | **APPROVED** |
| ADR-064 version 1.0.0 | **APPROVED** |
| Manifest version 1.2.6 | **APPROVED** |
| L0–L4 五层正式文件路径 | **APPROVED** |
| ADR Index #16 历史索引保留方案 | **APPROVED** |
| R-19 residual risk acceptance | **NOT ACCEPTED** |
| B9 formal landing write authorization | **NOT AUTHORIZED** |
| A1.1 implementation authorization | **NOT AUTHORIZED** |

> 上述 APPROVED 仅表示规则、身份、版本或路径已获 Human 决策批准；**不代表正式文件已经写入，也不代表正式落地已获授权**。R-19 仍未接受，正式写入必须 STOP。

---

## 1. 正式路径（R4 historical: PROPOSED；current: APPROVED paths，files ABSENT）

| 层 | 角色 | 建议正式路径 | 当前状态 |
| --- | --- | --- | --- |
| L0 | Acceptance Record | `docs/ADR_M2_064_ACCEPTANCE_RECORD.md` | **ABSENT** |
| L1 | Change Record Core（唯一 Formal Change Record） | `docs/ADR_M2_064_CHANGE_RECORD_CORE.md` | **ABSENT** |
| L2 | ADR-064 final | `docs/adr/ADR-M2-064.md` | 存在（Candidate） |
| L3 | Manifest Overlay | `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` | 存在（1.2.5） |
| L4 | Landing Receipt | `docs/ADR_M2_064_LANDING_RECEIPT.md` | **ABSENT** |

> **R4 historical statement (2026-12-13)**：路径当时为 **PROPOSAL / NOT APPROVED**；本阶段未创建任何正式文件。
> **Current (2026-12-14)**：五个路径已获 Human **APPROVED**，但 L0/L1/L4 仍 ABSENT；路径批准不等于写入授权。

## 2. 阶段 0 — 授权/冻结

- Human 批准 B9 规则、Change ID、ADR 版本、Manifest 版本、五个正式路径。
- 记录 Git HEAD `ebf898a4…`、branch、staged、6 diff、18 文件、freeze record hash。
- 确认候选源 `docs/reviews/ADR_064_FINAL_REVISED_CANDIDATE.md`（19,776 bytes）的完整 SHA-256 `22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f` 与接受对象一致。
- 获取单写者锁（建议路径待批准）；失败 → `ABORTED`。
- 若任一 L0/L1/L4 正式路径意外已存在 → `ABORTED`，不得覆盖。

## 3. 阶段 1 — staging（不构成正式落地）

- 在受控 staging 目录生成 L0/L1：
  - L0 Acceptance Record：Human decision、candidate hash、D01–D20/HDC、条件/残余、计划版本；不引用最终 ADR/Manifest/Receipt hash。
  - L1 Change Record Core：Change ID、五层文件清单/正式路径、计划版本、执行/回滚；引用 **L0 final hash**；不引用最终 Manifest/Receipt hash。
- 计算 staging hashes，写 journal。
- 状态：`PREPARED`。
- **staging 存在不等于 L0/L1 正式落地**；不得进入 LANDED 判断。

## 4. 阶段 2 — L0 正式落地

- 目标：`docs/ADR_M2_064_ACCEPTANCE_RECORD.md`。
- 前置：目标 `ABSENT`；staging L0 hash 固定。
- 写入：
  1. 同目录 temp 文件写入 L0 内容；
  2. `fsync(temp)`；
  3. `os.replace(temp, final)`；
  4. `fsync(final_parent_dir)`；
  5. 读取 final 计算 post_hash；
  6. `os.path.exists(final) == true` 且 `post_hash == staging_hash`；
  7. journal `applied:L0`, `pre=ABSENT`, `post=...`；
  8. 保存 post-image/证据。
- 失败：`PARTIAL`；若 final 不是本次 post_hash，`BLOCKED`，不覆盖。
- L0 未成功，禁止写 L1。

## 5. 阶段 3 — L1 正式落地

- 目标：`docs/ADR_M2_064_CHANGE_RECORD_CORE.md`。
- 前置：L0 已正式存在且 hash 校验通过；L1 staging 内容包含 **L0 final hash**。
- 写入：同目录 temp → fsync → `os.replace` → fsync parent dir → post_hash → exists → journal `applied:L1`。
- L1 `pre=ABSENT`；post 必须等于 staging hash。
- **L0 已落地、L1 未落地 = `PARTIAL`**。
- 失败恢复：
  - 若 L0 当前 hash == L0 post：可回滚 L0；
  - 若 L0 被外部/未知修改：不覆盖，保留证据，`BLOCKED`；
  - 未写 L0：`ABORTED`。

## 6. 阶段 4 — L2 ADR final（强制引用 L0/L1）

- 目标：`docs/adr/ADR-M2-064.md`。
- 前置：L0/L1 正式存在并通过 hash；ADR 内容**必须**包含：
  - L0 final SHA-256；
  - L1 final SHA-256；
  - Change ID / ADR 版本。
- ADR 对 L0/L1 的引用是 **MANDATORY**，不是 optional。
- 写入：备份原 ADR + fsync；同目录 temp → fsync → `os.replace` → fsync parent dir；post_hash；journal `applied:L2`。
- 缺失/不匹配 L0/L1 hash → 不得写 ADR，`BLOCKED`。
- 失败：`PARTIAL`；hash-gated 回滚。

## 7. 阶段 5 — L3 Manifest Overlay

- 目标：`docs/M2_1_DESIGN_FREEZE_MANIFEST.md`（overlay，不改 18 份冻结文件）。
- 前置：L0/L1/L2 正式存在且 hash 有效。
- 内容引用：L2 final、L0 final、L1 final hash；**不引用 L4 Receipt**；不嵌入自身 hash。
- 写入：备份 1.2.5 + fsync；temp → fsync → `os.replace` → fsync parent dir；post_hash；journal `applied:L3`。
- 不得先于 ADR/Record 写入；不得忽略最终 hash。

## 8. 阶段 6 — L4 Landing Receipt（终点）

- 目标：`docs/ADR_M2_064_LANDING_RECEIPT.md`。
- 前置：L0–L3 正式存在且 hash 链有效。
- Receipt 必须记录：
  - L0/L1/L2/L3 正式路径与 final SHA-256；
  - L3 的外部 Manifest hash；
  - 每个文件的 `exists=true`；
  - 验证时间/操作者/Change ID。
- 写入：temp → fsync → `os.replace` → fsync parent dir；post_hash；journal `applied:L4`。
- **Receipt 不引用自身 hash；Manifest 不引用 Receipt**。
- Receipt 是终点；L4 失败 → `PARTIAL`/`BLOCKED`，不得称 LANDED。

## 9. LANDED 必要条件

`LANDED` 必须同时满足：

1. L0 `docs/ADR_M2_064_ACCEPTANCE_RECORD.md` 存在；
2. L1 `docs/ADR_M2_064_CHANGE_RECORD_CORE.md` 存在；
3. L2 `docs/adr/ADR-M2-064.md` 存在；
4. L3 `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` 存在；
5. L4 `docs/ADR_M2_064_LANDING_RECEIPT.md` 存在；
6. L0–L4 的 **final** SHA-256 链全部匹配；
7. Receipt 记录 five `exists=true` 和全部 hash；
8. 18 冻结文件/记录、6 diff/staged、Git HEAD 不变。

**任一文件仅 staging 存在，不得判定 LANDED。**

## 10. 状态机

| 状态 | 进入条件 | 退出 |
| --- | --- | --- |
| `DRAFT` | 准备 | `PREPARED`/`ABORTED` |
| `PREPARED` | staging 完成、hash 记录；**无正式写入** | `APPLYING`/`ABORTED` |
| `APPLYING` | L0/L1 正式写入开始 | `LANDED`/`PARTIAL` |
| `PARTIAL` | 部分正式文件写入/失败/外部变化 | `ROLLED_BACK`/`BLOCKED` |
| `LANDED` | L0–L4 五份正式文件存在且 hash 链通过 | 结束 |
| `ROLLED_BACK` | 恢复 pre-hash 成功 | 结束 |
| `BLOCKED` | 无法安全恢复/校验 | Human |
| `ABORTED` | 未写正式文件 | 结束 |

## 9.1 Durability / R-19 gate

- journal intent/evidence/verified 顺序执行并 fsync 文件+父目录；失败 STOP。
- R-19 需 Human 单独风险接受；B9 规则批准不等于接受。
- 当前 R-19：NOT ACCEPTED；未接受不得正式写入。
- 外部写入/未知 hash：停止、保留 evidence、交 Human。

## 10.1 两套图

- **Primary Execution Sequence**：5 节点、4 边；只用于写入顺序。
- **Complete Hash Reference DAG**：5 节点、10 边；用于 hash 验证。
- 完整边：L0→L1/L2/L3/L4；L1→L2/L3/L4；L2→L3/L4；L3→L4。
- 不得用 Primary 四边代替 Complete 十边。
- 正式 L0–L4 文件当前 ABSENT；本次验证候选引用契约。

## 11. 写入顺序/hash

```text
L0 (ABSENT -> post) 
  -> L1 (refs L0)
  -> L2 (MANDATORY refs L0/L1)
  -> L3 (refs L2/L0/L1)
  -> L4 (refs L3/L2/L0/L1)
```

- 每步 journal：`state`, `layer`, `final_path`, `pre_hash` (`ABSENT` for new), `post_hash`, `exists`, `timestamp`。
- 下一步前复核上一步 final path + post_hash。
- Manifest 不包含自身/Receipt hash；Receipt 单向引用 Manifest。
- 无 SHA-256 环。

## 12. 回滚/PARTIAL

- L0 已落地、L1 未落地：`PARTIAL`；只回滚 L0（当前 hash == L0 post）；否则 `BLOCKED`。
- L1/L2/L3/L4 部分：逆序检查；只恢复当前 hash == 本次 post 的文件；pre-hash/未知外部修改不覆盖。
- 恢复后校验 pre_hash；成功 `ROLLED_BACK`；无法确认 `BLOCKED`。
- 不自动重试；需 Human 授权。

## 13. 并发边界

- `flock` 协作式；外部写者可能绕过。
- 单文件 temp+fsync+`os.replace`；多文件非原子。
- hash 检查与 replace 之间竞态不可消除；R-19。
- 冲突：停止、保留 evidence、`PARTIAL`；恢复不覆盖未知 hash。

## 14. 非本变更

- ADR-065 接受/doctor 修订；
- ISOLATION errata；
- A1 计划同步；
- ADR 索引 #16 更新；
- D17 runtime 规范；
- A1.1 授权；
- Git commit。

## 15. 结论

- L0/L1 的 staging→formal 步骤、hash、journal、PARTIAL/恢复、Receipt 验收已明确。
- **R4 historical conclusion (2026-12-13)**：路径当时为 PROPOSAL / NOT APPROVED，未创建正式记录。
- **Current**：路径已 APPROVED，但正式写入仍 NOT AUTHORIZED；R-19 NOT ACCEPTED。
- `LANDED` 要求 L0–L4 五份正式文件全部存在，staging 不算。
