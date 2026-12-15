# A1.1 Foundation — Acceptance Evidence Index (Candidate v2)

Date: 2026-12-16 (Asia/Shanghai)

Candidate v2 branch: `review-a1-1-foundation-v2-20261216`
Original v1 code candidate (preserved):
`64648c5b5365d59c7be9aee32ae55880044c7485`
Original v1 record head (preserved):
`7ec87eea06091323594b55fe0c318cb8de14fcbb`
v2 correction code commit:
`60b8af773db9bb219df82494e69d45b68912a092`
Pre-change snapshot: `a23c5d9af68237f6d3512ec3dd308ff3d870f2fc`
Accepted main baseline: `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182`

## Preserved v1 evidence

Location: `docs/reviews/A1_1_IMPLEMENTATION_20261216_EVIDENCE/`.
These files are the v1 evidence, relocated in v2 from the former top-level
`audit/` path so the repository's historical-evidence boundary test passes.

| File | Purpose |
| --- | --- |
| `a1_1_implementation_candidate.patch` | exact unified diff a23c5d9 → 64648c5 |
| `a1_1_acceptance_tests.log` | v1 acceptance: 40 passed |
| `a1_1_unit_integration_tests.log` | v1 unit + integration: 267 passed, 79 subtests passed |
| `a1_1_full_suite.log` | pre-report code-state full suite: 272 passed, 22 failed, 79 subtests passed |
| `a1_1_contract_baseline.log` | pre-change contract baseline: 22 failed, 5 passed |
| `a1_1_baseline_contract_failure_ids.txt` | baseline failed node IDs |
| `a1_1_candidate_contract_failure_ids.txt` | v1 candidate failed node IDs; equal to baseline |
| `a1_1_new_test_node_ids.txt` | 40 v1 test node IDs |
| `a1_1_validation_commands.txt` | v1 command and exit-status record |
| `a1_1_environment.txt` | Python/SQLite/SQLAlchemy/Alembic/pytest versions |
| `a1_1_commit.txt` | v1 candidate commit metadata |

## v2 validation evidence

Location: `docs/reviews/A1_1_IMPLEMENTATION_V2_20261216_EVIDENCE/`.

| File | Purpose |
| --- | --- |
| `a1_1_v2_focused_regression.log` | Finding A focused regression — 1 passed |
| `a1_1_v2_acceptance_tests.log` | all 40 original acceptance tests + new regression — 41 passed |
| `a1_1_v2_unit_integration_tests.log` | 268 passed, 79 subtests passed |
| `a1_1_v2_full_suite.log` | 273 passed, 22 failed, 79 subtests passed |
| `a1_1_v2_full_suite_failure_ids.txt` | sorted full-suite failed node IDs |
| `a1_1_v2_original_baseline_failure_ids.txt` | original baseline failed node IDs |
| `a1_1_v2_failure_id_diff.txt` | diff of the two sorted lists (empty) |
| `a1_1_v2_failure_comparison.txt` | counts, `cmp_exit=0`, zero non-contract failures |
| `a1_1_v2_collected_test_node_ids.txt` | 41 collected explicit test node IDs |
| `a1_1_v2_validation_commands.txt` | v2 command and exit-status record |
| `a1_1_v2_environment.txt` | Python/SQLite/SQLAlchemy/Alembic/pytest versions |
| `a1_1_v2_compileall.log` | compileall output and exit 0 |
| `a1_1_v2_code_diff_check.txt` | code-correction diff check and exit 0 |
| `a1_1_v2_commit.txt` | v2 correction commit metadata |
| `a1_1_v2_lineage_ancestry_checks.txt` | ancestry command output |
| `a1_1_v2_lineage_baseline_to_snapshot_commits.txt` | exact commits between main and snapshot |
| `a1_1_v2_lineage_baseline_to_snapshot_name_status.tsv` | full baseline→snapshot file-level diff |
| `a1_1_v2_lineage_baseline_to_snapshot_numstat.tsv` | baseline→snapshot insertions/deletions per file |
| `a1_1_v2_lineage_baseline_to_snapshot_shortstat.txt` | baseline→snapshot summary |
| `a1_1_v2_lineage_baseline_to_snapshot_summary.txt` | `git diff --summary` |
| `a1_1_v2_lineage_main_to_v2_commits.txt` | main→corrected candidate commits |
| `a1_1_v2_lineage_main_to_v2_name_status.tsv` | cumulative file-level diff |
| `a1_1_v2_lineage_main_to_v2_numstat.tsv` | cumulative numeric diff |
| `a1_1_v2_lineage_main_to_v2_shortstat.txt` | cumulative summary |
| `a1_1_v2_lineage_main_to_v2_summary.txt` | cumulative `git diff --summary` |
| `a1_1_v2_lineage_v1_to_v2_correction.patch` | exact v1→v2 correction diff |
| `a1_1_v2_lineage_v1_to_v2_numstat.tsv` | v1→v2 numeric diff |

## Outcome summary

- **Finding A regression: 1 passed.**
- **A1.1 acceptance: 41/41 passed (40 original + 1 new regression).**
- **Unit + integration: 268 passed, 79 subtests passed; exit 0.**
- **Full suite: 273 passed, 22 failed, 79 subtests passed; exit 1.**
  The 22 are exactly the original expected-red C8 contract node IDs
  (`cmp` exit 0); no non-contract failure.
- **compileall: exit 0.**
- **v2 code `git diff --check`: exit 0.**
- ruff and mypy are not installed in the provided `.venv`; no lint/type
  result is claimed.

## Evidence packaging note

The v1 evidence directory initially lived at top-level `audit/`; the
`test_excluded_scopes_are_exactly_the_approved_objects` integrity test
rejected that placement during v2 validation. V2 moved it to
`docs/reviews/A1_1_IMPLEMENTATION_20261216_EVIDENCE/` and updated references.
After that relocation these validation results were obtained. This was an
evidence-packaging correction, not a product-code change.

No real database was opened or modified; all SQLite files were temporary.
No 0002 migration or schema artifact was changed.

This package is for ChatGPT's independent review. It does not self-declare
Human acceptance or authorize A1.2.
