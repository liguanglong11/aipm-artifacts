# HD-02 v0.5.1 — OPEN-Item Register

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

These are explicitly unresolved dependencies after accepting HD-02-M1..M6
and HD-02-O5-N1..N6. The accepted decisions do **not** close them; this
candidate does not invent answers. HD-02-O5 is accepted and is no longer an
OPEN design question, but HD-03 remains an availability blocker for its
automatic clean-shutdown reseal path. The register distinguishes review blockers from later implementation
choices without turning an open dependency into an implicit default.

| ID | Unresolved question | What is fixed by accepted decisions | What remains OPEN / required |
| --- | --- | --- | --- |
| **HD-03** | Lock design for restore and the **HD-03 Exclusive Reseal Window** | Every restore/reseal must obey the eventual lock decision; no lock type/order introduced. The required safety property (continuous exclusion from before final observation through fingerprint/publication/durability verification) is fixed by accepted O5-N3. | Lock set, acquisition order, ownership, lifecycle, timeout and legacy-CLI compatibility for restore and for the Exclusive Reseal Window; hold/release proof; **B03A proof/capability evidence** remains OPEN (what evidence suffices, who verifies it, and how it is retained). Must be decided by Human/governance; candidates do not solve it. Until it is implemented and verified, automatic reseal is unavailable. |
| **HD-04** | Recovery reporting and evidence schema | Required semantics: success/failure/interruption classification, composite fingerprint, state record, copy identity/time/source fingerprint/linked record, evidence preservation. | Field names, schema/serialization, storage location and report format, including B03A denial/no-effect evidence. §6.1 handle-Gate fields are not a generic restore-evidence schema. Must be decided; candidate does not define its own schema. |
| **HD-02-O1** | Bootstrap storage and trust mechanism | Durable positive Bootstrap record must exist before first restore-capable startup; missing/corrupt/absent record = UNRESOLVED; only positive clean records allow normal startup. | State storage medium, location, trust/provenance, protection, initialization authority, and how existing DBs are bootstrapped. No implicit "empty" baseline. |
| **HD-02-O2** | Exact sidecar quarantine and recovery mechanics | After checkpoint, verify WAL/SHM; quarantine residual sidecars rather than blind delete; old sidecar must not remain at canonical name; old WAL cannot associate with new DB. | Exact path naming, quarantine directory/namespace, relocation/rename sequence, identity metadata, crash handling during partial quarantine, and restore/recovery mechanics for quarantined sidecars. |
| **HD-02-O3** | Platform durability capability and failure behavior | Prefer macOS F_FULLFSYNC; do not silently downgrade durability requirements if unavailable; flush output + parent directory; any failure blocks. | Exact platform-capability detection, supported filesystem set, inability/unsupported behavior, explicit failure/block reporting, and whether/which approved exception process exists. |
| **HD-02-O4** | Remaining implementation-specific state questions | M3 requires pre-destructive state, phase outcome classification, durable recovery over crash/power loss/reboot, and successful clean states. | State record format/serialization, generation/ordering algorithm, exact fingerprint encoding, allowed automatic read-only validation scope, whether/how to return an UNRESOLVED state to clean; implementation file naming/IO mechanics. |
| **HD-02-O5 — ACCEPTED 2026-12-16, not an OPEN item** | Option B clean-shutdown baseline reseal (O5-N1..N6) | `NORMAL_SESSION_ACTIVE` before normal connection; continuous HD-03 Exclusive Reseal Window for cleanup reseal; strict `baseline_generation`; fail-closed UNRESOLVED; other mechanisms require new Human approval. | No open design question in O5 itself. Actual automatic reseal remains unavailable until HD-03 capability is implemented and verified. N5 and WAL/SHM checks are in ADR §8.2 and WAL §2.11–2.12. |
| **HD-02-O6** | Retention period and capacity parameters | No automatic deletion of the sole original copy; retain at least until restore completion + Human confirmation; no cleanup while UNRESOLVED; cleanup requires explicit Human authorization and sufficient-copy verification. | No fixed retention duration or capacity limit is established. Any future parameter remains a Human decision; no auto expiration is authorized by this candidate. |
| **Acceptance/A1-policy dependencies** | ADR-059 v0.5.1 and WAL 1.2.1 review status; A1.2/H-1..H-7; ISOLATION successor landing; Manifest update | A1 Plan says ADR 059/065 accepted before A1.2; the successor candidates remain NOT ACCEPTED/NOT EFFECTIVE; Manifest 1.2.7 unchanged. | Governance acceptance of the two successor candidates; A1.2 authorization; H-1..H-7; landing/Manifest update path. All remain external to this package. |

## Boundary summary

- **HD-03 and HD-04 remain OPEN.** B03A evidence capability is not defined. HD-02-O5 is accepted (2026-12-16) but its
  automatic reseal path is unavailable until the HD-03 Exclusive Reseal Window
  is implemented and verified.
- The accepted HD-02/O5 decisions establish the required outcomes, not the
  unresolved storage/trust/lock/evidence mechanics.
- No open item is converted into a default implementation or acceptance.
- This candidate is **READY FOR INDEPENDENT REVIEW** only in the review
  sense: the fixed decisions are traced, unresolved items are explicit, and
  no unverified operational claims are made. It is **NOT READY to implement**
  until the applicable dependencies and A1 gates are resolved; A1.2 stays
  NOT READY / NOT AUTHORIZED.
