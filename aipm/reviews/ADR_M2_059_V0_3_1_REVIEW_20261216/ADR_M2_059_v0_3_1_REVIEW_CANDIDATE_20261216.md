# ADR-M2-059 — WAL 快照/恢复与 E-10

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**
>
> v0.3.1-review-candidate (proposed; not accepted) — incorporates the confirmed Human HD-02 requirement; the preservation mechanism remains OPEN.
> Based on v0.3.0; this is a reconstructed review candidate, not the original ADR.

> **Reconstructed Draft** · **Historical Original: MISSING** · **Decision Status: Candidate** · **Acceptance: NOT ACCEPTED**
>
> 依据 M2.1 冻结规范重建；**不是 A0.4.9 原文**。**E-10 未执行，BK-01..06 未执行。**

| # | 字段 | 值 |
| --- | --- | --- |
| 1 | ADR ID | `ADR-M2-059` |
| 2 | Title | WAL 快照/恢复与 E-10 |
| 3 | Document Type | **Reconstructed Draft** |
| 4 | Decision Status | **Candidate** |
| 5 | Historical Original | **MISSING** |
| — | Acceptance | **NOT ACCEPTED** |
| — | Reconstruction basis | `WAL_BACKUP_SPEC` 1.0.0；`ISOLATION_AND_LOCK_SPEC` 1.0.2；A1 v0.4.5 §6.2/§7.1 |
| — | Human decision input | 2026-12-16 HD-02: pre-restore original DB must be preserved and not permanently lost, including post-replacement validation failure/crash/interruption (requirement only; mechanism OPEN) |

## 6. Context

0002a 是破坏性重建；一旦失败或数据损坏，必须能回到迁移前状态。SQLite 处于 WAL 模式时，直接复制 DB 文件可能不一致；仅靠 `-wal` 存在性也无法保证快照完整。

## 7. Problem Statement

需要定义迁移前的备份、校验、独立恢复与验收标准，并明确哪些阶段可以恢复快照、哪些只能前向修复。

## 8. Decision

- **备份前置**：迁移进程在 legacy+db 双锁内，ISO-7/OP-4 之后、OP-5A MSP 之后、OP-5C Migration 之前，执行 **A1.3-PROD-BACKUP**；ISO-6 是该备份的完成/校验 Gate；源连接 `mode=ro`；目标 `<db>.snapshot.<ts>.tmp` 同目录；使用 SQLite Backup API；关闭目标后 `fsync(file)` + `fsync(dir)`。
- **快照校验**：以 `mode=ro` 打开 A1.3-PROD-BACKUP tmp，检查 `integrity_check`、`foreign_key_check`、head、表集合、行数、重建表逐行哈希、审计链；通过后 `os.replace(tmp, final)` + `fsync(dir)`，失败保留 tmp 诊断。
- **恢复前预检（HD-02）**：在任何破坏性替换之前，必须以 `mode=ro` 打开用于恢复的快照并完成 `integrity_check`、`foreign_key_check`、head、表集合、行数、重建表逐行哈希及审计链校验；预检失败不得执行任何破坏性替换，原库不变。
- **恢复**：停止协作进程（EX 锁；恢复的精确锁集合与获取顺序见 §15 OPEN），确认无活动连接；仅在无连接后处理 `-wal/-shm`；`os.replace(snapshot, db)` + `fsync(dir)`；校验完整性/外键/head/表集合/行数/哈希（失败边界见 §13/§15）；目标版本快照跑 Runtime Gate，0001 快照只报告回滚源版本。
- **HD-02 原库保全（binding Human requirement, 2026-12-16）**：the pre-restore original database **must be preserved and must not be permanently lost**, even if post-replacement validation fails or the restore process crashes or is interrupted. Post-replacement validation failure or interruption: **stop; do not start service; preserve all available recovery evidence; the original database must remain recoverable and must not be permanently lost**. The specific preservation, rollback, staging, and recovery mechanism is **OPEN** (§15). **`os.replace(snapshot, db)` alone is not sufficient** and must not be claimed to implement this requirement.
- **阶段边界**：S2–S4（未开放服务）可恢复快照；S5 之后（有新数据）**仅前向修复**；备份与迁移同一 EX 锁，A1.3-PROD-BACKUP 在 MSP 后、Migration 前。
- **E-10 十项**（E10-01…E10-10）作为验收；当前未执行。

## 9. Rationale

原始 ADR 的论证与备选方案 **NOT RECOVERABLE**。规范理由：

- `WAL_BACKUP_SPEC` §1：Backup API 的一致快照、fsync、校验步骤。
- §2：恢复顺序与 `-wal/-shm` 的安全条件。
- §3：S2–S4 可恢复、S5 后仅前向修复的边界。
- §4：E-10 十项验收。

## 10. Scope

- 迁移前备份、快照校验、恢复、E-10 验收、保留策略。
- 影响 A1.2（fixture BK-01..06）、A1.3（A1.3-PROD-BACKUP）与 A1.8（完整 E-10）。
- 不包含运行时业务备份/用户数据导出。

## 11. Consequences

- 0002a 前必须有可验证快照；备份失败禁止迁移。
- 恢复后必须重跑门禁；0001 快照恢复只能报告“已回滚到源版本”，不能启动服务。
- S5 后恢复快照会丢新数据，只允许前向修复。
- Migration 失败只回滚当前 revision；前序已提交 revision 保留；失败后仍持锁检查实际 `alembic_version`/head/表集合并记录；恢复方式 OPEN。
- A1.2 BK-01..06 是 fixture 能力认证，不代表 A1.3-PROD-BACKUP 已存在；A1.3 不得用 fixture 结果替代本次备份。

## 12. Security / Failure Considerations

- 不得删除活动连接使用的 `-wal/-shm`；只能在确认无连接后处理。
- 备份中断/磁盘满必须显式失败，不得降级为文件复制。
- 快照包含敏感业务数据；权限/保留/删除需运维控制（本 ADR 不定义具体权限）。
- **未执行**：E-10 与 BK-01..06 均无实测证据；不得声称备份恢复已通过。

## 13. Implementation Constraints

- A1.2 的 BK-01..06 是 fixture 能力认证，当前 **NOT EVALUATED / AUTHORIZATION REQUIRED**；A1.3 的本次正式备份必须使用 A1.3-PROD-BACKUP；完整 E-10 留在 A1.8。
- 备份/恢复工具必须使用同一 `ResolvedDatabase` 路径/锁对象（ADR-M2-064）。
- **恢复安全边界（HD-02，binding；Human 2026-12-16）**：在任何破坏性替换之前，必须按 §8 的 pre-replacement validation 完整校验用于恢复的快照；该预检失败不得执行任何破坏性替换，原库保持不变。Post-replacement validation failure or interruption: stop; do not start service; preserve all available recovery evidence; the pre-restore original database must remain recoverable and must not be permanently lost. The specific preservation, rollback, staging, and recovery mechanism is OPEN (§15) and is not selected here. The current `os.replace(snapshot, db)` sequence alone does not implement the guarantee and must not be claimed to do so.

## 14. Dependencies

- **ADR-M2-057**：显式事务。
- **ADR-M2-065**：双锁/停机。
- **ADR-M2-064**：路径/锁。
- A1 v0.4.5：A1.2 前接受；A1.3 使用 A1.3-PROD-BACKUP；A1.8 完整 E-10。

## 15. Open Questions

- **OPEN**：E-10 十项未执行；无通过/失败证据。
- **OPEN**：A1.2 BK-01..06 当前 NOT EVALUATED / AUTHORIZATION REQUIRED；A1.3-PROD-BACKUP 未执行（A1.3 BLOCKED）。
- **OPEN**：原始 ADR 的备选方案、决策人、批准时间。
- **OPEN — HD-02 mechanism（Human decision required）**：HD-02 **requirement** is confirmed; no specific preservation, rollback, staging, or recovery mechanism is selected. The exact mechanism decisions still required are:
  - **HD-02-M1** — which artifact(s) count as the preserved pre-restore original database (DB only, or DB plus WAL/SHM state and identity/metadata) and where they are kept;
  - **HD-02-M2** — how to create and durably verify that preserved state **before any destructive replacement**, and what fail-closed rule applies if creation/verification is impossible;
  - **HD-02-M3** — the crash/interruption state machine: detection markers, blocked service, responsibility and permitted recovery paths;
  - **HD-02-M4** — when/how rollback or recovery to the preserved original is permitted after a post-replacement failure, and which evidence/approval is required;
  - **HD-02-M5** — retention, access and cleanup of the preserved original;
  - **HD-02-M6** — the necessary companion update to `WAL_BACKUP_SPEC` §2 and its post-replacement ordering.
- **OPEN — HD-03（Human decision required）**：恢复期间的锁集合、获取顺序、持有节点与释放时机。已接受来源只定义一般 legacy→db 双锁协议；未给出恢复专用序列，不得自行新增锁。
- **OPEN — HD-04（Human decision required）**：恢复失败/中断的报告字段与证据格式；A1.2 evidence format 仍为 OPEN，§6.1 的字段表只适用于句柄 Gate 记录。

## 16. Source Traceability

| 来源 | 版本 | 章节 | 用途 |
| --- | --- | --- | --- |
| `docs/WAL_BACKUP_SPEC.md` | 1.0.0 | §1 备份 | Backup API/fsync/校验 |
| 同上 | 1.0.0 | §2 恢复 | 恢复顺序/-wal/-shm |
| 同上 | 1.0.0 | §3 边界 | S2–S4 vs S5 |
| 同上 | 1.0.0 | §4 E-10 | 十项验收（未执行） |
| `docs/ISOLATION_AND_LOCK_SPEC.md` | 1.0.2 | §1/§3/§5 | OP/ISO-6/证据边界 |
| `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` | 0.4.5 | §6.2/§7.1 | A1.3-PROD-BACKUP；BK fixture |

HD-02 is a direct Human decision input dated 2026-12-16; no separately issued source file exists in this review. It is not an accepted baseline change.

## 17. Acceptance Requirements

- 必须由治理方明确接受；**当前 Candidate，未接受**。
- 接受前不得进入 A1.2；接受不等于备份/恢复已实现或 E-10 已通过。
- 接受后仍需 A1-G1 独立实施审查与 A1 授权。

## 18. Revision History

| 版本 | 日期 | 说明 |
| --- | --- | --- |
| 0.3.1-review-candidate | 2026-12-16 | incorporated confirmed HD-02 requirement: pre-replacement validation, post-replacement failure/interruption boundary, original DB must remain recoverable and not permanently lost; mechanism decisions OPEN. Not accepted. |
| 0.3.0-review-candidate | 2026-12-16 | review candidate: sync A1 source refs to 0.4.5; mark restore-failure/rollback and restore-lock details OPEN; remove unsupported no-change guarantee. Not accepted. |
| 0.2.1 | 2026-12-13 | D1–D3：来源表同步 ISOLATION 1.0.2 / A1 0.4.3；仍 Candidate |
| 0.2.0 | 2026-12-13 | R8：A1.3-PROD-BACKUP、ISO-6、双锁/MSP/迁移顺序；BK-01..06 限定为 A1.2 fixture；仍 Candidate |
| 0.1.0 | 2026-12-13 | Reconstructed Draft；原始 ADR MISSING；E-10 未执行 |
