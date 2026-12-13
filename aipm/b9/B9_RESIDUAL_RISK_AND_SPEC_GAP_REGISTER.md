# B9 Residual Risk and SPEC GAP Register

| 字段 | 值 |
| --- | --- |
| 性质 | **PREP ONLY — risk register** |
| 日期 | 2026-12-13 |
| 版本 | R4 |
| ADR-064 | Human ACCEPT WITH CONDITIONS |
| 结论 | 残余/缺口保留；不得改 PASS |

---

## 1. 登记表

| ID | 项 | 状态 | 影响 | 追踪 | 不得宣称 |
| --- | --- | --- | --- | --- | --- |
| R-01 | D04 TOCTOU（stdlib） | **ACCEPTED RESIDUAL** | 连接 FD/inode 未绑定；不可消除竞态 | ADR-064 accepted；A1.1 验证 | 完全消除 TOCTOU |
| R-02 | D19 文件身份 | **ACCEPTED RESIDUAL** | 路径+fstat 后验；不证明实际连接 FD | ADR-064 accepted；A1.1 | 已识别实际连接身份 |
| R-03 | D13 主 DB 0600 | **PARTIAL/IMPLEMENTED PLANNED** | 初始化预创建可做；Sidecar 受 SQLite 影响 | A1.1 | Sidecar 严格 0600 已保证 |
| R-04 | D15 Sidecar | **ACCEPTED RESIDUAL** | SQLite 创建瞬间权限不可完全控制 | A1.1/A1.2 | 创建前已保证 |
| R-05 | D14 ACL | **HUMAN APPROVED / IMPLEMENTATION PENDING** | Python stdlib 无完整 ACL；需 libSystem/受控适配；真实 macOS 未测 | A1.1/A1.2 | ACL 已验证 |
| R-06 | D16 / ADR-065 doctor | **EXTERNAL DEPENDENCY / BLOCKED** | ADR-065 未接受；ISOLATION 1.0.2 仍“doctor 不取锁” | 065 独立；ISO errata | 冲突已消除 |
| R-07 | D17 runtime WAL/sync/isolation | **DEFERRED SPEC GAP** | 具体参数/顺序无完整权威规范 | 单独 runtime spec | 完整参数契约已闭合 |
| R-08 | H-1 / H-7 | **OPEN** | 句柄规则未批准 | A1.2 | 已批准 |
| R-09 | H-2..H-6 | **OPEN / UNVERIFIED** | 未真实 macOS 取证 | A1.2 | 已验证 |
| R-10 | B1/B2/B3/B9 | **OPEN（治理）** | 恢复/版本治理未决 | A1.3/A1.7 | 已决策 |
| R-11 | B4/B5/B6 | **OPEN（文档）** | side-file/证据/部署 | A1.2/A1.3 | 已关闭 |
| R-12 | ADR 索引 #16 | **FROZEN / STALE STATUS** | ADR-064 标 Candidate；更新会改 18 hash | Human | 已更新 |
| R-13 | ADR-064 正式文件 | **NOT LANDED** | 正式文件仍 Candidate；只有 Human decision | B9 | 已正式接受 |
| R-14 | B9 规则/ID/版本 | **NOT APPROVED** | 无正式 Change ID/版本 | Human | 已分配 |
| R-15 | A1.1 | **NOT AUTHORIZED** | 不得产品实施 | Human | 已授权 |
| R-16 | A1.0 Gate | **NOT PASSED** | 已知失败基线；非 PASS | A1.0a | Gate PASS |
| R-17 | Hash 循环/部分落地 | **CONTROLLED (R1/R2)** | 五层单向模型；Manifest 不引用 Receipt；状态机 | B9 | 已消除循环 |
| R-18 | 多文件原子性 | **NOT ATOMIC** | 文件系统无法原子多文件；journal/backup | B9 | 原子事务 |
| R-19 | 外部写者/flock 竞态 | **IRREDUCIBLE RESIDUAL** | flock 协作式；hash 与 os.replace 间竞态；可能覆盖/丢失外部修改 | B9 | flock/hash 完全防止 |
| R-20 | D17 参数相关实现 | **DEFERRED/BLOCKED** | 参数值/顺序未定；A1.1 只能做参数无关部分 | A1.1/A1.2 | 完整 runtime contract |
| R-21 | staging 误判为正式落地 | **CONTROLLED (R3/R4)** | L0/L1 staging 未写正式路径；LANDED 需五份正式文件 | B9 | staging 等于 LANDED |
| R-22 | 实际正式文件引用未验证 | **DEFERRED / PREP ONLY** | L0–L4 正式文件 ABSENT；当前仅验证候选引用契约 | 正式落地 | 已对实际文件验证 |

---

## 2. 不得改写

- UNKNOWN 不改为 PASS；
- DEFERRED 不改为 accepted；
- 残余风险不删除；
- D16 不宣称冲突已消除；
- D17 不补参数值；
- ADR-064 正式文件未落地前不写 Accepted。

---

## 3. 结论

- 残余/缺口登记完整。
- 这些不阻断 ADR-064 接受记录准备；部分阻断 A1.1/A1.2。
- B9 正式落地前必须 Human 决策/授权。
