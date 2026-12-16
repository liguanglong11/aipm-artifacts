# HD-02 v0.5.0 — Restore State-Machine Model and Clean-Session Lifecycle

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

Conceptual model integrating the 2026-12-16 Human-accepted HD-02-M1..M6
and HD-02-O5-N1..N6 (Option B). Normative decision clauses are in ADR-059
v0.5.0 §8.1–§8.2; the binding procedure and state vocabulary are in
WAL_BACKUP_SPEC 1.2.0-review-candidate §2. This supporting diagram does not
itself create implementation authorization.

## 1. Startup invariant

Normal startup requires **all** of:

1. a valid durable positive **Bootstrap record**;
2. a valid, complete, contiguous current restore record;
3. the state is exactly `CLEAN_NEVER_RESTORED` or `CLEAN_AFTER_RESTORE`;
4. `baseline_generation` is the valid contiguous current value for this
   `database_lineage_id`, and `state_record_sequence` is valid; and
5. the current **composite fingerprint** matches: canonical main-DB
   SHA-256 **plus** actual sidecar state (`-wal` presence/size/digest where
   present; `-shm` presence/identity metadata).

Missing, corrupt, partial or non-contiguous record, invalid/discontinuous
generation, unknown state, missing Bootstrap, or fingerprint mismatch =
**UNRESOLVED → block service startup**. A durable `NORMAL_SESSION_ACTIVE`
record at startup is also UNRESOLVED for startup and is never a clean state.
Absence is not evidence that a restore never started. Main-DB hash alone is
never sufficient while WAL may exist.

## 2. Main success path

```mermaid
stateDiagram-v2
    [*] --> CLEAN_NEVER_RESTORED: durable positive Bootstrap record
    CLEAN_NEVER_RESTORED --> INTENT: authorized restore; persist intent first
    INTENT --> RESTORE_SNAPSHOT_VALIDATED: preflight passes
    RESTORE_SNAPSHOT_VALIDATED --> PRESERVING_ORIGINAL: backup copy in progress
    PRESERVING_ORIGINAL --> ORIGINAL_PRESERVED: validated + durable
    ORIGINAL_PRESERVED --> WAL_CHECKPOINTING: checkpoint intent persisted
    WAL_CHECKPOINTING --> WAL_CHECKPOINTED: complete checkpoint + new fingerprint
    WAL_CHECKPOINTED --> WAL_SIDECAR_QUARANTINING: quarantine intent persisted
    WAL_SIDECAR_QUARANTINING --> WAL_SIDECARS_QUARANTINED: old sidecars out of canonical path
    WAL_SIDECARS_QUARANTINED --> REPLACING: persist intent; os.replace
    REPLACING --> REPLACED_UNVALIDATED: directory flushed
    REPLACED_UNVALIDATED --> VALIDATED: full post-replace validation passes
    VALIDATED --> CLEAN_AFTER_RESTORE: Runtime Gate passes
    CLEAN_AFTER_RESTORE --> INTENT: later authorized restore (new cycle)
    REPLACED_UNVALIDATED --> UNRESOLVED: validation fails
    VALIDATED --> UNRESOLVED: Gate fails
    UNRESOLVED --> ROLLBACK_AUTHORIZED: separate explicit Human approval only
    ROLLBACK_AUTHORIZED --> ROLLBACK_SAFETY_COPY: new safety copy in progress
    ROLLBACK_SAFETY_COPY --> ROLLBACK_IN_PROGRESS: safety copy validated + durable
    ROLLBACK_SAFETY_COPY --> UNRESOLVED: safety cannot be established
```

Any state not shown, any missing/corrupt record, and any fingerprint mismatch
is UNRESOLVED. A failure or interruption in any in-progress state is an
explicit failure/interruption classification and blocks normal startup; it is
not a clean terminal state. `VALIDATED` is not eligible for normal startup —
the Runtime Gate must pass first and `CLEAN_AFTER_RESTORE` must be recorded.

## 2.1 Clean-session lifecycle — accepted HD-02-O5 Option B

```mermaid
stateDiagram-v2
    CLEAN_NEVER_RESTORED --> NORMAL_SESSION_ACTIVE: verify clean; persist active before DB connection
    CLEAN_AFTER_RESTORE --> NORMAL_SESSION_ACTIVE: verify clean; persist active before DB connection
    NORMAL_SESSION_ACTIVE --> CLEAN_NEVER_RESTORED: qualified clean shutdown; same class; generation +1
    NORMAL_SESSION_ACTIVE --> CLEAN_AFTER_RESTORE: qualified clean shutdown; same class; generation +1
    NORMAL_SESSION_ACTIVE --> UNRESOLVED: crash, unclean/ambiguous shutdown, failed or unverified clean record
```

- Normal startup itself still starts only from a positively verified
  `CLEAN_NEVER_RESTORED` or `CLEAN_AFTER_RESTORE`. Before opening a normal
  service connection, persist `NORMAL_SESSION_ACTIVE`; it never permits
  normal startup and no clean-baseline match is claimed while active.
- A normal write or checkpoint does not form a clean reseal. A clean baseline
  may advance only at a certified quiescent clean shutdown in the continuous
  HD-03 Exclusive Reseal Window (ADR v0.5.0 O5-N3; WAL 1.2.0 §2.12): all
  writers stopped; all SQLite connections closed; no other process/code path
  can open a connection or change DB/WAL/SHM; final actual main/WAL/SHM
  state observed; full composite fingerprint computed; next clean record
  published; and durability verified before exclusion release.
- A qualified clean shutdown returns to the same clean class with
  `baseline_generation` +1 in the same immutable `database_lineage_id`.
  Bootstrap creates generation 1. Each successful clean-shutdown reseal and
  each successful restore clean completion increments exactly once; it is
  strictly contiguous and never reset/reused/decremented. Generation is not
  content proof: the full composite fingerprint must still match.
- If HD-03 cannot guarantee the Exclusive Reseal Window, automatic reseal is
  unavailable. Any crash, power loss, failed/ambiguous shutdown, missing or
  corrupt/non-contiguous record, exclusion loss/uncertainty, or fingerprint
  mismatch classifies startup as UNRESOLVED and blocks; no automatic
  recovery, automatic reseal or automatic rollback is permitted.
- HD-03 lock set, acquisition order, ownership, lifecycle, timeout and
  legacy-CLI compatibility remain OPEN; this model invents no lock protocol.

## 3. Phase state and permitted startup

| State | Meaning | Normal startup? |
| --- | --- | --- |
| `CLEAN_NEVER_RESTORED` | Positive Bootstrap/current record; no restore started | **Yes** after record + fingerprint verification |
| `CLEAN_AFTER_RESTORE` | Post-validation and Runtime Gate passed | **Yes** after record + fingerprint verification |
| `NORMAL_SESSION_ACTIVE` | Clean startup verified; normal service active; no clean-baseline claim | **No** — a durable active record at startup is UNRESOLVED |
| `INTENT` | Durable restore start recorded | No |
| `RESTORE_SNAPSHOT_VALIDATED` | Restore snapshot preflight passed | No |
| `PRESERVING_ORIGINAL` | Creating/validating the original preservation copy | No |
| `ORIGINAL_PRESERVED` | Copy validated, flushed and durable | No |
| `WAL_CHECKPOINTING` | Checkpoint intent/operation in flight | No |
| `WAL_CHECKPOINTED` | Complete checkpoint; changed main fingerprint recorded | No |
| `WAL_SIDECAR_QUARANTINING` | Old WAL/SHM quarantine in progress | No |
| `WAL_SIDECARS_QUARANTINED` | Canonical path proven clear of old sidecars | No |
| `REPLACING` | Replacement intent recorded | No |
| `REPLACED_UNVALIDATED` | Replacement returned; validation not yet passed | No |
| `VALIDATED` | Post-replacement validation passed; Gate pending | No |
| `ROLLBACK_AUTHORIZED` | Separate explicit Human rollback approval recorded | No |
| `ROLLBACK_SAFETY_COPY` | New safety copy being created/validated | No |
| `ROLLBACK_IN_PROGRESS` | Authorized rollback in progress | No |
| `UNRESOLVED` | Missing/corrupt/incomplete state, fingerprint mismatch, failure or interruption | **No — block** |

## 4. Transition rules and crash interpretation

- **Persist state before every destructive operation.** Each phase records an
  outcome classification: **SUCCESS**, **FAILURE**, or **INTERRUPTION**.
  Absence of a success record after entering an in-progress phase is
  INTERRUPTION, not success.
- Any failure/interruption, including process crash, power loss or reboot,
  is classified at startup using durable state. There is no volatile-only
  assumption.
- If a crash occurs after the complete checkpoint changed the main-file
  SHA-256 but before the new post-checkpoint composite fingerprint is
  recorded, the old fingerprint is not valid: classification is UNRESOLVED.
- Any old `-wal`/`-shm` must not remain at the canonical path before
  replacement. A new WAL/SHM created after installing the new DB is a new
  lifecycle, not the old file reused.
- **No automatic rollback.** Post-restore validation failure: stop service,
  preserve evidence, enter UNRESOLVED. Rollback requires separate explicit
  Human approval under M4, plus a new validated safety copy; if safety cannot
  be established, rollback is prohibited.
- **Accepted O5 clean-session additions.** A clean-shutdown reseal is not a
  restore or rollback and may not overwrite the original preservation copy.
  It requires the continuous HD-03 Exclusive Reseal Window and the exact
  generation rule in WAL 1.2.0 §2.11. Without that capability it is unavailable.
- Never overwrite the original preservation copy. A failed/interrupted
  restore must not start service or overwrite it.
- No cleanup of related copies/sidecars/evidence while UNRESOLVED; never
  automatically delete the sole original preservation copy.

## 5. Resolution / retry notes

Returning an UNRESOLVED state to a clean state requires a positively verified
authorized procedure; "retry" is not a bypass. The exact procedure mechanics
and any automatic read-only validation/retry scope are OPEN (HD-02-O4) and
must not weaken M4 authority. State storage medium and trust mechanism are
OPEN (HD-02-O1); accepted HD-02-O5 clean-session policy is in ADR v0.5.0 §8.2
and WAL 1.2.0 §2.11–2.12, but the HD-03 Exclusive Reseal Window capability
remains OPEN and blocks automatic reseal. Lock lifecycle and evidence schema
remain HD-03/HD-04 OPEN.

For the detailed state/crash rows see
`HD_02_V0_5_0_CRASH_POINT_FAILURE_MODE_MATRIX_20261216.md`.
