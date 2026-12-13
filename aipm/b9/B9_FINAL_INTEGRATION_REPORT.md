# B9 Formal Change Landing Preparation — Final Integration Report

| 字段 | 值 |
| --- | --- |
| 性质 | **PREP ONLY — R4；NOT AUTHORIZED TO LAND** |
| 日期 | 2026-12-13 |
| 版本 | R4 |
| 目标 | ADR-064 正式接受落地准备 |
| ADR-064 | Human **ACCEPT WITH CONDITIONS**；正式文件仍 Candidate / NOT ACCEPTED |
| B9 | **方向有确认；正式规则未批准** |
| 结论 | 包完整、无环、L0/L1 落地步骤闭合；正式落地 **BLOCKED_BY_HUMAN_DECISION / BLOCKED_BY_AUTHORIZATION** |
| A1 | PREP ONLY；A1.1 NOT AUTHORIZED |
| 冻结基线 | UNCHANGED |

---

## 1. 执行摘要

- ADR-064 已获 Human 有条件接受，但正式文件尚未落地（仍 0.1.0 Candidate）；仓库中没有正式 Acceptance Record。
- B9 只有版本治理方向确认；没有正式规则、Change ID、版本递增/事务文本。
- R4 修复 R3 的最后两个独立审查问题：
  1. 主执行顺序与完整 hash DAG 混用；
  2. 九份文件 R2/R3 元数据残留。
- R3 历史已建立的 L0/L1 落地规则：
  1. L0/L1 从 staging 到正式路径的写入步骤、hash、journal、PARTIAL/恢复、Receipt 验收；
  2. ADR 对 L0/L1 的引用改为**强制**，不再 optional。
- 五层 DAG 保持无环；`LANDED` 要求 L0–L4 **五份正式文件全部存在**，staging 不算。

## 2. 五层模型与正式路径

| 层 | 角色 | 建议正式路径 | 当前 |
| --- | --- | --- | --- |
| L0 | Acceptance Record | `docs/ADR_M2_064_ACCEPTANCE_RECORD.md` | **ABSENT** |
| L1 | Change Record Core（唯一 Formal Change Record） | `docs/ADR_M2_064_CHANGE_RECORD_CORE.md` | **ABSENT** |
| L2 | ADR-064 final | `docs/adr/ADR-M2-064.md` | Candidate |
| L3 | Manifest Overlay | `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` | 1.2.5 |
| L4 | Landing Receipt | `docs/ADR_M2_064_LANDING_RECEIPT.md` | **ABSENT** |

引用方向：

```text
L0 (candidate hash)
  → L1 (refs L0 final)
  → L2 (MANDATORY refs L0/L1 final)
  → L3 (refs L2/L0/L1)
  → L4 (refs L3/L2/L0/L1)
```

- Manifest 不引用 Receipt、不嵌入自身 hash；
- Receipt 单向引用 Manifest；
- 无文件引用 Receipt；
- **无 SHA-256 循环**。

## 2.1 R4 两套图

| 图 | 节点 | 边 | 用途 |
| --- | ---: | ---: | --- |
| Primary Execution Sequence | 5 | 4 | 正式文件生成/写入顺序 |
| Complete Hash Reference DAG | 5 | 10 | hash 引用/machine-check |

完整引用边：

```text
L0 → L1, L0 → L2, L1 → L2,
L0 → L3, L1 → L3, L2 → L3,
L0 → L4, L1 → L4, L2 → L4, L3 → L4
```

- Primary 4 边；Complete 10 边；Complete 包含 Primary。
- 不得用 4 边主链代替 10 边完整 DAG。
- L0–L4 正式文件当前 **ABSENT**；本次验证的是候选引用契约，不是已存在正式文件的字节级引用。

## 3. L0/L1 正式落地（R3 建立，R4 保留）

### L0 Acceptance Record

1. 目标：`docs/ADR_M2_064_ACCEPTANCE_RECORD.md`；当前 `ABSENT`。
2. staging 内容固定；不引用最终 ADR/Manifest/Receipt hash。
3. 同目录 temp → `fsync(temp)` → `os.replace(temp, final)`。
4. 读取 final 计算 post_hash；`exists=true`；post_hash == staging hash。
5. journal：`applied:L0`, `pre=ABSENT`, `post=...`；保存 post-image/证据。
6. 失败：`PARTIAL`；若 final 不是本次 post_hash，`BLOCKED`，不覆盖。

### L1 Change Record Core

1. 目标：`docs/ADR_M2_064_CHANGE_RECORD_CORE.md`；当前 `ABSENT`。
2. 前置：L0 已正式存在且 hash 校验；L1 内容包含 **L0 final hash**。
3. 同目录 temp → fsync → `os.replace` → post_hash → `exists=true` → journal `applied:L1`。
4. **L0 已落地、L1 未落地 = `PARTIAL`**。
5. 回滚：
   - L0 当前 hash == L0 post：可回滚；
   - L0 被外部/未知修改：不覆盖，保留 evidence，`BLOCKED`；
   - 未写 L0：`ABORTED`。
6. staging 完成 **不等于** L0/L1 正式落地。

### L2 ADR 强制引用

- ADR 内容**必须**包含 L0/L1 final SHA-256；
- 缺失/不匹配 → 不得写 ADR，`BLOCKED`；
- L2 写入后再写 L3/L4。

### LANDED 条件

必须同时满足：

1. L0/L1/L2/L3/L4 **五份正式文件**存在；
2. L0–L4 final hash 链全部匹配；
3. Receipt 记录五个 `exists=true` 与全部 hash；
4. 18 冻结/记录、6 diff/staged、Git HEAD 不变。

**任一文件仅 staging 存在，不得判定 LANDED。**

## 4. 状态机

```text
DRAFT → PREPARED → APPLYING → LANDED
                    ↘ PARTIAL → ROLLED_BACK
                    ↘ PARTIAL → BLOCKED
PREPARED → ABORTED
```

- `PREPARED`：staging 完成，无正式写入；
- `APPLYING`：L0/L1 正式写入开始；
- `PARTIAL`：部分正式文件写入/失败/外部变化；
- `LANDED`：五份正式文件存在且 hash 链通过；
- `ROLLED_BACK`：恢复 pre-hash；
- `BLOCKED`：无法安全恢复/校验；
- `ABORTED`：未写正式文件。
- 不把多文件写入描述为单一原子事务。

## 5. D17/D16 与并发

### D17

| 范围 | 依赖参数值 | 状态 |
| --- | --- | --- |
| Resolver/URI/路径/锁 | 否 | A1.1 可做 |
| Manifest/fingerprint/Tokenizer | 否 | A1.1 可做 |
| LL8 规则/原语 | 否 | A1.1 规则可做 |
| 连接初始化/PRAGMA/WAL/sync/isolation 值 | **是** | **DEFERRED** |
| A1.2 runtime/运营 | **是（完整）** | **阻断** |

- 未补参数值；未把整个 A1.1 标为阻断；未放行参数相关实现；A1.1 仍 NOT AUTHORIZED。

### D16

- ADR-065 独立接受；ISOLATION doctor errata 独立；A1.2 前生效。
- ADR-064 接受不等于 065 接受。

### 并发

- `flock` 协作式；外部写者可不遵守。
- 单文件 temp+fsync+`os.replace`；多文件非原子。
- hash 检查与 replace 竞态不可消除（R-19）；恢复不覆盖未知外部 hash。

## 6. 版本/ID

- Change ID 模板 `M2.1-CHG-YYYYMMDD-NN-SCOPE`；**无实例**。
- ADR 建议 1.0.0；**未分配**。
- Manifest 建议 1.2.6；**未分配**。
- A1 计划保持 0.4.4；同步另批。
- 无正式 ID/版本。

## 7. 自审/红队

- **R4 红队发现 1**：主执行顺序与完整 DAG 混用，4 边被当作完整 DAG；已拆分 Primary 5/4 与 Complete 5/10。
- **R4 红队发现 2**：九份文件仍有 R2/R3 当前版本标记；已统一为 R4，历史修订仅保留为历史。
- **R3 历史发现 1**：L0/L1 只 staging，无正式写入；已补正式路径、temp/fsync/replace、post-hash、journal、PARTIAL/恢复。
- **R3 历史发现 2**：ADR 引用 L0/L1 在文字中为 optional，与 DAG 不一致；已改为 **MANDATORY**。
- **R3 历史发现 3**：`LANDED` 可能被 staging 误判；已改为五份正式文件存在且 hash 链验证。
- **R3 历史发现 4**：L0 落地/L1 失败时回滚可能覆盖外部修改；已改为 hash-gated，未知 hash `BLOCKED`。
- Primary：5 节点、4 边。
- Complete Hash DAG：5 节点、10 边，`cycle=False`。
- 实际正式文件 ABSENT；本轮验证候选引用契约；R-22 登记该边界。
- 状态机：8 状态全可达，4 个终止态明确。
- Manifest：8/8 hash 匹配；无反向 Manifest 引用。
- 未发现授权越界；未修改正式文件。

## 8. 文件级范围

| 文件 | 本变更 |
| --- | --- |
| `ADR-M2-064.md` | YES（授权后） |
| L0 Acceptance Record | YES（提议路径） |
| L1 Change Record Core | YES（提议路径） |
| Manifest overlay | YES（授权后） |
| L4 Landing Receipt | YES（执行后） |
| ADR-065/ISOLATION/A1 计划 | NO（独立/不捆绑） |
| ADR 索引 #16 | NO/UNKNOWN（18 冻结） |
| 18 冻结/记录/产品/测试 | NO |

## 9. 最终回答

1. B9 规则核验完整？ **YES（现状=规则缺口；B9 未批准）**。
2. 文件级变更范围确定？ **YES**。
3. 未批准版本/Change ID？ **无分配**；仅 PROPOSAL。
4. ADR-064/065 依赖清晰？ **YES**；065 独立。
5. D16/D17 正确？ **YES**；D16 外部 065/ISO；D17 DEFERRED GAP，按 A1.1 子范围拆分。
6. 未解决治理冲突？ **YES**：B9 规则、065/ISO doctor、ADR 索引 #16、D17 参数 gap、R-19 外部写者竞态。
7. 可提交 Human 审批？ **YES（准备审批）**；不具执行授权。
8. PREP ONLY/冻结基线？ **YES**。
9. 主链/完整 DAG 节点边数？ **5/4 与 5/10，分离验证。**
10. 实际正式文件引用验证？ **未执行（文件 ABSENT）；候选契约验证通过，R-22 登记。**

## 10. 状态

- 准备包：**SELF_REVIEW_PASS**
- 正式落地：**BLOCKED_BY_HUMAN_DECISION / BLOCKED_BY_AUTHORIZATION**
- 外部：**BLOCKED_BY_EXTERNAL_DEPENDENCY**（065/ISO；D17）
- 发布：GitHub；R4 以 Contents API 更新。
