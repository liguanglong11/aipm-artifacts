# ADR-M2-059 — Backup/Restore Design Completeness Matrix

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

Base: ADR-M2-059 v0.2.1, SHA-256
`d521ca0c3dfb0f0763a2bc794aa84ac371d1cf7b268e3bfbe775518f0c816268`.

## Classification legend

1. Adequately specified by ADR-059.
2. Specified by another authoritative accepted source.
3. Intentionally deferred to A1.2 implementation and tests.
4. Missing design decision requiring Human resolution.
5. Not applicable, with reason.

Where a topic has two parts, both parts are classified. “Authority” uses the
base versions available at this review: WAL_BACKUP_SPEC 1.0.0, ISOLATION
1.0.2 (plus accepted doctor-lock design correction, not an official baseline
change), ADR-064 D16, accepted ADR-065 v0.3.0 design content, ADR-059 v0.2.1,
and A1 Plan v0.4.5.

## Matrix

| # | Review topic | Existing treatment and authority | Class | Assessment / gap |
| --- | --- | --- | --- | --- |
| 1 | SQLite database backup consistency | ADR §8 line27: backup under legacy+db double lock, after ISO-7/OP-4 and OP-5A MSP, before OP-5C; source `mode=ro`; SQLite Backup API. WAL §1 lines15–21: `src.backup(dst)`, close destination, `fsync(file)` + `fsync(dir)`. | **2** | Consistent via Backup API, not raw file copy. ADR cross-refers WAL §1. **BK-01** is the later in-stage test. |
| 2 | WAL-related consistency and backup boundaries | WAL §1 lines15–20 and §3 lines31–37: same EX lock protects backup and migration; backup only in the approved maintenance sequence; WAL-specific source assumptions; ADR §8 line30 and §12 line59 forbid downgrade to file copy. | **2** | The allowed boundary is explicit: double-lock + MSP-after + Migration-before; no claim about copying live `-wal` directly. **BK-01/BK-05** are later checks. |
| 3 | Backup artifact completeness and integrity verification | ADR §8 line28: open tmp `mode=ro`; `integrity_check`, `foreign_key_check`, head, table set, row counts, per-table row hash, audit chain; on pass `os.replace(tmp, final)` + `fsync(dir)`; failed tmp kept for diagnosis. WAL §1 lines19–20 same set. | **1** | Explicit, testable check set and success/failure transition; **BK-02** covers it. Detail of hash algorithm is implementation work. |
| 4 | Restore procedure and destination safety | ADR §8 line29 (stop processes, confirm no active connection, side-file handling, `os.replace(snapshot, db)` + `fsync(dir)`, verification, target Gate / 0001 report); §13 line66 requires same `ResolvedDatabase`; ADR-064 D04/D05/D08/D12/D16/D19 supplies canonical path, lock path, identity and fail-closed path checks. | **2** | The standard restore sequence exists in WAL §2 (lines24–29) and is repeated by ADR. Destination path safety is supplied by ADR-064, not restated in full. This classification does not cure row 5. |
| 5 | Restore failure behavior and recovery | ADR §8 line29 replaces `db` with `os.replace`; §13 line67 says “失败保持原库不变”. WAL §2 lines26–29 validates **after** the replacement. No pre-restore checkpoint, rollback copy, marker, failed-restore state, or crash-recovery procedure is defined. ISOLATION §9 still marks Migration failure recovery as OPEN; Plan §3.5 lists allowed actions by state but not the restore mechanism. | **4** | **Internal inconsistency.** After the destructive replacement there is no specified way to keep the original DB on a post-replace verification/fsync failure or interruption. `失败保持原库不变` is therefore an unsupported guarantee, not a defined behavior. This requires a Human design decision. |
| 6 | Source/destination identity and wrong-database overwrite protection | ADR §13 lines66; ADR-064 D04 (TOCTOU revalidation/fail closed), D05 (same ResolvedDatabase for path and lock), D08 (immutable resolved record), D12 (regular file), D19 (identity/replacement). | **2** | No separate restore rule is supplied by ADR-059 beyond reference to the same `ResolvedDatabase`; the accepted ADR-064 controls it. No contradiction found. |
| 7 | Lock acquisition, retention and release during backup and restore | **Backup:** ADR §8 line27/§10: within legacy+db locks, specified ISO/OP position; ISOLATION §1 OP-4/OP-5B and §2 order. **Restore:** ADR §8 line29 only says “停止协作进程（EX 锁）”; no exact lock set, acquisition order, hold window, or release rule for restore is specified by ADR-059, ADR-065 v0.3.0, ISOLATION, or the Plan. | **Backup: 2. Restore: 4.** | Backup lock lifecycle is covered by ADR-065/ISOLATION. **Restore lock lifecycle is missing design work**; adding it requires Human decision (draft candidate marks it OPEN). |
| 8 | Atomicity and crash/interruption behavior | **Backup:** tmp file, fsync file+dir, verify then `os.replace(tmp, final)`; failure keeps tmp (WAL §1; **BK-04** backup interruption/disk full; ADR §12 line59). **Restore:** `os.replace(snapshot, db)` is only a single-file replacement; no crash-point rule after the replace, no pre-restore preservation, no post-crash state. | **Backup: 1/2. Restore: 4.** | Backup atomic-step/cleanup story is explicit. The restore sequence has no tested or defined behavior for interruption after replacement or failure of post-replace validation. |
| 9 | Verification evidence and reporting | Checks named in WAL §1/§2 and ADR §8. E-10 entries outline test scenarios (WAL §4). ISOLATION §9 marks **A1.2 evidence format** OPEN; Plan §6.1 fields are exclusively for handle-Gate records; ADR §15 leaves reporting details OPEN. | **4** | Verification content exists, but no backup/restore evidence fields, success/failure record schema, or reporting/traceability format is defined. This is not supplied by the §6.1 handle-Gate field list and must not be conflated with it. |
| 10 | Fail-closed behavior when preconditions or verification fail | ADR §11 line50/§12 line59/§13: backup failure prohibits migration; ADR §12 line58: no active connection side-file deletion; WAL §1 lines19–20; plan §6.2 step 4 retains tmp and aborts. Restore precondition failure before replacement is constrained by “same Resolver” and fail-closed ADR-064; **post-replace failure remains undefined** (row 5). | **Precondition/backup: 1/2. Post-replace restore: 4.** | Fail-closed is explicit for backup and some restore preconditions; it is not implementable as written for the post-replace failure consequence. |
| 11 | Runtime business backup / user data export | ADR §10 line46 expressly excludes it from scope. | **5** | Not applicable; not a migration backup requirement. |

## Findings

- ADR-059 v0.2.1 covers the **ordinary backup path** and points to the
  accepted WAL specification for its detailed steps. The recorded
  BK/E-10 evidence absence is **not** a design defect and does not by itself
  prevent design acceptance.
- The **restore failure**, **restore lock lifecycle**, and **restore
  reporting** areas are not complete or consistent design text. They are
  not merely a request for more tests: v0.2.1 makes an outcome promise
  (“failed restore keeps the original DB unchanged”) that its own
  `os.replace`-before-verify procedure and WAL §2 cannot support.
- These issues require the minimal revision candidate. No new lock type,
  new architecture, or new Gate has been invented; the candidate only
  records the OPEN dependencies and corrects the unsupported claim.
