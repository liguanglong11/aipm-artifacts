# B9 Formal Landing Stop and Recovery Plan

| 字段 | 值 |
| --- | --- |
| 性质 | **PREP ONLY / NOT AUTHORIZED — stop/recovery plan** |
| 日期 | 2026-12-14 |
| Change ID | `M2.1-CHG-20261214-01-ADR064` |
| 事务声明 | **多文件写入不是单一原子事务** |
| 状态 | 不执行写入 |

---

## 1. 状态机

| 状态 | 进入条件 | 允许写入 | 退出 |
| --- | --- | --- | --- |
| `DRAFT` | 准备 | 否 | `PREPARED`/`ABORTED` |
| `PREPARED` | staging 完成、hash 记录；无正式写入 | 否 | `APPLYING`/`ABORTED` |
| `APPLYING` | 开始 L0 正式写入 | 是 | `LANDED`/`PARTIAL` |
| `PARTIAL` | 部分正式文件写入/hash/顺序失败/外部变化 | 否 | `ROLLED_BACK`/`BLOCKED` |
| `LANDED` | L0–L4 五份正式文件存在且 hash 链通过 | 否 | 结束 |
| `ROLLED_BACK` | 恢复到 pre-hash 成功 | 否 | 结束 |
| `BLOCKED` | 无法安全恢复/校验 | 否 | Human |
| `ABORTED` | 未写正式文件 | 否 | 结束 |

`LANDED` 不接受 staging 作为完成依据。

## 1.1 Journal/evidence 持久化顺序

1. `intent` journal → fsync journal + journal dir；
2. backup/evidence pre → fsync evidence + dir；
3. temp fsync → `os.replace` → parent dir fsync；
4. post_hash；
5. post-image/evidence → fsync evidence + dir；
6. `verified` journal → fsync journal + journal dir。

任一步失败：STOP，`PARTIAL`/`BLOCKED`；不得继续下一层。

## 2. Journal

每步记录：

```text
state
layer
final_path
pre_hash          # ABSENT for L0/L1/L4
post_hash         # after write
exists            # true/false
backup_path       # L2/L3
evidence_path     # pre/post copies
timestamp
operator
change_id
```

- 写入前写 `intent`；写入后写 `applied`；校验后写 `verified`。
- 任一步缺失 `verified`，不得进入下一步。
- Journal 与 evidence 放在受控目录；不覆盖正式文件。

## 3. 写入机制

### 3.1 新建 L0/L1/L4

1. 确认目标 `ABSENT`；若已存在 → STOP。
2. 在目标同目录写 temp 文件。
3. `fsync(temp)`。
4. `os.replace(temp, final)`。
5. `fsync(final_parent_dir)`。
6. 读取 final 计算 post_hash。
7. `exists=true` 且 post_hash == staging_hash。
8. 保存 post-image/evidence，fsync evidence 及父目录。
9. journal `verified`，fsync journal 及父目录。
10. 失败：`PARTIAL`；若 final 不是本次 post → `BLOCKED`，不覆盖。

### 3.2 更新 L2/L3

1. 计算当前 pre_hash；必须匹配 `71c6199e…`（L2）/`b62c6c1c…`（L3）。
2. 备份原文件；记录 pre_hash/backup。
3. 同目录 temp → fsync → `os.replace` → fsync parent dir。
4. 计算 post_hash；post-image/evidence fsync；journal `verified` fsync。
5. 失败：`PARTIAL`；不得覆盖未知 pre_hash。

### 3.3 顺序

```text
L0 CREATE → L1 CREATE → L2 UPDATE → L3 UPDATE → L4 CREATE
```

每步完成后才允许下一步；L1 必须引用 L0 final；L2 必须引用 L0/L1；L3 引用 L0/L1/L2；L4 引用 L0–L3。

## 4. PARTIAL 场景

### 4.1 L0 成功、L1 失败

- 状态 `PARTIAL`；L0 已正式存在，L1 未落地。
- 恢复检查：
  - L0 当前 hash == L0 post：可恢复 L0 backup/删除本次创建；
  - L0 当前 hash == pre（ABSENT）或未知：不覆盖；`BLOCKED`。
- 不得在 L1 未落地时继续 L2。

### 4.2 L2 失败

- L0/L1 成功；L2 可能已写入或未写入。
- 若 L2 当前 hash == L2 post：恢复 L2 备份；
- 否则 `BLOCKED`；不得用旧 Candidate 覆盖未知内容。

### 4.3 L3/L4 失败

- 逆序检查；只恢复当前 hash == 本次 post 的文件；
- pre_hash/未知外部 hash 不覆盖；保留 evidence；`BLOCKED`。
- L4 未完成不得称 LANDED。

## 5. 回滚规则

1. 停止新写入；标记 `PARTIAL`。
2. 逐文件检查当前 hash：
   - `pre_hash`：未改，跳过；
   - 本次 `post_hash`：可恢复备份/删除本次创建；
   - 其他：外部/未知，**不覆盖**；保留 evidence；`BLOCKED`。
3. 逆序恢复 L4→L3→L2→L1→L0（按实际写入）。
4. 校验 pre_hash；18/记录/索引不变。
5. 成功 `ROLLED_BACK`；失败 `BLOCKED`。
6. 不自动重试；需 Human 授权。

## 6. STOP CONDITIONS

| 条件 | 状态 | 动作 |
| --- | --- | --- |
| L0/L1/L4 路径已存在 | `ABORTED` | 不覆盖 |
| L2 pre != 71c6199e | `ABORTED` | 停止 |
| L3 pre != b62c6c1c | `ABORTED` | 停止 |
| L0/L1/L2/L3/L4 post 不匹配 | `PARTIAL` | 停止/恢复 |
| 外部写入/锁冲突/未知 hash | `PARTIAL`/`BLOCKED` | 保留 evidence |
| 18 冻结/记录/索引变化 | `BLOCKED` | 停止 |
| Manifest/ADR 引用不匹配 | `BLOCKED` | 停止 |
| 权限/沙箱拒绝 | `ABORTED` | 停止 |
| fsync/replace/parent fsync 失败 | `PARTIAL` | 恢复/ BLOCKED |
| R-19 未获单独接受 | `ABORTED` | 不写入 |
| 恢复无法确认 pre-hash | `BLOCKED` | Human |

## 6.1 R-19 单独风险接受门

- B9 规则批准 **不等于** 本次执行 R-19 接受。
- Human 必须单独接受：协作式 flock、外部写者、hash/replace TOCTOU、无法彻底防止覆盖。
- 当前：**NOT ACCEPTED**；未接受不得正式写入。
- 外部写入/未知 hash：停止、保留 evidence、交 Human，不覆盖、不重试。

## 7. R-19 并发残余

- `flock` 仅协作式；外部写者可不遵守。
- hash 检查与 `os.replace` 之间存在不可消除竞态；可能覆盖外部修改或写后才发现。
- 协议只能：单写者锁、hash 前后检查、temp/fsync/replace、evidence、`PARTIAL/BLOCKED`。
- **不能声称彻底防止外部并发写入。**

## 8. R-22 实际文件边界

- L0–L4 当前 ABSENT；
- 本次只能验证候选引用契约；
- 实际正式文件 hash/引用验证必须在未来授权落地时执行；
- 不得把预检称为已验收实际文件。

## 9. 授权边界

- 本计划不执行任何正式写入；
- 仅 Human 明确授权后才能按本计划执行；
- 不得扩大到 18 冻结、ADR-065/ISOLATION/A1 计划、产品/测试、SQL/Migration/A1.1；
- 不得 commit；不得改变 M2.1 基线。

**PREP ONLY / NOT AUTHORIZED。**
