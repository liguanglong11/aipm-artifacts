# HD-02 — Human-Accepted Decisions Record (M1–M6)

> **HUMAN-ACCEPTED DECISION INPUT — recorded 2026-12-16 — NOT AN ADR ACCEPTANCE, NOT A LANDED SPEC**

Source: Human decision input in the HD-02 decisions-integration task, dated
2026-12-16 (Asia/Shanghai). This is a transcription and traceability source,
not a new decision and not an effective Manifest/baseline change.

**Status:** All six HD-02 decisions (M1–M6) were explicitly accepted by the
Human on 2026-12-16. This acceptance is separate from, and does not constitute,
acceptance of ADR-M2-059 v0.4.0 or the WAL_BACKUP_SPEC 1.1.0 candidate.

## HD-02-M1 — Preservation scope

- Require complete logical-state preservation.
- All committed transactions must be recoverable, including transactions still in WAL.
- A validated SQLite logical-consistent snapshot is sufficient.
- Byte-for-byte original database identity and deleted-page forensic recovery are not required.

## HD-02-M2 — Preservation and Durability

- Use SQLite Online Backup API.
- Create a separate new preservation file; never overwrite an existing preservation copy.
- Validate using integrity_check, foreign_key_check, database head, table set, row counts, per-table hashes and audit chain.
- Flush completed output and sync its parent directory.
- Prefer macOS F_FULLFSYNC. Do not silently downgrade durability requirements if unavailable.
- Only after the preservation copy is confirmed durable may the original database be checkpointed.
- After checkpoint, verify WAL/SHM and quarantine residual sidecars rather than blindly deleting them.
- Any preservation, checkpoint or sidecar validation failure blocks replacement.
- Never overwrite the original preservation copy. Before rollback, create and validate a new safety copy.

## HD-02-M3 — Restore State Machine and Startup Safety

- Require a durable positive Bootstrap record before first restore-capable startup.
- Persist state before every destructive operation.
- Every phase must have explicit success, failure and interruption classification.
- Missing, corrupt, partial, non-contiguous state or fingerprint mismatch means UNRESOLVED and blocks service startup.
- Only positively verified CLEAN_NEVER_RESTORED or CLEAN_AFTER_RESTORE permits normal startup.
- Failed/interrupted restore must not start the service or overwrite the original preservation copy.
- Cover process crash, power loss and reboot recovery.
- State storage medium and implementation mechanism remain OPEN.

## HD-02-M4 — Rollback and Recovery Authority

- No automatic rollback.
- Post-restore validation failure means stop service, preserve evidence and enter UNRESOLVED.
- Rollback requires separate, explicit Human approval; restore authorization does not imply rollback authorization.
- Before rollback, create and validate a new safety copy.
- Never overwrite the original pre-restore preservation copy.
- If rollback safety cannot be established, prohibit rollback and require Human handling.

## HD-02-M5 — Retention and Cleanup

- Retain the original preservation copy at least until restore completion and Human confirmation.
- Never automatically delete the sole original preservation copy.
- No cleanup of related copies, sidecars or evidence while UNRESOLVED.
- Each copy/evidence item needs independent identity, creation time, source fingerprint and linked restore record.
- Cleanup requires explicit Human authorization and prior verification that sufficient recoverable copies remain.
- No fixed retention duration or capacity limit is established at this time.

## HD-02-M6 — WAL_BACKUP_SPEC Alignment

- Integrate M1–M5 into the WAL_BACKUP_SPEC successor.
- Align terminology and references with ADR-059, ISOLATION and the A1 Plan.
- Keep undecided implementation details explicitly OPEN.
- Do not invent normative decisions for unresolved matters.

## Traceability note

The accepted bullets above are mapped one-for-one to the candidate ADR
clauses and WAL successor sections in
`HD_02_M1_M6_TRACEABILITY_MATRIX_20261216.md`. Acceptance does not authorize
implementation, A1.2, acceptance of either candidate, or any landing.
