# B9 Formal Change Landing Preparation — Final Integration Report

| 字段 | 值 |
| --- | --- |
| 性质 | **PREP ONLY — R2；NOT AUTHORIZED TO LAND** |
| 日期 | 2026-12-13 |
| 版本 | R2 |
| 目标 | ADR-064 正式接受落地准备 |
| ADR-064 | Human **ACCEPT WITH CONDITIONS**；正式文件仍 Candidate / NOT ACCEPTED |
| B9 | **方向有确认；正式规则未批准** |
| 结论 | 包完整、无环、自审通过；正式落地 **BLOCKED_BY_HUMAN_DECISION / BLOCKED_BY_AUTHORIZATION** |
| A1 | PREP ONLY；A1.1 NOT AUTHORIZED |
| 冻结基线 | UNCHANGED |

---

## 1. 执行摘要

- ADR-064 已获 Human 有条件接受，但正式 ADR 文件尚未落地（仍 0.1.0 Candidate）；仓库中没有正式 Acceptance Record。
- B9 只有“版本治理方向”确认；没有正式规则、Change ID、版本递增/事务文本。
- R2 明确 **Change Record Core = Formal Change Record，同一文件**；无第二份正式记录。
- R1 将落地记录改为**五层单向**：
  `Acceptance Record → Change Record Core → ADR-064 final → Manifest Overlay → Landing Receipt`。
- Manifest 不引用 Receipt、不嵌入自身 hash；Receipt 单向引用 Manifest；无 SHA-256 循环。
- 多文件写入不是原子事务；采用 staging + journal + backup + 状态机，支持 `PREPARED/PARTIAL/LANDED/ROLLED_BACK/BLOCKED`。
- 18 冻结/记录、ADR-065/ISOLATION/A1 计划、产品/测试：**未修改**。

## 2. 无环模型

| 层 | 文件 | 引用 |
| --- | --- | --- |
| L0 | Acceptance Record | candidate `22d680e9…` |
| L1 | Change Record Core（唯一 Formal Change Record） | L0 hash |
| L2 | ADR-064 final | L0/L1 hash（可选） |
| L3 | Manifest Overlay | L2/L0/L1 hash；**不引用 L4/自身** |
| L4 | Landing Receipt | L3/L2/L0/L1 hash；终点 |

- 任何文件不引用 L4；
- Manifest 不引用 Receipt；
- Receipt 记录 Manifest 外部 hash；
- 无环。

## 3. 状态机

```text
DRAFT → PREPARED → APPLYING → LANDED
                    ↘ PARTIAL → ROLLED_BACK
                    ↘ PARTIAL → BLOCKED
PREPARED → ABORTED
```

- `PREPARED`：staging/hash 完成，未写正式；
- `PARTIAL`：部分写入/哈希不一致；
- `LANDED`：L0–L4 全部写入且校验；
- `ROLLED_BACK`：恢复 pre-hash；
- `BLOCKED`：无法安全恢复。
- 不把多文件写入描述为单一原子事务。

## 4. 文件级范围

| 文件 | 本变更 |
| --- | --- |
| `ADR-M2-064.md` | YES（授权后） |
| Acceptance Record | YES（提议） |
| Change Record Core（唯一 Formal Change Record） | YES（提议） |
| Manifest overlay | YES（授权后） |
| Landing Receipt | YES（执行后） |
| ADR-065/ISOLATION/A1 计划 | NO（独立/不捆绑） |
| ADR 索引 #16 | NO/UNKNOWN（18 冻结） |
| 18 冻结/记录/产品/测试 | NO |

## 5. 版本/ID

- Change ID 模板 `M2.1-CHG-YYYYMMDD-NN-SCOPE`；**无实例**。
- ADR 建议 1.0.0；**未分配**。
- Manifest 建议 1.2.6；**未分配**。
- A1 计划保持 0.4.4；同步另批。
- 无正式 ID/版本。

## 6. 依赖

```text
Human ADR-064 ACCEPT
  → L0 → L1 → L2 → L3 → L4

ADR-065 (independent) → ISOLATION doctor errata → A1.2 D16
D17 runtime spec gap → full runtime contract
```

- ADR-064 接受可独立于 065/ISO/A1 计划落地；
- A1.1 LL8 需 065；A1.2 D16 需 065+ISO；
- D17 精确拆分：
  - A1.1 参数无关工作（Resolver/URI/Manifest/Tokenizer/LL8 规则）可做；
  - A1.1 参数相关实现（连接初始化/PRAGMA/WAL/sync/isolation 值）**DEFERRED**；
  - A1.2 runtime/运营需完整 contract，**阻断**。
- 不把整个 A1.1 标为阻断；也不放行参数相关实现。

## 7. 自审/红队

- 检查无环：**PASS**（无文件引用 Receipt；Manifest 无自身/Receipt hash）。
- 检查版本：**未分配**；无越权。
- 检查文件：未修改正式文件；18/18。
- 检查身份：Change Record Core = Formal Change Record，同一文件；无未管理的正式记录。
- 检查 D17：参数无关/相关/A1.2 分层；未补参数值。
- 检查锁：flock 协作式；hash-replace 竞态登记 R-19；恢复不覆盖外部/未知 hash；不声称彻底防止。
- 检查 DAG：五层无环；manifest 不引用 receipt/自身；receipt 为终点。
- 检查状态机：DRAFT/PREPARED/APPLYING/PARTIAL/LANDED/ROLLED_BACK/BLOCKED/ABORTED 转移闭合。
- 检查外部依赖：065/ISO/D17 保留。
- 红队未发现授权越界；发现并修正了 R1 之前的 Manifest↔Record 循环。

### R2 红队发现与修复

1. **Core/Formal 身份冲突**：发现第二个未纳入五层的 Formal Change Record 行；已合并为 L1 唯一正式记录。
2. **D17 过度阻断**：发现“整个 A1.1 阻断”会误伤参数无关工作；已拆分为参数无关/参数相关/A1.2。
3. **flock 过度承诺**：发现“锁+hash 可防止外部写者”的暗示；已改为协作式锁 + 不可消除竞态 R-19。
4. **回滚覆盖外部修改**：发现逆序恢复可能覆盖外部/未知内容；已改为 hash-gated 恢复，未知 hash 保留证据并 `BLOCKED`。
5. **状态机完整性**：确认 `DRAFT/PREPARED/APPLYING/PARTIAL/LANDED/ROLLED_BACK/BLOCKED/ABORTED` 全可达且终止态明确。

## 8. 最终回答

1. B9 规则核验完整？ **YES（现状=规则缺口；B9 未批准）**。
2. 文件级变更范围确定？ **YES**。
3. 未批准版本/Change ID？ **无分配**；仅 PROPOSAL。
4. ADR-064/065 依赖清晰？ **YES**；065 独立。
5. D16/D17 正确？ **YES**；D16 外部 065/ISO；D17 DEFERRED GAP。
6. 未解决治理冲突？ **YES**：B9 规则、065/ISO doctor、ADR 索引 #16 冻结、D17 参数 gap、外部写者竞态 R-19。
7. 可提交 Human 审批？ **YES（准备审批）**；不具执行授权。
8. PREP ONLY/冻结基线？ **YES**。

## 9. 状态

- 准备包：**SELF_REVIEW_PASS**
- 正式落地：**BLOCKED_BY_HUMAN_DECISION / BLOCKED_BY_AUTHORIZATION**
- 外部：**BLOCKED_BY_EXTERNAL_DEPENDENCY**（065/ISO；D17）
- 发布：GitHub；R2 以 Contents API 更新；不以本报告内 hash 自引用。
