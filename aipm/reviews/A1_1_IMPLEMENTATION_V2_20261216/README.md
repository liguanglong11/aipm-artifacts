# A1.1 Foundation — Candidate v2 Review Publication Packet

Date: 2026-12-16 (Asia/Shanghai)

This is the corrected A1.1 Foundation candidate for ChatGPT's independent
review. It addresses two independent-review findings and does not declare
Human stage acceptance or authorize A1.2.

## Candidate identity

- v1 code candidate (preserved): `64648c5b5365d59c7be9aee32ae55880044c7485`
- v1 record head (preserved): `7ec87eea06091323594b55fe0c318cb8de14fcbb`
- v2 correction code commit: `60b8af773db9bb219df82494e69d45b68912a092`
- v2 review-record head: `a88c582f5b48f7e21623cc2923d13bc30811a4aa`
- Pre-change snapshot: `a23c5d9af68237f6d3512ec3dd308ff3d870f2fc`
- Accepted main baseline: `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182`
- Governing plan: v0.4.5; SHA-256
  `319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500`

## Contents

- `A1_1_REVIEW_CORRECTIONS_20261216.md` — both findings and the narrow fix.
- `A1_1_LINEAGE_EVIDENCE_20261216.md` — clean Git ancestry and diff evidence.
- `A1_1_IMPLEMENTATION_REPORT_20261216.md` — v2 implementation report.
- `A1_1_REQUIREMENT_TRACEABILITY_20261216.md` — requirement/test mapping.
- `A1_1_ACCEPTANCE_EVIDENCE_INDEX_20261216.md` — v1/v2 evidence index.
- `A1_1_V2_EVIDENCE.zip` — the complete committed docs/evidence directories
  plus the current review Markdown files.
- `A1_1_V2_MAIN_TO_SNAPSHOT.patch.gz` — full `git diff ebf898... a23c5d9...`.
- `A1_1_V2_MAIN_TO_CORRECTED_CANDIDATE.patch.gz` — full cumulative
  `git diff ebf898... 60b8af7...` to the corrected code candidate.
- `SHA256SUMS` — SHA-256 for every other file in this packet.

The full baseline and cumulative diffs are compressed Git patches; their
file-level name-status/numstat forms are inside the evidence ZIP.

## Validation result

- focused deleted-database regression: 1 passed;
- all 40 original acceptance tests + the new regression: 41 passed;
- unit + integration: 268 passed, 79 subtests passed;
- full suite: 273 passed, 22 failed (exactly the original expected-red
  contract node IDs), 79 subtests passed;
- compileall: exit 0;
- v2 code-correction `git diff --check`: exit 0;
- ruff and mypy were not available and are not claimed.

All databases used for tests were temporary; no real database or 0002
migration structure was modified. This candidate is returned for
independent review only.
