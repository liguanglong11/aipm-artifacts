# HD-02 Decisions Integration — ADR-059 v0.4.0 + WAL_BACKUP_SPEC Successor

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**
>
> HD-02 decisions-integration review package.

Date: 2026-12-16 (Asia/Shanghai)

Task: integrate the six Human-accepted HD-02 decisions into a complete
review-candidate package.

**Recommendation: READY FOR INDEPENDENT REVIEW** (documentation level only).
This is not acceptance and not implementation readiness. **A1.2 remains NOT
READY / NOT AUTHORIZED.**

## Core candidates

1. `ADR_M2_059_v0_4_0_REVIEW_CANDIDATE_20261216.md` — complete successor
   to v0.3.1; HD-02-M1..M6 integrated as normative clauses M1.1–M6.4 in §8.1.
2. `WAL_BACKUP_SPEC_1_1_0_REVIEW_CANDIDATE_20261216.md` — complete successor
   to WAL_BACKUP_SPEC 1.0.0; implementable procedure, state vocabulary,
   startup gate, rollback authority, retention, and additional acceptance
   points.

## Traceability and supporting review artifacts

- `HD_02_V0_4_0_ACCEPTED_DECISIONS_RECORD_20261216.md` — accepted Human input transcription.
- `HD_02_M1_M6_TRACEABILITY_MATRIX_20261216.md` — 37/37 accepted bullets and 12 mandatory checks mapped to exact clauses.
- `HD_02_V0_4_0_STATE_MACHINE_20261216.md` — conceptual state diagram and permitted startup states.
- `HD_02_V0_4_0_CRASH_POINT_FAILURE_MODE_MATRIX_20261216.md` — per-phase crash/failure matrix.
- `HD_02_V0_4_0_OPEN_ITEM_REGISTER_20261216.md` — HD-03, HD-04 and HD-02-O1..O6 OPEN.
- `HD_02_V0_4_0_NORMATIVE_CROSS_REFERENCE_AND_CONSISTENCY_20261216.md` — source/boundary consistency report.
- `HD_02_V0_4_0_VALIDATION_AND_LIMITATIONS_20261216.md` — document-only validation and limitations.
- `HD_02_V0_4_0_SOURCE_MANIFEST_20261216.md` — source/candidate hashes and anchors.
- Exact diffs:
  - `ADR_M2_059_v0_3_1_TO_v0_4_0_REVIEW_CANDIDATE_20261216.diff`
  - `WAL_BACKUP_SPEC_1_0_0_TO_1_1_0_REVIEW_CANDIDATE_20261216.diff`

## What changed

- **ADR 0.3.1 → 0.4.0**: accepted HD-02 M1–M6 become §8.1 clause IDs
  M1.1–M6.4. The old "mechanism OPEN" list is removed from §15; HD-03, HD-04
  and named implementation dependencies remain OPEN. The old direct
  `os.replace` restore wording is superseded by the accepted sequence.
- **WAL 1.0.0 → 1.1.0**: §2 replaced with the full pre-restore preservation,
  checkpoint/sidecar quarantine, install, post-validation, rollback and
  retention procedure. §1 migration backup is kept but distinguished from
  the new pre-restore original preservation copy. §3 boundary and §4.1
  E-10 are retained; §4.2 adds HD-02 acceptance points.
- No official ADR/spec, Manifest, effective baseline, code or database was
  changed; no SQLite or operational test was executed.

## What remains open

HD-03 (restore lock lifecycle), HD-04 (reporting/evidence schema), HD-02-O1
(bootstrap storage/trust), HD-02-O2 (exact sidecar quarantine/recovery
mechanics), HD-02-O3 (platform durability capability/failure behavior),
HD-02-O4 (state implementation details), HD-02-O5 (clean baseline fingerprint
advancement after ordinary writes), HD-02-O6 (retention parameters).
These are explicit blockers to implementation/A1.2, not hidden assumptions.
