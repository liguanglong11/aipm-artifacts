# HD-02 v0.4.0 — Crash-Point and Failure-Mode Matrix

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

Conceptual companion to the accepted HD-02-M1..M6 and the state vocabulary in
`HD_02_V0_4_0_STATE_MACHINE_20261216.md` / WAL_BACKUP_SPEC 1.1.0 §2.9.
All rows are **unexecuted** design cases, not evidence of tests.

## 1. Startup classification

Startup reads the Bootstrap/state record before opening a normal SQLite
connection. Normal service is allowed **only** for positively verified
`CLEAN_NEVER_RESTORED` or `CLEAN_AFTER_RESTORE` with matching composite
fingerprint (canonical main DB SHA-256 + actual WAL/SHM state).

- `UNRESOLVED` includes missing Bootstrap, missing/corrupt/partial/
  non-contiguous record, unknown state, a failure/interruption outcome, and
  any fingerprint mismatch. It blocks startup.
- Absence is never a default clean state. Main-DB hash alone is not a
  sufficient classification while WAL may exist.
- No cleanup of copies/sidecars/evidence is allowed while UNRESOLVED.
- `VALIDATED` (post validation pass, Gate pending) does not permit normal
  startup.

## 2. Phase crash/failure matrix

| Phase / crash point | Durable state at crash | Possible observation after restart | Classification / action |
| --- | --- | --- | --- |
| Before any valid Bootstrap record | none / invalid | Any DB state | **UNRESOLVED — block**; cannot prove never-started; no automatic bootstrap |
| After valid Bootstrap, before restore | `CLEAN_NEVER_RESTORED` | Matching clean fingerprint | Normal Gate may be attempted after re-verification |
| After `INTENT` before snapshot validation | `INTENT` | Original untouched | **Block**; read-only preflight may only proceed in authorized flow |
| During restore-snapshot preflight | `INTENT` | Original untouched | Failure/interruption → UNRESOLVED; **no replacement** |
| During original preservation copy creation | `PRESERVING_ORIGINAL` | Original at DB path; partial temp may exist | **Block**; unverified copy is not anchor; no checkpoint/replacement |
| After copy validation/flush but before durable success record | `PRESERVING_ORIGINAL` | Old DB + possible unrecorded copy | UNRESOLVED; do not rely on unrecorded copy |
| After durable `ORIGINAL_PRESERVED` | `ORIGINAL_PRESERVED` | Original + anchor | Block; pre-replacement continue only in authorized flow |
| During original checkpoint | `WAL_CHECKPOINTING` | Main file may be changed by checkpoint; WAL state may differ | **UNRESOLVED/BLOCK**; old fingerprint no longer presumed valid; use anchor |
| Checkpoint failure/busy or sidecar validation failure | `WAL_CHECKPOINTING` | Checkpoint/sidecar unclear | Block; **no replacement** (M2.8); preserve anchor |
| After successful checkpoint, before new fingerprint record | `WAL_CHECKPOINTING` | Main SHA-256 changed; sidecar state may vary | **UNRESOLVED**; do not apply old hash |
| During WAL/SHM quarantine | `WAL_SIDECAR_QUARANTINING` | Sidecars may be present, absent or partially moved | **UNRESOLVED/BLOCK**; inspect record/fingerprint; never blind-delete; anchor remains |
| After quarantine, before durable success record | `WAL_SIDECAR_QUARANTINING` | Canonical path may be clear | UNRESOLVED until state and observation reconcile |
| After `WAL_SIDECARS_QUARANTINED` before/during replace | `REPLACING` | Main file old or new; anchor exists | Composite fingerprint classifies old/new; unexpected sidecar or neither → UNRESOLVED; block |
| After replace + dir sync, before post-validation | `REPLACED_UNVALIDATED` | Candidate DB; anchor | Block; only validation path may open it; no service |
| During post-replacement validation | `REPLACED_UNVALIDATED` | Candidate; anchor | Revalidate; pass → VALIDATED; fail → UNRESOLVED |
| Post-replacement validation failure | `REPLACED_UNVALIDATED` → **UNRESOLVED** | Candidate may be bad; original anchor remains | **Stop service; preserve evidence; UNRESOLVED**; no automatic rollback (M4.1–M4.2) |
| After validation pass but before `VALIDATED` record | `REPLACED_UNVALIDATED` | Candidate; anchor | UNRESOLVED; repeat allowed read-only verification, do not assume success |
| After `VALIDATED` before Gate / CLEAN_AFTER_RESTORE | `VALIDATED` | Candidate; anchor | Re-run required Gate; failure → UNRESOLVED; no service while unresolved |
| During Human-authorized rollback | `ROLLBACK_AUTHORIZED` / `ROLLBACK_SAFETY_COPY` / `ROLLBACK_IN_PROGRESS` | Old anchor; failed evidence; safety copy may be partial | Block; safety must be validated durable before destructive rollback; never overwrite original copy; no automatic action |
| Cleanup attempt while UNRESOLVED | any blocked state | Evidence/copies may remain | **Prohibited**; preserve all copies/sidecars/evidence; no cleanup (M5.3) |
| Audit evidence/state missing or record non-contiguous | any | Cannot prove current classification | **UNRESOLVED — block** |

## 3. Cross-phase failure modes

| Failure | Required handling |
| --- | --- |
| Disk full during preservation copy | No checkpoint/replacement; flag UNRESOLVED; original stays; never downgrade to file copy |
| Preservation/checkpoint/sidecar validation fails | Blocks replacement (M2.8) |
| Last-close auto deletion of `-wal/-shm` does not happen | Actual sidecars must be observed; quarantine residuals before replacement |
| Unexpected old `-wal` beside candidate/new DB | Treat as UNRESOLVED; never open normal service; possible old-WAL association is prohibited |
| Main-DB hash matches but sidecar fingerprint differs | Not a match; UNRESOLVED |
| Checkpoint changes main hash before new record | UNRESOLVED; no old-hash assumption |
| Process crash / power loss / reboot during any phase | Use durable record; failure/interruption classification; block if in-progress/ambiguous |
| Bootstrap/state record deleted or corrupted | UNRESOLVED; absent record does not mean never restarted |
| `CLEAN_AFTER_RESTORE` record exists but fingerprint differs | Block as UNRESOLVED; baseline advancement after ordinary writes is HD-02-O5 OPEN |
| Rollback requested without separate Human approval | **Prohibited** |
| Rollback safety copy cannot be created/validated | **Prohibit rollback**; require Human handling |
| Original preservation copy would be overwritten | Prohibited; always new path for any new copy |
| Cleanup while UNRESOLVED or without sufficient-copy verification/Human authorization | **Prohibited** |
| Existing E-10 or HD-02 acceptance point not executed | No pass claim; remains unverified |

## 4. Traceability

Mandatory safety checks 1–12 map to clause IDs in
`HD_02_M1_M6_TRACEABILITY_MATRIX_20261216.md` §B. State and clause IDs are
also in ADR-059 v0.4.0 §8.1. This matrix is illustrative decision support, not
a normative substitute for WAL_BACKUP_SPEC 1.1.0.
