# B9 Dependency Graph and Change Sequence

| 字段 | 值 |
| --- | --- |
| 性质 | **PREP ONLY — dependency/order** |
| 日期 | 2026-12-13 |
| 结论 | ADR-064 接受可独立记录；065/ISO/A1 计划/D17 为独立或外部依赖 |
| 不修改 | 任何正式文件 |

---

## 1. 依赖图

```mermaid
flowchart TD
  H[Human: ADR-064 ACCEPT WITH CONDITIONS] --> A64[ADR-064 formal accepted file]
  H --> R[Acceptance Record]
  A64 --> M[Manifest overlay]
  R --> M
  A64 --> CR[Formal Change Record]
  R --> CR
  M --> CR
  A65[ADR-065 independent accept] --> ISO[ISOLATION doctor revision]
  ISO --> D16[A1.2 D16 operational]
  A65 --> LL8[A1.1 LL8 rules / A1.2 operational]
  D17[D17 runtime parameter spec gap] --> RT[Full runtime parameter contract]
  A64 --> A11[A1.1 prerequisite]
  A65 --> A11
  A11 --> A12[A1.2]
  D16 --> A12
  RT --> A11
  A12 --> A13[A1.3]
  A13 --> A14[A1.4]
  A14 --> A15[A1.5]
  A15 --> A16[A1.6]
  A16 --> A0b[A1.0b]
  A0b --> A17[A1.7]
  A17 --> A18[A1.8]
```

---

## 2. 依赖语义

| 边 | 类型 | 含义 |
| --- | --- | --- |
| Human→ADR-064 | Formal acceptance | 需记录，不自动改文件 |
| ADR-064→Manifest | Record | Manifest overlay 记录 accepted 版本/hash |
| ADR-064→A1.1 | Prerequisite | ADR-064 已接受；A1.1 仍需授权 |
| ADR-065→A1.1 | **Separate/Required for LL8** | 065 未接受；A1.1 LL8 规则不能完成 |
| ADR-065→ISOLATION | Formal change | doctor 条款需独立 errata |
| ISOLATION→A1.2 | Gate | D16 运营前必须生效 |
| D17→A1.1/A1.2 | Spec gap | 边界可接受；完整 runtime 参数未闭合 |
| A1.1→A1.2 | Phase | 既有顺序 |
| A1.2→...→A1.8 | Phase | 既有顺序 |

---

## 3. 可独立/必须等待

### 可独立（相对 ADR-064 接受）

- ADR-064 正式文件/接受记录/Manifest overlay。
- 不捆绑 ADR-065、ISOLATION、A1 计划。
- **但** ADR-064 D16 仍声明 065/ISO 依赖；接受记录必须保留。

### 必须等待 ADR-065

- A1.1 LL8 双锁规则/实现（065 未接受 → 不能完成）。
- A1.2 doctor/db lock 运营。
- ISOLATION doctor errata（与 065 文本协调）。

### 必须等待 ISOLATION

- A1.2 D16 运营 Gate。
- 任何声称 doctor/只读锁冲突已消除的声明。

### A1 计划同步时点

- ADR-064 接受不要求 A1 计划修改。
- 若同步 065 提前/A1.0a/0b/ADR-064 accepted 状态，应在 **A1 计划独立变更** 中做，不能塞进 ADR-064 acceptance。
- A1.1 授权必须在 A1 计划修订（如需）+ 064/065 接受 + 授权后。

### Manifest 更新时点

- ADR-064 文件/接受记录完成后，最后写 Manifest overlay（记录实际 hash）。
- 不得先写 Manifest 后改文件。
- 若 18 冻结文件不变，Manifest 1.2.6 overlay；若改 ISOLATION，需独立 1.3.0/freeze 变更。

### ADR 索引 #16

- 是 18 冻结文件；不改。
- 其 ADR-064 Candidate 状态将过时；需 **Human 决定**：
  - 接受“历史索引 + Acceptance Record 权威”，或
  - 另立 freeze errata 更新索引（会改变 18 hash）。
- 本任务不决定。

---

## 4. D16 / D17 影响

| 项 | 是否阻断 ADR-064 接受 | 是否阻断 A1.1 | 是否阻断 A1.2 |
| --- | --- | --- | --- |
| D16 065/ISO 冲突 | **NO**（接受记录可带条件） | **YES（LL8）** | **YES（运营）** |
| D17 runtime gap | **NO** | 边界可；完整参数**YES** | 完整参数**YES** |
| ADR-064 未落地 | — | **YES** | **YES** |
| ADR-065 未接受 | NO（独立） | **YES（LL8）** | **YES** |

**注意**：ADR-064 接受不等于 ADR-065 接受；不得把 065 塞入 064 的 Change Record。

---

## 5. 推荐顺序

1. Human 批准 B9 规则/版本/ID（**未完成**）。
2. ADR-064 正式文件 + Acceptance Record。
3. Manifest overlay 记录。
4. 独立 ADR-065 审议/接受（另案）。
5. ISOLATION doctor errata（另案）。
6. A1 计划同步（如需，另案）。
7. A1.1 授权（独立）。
8. D17 runtime 规范（另行）。

---

## 6. 结论

- 依赖无环；ADR-064 acceptance 可独立落地。
- 065/ISO/A1 计划/D17 是**独立/外部依赖**，不得混入一个 Change Record。
- 18 冻结索引问题保持 **UNKNOWN/HUMAN**。
