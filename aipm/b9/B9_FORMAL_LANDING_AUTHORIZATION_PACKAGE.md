# B9 Formal Landing Authorization Package

| 字段 | 值 |
| --- | --- |
| 性质 | **PREP ONLY / NOT AUTHORIZED — Human authorization package** |
| 日期 | 2026-12-14 |
| Change ID | `M2.1-CHG-20261214-01-ADR064`（Human approved） |
| ADR-064 version | **1.0.0**（Human approved） |
| Manifest version | **1.2.6**（Human approved） |
| ADR Index #16 | 保留历史，不修改冻结文件；L0 为接受状态权威 |
| 18 frozen | 不修改 |
| 执行状态 | **NOT AUTHORIZED — no formal writes** |

---

## 1. 目的与边界

本包只供 Human 最终审议是否授权正式落地。它不创建/修改 L0–L4，不创建正式记录，不执行 SQL/Migration/A1.1，不 commit。

**B9-R4.1 是授权前准备快照**：其中“Change ID/版本未分配”是历史状态；本包记录当前 Human 已批准值，不修改旧包 hash。

## 2. 已批准输入

| 输入 | 批准值 |
| --- | --- |
| B9 规则 | **APPROVED**（Change ID/版本治理、无环模型、状态机、回滚） |
| Change ID | `M2.1-CHG-20261214-01-ADR064` |
| ADR-064 | **1.0.0** |
| Manifest | **1.2.6** |
| ADR Index #16 | 保留历史内容；不修改冻结文件；L0 为权威 |
| 18 frozen | **不变** |
| L0 | `docs/ADR_M2_064_ACCEPTANCE_RECORD.md` — CREATE |
| L1 | `docs/ADR_M2_064_CHANGE_RECORD_CORE.md` — CREATE |
| L2 | `docs/adr/ADR-M2-064.md` — UPDATE |
| L3 | `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` — UPDATE |
| L4 | `docs/ADR_M2_064_LANDING_RECEIPT.md` — CREATE |

## 3. 五层操作摘要

| 层 | 操作 | 输入 | 输出 |
| --- | --- | --- | --- |
| L0 | CREATE | Human ACCEPT WITH CONDITIONS、候选 `22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f`、D01–D20/HDC | L0 final hash（TBD at staging） |
| L1 | CREATE | L0 final hash、Change ID、五层路径/版本 | L1 final hash（TBD） |
| L2 | UPDATE 0.1.0→1.0.0 | L0/L1 final hash；ADR accepted content | L2 final hash（TBD） |
| L3 | UPDATE 1.2.5→1.2.6 | L0/L1/L2 final hash | L3 external hash（TBD） |
| L4 | CREATE | L0–L3 final hash、Manifest external hash | L4 final hash（TBD） |

**所有输出 hash 必须在 staging/写入后计算；本包不得预填虚假 hash。**

## 3.1 Candidate identity

- Source：`docs/reviews/ADR_064_FINAL_REVISED_CANDIDATE.md`
- Bytes：**19,776**
- SHA-256：`22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f`
- L0 必须记录上述**完整 64 hex**；不得使用缩写/猜测值。
- 该 hash 已独立用 `shasum -a 256` 核对；不依赖历史摘要。

## 4. 五层内容要求

### L0 Acceptance Record

- Human decision：ACCEPT WITH CONDITIONS；
- accepted object：WP4-R1 candidate `22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f`；source `docs/reviews/ADR_064_FINAL_REVISED_CANDIDATE.md`；bytes 19,776。
- Change ID、ADR 1.0.0、Manifest 1.2.6、五个路径；
- D01–D20/HDC-1…6；
- D04/D19、D13/D15、D14 残余；
- D16 外部依赖、D17 SPEC GAP；
- 不引用 L2/L3/L4 final hash。

### L1 Change Record Core（唯一 Formal Change Record）

- Change ID、五层路径、ADR/Manifest 版本；
- 引用 L0 final hash；
- 写入/回滚/状态机/journal 规则；
- 不引用 L3/L4 final hash。

### L2 ADR-064 final

- Decision Status：Accepted；Version 1.0.0；
- **MANDATORY** 引用 L0/L1 final SHA-256；
- 保留 ACCEPT WITH CONDITIONS、残余、D16/D17；
- 不引用 L3/L4 final hash。

### L3 Manifest Overlay 1.2.6

- 引用 L2/L0/L1 final hash；
- 记录 Change ID、ADR 1.0.0、L0/L1/L2 路径；
- 不引用 L4 Receipt、不嵌入自身 hash；
- 不改 18 份冻结文件/冻结记录。

### L4 Landing Receipt

- 引用 L3/L2/L0/L1 final hash；
- 逐项记录五个 `exists=true`、final hash、Manifest external hash；
- 不引用自身；Receipt 为终点；
- 只有 L0–L4 全部正式存在且 hash 链通过才可 LANDED。

## 5. 图

Primary Execution Sequence：**5 nodes / 4 edges**：

```text
L0 → L1 → L2 → L3 → L4
```

Complete Hash Reference DAG：**5 nodes / 10 edges**：

```text
L0→L1, L0→L2, L1→L2,
L0→L3, L1→L3, L2→L3,
L0→L4, L1→L4, L2→L4, L3→L4
```

Candidate 是 L0 外部输入，**不属于五节点 DAG**，不计节点/边。

## 5.1 Filesystem durability / journal contract

**Journal durability rule**：

- journal 首次创建：`fsync(journal_fd)` + `fsync(journal_parent_dir)`。
- 后续 record append：`fsync(journal_fd)`；仅在 journal rename/rotate/unlink 或目录项变化时再 `fsync(parent)`。
- `INTENT_PERSISTED`、`BACKUP_VERIFIED`、`POST_VERIFIED`、`VERIFIED` 均须 `fsync(journal_fd)` 后才算持久化。
- 任一 journal fsync 失败：STOP；不得继续 no-replace/replace。

### 5.1.1 Journal intent 字段

replace 前必须持久化：

```text
change_id, layer, operation, target_path
pre_state (ABSENT|PRESENT), pre_hash (ABSENT|64 hex)
staging_hash (64 hex), expected_post_hash (64 hex)
temp_path, temp_identity (dev/ino/size + temp content hash; open FD held in-process, not journaled)
backup_path (UPDATE; backup_hash at BACKUP_VERIFIED)
journal_state, execution_state, timestamp
```

### 5.1.2 CREATE no-replace（macOS）

- CREATE 禁止仅用“再次检查 ABSENT + os.replace”；必须原子 no-replace。
- 首选 `renamex_np(temp, final, RENAME_EXCL)`；目标存在返回 `EEXIST`，STOP，不覆盖。
- 若 `renamex_np` 不可用/不支持：回退 `link(temp, final)`；`EEXIST` 同样 STOP；成功后 `unlink(temp)` 并 fsync parent dir；`link` 失败/不可用 -> BLOCKED。
- 二者均不可用或失败：CREATE **BLOCKED**，不得用 os.replace 降级。
- macOS 实测（27.0.1）：`RENAME_EXCL=4` 对已存在目标返回 EEXIST；`os.link` 对已存在目标返回 EEXIST；`os.replace` 会覆盖（仅允许 UPDATE）。
- 前提：temp 与 final 同一父目录/同一文件系统。

### 5.1.3 统一顺序

1. 预检 target：CREATE 必须 ABSENT；UPDATE 当前 SHA-256 必须等于完整 `pre_hash`。
2. 同目录 temp 写入，`fsync(temp_fd)`。
3. 从同一个打开的 temp FD 读取精确字节，计算完整 SHA-256，验证等于 staging 内容 hash；该值即 `expected_post_hash`；保持 FD 打开，no-replace 前再次 fstat/重读 hash；若 initial hash != expected_post_hash：STOP；不得继续 journal/最终写入。
4. 写 journal `INTENT_PERSISTED`：包含 operation/pre_state/pre_hash/expected_post_hash/temp identity/backup_path（UPDATE；backup_hash 暂为 PENDING）；`fsync(journal_fd)`（仅首次创建 journal 时另 `fsync(journal_parent_dir)`）。
5. UPDATE：创建 backup，`fsync(backup)` + `fsync(backup_parent_dir)`；重新读取 backup，SHA-256 必须等于完整 `pre_hash`；journal `BACKUP_VERIFIED` + backup hash；fsync(journal_fd)（仅目录项变化时 fsync parent）。
6. replace 前再次检查 target：CREATE 仍 ABSENT；UPDATE 仍等于完整 `pre_hash`；否则 STOP。
7. 从同一 temp FD 最终重读完整内容并计算 SHA-256，与 `expected_post_hash` 比较；若 final same-FD reread/hash 失败、同一 FD 身份检查失败、读取失败，或 SHA-256 != expected_post_hash：立即 STOP/BLOCKED；禁止任何最终写入（CREATE no-replace，包括 renamex_np(RENAME_EXCL) 或 link fallback；以及 UPDATE os.replace）。
8. 只有第 4–7 步全部成功，才允许 **CREATE：`renamex_np(temp, final, RENAME_EXCL)`（失败回退 `link`）**；UPDATE：`os.replace`。
9. `fsync(final_parent_dir)`；读取 final，SHA-256 必须等于 `expected_post_hash`。
10. 写 post-evidence，fsync evidence/父目录；journal `POST_VERIFIED`/`VERIFIED`，fsync(journal_fd)（仅目录项变化时 fsync parent）。
11. 若读取 final hash != expected_post_hash：STOP/BLOCKED；不得称成功。

- **不得在 replace 后才首次计算或持久化 expected_post_hash。**
- hash 相等不构成绝对所有权；恢复必须结合 change_id/layer/operation/target/pre_hash/expected_post_hash/temp identity/backup/journal/actual hash。
- **R-23**：同 inode/size 不保证 content 不变；同用户/root 外部写者可改写 temp。staging dir 0700、随机名、保持 FD、no-replace 前重读 hash 只能降低风险；最终 hash 不匹配时 STOP/BLOCKED；禁止任何最终写入（CREATE no-replace，包括 renamex_np(RENAME_EXCL) 或 link fallback；以及 UPDATE os.replace）。不能保证绝对不可变。
- 无法证明归属：`BLOCKED`，不得自动删除/覆盖。
- 多文件写入不是单一原子事务。

## 6. 条件、残余与外部依赖（必须进入正式记录）

| 项 | 正式记录要求 |
| --- | --- |
| D04/D19 | 接受有限身份验证/残余 TOCTOU；不声称 FD/inode 绑定 |
| D13/D15 | 接受 Sidecar 创建瞬间残余；不声称完全控制 |
| D14 | 显式 principal ID allowlist；无法识别 fail closed；macOS ACL 未完成验证 |
| D16 | ADR-065/ISOLATION doctor 修订是外部依赖；ADR-064 不重定义锁顺序 |
| D17 | WAL/sync/isolation 参数 SPEC GAP；不补值、不宣称闭合 |
| R-23 | temp 同 inode/size 内容可变；重读/最终 hash 只能检测，不能绝对防止；不匹配 BLOCKED；禁止任何最终写入（CREATE no-replace，包括 renamex_np(RENAME_EXCL) 或 link fallback；以及 UPDATE os.replace）。**Human acceptance ACCEPTED BY HUMAN — 2026-12-14; ChatGPT independent content verification PASS** |
| HDC-1…5 | 保持批准状态 |
| HDC-6 | DEFERRED / SPEC GAP |

## 6.1 R-19 风险接受（已获 Human 接受）

- R-19：协作式 `flock`、外部写者、UPDATE `os.replace` 的 hash/replace TOCTOU；CREATE 目标覆盖由 RENAME_EXCL/link 防止；temp 内容见 R-23。
- **B9 治理规则批准不等于 R-19 风险接受。**
- Human 已于 2026-12-14 接受该残余风险；风险未消除。
- 未获得单独风险接受：不得执行正式写入；`STOP`。
- 发生外部写入/未知 hash：停止、保留 evidence、交 Human；不得自行覆盖。

## 6.2 R-23 Human Risk Acceptance Gate

- 当前状态：**ACCEPTED BY HUMAN — 2026-12-14 / CHATGPT_INDEPENDENT_CONTENT_VERIFICATION_PASS**。
- 同用户/root 仍可改写 temp；FD/hash 只能检测。
- 未获得明确 Human 接受：Precheck FAIL；正式落地不得开始。
- 接受 R-23 不等于风险消失，也不等于正式落地授权。
- R-23-v1 Human Acceptance Record: `aipm/b9/R23_HUMAN_RISK_ACCEPTANCE_RECORD.md`；fixed commit `ea66938376498fd6757a32cb3d7bb036aba8c3fd`；URL https://github.com/liguanglong11/aipm-artifacts/blob/ea66938376498fd6757a32cb3d7bb036aba8c3fd/aipm/b9/R23_HUMAN_RISK_ACCEPTANCE_RECORD.md；SHA-256 `bd9b18e0800ea1e4a4a2b572de94c6ec844d90ab7a40fb049aae3222c4c63928`；verification **CHATGPT INDEPENDENT CONTENT VERIFICATION PASS — 2026-12-14**; ChatGPT checked fixed-commit online text and cross-file references; did not independently recompute the seven-file SHA-256.。

## 7. D16/D17/A1 边界

- ADR-065 仍 Candidate / NOT ACCEPTED；本授权包不解除。
- ISOLATION 1.0.2 未修改；D16 doctor 冲突未解决。
- D17 参数相关实现 DEFERRED；A1.1/A1.2 参数相关部分不得放行。
- A1 计划 0.4.4 未修改；A1.1 NOT AUTHORIZED。
- ADR 索引 #16 保持 frozen；L0 是 ADR-064 接受状态权威。

## 8. 授权范围（供 Human 决策，不是本包授权）

Human 若授权执行，仅允许：

- 五个正式路径的 CREATE/UPDATE；
- staging/journal/backup；
- 按 L0→L1→L2→L3→L4 写入；
- 失败时仅 UPDATE + 经校验 backup + Human 授权可恢复；CREATE 不自动回滚；
- 生成 L4 Receipt。

仍禁止：18 冻结、ADR-065/ISOLATION/A1 计划、产品/测试、SQL/Migration、A1.1、commit。

## 9. 最终验收条件

1. L0–L4 五份正式文件全部存在；
2. Complete 10 条 hash 引用全部验证；
3. Manifest 1.2.6 生效；18 冻结/记录不变；
4. ADR 索引 #16 未改；
5. Git HEAD `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182`、branch `main`、staged 空、6 diff 不变；
6. L2/L3 protected pre-hash 正确；
7. Receipt 记录 `exists=true` 和全部 final hash；
8. 无 PARTIAL/未知外部 hash 残留。

## 10. STOP 条件

出现以下任一情况必须停止，不覆盖、不扩大：

- L0/L1/L4 路径已存在；
- L2/L3 pre-hash 不匹配；
- L0/L1/L2/L3/L4 输出 hash 与声明不符；
- 外部写入/锁冲突/未知 hash；
- 18 冻结/记录、ADR 索引 #16、受保护文件变化；
- 权限不足/沙箱拒绝；
- fsync/replace/post-hash/parent-dir fsync 失败；
- R-19 接受缺失（当前已记录接受；门禁保留）；
- **R-23 未接受**；
- **R-23 接受记录缺失**；
- **R-23 接受记录不可核验**；
- **R-23 接受记录与当前风险版本 R-23-v1 不匹配**；
- 恢复无法确认 pre-hash。

## 11. 状态

- 审议材料：SELF_REVIEW_PASS
- Precheck：**FAIL — FINAL B9 WRITE AUTHORIZATION NOT GRANTED; OTHER REQUIRED CHECKS INCOMPLETE**
- B9 formal landing：PENDING HUMAN FINAL APPROVAL / NOT AUTHORIZED
- A1.1：NOT AUTHORIZED

**PREP ONLY / NOT AUTHORIZED。**
本文件不是正式批准、不是正式落地记录、不是 L0–L4 文件。
