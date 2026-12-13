# B9 Governance Rules Verification

| 字段 | 值 |
| --- | --- |
| 性质 | **PREP ONLY — B9 rule verification / R1** |
| 日期 | 2026-12-13 |
| B9 原始定义 | 正式变更 ID / Manifest 版本治理 |
| B9 状态 | **方向有确认；正式规则未批准** |
| ADR-064 | Human **ACCEPT WITH CONDITIONS**；正式文件仍 Candidate / NOT ACCEPTED |
| 结论 | B9 未闭合；不得分配 Change ID/版本/Manifest ID |

---

## 1. B9 原始定义

`docs/reviews/A1_PRE_IMPLEMENTATION_READINESS_AUDIT.md`：

> “B9 | 正式变更 ID/Manifest 版本治理 | Manifest 1.2.4、A1 0.4.3 已存在；没有明确的 patch/正式变更 ID 规则文件 | Human 明确版本治理与正式变更 ID 规则；不得自行发明 | GOVERNANCE-DECISION | A1.0 证据冻结及后续变更”

**FACT**：B9 要求 Human 明确规则；没有已批准的 B9 规则文件。

## 2. 当前真实状态

| 项 | 值 |
| --- | --- |
| ADR-064 正式文件 | 0.1.0 / Candidate / NOT ACCEPTED / `71c6199e…` |
| ADR-064 WP4-R1 最终候选 | unversioned / `22d680e9…` |
| Human ADR-064 | **ACCEPT WITH CONDITIONS** |
| 正式 Acceptance Record | **不存在** |
| ADR-065 | 0.2.1 / Candidate / NOT ACCEPTED / `2d6de66e…` |
| ISOLATION | 1.0.2 / `8fa2f36d…` |
| A1 计划 | 0.4.4 / `115a5452…` |
| Manifest | 1.2.5 / `b62c6c1c…` |
| 冻结记录 | `13a4b19e…` |
| ADR 索引 #16 | `docs/ADR_M2_052_066.md` / 1.0.0 / `3a987978…` |
| B9 正式规则 | **未批准** |
| 正式 Change ID | **未分配** |
| 正式 ADR 版本 | **未分配** |
| Manifest 新版本 | **未分配** |

## 3. R1 目标：消除哈希循环

B9 落地不能使用“Manifest 引用 Record、Record 又引用 Manifest”的循环结构。R1 采用五层单向依赖：

```text
Acceptance Record
  → Change Record Core
  → ADR-064 final
  → Manifest Overlay
  → Landing Receipt
```

- **Acceptance Record**：Human 决策、候选 hash、条件；不引用最终 ADR/Manifest/Receipt hash。
- **Change Record Core**：执行契约、文件/版本计划；引用 Acceptance Record hash；不引用最终 Manifest/Receipt hash。
- **ADR-064 final**：接受版本；引用 Acceptance/Core；不引用 Manifest/Receipt hash。
- **Manifest Overlay**：引用 ADR-064 hash、Acceptance hash、Core hash；**不引用 Receipt hash**。
- **Landing Receipt**：唯一最终收据；引用 ADR/Record/Manifest hash；没有文件反向引用它。

**任何 SHA-256 循环均禁止。** Manifest 不包含自身 hash；Receipt 记录 Manifest 的外部 hash。详见 `B9_CHANGE_ID_VERSION_GOVERNANCE_PROPOSAL.md`。

## 4. 解释边界

- ADR-064 Human 接受 ≠ B9 已批准 / 正式 ADR 已落地 / A1.1 已授权。
- B9 方向确认 ≠ B9 规则细节批准。
- ADR-065 仍 Candidate；ADR-064 接受不等于 065 接受。
- 本报告不分配 ID/版本，不写正式文件。

## 5. 结论

- B9 规则核验：**完成（现状=规则缺口）**。
- 无环记录模型：**R1 已定义**。
- 当前正式落地：**BLOCKED_BY_HUMAN_DECISION / BLOCKED_BY_AUTHORIZATION**。
