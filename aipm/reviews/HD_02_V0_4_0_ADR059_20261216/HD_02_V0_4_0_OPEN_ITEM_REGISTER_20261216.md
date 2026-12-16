# HD-02 v0.4.0 — OPEN-Item Register

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

These are explicitly unresolved dependencies after accepting HD-02-M1..M6.
The accepted decisions do **not** close them; this candidate does not invent
answers. The register distinguishes review blockers from later implementation
choices without turning an open dependency into an implicit default.

| ID | Unresolved question | What is fixed by accepted decisions | What remains OPEN / required |
| --- | --- | --- | --- |
| **HD-03** | Restore lock set, acquisition order, lifecycle, ownership and release rules | Every restore operation must obey the eventual lock decision; no new lock type/order introduced; general legacy→db/OP-ISO order unchanged. | Exact lock set/order for preflight snapshot validation, original copy creation, checkpoint, sidecar quarantine, replacement, post-validation, rollback, recovery and startup pre-open ledger access. Must be decided by Human/governance; candidates assume it, do not solve it. |
| **HD-04** | Recovery reporting and evidence schema | Required semantics: success/failure/interruption classification, composite fingerprint, state record, copy identity/time/source fingerprint/linked record, evidence preservation. | Field names, schema/serialization, storage location and report format. §6.1 handle-Gate fields are not a generic restore-evidence schema. Must be decided; candidate does not define its own schema. |
| **HD-02-O1** | Bootstrap storage and trust mechanism | Durable positive Bootstrap record must exist before first restore-capable startup; missing/corrupt/absent record = UNRESOLVED; only positive clean records allow normal startup. | State storage medium, location, trust/provenance, protection, initialization authority, and how existing DBs are bootstrapped. No implicit "empty" baseline. |
| **HD-02-O2** | Exact sidecar quarantine and recovery mechanics | After checkpoint, verify WAL/SHM; quarantine residual sidecars rather than blind delete; old sidecar must not remain at canonical name; old WAL cannot associate with new DB. | Exact path naming, quarantine directory/namespace, relocation/rename sequence, identity metadata, crash handling during partial quarantine, and restore/recovery mechanics for quarantined sidecars. |
| **HD-02-O3** | Platform durability capability and failure behavior | Prefer macOS F_FULLFSYNC; do not silently downgrade durability requirements if unavailable; flush output + parent directory; any failure blocks. | Exact platform-capability detection, supported filesystem set, inability/unsupported behavior, explicit failure/block reporting, and whether/which approved exception process exists. |
| **HD-02-O4** | Remaining implementation-specific state questions | M3 requires pre-destructive state, phase outcome classification, durable recovery over crash/power loss/reboot, and successful clean states. | State record format/serialization, generation/ordering algorithm, exact fingerprint encoding, allowed automatic read-only validation scope, whether/how to return an UNRESOLVED state to clean; implementation file naming/IO mechanics. |
| **HD-02-O5** | How the clean-baseline composite fingerprint advances after ordinary non-restore writes | Startup requires matching composite fingerprint; only verified `CLEAN_NEVER_RESTORED`/`CLEAN_AFTER_RESTORE` allow normal startup. | How daily application writes legitimately change the current fingerprint and when the `CLEAN_*` baseline is updated without weakening bootstrapping evidence. Until resolved, a mismatch is UNRESOLVED and blocks; no implicit comparison waiver. |
| **HD-02-O6** | Retention period and capacity parameters | No automatic deletion of the sole original copy; retain at least until restore completion + Human confirmation; no cleanup while UNRESOLVED; cleanup requires explicit Human authorization and sufficient-copy verification. | No fixed retention duration or capacity limit is established. Any future parameter remains a Human decision; no auto expiration is authorized by this candidate. |
| **Acceptance/A1-policy dependencies** | ADR-059 v0.4.0 and WAL 1.1.0 review status; A1.2/H-1..H-7; ISOLATION successor landing; Manifest update | A1 Plan says ADR 059/065 accepted before A1.2; ADR-059 and WAL candidates remain NOT ACCEPTED/NOT EFFECTIVE; Manifest 1.2.7 unchanged. | Governance acceptance of the two candidates; A1.2 authorization; H-1..H-7; landing/Manifest update path. All remain external to this package. |

## Boundary summary

- **HD-03 and HD-04 remain OPEN.**
- The accepted HD-02 decisions establish the required outcomes, not the
  unresolved storage/trust/lock/evidence mechanics.
- No open item is converted into a default implementation or acceptance.
- This candidate is **READY FOR INDEPENDENT REVIEW** only in the review
  sense: the fixed decisions are traced, unresolved items are explicit, and
  no unverified operational claims are made. It is **NOT READY to implement**
  until the applicable dependencies and A1 gates are resolved; A1.2 stays
  NOT READY / NOT AUTHORIZED.
