# AIPM M2.1 — Design Freeze Manifest

| 字段 | 值 |
| --- | --- |
| 文档版本 | **1.2.8-review-candidate** |
| 状态 | **REVIEW CANDIDATE — NOT LANDED — NOT EFFECTIVE** |
| 日期 | 2026-12-16（Asia/Shanghai） |
| 基线 | HEAD `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182`；branch `main` |
| 范围 | M2.1 Database Foundation 设计基线（不含实现/验证）；R8 正式变更见 §5；A1 R4 正式变更见 §6 |

---

## 1. 冻结文件

| # | 路径 | 版本 | 职责 | 状态 | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| 1 | `docs/CORE_DATA_MODEL.md` | 1.3.1 | 数据模型语义权威 + M2.1 Annex | 设计冻结候选 | `3bf269e1de1561c450e4949204bf9f40d14054cb66db8c22ebc9791dff41a77f` |
| 2 | `docs/AGENT_AUTHORIZATION_API.md` | 1.1.1 | 授权 API 契约 | 设计冻结候选 | `e074b8546a19bd27edc69f95cddbecac8709aaf956a859c68109324700d705da` |
| 3 | `docs/AGENT_CAPABILITY_MODEL.md` | 0.6.1 | 能力语义 | 设计冻结候选 | `5b4e4bccd58b458cc22f1c78bebd7bb86dd4bbcf7d1f684d6fc004928677647b` |
| 4 | `docs/AGENT_CAPABILITY_CATALOG.md` | 0.6.2 | Catalog 清单/seed | 设计冻结候选 | `e46a65e0d02914d0352bdeb7bd6f01fd05637a10a677a9cba39372822491632b` |
| 5 | `docs/SCHEMA_MANIFEST_SPEC.md` | 2.0.1 | 机器 Schema 唯一权威 + fingerprint v2 | 设计冻结候选 | `824c2698365005977f1f33e9a3ea743851432b2f3e12f03734814e5674346488` |
| 6 | `docs/MIGRATION_ARCHITECTURE_SPEC.md` | 1.0.1 | revision 顺序/事务/恢复 | 设计冻结候选 | `924ba0fa2f69e76f2eb9ba53c3f697cf9bd246022de37d7b5feb61bcf2907fee` |
| 7 | `docs/ACTOR_IDENTITY_MATRIX.md` | 1.0.1 | 29 字段分类 + G7 映射 | 设计冻结候选 | `28c963a56076aa598628a75ef8f1abd6eff97379a7f7925e7b92632dc0c133b5` |
| 8 | `docs/SYSTEM_ACTOR_SPEC.md` | 1.0.0 | system actor 约束/Provisioning/G7 | 设计冻结候选 | `be6e284c2ea81b02d96c13f1f77c9bab267105259c8226c46444f73a44eeadc2` |
| 9 | `docs/IDEMPOTENCY_LEGACY_SPEC.md` | 1.0.0 | 幂等 16 列 + Legacy Adapter | 设计冻结候选 | `34a2c668acce8f406f1811ce64f8e3b30d0b5381d1b8aff5aa328370cb83966b` |
| 10 | `docs/STARTUP_GATE_SPEC.md` | 1.0.1-review-candidate | G0–G9 启动门禁 | 设计冻结候选 | `fa78cacd6782ffa2157479ccacee037d6a6c3b650238a4176ead4f7f16cef662` |
| 11 | `docs/SQLITE_TXN_SPEC.md` | 1.0.0 | 显式事务配方 | 设计冻结候选 | `2a23af309df0676341248bb994b53d57f4e45d1a61c94622973a25b53ada21bb` |
| 12 | `docs/ISOLATION_AND_LOCK_SPEC.md` | **1.0.3-review-candidate** | 离线协议/双锁/Resolver | 设计冻结候选 | `93e48e16fd8af45bac5eef78fa7db200e946fb021cf12b992cb5bc640f565022` |
| 13 | `docs/WAL_BACKUP_SPEC.md` | 1.0.0 | WAL 快照/恢复 + E-10 | 设计冻结候选 | `0dbf67a1a63d94b2f47ef769e33666316bd4060b6e7667e2191a1020137fc38d` |
| 14 | `docs/CI_DRIFT_SPEC.md` | 1.0.0 | CI 防漂移 + 向量 | 设计冻结候选 | `067b3c368d00725f065b7cff5b9732dc8944b023dc7b2d46cb4376488b0700b6` |
| 15 | `docs/TEST_MATRIX_M2_1_DB.md` | 1.0.0 | 测试清单/状态 | 设计冻结候选 | `c5930da0030b0cd293a37293109272496e1e3dd9e09859cf2306ca79bfd73f14` |
| 16 | `docs/ADR_M2_052_066.md` | 1.0.0 | ADR 052–066 索引 | 设计冻结候选 | `3a987978c7143aaa5175e5b3e22d19c0e69f7fa4dbfeb222b0167e7aaa283b01` |
| 17 | `docs/RISK_REGISTER_M2_1.md` | 1.0.0 | 风险登记 | 设计冻结候选 | `7d081e9f5a7c611745f1d84a3e22e134c959b9f6df207583c41091264666012a` |
| 18 | `docs/GOVERNANCE_SPEC.md` | 0.9.1 | 治理规范（规范性；API 契约以 AGENT_AUTHORIZATION_API 为准） | 设计冻结候选 | `6a1b39959d4cb3aeb4a70b5656310b9f9b390cfaf74b9245b734d9001a0c2844` |

本清单不包含自身（避免循环哈希）与审查报告；R3.x 系列为**引用既有冻结、未修改**，不纳入本表。

**R8 正式变更（1.2.1）**：仅 #12 ISOLATION 内容/版本更新到 1.0.1；#16 ADR 索引文件未改，仅校正 Manifest hash 记录；其余 16 份冻结文件未修改；新增正式变更记录不纳入 18 份冻结集合。详见 §5。

**A1 状态措辞澄清（1.2.2）**：A1 0.4.0 → 0.4.1，仅修正“当前状态/未来条件性 BLOCKED”措辞；不改变架构、Gate 条件或执行顺序，不改变 18 份冻结集合/基线。

**成功路径锁释放澄清（1.2.3）**：ISOLATION 1.0.1 → 1.0.2、A1 0.4.1 → 0.4.2，仅明确 OP-5C 成功后继续持双锁至 ISO-8 成功、再 OP-4R 释放；不改变架构、锁协议、Gate 条件或失败恢复策略。

**ISOLATION 交叉引用同步（1.2.4）**：A1 0.4.2 → 0.4.3，仅将 §6.1 的 ISOLATION 引用从 1.0.1 更新为 1.0.2 §4；不改变技术内容、Gate、锁协议、顺序或 OPEN。

**D1–D3 元数据/状态同步（1.2.5）**：A1 0.4.3 → 0.4.4；ADR-059/065 0.2.0 → 0.2.1；更新 A1 §1.5 Manifest 1.2.4 hash、ADR 来源版本与 A1-G2 PASS 状态；不改变 ADR 决策、技术语义或 18 份冻结集合。

**本轮纠错（C-01..C-04）**：更新 7 份冻结文件（上表 #1–#7）。

**终审纠错（C-01-R/C-05/C-06）**：CATALOG 0.6.2；`GOVERNANCE_SPEC` 纳入管理（#18）；Manifest 自身 SHA-256 **不在表内**（避免递归），由 `M2_1_FINAL_AUDIT_CORRECTION_REPORT.md` 与 Package Report 记录。

**A1.2 pre-admission normative alignment candidate (Manifest 1.2.8-review-candidate)**: only #10 STARTUP_GATE_SPEC and #12 ISOLATION_AND_LOCK_SPEC change version/SHA; the other 16 frozen entries are unchanged, membership stays 18. This is a review candidate only; not effective until separate Human landing authorization. See §7.

## 2. 状态说明

| 状态词 | 含义 |
| --- | --- |
| 设计冻结候选 | 内容可用于冻结审计；**未实现** |
| 未实现 | 无代码/迁移/触发器/门禁 |
| 未执行 | 测试 0 运行；E-10 未执行 |
| 历史证据 | E-5 等仓库外实验，不等同验收 |

## 3. 纠错记录

| 项 | 内容 | 涉及冻结文件 |
| --- | --- | --- |
| C-01 | 新项目 Agent 默认仅 `capability.request` | CORE、API、MODEL、CATALOG |
| C-02 | revision 统一为 0002a–0002d | CORE、MIGRATION、API |
| C-03 | Emergency Revoke 完整协议 | CORE、API、MODEL、CATALOG |
| C-04 | Actor 外键专项优先于通用规则 | CORE、ACTOR、SCHEMA_MANIFEST |
| C-06 | GOVERNANCE_SPEC 纳入 Manifest（18 份） | GOVERNANCE |

## 4. 关键事实

- 18 份文件中 13 份为新建（清单“需修订”实为新建）；5 份为既有冻结文档的最小修订（CORE/API/MODEL/CATALOG/GOVERNANCE）。
- 所有规范中的“验证状态”均为未实现/未执行；**没有任何 PASS 标记**。
- 本 manifest 不构成冻结宣布；需 ChatGPT 最终核验。

## 5. R8 正式变更记录（Manifest 1.2.5）

| 字段 | 值 |
| --- | --- |
| 变更记录 | `docs/A1_G2_R8_FORMAL_CHANGE_RECORD.md` |
| 变更记录 SHA-256 | `55cfcbf5cdf798bbe2ae8ca2cd6dd29cfea19f2e750f8b990542497dd75b8db3` |
| 已批准 R8 | `docs/reviews/A1_G2_ISO_WAL_FINAL_CHANGE_PACKAGE_R8.md` |
| R8 SHA-256 | `d7f57efaa28c30faef897dd9ecfd535d20cb1b8dae865265132cf2866d3583da` |
| 冻结记录 | `docs/M2_1_FORMAL_DESIGN_FREEZE_RECORD.md`（未修改） |
| 冻结记录 SHA-256 | `13a4b19ec17d9785731966418e7d0a21fea137a75870f0f16101c97b7985b076` |

**本次正式修改**：

| 文件 | 版本 | SHA-256 |
| --- | --- | --- |
| `docs/ISOLATION_AND_LOCK_SPEC.md` | **1.0.2** | `8fa2f36d1426ce2032a377a1ea124eb317eff61a772c0c59aa35bd548f9850da` |
| `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` | **0.4.4** | `115a5452433bf3a7e0f4b3e6a5c10a5d29e919bde4033c548d7075345c08f1c9` |
| `docs/adr/ADR-M2-059.md` | **0.2.1** | `d521ca0c3dfb0f0763a2bc794aa84ac371d1cf7b268e3bfbe775518f0c816268` |
| `docs/adr/ADR-M2-065.md` | **0.2.1** | `2d6de66e62d45c449ae71cb745290ad66b786210ee1ca891d95a2fb80a243b6e` |
| `docs/ADR_M2_052_066.md`（#16；文件未改，仅校正 Manifest 记录） | 1.0.0 | `3a987978c7143aaa5175e5b3e22d19c0e69f7fa4dbfeb222b0167e7aaa283b01` |

> Manifest 1.2.1 是 R8 的正式 errata overlay；1.2.2 增加 A1 0.4.1 的状态措辞澄清；1.2.3 增加 ISOLATION 1.0.2/A1 0.4.2 的成功路径锁释放澄清；1.2.4 同步 A1 0.4.3 的 ISOLATION 交叉引用；1.2.5 完成 D1–D3 元数据/状态同步。均**不重写 M2.1 正式冻结基线**；基线仍为 `M2.1-DFB-2026-12-13-1`。18 份冻结集合的成员/数量不变。

> `A1_G2_R8_FORMAL_CHANGE_RECORD.md` 记录 R8 落地时的 A1 0.4.0 / ISOLATION 1.0.1；0.4.1、0.4.2、0.4.3、0.4.4 与 ISOLATION 1.0.2 是随后独立审查要求的状态/释放时点/交叉引用/D1–D3 澄清，未新增正式变更记录（本轮授权范围不含新增记录）。Manifest 1.2.5 记录 1.0.2 / 0.4.4 / ADR 0.2.1 的实际 hash。

> **基线引用说明**：A1 0.4.4 §1.5 按 D1 固定记录 Manifest **1.2.4** 的 hash `38f0211b…`；Manifest 1.2.5 是记录 A1 0.4.4/ADR 0.2.1 的后续 overlay，不要求 A1 反向引用 1.2.5。两者是“基线引用 + 后续 overlay”关系。


---

## 6. A1 R4 正式变更记录（Manifest 1.2.7）

| 字段 | 值 |
| --- | --- |
| Change ID | M2.1-CHG-20261215-01-A1R4 |
| 日期 | 2026-12-15（Asia/Shanghai） |
| Manifest | 1.2.5 → **1.2.7** |
| A1 计划 | `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` v0.4.5 |
| L0 | `docs/A1_R4_ACCEPTANCE_RECORD.md` / `8b187a39c3bc30407038f14f9f7f738e696ef39b86c6aa520332552e6a07c819` |
| L1 | `docs/A1_R4_CHANGE_RECORD_CORE.md` / `31b7c0df49c6dcc70521632340baadfd27bacc5106b50b60fa1bc921f583536c` |
| L2 | `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` / `319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500` |
| 写入前 Manifest SHA-256 | `b62c6c1ce7ff720e969e572244b633c1f45ddf7d622be8a00ac49bd8abe3fc4a` |

**本次正式修改**：

| 文件 | 版本 | SHA-256 |
| --- | --- | --- |
| `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` | **0.4.5** | `319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500` |

- 本次只更新 A1 实施计划 0.4.4 → 0.4.5。
- 18 份冻结设计文档、冻结记录及 M2.1 冻结基线均未改变；18/18 hash 保持匹配。
- ADR-064 的 Change ID `M2.1-CHG-20261214-01-ADR064` 与 Manifest 1.2.6
  仍为已批准但未落地；本变更不撤销、不改配它们，也未执行 ADR-064 landing。
- 按 Human 决定，A1 Manifest 1.2.7 可先于 ADR-064 的 1.2.6 落地。
- 本 Manifest 不引用 L4 Receipt hash，也不嵌入自身 hash；最终 manifest
  SHA-256 仅由 L4 Landing Receipt 记录。

## 7. A1.2 pre-admission normative alignment candidate (Manifest 1.2.8-review-candidate)

> **REVIEW CANDIDATE — NOT LANDED — NOT EFFECTIVE**

| 字段 | 值 |
| --- | --- |
| Proposed Change ID | `A1.2-PREADMISSION-NORMATIVE-ALIGNMENT-01` |
| Record candidate | `docs/reviews/A1_2_NORMATIVE_ALIGNMENT_FORMAL_CHANGE_RECORD_CANDIDATE_20261216.md` / `e6541121cdd61c4598a001b39c19d4d435b3b361f32fb777bad1e2880430782b` |
| 日期 | 2026-12-16（Asia/Shanghai） |
| 基线 | Manifest 1.2.7 / `521eb175c489577940a1e228c12e9ca54c1cd259a5b451bf04e8403ae4c17590` |
| 状态 | review candidate; accepted design decisions do not authorize landing |

Accepted design decisions of 2026-12-16: ADR-M2-065 v0.3.0 content and `ISO-1.0.2-DOCTOR-LOCK-ERRATA-01`. They are design decisions only, not authorization to modify or land official baseline files. No separately written acceptance record was found in the inspected repository; the review request's direct Human statement is the source for this candidate.

| File | 1.2.7 baseline | Proposed candidate | Candidate SHA-256 |
| --- | --- | --- | --- |
| `docs/ISOLATION_AND_LOCK_SPEC.md` | 1.0.2 / `8fa2f36d…850da` | 1.0.3-review-candidate | `93e48e16fd8af45bac5eef78fa7db200e946fb021cf12b992cb5bc640f565022` |
| `docs/STARTUP_GATE_SPEC.md` | 1.0.0 / `46f139b4…1958` | 1.0.1-review-candidate | `fa78cacd6782ffa2157479ccacee037d6a6c3b650238a4176ead4f7f16cef662` |

- Only rows #10 and #12 change. The other 16 frozen entries keep their 1.2.7 version and hash; 18-member membership is unchanged. This Manifest candidate does not include itself in the 18-file table.
- `A1_IMPLEMENTATION_PLAN_DRAFT.md` v0.4.5 is not one of the 18 frozen entries. Its aligned candidate is an erratum overlay: `docs/reviews/A1_PLAN_0_4_5_DOCTOR_LOCK_ALIGNMENT_CANDIDATE_20261216.md` (`6256cb5bf066dbb55dbdb1be160fa41c03a34104f1c54a3274bc6912d2a91ad0`), diff `6f267f011cb0de8bb43ecf0843644294ddabafd34d5ff064532ab5e51802a929`. Proposed successor version is 0.4.6-review-candidate; the full reissued Plan is not generated.
- This candidate changes no baseline ID, no Governance decision, no A1 stage/Gate, and no other accepted policy. The substantial doctor wording and the full change boundary are in the formal change record candidate above.
- **Not effective**: no official file, manifest hash, acceptance record, or change record is changed by this review package. Any future landing requires independent review and explicit Human landing authorization under the existing change-control process, followed by writes and hash verification.
