# B9 Formal File Change Matrix

| 字段 | 值 |
| --- | --- |
| 性质 | **PREP ONLY — file-level change matrix** |
| 日期 | 2026-12-13 |
| 结论 | ADR-064 接受可独立记录；不得打包 ADR-065/ISOLATION/A1 计划 |
| 关键约束 | 18 份冻结文件及冻结记录当前不得修改 |

---

## 1. 矩阵

| 文件 | 当前状态 | 是否修改 | 原因 | 依赖 | 所需授权 |
| --- | --- | --- | --- | --- | --- |
| `docs/adr/ADR-M2-064.md` | 0.1.0 Candidate / NOT ACCEPTED | **YES（正式落地阶段）** | 将 Human 接受的 WP4-R1 候选转为正式 Accepted ADR | Human ADR-064 接受；B9 版本规则；正式版本号 | Human 授权正式写入 + 版本分配 |
| 新增正式 Acceptance Record | 不存在 | **YES（提议）** | 记录 ACCEPT WITH CONDITIONS、候选 hash、D01–D20/HDC、残余、版本 | ADR-064 正式文件；B9 | Human 批准路径/ID/格式 |
| `docs/adr/ADR-M2-065.md` | 0.2.1 Candidate | **NO（本变更）** | ADR-065 需独立审议/接受；D16 外部依赖 | 独立 ADR-065 决策 | 不得捆绑 |
| `docs/ISOLATION_AND_LOCK_SPEC.md` | 1.0.2 | **NO（本变更）** | doctor 条款与 D16 冲突；需独立正式 errata/变更 | ADR-065/ISOLATION 协调；18 冻结例外 | 独立正式变更授权 |
| `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` | 0.4.4 | **NO（本变更，建议）** | ADR-064 接受不自动改变阶段；A1.1 仍未授权 | 可选状态/版本同步另议 | 若改需独立 A1 计划授权 |
| `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` | 1.2.5 | **YES（正式落地，overlay）** | 记录 ADR-064 接受版本/hash/Change ID/Record | ADR-064 文件 + Record 完成 | Human 授权 + B9 版本 |
| `docs/ADR_M2_052_066.md`（#16，冻结） | 1.0.0 / ADR-064 标 Candidate | **NO / UNKNOWN（本变更）** | 更新会改变 18 冻结文件 hash；需单独 freeze errata/决定 | Human 对冻结索引的处理 | 不得自行改；需 Human |
| 新增 Formal Change Record | 不存在 | **YES（提议）** | 原子变更、hash、回滚、批准链 | B9 规则/ID/路径 | Human 批准 |
| 18 份冻结文件 | 18/18 | **NO** | 本变更不得触碰 | — | 禁止 |
| 冻结记录 | `13a4b19e…` | **NO** | 不得改写基线 | — | 禁止 |
| 产品源码/测试 | 未改 | **NO** | 本任务仅治理 | — | 禁止 |

---

## 2. 三类变更的区分

### A. ADR-064 接受记录落地

- 正式 ADR-064 文件（Accepted）。
- Acceptance Record。
- Manifest overlay。
- 可选 ADR 索引；**本提案不改**（冻结 #16）。
- **不需要** ADR-065/ISOLATION/A1 计划变更。

### B. ADR-065 独立接受 + doctor 修订

- ADR-065 需独立 Human 审议/接受；可附 doctor 文本提案。
- ISOLATION 1.0.2 doctor 条款需正式 errata/变更；涉及 18 冻结文件，需独立 freeze/overlay 授权。
- 不得与 ADR-064 接受捆绑。

### C. A1 计划同步

- ADR-064 接受不自动修改 A1 计划。
- WP2 的 065 提前/A1.0a/0b 等计划变更仍独立；需 A1 计划授权。
- A1.1 仍需独立授权。

---

## 3. 未修改的理由

- ADR-065 未接受；不得因 064 接受而修改。
- ISOLATION 1.0.2 是冻结规范；D16 外部依赖需独立正式变更。
- A1 计划当前 0.4.4；接受 ADR-064 不在本任务自动改变阶段。
- ADR 索引 #16 是 18 冻结文件之一；直接改会破坏 hash/基线。
- Manifest 是 overlay 记录，可更新；不是 18 份之一。

---

## 4. 结论

- 文件级范围已确定。
- ADR-064 正式落地可独立于 065/ISO/A1 计划；但 **D16/A1.2 依赖 065/ISO**。
- 18 冻结文件/记录、产品/测试：**不变**。
- 所有正式写入需 Human 授权；本报告不执行。
