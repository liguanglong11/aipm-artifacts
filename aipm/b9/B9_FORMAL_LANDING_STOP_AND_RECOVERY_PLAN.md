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
| `ROLLED_BACK` | 仅 UPDATE 有经校验 backup 且 Human 授权恢复 | 否 | 结束 |
| `BLOCKED` | 无法安全恢复/校验 | 否 | Human |
| `ABORTED` | 未写正式文件 | 否 | 结束 |

`LANDED` 不接受 staging 作为完成依据。

## 1.1 Journal intent 持久化顺序

**Journal durability rule**：

- journal 首次创建：`fsync(journal_fd)` + `fsync(journal_parent_dir)`。
- 后续 record append：`fsync(journal_fd)`；仅在 journal rename/rotate/unlink 或目录项变化时再 `fsync(parent)`。
- `INTENT_PERSISTED`、`BACKUP_VERIFIED`、`POST_VERIFIED`、`VERIFIED` 均须 `fsync(journal_fd)` 后才算持久化。
- 任一 journal fsync 失败：STOP；不得继续 no-replace/replace。

replace 前按以下顺序执行；任一步失败 STOP：

1. 预检 target：CREATE 必须 ABSENT；UPDATE 读取完整 SHA-256，必须等于批准的 `pre_hash`。
2. temp 写入 → `fsync(temp_fd)`。
3. 读取 temp 精确字节，计算完整 SHA-256，验证等于 staging hash；该值 = `expected_post_hash`。
4. journal `INTENT_PERSISTED`：写入 change_id/layer/operation/target/pre_state/pre_hash/staging_hash/expected_post_hash/temp_path/temp_identity/backup 信息；`fsync(journal_fd)`（仅首次创建 journal 时另 `fsync(journal_parent_dir)`）。
5. UPDATE：backup 创建 → `fsync(backup)` → `fsync(backup_parent_dir)` → 重新读取 backup 并验证 SHA-256 == 完整 `pre_hash` → journal `BACKUP_VERIFIED` + backup_path/backup_hash → fsync(journal_fd)（仅目录项变化时 fsync parent）。
6. replace 前复核 target：CREATE 仍 ABSENT；UPDATE 仍等于完整 `pre_hash`；target precondition 不匹配 → STOP。
7. **same-FD final reread/hash**：从同一 temp FD 重读完整内容并计算 SHA-256，与 expected_post_hash 比较；若 final same-FD reread/hash 失败、同一 FD 身份检查失败、读取失败，或 SHA-256 != expected_post_hash：立即 STOP/BLOCKED；禁止任何最终写入（CREATE no-replace，包括 renamex_np(RENAME_EXCL) 或 link fallback；以及 UPDATE os.replace）。
8. 仅第 4–7 步全部成功后才允许：**CREATE `renamex_np(..., RENAME_EXCL)`（失败回退 `link`）；UPDATE `os.replace`**。
9. `fsync(final_parent_dir)`；读取 final，SHA-256 == `expected_post_hash`。
10. post-evidence → fsync evidence/父目录；journal `POST_VERIFIED`/`VERIFIED` → fsync(journal_fd)（仅目录项变化时 fsync parent）。

**不得在 replace 后才首次计算或持久化 expected_post_hash。多文件不是单一原子事务。**

## 2. Journal 字段

```text
change_id
layer
operation (CREATE|UPDATE)
target_path
pre_state (ABSENT|PRESENT)
pre_hash (ABSENT|full 64)
staging_hash (full 64)
expected_post_hash (full 64)
temp_path
temp_identity (dev/ino/size + content hash; open FD held in-process, not journaled)
backup_path / backup_hash (UPDATE)
journal_state (INTENT_PERSISTED|BACKUP_VERIFIED|POST_VERIFIED|VERIFIED)
execution_state
timestamp
```

- `intent` 必须在 replace 前 fsync；`applied`/`verified` 在 replace 后。
- 仅凭 `exists` 不能判断文件归属。

## 3. 写入机制

### 3.1 新建 L0/L1/L4

1. 确认 target ABSENT；已存在 → STOP。
2. temp 写 → fsync(temp)。
3. 保持同一 temp FD，重读完整内容，计算完整 SHA-256 = expected_post_hash；验证 staging hash；若 initial hash != expected_post_hash：STOP；不得继续 journal/最终写入。
4. journal intent（operation=CREATE, pre_state=ABSENT, expected_post_hash, temp identity, layer, change_id）→ fsync(journal_fd)；仅首次创建 journal 时另 fsync(journal_parent_dir)。
5. 再次确认 target 仍 ABSENT；否则 STOP。
6. **same-FD final reread/hash**：从同一 temp FD 重读完整内容并计算 SHA-256，与 expected_post_hash 比较；若 final same-FD reread/hash 失败、同一 FD 身份检查失败、读取失败，或 SHA-256 != expected_post_hash：立即 STOP/BLOCKED；禁止任何最终写入（CREATE no-replace，包括 renamex_np(RENAME_EXCL) 或 link fallback；以及 UPDATE os.replace）。
7. **CREATE no-replace**：`renamex_np RENAME_EXCL`；EEXIST STOP；ENOTSUP/EINVAL 回退 `link` → fsync parent → unlink(temp) → fsync parent；两者失败/不可用 BLOCKED；不得 os.replace。
8. post-evidence fsync；journal POST_VERIFIED/VERIFIED → fsync(journal_fd)。

### 3.2 更新 L2/L3

1. 读取 target 完整 SHA-256；必须等于批准的完整 pre_hash；否则 STOP。
2. temp 写 → fsync → 读 temp → expected_post_hash；验证 staging。
3. journal intent（operation=UPDATE, pre_state=PRESENT, pre_hash, expected_post_hash, temp identity）→ fsync(journal_fd)。
4. backup → fsync → fsync backup parent → 重读 backup，SHA-256 == pre_hash；journal BACKUP_VERIFIED + backup hash → fsync(journal_fd)。
5. replace 前再次读取 target，必须仍等于 pre_hash；否则 STOP。
6. **same-FD final reread/hash**：紧接着从持有的同一 temp FD 重读完整内容，重新计算 SHA-256，并验证等于 expected_post_hash；若 final same-FD reread/hash 失败、同一 FD 身份检查失败、读取失败，或 SHA-256 != expected_post_hash：立即 STOP/BLOCKED；禁止任何最终写入（CREATE no-replace，包括 renamex_np(RENAME_EXCL) 或 link fallback；以及 UPDATE os.replace）。
7. 只有以上步骤全部成功，才允许 `os.replace` → fsync(parent dir) → final hash == expected_post_hash。
8. post-evidence fsync；journal POST_VERIFIED/VERIFIED → fsync(journal_fd)。

## 3.3 顺序

```text
L0 CREATE → L1 CREATE → L2 UPDATE → L3 UPDATE → L4 CREATE
```

每步完成后才允许下一步；L1 必须引用 L0 final；L2 必须引用 L0/L1；L3 引用 L0/L1/L2；L4 引用 L0–L3。

## 3.4 Crash-point Matrix

| # | 故障点 | 已持久化证据 | 可能磁盘状态 | 归属可证 | 自动恢复 | 结果 |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | intent 前崩溃 | 无/旧 journal | target=pre；temp 可能无 | 否 | 否 | STOP/BLOCKED |
| 2 | intent 后、temp 前（新协议不可达） | intent（旧/外来） | target=pre；无 temp identity | 否 | 否 | STOP/BLOCKED |
| 3 | temp 写后、fsync 前 | intent? 新协议 intent 在 temp fsync 后；若见旧 intent 视为异常 | target=pre；temp 可能不完整 | 否 | 否 | STOP/BLOCKED |
| 4 | temp fsync 后、expected journal 前 | 无新 intent | target=pre；temp 完整 | 无 journal identity | 否 | STOP/BLOCKED |
| 5 | expected journal 后、replace 前 | intent + expected + temp identity | target=pre；temp 完整 | 是（需 identity/hash 全匹配） | 仅可清理本次 temp；不删除 final | ABORTED/ BLOCKED |
| 6 | replace 后、parent fsync 前 | intent + expected | final 可能新，未持久 | 部分；不得仅凭 hash | 否 | STOP/BLOCKED |
| 7 | parent fsync 后、post-evidence 前 | intent + expected | final 新且持久 | 部分 | 否 | STOP/BLOCKED |
| 8 | post-evidence 后、verified 前 | intent + expected + evidence | final 新 | 部分 | 否 | STOP/PARTIAL |
| 9 | verified 后崩溃 | intent + expected + evidence + verified | final 新 | 该层可验证 | 仅可按 Gate 继续；不自动跨层 | PARTIAL/Human |
| 10 | 外部写入未知 hash | 现有 journal/evidence | 非 pre/expected | 否 | 否 | BLOCKED |
| 11 | backup 创建/验证失败 | intent | target 可能已变化；backup 不完整/不匹配 | 否 | 否 | STOP/BLOCKED |
| 12 | journal/parent fsync 失败 | 无可靠新 intent | target=pre 或新 | 否 | 否 | STOP/BLOCKED |
| 13 | CREATE no-replace EEXIST/不可用 | intent + expected + temp identity | final 外部已存在；temp 仍在 | 否 | 否 | STOP/BLOCKED |

**禁止**：仅凭文件存在删除 CREATE final；自动覆盖未知 hash；无法证明归属时自动恢复；把无法证明归属的状态标为 LANDED。

## 4. PARTIAL 场景

### 4.1 L0 成功、L1 失败

- 状态 `PARTIAL`；L0 已正式存在，L1 未落地。
- 恢复检查：
  - L0 当前 hash == expected_post_hash 且 journal/temp identity 可证：不自动删除/回滚 final；保留 backup/evidence，`BLOCKED`/Human；
  - L0 当前 hash == pre（ABSENT）或未知：不覆盖；`BLOCKED`。
  - 仅 replace 前的 temp 可在 identity/hash 全匹配时清理。
- 不得在 L1 未落地时继续 L2。

### 4.2 L2 失败

- L0/L1 成功；L2 可能已写入或未写入。
- L2 不自动恢复/删除：即使当前 hash == expected_post_hash，也只有 Human 授权且 backup/evidence 可证时才可恢复；否则 `BLOCKED`。
- 不得用旧 Candidate 覆盖未知内容。

### 4.3 L3/L4 失败

- 不自动删除/覆盖/回滚 final；保留 evidence；无法证明归属时 `BLOCKED`/Human。
- L4 未完成不得称 LANDED。

## 5. 回滚规则

1. 停止新写入；标记 `PARTIAL`。
2. 逐文件检查当前 hash：
   - `pre_hash`：未改，跳过；
   - 本次 `expected_post_hash` + journal/identity 可证：不自动删除/回滚 final；保留证据，`BLOCKED`/Human；
   - 其他：外部/未知，**不覆盖**；保留 evidence；`BLOCKED`。
3. 不在无 Human 授权时自动删除/回滚 final；只有 Human 明确授权且 backup/evidence 可证时才可恢复。
4. 校验 pre_hash；18/记录/索引不变。
5. `ROLLED_BACK` 仅适用于 UPDATE 且有经校验 backup、并获 Human 明确授权；CREATE 不自动删除/回滚，保持 `BLOCKED`/Human。
6. 不自动重试；需 Human 授权。

## 6. STOP CONDITIONS

| 条件 | 状态 | 动作 |
| --- | --- | --- |
| L0/L1/L4 路径已存在 | `ABORTED`（未写前）/`PARTIAL`（序列中） | 不覆盖 |
| L2/L3 pre 不匹配（已在序列中） | `PARTIAL`/`BLOCKED` | 停止，不覆盖 |
| L0/L1/L2/L3/L4 post 不匹配 | `PARTIAL` | 停止/恢复 |
| 外部写入/锁冲突/未知 hash | `PARTIAL`/`BLOCKED` | 保留 evidence |
| 18 冻结/记录/索引变化 | `BLOCKED` | 停止 |
| Manifest/ADR 引用不匹配 | `BLOCKED` | 停止 |
| 权限/沙箱拒绝 | `ABORTED`（未写前）/`PARTIAL`/`BLOCKED` | 停止 |
| fsync/replace/parent fsync 失败 | `PARTIAL` | 恢复/ BLOCKED |
| CREATE no-replace EEXIST/不可用 | `BLOCKED` | 不覆盖；保留 temp/evidence |
| R-19 接受缺失 | `ABORTED` | 不写入 |
| R-23 未接受 | `ABORTED` | Precheck FAIL；不写入 |
| R-23 接受记录缺失 | `ABORTED` | 不写入 |
| R-23 接受记录不可核验 | `ABORTED` | 不写入 |
| R-23 接受记录与 R-23-v1 版本不匹配 | `ABORTED` | 不写入 |
| 恢复无法确认 pre-hash | `BLOCKED` | Human |

## 6.1 R-19 单独风险接受门

- R-19 已由 Human 于 2026-12-14 接受；B9 规则批准本身不等于该风险接受。
- Human 必须单独接受：协作式 flock、外部写者、hash/replace TOCTOU、无法彻底防止覆盖。
- 当前：**ACCEPTED（2026-12-14）**；风险未消除，正式落地仍需授权。
- 外部写入/未知 hash：停止、保留 evidence、交 Human，不覆盖、不重试。

### R-23-v1 Acceptance Record

- Record: `aipm/b9/R23_HUMAN_RISK_ACCEPTANCE_RECORD.md`
- Fixed commit: `ea66938376498fd6757a32cb3d7bb036aba8c3fd`
- URL: https://github.com/liguanglong11/aipm-artifacts/blob/ea66938376498fd6757a32cb3d7bb036aba8c3fd/aipm/b9/R23_HUMAN_RISK_ACCEPTANCE_RECORD.md
- SHA-256: `bd9b18e0800ea1e4a4a2b572de94c6ec844d90ab7a40fb049aae3222c4c63928`
- Status: **ACCEPTED BY HUMAN — 2026-12-14**; verification **CHATGPT INDEPENDENT CONTENT VERIFICATION PASS — 2026-12-14**; ChatGPT checked fixed-commit online text and cross-file references; did not independently recompute the seven-file SHA-256.
- Record prepared; not formal landing authorization.

## 7. R-19 并发残余

- `flock` 仅协作式；外部写者可不遵守。
- UPDATE 的 `os.replace` 仍有不可消除竞态；CREATE 目标覆盖由 RENAME_EXCL/link 防止，但 temp 内容仍受 R-23 约束。
- 协议只能：单写者锁、hash 前后检查、temp/fsync/replace、evidence、`PARTIAL/BLOCKED`。
- **不能声称彻底防止外部并发写入。**

## 8. R-22 实际文件边界

- L0–L4 当前 ABSENT；
- 本次只能验证候选引用契约；
- 实际正式文件 hash/引用验证必须在未来授权落地时执行；
- 不得把预检称为已验收实际文件。

## 8.1 A1.1

A1.1 implementation: **NOT AUTHORIZED**。

## 9. 授权边界

- 本计划不执行任何正式写入；
- 仅 Human 明确授权后才能按本计划执行；
- 不得扩大到 18 冻结、ADR-065/ISOLATION/A1 计划、产品/测试、SQL/Migration/A1.1；
- 不得 commit；不得改变 M2.1 基线。

**PREP ONLY / NOT AUTHORIZED。**


