# HD-02-O5 Focused Technical Research — Clean-Baseline Fingerprint Advancement

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

**Recommendation: READY FOR INDEPENDENT REVIEW** at documentation level only.

**R2 minimal clarification (2026-12-16):** adds O5-N5 baseline-generation
semantics, the HD-03 Exclusive Reseal Window precondition, and a WAL/sidecar
recheck. It supersedes the earlier simplifications only where noted; it opens
no new accepted decision.

## Recommended answer

Adopt **Option B — clean-shutdown baseline reseal with a pre-write
active-session barrier**:

- A verified `CLEAN_NEVER_RESTORED` or `CLEAN_AFTER_RESTORE` is a *sealed*
  state. Before opening a normal DB connection, durably record
  `NORMAL_SESSION_ACTIVE`; ordinary writes then run without any clean-fingerprint
  claim.
- On a controlled shutdown (writers stopped, all connections closed, **the
  HD-03 Exclusive Reseal Window held continuously from before final state
  observation through durable verification**, actual main/WAL/SHM state
  observed and fingerprinted), record a new clean baseline of the same class
  with baseline generation +1. If HD-03 cannot guarantee that property,
  resealing is unavailable and startup remains blocked.
- Any crash, power loss, failed shutdown, missing/corrupt record or mismatch
  leaves the state active/UNRESOLVED and blocks startup. No automatic reseal,
  recovery or rollback.

This is a **new decision requiring Human approval**. It does not edit the
accepted M3 requirements. If not approved, O5 remains OPEN and the existing
fail-closed behavior applies: a legitimate write that invalidates the sealed
fingerprint causes the next startup to block.

## Artifacts

- `HD_02_O5_TECHNICAL_DECISION_REPORT_20261216.md` — main research report, options and recommendation.
- `HD_02_O5_CRASH_POINT_MATRIX_20261216.md` — crash-point matrix for A, B, C (conditional), D.
- `HD_02_O5_ADR_WAL_CHANGE_PROPOSAL_20261216.md` — exact proposed ADR/WAL clauses if Option B accepted; not applied.
- `HD_02_O5_NEW_DECISIONS_AND_TRACEABILITY_20261216.md` — accepted constraints vs new decisions.
- `HD_02_O5_SOURCE_REFERENCES_20261216.md` — official SQLite references and documentation-vs-engineering labels.
- `HD_02_O5_SOURCE_MANIFEST_20261216.md` — input hashes and branch anchors.
- `HD_02_O5_VALIDATION_AND_LIMITATIONS_20261216.md` — document-only validation and limits.
- `HD_02_O5_R2_N5_GENERATION_SEMANTICS_20261216.md` — R2 definition of baseline generation.
- `HD_02_O5_R2_HD03_EXCLUSIVITY_DEPENDENCY_20261216.md` — R2 safety-property and HD-03 dependency.
- `HD_02_O5_R2_WAL_SIDECAR_CONSISTENCY_20261216.md` — R2 WAL/sidecar recheck.
- `HD_02_O5_OPEN_ITEM_REGISTER_20261216.md` — R2 open items.
- `HD_02_O5_R2_CORRECTION_SUMMARY_20261216.md` and `HD_02_O5_R2_CORRECTIONS.diff` — R2 summary and exact diff.

## Options in brief

- **A — per-commit external reseal:** safe with an active barrier but hashes
  the whole DB per commit; operationally impractical.
- **B — clean-shutdown reseal:** recommended. Costs one hash at clean shutdown
  and next startup; crash blocks.
- **C — transactional generation/epoch:** atomic for its in-DB marker, but a
  generation is not a content fingerprint; requires new Human proof definition.
- **D — manual baseline reseal at clean shutdown:** safe fallback; operator
  burden.
- Built-in SQLite counters (`data_version`, file change counter,
  `schema_version`, WAL-index `iChange`) are rejected as durable substitutes.
- No approach was found that both preserves the accepted current fingerprint
  definition and avoids a full verification pass at every normal startup
  boundary.

## Boundary

Access to AIPM was read-only; no SQLite database was opened, copied, read or
modified. No code or implementation was made. No BK-01..06, LL, E-10 or
HD-02 acceptance point was executed. Existing non-operational test-suite
results are baseline context only. No official ADR, specification, Manifest
or effective baseline was changed.
