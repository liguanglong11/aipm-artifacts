# B9 Change ID / Version Governance Proposal

| 字段 | 值 |
| --- | --- |
| 性质 | **PROPOSAL / NOT APPROVED — R4** |
| 日期 | 2026-12-13 |
| 版本 | R4 |
| 状态 | **不分配任何正式 ID/版本** |
| 依据 | B9 原始定义；当前版本；R4 主链/完整 DAG 分离 |
| 结论 | 提出格式、递增、事务/状态机；待 Human 批准 |

---

## 1. 当前版本

| 项 | 当前 |
| --- | --- |
| ADR-064 | 0.1.0 Candidate / `71c6199e…` |
| ADR-064 最终候选 | unversioned / `22d680e9…` |
| ADR-065 | 0.2.1 Candidate / `2d6de66e…` |
| ISOLATION | 1.0.2 / `8fa2f36d…` |
| A1 计划 | 0.4.4 / `115a5452…` |
| Manifest | 1.2.5 / `b62c6c1c…` |
| 冻结记录 | `13a4b19e…` |

---

## 2. Change ID 模板（不赋实例）

```text
M2.1-CHG-<YYYYMMDD>-<NN>-<SCOPE>
```

- `M2.1`：治理基线；
- `CHG`：正式变更；
- 日期：Asia/Shanghai；
- `NN`：当日序号；
- `SCOPE`：`ADR064-ACCEPT` 等。
- 示例 `M2.1-CHG-2026-12-13-01-ADR064-ACCEPT` **只是示例，不是已分配 ID**。

## 3. 版本提案

| 项 | 选项 | 建议 |
| --- | --- | --- |
| ADR-064 | 1.0.0 / 0.2.0 | **1.0.0**（接受决策） |
| Manifest | 1.2.6 overlay / 1.3.0 | **1.2.6**（仅 ADR 接受，18 文件不变） |
| A1 计划 | 0.4.4 保持 / 0.4.5 | 保持；同步另批 |
| Change ID | 模板 | 待 Human 分配 |

**均未分配。** 18 冻结不变；若改 ISOLATION，另立 1.3.0/freeze 变更。

---

## 4. 无环哈希依赖模型（主链与完整 DAG 分离）

### 4.1 五层

```text
L0 Acceptance Record
  → L1 Change Record Core
  → L2 ADR-064 final
  → L3 Manifest Overlay
  → L4 Landing Receipt
```

### 4.2 图计数

- Primary Execution Sequence：5 节点、4 边；
- Complete Hash Reference DAG：5 节点、10 边；
- 完整引用边：L0→L1/L2/L3/L4；L1→L2/L3/L4；L2→L3/L4；L3→L4。
- 主链不能代替完整 DAG 验证。

### 4.3 每层内容/引用

| 层 | 内容 | 引用 | 不引用 |
| --- | --- | --- | --- |
| L0 Acceptance | Human decision、candidate hash、条件、计划版本 | candidate `22d680e9…`（外部输入） | final ADR/Manifest/Receipt |
| L1 Core | Change ID、文件清单、计划版本、执行契约 | L0 hash | final Manifest/Receipt |
| L2 ADR final | Accepted ADR 内容/版本 | **L0/L1 final hash（MANDATORY）** | Manifest/Receipt |
| L3 Manifest Overlay | 版本、ADR/Acceptance/Core hash | L2 hash + L0/L1 hash | Receipt hash、自身 hash |
| L4 Receipt | 最终收据 | L2/L3/L0/L1 hash | 无（终点） |

### 4.4 无环证明

- L0 只引用外部 candidate hash，不引用任何后层；
- L1 只引用 L0；
- L2 只引用 L0/L1；
- L3 只引用 L2/L0/L1；
- L4 只引用 L3/L2/L0/L1；
- **没有任何文件引用 L4**；
- Manifest 不嵌入自身 hash；Receipt 记录 Manifest 外部 hash。
- 因此依赖图是 DAG，无 SHA-256 循环。

### 4.5 禁止

- Manifest 引用 Receipt hash；
- Receipt 被 Manifest/ADR 引用；
- Change Record Core 引用最终 Manifest hash；
- 将 Manifest 自身 hash 嵌入 Manifest；
- 用“忽略 Manifest 最终 hash”掩盖不一致。

---

## 4.5 正式路径（PROPOSED）

| 层 | 路径 |
| --- | --- |
| L0 | `docs/ADR_M2_064_ACCEPTANCE_RECORD.md` |
| L1 | `docs/ADR_M2_064_CHANGE_RECORD_CORE.md` |
| L2 | `docs/adr/ADR-M2-064.md` |
| L3 | `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` |
| L4 | `docs/ADR_M2_064_LANDING_RECEIPT.md` |

L0/L1/L4 当前不存在；路径/写入待 Human。

## 5. 写入顺序

1. 生成 L0 Acceptance（固定 hash）；
2. 生成 L1 Core（引用 L0 hash）；
3. 生成 L2 ADR final（**强制**引用 L0/L1 final hash）；
4. 生成 L3 Manifest overlay（引用 L2/L0/L1）；
5. 生成 L4 Receipt（引用 L3/L2/L0/L1）。
- **Manifest 在 ADR/Record 之后**；Receipt 最后。
- 不得先写 Manifest 或 Receipt。

## 6. 事务/状态机

文件系统**不是**单一原子事务；使用 staging + journal + backup。

### 6.1 状态

| 状态 | 含义 |
| --- | --- |
| `DRAFT` | 仅准备，无正式写入 |
| `PREPARED` | 所有文件已 staging，pre/post 计划 hash 记录；未写入正式位置 |
| `APPLYING` | 正在按序写入 |
| `PARTIAL` | 已写部分文件，hash/顺序不一致 |
| `LANDED` | ADR/Core/Acceptance/Manifest/Receipt 全部写入并校验 |
| `ROLLED_BACK` | 已恢复 pre-hash |
| `ABORTED` | 未写入；安全退出 |
| `BLOCKED` | 无法安全恢复/校验 |

### 6.2 状态转移

```text
DRAFT → PREPARED → APPLYING → LANDED
                    ↘ PARTIAL → ROLLED_BACK
                    ↘ PARTIAL → BLOCKED
PREPARED → ABORTED
```

### 6.3 规则

- 每写一文件：journal `applied:<layer>:hash`；下一文件前复核前一 hash。
- 任一 hash 不一致/外部写入：进入 `PARTIAL`，停止；不得继续。
- 恢复：逆序恢复，校验 pre-hash；成功 `ROLLED_BACK`，失败 `BLOCKED`。
- `LANDED` 仅在 L0–L4 五份正式文件全部存在、hash 链通过且 Receipt 写入后；staging 不算。
- 不将多文件写入描述为原子事务。

## 7. 单写者/外部写者

- 使用应用层 `flock` 锁文件（建议路径待批准，例如 `docs/reviews/.b9-landing.lock`；不修改正式规范）。
- `flock` 是**协作式**：只约束遵守协议的进程；外部写者可不取锁直接写。
- 进入前获取；失败 `ABORTED`。
- 写入前/每步后比对 pre-hash；发现外部变化 → 停止，保留 evidence，进入 `PARTIAL`。
- 文件写入采用同目录 temp + fsync + `os.replace`（每文件原子替换），不是多文件原子事务。
- **不可消除竞态**：hash 检查与 `os.replace` 之间外部写者仍可修改目标；我们可能覆盖外部修改，或写后才发现变化。协议只能检测/停止/保留证据，不能彻底防止。
- 冲突时：不继续下一文件；复制当前目标/证据到 evidence 目录；标记 `PARTIAL`。
- 恢复前必须比较当前 hash：
  - 等于 `pre_hash`：未改，不需恢复；
  - 等于本次 `post_hash`：是我们写入的，可用备份恢复；
  - 两者都不等：外部/未知修改，**不得覆盖**；保留证据并进入 `BLOCKED`。
- 因此回滚不会无条件覆盖外部修改；无法区分时 `BLOCKED`。
- 禁止多进程/多人并行正式落地。
- 该残余登记 R-19；不得声称 flock/hash 完全消除外部并发。

## 8. 一致性

- 一个 Change ID 绑定 L0/L1/L2/L3/L4；
- L3 记录 L2/L0/L1 hash；
- L4 记录 L3 hash；
- 任何 hash 不一致 → `PARTIAL/BLOCKED`，不得宣布完成；
- 版本以 L0/L1 的计划为准；实际以 L2/L3 记录为准；L4 是最终收据。

## 9. 结论

- 本提案提供无环模型、顺序、状态机。
- **不产生正式 ID/版本**；B9 未批准前，所有 `M2.1-CHG-...`/1.0.0/1.2.6 都不是正式值。
