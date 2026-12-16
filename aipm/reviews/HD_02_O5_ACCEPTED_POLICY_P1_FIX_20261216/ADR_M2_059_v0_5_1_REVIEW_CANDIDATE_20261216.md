# ADR-M2-059 — WAL 快照/恢复与 E-10

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**
>
> v0.5.1-review-candidate (2026-12-16) P1 correction — integrates all six Human-accepted HD-02 decisions (M1–M6) plus Human-accepted HD-02-O5 N1–N6 (Option B) into normative clauses.
> Based on v0.5.0; this is a reconstructed review candidate, not the original ADR.
>
> **P1 correction (2026-12-16):** adds §8.2 O5-N3.1 B03A evidence boundary; no other substantive change.

> **Reconstructed Draft** · **Historical Original: MISSING** · **Decision Status: Candidate** · **Acceptance: NOT ACCEPTED**
>
> 依据 M2.1 冻结规范重建；**不是 A0.4.9 原文**。**E-10 未执行，BK-01..06 未执行。**
> HD-02-M1..M6 及 HD-02-O5-N1..N6 已由 Human 于 2026-12-16 接受；接受这些决策**不**等于接受本 ADR 或授权实施。

| # | 字段 | 值 |
| --- | --- | --- |
| 1 | ADR ID | `ADR-M2-059` |
| 2 | Title | WAL 快照/恢复与 E-10 |
| 3 | Document Type | **Reconstructed Draft** |
| 4 | Decision Status | **Candidate** |
| 5 | Historical Original | **MISSING** |
| — | Acceptance | **NOT ACCEPTED** |
| — | Reconstruction basis | `WAL_BACKUP_SPEC` 1.0.0；`ISOLATION_AND_LOCK_SPEC` 1.0.2；A1 v0.4.5 §6.2/§7.1 |
| — | HD-02 decision input | 2026-12-16: **HD-02-M1..M6 accepted by Human** (see `HD_02_V0_4_0_ACCEPTED_DECISIONS_RECORD_20261216.md`) |
| — | HD-02-O5 decision input | 2026-12-16: **HD-02-O5-N1..N6 accepted by Human — Option B adopted (design policy only)** (see `HD_02_O5_ACCEPTED_DECISIONS_RECORD_20261216.md`) |
| — | Companion candidate | `WAL_BACKUP_SPEC` 1.2.1-review-candidate — integrates HD-02 and accepted HD-02-O5 decisions (not effective until accepted) |

## 6. Context

0002a 是破坏性重建；一旦失败或数据损坏，必须能回到迁移前状态。SQLite 处于 WAL 模式时，直接复制 DB 文件可能不一致；仅靠 `-wal` 存在性也无法保证快照完整。

2026-12-16，Human 接受 HD-02-M1..M6，选择：保存完整 logical SQLite state（含 WAL 中已提交事务）的 validated logical snapshot，使用 SQLite Online Backup API；先创建并确认该 原库保全副本 durable，之后才允许原库 checkpoint；用 durable positive Bootstrap/restore state machine 决定是否可启动；无自动 rollback；原库保全副本设定 retention 与 Human authority 边界。Preservation scope, durability and state behavior are now normative in this candidate; HD-03/HD-04 and the named implementation dependencies remain OPEN.

2026-12-16，Human 也正式接受 HD-02-O5-N1..N6，采用 Option B（clean-shutdown baseline reseal），并以 HD-03 Exclusive Reseal Window 为前提。该政策整合于 §8.2；它是设计政策接受，不表示本 ADR 已被接受、不授权实施，也不关闭 HD-03/HD-04 或其他 OPEN 项。

## 7. Problem Statement

需要定义迁移前的备份、校验、独立恢复与验收标准，并明确哪些阶段可以恢复快照、哪些只能前向修复。

HD-02 adds the requirement that the **pre-restore original database** must not be permanently lost after a destructive restore, even when post-replacement validation fails or the restore process crashes/interrupts. The accepted M1–M6 decisions must appear as exact normative constraints, not remain as optional advice or "OPEN". HD-02-O5 adds the accepted clean-session rule: normal writes need an explicit non-clean active state, and a new clean baseline may be sealed only at a qualified clean shutdown under the HD-03 Exclusive Reseal Window.

## 8. Decision

### 8.1 HD-02 accepted decisions — binding clauses (Human accepted 2026-12-16)

These clauses integrate all six accepted decisions. The IDs **M1.1** … **M6.x** are the traceability anchors used by `HD_02_M1_M6_TRACEABILITY_MATRIX_20261216.md`. They are normative candidate clauses; they do not accept this ADR.

#### HD-02-M1 — Preservation scope

- **M1.1** HD-02 preservation is **complete logical-state preservation of the pre-restore original database**, represented by a validated SQLite logical-consistent snapshot.
- **M1.2** The preserved logical state **includes all committed transactions recoverable from the original database, including committed transactions present only in the WAL at snapshot time**. A snapshot that omits WAL-resident committed state is invalid for HD-02.
- **M1.3** A validated SQLite logical-consistent snapshot is sufficient as the preservation copy.
- **M1.4** Byte-for-byte original database identity and deleted-page forensic recovery are **not** HD-02 requirements and must not be imposed as conditions.

#### HD-02-M2 — Preservation and durability

- **M2.1** Use the **SQLite Online Backup API** for the pre-restore original preservation copy.
- **M2.2** Create a **separate new preservation file**. Never overwrite an existing preservation copy.
- **M2.3** Validate the preservation copy with: `integrity_check`, `foreign_key_check`, database head, table set, row counts, per-table hashes, and audit chain.
- **M2.4** Flush the completed preservation output and sync its parent directory.
- **M2.5** Prefer macOS `F_FULLFSYNC`. A durability requirement must not be silently downgraded if the stronger platform capability is unavailable; unavailability/failure is explicit and blocking unless an approved durability policy resolves it (HD-02-O3).
- **M2.6** The preservation copy must be **confirmed durable before the original database may be checkpointed**; checkpointing (and every destructive replacement) comes only afterwards.
- **M2.7** After the checkpoint, verify WAL/SHM and **quarantine residual sidecars** rather than blindly deleting them (exact mechanics: HD-02-O2).
- **M2.8** Any preservation, checkpoint or sidecar validation failure **blocks replacement**.
- **M2.9** Never overwrite the original preservation copy. Before any rollback, create and validate a **new safety copy**.

#### HD-02-M3 — Restore state machine and startup safety

- **M3.1** A durable positive **Bootstrap record** must exist before the first restore-capable startup.
- **M3.2** Persist the restore state before every destructive operation.
- **M3.3** Every phase must have an explicit success, failure and interruption classification.
- **M3.4** Missing, corrupt, partial, non-contiguous state, or a composite fingerprint mismatch, means **UNRESOLVED** and blocks service startup. A main-DB hash alone is never sufficient while sidecars may exist. Absence is never proof that a restore never started.
- **M3.5** Only a positively verified `CLEAN_NEVER_RESTORED` or `CLEAN_AFTER_RESTORE` state permits normal startup.
- **M3.6** A failed or interrupted restore must not start the service and must not overwrite the original preservation copy.
- **M3.7** The design covers process crash, power loss and reboot recovery.
- **M3.8** The state storage medium and implementation mechanism remain **OPEN** (HD-02-O1, HD-02-O4).

#### HD-02-M4 — Rollback and recovery authority

- **M4.1** **No automatic rollback** exists.
- **M4.2** Post-restore validation failure means: stop service, preserve evidence, and enter **UNRESOLVED**.
- **M4.3** Rollback requires separate, explicit **Human approval**. Prior restore authorization does not imply rollback authorization.
- **M4.4** Before rollback, create and validate a **new safety copy**.
- **M4.5** Never overwrite the original pre-restore preservation copy.
- **M4.6** If rollback safety cannot be established, rollback is prohibited and Human handling is required.

#### HD-02-M5 — Retention and cleanup

- **M5.1** Retain the original preservation copy at least until restore completion **and** Human confirmation.
- **M5.2** Never automatically delete the sole original preservation copy.
- **M5.3** No cleanup of related copies, sidecars or evidence while state is **UNRESOLVED**.
- **M5.4** Each copy/evidence item requires its own independent identity, creation time, source fingerprint, and linked restore record.
- **M5.5** Cleanup requires explicit Human authorization and prior verification that sufficient recoverable copies remain.
- **M5.6** No fixed retention duration or capacity limit is established at this time.

#### HD-02-M6 — WAL_BACKUP_SPEC alignment

- **M6.1** This ADR and the `WAL_BACKUP_SPEC` successor integrate M1–M5 into the restore, evidence, startup and retention rules.
- **M6.2** Terminology and references align with ADR-059, ISOLATION and the A1 Plan; no new lock type, lock order or stage authorization is invented.
- **M6.3** Undecided implementation details remain explicitly OPEN in §15 and the OPEN-item register.
- **M6.4** No normative decision is invented for an unresolved matter.

### 8.2 HD-02-O5 accepted decisions — Option B (Human accepted 2026-12-16)

These clauses integrate HD-02-O5-N1..N6, accepted by Human on 2026-12-16.
They are additional to M1–M6 and preserve M3's fail-closed startup rule. The
O5 acceptance is a design-policy decision only: it does not accept this ADR,
authorize implementation, or close HD-03/HD-04 or the remaining OPEN items.

- **O5-N1** Adopt **Option B — clean-shutdown baseline reseal** as the mechanism for advancing the clean baseline after ordinary writes.
- **O5-N2** Before opening a normal-service database connection, durably persist `NORMAL_SESSION_ACTIVE`. It is never a normal-startup state. While `NORMAL_SESSION_ACTIVE`, no clean-baseline match is claimed; ordinary writes and checkpoints do not themselves make a clean reseal.
- **O5-N3** Automatic baseline advancement is permitted only on a certified quiescent clean shutdown in a continuously held **HD-03 Exclusive Reseal Window**: all normal-service writers stopped, all SQLite connections closed, and no new connection can be opened by another process or code path; final actual main/WAL/SHM state observed; full composite fingerprint calculated; the next clean record published with `baseline_generation` +1 in the same clean class; and that record durably verified. The window must be held continuously from before final state observation through fingerprint calculation, record publication and durability verification, and released only after successful verification. If HD-03 cannot guarantee this property, automatic reseal is unavailable: the state remains `NORMAL_SESSION_ACTIVE`/`UNRESOLVED`, startup stays blocked, and no new generation is published. Closing connections alone is not proof of the window.
- **O5-N3.1 — B03A evidence boundary (P1 clarification).** A successfully denied open attempt may support the B03A conclusion only where an independently verifiable, retained and traceable record proves: (i) the open attempt actually occurred and was denied by the HD-03 exclusion; (ii) the HD-03 exclusion continuously covered the relevant operation window from before final state observation through fingerprint calculation, state-record publication and durability verification; and (iii) the attempt produced no change to DB, WAL or SHM. The detailed evidence mechanism is not defined here; its mechanics remain OPEN (HD-03 proof/capability evidence; HD-04 evidence/report schema). If HD-03 or HD-04 is not implemented or verified, or the required evidence capability is not established, denial/no-effect is not proven and B03A may not be used. B03A is not an independent exception to the HD-03 Exclusive Reseal Window and does not authorize normal startup.
- **O5-N4** On abnormal exit, power loss, a failed or ambiguous shutdown, a missing/corrupt/non-contiguous state record, or a fingerprint mismatch, the startup classification is **UNRESOLVED**, startup is blocked, and no automatic recovery, automatic reseal or automatic rollback is permitted. Returning to service requires a separate explicit Human decision.
- **O5-N5** `baseline_generation` is the positive ordinal of a successfully sealed clean baseline within an immutable `database_lineage_id`: Bootstrap creation of the initial clean baseline is generation **1**; each successful clean-shutdown reseal and each successful restore clean completion increments it **exactly once**; it is strictly monotonic and contiguous and is never reset, reused or decremented within the lineage. It is not content-integrity proof and does not replace the full composite-fingerprint match. `bootstrap_id`, `restore_lineage_id` and `state_record_sequence` are separate identities/continuity fields; duplicate, stale, missing, corrupt or discontinuous generation records are UNRESOLVED. Publication requires the verified fingerprint and durable record.
- **O5-N6** Any alternative mechanism requires its own explicit Human approval. A generation or epoch number is never a substitute for the composite-fingerprint match absent a new Human-approved definition.

HD-03 remains the owner of the lock-set, acquisition-order, ownership, lifecycle, timeout and legacy-CLI compatibility decisions for the Exclusive Reseal Window (and of restore locks). Those questions are not decided by this section.

### 8.3 Migration and restore rules retained from v0.3.1

- **迁移备份前置**：迁移进程在 legacy+db 双锁内，ISO-7/OP-4 之后、OP-5A MSP 之后、OP-5C Migration 之前，执行 **A1.3-PROD-BACKUP**；ISO-6 是该备份的完成/校验 Gate；源连接 `mode=ro`；目标 `<db>.snapshot.<ts>.tmp` 同目录；使用 SQLite Backup API；关闭目标后按 WAL_BACKUP_SPEC §1 同步。**§1 的迁移前备份不是 HD-02 原库保全副本的替代品**；每次 restore 之前仍须按 §8.1 创建当前原库的 preservation copy。
- **快照校验**：以 `mode=ro` 打开 A1.3-PROD-BACKUP tmp，检查 `integrity_check`、`foreign_key_check`、head、表集合、行数、重建表逐行哈希、审计链；通过后 `os.replace(tmp, final)` + `fsync(dir)`，失败保留 tmp 诊断。
- **恢复前预检（HD-02）**：在任何破坏性替换之前，必须以 `mode=ro` 打开用于恢复的快照并完成 `integrity_check`、`foreign_key_check`、head、表集合、行数、重建表逐行哈希及审计链校验；预检失败不得执行任何破坏性替换，原库不变。
- **恢复过程**：按 §8.1 的 M1–M5 和 `WAL_BACKUP_SPEC` 1.2.1-review-candidate §2 执行：先 durable preservation copy，再 checkpoint/verify/quarantine，之后才可 replacement；post-replacement validation 失败进入 UNRESOLVED。旧 v1.0.0 §2 的直接 `os.replace` 流程已被本候选 supersede。
- **阶段边界**：S2–S4（未开放服务）可恢复快照；S5 之后（有新数据）**仅前向修复**；备份与迁移同一 EX 锁，A1.3-PROD-BACKUP 在 MSP 后、Migration 前。
- **验收**：E-10 十项及 `WAL_BACKUP_SPEC` 1.2.1 新增 HD-02/O5 acceptance points，当前均未执行。

## 9. Rationale

原始 ADR 的论证与备选方案 **NOT RECOVERABLE**。规范理由：

- 2026-12-16 Human accepted HD-02-M1..M6（见 accepted decision record）：保留完整 logical state 的正确解析，以及 durability/state/authority/retention 的绑定约束。
- 2026-12-16 Human accepted HD-02-O5-N1..N6, adopting Option B clean-shutdown baseline reseal with the HD-03 Exclusive Reseal Window precondition. O5-N5 defines `baseline_generation` strictly within an immutable database lineage.
- `HD_02_R2_CORRECTION_SUMMARY_20261216.md` and `HD_02_TECHNICAL_DECISION_REPORT_20261216.md`：SQLite Backup API、WAL 持久态、checkpoint/sidecar 顺序和 bootstrap 缺失歧义的已验证来源与工程结论。
- `WAL_BACKUP_SPEC` 1.2.1-review-candidate §1–§4：migration backup, HD-02 preservation/restore sequence, retention, and acceptance.
- §3: S2–S4 可恢复，S5 后仅前向修复的边界不变。

## 10. Scope

- 迁移前备份、快照校验、恢复、HD-02 original preservation, state machine, retention, E-10 / HD-02 acceptance.
- Accepted HD-02-O5 clean-session policy: `NORMAL_SESSION_ACTIVE`, HD-03-conditioned clean-shutdown reseal, and `baseline_generation`.
- 影响 A1.2（fixture BK-01..06）、A1.3（A1.3-PROD-BACKUP）与 A1.8（完整 E-10）。
- 不包含运行时业务备份/用户数据导出；也不要求 byte-for-byte identity or deleted-page forensics.

## 11. Consequences

- 0002a 前必须有可验证快照；备份失败禁止迁移。
- Restore preceding failure: preserve/control per M1–M5; no automatic rollback; failed/interrupted restore leaves service blocked in UNRESOLVED.
- 恢复后必须重跑门禁；0001 快照恢复只能报告“已回滚到源版本”，不能启动服务。
- S5 后恢复快照会丢新数据，只允许前向修复。
- Migration 失败只回滚当前 revision；前序已提交 revision 保留；失败后仍持锁检查实际 `alembic_version`/head/表集合并记录；恢复 action must obey §8.1/M4 and HD-03; no automatic restore/rollback is implied.
- HD-02 original preservation copy remains protected; startup is blocked whenever state is UNRESOLVED.
- After normal startup from a clean state, `NORMAL_SESSION_ACTIVE` must be durable before a normal connection opens; ordinary writes/checkpoints do not create a clean baseline. A clean baseline may advance only at a qualified clean shutdown in the continuous HD-03 Exclusive Reseal Window. Until that capability is implemented and verified, automatic reseal is unavailable and the state remains blocked.
- A1.2 BK-01..06 是 fixture 能力认证，不代表 A1.3-PROD-BACKUP 已存在；A1.3 不得用 fixture 结果替代本次备份。

## 12. Security / Failure Considerations

- **M2.7 binding**: never delete an active-connection `-wal/-shm`; only confirm no connection, verify checkpoint state and quarantine residual sidecars.
- A preservation checkpoint or sidecar validation failure blocks replacement (M2.8).
- A post-replacement validation failure or interruption: stop service, preserve all available evidence, enter UNRESOLVED; original preservation copy remains (M3.6, M4.2).
- No automatic rollback; rollback requires separate explicit Human approval and a new validated safety copy (M4.3–M4.6).
- Do not cleanup copies, sidecars or evidence while UNRESOLVED; never auto delete the sole original preservation copy (M5.2, M5.3).
- Restore state/evidence contains sensitive database metadata and hashes; permissions and access follow ADR-064 D13/D14/D15 and the approved retention policy.
- **未执行**：E-10 and BK-01..06 have no executed evidence; do not claim backup/restore validated.
- No automatic normalization of missing state as clean: positive Bootstrap/terminal evidence and matching composite fingerprint are required (M3.1–M3.5).
- A clean-shutdown reseal requires the continuous HD-03 Exclusive Reseal Window. Absent, lost or unproven exclusion capability blocks reseal and generation publication; an attempted open successfully denied without effect does not itself publish a clean baseline.

## 13. Implementation Constraints

- A1.2 的 BK-01..06 是 fixture 能力认证，当前 **NOT EVALUATED / AUTHORIZATION REQUIRED**；A1.3 的本次正式备份必须使用 A1.3-PROD-BACKUP；完整 E-10 留在 A1.8.
- 备份/恢复工具必须使用同一 `ResolvedDatabase` 路径/锁对象（ADR-M2-064）。
- **HD-02 implementation boundary (binding candidate)**: no implementation may claim HD-02 compliance unless it implements M1.1–M6.4, HD-02-O5-N1..N6 and the companion WAL_BACKUP_SPEC 1.2.1 candidate. In particular: durable original preservation before checkpoint; old sidecar quarantine before install; positive bootstrap and terminal clean state; composite fingerprint; durable `NORMAL_SESSION_ACTIVE` before normal service opens; HD-03-conditioned clean-shutdown reseal; strict `baseline_generation`; no automatic rollback; retention/cleanup protections.
- **HD-03 OPEN**: restore lock set, acquisition order, lifecycle, ownership and release rules are not selected here. The HD-03 Exclusive Reseal Window required by O5-N3 has the same undecided lock-set, acquisition-order, ownership, lifecycle, timeout and legacy-CLI compatibility questions. The ADR only says a restore/reseal must follow the eventual HD-03 decision. No new lock type/order is introduced; doctor lock rule below still applies.
- **HD-03 capability gate**: until the HD-03 Exclusive Reseal Window is implemented and verified, automatic clean-shutdown reseal is unavailable; no new generation may be published and the state remains blocked. No failure of that capability may be bypassed.
- **HD-04 OPEN**: recovery reporting/evidence field format and state serialization remain OPEN; conceptual state names above do not define a report schema or an implementation record format.
- **Accepted doctor-lock boundary**: `doctor --env` (no DB access) takes no DB lock; any `doctor --db` that actually reads the database must acquire the applicable AIPM application-level DB lock before opening SQLite (read-only is not exempt); if it does not take the lock it must not access the database and its output is not authoritative for Gate, backup, migration or restore. This supersedes the contradictory old 1.0.2 blanket `doctor 不取锁` statement via the accepted 2026-12-16 doctor-lock errata, while the formal ISOLATION successor remains a separate candidate not landed here.
- **A1 Plan boundary**: no stage authorization changes. `A1.3-PROD-BACKUP` remains before Migration under OP-5B/ISO-6; S2–S4 restore allowance and S5 forward-only boundary are unchanged. A1.2 remains NOT AUTHORIZED.
- **Manifest** 1.2.7 remains effective and was not edited; these candidates must not be represented as effective spec until the applicable governance acceptance/landing path completes.

## 14. Dependencies

- **ADR-M2-057**：显式事务。
- **ADR-M2-065**：双锁/停机。
- **ADR-M2-064**：路径/锁。
- A1 v0.4.5：A1.2 前接受；A1.3 使用 A1.3-PROD-BACKUP；A1.8 完整 E-10。
- 2026-12-16 Human-accepted HD-02-M1..M6, HD-02-O5-N1..N6 (Option B) and accepted doctor-lock errata direction.
- `WAL_BACKUP_SPEC` 1.2.1-review-candidate as the companion normative candidate (not effective until accepted).

## 15. Open Questions

- **OPEN**：E-10 ten items and the new HD-02 acceptance points are unexecuted; no pass/fail evidence exists.
- **OPEN**：A1.2 BK-01..06 are NOT EVALUATED / AUTHORIZATION REQUIRED; A1.3-PROD-BACKUP unexecuted (A1.3 BLOCKED).
- **OPEN**：original ADR alternatives, decision-maker and approval time remain unrecoverable.
- **HD-03 OPEN**: restore lock set, acquisition order, hold points, ownership and release rules, including the **HD-03 Exclusive Reseal Window** capability required by O5-N3. Existing accepted sources only define general legacy→db dual-lock protocol; no restore/reseal-specific sequence is chosen here. Lock set, acquisition order, ownership, lifecycle, timeout and legacy-CLI compatibility remain OPEN.
- **HD-04 OPEN**: restore-failure reporting fields and evidence schema; A1.2 evidence format is still OPEN, and §6.1 handle-Gate fields are not a generic restore evidence schema.
- **HD-02-O1 OPEN — bootstrap storage and trust mechanism**: medium, protection/trust basis, and how a positive Bootstrap record is established before first restore-capable startup are not selected. Requirements that must hold of any choice are M3.1/M3.4/M3.5 and the WAL successor §2.
- **HD-02-O2 OPEN — exact sidecar quarantine and recovery mechanics**: the order and required proof are set, but exact path naming, relocation mechanics, identity metadata, and recovery procedure are not selected.
- **HD-02-O3 OPEN — platform durability capability and failure behavior**: exact supported platform capability detection, fallback prohibition, and failure classification for F_FULLFSYNC/unavailable directories are not selected; no silent downgrade is allowed.
- **HD-02-O4 OPEN — remaining implementation-specific questions**: state record format/serialization, generation/ordering algorithm, automatic read-only validation scope, and implementation file naming/IO mechanics. These do not close HD-03 or HD-04.
- **HD-02-O5 — ACCEPTED 2026-12-16 (no longer OPEN)**: Human accepted O5-N1..N6, adopting Option B clean-shutdown baseline reseal. It is integrated in §8.2. The automatic reseal path remains unavailable until HD-03 supplies the verified Exclusive Reseal Window; a fingerprint mismatch is UNRESOLVED and blocks startup; no implicit waiver or reset of `baseline_generation` is allowed.
- **OPEN (deliberately not fixed by M5)**: no fixed retention duration or capacity limit is established; Human authorization per cleanup still applies.
- Factual note: the acceptance of HD-02-M1..M6 and HD-02-O5-N1..N6 does not accept this ADR or its companion WAL candidate; both remain review candidates.

## 16. Source Traceability

| 来源 | 版本 | 章节 | 用途 |
| --- | --- | --- | --- |
| `docs/WAL_BACKUP_SPEC.md` | 1.0.0 | §1 备份 | Backup API/fsync/校验 |
| 同上 | 1.0.0 | §2 恢复 | 被 successor supersede 的旧顺序 |
| 同上 | 1.0.0 | §3 边界 | S2–S4 vs S5 |
| 同上 | 1.0.0 | §4 E-10 | 十项验收（未执行） |
| `docs/reviews/WAL_BACKUP_SPEC_1_1_0_REVIEW_CANDIDATE_20261216.md` | 1.1.0-review-candidate | §2/§4 | HD-02 M1–M6 完整程序与新增验收（predecessor） |
| `docs/reviews/WAL_BACKUP_SPEC_1_2_1_REVIEW_CANDIDATE_20261216.md` | 1.2.1-review-candidate | §2/§4 | Current companion candidate; includes P1 B03A evidence boundary |
| `docs/reviews/WAL_BACKUP_SPEC_1_2_0_REVIEW_CANDIDATE_20261216.md` | 1.2.0-review-candidate | §2/§4 | Predecessor row (pre-P1) |
| `docs/reviews/ISOLATION_AND_LOCK_SPEC_1_0_3_CANDIDATE_20261216.md` | 1.0.3-review-candidate | §2 | accepted doctor-lock errata text（未落地） |
| `docs/ISOLATION_AND_LOCK_SPEC.md` | 1.0.2 | §1/§3/§5 | OP/ISO-6/证据边界 |
| `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` | 0.4.5 | §6.2/§7.1 | A1.3-PROD-BACKUP；BK fixture |
| `docs/reviews/HD_02_V0_4_0_ACCEPTED_DECISIONS_RECORD_20261216.md` | 2026-12-16 | M1–M6 | Human acceptance transcription |
| `docs/reviews/HD_02_O5_ACCEPTED_DECISIONS_RECORD_20261216.md` | 2026-12-16 | O5-N1–N6 | O5 Human acceptance transcription (design policy only) |

HD-02 and HD-02-O5 are direct Human decision inputs dated 2026-12-16. Their acceptance is decision input, not a baseline Manifest change and not acceptance of this ADR.

## 17. Acceptance Requirements

- This ADR candidate must be explicitly accepted by governance; **currently Candidate, NOT ACCEPTED**.
- HD-02-M1..M6 and HD-02-O5-N1..N6 acceptance are binding decision inputs, but do not themselves accept this ADR or authorize implementation.
- 接受前不得进入 A1.2；接受不等于备份/恢复已实现或 E-10 已通过。
- 接受后仍需 A1-G1 独立实施审查与 A1 授权.
- The WAL_BACKUP_SPEC 1.2.1 successor must be accepted together with this ADR; neither candidate is effective alone.

## 18. Revision History

| 版本 | 日期 | 说明 |
| --- | --- | --- |
| 0.5.1-review-candidate (P1 correction) | 2026-12-16 | adds §8.2 O5-N3.1 B03A evidence boundary; this P1-only correction adds no other substantive change; not accepted. |
| 0.5.0-review-candidate | 2026-12-16 | integrates Human-accepted HD-02-O5 N1–N6 (Option B) into §8.2; companion WAL 1.2.0 candidate; preserves M1–M6. HD-03/HD-04 and implementation dependencies remain OPEN; O5 accepted as policy only. Not accepted. |
| 0.4.0-review-candidate | 2026-12-16 | integrates all six Human-accepted HD-02 M1–M6 decisions into normative clauses M1.1–M6.4; companion WAL 1.1.0 candidate; HD-03/HD-04 and implementation dependencies remain OPEN. Not accepted. |
| 0.3.1-review-candidate | 2026-12-16 | incorporated confirmed HD-02 requirement: pre-replacement validation, post-replacement failure/interruption boundary, original DB must remain recoverable and not permanently lost; mechanism decisions OPEN. Not accepted. |
| 0.3.0-review-candidate | 2026-12-16 | review candidate: sync A1 source refs to 0.4.5; mark restore-failure/rollback and restore-lock details OPEN; remove unsupported no-change guarantee. Not accepted. |
| 0.2.1 | 2026-12-13 | D1–D3：来源表同步 ISOLATION 1.0.2 / A1 0.4.3；仍 Candidate |
| 0.2.0 | 2026-12-13 | R8：A1.3-PROD-BACKUP、ISO-6、双锁/MSP/迁移顺序；BK-01..06 限定为 A1.2 fixture；仍 Candidate |
| 0.1.0 | 2026-12-13 | Reconstructed Draft；原始 ADR MISSING；E-10 未执行 |
