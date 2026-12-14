# B9 Final Formal Landing Authorization Request

| 字段 | 值 |
| --- | --- |
| 性质 | **PREP ONLY — FINAL AUTHORIZATION REVIEW REQUEST** |
| 日期 | 2026-12-14 |
| Change ID | `M2.1-CHG-20261214-01-ADR064` |
| ADR-064 | **1.0.0** |
| Manifest | **1.2.6** |
| R-19 | **ACCEPTED（Human 已知残余风险接受；风险未消除）** |
| B9 formal landing write authorization | **PENDING HUMAN FINAL APPROVAL** |
| A1.1 | **NOT AUTHORIZED** |
| M2.1 freeze baseline | **UNCHANGED** |

---

## 0. Document lineage / 五份准备文件

本请求基于以下五份 B9 准备文件；本轮已按审计修复并重新发布，以下 hash 为修复后的固定版本：

| 文件 | SHA-256 |
| --- | --- |
| `B9_FORMAL_LANDING_AUTHORIZATION_PACKAGE.md` | `4741df8488d802a374b20d7b3fc3f053377161a1a3381b5ce18a55c98256136c` |
| `B9_FORMAL_LANDING_PRECHECK_MATRIX.md` | `52c0f02b21456b5fe938402322dc663f084bc27e22f71fa7839b8bf658ecb424` |
| `B9_FORMAL_LANDING_STOP_AND_RECOVERY_PLAN.md` | `aafc57168804aab6b0645ac6e965f278b5861fdbad4d787f2632b5d1c95ef567` |
| `B9_FORMAL_LANDING_EXECUTION_PLAN.md` | `28c278a0f6beb88bc13558dda389b3cc3ecff01b07b82f458120b3f741e1aa4d` |
| `B9_AUTHORIZATION_PACKAGE_FINAL_REPORT.md` | `f63b6b7976040c8a9602a7dbc64906981ec4bd1e5ec66c932c1020802533fb0b` |

修复前的历史版本中的 `R-19 NOT ACCEPTED` 仅作为历史；修复后的五份文件与本请求均记录 2026-12-14 Human 的 R-19 接受决定。其他规则/路径/版本继续沿用。

## 1. Human Approval Snapshot

| 项目 | 当前状态 |
| --- | --- |
| B9 Change ID / Version Governance Rules | **APPROVED** |
| Change ID `M2.1-CHG-20261214-01-ADR064` | **APPROVED** |
| ADR-064 version 1.0.0 | **APPROVED** |
| Manifest version 1.2.6 | **APPROVED** |
| L0–L4 五层正式文件路径 | **APPROVED** |
| ADR Index #16 历史索引保留方案 | **APPROVED** |
| R-19 residual risk acceptance | **ACCEPTED（Human 2026-12-14；残余不消除）** |
| R-23 temp content residual risk acceptance | **ACCEPTED BY HUMAN — 2026-12-14 / CHATGPT_INDEPENDENT_CONTENT_VERIFICATION_PASS** |
| B9 formal landing write authorization | **PENDING HUMAN FINAL APPROVAL** |
| A1.1 implementation authorization | **NOT AUTHORIZED** |
| M2.1 freeze baseline | **UNCHANGED** |

> APPROVED 只表示对应规则/身份/版本/路径/风险接受已获 Human 决策；不代表 L0–L4 已写入，也不代表正式落地已获授权。

## 2. R-19 Human Risk Acceptance Record

- 决定日期：**2026-12-14**
- 决定：Human **接受**以下残余风险，且明确理解风险未消除：
  1. `flock` 是协作式锁，无法约束不遵守协议的外部写入者。
  2. Hash 检查与 UPDATE `os.replace` 之间存在 TOCTOU 窗口；CREATE 目标创建由 RENAME_EXCL/link 防止覆盖。
  3. 外部修改仍可能发生；现有机制只能检测、停止、保留证据并交由 Human 处理，不能彻底消除竞态。
- 该接受不等于风险被消除，也不等于正式落地已获授权。
- 正式写入仍必须满足本请求的 Precheck、Durability、STOP 和最终授权条件。

## 2.1 R-23 Human Risk Acceptance Gate

- **Risk Version：R-23-v1**。
- R-23 性质：同用户/root 仍可能在 hash 计算后修改 temp；保持 temp FD、同 FD 重读、最终 hash 只能检测，不能绝对阻止。
- 检测到 temp/final hash 与 expected_post_hash 不匹配：必须 STOP/BLOCKED；禁止任何最终写入（CREATE no-replace，包括 renamex_np(RENAME_EXCL) 或 link fallback；以及 UPDATE os.replace）。
- 接受 R-23 不代表风险消失。
- 接受 R-23 不代表批准 B9 正式落地。
- 若未获得 Human 明确接受：Precheck 必须 FAIL，正式落地不得开始。
- **当前状态：ACCEPTED BY HUMAN — 2026-12-14 / CHATGPT_INDEPENDENT_CONTENT_VERIFICATION_PASS。**
- Human 原始决定：**“我明确接受 R-23-v1 残余风险。该接受仅针对风险决策，不授权 B9 正式落地，也不授权 A1.1。请继续执行接受记录准备和后续独立核验。”**
- 独立证据：`aipm/b9/R23_HUMAN_RISK_ACCEPTANCE_RECORD.md`；fixed commit `ea66938376498fd6757a32cb3d7bb036aba8c3fd`；URL https://github.com/liguanglong11/aipm-artifacts/blob/ea66938376498fd6757a32cb3d7bb036aba8c3fd/aipm/b9/R23_HUMAN_RISK_ACCEPTANCE_RECORD.md；SHA-256 `bd9b18e0800ea1e4a4a2b572de94c6ec844d90ab7a40fb049aae3222c4c63928`。
- 记录已准备；**CHATGPT INDEPENDENT CONTENT VERIFICATION PASS — 2026-12-14**（ChatGPT checked fixed-commit online text and cross-file references; did not independently recompute the seven-file SHA-256.）。Human 已接受 R-23，不等于风险消失，也不等于正式落地授权。

## 3. 正式落地文件清单

| 层 | 路径 | 操作 | 当前 |
| --- | --- | --- | --- |
| L0 | `docs/ADR_M2_064_ACCEPTANCE_RECORD.md` | **CREATE** | ABSENT |
| L1 | `docs/ADR_M2_064_CHANGE_RECORD_CORE.md` | **CREATE** | ABSENT |
| L2 | `docs/adr/ADR-M2-064.md` | **UPDATE 0.1.0→1.0.0** | Candidate / `71c6199e394f8ccc3bcfcc0c11a13aad6da4aab41c414ca9ce2bb5766ef537b3` |
| L3 | `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` | **UPDATE 1.2.5→1.2.6** | 1.2.5 / `b62c6c1ce7ff720e969e572244b633c1f45ddf7d622be8a00ac49bd8abe3fc4a` |
| L4 | `docs/ADR_M2_064_LANDING_RECEIPT.md` | **CREATE** | ABSENT |

### 3.1 内容来源与 Hash 规则

| 层 | 内容来源 | 引用依赖 | Hash 计算/验证 |
| --- | --- | --- | --- |
| L0 | Human ACCEPT WITH CONDITIONS、候选源、D01–D20/HDC、条件/残余、Change ID/版本/路径 | 候选完整 hash（外部输入） | staging 精确字节 SHA-256 → `L0_HASH` |
| L1 | L0 的 Change ID/路径/执行契约 | `L0_HASH` | staging 精确字节 SHA-256 → `L1_HASH` |
| L2 | WP4-R1 接受内容、ADR 1.0.0 | `L0_HASH`、`L1_HASH`（MANDATORY） | 更新后 exact bytes SHA-256 → `L2_HASH` |
| L3 | Manifest 1.2.5 + overlay 1.2.6 | `L0_HASH`、`L1_HASH`、`L2_HASH` | 更新后 exact bytes SHA-256 → `L3_HASH` |
| L4 | L0–L3 实际 final hash、Manifest external hash | `L0_HASH`–`L3_HASH` | 更新后 exact bytes SHA-256 → `L4_HASH` |

**候选身份（L0 必须记录完整 64 hex）**：

```text
Source: docs/reviews/ADR_064_FINAL_REVISED_CANDIDATE.md
Bytes: 19,776
SHA-256: 22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f
```

**所有输出 hash 均为 `TBD_AT_STAGING` / `TBD_AT_APPLY`，不得预填或猜测。**

## 4. 执行顺序与 DAG

Primary Execution Sequence：**5 nodes / 4 edges**

```text
L0 → L1 → L2 → L3 → L4
```

Complete Hash Reference DAG：**5 nodes / 10 edges**

```text
L0→L1, L0→L2, L1→L2,
L0→L3, L1→L3, L2→L3,
L0→L4, L1→L4, L2→L4, L3→L4
```

- Candidate 是 L0 外部输入，不属于五节点 DAG，不计节点/边。
- Complete 包含 Primary；cycle=false。
- L2 对 L0/L1 的引用是 **MANDATORY**。

## 5. Durability / Journal 顺序

**Journal durability rule**：

- journal 首次创建：`fsync(journal_fd)` + `fsync(journal_parent_dir)`。
- 后续 record append：`fsync(journal_fd)`；仅在 journal rename/rotate/unlink 或目录项变化时再 `fsync(parent)`。
- `INTENT_PERSISTED`、`BACKUP_VERIFIED`、`POST_VERIFIED`、`VERIFIED` 均须 `fsync(journal_fd)` 后才算持久化。
- 任一 journal fsync 失败：STOP；不得继续 no-replace/replace。

### 5.1 Journal intent（replace 前必须持久化）

```text
change_id, layer, operation, target_path
pre_state (ABSENT|PRESENT), pre_hash (ABSENT|full 64)
staging_hash (full 64), expected_post_hash (full 64)
temp_path, temp_identity (dev/ino/size + temp content hash; open FD held in-process, not journaled)
backup_path (UPDATE; backup_hash populated at BACKUP_VERIFIED)
journal_state, execution_state, timestamp
```

### 5.2 统一协议

1. 预检 target：CREATE 必须 ABSENT；UPDATE 完整 SHA-256 必须等于 `pre_hash`。
2. temp 写入 → `fsync(temp_fd)`。
3. 读 temp 精确字节，计算完整 SHA-256，验证等于 staging hash；该值 = `expected_post_hash`。
4. journal `INTENT_PERSISTED`，写入全部字段和 expected_post_hash；`fsync(journal_fd)`（仅首次创建 journal 时另 `fsync(journal_parent_dir)`）。
5. UPDATE：backup → `fsync(backup)` + `fsync(backup_parent_dir)` → 重读 backup，SHA-256 == `pre_hash` → journal `BACKUP_VERIFIED` + backup hash → fsync(journal_fd)（仅目录项变化时 fsync parent）。
6. replace 前复核 target：CREATE 仍 ABSENT；UPDATE 仍等于 `pre_hash`；target precondition 不匹配 → STOP。
7. **same-FD final reread/hash**：从同一 temp FD 重读完整内容，计算完整 SHA-256，与 `expected_post_hash` 比较；若 final same-FD reread/hash 失败、同一 FD 身份检查失败、读取失败，或 SHA-256 != expected_post_hash：立即 STOP/BLOCKED；禁止任何最终写入（CREATE no-replace，包括 renamex_np(RENAME_EXCL) 或 link fallback；以及 UPDATE os.replace）。
8. 仅第 4–7 步全部成功后才写入：**CREATE 用 `renamex_np(temp, final, RENAME_EXCL)`（失败回退 `link`）；UPDATE 用 `os.replace`**。
9. `fsync(final_parent_dir)`；读 final，SHA-256 == `expected_post_hash`。
10. post-evidence fsync；journal `POST_VERIFIED`/`VERIFIED` → fsync(journal_fd)。

**不得在 replace 后才首次计算/持久化 expected_post_hash。多文件不是单一原子事务。**

### 5.2.1 CREATE no-replace（macOS）

- macOS 实测：`RENAME_EXCL=4` 对已存在目标返回 EEXIST；`os.link` 对已存在目标返回 EEXIST；`os.replace` 会覆盖。
- CREATE 首选 `renamex_np(..., RENAME_EXCL)`；不可用回退 `link+unlink`；两者失败/不可用 -> **BLOCKED**，不得降级为 os.replace。
- 目标被外部创建：EEXIST -> STOP/PARTIAL，保留 temp/evidence，不覆盖。
- temp 与 final 必须同父目录/同文件系统；保持 temp FD 打开，no-replace 前从同一 FD 重读并验证 hash；若 final same-FD reread/hash 失败、同一 FD 身份检查失败、读取失败，或 SHA-256 != expected_post_hash：立即 STOP/BLOCKED；禁止任何最终写入（CREATE no-replace，包括 renamex_np(RENAME_EXCL) 或 link fallback；以及 UPDATE os.replace）。同 inode/size 不保证内容不变（R-23）。
- 最终 hash 不匹配/无法证明归属 -> BLOCKED；禁止任何最终写入（CREATE no-replace，包括 renamex_np(RENAME_EXCL) 或 link fallback；以及 UPDATE os.replace）。

### 5.3 Crash-point Matrix

| # | 故障点 | 已持久化证据 | 磁盘可能状态 | 归属可证 | 自动恢复 | 结果 |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | intent 前 | 无/旧 journal | target=pre；temp 可能无 | 否 | 否 | STOP/BLOCKED |
| 2 | intent 后、temp 前（新协议不可达） | intent（旧/外来） | target=pre；无 temp identity | 否 | 否 | STOP/BLOCKED |
| 3 | temp 写后、fsync 前 | 无新 intent | target=pre；temp 不完整 | 否 | 否 | STOP/BLOCKED |
| 4 | temp fsync 后、expected journal 前 | 无新 intent | target=pre；temp 完整 | 否 | 否 | STOP/BLOCKED |
| 5 | expected journal 后、replace 前 | intent + expected + temp identity | target=pre；temp 完整 | 需 identity/hash 全匹配 | 仅可清理本次 temp；不删除 final | ABORTED/BLOCKED |
| 6 | replace 后、parent fsync 前 | intent + expected | final 可能新，未持久 | 部分；不得仅凭 hash | 否 | STOP/BLOCKED |
| 7 | parent fsync 后、post-evidence 前 | intent + expected | final 新且持久 | 部分 | 否 | STOP/BLOCKED |
| 8 | post-evidence 后、verified 前 | intent + expected + evidence | final 新 | 部分 | 否 | STOP/PARTIAL |
| 9 | verified 后 | intent + expected + evidence + verified | final 新 | 该层可验证 | 仅可按 Gate 继续；不自动跨层 | PARTIAL/Human |
| 10 | 外部未知 hash | journal/evidence | 非 pre/expected | 否 | 否 | BLOCKED |
| 11 | backup 创建/验证失败 | intent | target 可能已变化；backup 不完整/不匹配 | 否 | 否 | STOP/BLOCKED |
| 12 | journal/parent fsync 失败 | 无可靠新 intent | target=pre 或新 | 否 | 否 | STOP/BLOCKED |
| 13 | CREATE no-replace EEXIST/不可用 | intent + expected + temp identity | final 外部已存在；temp 仍在 | 否 | 否 | STOP/BLOCKED |

**禁止**：仅凭文件存在删除 CREATE final；自动覆盖未知 hash；无法证明归属时自动恢复。

## 6. 状态机与 STOP/恢复

### 6.1 状态

```text
DRAFT → PREPARED → APPLYING → LANDED
                    ↘ PARTIAL → ROLLED_BACK
                    ↘ PARTIAL → BLOCKED
PREPARED → ABORTED
```

- `PREPARED`：staging 完成，无正式写入；
- `APPLYING`：正式写入开始；
- `PARTIAL`：部分写入/失败/外部变化；
- `LANDED`：L0–L4 五份正式文件存在且 10 条 hash 引用通过；
- `ROLLED_BACK`：仅 UPDATE 有经校验 backup 且 Human 授权恢复；CREATE 不自动删除/回滚 final；
- `BLOCKED`：无法安全恢复/校验；
- `ABORTED`：未写正式文件。

### 6.2 STOP 条件

- L0/L1/L4 目标已存在；
- L2 pre 不等于完整 `71c6199e394f8ccc3bcfcc0c11a13aad6da4aab41c414ca9ce2bb5766ef537b3`；
- L3 pre 不等于完整 `b62c6c1ce7ff720e969e572244b633c1f45ddf7d622be8a00ac49bd8abe3fc4a`；
- 任一 pre/expected/post hash 或引用不匹配；
- 外部写入/锁冲突/未知 hash；
- 18 冻结/记录、ADR 索引 #16 或其他保护文件变化；
- 权限不足/沙箱拒绝；
- fsync/replace/post-hash/parent fsync 失败；
- R-23 未接受；R-23 接受记录缺失；R-23 接受记录不可核验；R-23 接受记录与 R-23-v1 版本不匹配；
- 恢复无法证明文件归属。

### 6.3 恢复

- 只处理具有 journal identity + expected_post_hash + 完整 hash 证据的文件；
- 当前为 `pre_hash`：跳过；
- 当前为 `expected_post_hash` 且 journal 证明本次操作：可按 Gate 处理，不得仅凭存在删除 final；
- 外部/未知 hash：**不覆盖**，保留 evidence，`BLOCKED`，交 Human；
- 无 temp identity/expected hash：不得自动删除/替换；
- `ROLLED_BACK` 仅适用于 UPDATE 且有经校验 backup、并获 Human 明确授权；CREATE 不自动删除/回滚 final，保持 `BLOCKED`/Human；
- 不自动重试。

## 7. 写入前 Precheck

- [ ] Human 已批准 B9 规则/Change ID/ADR 1.0.0/Manifest 1.2.6/五层路径/ADR 索引方案。
- [ ] R-19 Human 接受已记录（2026-12-14）；仍理解风险未消除。
- [x] R-23-v1 Human 风险接受已记录（2026-12-14）；ChatGPT independent content verification PASS; SHA-256 of seven files not independently recomputed.
- [ ] 候选源完整 hash：`22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f`。
- [ ] L0/L1/L4：ABSENT。
- [ ] L2 pre：`71c6199e394f8ccc3bcfcc0c11a13aad6da4aab41c414ca9ce2bb5766ef537b3`。
- [ ] L3 pre：`b62c6c1ce7ff720e969e572244b633c1f45ddf7d622be8a00ac49bd8abe3fc4a`。
- [ ] 18 冻结/记录、ADR 索引 #16、ADR-065、A1、ISOLATION 未变。
- [ ] Git HEAD `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182`；branch `main`；staged 空；6 diff 不变。
- [ ] 单写者锁可获得；无外部写者。
- [ ] 最终 Human 写入授权声明已签署（本文件第 10 节，不得预填）。

## 8. 写入后验收 Gate

1. L0–L4 五份正式文件存在；
2. 10 条 Complete hash 引用逐条通过；
3. L2 包含 L0/L1 final hash；L3 包含 L0/L1/L2；L4 包含 L0–L3；
4. Manifest 1.2.6 生效，L3 不引用 L4/自身；
5. Receipt 记录五个 `exists=true` 和全部 final hash；
6. 18 冻结/记录、ADR 索引 #16、ADR-065、A1、ISOLATION 未变；
7. Git HEAD/branch/staged/6 diff 保持；
8. 状态 `LANDED`；无 PARTIAL/未知 hash。

## 9. 未解决 SPEC GAP / 外部依赖 / 残余

- D04/D19：有限身份验证、残余 TOCTOU；
- D13/D15：Sidecar 创建瞬间残余；
- D14：macOS ACL 实际验证未完成；
- D16：ADR-065/ISOLATION doctor 正式修订未完成；
- D17：WAL/sync/isolation 参数 SPEC GAP；
- HDC-6：DEFERRED；
- R-19：**Human 已接受**，但 flock 协作式/TOCTOU 风险未消除；
- R-22：L0–L4 尚未存在，实际正式文件字节验证只能在授权落地时进行；
- R-23：同 inode/size 不保证 temp 内容不变；重读/最终 hash 只能检测，不能绝对防止同用户/root 改写；不匹配 -> BLOCKED；禁止任何最终写入（CREATE no-replace，包括 renamex_np(RENAME_EXCL) 或 link fallback；以及 UPDATE os.replace）。
- ADR-065 仍 Candidate；A1.1 NOT AUTHORIZED。

## 10. Human 最终授权声明

> 本区必须由 Human 填写；当前为空，不得预填 APPROVED。

```text
[ ] I authorize B9 formal landing under this request.
[ ] I do not authorize B9 formal landing.

Human: ______________________________
Date:  ______________________________
Scope: L0–L4 only; no A1.1; no ADR-065/ISOLATION changes; no baseline change.
```

**在 Human 明确签署前，B9 正式落地授权仍为 PENDING / NOT AUTHORIZED。**

## 11. Request Status

- 审议材料：**SELF_REVIEW_PASS**
- Precheck：**FAIL — FINAL B9 WRITE AUTHORIZATION NOT GRANTED; OTHER REQUIRED CHECKS INCOMPLETE**
- R-19：**ACCEPTED（Human 2026-12-14；残余未消除）**
- R-23：**ACCEPTED BY HUMAN — 2026-12-14 / CHATGPT_INDEPENDENT_CONTENT_VERIFICATION_PASS**
- B9 formal landing：**PENDING HUMAN FINAL APPROVAL / NOT AUTHORIZED**
- A1.1：**NOT AUTHORIZED**
- M2.1 baseline：**UNCHANGED**
- 本文件不是正式批准、不是 L0–L4 文件、不是正式落地记录。
