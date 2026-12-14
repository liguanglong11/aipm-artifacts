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
| R-19 residual risk acceptance | **ACCEPTED（2026-12-14；风险未消除）** |
| R-23 temp content residual risk acceptance | **ACCEPTED BY HUMAN — 2026-12-14 / CHATGPT_INDEPENDENT_CONTENT_VERIFICATION_PASS** |
| B9 formal landing write authorization | **NOT AUTHORIZED** |
| A1.1 implementation authorization | **NOT AUTHORIZED** |

> 上述 APPROVED 仅表示规则、身份、版本或路径已获 Human 决策批准；**不代表正式文件已经写入，也不代表正式落地已获授权**。R-19 已接受但风险未消除，正式写入仍 PENDING。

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
- 记录 Git HEAD `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182`、branch、staged、6 diff、18 文件、freeze record hash。
- 确认候选源 `docs/reviews/ADR_064_FINAL_REVISED_CANDIDATE.md`（19,776 bytes）的完整 SHA-256 `22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f` 与接受对象一致。
- **R-23-v1 Human Acceptance 必须已记录且可核验**；缺失接受记录、无法核验、或接受记录与 R-23-v1 不匹配 → **STOP/ABORTED**；R-19 不得替代 R-23。
- R-23 HUMAN_ACCEPTED / CHATGPT_INDEPENDENT_CONTENT_VERIFICATION_PASS → 整体 Precheck 仍 FAIL（final B9 write authorization missing; other checks incomplete），不得开始正式写入。
- 获取单写者锁（建议路径待批准）；失败 → `ABORTED`。
- 若任一 L0/L1/L4 正式路径意外已存在 → `ABORTED`，不得覆盖。

## 3. 阶段 1 — staging（不构成正式落地）

- 在受控 staging 目录生成 L0/L1：
  - L0 Acceptance Record：Human decision、candidate hash、D01–D20/HDC、条件/残余、计划版本；不引用最终 ADR/Manifest/Receipt hash。
  - L1 Change Record Core：Change ID、五层文件清单/正式路径、计划版本、执行/回滚；引用 **L0 final hash**；不引用最终 Manifest/Receipt hash。
- 计算 staging hashes，写 journal。
- 状态：`PREPARED`。
- **staging 存在不等于 L0/L1 正式落地**；不得进入 LANDED 判断。

## 4. 阶段 2 — L0 CREATE

- target：`docs/ADR_M2_064_ACCEPTANCE_RECORD.md`；pre_state=ABSENT。
- 预检 target ABSENT；temp 写 → fsync(temp) → 保持同一 FD 重读完整内容/hash = expected_post_hash；验证 staging；若 initial hash != expected_post_hash：STOP；不得继续 journal/最终写入。
- journal intent：operation=CREATE、pre_state=ABSENT、target、expected_post_hash、temp_path/temp_identity、layer/change_id；fsync(journal_fd)（仅首次创建另 fsync parent）。
- replace 前再次确认 target ABSENT；否则 STOP。
- **same-FD final reread/hash**：从同一 temp FD 重读完整内容并计算 SHA-256，与 expected_post_hash 比较；若 final same-FD reread/hash 失败、同一 FD 身份检查失败、读取失败，或 SHA-256 != expected_post_hash：立即 STOP/BLOCKED；禁止任何最终写入（CREATE no-replace，包括 renamex_np(RENAME_EXCL) 或 link fallback；以及 UPDATE os.replace）。
- **CREATE no-replace**：`renamex_np(temp, final, RENAME_EXCL)`；EEXIST STOP；ENOTSUP/EINVAL 回退 `link` → fsync parent → unlink(temp) → fsync parent；两者失败/不可用 BLOCKED；不得降级 os.replace。
- fsync(parent dir) → final hash == expected_post_hash → post-evidence fsync → journal POST_VERIFIED/VERIFIED → fsync(journal_fd)。
- 失败：PARTIAL/BLOCKED；不自动删除 final。

## 5. 阶段 3 — L1 CREATE

- target：`docs/ADR_M2_064_CHANGE_RECORD_CORE.md`；pre_state=ABSENT；内容引用 L0 final hash。
- 同 L0 的 CREATE 协议；target precondition 后、no-replace 前执行同一 temp FD 重读/hash；若 final same-FD reread/hash 失败、同一 FD 身份检查失败、读取失败，或 SHA-256 != expected_post_hash：立即 STOP/BLOCKED；禁止任何最终写入（CREATE no-replace，包括 renamex_np(RENAME_EXCL) 或 link fallback；以及 UPDATE os.replace）。 L1 的 expected_post_hash 在 no-replace 前持久化。
- L0 已落地、L1 未完成 = PARTIAL；只清理可证明属于本次的 temp，不删除 final；未知/外部 BLOCKED。

## 6. 阶段 4 — L2 UPDATE

- target：`docs/adr/ADR-M2-064.md`；pre_hash = `71c6199e394f8ccc3bcfcc0c11a13aad6da4aab41c414ca9ce2bb5766ef537b3`。
- 读取 target，完整 SHA-256 必须等于 pre_hash；否则 STOP。
- temp 写 → fsync → 同一 FD 重读计算 expected_post_hash（ADR 1.0.0，MANDATORY 引用 L0/L1 hash）；若 initial hash != expected_post_hash：STOP；不得继续 journal/最终写入。
- journal intent（operation=UPDATE, pre_state=PRESENT, pre_hash, expected_post_hash, temp identity）→ fsync(journal_fd)。
- backup → fsync → fsync backup parent → 重读 backup，SHA-256 == pre_hash → journal BACKUP_VERIFIED + backup hash → fsync(journal_fd)。
- replace 前再次读取 target == pre_hash；否则 STOP。
- **same-FD final reread/hash**：紧接着从持有的同一 temp FD 重读完整内容，重新计算 SHA-256 并验证等于 expected_post_hash；若 final same-FD reread/hash 失败、同一 FD 身份检查失败、读取失败，或 SHA-256 != expected_post_hash：立即 STOP/BLOCKED；禁止任何最终写入（CREATE no-replace，包括 renamex_np(RENAME_EXCL) 或 link fallback；以及 UPDATE os.replace）。
- 只有上述步骤全部成功，才允许 os.replace → fsync(parent) → final == expected_post_hash → evidence fsync → journal verified → fsync(journal_fd)。

## 7. 阶段 5 — L3 UPDATE

- target：`docs/M2_1_DESIGN_FREEZE_MANIFEST.md`；pre_hash = `b62c6c1ce7ff720e969e572244b633c1f45ddf7d622be8a00ac49bd8abe3fc4a`。
- 内容为 Manifest 1.2.6 overlay；引用 L2/L0/L1；不引用 L4/自身。
- 执行同 L2 的 UPDATE 协议；target precondition 后、os.replace 前必须执行同一 temp FD 的 final reread/hash；若 final same-FD reread/hash 失败、同一 FD 身份检查失败、读取失败，或 SHA-256 != expected_post_hash：立即 STOP/BLOCKED；禁止任何最终写入（CREATE no-replace，包括 renamex_np(RENAME_EXCL) 或 link fallback；以及 UPDATE os.replace）。
- 18 份冻结文件/记录不得修改。

## 8. 阶段 6 — L4 CREATE

- target：`docs/ADR_M2_064_LANDING_RECEIPT.md`；pre_state=ABSENT。
- 内容引用 L0–L3 final hash 与 L3 external Manifest hash。
- 执行 CREATE no-replace 协议；target precondition 后、no-replace 前从同一 temp FD 重读/hash；若 final same-FD reread/hash 失败、同一 FD 身份检查失败、读取失败，或 SHA-256 != expected_post_hash：立即 STOP/BLOCKED；禁止任何最终写入（CREATE no-replace，包括 renamex_np(RENAME_EXCL) 或 link fallback；以及 UPDATE os.replace）。 expected_post_hash 在 no-replace 前持久化；最终 Receipt 是终点。
- 只有 L0–L4 五份正式文件全部存在且 10 条 hash 引用通过才可 LANDED；staging 不算。

## 8.1 Journal 字段（全层统一）

**Journal durability rule**：

- journal 首次创建：`fsync(journal_fd)` + `fsync(journal_parent_dir)`。
- 后续 record append：`fsync(journal_fd)`；仅在 journal rename/rotate/unlink 或目录项变化时再 `fsync(parent)`。
- `INTENT_PERSISTED`、`BACKUP_VERIFIED`、`POST_VERIFIED`、`VERIFIED` 均须 `fsync(journal_fd)` 后才算持久化。
- 任一 journal fsync 失败：STOP；不得继续 no-replace/replace。

```text
change_id, layer, operation, target_path
pre_state (ABSENT|PRESENT), pre_hash (ABSENT|full 64)
staging_hash (full 64), expected_post_hash (full 64)
temp_path, temp_identity (dev/ino/size + content hash; open FD held in-process, not journaled)
backup_path (UPDATE; backup_hash at BACKUP_VERIFIED)
journal_state, execution_state, timestamp
```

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
| `ROLLED_BACK` | 仅 UPDATE 有经校验 backup 且 Human 授权恢复 | 结束 |
| `BLOCKED` | 无法安全恢复/校验 | Human |
| `ABORTED` | 未写正式文件 | 结束 |

## 10.1 macOS CREATE no-replace evidence

- 实测 macOS 27.0.1：`renamex_np(..., RENAME_EXCL=4)` 对已存在目标 EEXIST；`os.link` 对已存在目标 EEXIST；`os.replace` 会覆盖（仅 UPDATE）。
- CREATE 在 no-replace 前从同一 FD 重读 hash；若 != expected_post_hash，STOP/BLOCKED；禁止任何最终写入（CREATE no-replace 与 UPDATE os.replace）。
- CREATE 使用 renamex_np；ENOTSUP/EINVAL 回退 link；两者不可用/失败 -> BLOCKED。
- temp 与 final 同目录/同 FS；temp 保持 FD；R-23 内容不可变残余。

## 10.2 Durability / R-19 gate

- journal intent/evidence/verified 顺序执行：journal record 后 fsync(journal_fd)；journal 首次创建/rename/rotate 后 fsync(parent)；失败 STOP。
- R-19 已由 Human 于 2026-12-14 接受；风险未消除。
- 正式写入仍 PENDING HUMAN FINAL APPROVAL。
- 外部写入/未知 hash：停止、保留 evidence、交 Human。

**R-23-v1 Acceptance Record**: `aipm/b9/R23_HUMAN_RISK_ACCEPTANCE_RECORD.md`；fixed commit `ea66938376498fd6757a32cb3d7bb036aba8c3fd`；URL https://github.com/liguanglong11/aipm-artifacts/blob/ea66938376498fd6757a32cb3d7bb036aba8c3fd/aipm/b9/R23_HUMAN_RISK_ACCEPTANCE_RECORD.md；SHA-256 `bd9b18e0800ea1e4a4a2b572de94c6ec844d90ab7a40fb049aae3222c4c63928`；**ACCEPTED BY HUMAN — 2026-12-14**；verification **CHATGPT INDEPENDENT CONTENT VERIFICATION PASS — 2026-12-14**; ChatGPT checked fixed-commit online text and cross-file references; did not independently recompute the seven-file SHA-256.。

## 10.3 两套图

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

- 每步 journal 使用 §8.1 统一字段：change_id, layer, operation, target_path, pre_state, pre_hash, staging_hash, expected_post_hash, temp_path, temp_identity, backup_path/backup_hash, journal_state, execution_state, timestamp。
- 下一步前复核上一步 final path + post_hash。
- Manifest 不包含自身/Receipt hash；Receipt 单向引用 Manifest。
- 无 SHA-256 环。

## 12. 回滚/PARTIAL

- L0 已落地、L1 未落地：`PARTIAL`；**不自动删除/回滚 final**；只有 Human 授权且 journal/backup/temp identity 可证时才恢复；否则 `BLOCKED`。
- 仅 replace 前、identity/hash 全匹配的 temp 可清理。
- L1/L2/L3/L4 部分：检查 journal/backup/identity；**不自动删除/覆盖/回滚 final**；只有 Human 授权且证据可证时才恢复；未知外部修改不覆盖。
- 恢复后校验 pre_hash；仅 UPDATE + 经校验 backup + Human 授权可 `ROLLED_BACK`；CREATE 不自动删除/回滚 final，无法确认 `BLOCKED`。
- 不自动重试；需 Human 授权。

## 13. 并发边界

- `flock` 协作式；外部写者可能绕过。
- UPDATE：单文件 temp+fsync+`os.replace`；CREATE：no-replace renamex_np/link；多文件非原子。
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
- **Current**：路径已 APPROVED；R-19 已接受；正式写入仍 PENDING / NOT AUTHORIZED。
- `LANDED` 要求 L0–L4 五份正式文件全部存在，staging 不算。
