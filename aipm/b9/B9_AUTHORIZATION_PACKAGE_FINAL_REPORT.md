# B9 Authorization Package — Final Report

| 字段 | 值 |
| --- | --- |
| 性质 | **PREP ONLY / NOT AUTHORIZED — final authorization package report** |
| 日期 | 2026-12-14 |
| Change ID | `M2.1-CHG-20261214-01-ADR064` |
| ADR-064 | 1.0.0 |
| Manifest | 1.2.6 |
| 状态 | **SELF_REVIEW_PASS（包）；R-19 已接受；R-23 HUMAN_ACCEPTED / CHATGPT_INDEPENDENT_CONTENT_VERIFICATION_PASS；正式落地 PENDING / NOT AUTHORIZED** |

---

## 1. 结论

已按 Human 批准输入编制正式落地授权包。五层路径、Change ID、ADR 1.0.0、Manifest 1.2.6、ADR 索引 #16 保留历史、18 冻结不变均已纳入。

**未创建/修改任何 L0–L4 正式文件；未执行正式写入。**

## 1.1 Candidate identity（完整 hash）

- Source：`docs/reviews/ADR_064_FINAL_REVISED_CANDIDATE.md`
- Bytes：**19,776**
- SHA-256：`22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f`
- L0 必须记录完整 64 hex；不得缩写/猜测。
- 已独立用 `shasum -a 256` 核对。

## 2. 已批准输入与 B9-R4.1 一致性

| 项 | 批准/当前 |
| --- | --- |
| B9 rules | APPROVED |
| Change ID | `M2.1-CHG-20261214-01-ADR064` |
| ADR-064 | 1.0.0 |
| Manifest | 1.2.6 |
| ADR index #16 | 保留历史；不修改冻结文件；L0 权威 |
| 18 frozen | 不变 |
| L0 | `docs/ADR_M2_064_ACCEPTANCE_RECORD.md` CREATE |
| L1 | `docs/ADR_M2_064_CHANGE_RECORD_CORE.md` CREATE |
| L2 | `docs/adr/ADR-M2-064.md` UPDATE |
| L3 | `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` UPDATE |
| L4 | `docs/ADR_M2_064_LANDING_RECEIPT.md` CREATE |

**历史差异**：B9-R4.1 的 “Change ID/版本未分配” 是授权前快照；本包记录当前批准值，不修改旧包 hash。

## 3. 文件矩阵

| 层 | 操作 | 当前 | 输出 hash |
| --- | --- | --- | --- |
| L0 | CREATE | ABSENT | `TBD_AT_STAGING` |
| L1 | CREATE | ABSENT | `TBD_AT_STAGING` |
| L2 | UPDATE | 0.1.0 / `71c6199e394f8ccc3bcfcc0c11a13aad6da4aab41c414ca9ce2bb5766ef537b3` | `TBD_AT_APPLY` |
| L3 | UPDATE | 1.2.5 / `b62c6c1ce7ff720e969e572244b633c1f45ddf7d622be8a00ac49bd8abe3fc4a` | `TBD_AT_APPLY` |
| L4 | CREATE | ABSENT | `TBD_AT_APPLY` |

输出 hash 必须在实际内容生成后计算；未预填。

## 4. 图与引用

- Primary：**5 nodes / 4 edges**：`L0→L1→L2→L3→L4`。
- Complete Hash DAG：**5 nodes / 10 edges**：
  `L0→L1, L0→L2, L1→L2, L0→L3, L1→L3, L2→L3, L0→L4, L1→L4, L2→L4, L3→L4`。
- Candidate 是 L0 外部输入；不是 DAG 节点，不计节点/边。
- L2 **MANDATORY** 引用 L0/L1 final hash。
- cycle=false；Complete 包含 Primary。

## 5. L0/L1 正式落地

- L0/L1 从 staging 写入正式路径；`pre=ABSENT`。
- temp 写 → fsync → 同一 FD 初始 hash → journal intent → fsync(journal_fd) → UPDATE backup → target precondition → **same-FD final reread/hash**（不匹配 → STOP/BLOCKED；禁止 CREATE no-replace 与 UPDATE os.replace）→ CREATE `renamex_np RENAME_EXCL`（fallback link + unlink temp）/ UPDATE `os.replace` → parent fsync → final hash == expected → journal verified → fsync(journal_fd)。
- L1 必须引用 L0 final hash。
- L0 已落地、L1 未落地 = `PARTIAL`；CREATE 不自动回滚；UPDATE 仅在经校验 backup + Human 授权后 ROLLED_BACK；未知外部 hash `BLOCKED`。
- **LANDED 要求 L0–L4 五份正式文件全部存在且 hash 链通过；staging 不算。**

## 5.1 Filesystem durability / journal

**Journal durability rule**：

- journal 首次创建：`fsync(journal_fd)` + `fsync(journal_parent_dir)`。
- 后续 record append：`fsync(journal_fd)`；仅在 journal rename/rotate/unlink 或目录项变化时再 `fsync(parent)`。
- `INTENT_PERSISTED`、`BACKUP_VERIFIED`、`POST_VERIFIED`、`VERIFIED` 均须 `fsync(journal_fd)` 后才算持久化。
- 任一 journal fsync 失败：STOP；不得继续 no-replace/replace。

- replace 前：temp fsync → 读 temp 计算完整 `expected_post_hash` → 验证 staging → journal intent（含 operation/pre_state/pre_hash/expected/temp identity）→ fsync(journal_fd)（仅首次创建另 fsync parent）。
- UPDATE：backup → fsync → fsync parent → 重读 backup == 完整 pre_hash → journal BACKUP_VERIFIED → fsync。
- replace 前复核 target；随后从同一 temp FD 再重读完整内容并计算 SHA-256，与 expected_post_hash 比较；若 final same-FD reread/hash 失败、同一 FD 身份检查失败、读取失败，或 SHA-256 != expected_post_hash：立即 STOP/BLOCKED；禁止任何最终写入（CREATE no-replace，包括 renamex_np(RENAME_EXCL) 或 link fallback；以及 UPDATE os.replace）。
- 仅复核通过后：CREATE 使用 `renamex_np(RENAME_EXCL)`（失败回退 `link`；EEXIST STOP；均不可用 BLOCKED），UPDATE 使用 `os.replace`。
- replace 后：parent fsync → final hash == expected_post_hash → post-evidence fsync → verified fsync(journal_fd)。
- 不得 replace 后才首次计算 expected_post_hash；多文件不是原子事务。
- R-23：同 inode/size 不保证 temp 内容不变；R-23 Human acceptance **ACCEPTED BY HUMAN — 2026-12-14**; ChatGPT independent content verification PASS；**CREATE 和 UPDATE** 均须在各自最终写入前从同一 temp FD 完整重读并 SHA-256 校验；失败/不匹配 → STOP/BLOCKED，禁止任何最终写入（CREATE no-replace 与 UPDATE os.replace）。这是检测措施，不消除 R-23 残余风险。
- macOS 实测 RENAME_EXCL=4 与 link 对已存在目标 EEXIST；os.replace 会覆盖（仅 UPDATE）。
- 无法证明归属或未知 hash：BLOCKED；不得仅凭存在删除 CREATE final。

Journal 字段统一为：

```text
change_id, layer, operation, target_path
pre_state, pre_hash, staging_hash, expected_post_hash
temp_path, temp_identity
backup_path (UPDATE; backup_hash at BACKUP_VERIFIED)
journal_state, execution_state, timestamp
```

## 6. 预检结果

- L0/L1/L4：ABSENT。
- L2 pre：`71c6199e394f8ccc3bcfcc0c11a13aad6da4aab41c414ca9ce2bb5766ef537b3`。
- L3 pre：`b62c6c1ce7ff720e969e572244b633c1f45ddf7d622be8a00ac49bd8abe3fc4a`。
- ADR-065：`2d6de66e62d45c449ae71cb745290ad66b786210ee1ca891d95a2fb80a243b6e`，不变。
- A1：`115a5452433bf3a7e0f4b3e6a5c10a5d29e919bde4033c548d7075345c08f1c9`，不变。
- ISOLATION：`8fa2f36d1426ce2032a377a1ea124eb317eff61a772c0c59aa35bd548f9850da`，不变。
- 冻结记录：`13a4b19ec17d9785731966418e7d0a21fea137a75870f0f16101c97b7985b076`，不变。
- ADR 索引 #16：`3a987978c7143aaa5175e5b3e22d19c0e69f7fa4dbfeb222b0167e7aaa283b01`，不变。
- Git HEAD：`ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182`；branch `main`；staged 空；6 diff / +127 / −64。
- 18 冻结文件：18/18。

## 6.1 R-19 risk acceptance

- R-19：协作式 flock、外部写者、UPDATE os.replace 的 hash/replace TOCTOU；CREATE 目标覆盖由 RENAME_EXCL/link 防止；temp 内容见 R-23。
- **B9 规则批准不等于 R-19 风险接受。**
- 当前：**ACCEPTED（2026-12-14；风险未消除）**。
- 未获得 Human 单独风险接受：不得执行正式写入；STOP。
- 外部写入/未知 hash：停止、保留 evidence、交 Human。

## 7. 红队发现与修复

1. **Candidate 缩写**：授权包/预检/执行计划已改为完整 `22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f` 64 hex；源文件独立核对。
2. **Durability 缺口**：已补父目录 fsync、journal/evidence fsync 顺序、任一同步失败 STOP。
3. **R-19 风险接受**：Human 于 2026-12-14 已接受；风险未消除；正式落地仍 PENDING。
4. **R4.1 历史快照与当前批准值冲突**：R4.1 Manifest 显示未分配；已明确为历史快照，不修改旧包，当前值记录在本包。
5. **输出 hash 不可预知**：禁止预填；矩阵使用 `TBD_AT_STAGING`/`TBD_AT_APPLY`。
6. **R-22 实际文件 ABSENT**：当前无法验证实际 L0–L4 字节引用；仅验证候选契约，未虚假声明。
7. **R-19 并发竞态**：保留协作式 flock + 不可消除竞态；未声称彻底防止。
8. **D16/D17 边界**：ADR-065/ISOLATION/参数 gap 未解除；A1.1 NOT AUTHORIZED。
9. **路径冲突**：L0/L1/L4 当前 ABSENT；若执行时存在即 STOP。
10. **状态机**：DRAFT/PREPARED/APPLYING/PARTIAL/LANDED/ROLLED_BACK/BLOCKED/ABORTED 明确；LANDED 需五份正式文件。

## 8. 最终验收清单

- [ ] L0–L4 五份正式文件存在
- [ ] 10 条 hash 引用全部验证
- [ ] Manifest 1.2.6 生效
- [ ] ADR 索引 #16 未改
- [ ] 18 冻结/记录未变
- [ ] Git HEAD/branch/staged/6 diff 保持
- [ ] L2/L3 pre-hash 正确
- [ ] Receipt 记录五个 exists=true
- [ ] 无 PARTIAL/未知 hash

## 9. 尚存风险/SPEC GAP

### R-23 — temp content residual risk

| 字段 | 内容 |
| --- | --- |
| 风险性质 | 同 inode/size 的 temp 内容可变；同用户/root 可在 hash 后改写 temp |
| 当前状态 | **ACCEPTED BY HUMAN — 2026-12-14 / CHATGPT_INDEPENDENT_CONTENT_VERIFICATION_PASS**（R-23-v1） |
| 缓解措施 | CREATE 和 UPDATE 均在各自最终写入前从同一 temp FD 完整重读并校验 SHA-256；CREATE no-replace 防目标覆盖；失败/不匹配 STOP/BLOCKED；禁止任何最终写入（CREATE no-replace，包括 renamex_np(RENAME_EXCL) 或 link fallback；以及 UPDATE os.replace）。 |
| 缓解限制 | FD 重读/最终 hash 只能检测，不能绝对阻止；inode/size 不保证内容不变；不消除 R-23 |
| Precheck FAIL 条件 | R-23 未接受、接受记录缺失/不可核验、或版本不匹配 R-23-v1 |
| Human 决策 | **ACCEPTED BY HUMAN — 2026-12-14**；接受范围不扩大 |
| Acceptance record | `aipm/b9/R23_HUMAN_RISK_ACCEPTANCE_RECORD.md`；fixed commit `ea66938376498fd6757a32cb3d7bb036aba8c3fd`；URL https://github.com/liguanglong11/aipm-artifacts/blob/ea66938376498fd6757a32cb3d7bb036aba8c3fd/aipm/b9/R23_HUMAN_RISK_ACCEPTANCE_RECORD.md；SHA-256 `bd9b18e0800ea1e4a4a2b572de94c6ec844d90ab7a40fb049aae3222c4c63928` |
| Verification | **CHATGPT INDEPENDENT CONTENT VERIFICATION PASS — 2026-12-14**; ChatGPT checked fixed-commit online text and cross-file references; did not independently recompute the seven-file SHA-256. |

Both CREATE and UPDATE require a final complete reread and SHA-256 verification from the same temp FD immediately before their respective final write operation. This is a detection measure only; it does not eliminate the residual R-23 risk.

- D04/D19 有限身份/TOCTOU；
- D13/D15 Sidecar 残余；
- D14 ACL 实际 macOS 未验证；
- D16 需 ADR-065/ISOLATION 正式修订；
- D17 runtime WAL/sync/isolation 参数 gap；
- R-19 外部写者竞态；
- R-22 正式文件尚未存在，实际字节验证未执行；
- B9 正式执行仍需 Human 明确授权。

## 10. 交付文件

| 文件 | 字节 | SHA-256 | URL |
| --- | ---: | --- | --- |
| 授权包 | 13,096 | `4741df8488d802a374b20d7b3fc3f053377161a1a3381b5ce18a55c98256136c` | https://gcore.jsdelivr.net/gh/liguanglong11/aipm-artifacts@2a6102c8788ae968153c188a342f1d755ed32916/aipm/b9/B9_FORMAL_LANDING_AUTHORIZATION_PACKAGE.md |
| 预检矩阵 | 9,003 | `52c0f02b21456b5fe938402322dc663f084bc27e22f71fa7839b8bf658ecb424` | https://gcore.jsdelivr.net/gh/liguanglong11/aipm-artifacts@623eb3e6c954069fdcf97c299fc031b865a0be3a/aipm/b9/B9_FORMAL_LANDING_PRECHECK_MATRIX.md |
| STOP/恢复方案 | 13,360 | `aafc57168804aab6b0645ac6e965f278b5861fdbad4d787f2632b5d1c95ef567` | https://gcore.jsdelivr.net/gh/liguanglong11/aipm-artifacts@d7b85b17be0bbb1fd2de7e8164aa1d27ca19a986/aipm/b9/B9_FORMAL_LANDING_STOP_AND_RECOVERY_PLAN.md |
| 执行计划（支持文件） | 15,038 | `28c278a0f6beb88bc13558dda389b3cc3ecff01b07b82f458120b3f741e1aa4d` | https://gcore.jsdelivr.net/gh/liguanglong11/aipm-artifacts@9bf0f139b9c157268a3f5510e15f48f555c74ab7/aipm/b9/B9_FORMAL_LANDING_EXECUTION_PLAN.md |
| 本报告 | — | — | 见最终交付记录（外部） |

## 10.1 本次引用修正

- 本轮修复 CREATE no-replace、temp 内容 R-23、13 点崩溃矩阵、Journal/backup 顺序、重复块与引用表。
- 六份文件均已重新发布；下表为当前固定版本。

## 11. 状态

- 准备包：**SELF_REVIEW_PASS**
- Precheck：**FAIL — FINAL B9 WRITE AUTHORIZATION NOT GRANTED; OTHER REQUIRED CHECKS INCOMPLETE**
- R-19：**ACCEPTED（2026-12-14；风险未消除）**
- R-23：**ACCEPTED BY HUMAN — 2026-12-14 / CHATGPT_INDEPENDENT_CONTENT_VERIFICATION_PASS**
- 执行：**PENDING HUMAN FINAL APPROVAL / NOT AUTHORIZED**
- 是否满足提交 ChatGPT 独立审查：**YES**
- 是否允许正式落地：**NO — 等待 Human 最终写入授权**

**PREP ONLY / NOT AUTHORIZED。**
