# B9 Authorization Package — Final Report

| 字段 | 值 |
| --- | --- |
| 性质 | **PREP ONLY / NOT AUTHORIZED — final authorization package report** |
| 日期 | 2026-12-14 |
| Change ID | `M2.1-CHG-20261214-01-ADR064` |
| ADR-064 | 1.0.0 |
| Manifest | 1.2.6 |
| 状态 | **SELF_REVIEW_PASS（包）；R-19 未接受，执行 BLOCKED_BY_HUMAN / NOT AUTHORIZED** |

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
| L2 | UPDATE | 0.1.0 / `71c6199e…` | `TBD_AT_APPLY` |
| L3 | UPDATE | 1.2.5 / `b62c6c1c…` | `TBD_AT_APPLY` |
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
- 同目录 temp → fsync → `os.replace` → post_hash → exists → journal。
- L1 必须引用 L0 final hash。
- L0 已落地、L1 未落地 = `PARTIAL`；hash-gated 恢复；未知外部 hash `BLOCKED`。
- **LANDED 要求 L0–L4 五份正式文件全部存在且 hash 链通过；staging 不算。**

## 5.1 Filesystem durability

- CREATE/UPDATE：temp → fsync(temp) → os.replace → **fsync(parent dir)** → post_hash。
- journal intent/verified 与 evidence 均需 fsync 文件 + 父目录。
- 顺序：intent journal → backup/evidence pre → temp → replace → parent fsync → post hash → evidence post → verified journal。
- 任一 fsync/replace/post-hash 失败：STOP，进入 PARTIAL/BLOCKED；不得继续。
- 多文件写入不是单一原子事务。

## 6. 预检结果

- L0/L1/L4：ABSENT。
- L2 pre：`71c6199e394f8ccc3bcfcc0c11a13aad6da4aab41c414ca9ce2bb5766ef537b3`。
- L3 pre：`b62c6c1ce7ff720e969e572244b633c1f45ddf7d622be8a00ac49bd8abe3fc4a`。
- ADR-065：`2d6de66e…`，不变。
- A1：`115a5452…`，不变。
- ISOLATION：`8fa2f36d…`，不变。
- 冻结记录：`13a4b19e…`，不变。
- ADR 索引 #16：`3a987978…`，不变。
- Git HEAD：`ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182`；branch `main`；staged 空；6 diff / +127 / −64。
- 18 冻结文件：18/18。

## 6.1 R-19 risk acceptance

- R-19：协作式 flock、外部写者、hash 检查与 os.replace 之间的不可消除 TOCTOU。
- **B9 规则批准不等于 R-19 风险接受。**
- 当前：**NOT ACCEPTED / NOT RECORDED**。
- 未获得 Human 单独风险接受：不得执行正式写入；STOP。
- 外部写入/未知 hash：停止、保留 evidence、交 Human。

## 7. 红队发现与修复

1. **Candidate 缩写**：授权包/预检/执行计划已改为完整 `22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f` 64 hex；源文件独立核对。
2. **Durability 缺口**：已补父目录 fsync、journal/evidence fsync 顺序、任一同步失败 STOP。
3. **R-19 风险接受缺口**：已列为独立 Human 门；B9 规则批准不自动覆盖；当前 NOT ACCEPTED。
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
| 授权包 | 7,707 | `50513d205326a48dfeeb040bb67ce76f786680a0c173c14c23ab0d283f57e5f1` | https://gcore.jsdelivr.net/gh/liguanglong11/aipm-artifacts@b76cce7830e741b1320ba65d4fea64b7ac2bbd24/aipm/b9/B9_FORMAL_LANDING_AUTHORIZATION_PACKAGE.md |
| 预检矩阵 | 5,328 | `98e27a1993f3ab9ceabc7aa591e899211bd6037adfb0947bde2858eb8cbbe578` | https://gcore.jsdelivr.net/gh/liguanglong11/aipm-artifacts@32889425ba65fcac644566e2fde389a6cc70ddc6/aipm/b9/B9_FORMAL_LANDING_PRECHECK_MATRIX.md |
| STOP/恢复方案 | 6,058 | `a8d208a642d95b99a61164a54bd5329c06193157dd73ef3cabb1a1e07bfed336` | https://gcore.jsdelivr.net/gh/liguanglong11/aipm-artifacts@f53ff6f00e7a8248b39dd43b3c2fd2bba87b169e/aipm/b9/B9_FORMAL_LANDING_STOP_AND_RECOVERY_PLAN.md |
| 执行计划（支持文件） | 9,943 | `0291241c51bfff32149d6fe8418e2f2b50a2187bb1b8955ba921b4676ef107d3` | https://gcore.jsdelivr.net/gh/liguanglong11/aipm-artifacts@440583738d1a6165e687838e13636994c161945c/aipm/b9/B9_FORMAL_LANDING_EXECUTION_PLAN.md |
| 本报告 | — | — | 见最终交付记录（外部） |

## 10.1 本次引用修正

- 仅修正最终报告中 Execution Plan 支持文件行的旧 hash/URL；原因：该文件新增历史状态 Snapshot 后 hash 变化。
- 其他授权包文件未改。

## 11. 状态

- 准备包：**SELF_REVIEW_PASS**
- R-19：**NOT ACCEPTED**
- 执行：**BLOCKED_BY_HUMAN / NOT AUTHORIZED**
- 是否满足提交 ChatGPT 独立审查：**YES**
- 是否允许正式落地：**NO — 等待 Human 单独接受 R-19 并明确授权**

**PREP ONLY / NOT AUTHORIZED。**
