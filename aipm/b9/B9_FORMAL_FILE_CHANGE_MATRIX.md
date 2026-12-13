# B9 Formal File Change Matrix

| 字段 | 值 |
| --- | --- |
| 性质 | **PREP ONLY — R4 file-level matrix** |
| 日期 | 2026-12-13 |
| 版本 | R4 |
| 结论 | ADR-064 接受可独立记录；不得打包 ADR-065/ISOLATION/A1 计划 |
| 记录模型 | Acceptance → Core → ADR → Manifest → Receipt（单向） |

---

## 1. 文件矩阵

| 文件 | 当前状态 | 是否修改 | 原因 | 依赖 | 所需授权 |
| --- | --- | --- | --- | --- | --- |
| `docs/adr/ADR-M2-064.md` | 0.1.0 Candidate | **YES（授权后）** | 转正式 Accepted | Acceptance + Core | Human 正式写入 + 版本 |
| 新增 Acceptance Record | 不存在 | **YES（提议）** | Human ACCEPT WITH CONDITIONS；候选 hash | Human 决策 | 路径/格式/写入 |
| 新增 Change Record Core（唯一 Formal Change Record） | 不存在 | **YES（提议）** | 执行契约/文件/版本计划；**就是 Formal Change Record，不另建文件** | Acceptance Record | 写入授权 |
| `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` | 1.2.5 | **YES（overlay）** | 记录 ADR/Acceptance/Core hash | ADR + Core + Acceptance | Human + B9 版本 |
| 新增 Landing Receipt | 不存在 | **YES（执行后）** | 最终收据：ADR/Record/Manifest hash | ADR/Record/Manifest | 执行后写入 |
| `docs/adr/ADR-M2-065.md` | 0.2.1 Candidate | **NO** | 独立审议/接受 | — | 不得捆绑 |
| `docs/ISOLATION_AND_LOCK_SPEC.md` | 1.0.2 | **NO（本变更）** | doctor 冲突需独立 errata | — | 独立授权 |
| `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` | 0.4.4 | **NO（建议）** | 接受不自动改阶段 | — | 若改另批 |
| `docs/ADR_M2_052_066.md` #16 | 1.0.0，标 ADR-064 Candidate | **NO / UNKNOWN** | 18 冻结；更新需 freeze 决定 | Human | 不得自行改 |
| 18 冻结文件/记录 | 18/18 | **NO** | 禁止 | — | 禁止 |
| 产品源码/测试 | 未改 | **NO** | 本任务仅治理 | — | 禁止 |

---

## 1.2 DAG 计数

- Primary：5 节点 / 4 边（L0→L1→L2→L3→L4）。
- Complete Hash DAG：5 节点 / 10 边（L0→L1/L2/L3/L4；L1→L2/L3/L4；L2→L3/L4；L3→L4）。
- 两图分离；矩阵/执行顺序使用 Primary，hash 验证使用 Complete。

## 2. 五层记录结构

| 层 | 文件 | 生成时点 | 引用 | 不引用 |
| --- | --- | --- | --- | --- |
| L0 | Acceptance Record | 正式落地前，Human 决策后 | 候选 hash、D01–D20/HDC、条件、计划版本 | 最终 ADR/Manifest/Receipt hash |
| L1 | Change Record Core（唯一 Formal Change Record） | 落地前 | Acceptance hash、文件清单、计划版本/ID | 最终 Manifest/Receipt hash |
| L2 | ADR-064 final | 正式写 | **必须引用 L0/L1 final hash（MANDATORY）** | Manifest/Receipt hash |
| L3 | Manifest Overlay | L2 之后 | ADR final hash、Acceptance/Core hash | Receipt hash、自身 hash |
| L4 | Landing Receipt | L3 之后 | ADR/Acceptance/Core/Manifest hash | 无（终止节点） |

**关键**：

- Manifest 不引用 Receipt；
- Receipt 单向引用 Manifest；
- Manifest 不嵌入自身 hash；
- 任何文件都不引用 Receipt 的 hash（Receipt 是终点）；
- Acceptance/Core 不引用最终 Manifest。

---

## 1.1 正式路径（PROPOSED，未创建）

| 层 | 正式路径 |
| --- | --- |
| L0 | `docs/ADR_M2_064_ACCEPTANCE_RECORD.md` |
| L1 | `docs/ADR_M2_064_CHANGE_RECORD_CORE.md` |
| L2 | `docs/adr/ADR-M2-064.md` |
| L3 | `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` |
| L4 | `docs/ADR_M2_064_LANDING_RECEIPT.md` |

所有 L0/L1/L4 路径当前 **ABSENT**；L2/L3 存在但未落地接受。路径待 Human 批准。

## 2.1 身份结论

**Change Record Core = Formal Change Record，同一文件。** 本包不创建第二个正式记录；所有矩阵/依赖/写入/回滚均只管理 L1。若未来需要独立审计副本，只能作为非权威复制，不进入五层模型。

## 2.2 D17 子范围

| A1.1 工作 | 依赖参数值 | 状态 |
| --- | --- | --- |
| Resolver/URI/路径/锁 | 否 | 可实现 |
| Manifest/fingerprint/Tokenizer | 否 | 可实现 |
| LL8 规则/原语 | 否 | 规则可做 |
| 连接初始化/PRAGMA/WAL/sync/isolation 值 | 是 | DEFERRED |
| A1.2 runtime/运营 | 是（完整） | 阻断至规范补齐 |

## 2.3 L0/L1 正式落地

- L0/L1 从 staging 生成，分别写入上述正式路径；
- 每文件：同目录 temp + fsync + `os.replace` + post-hash + `exists`；
- 新文件 `pre=ABSENT`；L0 先写，L1 必须引用 L0 final hash；
- L0 已落地、L1 未落地 = `PARTIAL`；只回滚当前 hash 等于本次 post 的文件；未知外部 hash 不覆盖，`BLOCKED`；
- **staging 不等于正式落地**；`LANDED` 必须 L0–L4 五份正式文件存在且 hash 链通过。

## 3. 不修改的理由

- ADR-065 未接受；不得因 064 接受而修改。
- ISOLATION 1.0.2 是冻结规范；D16 需独立 errata。
- A1 计划 0.4.4；接受 ADR-064 不自动改变阶段。
- ADR 索引 #16 是 18 冻结文件；直接改会破坏 hash/基线。
- Manifest 是 overlay，可更新；不是 18 份之一。

---

## 4. 结论

- 文件级范围已确定；无环引用已定义。
- ADR-064 落地可独立于 065/ISO/A1 计划；D16/A1.2 仍依赖 065/ISO。
- 18 冻结/记录/产品/测试：不变。
- 所有正式写入需 Human 授权；本报告不执行。
