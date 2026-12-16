# AIPM M2.1 — WAL Backup & Restore Specification

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

| 字段 | 值 |
| --- | --- |
| 文档版本 | **1.1.0-review-candidate（HD-02 integration successor of 1.0.0）** |
| 状态 | Review candidate; **未接受、未落地、未生效**；E-10 与 HD-02 acceptance points 未执行、未验证 |
| 日期 | 2026-12-16（Asia/Shanghai） |
| 上游 | A0.4.10 §9、A0.4.11 §4、A0.4.12；ADR-M2-059 v0.4.0-review-candidate；2026-12-16 HD-02-M1..M6 accepted decisions |
| 权威 | 本文件是 **WAL 快照/恢复**唯一规范来源；此为候选 successor，1.0.0 remains effective until acceptance |
| 变更依据 | 2026-12-16 Human-accepted HD-02-M1..M6; `HD_02_TECHNICAL_DECISION_REPORT_20261216.md`; `HD_02_R2_CORRECTION_SUMMARY_20261216.md` |

> **当前状态**：本 successor 不是已接受规范。E-10 和新增 HD-02 acceptance points 均未执行；不得声称备份/恢复已通过。A1.2 仍 NOT READY / NOT AUTHORIZED。Official `WAL_BACKUP_SPEC` 1.0.0 remains effective until governance accepts this successor.

## 1. 备份（迁移前 / A1.3-PROD-BACKUP）

1. 迁移进程持 EX 双锁，确认无协作进程。
2. 源连接 `mode=ro`；目标为同目录的**新**路径 `<db>.snapshot.<ts>.tmp`。目标不得覆盖已有 final snapshot 或既有 preservation copy。
3. `src.backup(dst)`；关闭 dst。
4. Flush completed output and sync its parent directory. File-sync platform requirements are §2.4; no silent durability downgrade is allowed.
5. 以 `mode=ro` 打开 tmp 校验：`integrity_check`、`foreign_key_check`、database head、表集合、行数、重建表逐行哈希、审计链。
6. 通过后 `os.replace(tmp, final)` + `fsync(dir)`；失败保留 tmp 诊断。Final path必须是新路径，不得覆盖已有 snapshot.
7. **§1 的 migration backup 不是 §2.4 的 pre-restore original preservation copy，也不是任何 restore 的替代品。** 每次真正执行 restore，必须从当时的 current original 另建新的 preservation copy。

## 2. 恢复与 HD-02 原库保全

### 2.1 Terms and scope

- **restore snapshot** — the validated snapshot selected to replace the current database.
- **pre-restore original database** — the database state immediately before a destructive restore, including committed state recoverable through its WAL.
- **original preservation copy** — a separate new file created under §2.4 from the then-current pre-restore original, via SQLite Online Backup API. It is the HD-02 preservation anchor.
- **safety copy** — a new, validated copy created under §2.7 before any Human-authorized rollback. It is not a substitute for the original preservation copy.
- **Bootstrap record** — the durable, positive record required before the first restore-capable startup (§2.2).
- **restore state record** — the durable record of phase and classification (§2.9, §2.4).
- **composite fingerprint** — canonical main-DB SHA-256 **plus actual sidecar state**: `-wal` presence, size and digest when present; `-shm` presence/identity metadata. A main-DB hash alone is never sufficient while sidecars may exist. The exact serialization is HD-04 OPEN.
- **logical validation set** — `integrity_check`, `foreign_key_check`, database head, table set, row counts, per-table hashes, and audit chain.

The scope is a validated **logical SQLite-consistent snapshot**. It includes all committed transactions, including committed transactions present only in WAL at snapshot time. A byte-for-byte original database identity and deleted-page forensic recovery are **not** required and cannot be imposed as conditions. `-shm` is a transient wal-index backing file, not durable logical content; its actual presence is still part of sidecar state.

### 2.2 Bootstrap and startup gate

1. A **durable positive Bootstrap record** must exist before the first restore-capable startup. Absence of a record is not a Bootstrap record and is not proof that restore never started.
2. On every startup, before normal service opens a SQLite connection, read and verify the Bootstrap/state record. Normal startup is allowed only when:
   - the record is positively valid, complete and internally contiguous;
   - the state is exactly `CLEAN_NEVER_RESTORED` or `CLEAN_AFTER_RESTORE`; and
   - the current **composite fingerprint** matches the expected recorded state.
3. A missing, corrupt, partial or non-contiguous record, an unknown state, or any fingerprint mismatch must be classified **UNRESOLVED** and must block service startup. No absence-based default, implicit clean state, or automatic Bootstrap is permitted.
4. The same startup rule applies after process crash, power loss and reboot. Volatile in-memory knowledge alone is insufficient.
5. A completed restore leaves a positive `CLEAN_AFTER_RESTORE` terminal record. "Clean" is never represented by deleting the record.
6. State storage medium, trust basis and implementation mechanism remain **OPEN** (HD-02-O1, HD-02-O4). The requirements above bind whichever medium is chosen.
7. How a clean-baseline composite fingerprint advances after ordinary non-restore writes is still **OPEN** (HD-02-O5). Until defined, a mismatch is not silently ignored: it is UNRESOLVED and blocks startup.

### 2.3 Pre-restore preflight

1. Before any destructive operation, validate the restore snapshot read-only with the full logical validation set. Failure blocks replacement and leaves the original untouched.
2. Record `INTENT`, then `RESTORE_SNAPSHOT_VALIDATED` only after the snapshot check passes.
3. The preflight is not a substitute for the original preservation copy or its validation.
4. All operations here and below that require locks remain subject to **HD-03 OPEN** (lock set, acquisition order, lifecycle, ownership, release). No restore-specific lock rule is chosen by this candidate.

### 2.4 Create, validate and prove the original preservation copy

1. Use the **SQLite Online Backup API** to create a **separate new pre-restore original preservation copy** from the current original. The path must be new; never overwrite an existing preservation copy or any prior evidence.
2. Validate the copy with the full logical validation set: `integrity_check`, `foreign_key_check`, database head, table set, row counts, per-table hashes and audit chain.
3. Flush the completed output and sync its parent directory. Where macOS `F_FULLFSYNC` applies, prefer it; if the stronger capability is unavailable or fails, do **not** silently downgrade durability. Record the explicit failure/blocker (platform policy is HD-02-O3).
4. The copy is **confirmed durable** only after the required output flush and parent-directory sync complete successfully. Record its independent identity, creation time, source fingerprint and linked restore record (HD-04 defines the evidence/report schema).
5. **Only after the preservation copy is confirmed durable may the original database be checkpointed.** No checkpoint, sidecar mutation or destructive replacement may occur before this point.
6. Any preservation, checkpoint or sidecar validation failure blocks replacement. A failed preservation copy must not be treated as the anchor.
7. Never overwrite the original preservation copy. Before any rollback, create and validate a new safety copy under §2.7.

### 2.5 Original checkpoint, WAL/SHM verification and quarantine

1. After the preservation copy is durable, persist `WAL_CHECKPOINTING`, then checkpoint the original database. A complete checkpoint must be proved (e.g. the documented `wal_checkpoint(TRUNCATE)` result is not busy and all log frames are checkpointed); a best-effort or unknown result is failure.
2. Close all SQLite connections. Then verify the **actual** canonical-path `-wal`/`-shm` state. Do not assume that last-connection close deleted them: SQLite documents last-close deletion as usual, not guaranteed after an unclean exit or `SQLITE_FCNTL_PERSIST_WAL`.
3. A successful checkpoint changes the main-DB SHA-256 even when logical state is unchanged. Recompute the actual post-checkpoint composite fingerprint and record `WAL_CHECKPOINTED`. A crash after checkpoint but before this record is **UNRESOLVED**; do not apply the old hash as if nothing changed.
4. After checkpoint, if any old `-wal`/`-shm` remains, **quarantine** it to a new unique evidence destination and flush the directory; do not blindly delete it. The old sidecar must not remain at the canonical DB name where the replacement DB could associate it. Exact path naming, relocation mechanics, identity metadata and recovery procedure are **HD-02-O2 OPEN**.
5. Record `WAL_SIDECAR_QUARANTINING` / `WAL_SIDECARS_QUARANTINED` around this phase. No `REPLACING` record may be written until the canonical path is proven free of the old sidecar names. If this cannot be proven, block.
6. After the new database is installed, a newly created `-wal`/`-shm` is a new lifecycle and must never be confused with the quarantined old files.

### 2.6 Install and post-replacement validation

1. Only after all prior phases succeeded and `WAL_SIDECARS_QUARANTINED` is recorded, write `REPLACING`, call `os.replace(restore_snapshot, db)`, and fsync the directory.
2. Re-open/read-validate the installed database with the full logical validation set. A target-version snapshot then runs the Runtime Gate; a 0001 snapshot only reports "rolled back to source version" and must not run G1 or open service.
3. Record `VALIDATED` only when the post-replacement validation passes. Only after the normal Runtime Gate also passes may the terminal `CLEAN_AFTER_RESTORE` be recorded.
4. **Post-restore validation failure means: stop; do not start service; preserve all available evidence; enter UNRESOLVED** (M4.2). A failed or interrupted restore must not open service and must not overwrite the original preservation copy.
5. No automatic rollback exists (M4.1).
6. A failed/unknown pre-replacement phase is also not a clean state; startup remains blocked until a valid clean state is positively established.

### 2.7 Rollback and recovery authority

1. **No automatic rollback.** Post-restore validation failure enters UNRESOLVED as above.
2. Rollback requires separate, explicit **Human approval**. Prior restore authorization does not imply rollback authorization. The approval must be recorded as a distinct authorization.
3. Before rollback, create and validate a **new safety copy** of the current state using the §2.4 creation, logical validation and durability rules, on a new path, with its own identity/creation time/source fingerprint/linked restore record.
4. Never overwrite the original pre-restore preservation copy or any existing safety/evidence copy.
5. If rollback safety cannot be established, rollback is **prohibited** and Human handling is required (M4.6).
6. Rollback must also obey HD-03's OPEN lock lifecycle and HD-04's OPEN evidence schema. Neither is assumed here.

### 2.8 Retention and cleanup

1. Retain the original preservation copy at least until restore completion **and Human confirmation** (M5.1).
2. Never automatically delete the sole original preservation copy (M5.2).
3. No cleanup of related copies, sidecars or evidence while the state is **UNRESOLVED** (M5.3).
4. Each copy/evidence item requires its own independent identity, creation time, source fingerprint and linked restore record (M5.4); the evidence schema is HD-04 OPEN.
5. Cleanup requires explicit Human authorization and prior verification that sufficient recoverable copies remain (M5.5).
6. No fixed retention duration or capacity limit is established at this time (M5.6). No automatic deletion is authorized by this specification.

### 2.9 State vocabulary, phase outcomes and classification

The following proposed candidate vocabulary makes the accepted M3 state requirements explicit. It does not choose a storage medium or serialization (HD-02-O1/O4; HD-04).

| State | Meaning | Normal startup permitted? |
| --- | --- | --- |
| `CLEAN_NEVER_RESTORED` | Valid positive Bootstrap/current record; no restore has started | **Yes**, only after positive record and composite fingerprint verification |
| `CLEAN_AFTER_RESTORE` | Restore validated and Runtime Gate passed | **Yes**, only after positive record and composite fingerprint verification |
| `INTENT` | Durable restore start recorded | No |
| `RESTORE_SNAPSHOT_VALIDATED` | Preflight of the restore snapshot passed | No |
| `PRESERVING_ORIGINAL` | Creating/validating original preservation copy | No |
| `ORIGINAL_PRESERVED` | Copy validated, flushed and durable | No |
| `WAL_CHECKPOINTING` | Checkpoint intent/operation recorded | No |
| `WAL_CHECKPOINTED` | Checkpoint succeeded; new composite fingerprint recorded | No |
| `WAL_SIDECAR_QUARANTINING` | Old WAL/SHM quarantine in progress | No |
| `WAL_SIDECARS_QUARANTINED` | Canonical path proven free of old sidecars | No |
| `REPLACING` | Replacement intent recorded | No |
| `REPLACED_UNVALIDATED` | Replacement returned; post-validation not yet passed | No |
| `VALIDATED` | Post-replacement logical validation passed; Gate pending | No |
| `UNRESOLVED` | Missing/corrupt/partial/non-contiguous state or fingerprint mismatch; failure or interruption classification | **No — block** |

- Success path: `CLEAN_NEVER_RESTORED` → `INTENT` → `RESTORE_SNAPSHOT_VALIDATED` → `PRESERVING_ORIGINAL` → `ORIGINAL_PRESERVED` → `WAL_CHECKPOINTING` → `WAL_CHECKPOINTED` → `WAL_SIDECAR_QUARANTINING` → `WAL_SIDECARS_QUARANTINED` → `REPLACING` → `REPLACED_UNVALIDATED` → `VALIDATED` → `CLEAN_AFTER_RESTORE`. A later authorized restore may begin again from `CLEAN_AFTER_RESTORE`.
- **Persist state before every destructive operation.** Each phase must record an explicit outcome classification: **SUCCESS**, **FAILURE**, or **INTERRUPTION**. A restart that finds an in-progress phase without a valid success record classifies it as INTERRUPTION; failure/interruption cannot be treated as success.
- Any missing, corrupt, partial or non-contiguous record, unknown state, or composite fingerprint mismatch is **UNRESOLVED and blocks service startup**. Only positive verification of `CLEAN_NEVER_RESTORED` or `CLEAN_AFTER_RESTORE` with matching composite fingerprint permits normal startup.
- An unknown or unreported outcome is not a new permissive state: fail closed (UNRESOLVED).
- A pre-replacement failure/interruption does not open the service automatically; the path back to a clean state must follow an authorized, verified procedure. This is not an automatic rollback and does not weaken M4.
- State record type/mapping to HD-04 is a proposed candidate vocabulary, not an effective report schema.

### 2.10 Locks, doctor and boundary compatibility

1. **HD-03 OPEN**: this candidate does not set the restore lock set, acquisition order, hold points, ownership or release rules. All phases needing a lock (including validation connection, checkpoint, sidecar quarantine/rename, replacement, post-validation and recovery) depend on the eventual HD-03 decision. No new lock type or lock order is introduced.
2. The general `legacy → db` dual-lock protocol, ISO-6/ISO-7 order, OP-5B/OP-5C order, and handoff rules of ISOLATION/ADR-065 and the A1 Plan are not changed. This candidate does not authorize A1.2.
3. **Doctor lock boundary** (accepted 2026-12-16 doctor-lock errata text; 1.0.3 candidate not landed): `doctor --env` (pure environment/config, no DB access) takes no database lock; any `doctor --db` that actually reads the DB must acquire the applicable AIPM application-level DB lock before opening SQLite (read-only is not exempt); if no lock is acquired it must not access the DB, and its output is not authoritative for Gate, backup, migration or restore. The old blanket `doctor 不取锁` wording in 1.0.2 is superseded by the accepted errata direction.
4. **A1 Plan boundary**: `A1.3-PROD-BACKUP` remains a pre-migration backup under OP-5B/ISO-6, not a substitute for the §2.4 original preservation copy. The S2–S4 restore allowance and S5 forward-only boundary are unchanged. No stage or authorization is created by this candidate.
5. **HD-04 OPEN**: reporting/evidence schema and state serialization remain unresolved; the vocabulary in §2.9 is conceptual, not a field schema.

## 3. 边界

| 场景 | 允许 |
| --- | --- |
| S2–S4（未开放服务） | 恢复快照（仍须满足 §2 全部 HD-02 要求） |
| S5 之后（有新数据） | **仅前向修复** |
| 备份与迁移 | 同一 EX 锁；备份在 MSP 后、迁移前 |

This table is unchanged from 1.0.0. Restoring within S2–S4 is allowed only subject to HD-03/HD-04 and all §2 conditions; it is not automatic authorization.

## 4. 验收（未执行）

### 4.1 E-10 baseline ten items (unchanged)

| # | 场景 | 预期 |
| --- | --- | --- |
| E10-01 | 并发读写 + Backup API | 快照完整 |
| E10-02 | 备份期间写入 | 写者不受破坏 |
| E10-03 | 快照 FK/完整性 | 通过 |
| E10-04 | 行数/哈希 | 一致 |
| E10-05 | 恢复到独立库 | 可打开 |
| E10-06 | 恢复后 Gate | 通过 |
| E10-07 | 备份中断 | 无半文件、原库不受影响 |
| E10-08 | 空间不足 | 显式失败，不降级文件复制 |
| E10-09 | 保留策略 | 至少一份 + 迁移前快照 |
| E10-10 | 迁移/备份并发 | 串行或明确失败 |

### 4.2 HD-02 acceptance points (new candidate; not formally assigned IDs)

These are candidate test objectives, all **unexecuted**. They supplement, not replace, E-10.

- HD-02-E1: WAL-resident committed transactions are included in the logical preservation snapshot.
- HD-02-E2: the original preservation copy is validated and confirmed durable before original checkpoint or replacement (ordering is observed).
- HD-02-E3: preservation copy is a separate new file and no existing copy is overwritten; failure blocks replacement.
- HD-02-E4: complete checkpoint success is verified; checkpoint/sidecar validation failure blocks replacement.
- HD-02-E5: old WAL cannot remain associated with the new database; residual sidecars are quarantined and canonical path is proved clear before install.
- HD-02-E6: post-checkpoint main-hash change is recorded as a new composite fingerprint; crash before that record is UNRESOLVED.
- HD-02-E7: crash/interruption during each checkpoint and sidecar phase is represented and blocks.
- HD-02-E8: missing Bootstrap/state record is never interpreted as never-started; positive bootstrap is required.
- HD-02-E9: normal startup requires `CLEAN_NEVER_RESTORED` or `CLEAN_AFTER_RESTORE` plus matching composite fingerprint; main-DB hash alone is insufficient.
- HD-02-E10: post-restore validation failure means stop service, preserve evidence and UNRESOLVED; no automatic rollback.
- HD-02-E11: rollback requires separate explicit Human authorization and a new validated safety copy; original preservation copy is never overwritten.
- HD-02-E12: no cleanup of copies/sidecars/evidence while UNRESOLVED; never auto-delete sole original; cleanup requires Human authorization and sufficient copies proof.
- HD-02-E13: process crash, power loss and reboot recovery are covered with no reliance on volatile state.
- HD-02-E14: HD-03 lock lifecycle dependency and HD-04 evidence schema remain explicitly unresolved; no hidden lock/evidence assumption.
- HD-02-E15: accepted doctor-lock boundary is respected: doctor DB reads require the applicable app-level lock and cannot provide restore authority.

## 5. 状态

This successor is **review candidate only; not accepted, not landed, not effective**. E-10 and all HD-02 acceptance points are **unexecuted**; no backup/restore validation may be claimed. Official `WAL_BACKUP_SPEC` 1.0.0 and the effective Manifest 1.2.7 remain unchanged until an authorized acceptance/landing process. The HD-02-M1..M6 decisions are accepted decision inputs; this candidate is not acceptance.

## 6. Source Traceability

| 来源 | 版本 | 章节 | 用途 |
| --- | --- | --- | --- |
| `docs/reviews/ADR_M2_059_v0_4_0_REVIEW_CANDIDATE_20261216.md` | v0.4.0-review-candidate | §§8.1, 13, 15 | Companion ADR candidate; HD-02 normative decision integration |
| `docs/reviews/HD_02_V0_4_0_ACCEPTED_DECISIONS_RECORD_20261216.md` | 2026-12-16 | M1–M6 | Human-accepted decisions transcription |
| `docs/WAL_BACKUP_SPEC.md` | 1.0.0 | §§1–5 | Predecessor; effective baseline until superseded |
| `docs/reviews/HD_02_TECHNICAL_DECISION_REPORT_20261216.md` and `HD_02_R2_CORRECTION_SUMMARY_20261216.md` | 2026-12-16 | cited research | SQLite/durability/state evidence |
| `docs/ISOLATION_AND_LOCK_SPEC.md` | 1.0.2 | §1/§3/§5 | Lock/stage boundary |
| `docs/reviews/ISOLATION_AND_LOCK_SPEC_1_0_3_CANDIDATE_20261216.md` | 1.0.3-review-candidate | §2 | accepted doctor-lock errata text (not landed) |
| `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` | 0.4.5 | §6.2/§7.1 | A1.3-PROD-BACKUP; BK fixture boundary |

**No official specification, Manifest or baseline was modified.** The numerical/test IDs in §4.2 are proposed candidate IDs, not existing official acceptance IDs.
