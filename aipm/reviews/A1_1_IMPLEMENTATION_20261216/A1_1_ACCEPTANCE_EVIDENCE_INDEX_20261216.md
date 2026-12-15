# A1.1 Foundation — Acceptance Evidence Index

Date: 2026-12-16 (Asia/Shanghai)

Candidate: commit `64648c5b5365d59c7be9aee32ae55880044c7485` on branch
`review-a1-1-foundation-20261215`.
Pre-change snapshot: `a23c5d9af68237f6d3512ec3dd308ff3d870f2fc`.

## Evidence files

| File | Purpose |
| --- | --- |
| `audit/A1_1_IMPLEMENTATION_20261216/a1_1_implementation_candidate.patch` | exact unified diff from a23c5d9 to 64648c5 |
| `audit/A1_1_IMPLEMENTATION_20261216/a1_1_acceptance_tests.log` | 40 A1.1 acceptance tests — 40 passed |
| `audit/A1_1_IMPLEMENTATION_20261216/a1_1_unit_integration_tests.log` | unit + integration — 267 passed, 79 subtests passed |
| `audit/A1_1_IMPLEMENTATION_20261216/a1_1_full_suite.log` | full suite — 272 passed, 22 failed, 79 subtests passed |
| `audit/A1_1_IMPLEMENTATION_20261216/a1_1_contract_baseline.log` | pre-change contract baseline — 22 failed, 5 passed |
| `audit/A1_1_IMPLEMENTATION_20261216/a1_1_baseline_contract_failure_ids.txt` | baseline failed node IDs |
| `audit/A1_1_IMPLEMENTATION_20261216/a1_1_candidate_contract_failure_ids.txt` | candidate failed node IDs; equal to baseline |
| `audit/A1_1_IMPLEMENTATION_20261216/a1_1_new_test_node_ids.txt` | 40 collected explicit A1.1 test node IDs |
| `audit/A1_1_IMPLEMENTATION_20261216/a1_1_validation_commands.txt` | command record and exit statuses |
| `audit/A1_1_IMPLEMENTATION_20261216/a1_1_environment.txt` | Python, SQLite, SQLAlchemy, Alembic, pytest versions |
| `audit/A1_1_IMPLEMENTATION_20261216/a1_1_commit.txt` | candidate commit metadata |

## Outcome summary

- **A1.1 acceptance: 40/40 passed.**
- **Unit + integration: 267 passed, 79 subtests passed; exit 0.**
- **Full suite: 272 passed, 22 failed, 79 subtests passed; exit 1.**
  The 22 are exactly the pre-existing A1.0a expected-red C8 contract set
  (same 22 node IDs). No new or non-contract failure.
- **compileall: exit 0.**
- **`git diff --check`: exit 0.**
- ruff and mypy are not installed in the provided `.venv`; no lint/type
  result is claimed.

No real database was opened or modified; all SQLite files were temporary.
No 0002 migration or schema artifact was changed.

This package is for ChatGPT's independent review. It does not self-declare
Human acceptance or authorize A1.2.
