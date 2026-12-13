# ADR_B2_PES_V3_DRAFT — Review Notes（Round 10）

**Status**: DRAFT REVIEW NOTES  
**ADR State**: DRAFT  
**Technical Review**: PENDING_CHATGPT_ROUND_10_REVIEW  
**Self Review**: SELF_REVIEW_PASS + BLOCKED_BY_HUMAN_DECISION + PENDING_EXTERNAL_VALIDATION  
**Decision State**: NOT ACCEPTED  
**Implementation Authorization**: NOT GRANTED  
**Related Gates**: B-1 BLOCKING / B-2 BLOCKING / C2-F NOT APPROVED  
**PoC-1B**: NOT AUTHORIZED  
**Date**: 2026-12-13  
**Revision**: FINAL-TECH-REVIEW-10

---

## 1. Round 9 问题逐项追踪

| # | Round 9 问题 | 严重度 | 修订位置 | 修订方法 | 证据 | 状态 |
|---|---|---|---|---|---|---|
| 1 | Registry/Result 双向单列 FK 允许交叉引用 | P0-1 | §38.8、§38.4、§21、§38.2 | 复合外键 DDL：两侧复合 FK 均绑定 `(logical_op_key, result_ref)` 对；`registry.operation_result_ref` UNIQUE；`result.logical_op_key` UNIQUE | 10 项反例矩阵（§38.8） | RESOLVED |
| 2 | §39/§43/§50 字段定义差异 | P0-2 | §39.1、§43.6/§43.9/§43.10/§43.11、§50、§51 | 建立 §51 Canonical Field Registry 唯一权威；issuer_key_id→仅签名；known_epoch/last_terminal_seq→仅签名；signer_key_id/target_key_id 分离 | 自动核验脚本：11 操作解析、差异 0 | RESOLVED |
| 3 | §38.4/§38.7/§38.8/§21 nullable/NOT NULL/插入顺序不一致 | P1-1 | §38.2、§38.4、§38.8、§21 | 统一 NOT NULL；统一“事务内任意插入顺序，COMMIT 校验”；§38.4 可空注释删除 | 章节对照表（本节 §3） | RESOLVED |
| 4 | §46.4/§46.5 权限失败与错误码冲突 | P1-2 | §46.4、§46.5 | execute/query 失败→`NOT_AUTHORIZED`；read-result 失败→`READ_RESULT_DENIED`；存在性与无权合并同码 | 权限矩阵（本节 §5） | RESOLVED |

---

## 2. P0-1 复合关联约束（§38.8 摘要）

- registry：PK `logical_op_key`；UNIQUE `operation_result_ref`；UNIQUE `(logical_op_key, operation_result_ref)`；
- result：PK `result_ref`；UNIQUE `logical_op_key`；UNIQUE `(logical_op_key, result_ref)`；
- 双向复合 FK `(logical_op_key, result_ref)` ↔ `(logical_op_key, operation_result_ref)`，均 NOT NULL + DEFERRABLE INITIALLY DEFERRED，`PRAGMA foreign_keys=ON`；
- 交叉引用反例（A 引 R2、R2 属 B）→ registry 侧复合 FK 父键 `(A,R2)` 不存在 → COMMIT 失败；
- 10 项反例矩阵见 ADR §38.8；其中 #1–#7、#10 为 SQLite 原生 FK/UNIQUE 保证（DEFERRABLE 行为待 B-1 实测）；#8/#9 顺序合法。

## 3. P1-1 章节一致性对照

| 章节 | operation_result_ref NULL | FK 方向 | 插入顺序 |
|---|---|---|---|
| §38.4 | NOT NULL（已删“可空”） | 复合 FK（§38.8） | 同事务 |
| §38.8 | NOT NULL | 双向复合 FK DEFERRABLE | 任意顺序，COMMIT 校验 |
| §38.2 | 同事务 | 同 | “先 result 后 registry”为应用约定，非 DB 强制 |
| §38.7 | 不可 UPDATE/DELETE/REPLACE | — | — |
| §21 | NOT NULL + UNIQUE | 双向复合 FK | COMMIT 校验 |

结论：五处一致。

## 4. P0-2 字段权威与自动核验

- 权威清单：ADR §51（20 类字段 × 语义 × 签名/intent/hash × 类别）；
- 自动核验（文档级提取比对，非运行时 SQL）：脚本按“### 43.N”分节提取“签名+intent / 仅签名”单元格，含继承规则（producer_void←submit、recovery_void←recovery_complete），检查不变量：
  - restore_epoch ∈ intent（全部适用操作）、∉ 仅签名；
  - producer_epoch / expected_last_seq / nonce / key_id / signer_key_id / issuer_key_id ∉ intent；
  - revoke_key.target_key_id、rotate_key.target_old/new_key_id ∈ intent；
  - grant_issue.issuer_key_id、lease.known_epoch/last_terminal_seq ∈ 仅签名。
- 执行结果：11 操作解析成功，**differences = 0，一致性 Gate PASS**；
- 人为制造差异（§39 多字段、§43 少字段、§50 错列 Intent、signer/target 互换）均可被上述不变量发现；
- 修复：§39.1 移除 grant_issue 的 issuer_key_id、lease 的 known_epoch/last_terminal_seq；rotate/revoke 拆 signer_key_id/target_*；§50.1/§50.2 同步。

## 5. P1-2 权限矩阵与错误码

| 状态 | execute | query | read-result | 对外码 | 审计 |
|---|---|---|---|---|---|
| key/Grant/Producer 权限失效 | 否 | 否 | — | `NOT_AUTHORIZED` | 完整内部判定 |
| 无权获知存在性 / 对象不存在 | — | 否 | — | `NOT_AUTHORIZED`（同码，防存在性侧信道） | 完整内部判定 |
| 有权查询，无权读结果 | 是 | 是 | 否 | `READ_RESULT_DENIED`（无 payload/摘要） | 完整内部判定 |
| 有权 + 类型冲突 | 是 | 是 | — | `LOGICAL_OP_TYPE_CONFLICT` | 完整内部判定 |
| 有权 + intent 冲突 | 是 | 是 | — | `LOGICAL_OP_INTEGRITY_CONFLICT` | 完整内部判定 |
| 有权 + 已提交 | 是 | 是 | 是 | 原始结果 | 完整内部判定 |
| 有权 + CAS/版本冲突 | 是 | — | — | `STATE_CHANGED` | 完整内部判定 |

§46.4/§46.5 已按此统一；错误码全文扫描（NOT_AUTHORIZED / READ_RESULT_DENIED / execute / query / read-result / existence）无其他冲突。

## 6. 保证层级（SQLite）

- **SQLite 原生**：PK/UNIQUE/CHECK/FK（含复合 FK，DEFERRABLE 行为待 B-1）；
- **应用层协议**：事务调用顺序、权限流程、受控写入入口、连接初始化（foreign_keys=ON）；
- **B-1 待验证**：DEFERRABLE 与复合父键实测、触发器/REPLACE/recursive_triggers/authorizer、WAL/多进程/文件权限、F1/F3 fencing。
- 本轮未执行任何运行时验证；文档级反例通过 ≠ 数据库测试通过。

## 7. 三轮红队（Round 10）

- R1 密码学/身份：issuer_key_id、lease 声明、revoke_key 语义混淆 → §51 权威清单 + 自动核验 0 差异；
- R2 数据库/并发：交叉引用反例（A↔R2/B↔R1）→ 复合 FK 方案 + 10 项矩阵；
- R3 权限/披露：§46.4/§46.5 错误码冲突与存在性侧信道 → 权限矩阵 + 同码合并。

## 8. 新发现问题及处理

1. §43.2/§43.5 继承行导致简单解析误报 → 核验脚本加入继承规则后 0 差异（已记录在核验逻辑内）；
2. §43.11 原 key_id 双重语义 → 拆 signer_key_id/target_key_id；
3. §39.1 lease 与 §43.9 冲突 → 以 §51 为准修正 §39.1。
均已在两文件内闭环。

## 9. 未决问题与阻塞

Human Decision：普通 Producer VOID burn、VOID 独立权限、Recovery Authority、restore_epoch 外部锚、T1/T2/T3 时间基准。
外部验证（B-1）：SQLite DEFERRABLE 复合 FK/触发器/REPLACE/authorizer/WAL/多进程/文件权限、F1/F3 fencing；C2-F NOT APPROVED。
残余风险：完全克隆、一致回滚、跨 Registry 双写、目标 D 攻击者、审计存储可用性、CEB-1 迁移、operation_result 权限策略。

## 10. 授权遵循与 SELF_REVIEW 结论

- 只修改两份授权文件；未执行 PoC/运行时写/迁移/恢复/Git；未修改其他文件。
- SELF_REVIEW_PASS（授权范围内可自主问题已闭环）+ BLOCKED_BY_HUMAN_DECISION + PENDING_EXTERNAL_VALIDATION。
- SELF_REVIEW_PASS 不代表 ADR 接受、实现或 PoC 授权。

## 11. 最终状态

- **ADR State**: DRAFT；
- **Technical Review**: PENDING_CHATGPT_ROUND_10_REVIEW；
- **ADR Acceptance**: NOT ACCEPTED；
- **Implementation Authorization**: NOT GRANTED；
- **B-1**: BLOCKING；
- **B-2**: BLOCKING；
- **C2-F**: NOT APPROVED；
- **PoC-1B**: NOT AUTHORIZED。

**结束。**
