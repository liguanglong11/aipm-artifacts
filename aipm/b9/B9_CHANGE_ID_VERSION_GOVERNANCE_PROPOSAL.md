# B9 Change ID / Version Governance Proposal

| 字段 | 值 |
| --- | --- |
| 性质 | **PROPOSAL / NOT APPROVED** |
| 日期 | 2026-12-13 |
| 状态 | **不分配任何正式 ID/版本** |
| 依据 | B9 原始定义；当前 ADR-064/065/A1/Manifest/ISOLATION 版本 |
| 结论 | 提出格式、递增、原子性建议；待 Human 批准 |

---

## 1. 当前版本

| 项 | 当前 |
| --- | --- |
| ADR-064 | 0.1.0 Candidate / hash `71c6199e…` |
| ADR-064 最终候选 | unversioned / `22d680e9…` |
| ADR-065 | 0.2.1 Candidate |
| ISOLATION | 1.0.2 |
| A1 计划 | 0.4.4 |
| Manifest | 1.2.5 |
| 冻结记录 | `13a4b19e…` |

---

## 2. Change ID 提案（模板，不赋实例）

建议结构：

```text
M2.1-CHG-<YYYYMMDD>-<NN>-<SCOPE>
```

字段：

- `M2.1`：治理基线；
- `CHG`：正式变更；
- 日期：UTC/Asia-Shanghai 统一；
- `NN`：当日序号；
- `SCOPE`：`ADR064-ACCEPT` / `ADR065-DOCTOR` / `ISO-DOCTOR` 等。
- 不使用 `ERRATA` 代替所有变更；errata 仅用于纯元数据/引用同步。

**本提案不生成实际 ID**；例如 `M2.1-CHG-2026-12-13-01-ADR064-ACCEPT` 只是示例，不是已分配 ID。

---

## 3. ADR 版本

| 选项 | 含义 | 风险 | 建议 |
| --- | --- | --- | --- |
| A. 1.0.0 | 正式接受决策 | 与历史 Candidate 跳跃；需记录 | **推荐候选** |
| B. 0.2.0 | 接受但仍低版本 | 与“Accepted”语义不符 | 不推荐 |
| C. 0.1.1 | 仅修订 | 不足以表达接受 | 不推荐 |

- 本提案建议 **接受后 ADR 版本为 1.0.0**，但**不分配**。
- 原 0.1.0 保留为历史 Candidate；接受记录引用 `22d680e9…` 候选 hash。
- 版本历史写明：Human ACCEPT WITH CONDITIONS；原始 MISSING；D01–D20/HDC。

---

## 4. Manifest 版本

| 场景 | 建议 |
| --- | --- |
| 仅 ADR-064 接受记录/overlay，18 文件不变 | **1.2.6**（next patch overlay） |
| 同时修改 18 冻结文件（如 ISOLATION） | **1.3.0**（独立 freeze/overlay） |
| 仅元数据/引用 | 1.2.x patch |

- 本提案建议 ADR-064 接受使用 **1.2.6**，但**不分配**。
- Manifest 1.2.5 继续为历史 overlay；新版本必须记录变更前后 hashes。
- 18 份冻结文件当前不变。

---

## 5. A1 计划版本

- ADR-064 接受不强制修改 A1 计划；A1 0.4.4 可保持。
- 若同步“ADR-064 accepted / 065 提前 / A1.0a/0b”，建议 0.4.5；但属于独立 A1 计划变更。
- **本提案不分配**。

---

## 6. 原子性与一致性

### 6.1 文件系统原子性

- 多文件无法原生原子替换；使用 **staging + journal + backup**。
- 变更前：记录 pre-hashes；复制原文件到受控备份。
- 应用顺序：ADR-064 → Acceptance Record → Manifest overlay → Change Record。
- 每步写 journal（`prepared/applied/verified` + hash）。
- 任一步失败：停止，按逆序恢复备份；验证 pre-hash；不得留下部分接受状态。
- 不接受“先改 Manifest、后改 ADR”的顺序；Manifest 最后记录实际 hash。

### 6.2 一致性

- 一个 Change ID 绑定：ADR-064 版本/hash、Acceptance Record、Manifest overlay、A1 计划版本（若改）。
- Change Record 列出所有文件 pre/post hash。
- Manifest 记录 Change ID/Record hash。
- 任何 hash 不一致：`PARTIAL/BLOCKED`，不得宣布完成。

### 6.3 部分落地识别

- journal 状态 + 文件 hash；
- 若 ADR 已改、Manifest 未改：`PARTIAL`；
- 若 Manifest 已改、Record 未改：`PARTIAL`；
- 一律回滚，不继续。

---

## 7. Acceptance Record 建议字段

- Change ID（待分配）
- Human decision（ACCEPT WITH CONDITIONS）
- Candidate URL/hash `22d680e9…`
- D01–D20/HDC-1…6 状态
- Residual risks (D04/D19, D13/D15)
- D16 external dependency
- D17 spec gap
- ADR version/hash（待分配）
- Manifest version/hash（待分配）
- Approver/date
- Rollback reference

## 8. 结论

- 本提案提供规则候选，**不产生正式 ID/版本**。
- B9 未批准前，任何 `M2.1-CHG-...`/1.0.0/1.2.6 都不是正式值。
- Human 需先批准规则，再授权具体 ID/版本。
