# AIPM M2.1 — WAL Backup & Restore Specification

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

| 字段 | 值 |
| --- | --- |
| 文档版本 | **1.2.1-review-candidate（P1 correction of 1.2.0; HD-02-O5 accepted-policy integration successor of 1.1.0）** |
| 状态 | Review candidate; **未接受、未落地、未生效**；E-10、HD-02 与 HD-02-O5 acceptance points 未执行、未验证 |
| 日期 | 2026-12-16（Asia/Shanghai） |
| 上游 | A0.4.10 §9、A0.4.11 §4、A0.4.12；ADR-M2-059 v0.5.1-review-candidate；2026-12-16 HD-02-M1..M6 and HD-02-O5-N1..N6 accepted decisions |
| 权威 | 本文件是 **WAL 快照/恢复**唯一规范来源；此为候选 successor，1.0.0 remains effective until acceptance |
| 变更依据 | 2026-12-16 Human-accepted HD-02-M1..M6 and HD-02-O5-N1..N6 (Option B); `HD_02_O5_ACCEPTED_DECISIONS_RECORD_20261216.md`; `HD_02_TECHNICAL_DECISION_REPORT_20261216.md`; `HD_02_R2_CORRECTION_SUMMARY_20261216.md` |

> **P1 correction (2026-12-16):** §2.12.9 adds the B03A evidence boundary; no other substantive change.

> **当前状态**：本 successor 不是已接受规范。E-10、HD-02 与 HD-02-O5 acceptance points 均未执行；不得声称备份/恢复已通过。A1.2 仍 NOT READY / NOT AUTHORIZED。Human 的 HD-02-O5 acceptance 是设计政策输入，不表示接受本规范或授权实施。Official `WAL_BACKUP_SPEC` 1.0.0 remains effective until governance accepts this successor.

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
- **database_lineage_id** — immutable identity for the database under this protection regime; established with the Bootstrap record, independent of content, unchanged by ordinary writes, clean-shutdown reseals or restores of that database. It is not a path/hash and does not prove content.
- **bootstrap_id** — unique identity of the one durable positive Bootstrap record for the lineage, created before first restore-capable startup; it is not renewed by normal restarts or restores. A new Bootstrap requires a new `database_lineage_id`.
- **restore_lineage_id** — unique identifier for one authorized restore episode, allocated at durable INTENT and linked from its successful `CLEAN_AFTER_RESTORE` baseline; a later restore gets a new id.
- **baseline_generation** — positive ordinal of a successfully sealed clean baseline within the `database_lineage_id`; see §2.11.
- **state_record_sequence** — separate strictly increasing ordinal of durable state-record transitions, independent of `baseline_generation`; see §2.11.
- **composite fingerprint** — canonical main-DB SHA-256 **plus actual sidecar state**: `-wal` presence, size and digest when present; `-shm` presence/identity metadata. A main-DB hash alone is never sufficient while sidecars may exist. The exact serialization is HD-04 OPEN.
- **logical validation set** — `integrity_check`, `foreign_key_check`, database head, table set, row counts, per-table hashes, and audit chain.

The scope is a validated **logical SQLite-consistent snapshot**. It includes all committed transactions, including committed transactions present only in WAL at snapshot time. A byte-for-byte original database identity and deleted-page forensic recovery are **not** required and cannot be imposed as conditions. `-shm` is a transient wal-index backing file, not durable logical content; its actual presence is still part of sidecar state.

### 2.2 Bootstrap and startup gate

1. A **durable positive Bootstrap record** must exist before the first restore-capable startup. Absence of a record is not a Bootstrap record and is not proof that restore never started.
2. On every startup, before normal service opens a SQLite connection, read and verify the Bootstrap/state record. Normal startup is allowed only when:
   - the record is positively valid, complete and internally contiguous;
   - the state is exactly `CLEAN_NEVER_RESTORED` or `CLEAN_AFTER_RESTORE`;
   - `baseline_generation` is the valid contiguous current value for this `database_lineage_id`, and `state_record_sequence` is valid (§2.11); and
   - the current **composite fingerprint** matches the expected recorded state.
3. A missing, corrupt, partial or non-contiguous record (including a generation gap/duplicate/stale value), an unknown state, or any fingerprint mismatch must be classified **UNRESOLVED** and must block service startup. No absence-based default, implicit clean state, or automatic Bootstrap is permitted.
4. The same startup rule applies after process crash, power loss and reboot. Volatile in-memory knowledge alone is insufficient.
5. A completed restore leaves a positive `CLEAN_AFTER_RESTORE` terminal record. "Clean" is never represented by deleting the record.
6. State storage medium, trust basis and implementation mechanism remain **OPEN** (HD-02-O1, HD-02-O4). The requirements above bind whichever medium is chosen.
7. After startup verification passes, the state is sealed. Before opening the database for any normal service connection, persist `NORMAL_SESSION_ACTIVE` (§2.9) with the next `state_record_sequence` and the last sealed `baseline_generation`. A failure to persist blocks normal startup. While active, no clean-baseline match is claimed and the clean states are not valid startup states.
8. A clean baseline may advance only during a clean-shutdown reseal that satisfies the HD-03 **Exclusive Reseal Window** of §2.12. Before any fingerprint/publication, stop accepting new work; all SQLite connections must be closed; the HD-03-required application-layer exclusion must be held continuously from before final state observation through record publication and durability verification; only after that may it be released. All connections closed is not proof that no other process or code path can open a connection or change main/WAL/SHM.
9. If HD-03 cannot guarantee this property, clean-shutdown resealing is unavailable. The state remains `NORMAL_SESSION_ACTIVE` or UNRESOLVED and normal startup remains blocked. No lock design is chosen by this candidate.
10. Any unclean exit, power loss, failed/ambiguous shutdown, missing or corrupt record, or composite fingerprint mismatch means startup classification is **UNRESOLVED**; a durable `NORMAL_SESSION_ACTIVE` record is never normal-startup authority. No automatic reseal, recovery or rollback may clear it; a separate explicit Human decision is required.
11. Baseline advancement is not recovery or rollback and may not alter the original preservation copy, the Bootstrap record, or M4/M5 protections.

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
| `NORMAL_SESSION_ACTIVE` | Clean startup verified; ordinary service operation in progress; no clean-baseline claim | **No** — a durable active record at startup is UNRESOLVED and blocks |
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
- Clean-session transition (accepted O5-N1..N6): after positive verification of `CLEAN_NEVER_RESTORED` or `CLEAN_AFTER_RESTORE` and before opening a normal service connection, record `NORMAL_SESSION_ACTIVE`. After a clean-shutdown reseal under §2.12 and a successful new clean baseline record, return to the same clean class with `baseline_generation` advanced by exactly one. `NORMAL_SESSION_ACTIVE` is never eligible for normal startup.
- A normal write or checkpoint during `NORMAL_SESSION_ACTIVE` does not trigger a clean-baseline claim. A crash leaves the durable active record whose startup classification is UNRESOLVED; it never auto-reseals.
- The clean-shutdown reseal must observe actual main/WAL/SHM state under the §2.12 exclusion. A checkpoint call or its success return alone is not sufficient evidence of complete checkpointing or steady sidecar lifecycle.
- A pre-replacement failure/interruption does not open the service automatically; the path back to a clean state must follow an authorized, verified procedure. This is not an automatic rollback and does not weaken M4.
- State record type/mapping to HD-04 is a proposed candidate vocabulary, not an effective report schema.

### 2.10 Locks, doctor and boundary compatibility

1. **HD-03 OPEN**: this candidate does not set the restore lock set, acquisition order, hold points, ownership or release rules. All phases needing a lock (including validation connection, checkpoint, sidecar quarantine/rename, replacement, post-validation and recovery) depend on the eventual HD-03 decision. No new lock type or lock order is introduced. Clean-shutdown resealing additionally depends on the HD-03 Exclusive Reseal Window of §2.12. Until HD-03 supplies that capability, it must remain unavailable.
2. The general `legacy → db` dual-lock protocol, ISO-6/ISO-7 order, OP-5B/OP-5C order, and handoff rules of ISOLATION/ADR-065 and the A1 Plan are not changed. This candidate does not authorize A1.2.
3. **Doctor lock boundary** (accepted 2026-12-16 doctor-lock errata text; 1.0.3 candidate not landed): `doctor --env` (pure environment/config, no DB access) takes no database lock; any `doctor --db` that actually reads the DB must acquire the applicable AIPM application-level DB lock before opening SQLite (read-only is not exempt); if no lock is acquired it must not access the DB, and its output is not authoritative for Gate, backup, migration or restore. The old blanket `doctor 不取锁` wording in 1.0.2 is superseded by the accepted errata direction.
4. **A1 Plan boundary**: `A1.3-PROD-BACKUP` remains a pre-migration backup under OP-5B/ISO-6, not a substitute for the §2.4 original preservation copy. The S2–S4 restore allowance and S5 forward-only boundary are unchanged. No stage or authorization is created by this candidate.
5. **HD-04 OPEN**: reporting/evidence schema and state serialization remain unresolved; the vocabulary in §2.9 and the lineage/generation fields in §2.11 are conceptual, not a field schema.

### 2.11 Baseline identity, restore lineage and generation

This section implements the accepted HD-02-O5-N5 definitions; it adds no
implementation storage format (HD-04 and HD-02-O4 remain OPEN).

- `database_lineage_id` identifies the database lineage and is immutable for its lifetime. `(database_lineage_id, baseline_generation)` identifies one successfully sealed clean-baseline slot.
- `bootstrap_id` identifies the single initial Bootstrap record for the lineage. It does not change on restart, reseal or restore. A new Bootstrap starts a new lineage and must not reuse an old lineage/bootstrap id.
- `restore_lineage_id` identifies one authorized restore episode. It is not a database lineage and not a generation. On successful completion its resulting `CLEAN_AFTER_RESTORE` baseline links to it.
- `baseline_generation` is a positive ordinal of a successfully sealed clean baseline within the database lineage. The initial Bootstrap, after the initial clean state and its complete composite fingerprint are verified and the durable record exists, creates generation 1. Each successful clean-shutdown reseal and each successful restore completion that publishes a clean baseline increment the prior valid generation by exactly one. Within a lineage it is strictly increasing, contiguous and never reset, reused or decremented — including after a restore. No increment occurs for a failed/interrupted attempt, ordinary writes, checkpointing or a restart.
- `state_record_sequence` is the separate contiguous ordinal of durable state-record transitions. It establishes M3 record continuity and is not `baseline_generation`.
- `baseline_generation` is not proof of content integrity. Startup also requires the valid latest clean record and a composite fingerprint match. Missing, corrupt, partial, non-contiguous, duplicate or stale generation records are UNRESOLVED and block; no "highest wins" guess is allowed.
- A clean baseline must not be published before the complete fingerprint is computed from actual quiescent main/WAL/SHM state and the state record is durably verified under §2.12. A partially verified/unverified record is not a clean baseline.

### 2.12 Clean-shutdown reseal, HD-03 Exclusive Reseal Window and WAL state

1. This section implements the accepted HD-02-O5-N1..N4 clean-session policy. It does not choose the HD-03 lock design, ownership, acquisition order, timeout, release/wake-up protocol, lock set or legacy-CLI coverage; those remain HD-03 OPEN.
2. Required safety property: (a) normal-service writers stopped; (b) all SQLite connections closed; (c) no new database connection can be opened by another process or code path; (d) the HD-03-required database-lifecycle/application-layer exclusion is held continuously from before final state observation through fingerprint calculation, state-record publication and durability verification; (e) it may be released only after the clean record is durably verified. The interval from last close to established exclusion must be proven free of intervening access; an unproved gap or actual open invalidates the attempt.
3. With exclusion continuously held, inspect actual canonical main, `-wal` and `-shm` state. Never assume a last-connection checkpoint deleted the WAL/SHM; an unclean exit or read-only last client may leave them. `-shm` is not database content, but its actual presence is part of sidecar state. The composite fingerprint includes actual main DB plus actual sidecars; main-only is never sufficient while WAL may exist.
4. WAL commits may exist only in the WAL until a checkpoint. If a checkpoint is attempted during shutdown, its documented result (e.g. `SQLITE_BUSY` versus complete; `pnLog`/`pnCkpt`) must be evaluated and actual post-checkpoint state then observed. A checkpoint call or success return alone is not proof that all sidecar-lifecycle conditions are satisfied. If no checkpoint is made, actual WAL state is included in the fingerprint.
5. Residual `-wal`/`-shm` after a checkpoint remain subject to accepted HD-02-M2: verify and quarantine residual sidecars rather than blindly deleting them (HD-02-O2 mechanics remain OPEN). Never move/delete a live WAL/SHM.
6. Only after the complete fingerprint is computed and the new clean record (next `baseline_generation`, next state sequence) is written and durably verified may exclusion be released and the clean baseline be current. Any failure enters UNRESOLVED, blocks startup, and prohibits automatic reseal, recovery or rollback.
7. If HD-03 cannot guarantee this property, clean-shutdown resealing is unavailable. The state remains `NORMAL_SESSION_ACTIVE`/UNRESOLVED and normal startup remains blocked.
8. A successfully denied open attempt with proven no effect does not itself publish a clean baseline. The shutdown/reseal flow may continue only while exclusion remains continuous and denial/no-effect is proven; Human intervention is unnecessary only when that outcome is proven, otherwise it is required. B03A evidence requirements are specified in §2.12.9.
9. The B03A case (successfully denied open attempt with no effect) may be used only where an independently verifiable, retained and traceable record proves: (a) the open attempt actually occurred and was denied by the HD-03 exclusion; (b) the HD-03 exclusion continuously covered the relevant operation window from before final state observation through fingerprint calculation, state-record publication and durability verification; and (c) the attempt produced no change to DB, WAL or SHM. The detailed evidence mechanism is not defined here and remains OPEN (HD-03 proof/capability evidence; HD-04 evidence/report schema). If HD-03 or HD-04 is not implemented or verified, or the required evidence capability is not established, denial/no-effect is not proven and B03A may not be used. B03A is not an independent exception to the HD-03 Exclusive Reseal Window and does not authorize normal startup.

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
- HD-02-E16: clean startup verification transitions to `NORMAL_SESSION_ACTIVE` before any normal connection; no normal startup while active.
- HD-02-E17: after a verified quiescent shutdown, the new main+sidecar fingerprint is recomputed; the new clean baseline matches actual state and has generation +1.
- HD-02-E18: crash/power loss at any point during an active session or shutdown leaves the startup classification UNRESOLVED; it never produces a clean false positive and never auto-reseals.
- HD-02-E19: ordinary writes/checkpoints in an active session do not falsely match the previous sealed fingerprint; a stale clean record is UNRESOLVED.
- HD-02-E20: if a new connection appears before fingerprint capture, the shutdown is invalid and does not seal clean.
- HD-02-E21: no clean reseal may overwrite the original preservation copy or clear an UNRESOLVED state without separate Human authority.
- HD-02-E22: WAL-resident committed state is covered by the closed-state fingerprint.
- HD-02-E23: checkpoint blocked/incomplete due to active readers → no clean seal.
- HD-02-E24: last-close auto checkpoint is not assumed; actual main/WAL/SHM observed.
- HD-02-E25: checkpoint return alone not accepted as sidecar-lifecycle proof.
- HD-02-E26: residual sidecars use accepted M2 verification/quarantine, not blind delete.
- HD-02-E27: reseal unavailable without the continuous HD-03 exclusive window.
- HD-02-E28: generation values are 1 at Bootstrap, +1 exactly at valid clean publication, never reset; duplicate/stale/gap → UNRESOLVED.
- HD-02-E29: crash after publication but before durability verification does not permit clean startup.
- HD-02-E30: after successful verified publication before exclusion release, standard startup re-verification may proceed; no new reseal is needed.

## 5. 状态

This successor is **review candidate only; not accepted, not landed, not effective**. E-10 and all HD-02 acceptance points are **unexecuted**; no backup/restore validation may be claimed. Official `WAL_BACKUP_SPEC` 1.0.0 and the effective Manifest 1.2.7 remain unchanged until an authorized acceptance/landing process. The HD-02-M1..M6 and HD-02-O5-N1..N6 decisions are accepted decision inputs; this candidate is not acceptance. HD-03 Exclusive Reseal Window capability remains a prerequisite for the O5 clean-shutdown path and is not supplied by this candidate.

## 6. Source Traceability

| 来源 | 版本 | 章节 | 用途 |
| --- | --- | --- | --- |
| `docs/reviews/ADR_M2_059_v0_5_1_REVIEW_CANDIDATE_20261216.md` | v0.5.1-review-candidate | §§8.1–8.2, 13, 15 | Companion ADR candidate; HD-02 + accepted HD-02-O5 integration |
| `docs/reviews/HD_02_V0_4_0_ACCEPTED_DECISIONS_RECORD_20261216.md` | 2026-12-16 | M1–M6 | Human-accepted decisions transcription |
| `docs/reviews/HD_02_O5_ACCEPTED_DECISIONS_RECORD_20261216.md` | 2026-12-16 | O5-N1–N6 | Human-accepted O5 decision transcription (design policy only) |
| `docs/reviews/HD_02_O5_N1_N6_TRACEABILITY_MATRIX_20261216.md` | 2026-12-16 | O5-N1–N6 | Decision-to-clause traceability |
| `docs/reviews/HD_02_O5_R2_N5_GENERATION_SEMANTICS_20261216.md` | R2 | §1 | N5 `baseline_generation` definition |
| `docs/reviews/HD_02_O5_R2_HD03_EXCLUSIVITY_DEPENDENCY_20261216.md` | R2 | §2–§4 | HD-03 Exclusive Reseal Window dependency |
| `docs/reviews/HD_02_O5_R2_WAL_SIDECAR_CONSISTENCY_20261216.md` | R2 | §1–§2 | WAL/SHM consistency recheck |
| `docs/WAL_BACKUP_SPEC.md` | 1.0.0 | §§1–5 | Predecessor; effective baseline until superseded |
| `docs/reviews/HD_02_TECHNICAL_DECISION_REPORT_20261216.md` and `HD_02_R2_CORRECTION_SUMMARY_20261216.md` | 2026-12-16 | cited research | SQLite/durability/state evidence |
| `docs/ISOLATION_AND_LOCK_SPEC.md` | 1.0.2 | §1/§3/§5 | Lock/stage boundary |
| `docs/reviews/ISOLATION_AND_LOCK_SPEC_1_0_3_CANDIDATE_20261216.md` | 1.0.3-review-candidate | §2 | accepted doctor-lock errata text (not landed) |
| `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` | 0.4.5 | §6.2/§7.1 | A1.3-PROD-BACKUP; BK fixture boundary |
| `aipm/reviews/HD_02_O5_ACCEPTED_POLICY_P1_FIX_20261216/HD_02_O5_CRASH_POINT_MATRIX_20261216.md` | HD-02-O5 R2 / B03A row repair | §2.1 | integrated repaired matrix; source commit `bc58b1164441205b5dae5cc5d20c02d647b92a3a`, SHA-256 `df127adc710794a0729b9bcfb129f7cbf32520c74d3316b66c6430cf84d5c064`, copied byte-for-byte |

**No official specification, Manifest or baseline was modified.** The numerical/test IDs in §4.2 are proposed candidate IDs, not existing official acceptance IDs.
