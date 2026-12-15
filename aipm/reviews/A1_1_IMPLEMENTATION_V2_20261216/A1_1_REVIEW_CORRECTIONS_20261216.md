# A1.1 Foundation — Independent Review Corrections (Candidate v2)

Date: 2026-12-16 (Asia/Shanghai)

**Status: CORRECTED CANDIDATE FOR INDEPENDENT REVIEW — not Human stage
acceptance and not authorization for A1.2.**

The existing A1.1 authorization continues. This revision addresses only the
two independent-review findings and the validation evidence required for
them.

## Finding A — database existence guard

The v1 `make_engine(settings, require_exists=True)` branch checked a
resolution-time snapshot:

```python
if require_exists and not resolved.exists:
    check_resolved_exists(resolved)
```

If a database existed when `resolve_database` ran and was then deleted, the
condition was false and engine creation did not verify the file again.

Correction in `aipm_engine/db/session.py`:

```python
if require_exists:
    # Re-check the filesystem at engine creation: ``resolved.exists`` is
    # only the snapshot from resolution time and may be stale.
    check_resolved_exists(resolved)
```

The check now runs before `create_engine` on every normal
`require_exists=True` call, regardless of the `resolved.exists` snapshot.
The change is limited to this guard; no general TOCTOU/security redesign was
attempted.

Focused regression added at
`tests/unit/test_resolver_a11.py::test_deleted_database_fails_closed_at_engine_creation`:

1. create a temporary SQLite database;
2. resolve it successfully;
3. delete the database file;
4. call `make_engine(resolved)` with default arguments;
5. observe `DatabaseFileMissing`;
6. assert no replacement database or lock file exists.

Result: **1 passed**.

## Finding B — candidate baseline lineage

The requested Git evidence is in
`docs/reviews/A1_1_LINEAGE_EVIDENCE_20261216.md` and its raw files under
`docs/reviews/A1_1_IMPLEMENTATION_V2_20261216_EVIDENCE/`.

Verified conclusion:

- `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182` is an ancestor of
  `a23c5d9af68237f6d3512ec3dd308ff3d870f2fc` (`git merge-base
  --is-ancestor` exit 0; merge base = ebf898...).
- Exactly one commit lies between them: `a23c5d9...`, whose parent is
  ebf898.... It is the pre-change snapshot commit preserving the working
  state then present.
- Baseline→snapshot diff: **243 files changed, 61,203 insertions, 209
  deletions** (220 added, 23 modified). The complete file list and numstat
  are recorded in the lineage evidence TSV files.
- The final cumulative diff from accepted main to the corrected code
  candidate `60b8af773db9bb219df82494e69d45b68912a092` also is recorded:
  **262 files changed, 63,857 insertions, 236 deletions** (235 added, 27
  modified). This includes the v1 A1.1 foundation, docs, and evidence.
- Original candidate `64648c5b5365d59c7be9aee32ae55880044c7485` and original
  record head `7ec87eea06091323594b55fe0c318cb8de14fcbb` are ancestors of
  the corrected candidate; v1 remains reachable and unchanged. No rebase,
  reset, amend, or history rewrite was used.

## Candidate v2 commit

The correction was made on branch `review-a1-1-foundation-v2-20261216`,
created from the preserved v1 record head. The v2 code-correction commit is
`60b8af773db9bb219df82494e69d45b68912a092` and changes exactly two files:

- `aipm_engine/db/session.py` — the existence-guard correction;
- `tests/unit/test_resolver_a11.py` — the focused regression.

The original v1 code candidate `64648c5` remains unmodified history.

## Validation after the code correction

| Check | Result |
| --- | --- |
| Focused regression | **1 passed** |
| All 40 original acceptance tests + new regression | **41 passed** |
| `tests/unit` + `tests/integration` | **268 passed, 79 subtests passed** |
| Full suite | **273 passed, 22 failed, 79 subtests passed** |
| Failure-node comparison | exactly the same 22 baseline expected-red contract node IDs; `cmp` exit 0; no non-contract failure |
| `compileall` | exit 0 |
| `git diff --check` (v2 code correction commit) | exit 0 |
| ruff / mypy | not available in `.venv`; not executed or claimed |

The 22 fixed baseline contract failures are the pre-existing expected-red
set and are not reported as PASS. No new failure was introduced.

## Evidence packaging note

During v2 validation, the existing
`tests/unit/test_historical_evidence_integrity.py::test_excluded_scopes_are_exactly_the_approved_objects`
test failed because the v1 evidence directory had been placed directly
under top-level `audit/`. That is an evidence-packaging issue, not a code
issue. V2 relocates it to
`docs/reviews/A1_1_IMPLEMENTATION_20261216_EVIDENCE/` and updates references;
the test passes afterward. The original code commit `64648c5` itself
predates this packaging remnant and is unchanged.

## Boundaries

No database was modified, no migration was run against a real database,
no `0002`-series schema or migration was changed, and no A1.2–A1.8 work,
E-10 execution, main-branch change, PR, merge, tag, or OAuth was performed.
This corrected candidate is returned for independent review and does not
self-declare A1.1 acceptance.
