# A1.1 Foundation — Candidate Baseline Lineage Evidence

Date: 2026-12-16 (Asia/Shanghai)

This record answers the independent-review lineage questions without
rewriting any history. All commands were run from the AIPM repository on
the corrected v2 branch.

## Reference commits

| Role | Commit |
| --- | --- |
| Accepted main baseline | `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182` |
| Pre-change snapshot | `a23c5d9af68237f6d3512ec3dd308ff3d870f2fc` |
| Original v1 code candidate | `64648c5b5365d59c7be9aee32ae55880044c7485` |
| Original v1 record head | `7ec87eea06091323594b55fe0c318cb8de14fcbb` |
| Corrected v2 code candidate | `60b8af773db9bb219df82494e69d45b68912a092` |

## 1. Is accepted main baseline an ancestor of pre-change snapshot?

**Yes.**

```text
git merge-base --is-ancestor ebf898... a23c5d9...   -> exit 0
git merge-base ebf898... a23c5d9...               -> ebf898...
git rev-list --count ebf898.....a23c5d9...         -> 1
```

The full command output is in
`docs/reviews/A1_1_IMPLEMENTATION_V2_20261216_EVIDENCE/a1_1_v2_lineage_ancestry_checks.txt`.

## 2. Exact commits between the two points

There is exactly one:

| Commit | Parent | Author date | Subject |
| --- | --- | --- | --- |
| `a23c5d9af68237f6d3512ec3dd308ff3d870f2fc` | `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182` | 2026-12-16T00:01:32+08:00 | Preserve accepted A1.1 implementation baseline snapshot |

`git rev-list --count ebf898...a23c5d9...` = 1 and
`git log --reverse --format='%H %P %aI %s' ebf898...a23c5d9...` emits the
single row above. Raw output:
`docs/reviews/A1_1_IMPLEMENTATION_V2_20261216_EVIDENCE/a1_1_v2_lineage_baseline_to_snapshot_commits.txt`.

The ancestry is therefore direct; there are no intervening commits. The
snapshot is not identical in content to main: it carries the complete
pre-change working-state diff recorded below.

## 3. File-level and summary diff: accepted main → pre-change snapshot

```text
243 files changed, 61203 insertions(+), 209 deletions(-)
220 added, 23 modified
```

Full file-level listings:

- `docs/reviews/A1_1_IMPLEMENTATION_V2_20261216_EVIDENCE/a1_1_v2_lineage_baseline_to_snapshot_name_status.tsv`
  — every path with `A`/`M` status;
- `.../a1_1_v2_lineage_baseline_to_snapshot_numstat.tsv` — per-file
  insertions/deletions;
- `.../a1_1_v2_lineage_baseline_to_snapshot_summary.txt` — `git diff --summary`;
- `.../a1_1_v2_lineage_baseline_to_snapshot_shortstat.txt` — the single
  summary line.

The top-level counts are: docs 132 files, audit 70, aipm_engine 12, tests
10, aipm_mcp 6, migrations 5, schema 3, scripts 1, backend 1, and 3
root-level files. This is the preserved pre-change working-state snapshot;
it is the baseline for the A1.1 implementation commit that follows.

## 4. Final cumulative diff: accepted main → corrected candidate

For the corrected code candidate `60b8af7...`:

```text
262 files changed, 63857 insertions(+), 236 deletions(-)
235 added, 27 modified
```

This includes the original A1.1 code candidate, its record files, and the
two-file v2 correction. The exact file list and numeric diff are in:

- `docs/reviews/A1_1_IMPLEMENTATION_V2_20261216_EVIDENCE/a1_1_v2_lineage_main_to_v2_name_status.tsv`
- `.../a1_1_v2_lineage_main_to_v2_numstat.tsv`
- `.../a1_1_v2_lineage_main_to_v2_shortstat.txt`

The v1→v2 correction-only diff is
`.../a1_1_v2_lineage_v1_to_v2_correction.patch` and changes only
`aipm_engine/db/session.py` and `tests/unit/test_resolver_a11.py`.

## 5. No rewrite check

All of the following ancestry checks exit 0:

- `git merge-base --is-ancestor a23c5d9... 60b8af7...`;
- `git merge-base --is-ancestor 64648c5... 60b8af7...`;
- `git merge-base --is-ancestor 7ec87ee... 60b8af7...`.

The v1 commits remain in history. No rebase, reset, amend, or other history
rewrite was used.
