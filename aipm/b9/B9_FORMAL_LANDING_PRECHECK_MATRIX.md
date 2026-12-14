# B9 Formal Landing Precheck Matrix

| 字段 | 值 |
| --- | --- |
| 性质 | **PREP ONLY / NOT AUTHORIZED — precheck** |
| 日期 | 2026-12-14 |
| Change ID | `M2.1-CHG-20261214-01-ADR064` |
| ADR-064 | 1.0.0 |
| Manifest | 1.2.6 |
| Preparation / Document Integrity | **PASS**（本文档/证据完整性） |
| Formal Landing Precheck | **FAIL — FINAL B9 WRITE AUTHORIZATION NOT GRANTED; OTHER REQUIRED CHECKS INCOMPLETE** |
| 结论 | 未执行正式写入 |

---

## 1. 当前保护基线

| 文件 | 当前 SHA-256 | 要求 |
| --- | --- | --- |
| `docs/adr/ADR-M2-064.md` | `71c6199e394f8ccc3bcfcc0c11a13aad6da4aab41c414ca9ce2bb5766ef537b3` | L2 pre-hash |
| `docs/adr/ADR-M2-065.md` | `2d6de66e62d45c449ae71cb745290ad66b786210ee1ca891d95a2fb80a243b6e` | 不变 |
| `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` | `115a5452433bf3a7e0f4b3e6a5c10a5d29e919bde4033c548d7075345c08f1c9` | 不变 |
| `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` | `b62c6c1ce7ff720e969e572244b633c1f45ddf7d622be8a00ac49bd8abe3fc4a` | L3 pre-hash，1.2.5 |
| `docs/ISOLATION_AND_LOCK_SPEC.md` | `8fa2f36d1426ce2032a377a1ea124eb317eff61a772c0c59aa35bd548f9850da` | 不变 |
| `docs/M2_1_FORMAL_DESIGN_FREEZE_RECORD.md` | `13a4b19ec17d9785731966418e7d0a21fea137a75870f0f16101c97b7985b076` | 不变 |
| `docs/ADR_M2_052_066.md` #16 | `3a987978c7143aaa5175e5b3e22d19c0e69f7fa4dbfeb222b0167e7aaa283b01` | 不变 |

Git：HEAD `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182`；branch `main`；staged 空；6 tracked diff / +127 / −64（历史基线）。

18 份冻结文件：**18/18 hash 一致**；冻结记录未改。

## 2. 五层操作矩阵

| 层 | 正式路径 | 操作 | 当前 | 期望内容 | 输入依赖 | 输出 hash | 前置条件 | 验收 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L0 | `docs/ADR_M2_064_ACCEPTANCE_RECORD.md` | **CREATE** | ABSENT | Human decision、candidate `22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f`、D01–D20/HDC、条件/残余、Change ID、1.0.0/1.2.6 | Human 批准输入 | **TBD_AT_STAGING** | 路径不存在；无外部冲突 | exists；post=staging；hash 记录 |
| L1 | `docs/ADR_M2_064_CHANGE_RECORD_CORE.md` | **CREATE** | ABSENT | Change ID、五层路径/版本、执行/回滚、L0 final hash | L0 final hash | **TBD_AT_STAGING** | L0 已正式通过 | exists；post=staging；L1 引用 L0 |
| L2 | `docs/adr/ADR-M2-064.md` | **UPDATE** | Candidate / `71c6199e394f8ccc3bcfcc0c11a13aad6da4aab41c414ca9ce2bb5766ef537b3` | Accepted 1.0.0；MANDATORY L0/L1 hash；条件/残余 | L0/L1 final hash | **TBD_AT_APPLY** | L0/L1 已通过；pre=71c6199e394f8ccc3bcfcc0c11a13aad6da4aab41c414ca9ce2bb5766ef537b3 | version 1.0.0；L0/L1 hash 匹配 |
| L3 | `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` | **UPDATE** | 1.2.5 / `b62c6c1ce7ff720e969e572244b633c1f45ddf7d622be8a00ac49bd8abe3fc4a` | 1.2.6 overlay；引用 L2/L0/L1；不引用 L4/自身 | L0/L1/L2 final hash | **TBD_AT_APPLY** | L2 已通过；pre=b62c6c1ce7ff720e969e572244b633c1f45ddf7d622be8a00ac49bd8abe3fc4a | 1.2.6；18 文件不变 |
| L4 | `docs/ADR_M2_064_LANDING_RECEIPT.md` | **CREATE** | ABSENT | L0–L3 final hash、Manifest external hash、五个 exists=true | L0–L3 final hash | **TBD_AT_APPLY** | L0–L3 全部通过 | 五路径 exists；hash 链通过 |

> `TBD_AT_STAGING`/`TBD_AT_APPLY` 表示必须在实际内容生成后计算；本预检不得预填或猜测输出 hash。

## 3. 完整 Hash DAG

Primary（5/4，仅写入顺序）：

```text
L0→L1→L2→L3→L4
```

Complete（5/10）：

```text
L0→L1, L0→L2, L1→L2,
L0→L3, L1→L3, L2→L3,
L0→L4, L1→L4, L2→L4, L3→L4
```

- Candidate `22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f` 是 L0 外部输入，不计 DAG 节点/边；
- Complete 包含 Primary；cycle=false；
- 10 条边即实际 hash 验证输入。

## 3.1 Durability / Journal 验收

**Journal durability rule**：

- journal 首次创建：`fsync(journal_fd)` + `fsync(journal_parent_dir)`。
- 后续 record append：`fsync(journal_fd)`；仅在 journal rename/rotate/unlink 或目录项变化时再 `fsync(parent)`。
- `INTENT_PERSISTED`、`BACKUP_VERIFIED`、`POST_VERIFIED`、`VERIFIED` 均须 `fsync(journal_fd)` 后才算持久化。
- 任一 journal fsync 失败：STOP；不得继续 no-replace/replace。

- CREATE no-replace/UPDATE os.replace 前 journal intent 必须包含：change_id/layer/operation/target/pre_state/pre_hash/staging_hash/expected_post_hash/temp_path/temp_identity；UPDATE 还含 backup_path；backup_hash 在 BACKUP_VERIFIED 时写入。
- temp write → temp fsync → initial hash → journal intent → fsync(journal_fd)（首次创建另 fsync parent）→ UPDATE backup → target precondition → **same-FD final reread/hash**（不匹配 → STOP/BLOCKED；禁止任何最终写入，包括 CREATE no-replace 与 UPDATE os.replace）→ CREATE `renamex_np RENAME_EXCL`（EEXIST STOP；fallback link + unlink temp + fsync parent；均不可用 BLOCKED）/ UPDATE os.replace。
- CREATE 与 UPDATE 均须在各自最终写入前从同一 temp FD 重读完整内容/hash；失败/不匹配 → STOP/BLOCKED；禁止任何最终写入（CREATE no-replace 与 UPDATE os.replace）；不得仅凭 inode/size/FD 持有判断内容不变。
- replace 后 parent fsync → final hash == expected_post_hash → post-evidence fsync → verified fsync(journal_fd)。
- 任一 fsync/replace/post-hash/backup 验证失败 = STOP（PARTIAL/BLOCKED）。
- 不得在 replace 后才首次计算 expected_post_hash；其完整值必须在 replace 前写入并 fsync journal。
- 多文件不是原子事务。
- 无法证明文件归属 = BLOCKED，不得自动删除/覆盖。
- CREATE no-replace：macOS 实测 RENAME_EXCL=4 与 link 均 EEXIST；不得用 os.replace 降级。
- temp 同 inode/size 不保证内容不变（R-23）；保持 FD 并重读 hash。

Journal 字段统一为：

```text
change_id, layer, operation, target_path
pre_state, pre_hash, staging_hash, expected_post_hash
temp_path, temp_identity
backup_path (UPDATE; backup_hash at BACKUP_VERIFIED)
journal_state, execution_state, timestamp
```

## 4. 已批准值一致性

| 项 | Human 批准 | 本包 |
| --- | --- | --- |
| B9 rules | APPROVED | 使用 R4.1 模型 |
| Change ID | `M2.1-CHG-20261214-01-ADR064` | 记录 |
| ADR | 1.0.0 | 记录 |
| Manifest | 1.2.6 | 记录 |
| ADR index #16 | 保留历史 | 不修改 |
| 18 frozen | 不变 | 不修改 |
| L0–L4 paths | 指定 | 精确记录 |

**历史差异**：B9-R4.1 Manifest 的“未分配”字段是授权前快照；本包不修改旧包 hash，当前批准值以本包为准。

## 5. STOP 条件

| 条件 | 动作 |
| --- | --- |
| L0/L1/L4 已存在 | STOP；不覆盖 |
| L2 pre != `71c6199e394f8ccc3bcfcc0c11a13aad6da4aab41c414ca9ce2bb5766ef537b3` | STOP |
| L3 pre != `b62c6c1ce7ff720e969e572244b633c1f45ddf7d622be8a00ac49bd8abe3fc4a` | STOP |
| 任一输出 hash 不匹配 | STOP；PARTIAL |
| 外部写入/锁冲突/未知 hash | STOP；BLOCKED |
| 18 冻结/记录/ADR 索引变化 | STOP |
| 权限/沙箱拒绝 | STOP |
| fsync/replace/post-hash/parent fsync/backup 验证失败 | STOP；PARTIAL/BLOCKED |
| CREATE renamex_np/link EEXIST/不可用 | STOP；BLOCKED；不覆盖 |
| R-19 接受缺失（门禁保留；当前已记录接受） | STOP；NOT AUTHORIZED |
| R-23 Human 接受缺失 | Precheck FAIL；STOP；NOT AUTHORIZED |
| 恢复无法确认 pre-hash | STOP；BLOCKED |

## 5.1 R-19 预检

| 项 | 状态 |
| --- | --- |
| B9 rules approval | APPROVED |
| R-19 separate risk acceptance | **ACCEPTED / 2026-12-14 / 风险未消除** |
| R-23 temp-content risk acceptance | **HUMAN_ACCEPTED / CHATGPT_INDEPENDENT_CONTENT_VERIFICATION_PASS** |
| 可执行正式写入 | **NO — formal landing pending** |

**R-23-v1 Acceptance Record**: `aipm/b9/R23_HUMAN_RISK_ACCEPTANCE_RECORD.md`；fixed commit `ea66938376498fd6757a32cb3d7bb036aba8c3fd`；URL https://github.com/liguanglong11/aipm-artifacts/blob/ea66938376498fd6757a32cb3d7bb036aba8c3fd/aipm/b9/R23_HUMAN_RISK_ACCEPTANCE_RECORD.md；SHA-256 `bd9b18e0800ea1e4a4a2b572de94c6ec844d90ab7a40fb049aae3222c4c63928`；verification **CHATGPT INDEPENDENT CONTENT VERIFICATION PASS — 2026-12-14**; ChatGPT checked fixed-commit online text and cross-file references; did not independently recompute the seven-file SHA-256.。

## 5.2 A1.1

A1.1 implementation: **NOT AUTHORIZED**。

## 6. R-22 说明

L0–L4 正式文件当前 **ABSENT**；无法对实际正式文件做字节级 hash 引用验证。本预检验证的是候选引用契约（5/4 与 5/10）及路径/保护状态；实际文件验证只能在授权落地时进行。

## 7. 预检结论

**PRECHECK_FAIL — FINAL B9 WRITE AUTHORIZATION NOT GRANTED; OTHER REQUIRED CHECKS INCOMPLETE**

- 协议修复本身：SELF_REVIEW_PASS。
- 正式落地 Precheck：FAIL；不得开始执行。
- R-19：ACCEPTED；R-23：HUMAN_ACCEPTED / CHATGPT_INDEPENDENT_CONTENT_VERIFICATION_PASS；A1.1：NOT AUTHORIZED。


