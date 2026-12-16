# ADR-M2-059 — Backup/Restore Design Completeness Matrix (v0.3.1)

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

Base: `ADR_M2_059_v0_3_1_REVIEW_CANDIDATE_20261216.md`
(SHA-256 `323c320a28fc9becbc435844094a28ce89aa66290567326946079e1808754f62`).

## Classification legend

1. Adequately specified by ADR-059.
2. Specified by another authoritative accepted source.
3. Intentionally deferred to A1.2 implementation and tests.
4. Missing design decision requiring Human resolution.
5. Not applicable, with reason.

## Matrix

| # | Review topic | v0.3.1 treatment and authority | Class | Assessment / gap |
| --- | --- | --- | --- | --- |
| 1 | SQLite database backup consistency | ADR §8: backup under legacy+db double lock, after ISO-7/OP-4 and OP-5A MSP, before OP-5C; source `mode=ro`; SQLite Backup API. WAL §1 lines15–21: `src.backup(dst)`, close destination, `fsync(file)` + `fsync(dir)`. | **2** | Consistent via Backup API, not raw file copy. **BK-01** later test. |
| 2 | WAL-related consistency and backup boundaries | WAL §1 lines15–20 and §3: same EX lock protects backup and migration; backup only inside the approved maintenance sequence. ADR §12 forbids downgrade to file copy. | **2** | Boundaries explicit; **BK-01/BK-05** later checks. |
| 3 | Backup artifact completeness and integrity verification | ADR §8: open tmp `mode=ro`; `integrity_check`, `foreign_key_check`, head, table set, row counts, per-table row hash, audit chain; on pass `os.replace(tmp, final)` + `fsync(dir)`; failed tmp kept. WAL §1 lines19–20. | **1** | Explicit, testable check set and failure transition; **BK-02**. |
| 4 | Restore procedure and destination safety | ADR §8: stop processes, confirm no active connection, side-file handling, then replacement/fsync and verification; **new pre-replacement validation** precedes any destructive replacement. §13 requires same `ResolvedDatabase`; ADR-064 D04/D05/D08/D12/D16/D19 supplies path/identity/fail-closed checks. WAL §2/§3. | **2** | Standard sequence and destination path safety are covered; the restoration requirement consumes the rest revalidation from v0.3.1. This does not cure the mechanism gap in §5. |
| 5 | Restore failure behavior and recovery | **v0.3.1 confirmed HD-02 requirement:** pre-restore original database must be preserved, must remain recoverable and must not be permanently lost even if post-replacement validation fails or restore crashes/interrupts (ADR §8/§13). **Mechanism is explicitly OPEN** (HD-02-M1..M6, §15): no preservation, staging, rollback, crash-state, retention, or spec-update mechanism is selected. | **Requirement 1; mechanism 4.** | Requirement is now mandatory and unambiguous. `os.replace(snapshot, db)` alone is explicitly not sufficient. The design is not implementation-complete until a Human decides the mechanism. |
| 6 | Source/destination identity and wrong-database overwrite protection | ADR §13 line: same `ResolvedDatabase`; ADR-064 D04 (TOCTOU), D05 (same path/lock source), D08 (immutable), D12 (regular file), D19 (identity/replacement). | **2** | No contradiction; path identity is supplied by ADR-064. |
| 7 | Lock acquisition, retention and release during backup and restore | **Backup:** ADR §8 + ISOLATION §1 OP-4/OP-5B and §2 order. **Restore:** ADR §8 says “停止协作进程（EX 锁）”, but no exact lock set, acquisition order, hold window, or release rule is specified. v0.3.1 keeps **HD-03 OPEN**. | **Backup: 2. Restore: 4.** | Restore lock lifecycle remains missing design work. |
| 8 | Atomicity and crash/interruption behavior | **Backup:** tmp → fsync → verify → `os.replace(tmp, final)`, failure keeps tmp; BK-04 backup interruption/disk full. **Restore:** v0.3.1 now sets the failure boundary (stop; no service; preserve all available evidence; original must remain recoverable and not permanently lost) but the mechanism is OPEN (HD-02-M3/M4). | **Backup: 1/2. Restore boundary: 1; mechanism: 4.** | The requirement is mandatory; no crash-state mechanism is invented. Current `os.replace` alone cannot be claimed as the guarantee. |
| 9 | Verification evidence and reporting | Checks named in WAL §1/§2; E-10 scenarios in WAL §4. ISOLATION §9 marks A1.2 evidence format OPEN; ADR §15 keeps **HD-04 OPEN**. | **4** | No backup/restore evidence schema. §6.1 fields are handle-Gate only and not reusable. |
| 10 | Fail-closed behavior when preconditions or verification fail | **Pre-replacement:** v0.3.1 makes it explicit: any pre-replacement validation failure must not replace the original; original stays. **Post-replacement:** confirmed requirement says stop, no service, preserve all available evidence, original remains recoverable and not permanently lost; mechanism is HD-02 OPEN. Backup failure prohibits migration (ADR §11/§12). | **Precheck/backup: 1/2. Post-replacement requirement: 1; mechanism: 4.** | The boundary is now consistent with the requirement, but the implementation mechanism for preservation/recovery is still missing. |
| 11 | Runtime business backup / user data export | ADR §10 expressly excludes it. | **5** | Not applicable. |

## v0.3.1 validation of the HD-02 revision

- **Pre-replacement ordering is explicit.** §8 adds a separate
  “恢复前预检” bullet before the restore bullet: validate snapshot integrity,
  foreign keys, head, table set, row counts, per-table row hash, audit chain
  **before any destructive replacement**; failure must not replace the
  original.
- **Requirement is mandatory, not a recommendation.** §8 and §13 use binding
  “must” language and the confirmed Human wording “must be preserved and
  must not be permanently lost”.
- **Failure boundary is unambiguous.** Pre-replacement failure → no replace;
  post-replacement failure/interruption → stop; no service; preserve all
  available evidence; original database remains recoverable and must not be
  permanently lost.
- **No mechanism is fabricated.** HD-02-M1..M6 are explicitly OPEN and the
  candidate says `os.replace` alone is not sufficient.
- **No contradiction with the candidate's own procedure.** The candidate
  adds prechecks before replacement and does not claim the old sequence alone
  fulfills HD-02; it turns the unresolved obligation into OPEN design work.
- **HD-03 and HD-04 remain OPEN** as required.
