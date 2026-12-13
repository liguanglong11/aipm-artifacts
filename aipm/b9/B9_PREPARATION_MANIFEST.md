# B9 Preparation Manifest

| 字段 | 值 |
| --- | --- |
| 性质 | **PREP ONLY — NOT A FORMAL MANIFEST — R4.1** |
| 日期 | 2026-12-13 |
| 版本 | R4.1 |
| 正式 Manifest | 1.2.5，**未修改** |
| 正式 Change ID/版本 | **未分配** |
| ADR-064 | Human ACCEPT WITH CONDITIONS；正式文件仍 Candidate |
| B9 | 规则未批准；主链/完整 DAG 分离；L0–L4 路径已定义但 ABSENT |

---

## 1. 交付物

| # | 文件 | 行数 | 字节 | SHA-256 |
| ---: | --- | ---: | ---: | --- |
| 1 | `docs/reviews/B9_GOVERNANCE_RULES_VERIFICATION.md` | 111 | 5,144 | `2edba3698eaa0b0fb589d7d4ee39cd00af9e38fa80518b17537b10552a529a0b` |
| 2 | `docs/reviews/B9_FORMAL_FILE_CHANGE_MATRIX.md` | 106 | 5,270 | `66f70e53e076a50d41b2c5281433c2099e2e8d924913cf127e1c0e8b0e430b39` |
| 3 | `docs/reviews/B9_CHANGE_ID_VERSION_GOVERNANCE_PROPOSAL.md` | 188 | 6,814 | `f7c3781f2b46ad0c4e27fa172cf1059a28bd798e53496599ba5955f8bc8a1455` |
| 4 | `docs/reviews/B9_DEPENDENCY_GRAPH_AND_SEQUENCE.md` | 234 | 6,992 | `b36abd700eaea60fc4bb5ff9b60355808d293a6e33e3c226e95cae7114e11a62` |
| 5 | `docs/reviews/B9_FORMAL_LANDING_EXECUTION_PLAN.md` | 183 | 7,864 | `66b333fb7a5bd3236c77bf8bff13df1d3b225989a5773ce2cced79d42f1217ee` |
| 6 | `docs/reviews/B9_RESIDUAL_RISK_AND_SPEC_GAP_REGISTER.md` | 57 | 3,685 | `2e94e99d851804d33a608b42b52593a3ecdcfa8e5833bd759b2b674b52a138ba` |
| 7 | `docs/reviews/B9_HUMAN_DECISION_AND_AUTHORIZATION_LIST.md` | 49 | 2,039 | `4863aedbe8f9ea8f0bd8ff49747f669647db564cc82fddd4a6e5fc28661cc4c4` |
| 8 | `docs/reviews/B9_FINAL_INTEGRATION_REPORT.md` | 210 | 8,575 | `74e4f9cb21439953217aadc616707ee83de0cfcf5f65ca855f58b0861b70f298` |
| 9 | `docs/reviews/B9_PREPARATION_MANIFEST.md` | — | — | self-hash reported at publication |

> 自引用文件不嵌入自身 hash；本 Manifest 不引用自身/Receipt hash。  
> 八个被列文件均不引用本 Manifest hash，因此 **无 SHA-256 循环**。

---

## 2. 正式路径（PROPOSED，未创建）

| 层 | 路径 | 当前 |
| --- | --- | --- |
| L0 | `docs/ADR_M2_064_ACCEPTANCE_RECORD.md` | ABSENT |
| L1 | `docs/ADR_M2_064_CHANGE_RECORD_CORE.md` | ABSENT |
| L2 | `docs/adr/ADR-M2-064.md` | Candidate |
| L3 | `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` | 1.2.5 |
| L4 | `docs/ADR_M2_064_LANDING_RECEIPT.md` | ABSENT |

- L0/L1 必须从 staging 写入正式路径（temp/fsync/replace/post-hash）；
- L2 **MANDATORY** 引用 L0/L1 final hash；
- `LANDED` 必须 L0–L4 五份正式文件存在且 hash 链通过；
- staging ≠ formal landing。

## 2.1 R4.1 微修订

- 仅修改 `B9_DEPENDENCY_GRAPH_AND_SEQUENCE.md`：
  - Primary Mermaid 严格为 4 条顺序边；
  - Complete Hash DAG 单独绘制 10 条引用边；
  - Candidate 标记为 L0 外部输入，不在图内、不计节点/边。
- 其余七份文件的 R4 hash 不变；本 Manifest 更新依赖图 hash。

## 3. R4 两套图

| 图 | 节点 | 边 | 用途 |
| --- | ---: | ---: | --- |
| Primary Execution Sequence | 5 | 4 | 写入顺序 |
| Complete Hash Reference DAG | 5 | 10 | hash 引用/机器验证 |

完整边：

```text
L0 → L1, L0 → L2, L1 → L2,
L0 → L3, L1 → L3, L2 → L3,
L0 → L4, L1 → L4, L2 → L4, L3 → L4
```

- Primary 不得替代 Complete。
- Complete DAG cycle=false。
- L0–L4 正式文件 ABSENT；本轮为候选引用契约验证；R-22 记录该边界。

## 4. R4 收敛结论

### 4.1 L0/L1

- L0/L1 正式路径已定义，当前 ABSENT；
- staging 后按 L0→L1 写入正式路径；
- L0 先写，L1 引用 L0 final；
- L0 已落地/L1 失败 = `PARTIAL`；未知外部 hash `BLOCKED`。

### 4.2 ADR

- L2 强制引用 L0/L1 final hash；
- 不再存在 mandatory/optional 并存。

### 4.3 并发

- `flock` 协作式；R-19 不可消除竞态；
- 单文件 temp/fsync/replace；多文件非原子；
- 恢复不覆盖未知外部 hash。

## 5. 无环记录模型

```text
L0 Acceptance Record
  → L1 Change Record Core（唯一 Formal Change Record）
  → L2 ADR-064 final
  → L3 Manifest Overlay
  → L4 Landing Receipt
```

- Manifest 不引用 Receipt、不嵌入自身 hash；
- Receipt 单向引用 Manifest；
- 无文件引用 Receipt；
- 无循环。

## 6. 状态机

```text
DRAFT → PREPARED → APPLYING → LANDED
                    ↘ PARTIAL → ROLLED_BACK
                    ↘ PARTIAL → BLOCKED
PREPARED → ABORTED
```

## 7. 状态

| 项 | 状态 |
| --- | --- |
| B9 治理规则 | **未批准** |
| ADR-064 Human | ACCEPT WITH CONDITIONS |
| ADR-064 正式文件 | Candidate / NOT ACCEPTED |
| 正式 Acceptance Record | **不存在** |
| Change ID | **未分配** |
| ADR 正式版本 | **未分配** |
| Manifest 新版本 | **未分配** |
| ADR-065 | Candidate / NOT ACCEPTED |
| ADR-059 | A1.2 |
| A1 | PREP ONLY |
| A1.1 | NOT AUTHORIZED |
| 18 冻结/记录 | UNCHANGED |
| M2.1 基线 | UNCHANGED |

---

## 8. 交付判定

- 准备包：**SELF_REVIEW_PASS**。
- 正式落地：**BLOCKED_BY_HUMAN_DECISION / BLOCKED_BY_AUTHORIZATION**。
- 外部：**BLOCKED_BY_EXTERNAL_DEPENDENCY**（065/ISO；D17 参数 gap）。
- 不是 PARTIALLY_COMPLETED：执行未开始。
- 不得把准备完成写成正式变更完成。
