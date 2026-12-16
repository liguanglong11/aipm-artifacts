# HD-02 v0.5.1 — Crash-Point and Failure-Mode Matrix

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

Conceptual companion to the accepted HD-02-M1..M6 and HD-02-O5-N1..N6 and
the state vocabulary in `HD_02_V0_5_0_STATE_MACHINE_20261216.md` /
WAL_BACKUP_SPEC 1.2.1 §2.9, §2.11–2.12. All rows are **unexecuted** design
cases, not evidence of tests.

## 1. Startup classification

Startup reads the Bootstrap/state record before opening a normal SQLite
connection. Normal service is allowed **only** for positively verified
`CLEAN_NEVER_RESTORED` or `CLEAN_AFTER_RESTORE` with matching composite
fingerprint (canonical main DB SHA-256 + actual WAL/SHM state) and a valid
contiguous `baseline_generation`/`state_record_sequence`.

- `UNRESOLVED` includes missing Bootstrap, missing/corrupt/partial/
  non-contiguous record, unknown state, invalid/duplicate/stale generation,
  a failure/interruption outcome, and any fingerprint mismatch. It blocks startup.
- A durable `NORMAL_SESSION_ACTIVE` record at startup is classified UNRESOLVED
  and is never normal-startup authority.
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
| `CLEAN_AFTER_RESTORE` record exists but fingerprint differs | Block as UNRESOLVED; no automatic baseline advancement. Only the accepted HD-02-O5 clean-shutdown path may advance the clean baseline; a mismatch still blocks |
| Rollback requested without separate Human approval | **Prohibited** |
| Rollback safety copy cannot be created/validated | **Prohibit rollback**; require Human handling |
| Original preservation copy would be overwritten | Prohibited; always new path for any new copy |
| Cleanup while UNRESOLVED or without sufficient-copy verification/Human authorization | **Prohibited** |
| Existing E-10 or HD-02 acceptance point not executed | No pass claim; remains unverified |

## 4. Accepted HD-02-O5 cases (incorporated by reference)

The accepted O5 clean-session cases apply unchanged and are fully enumerated
in the integrated copy at **`aipm/reviews/HD_02_O5_ACCEPTED_POLICY_P1_FIX_20261216/HD_02_O5_CRASH_POINT_MATRIX_20261216.md` §2.1** (source commit `bc58b1164441205b5dae5cc5d20c02d647b92a3a`; SHA-256 `df127adc710794a0729b9bcfb129f7cbf32520c74d3316b66c6430cf84d5c064`; byte-identical to the reviewed R2 matrix with the R2-B03A row repair retained). They are Option B rows with explicit
durable-state, restart-knowledge, startup, reseal and Human-intervention
columns:

R2-B01, R2-B02, R2-B03A, R2-B03B, R2-B04, R2-B05, R2-B06, R2-B07, R2-B08,
R2-B09, R2-B10, R2-B11, R2-B12, R2-B13.

Required distinctions remain: a successfully denied open attempt with proven
no effect (R2-B03A) does not itself publish a clean baseline; an actual open
or uncertainty (R2-B03B) is UNRESOLVED; lost/unavailable HD-03 capability
(R2-B11) blocks. R2-B08 may allow normal startup only after re-verification
and Gates; it does not authorize a new reseal. The current authoritative
Option B matrix for the accepted O5 policy is that §2.1 set; no second
conflicting matrix is created here.


### 4.1 B03A evidence boundary (P1 clarification)

A B03A denial/no-effect conclusion requires an independently verifiable,
retained and traceable record proving: (i) the open attempt actually occurred
and was denied by the HD-03 exclusion; (ii) the HD-03 exclusion continuously
covered the relevant operation window from before final state observation
through fingerprint calculation, state-record publication and durability
verification; and (iii) the attempt produced no change to DB, WAL or SHM.
The detailed evidence mechanism is not defined here and remains OPEN (HD-03
proof/capability evidence; HD-04 evidence/report schema). If HD-03 or HD-04
is not implemented or verified, or the required evidence capability is not
established, denial/no-effect is not proven and B03A may not be used. B03A
is not an independent exception to the HD-03 Exclusive Reseal Window and
does not authorize normal startup.

## 5. Traceability

Mandatory safety checks 1–12 map to clause IDs in
`HD_02_M1_M6_TRACEABILITY_MATRIX_20261216.md` §B. State and clause IDs are
also in ADR-059 v0.5.1 §8.1–8.2. This matrix is illustrative decision support,
not a normative substitute for WAL_BACKUP_SPEC 1.2.1.
