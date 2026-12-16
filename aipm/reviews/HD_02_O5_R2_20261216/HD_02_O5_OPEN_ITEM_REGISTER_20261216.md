# HD-02-O5 R2 — OPEN-Item Register

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

This R2 update preserves the predecessor O5 package's open items. It adds the
HD-03 Exclusive Reseal Window dependency and states the exact O5-N5 proposal.
Nothing here is accepted unless explicitly recorded by Human.

| ID | Status | What is fixed/proposed | What remains OPEN / blocking |
| --- | --- | --- | --- |
| **HD-03** | **OPEN** | O5-N3 requires the safety property in `HD_02_O5_R2_HD03_EXCLUSIVITY_DEPENDENCY_20261216.md`: continuously held exclusion from before final state observation through durable clean-record verification; no new connection by another process/code path; release only after verification. | Lock set; acquisition order; lifecycle/hold points; ownership; release; timeout/failure behavior; legacy CLI/direct access/read-only coverage; doctor boundary; handoff; the proof/capability itself. No lock design is chosen. **Without this capability, clean-shutdown resealing is unavailable**, state remains ACTIVE/UNRESOLVED, and startup stays blocked. |
| **HD-04** | **OPEN** | Composite fingerprint/state-record semantics must be expressible (not a schema). | Reporting/evidence field schema, state serialization and any generation serialization; cannot be defined by this research. |
| **HD-02-O1** | **OPEN** | Bootstrap record must identify the lineage/boot; positive evidence required. | Storage/trust medium, provenance, protection, initial Bootstrap authority. The R2 generation ids are semantic only, not a chosen format. |
| **HD-02-O2** | **OPEN** | Accepted M2 rules for verify/quarantine sidecars remain; no blind deletion. | Exact sidecar quarantine path/naming/relocation/recovery mechanics. |
| **HD-02-O3** | **OPEN** | Durability order and no silent downgrade remain. | Platform capability detection, supported filesystems, exact failure behavior and exceptions. |
| **HD-02-O4** | **OPEN** | Semantic state names/sequence model are proposed. | State record format, serialization, generation encoding, ordering implementation, naming/IO mechanics; automatic read-only validation scope. |
| **HD-02-O5** | **OPEN — Human decision required** | Recommended Option B; R2 clarifies O5-N5 definition and HD-03 precondition. | Acceptance of O5-N1..O5-N6 remains pending. Without that acceptance, baseline advancement is not authorized. |
| **HD-02-O6** | **OPEN** | M5 no-auto-delete / Human-cleanup boundaries unchanged. | No fixed retention duration or capacity limit is established. |
| **O5 evidence** | **NOT EXECUTED** | No source of operational validation. | E-10, HD-02 acceptance points, BK-01..06, LL; all unexecuted. Validation is documentation-only. |
| **A1/acceptance dependencies** | **OPEN/blocked** | ADR-059 v0.4.0 and WAL 1.1.0 candidates are NOT ACCEPTED; A1.2 NOT READY / NOT AUTHORIZED. | Governance acceptance, A1.2 authorization, H-1..H-7, ISOLATION candidate landing and Manifest update paths. |

## Revocation of reseal availability

Even if O5-N1..N6 are later accepted, clean-shutdown resealing must remain
unavailable whenever HD-03 cannot guarantee the Required Property in the R2
HD-03 clarification. On loss of capability during the window: don't publish;
state stays ACTIVE/UNRESOLVED; startup stays blocked.
