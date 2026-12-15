# A1.1 Foundation — Review Publication Packet

Date: 2026-12-16 (Asia/Shanghai)

This directory is the public review packet for the **A1.1 Foundation**
candidate.

- Code candidate (local Git commit): `64648c5b5365d59c7be9aee32ae55880044c7485`
- Pre-change snapshot: `a23c5d9af68237f6d3512ec3dd308ff3d870f2fc`
- Accepted main baseline: `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182`
- Governing plan: A1 Implementation Plan v0.4.5, SHA-256
  `319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500`

## Contents

- `A1_1_IMPLEMENTATION_REPORT_20261216.md` — implementation and validation report.
- `A1_1_REQUIREMENT_TRACEABILITY_20261216.md` — exact R/TK/CI/Manifest test mapping.
- `A1_1_ACCEPTANCE_EVIDENCE_INDEX_20261216.md` — evidence file index.
- `a1_1_implementation_candidate.patch` — exact diff from a23c5d9 to 64648c5.
- `a1_1_acceptance_tests.log` — 40/40 explicit acceptance tests passed.
- `a1_1_unit_integration_tests.log` — 267 passed, 79 subtests passed.
- `a1_1_full_suite.log` — 272 passed, 22 failed (exact pre-existing expected-red set), 79 subtests passed.
- `a1_1_contract_baseline.log` — pre-change contract baseline: 22 failed, 5 passed.
- `a1_1_baseline_contract_failure_ids.txt` and
  `a1_1_candidate_contract_failure_ids.txt` — equal baseline/candidate failure sets.
- `a1_1_new_test_node_ids.txt` — all 40 explicit A1.1 node IDs.
- `a1_1_validation_commands.txt` — command and exit-status record.
- `a1_1_environment.txt` — Python/SQLite/SQLAlchemy/Alembic/pytest versions.
- `a1_1_commit.txt` — candidate commit metadata.
- `SHA256SUMS` — SHA-256 for every other file in this packet.

This candidate is for ChatGPT's independent review only. It does not declare
Human stage acceptance and does not authorize A1.2.
