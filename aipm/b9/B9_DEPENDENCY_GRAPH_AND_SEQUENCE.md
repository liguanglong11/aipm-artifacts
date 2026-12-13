# B9 Dependency Graph and Change Sequence

| 字段 | 值 |
| --- | --- |
| 性质 | **PREP ONLY — R4.1 dependency/order** |
| 日期 | 2026-12-13 |
| 版本 | R4.1 |
| 结论 | 记录五层单向依赖；无 SHA-256 环 |
| 不修改 | 任何正式文件 |

---

## 0. 两套图（不得混用）

| 图 | 节点 | 边 | 用途 |
| --- | ---: | ---: | --- |
| Primary Execution Sequence | 5 | 4 | 正式文件生成/写入顺序 |
| Complete Hash Reference DAG | 5 | 10 | hash 引用/machine-check |

## 1. Primary Execution Sequence

**Candidate `22d680e9` 是 L0 的外部输入，不是五节点 DAG 成员，不计入任何节点/边。**

```mermaid
flowchart LR
  L0[L0 Acceptance Record] --> L1[L1 Change Record Core]
  L1 --> L2[L2 ADR-064 final]
  L2 --> L3[L3 Manifest Overlay]
  L3 --> L4[L4 Landing Receipt]
```

- Primary：**5 nodes / 4 edges**。
- 仅表示正式文件生成/写入顺序：L0→L1→L2→L3→L4。
- 不含 Candidate，也不含完整 hash 引用边。
- 箭头方向 = 写入顺序，不是完整 hash DAG。

### External Input（not a node）

- Candidate：`22d680e9…`；由 L0 读取。
- **不是 DAG 节点，不计入 Primary/Complete 的节点或边数。**
- 不绘制图内边；避免被误计为图节点。

---

## 1.1 Complete Hash Reference DAG

**5 nodes / 10 edges**。这是 hash 引用图；与 Primary 分离。

```mermaid
flowchart LR
  L0[L0 Acceptance Record] --> L1[L1 Change Record Core]
  L0 --> L2[L2 ADR-064 final]
  L1 --> L2
  L0 --> L3[L3 Manifest Overlay]
  L1 --> L3
  L2 --> L3
  L0 --> L4[L4 Landing Receipt]
  L1 --> L4
  L2 --> L4
  L3 --> L4
```

| 源 | 目标 |
| --- | --- |
| L0 | L1 |
| L0 | L2 |
| L1 | L2 |
| L0 | L3 |
| L1 | L3 |
| L2 | L3 |
| L0 | L4 |
| L1 | L4 |
| L2 | L4 |
| L3 | L4 |

```json
{"nodes":["L0","L1","L2","L3","L4"],"primary_edges":[["L0","L1"],["L1","L2"],["L2","L3"],["L3","L4"]],"hash_edges":[["L0","L1"],["L0","L2"],["L1","L2"],["L0","L3"],["L1","L3"],["L2","L3"],["L0","L4"],["L1","L4"],["L2","L4"],["L3","L4"]]}
```

- Complete 包含 Primary（4/10）。
- Primary 与 Complete 的节点/边数分别验证。
- L0–L4 正式文件当前 ABSENT；本次验证候选引用契约。
- Complete DAG 必须 `cycle=false`。

## 2. 工程依赖图

```mermaid
flowchart TD
  H[Human ADR-064 ACCEPT] --> L0[Acceptance Record]
  L0 --> L1[Core]
  L1 --> L2[ADR-064 final]
  L2 --> L3[Manifest Overlay]
  L3 --> L4[Receipt]
  L2 --> A11[A1.1 prerequisite]
  ADR65[ADR-065 independent] --> ISO[ISOLATION doctor errata]
  ISO --> A12[A1.2 D16]
  ADR65 --> LL8[A1.1 LL8 rules]
  D17[D17 runtime spec gap] --> RT[full runtime contract]
  A11 --> A12
  A12 --> A13[A1.3]
  A13 --> A14[A1.4]
  A14 --> A15[A1.5]
  A15 --> A16[A1.6]
  A16 --> A0b[A1.0b]
  A0b --> A17[A1.7]
  A17 --> A18[A1.8]
```

---

## 2.1 正式路径（PROPOSED，未创建）

| 层 | 路径 | 当前 |
| --- | --- | --- |
| L0 | `docs/ADR_M2_064_ACCEPTANCE_RECORD.md` | ABSENT |
| L1 | `docs/ADR_M2_064_CHANGE_RECORD_CORE.md` | ABSENT |
| L2 | `docs/adr/ADR-M2-064.md` | Candidate |
| L3 | `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` | 1.2.5 |
| L4 | `docs/ADR_M2_064_LANDING_RECEIPT.md` | ABSENT |

- L0/L1 必须实际写入正式路径，不能只 staging；
- L1 写入前 L0 必须已正式存在并 hash 校验；
- L2 **强制**引用 L0/L1 final hash；
- L4 Receipt 必须验证 L0–L3 的正式存在和 hash；
- `LANDED` 需 L0–L4 五份正式文件全部存在。

## 3. 依赖语义

| 边 | 类型 | 含义 |
| --- | --- | --- |
| Human→L0 | Decision | Human ACCEPT WITH CONDITIONS（外部输入） |
| L0→L1 | Hash | Core 引用 Acceptance final hash |
| L0→L2 | Hash | ADR 强制引用 Acceptance final |
| L1→L2 | Hash | ADR 强制引用 Core final |
| L0→L3 | Hash | Manifest 引用 Acceptance |
| L1→L3 | Hash | Manifest 引用 Core |
| L2→L3 | Hash | Manifest 引用 ADR |
| L0→L4 | Hash | Receipt 引用 Acceptance |
| L1→L4 | Hash | Receipt 引用 Core |
| L2→L4 | Hash | Receipt 引用 ADR |
| L3→L4 | Hash | Receipt 引用 Manifest |
| L2→A1.1 | Phase | ADR-064 accepted 是 A1.1 前置；仍需授权 |
| ADR-065→A1.1 | Phase | 065 未接受；LL8 规则不能完成 |
| ADR-065→ISO | Formal change | doctor 条款需独立 errata |
| ISO→A1.2 | Gate | D16 运营前必须生效 |
| D17→A1.1（参数无关） | 不阻断 | Resolver/Manifest/Tokenizer/LL8 规则 |
| D17→A1.1（参数相关） | Defers | 连接初始化/PRAGMA/WAL/sync/isolation 值 |
| D17→A1.2 | Block | 完整 runtime contract |

---

## 4. 可独立/必须等待

### 可独立（相对 ADR-064 接受）

- L0/L1/L2/L3/L4（ADR-064 接受落地）。
- 不捆绑 ADR-065/ISOLATION/A1 计划。
- D16 仍声明 065/ISO 依赖；接受记录保留。

### 必须等待 ADR-065

- A1.1 LL8 双锁规则/实现。
- A1.2 doctor/db 锁运营。
- ISOLATION doctor errata（与 065 文本协调）。

### 必须等待 ISOLATION

- A1.2 D16 运营 Gate。
- 任何声称 doctor/只读锁冲突已消除的声明。

### A1 计划同步

- ADR-064 接受不要求 A1 计划修改。
- 065 提前/A1.0a/0b/状态同步属于独立 A1 计划变更。
- A1.1 授权必须在 A1 计划修订（如需）+ 064/065 接受 + 授权后。

### Manifest/Receipt 时点

- Manifest 在 ADR/Core/Acceptance 后；
- Receipt 在 Manifest 后；
- 不得先写 Manifest/Receipt；
- Manifest 不引用 Receipt。

### ADR 索引 #16

- 18 冻结文件；不改。
- ADR-064 状态将 stale；需 Human 决定：
  - Acceptance Record 权威 + 历史索引；或
  - 另立 freeze errata 更新索引。
- 本任务不决定。

---

## 5. D16/D17

| 项 | ADR-064 接受 | A1.1 | A1.2 |
| --- | --- | --- | --- |
| D16 065/ISO 冲突 | 可接受但条件保留 | **阻断 LL8** | **阻断运营** |
| D17 runtime gap | 不阻断边界接受 | 完整参数阻断 | 完整参数阻断 |
| ADR-064 未落地 | — | 阻断 | 阻断 |
| ADR-065 未接受 | 不阻断 064 独立 | **阻断 LL8** | **阻断** |

**ADR-064 接受 ≠ ADR-065 接受。**

---

## 5.1 D17 子范围

| 工作 | 依赖 D17 值 | 状态 |
| --- | --- | --- |
| R10/LL8 规则/TK12 | 否 | A1.1 可做 |
| Resolver/URI/路径/锁 | 否 | A1.1 可做 |
| 连接初始化/PRAGMA/WAL/sync/isolation 具体值 | 是 | **DEFERRED；不得实现** |
| A1.2 runtime/运营 | 是（完整） | **阻断** |

**不得把整个 A1.1 标为阻断；也不得放行参数相关实现。**

## 6. 推荐顺序

1. Human 批准 B9 规则/ID/版本/路径/写入（**未完成**）。
2. L0 Acceptance → L1 Core → L2 ADR → L3 Manifest → L4 Receipt。
3. 独立 ADR-065 审议/接受（另案）。
4. ISOLATION doctor errata（另案）。
5. A1 计划同步（如需，另案）。
6. A1.1 授权（独立）。
7. D17 runtime 规范（另行）。

---

## 7. 结论

- 记录依赖为无环 DAG。
- 065/ISO/A1 计划/D17 是独立/外部依赖；不得混入 ADR-064 的 Change Record。
- ADR 索引 #16 保持 **UNKNOWN/HUMAN**。
