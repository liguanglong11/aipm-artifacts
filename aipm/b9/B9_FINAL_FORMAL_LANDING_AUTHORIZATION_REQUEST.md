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

本请求基于以下五份 B9 准备文件；它们是 **R-19 决定前/授权前快照**，本次不修改：

| 文件 | SHA-256 |
| --- | --- |
| `B9_FORMAL_LANDING_AUTHORIZATION_PACKAGE.md` | `50513d205326a48dfeeb040bb67ce76f786680a0c173c14c23ab0d283f57e5f1` |
| `B9_FORMAL_LANDING_PRECHECK_MATRIX.md` | `98e27a1993f3ab9ceabc7aa591e899211bd6037adfb0947bde2858eb8cbbe578` |
| `B9_FORMAL_LANDING_STOP_AND_RECOVERY_PLAN.md` | `a8d208a642d95b99a61164a54bd5329c06193157dd73ef3cabb1a1e07bfed336` |
| `B9_FORMAL_LANDING_EXECUTION_PLAN.md` | `0291241c51bfff32149d6fe8418e2f2b50a2187bb1b8955ba921b4676ef107d3` |
| `B9_AUTHORIZATION_PACKAGE_FINAL_REPORT.md` | `1a3f812ef7a0a6dfe016b153b9f0d3087ae7fa7e67b0e270a5c1317fead183d1` |

这些文件中的 `R-19 NOT ACCEPTED` 是历史快照；**本请求记录 2026-12-14 Human 的 R-19 接受决定**，为该状态的当前权威说明。其他规则/路径/版本继续沿用。

## 1. Human Approval Snapshot

| 项目 | 当前状态 |
| --- | --- |
| B9 Change ID / Version Governance Rules | **APPROVED** |
| Change ID `M2.1-CHG-20261214-01-ADR064` | **APPROVED** |
| ADR-064 version 1.0.0 | **APPROVED** |
| Manifest version 1.2.6 | **APPROVED** |
| L0–L4 五层正式文件路径 | **APPROVED** |
| ADR Index #16 历史索引保留方案 | **APPROVED** |
| R-19 residual risk acceptance | **APPROVED（接受残余，不消除风险）** |
| B9 formal landing write authorization | **PENDING HUMAN FINAL APPROVAL** |
| A1.1 implementation authorization | **NOT AUTHORIZED** |
| M2.1 freeze baseline | **UNCHANGED** |

> APPROVED 只表示对应规则/身份/版本/路径/风险接受已获 Human 决策；不代表 L0–L4 已写入，也不代表正式落地已获授权。

## 2. R-19 Human Risk Acceptance Record

- 决定日期：**2026-12-14**
- 决定：Human **接受**以下残余风险，且明确理解风险未消除：
  1. `flock` 是协作式锁，无法约束不遵守协议的外部写入者。
  2. Hash 检查与 `os.replace` 之间存在 TOCTOU 窗口。
  3. 外部修改仍可能发生；现有机制只能检测、停止、保留证据并交由 Human 处理，不能彻底消除竞态。
- 该接受不等于风险被消除，也不等于正式落地已获授权。
- 正式写入仍必须满足本请求的 Precheck、Durability、STOP 和最终授权条件。

## 3. 正式落地文件清单

| 层 | 路径 | 操作 | 当前 |
| --- | --- | --- | --- |
| L0 | `docs/ADR_M2_064_ACCEPTANCE_RECORD.md` | **CREATE** | ABSENT |
| L1 | `docs/ADR_M2_064_CHANGE_RECORD_CORE.md` | **CREATE** | ABSENT |
| L2 | `docs/adr/ADR-M2-064.md` | **UPDATE 0.1.0→1.0.0** | Candidate / `71c6199e…` |
| L3 | `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` | **UPDATE 1.2.5→1.2.6** | 1.2.5 / `b62c6c1c…` |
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

所有 CREATE/UPDATE 统一：

1. journal `intent`：写 journal 文件，`fsync(journal)`，`fsync(journal_parent_dir)`。
2. L2/L3 备份 pre-image：`fsync(backup)`，`fsync(backup_parent_dir)`。
3. 目标同目录 temp：写入，`fsync(temp_fd)`。
4. `os.replace(temp, final)`。
5. `fsync(final_parent_dir)`。
6. 读取 final 精确字节，计算 `post_hash`；验证 `exists=true`。
7. 写 post-image/evidence，`fsync(evidence)`，`fsync(evidence_parent_dir)`。
8. journal `verified`：`fsync(journal)`，`fsync(journal_parent_dir)`。

**任一 fsync/replace/post-hash/父目录 fsync 失败：STOP，进入 `PARTIAL` 或 `BLOCKED`；不得继续下一层。多文件写入不是单一原子事务。**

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
- `ROLLED_BACK`：恢复 pre-hash；
- `BLOCKED`：无法安全恢复/校验；
- `ABORTED`：未写正式文件。

### 6.2 STOP 条件

- L0/L1/L4 目标已存在；
- L2 pre != `71c6199e…` 或 L3 pre != `b62c6c1c…`；
- 任一 post_hash/引用不匹配；
- 外部写入/锁冲突/未知 hash；
- 18 冻结/记录、ADR 索引 #16 或其他保护文件变化；
- 权限不足/沙箱拒绝；
- fsync/replace/post-hash/parent fsync 失败；
- 恢复无法确认 pre-hash。

### 6.3 恢复

- 只恢复当前 hash 等于本次 `post_hash` 的文件；
- 当前为 `pre_hash`：跳过；
- 当前为外部/未知 hash：**不覆盖**，保留 evidence，`BLOCKED`，交 Human；
- 逆序 L4→L3→L2→L1→L0；成功 `ROLLED_BACK`，失败 `BLOCKED`；
- 不自动重试。

## 7. 写入前 Precheck

- [ ] Human 已批准 B9 规则/Change ID/ADR 1.0.0/Manifest 1.2.6/五层路径/ADR 索引方案。
- [ ] R-19 Human 接受已记录（2026-12-14）；仍理解风险未消除。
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
- R-19：**ACCEPTED（Human 2026-12-14；残余未消除）**
- B9 formal landing：**PENDING HUMAN FINAL APPROVAL**
- A1.1：**NOT AUTHORIZED**
- M2.1 baseline：**UNCHANGED**
- 本文件不是正式批准、不是 L0–L4 文件、不是正式落地记录。
