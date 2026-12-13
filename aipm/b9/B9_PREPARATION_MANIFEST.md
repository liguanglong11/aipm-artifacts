# B9 Preparation Manifest

| 字段 | 值 |
| --- | --- |
| 性质 | **PREP ONLY — NOT A FORMAL MANIFEST — R3** |
| 日期 | 2026-12-13 |
| 版本 | R3 |
| 正式 Manifest | 1.2.5，**未修改** |
| 正式 Change ID/版本 | **未分配** |
| ADR-064 | Human ACCEPT WITH CONDITIONS；正式文件仍 Candidate |
| B9 | 规则未批准；L0/L1 落地步骤与 ADR 强制引用已闭合 |

---

## 1. 交付物

| # | 文件 | 行数 | 字节 | SHA-256 |
| ---: | --- | ---: | ---: | --- |
| 1 | `docs/reviews/B9_GOVERNANCE_RULES_VERIFICATION.md` | 103 | 4,757 | `d387a675d30f56e161cf55513daa40ffb0680b12f44b34ca9a28a1003cf1cdec` |
| 2 | `docs/reviews/B9_FORMAL_FILE_CHANGE_MATRIX.md` | 99 | 4,987 | `8e4039c81be00c7efd9694e365bdf7044501eba6347df5799c74f6b3fcc1a8c4` |
| 3 | `docs/reviews/B9_CHANGE_ID_VERSION_GOVERNANCE_PROPOSAL.md` | 180 | 6,516 | `bc7e244c6cb541e447875032b0fc59256705826bac851fe7fc6dcf820d994baf` |
| 4 | `docs/reviews/B9_DEPENDENCY_GRAPH_AND_SEQUENCE.md` | 179 | 5,282 | `d85970ed8b70bede1c6665329b1705d651dff8ad9064d51c13691dd2ca36cffe` |
| 5 | `docs/reviews/B9_FORMAL_LANDING_EXECUTION_PLAN.md` | 175 | 7,489 | `c0d60c0119de1b173d8648e79d90012ca41c6fc61e71a9e6b819f8cb9201fca3` |
| 6 | `docs/reviews/B9_RESIDUAL_RISK_AND_SPEC_GAP_REGISTER.md` | 56 | 3,503 | `eb99ca0f29b5483cfb2b45babf4ff2fde83ce58adf9465cf3c220dc3c08938d7` |
| 7 | `docs/reviews/B9_HUMAN_DECISION_AND_AUTHORIZATION_LIST.md` | 48 | 2,017 | `ed88b76f3dcee95511bb000d2b442b1446944f8c367560e16e3d338c97eef458` |
| 8 | `docs/reviews/B9_FINAL_INTEGRATION_REPORT.md` | 182 | 7,224 | `42b1973ce4181da8684d889f708a9ef1e9bb7e262e26688774f7c3aed2433e0a` |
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

- L0/L1 必须从 staging 写入正式路径；
- 每文件：temp + fsync + `os.replace` + post-hash + `exists`；
- L0 先写，L1 引用 L0 final hash；
- L2 **强制引用** L0/L1 final hash；
- `LANDED` 必须 L0–L4 五份正式文件存在且 hash 链通过；
- staging 存在不等于正式落地。

## 3. R3 收敛结论

### 3.1 L0/L1

- L0 `docs/ADR_M2_064_ACCEPTANCE_RECORD.md`：`pre=ABSENT`，post-hash，journal；
- L1 `docs/ADR_M2_064_CHANGE_RECORD_CORE.md`：L0 final hash 前置，`pre=ABSENT`；
- L0 已落地、L1 未落地 = `PARTIAL`；
- 回滚只覆盖当前 hash 等于本次 post 的文件；未知外部 hash `BLOCKED`。

### 3.2 ADR 引用

- L2 ADR **MANDATORY** 引用 L0/L1 final hash；
- 不匹配/缺失 → 不写 ADR，`BLOCKED`；
- 不再出现 mandatory/optional 并存。

### 3.3 并发

- `flock` 协作式；R-19 不可消除竞态；
- 单文件 temp/fsync/replace；多文件非原子；
- 恢复不覆盖未知外部 hash。

## 4. 无环记录模型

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

## 5. 状态机

```text
DRAFT → PREPARED → APPLYING → LANDED
                    ↘ PARTIAL → ROLLED_BACK
                    ↘ PARTIAL → BLOCKED
PREPARED → ABORTED
```

## 6. 状态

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

## 7. 交付判定

- 准备包：**SELF_REVIEW_PASS**。
- 正式落地：**BLOCKED_BY_HUMAN_DECISION / BLOCKED_BY_AUTHORIZATION**。
- 外部：**BLOCKED_BY_EXTERNAL_DEPENDENCY**（065/ISO；D17 参数 gap）。
- 不是 PARTIALLY_COMPLETED：执行未开始。
- 不得把准备完成写成正式变更完成。
