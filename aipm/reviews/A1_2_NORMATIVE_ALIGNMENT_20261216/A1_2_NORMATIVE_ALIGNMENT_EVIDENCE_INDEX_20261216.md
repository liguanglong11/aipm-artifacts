# A1.2 Pre-Admission Normative Alignment — Evidence Index

> **REVIEW CANDIDATE — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

## Review documents

| Document | Purpose |
| --- | --- |
| `A1_2_NORMATIVE_ALIGNMENT_FINAL_REPORT_20261216.md` | Concise final report and NOT READY recommendation |
| `ISOLATION_AND_LOCK_SPEC_1_0_3_CANDIDATE_20261216.md` | complete successor candidate |
| `ISOLATION_AND_LOCK_SPEC_1_0_3_CANDIDATE_20261216.diff` | exact diff from ISOLATION 1.0.2 |
| `STARTUP_GATE_SPEC_1_0_1_CANDIDATE_20261216.md` | complete STARTUP_GATE_SPEC alignment candidate |
| `STARTUP_GATE_SPEC_1_0_1_CANDIDATE_20261216.diff` | exact diff from STARTUP_GATE_SPEC 1.0.0 |
| `A1_PLAN_0_4_5_DOCTOR_LOCK_ALIGNMENT_CANDIDATE_20261216.md` | A1 Plan alignment erratum proposal |
| `A1_PLAN_0_4_5_DOCTOR_LOCK_ALIGNMENT_CANDIDATE_20261216.diff` | exact two-clause Plan diff |
| `M2_1_DESIGN_FREEZE_MANIFEST_1_2_8_CANDIDATE_20261216.md` | complete Manifest 1.2.8 candidate |
| `M2_1_DESIGN_FREEZE_MANIFEST_1_2_8_CANDIDATE_20261216.diff` | exact Manifest candidate diff |
| `A1_2_NORMATIVE_ALIGNMENT_FORMAL_CHANGE_RECORD_CANDIDATE_20261216.md` | formal change record candidate |
| `A1_2_PREADMISSION_NORMATIVE_ALIGNMENT_MATRIX_20261216.md` | clause-level cross-document consistency matrix |
| `A1_2_ADMISSION_ASSESSMENT_UPDATE_20261216.md` | updated A1.2 admission assessment |
| `A1_2_NORMATIVE_ALIGNMENT_IMPACT_AND_OPEN_ISSUES_20261216.md` | impact analysis, unresolved issues, later decisions |
| `A1_2_NORMATIVE_ALIGNMENT_SOURCE_MANIFEST_20261216.md` | source versions, commit anchors, hashes |

## Evidence

All files are under `docs/reviews/A1_2_NORMATIVE_ALIGNMENT_20261216_EVIDENCE/`:

- `a1_2_normative_alignment_source_hash_verification.tsv` — 18 source paths,
  expected/computed SHA-256, all match.
- `a1_2_normative_alignment_candidate_hashes.tsv` — SHA-256 for all candidate
  docs, diffs, manifest, record, matrix, report and evidence files.
- `a1_2_normative_alignment_validation.txt` — recorded validation commands and
  results.
- `a1_2_normative_alignment_manifest_18_before.tsv` — all 18 Manifest 1.2.7
  entries matched before any candidate creation.
- `a1_2_normative_alignment_diff_location_checks.txt` — exact before/after
  scope check for the three normative candidates.
- `a1_2_normative_alignment_existing_suite.log` and comparison files —
  post-document baseline test run (273 passed, 22 expected-red contract
  failures; identical failure node IDs).

## Verification statement

All candidate files were produced as review candidates. No baseline file was
edited; no real database, lock, migration or A1.2 implementation was run.
The packet explicitly separates the accepted 2026-12-16 design decisions
from still-unlanded candidate texts and preserves the independent A1.2
blockers.
