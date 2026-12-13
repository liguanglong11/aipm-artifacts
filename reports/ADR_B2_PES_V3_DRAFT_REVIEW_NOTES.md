# ADR_B2_PES_V3_DRAFT — Review Notes（Round 11）

**Status**: DRAFT REVIEW NOTES  
**ADR State**: DRAFT  
**Technical Review**: PENDING_CHATGPT_ROUND_11_REVIEW  
**Self Review**: SELF_REVIEW_PASS + BLOCKED_BY_HUMAN_DECISION + PENDING_EXTERNAL_VALIDATION  
**Decision State**: NOT ACCEPTED  
**Implementation Authorization**: NOT GRANTED  
**Related Gates**: B-1 BLOCKING / B-2 BLOCKING / C2-F NOT APPROVED  
**PoC-1B**: NOT AUTHORIZED  
**Date**: 2026-12-13  
**Revision**: FINAL-TECH-REVIEW-11

---

## 1. Round 10 问题逐项追踪

| # | Round 10 问题 | 严重度 | 修订位置 | 修订方法 | 证据 | 状态 |
|---|---|---|---|---|---|---|
| 1 | SQLite 不支持 ALTER TABLE ADD CONSTRAINT | P0-1 | §38.8 | 重写为纯 CREATE TABLE 内联 FK；两表互相引用（SQLite 允许 FK 前向引用，写入时执行） | 反例 #14/#15 | RESOLVED（待 B-1 实测） |
| 2 | §50.2 lease 漏列 known_epoch/last_terminal_seq | P0-2 | §50.2 | 补入 lease 签名独有字段 | 自动核验 BASELINE 0 差异 | RESOLVED |
| 3 | operation_type/result_state 重复字段无一致性约束 | P1-1 | §38.8、§38.4、§44、§46.1 | 方案 B：单一权威（operation_type 仅 registry；result_state 仅 result），经 FK 联结读取 | 反例 #11/#12 | RESOLVED |
| 4 | logical_op_key 拼接编码未定义 | P1-1 | §38.8、§21、§38.4、§44 | 规范编码 `registry_id/producer_id/logical_operation_id`，分量字符集 `[A-Za-z0-9_-]`，`/` 分隔，确定性可逆无碰撞 | 反例 #13 | RESOLVED |
| 5 | 插入顺序表述不统一 | P1-2 | §38.2、§38.7、§38.8 | 统一：“事务内任意顺序均可；COMMIT 时双向 FK 必须完整；先 result 后 registry 仅为推荐实现约定” | 章节对照表 §3 | RESOLVED |
| 6 | 时序侧信道未说明 | P1-2 | §46.6、§25 | 明确统一结构≠统一时间；记录缓解候选为未授权实现决策；列为残余风险 | §46.6 | RESOLVED（残余风险保留） |

---

## 2. 权威层级（消除措辞歧义）

- §51 = 字段语义与归属的**唯一权威来源**；
- §43 = 由 §51 约束的逐操作消息 schema；
- §39 = 由 §51 派生的逻辑意图定义；
- §50 = 由 §51 派生的机器可核对一致性视图。
冲突时以 §51 为准并回改派生章节（§43/§50 标题已按此修正）。

## 3. 插入顺序章节对照

| 章节 | 表述 |
|---|---|
| §38.2 | 推荐顺序 result→registry→业务状态→ledger；DEFERRABLE 下先插 registry 亦可；均须同事务，COMMIT 双向完整为唯一数据库强制点 |
| §38.7 | 唯一合法写入路径 = 原子事务内 INSERT；禁止 UPDATE/DELETE/INSERT OR REPLACE |
| §38.8 | 同一事务内先插任一表均可；COMMIT 统一校验两向 FK |
| §21 | 复合 FK NOT NULL + DEFERRABLE；COMMIT 校验 |

四处一致。

## 4. 自动字段核验脚本（完整源代码 + 实际执行结果）

脚本逻辑（在本地以 `python3 - <<'PY'` heredoc 直接执行，未创建额外项目文件）：

1. 读取 ADR 文本；2. 解析 §43 各操作“签名+intent / 仅签名”单元格（含继承：producer←submit、recovery_void←recovery_complete）；3. 与内嵌的 §51 规范化逐操作集合比对；4. 检查硬不变量（restore_epoch∈intent；producer_epoch/expected_last_seq/nonce/key_id/signer_key_id/issuer_key_id∉intent；revoke.target_key_id、rotate.target_old/new_key_id∈intent；grant_issue.issuer_key_id、lease.known_epoch/last_terminal_seq∈仅签名）；5. 输出缺失/多余/错误归属/错误操作类型；6. differences=0 输出 PASS。

**实际执行输出（BASELINE）**：

```text
[BASELINE] operations=11 differences=0
RESULT baseline: PASS
```

**五种人为错误注入（全部检出）**：

```text
[E1 extra intent field (§39 多字段)] differences=1 → detected=True
[E2 missing restore_epoch (§43 少字段)] differences=3 → detected=True
[E3 lease 声明遗漏 (§50 少字段)] differences=2 → detected=True
[E4 signer/target 互换] differences=4 → detected=True
[E5 字段放错 operation_type] differences=1 → detected=True
INJECTION DETECTION: ALL-5-DETECTED
```

注：脚本以当前 ADR 文本为唯一输入，由本次会话实际执行；输出为实测结果，非人工填写。

## 5. SQL 反例矩阵（§38.8，文档级逻辑审查，未运行数据库）

15 项：#1–#10 关联完整性（原生 FK/UNIQUE，#8/#9 为 DEFERRED 顺序合法性，待 B-1 实测）；#11/#12 重复字段不一致 → 方案 B 后“不可发生”；#13 logical_op_key 编码碰撞 → 字符集约束 + PK；#14/#15 DDL 列/父键错误、语法支持 → SQLite 表解析（原生，待 B-1 实测确认）。本轮未执行任何数据库操作，不声称 DDL 已运行通过。

## 6. 权限披露与时序侧信道（§46.4–§46.6）

- 错误码（Round 10 已统一）：execute/query 失败→`NOT_AUTHORIZED`；read-result 失败→`READ_RESULT_DENIED`；存在性与无权合并同码；
- 时序边界（新增 §46.6）：统一响应结构≠统一响应时间；身份查找先于授权复核可能产生时间差；缓解选项（时间归一/路径归一/填充延迟）为实现决策，**本 ADR 未授权实现**；未缓解前为残余风险（§25）。

## 7. 保证层级（SQLite）

- **SQLite 原生**：PK/UNIQUE/CHECK/FK（含复合 FK、内联声明；DEFERRABLE 与互相引用表行为待 B-1）；
- **应用层协议**：事务调用顺序（推荐序）、权限流程、受控写入入口、`PRAGMA foreign_keys=ON` 连接初始化；
- **B-1 待验证**：DEFERRABLE 复合 FK 实测、触发器/REPLACE/recursive_triggers/authorizer、WAL/多进程/文件权限、F1/F3 fencing、DDL 实际执行。
- 文档级反例通过 ≠ 数据库测试通过。

## 8. 三轮红队（Round 11）

- R1 SQL DDL：ALTER TABLE ADD CONSTRAINT 不可执行 → 内联 FK 重写；互相引用表语义与父键要求核对；15 项反例；
- R2 字段一致性：lease 遗漏、权威层级歧义 → §50.2 修复 + §51 唯一权威 + 脚本 0 差异 + 5 注入检出；
- R3 权限/披露：时序侧信道未声明 → §46.6 边界声明 + 残余风险。

## 9. 新发现问题及处理

1. §46.1 第 6 步引用已删除的 registry.result_state → 改为经 result_ref 联结读取；
2. §44 模型含重复 operation_type → 删除并由 FK 联结读取；
3. §25 未含时序侧信道 → 已补充。

## 10. 未决问题与阻塞

Human Decision：普通 Producer VOID burn、VOID 独立权限、Recovery Authority、restore_epoch 外部锚、T1/T2/T3 时间基准。
外部验证（B-1）：SQLite 内联复合 FK/DEFERRABLE 实测、触发器/REPLACE/authorizer/WAL/多进程/文件权限、F1/F3 fencing、DDL 执行；C2-F NOT APPROVED。
残余风险：时序侧信道（未授权缓解实现）、完全克隆、一致回滚、跨 Registry 双写、目标 D、审计可用性、CEB-1 迁移、operation_result 权限策略。

## 11. 授权遵循与 SELF_REVIEW 结论

- 只修改两份授权文件；未执行 PoC/运行时写/迁移/恢复/Git；未创建其他项目文件（核验脚本经 stdin 执行）。
- SELF_REVIEW_PASS（授权范围内 P0/P1 已闭环）+ BLOCKED_BY_HUMAN_DECISION + PENDING_EXTERNAL_VALIDATION。

## 12. 最终状态

- **ADR State**: DRAFT；
- **Technical Review**: PENDING_CHATGPT_ROUND_11_REVIEW；
- **ADR Acceptance**: NOT ACCEPTED；
- **Implementation Authorization**: NOT GRANTED；
- **B-1**: BLOCKING；
- **B-2**: BLOCKING；
- **C2-F**: NOT APPROVED；
- **PoC-1B**: NOT AUTHORIZED。

**结束。**
