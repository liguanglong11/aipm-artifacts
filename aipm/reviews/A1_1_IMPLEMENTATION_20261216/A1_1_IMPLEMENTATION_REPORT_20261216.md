# A1.1 Foundation — Implementation Report

| Field | Value |
| --- | --- |
| Date | 2026-12-16 (Asia/Shanghai) |
| Status | **CANDIDATE FOR INDEPENDENT REVIEW — not Human stage acceptance** |
| Authorized stage | **A1.1 ONLY** |
| Governing plan | A1 Implementation Plan v0.4.5 |
| Plan SHA-256 | `319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500` |
| Accepted main baseline | `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182` |
| Pre-change snapshot | `a23c5d9af68237f6d3512ec3dd308ff3d870f2fc` |
| A1.1 code candidate commit | `64648c5b5365d59c7be9aee32ae55880044c7485` |
| Working branch | `review-a1-1-foundation-20261215` |

This is an implementation candidate and acceptance-evidence package for
ChatGPT's independent review. It does not declare Human stage acceptance and
does not authorize A1.2.

## 1. Authorization and exact scope

The 2026-12-15 Human authorization supplies A1.1 ONLY, with A1-G1 through
A1-G7 PASS and the existing A1.1-only A1-G2 authorization plus the A1-G5
approval record. The governing scope is Plan v0.4.5 §10 "A1.1 Foundation
（无 DB 变更）", lines 900–911: Resolver, Manifest/fingerprint, Tokenizer,
migration runner skeleton, and test fixtures; tests CI-1..7, TK-01..12,
R-01..R-10, Manifest 18/18; scope `schema/**`, `aipm_engine/db/**`, tests;
no 0002 migration changes.

The detailed Resolver acceptance cases are R-01..R-10 in
`docs/M2_1_A0_4_11_FINAL_REVIEW_CORRECTIONS.md` §4.3. Tokenizer cases
TK-01..TK-12 are in `docs/M2_1_A0_4_12_FREEZE_CLOSURE.md` §6.4. CI cases
CI-1..CI-7 are in `docs/CI_DRIFT_SPEC.md` §1. These are the test obligations
used below; no new acceptance requirement was introduced.

Stage boundary remains:

- no 0002-series schema or migration change;
- no A1.2 preparation or authorization change;
- no A1.3–A1.8 work, no E-10 execution, and no A1.1 implementation of a
  later-stage lock protocol;
- no real database, migration against a real database, or database write.

## 2. Implementation summary

### 2.1 Resolver (new: `aipm_engine/db/resolver.py`)

Added `ResolvedDatabase` and `resolve_database(...)` as the single source for
the canonical SQLite path, derived `<db>.lock` path, URI state, and connection
arguments. The record carries the ADR-064 field set:
`original_url, backend, path, parent, exists, memory, uri_mode, uri_params,
read_only, immutable, base_dir, lock_path, connect_args`.

Implemented rules:

- relative paths resolve against `base_dir` (Settings.home), never CWD;
- paths are symlink-canonicalized with `Path.resolve(strict=False)`;
- non-SQLite URLs raise `UnsupportedDatabaseUrl`; malformed URLs raise
  `InvalidDatabaseUrl`;
- `:memory:`, `mode=memory`, and in-memory file URIs raise
  `MemoryDatabaseNotAllowed`;
- a missing parent raises `DatabaseParentMissing`, a missing file raises
  `DatabaseFileMissing`, and a non-regular target raises
  `DatabasePathNotRegular`;
- the approved SQLite URI allowlist accepts only a local or empty/localhost
  `file:` authority with lowercase `mode=ro` or `mode=rw` plus `uri=true/1`;
  unknown, duplicate, uppercase, immutable/cache/vfs, fragment, remote, and
  percent-escaped-delimiter forms fail closed;
- the canonical URL is generated from the resolved path; raw caller URL is
  not handed directly to sqlite3;
- immutable dataclass plus immutable `MappingProxyType` params;
- connect args are fixed by the Resolver (`uri`, 5 second timeout,
  `check_same_thread=False`) and cannot be supplied separately by callers;
- the Resolver never opens or creates a database. `allow_missing` is only an
  explicit bootstrap opt-in; normal `resolve_database` requires an existing
  regular file.

### 2.2 Entry-point integration

- `Settings.db_path` now resolves `database_url` instead of always returning
  `home/aipm.db`; `Settings.resolve_database()` exposes the full record
  (`aipm_engine/core/config.py`).
- `make_engine` consumes a single `ResolvedDatabase` (or resolves Settings
  once), uses its canonical URL by reference, and sets FK readback,
  busy_timeout, WAL for writable connections, and `query_only=ON` for a
  `mode=ro` connection (`aipm_engine/db/session.py`).
- `create_app` resolves in its lifespan instead of import time so a missing
  database does not create a database merely by importing the ASGI module;
  the accepted health-test setup now creates an empty SQLite file to test
  "no schema" rather than relying on an implicit file creation
  (`backend/aipm_backend/main.py`, `tests/integration/test_health_meta.py`).
- the CLI `init` and baseline `migrate` commands pass one ResolvedDatabase
  through upgrade and engine creation (`backend/aipm_backend/cli.py`).

### 2.3 Migration runner skeleton

- `upgrade_to_head` accepts a ResolvedDatabase (or resolves a URL exactly
  once), rejects a read-only target, enforces the existing temp-only
  preparation guard, and gives Alembic a config carrying that same resolved
  record (`aipm_engine/db/migrate.py`).
- `migrations/env.py` consumes the record's canonical URL and connect args
  rather than independently re-parsing raw settings. Its existing explicit
  SQLite transaction recipe is retained: `isolation_level=None`, FK=ON with
  readback, `busy_timeout=30000`, BEGIN IMMEDIATE on begin, and per-revision
  transaction.
- No lock acquisition protocol is added here: `lock_path` is derived by the
  Resolver, while the LL-01..LL-08 double-lock tests remain §10 A1.2 work.

### 2.4 Tokenizer hardening

- The existing deterministic tokenizer's support/reject set was already
  present; it now also rejects quoted non-ASCII identifiers, closing the
  TK-12 hole. String-literal content remains permitted
  (`aipm_engine/db/sql_normalize.py`).

### 2.5 Test fixture / acceptance coverage

Added explicit, traceable test files (40 tests):

- `tests/unit/test_resolver_a11.py` — R-01..R-10 plus URI allowlist,
  missing-file opt-in, immutability, Settings and non-regular-target checks.
- `tests/unit/test_tokenizer_a11.py` — TK-01..TK-12.
- `tests/unit/test_ci_manifest_a11.py` — CI-1..CI-7.
- `tests/unit/test_frozen_manifest_18_a11.py` — Manifest 18/18.

`aipm_engine/db/migration_guard.py` docstring now reflects the A1.1
authorization while preserving the same temporary-only runtime guard.

## 3. Files changed in candidate commit 64648c5

Added: `aipm_engine/db/resolver.py` and the four `*_a11.py` test files.

Modified: `aipm_engine/core/config.py`, `aipm_engine/db/{__init__,migrate,
session,sql_normalize,migration_guard}.py`, `backend/aipm_backend/{cli,main}.py`,
`migrations/env.py`, and `tests/integration/test_health_meta.py`.

The exact patch from the pre-change snapshot is
`audit/A1_1_IMPLEMENTATION_20261216/a1_1_implementation_candidate.patch`.
No 0002 migration file is in the changed set. No frozen design document is
changed by this candidate.

## 4. Validation

All databases used were isolated temporary SQLite files. The full evidence
and command transcript are in
`audit/A1_1_IMPLEMENTATION_20261216/`.

| Check | Result |
| --- | --- |
| A1.1 acceptance tests (4 files) | **40 passed**, exit 0 |
| `tests/unit tests/integration` | **267 passed, 79 subtests passed**, exit 0 |
| Full suite | **272 passed, 22 failed, 79 subtests passed**, exit 1 |
| Failure identity check | 22 failures exactly equal the pre-change expected-red contract node-ID set (baseline: 22 failed, 5 passed); no new/non-contract failure |
| `compileall` | exit 0 |
| `git diff --check` (code-only change 64648c5) | exit 0 |
| ruff / mypy | **not available in .venv**; not run and not claimed |

The 22 contract failures are the already recorded A1.0a known expected-red
set, not an A1.1 regression. They are not reported as PASS. No unit or
integration test failed.

## 5. Scope and residual notes

- No real database was opened or modified. The user's `~/.aipm` does not
  exist, and no `aipm.db`, WAL, SHM, or lock file was created there.
- No 0002-series migration or table structure was created or changed.
- No database migration was run against a real database; only temporary test
  databases were used by the existing migration tests.
- No A1.2 implementation, double-lock acquisition, PR, merge, tag, OAuth, or
  main-branch change was performed.
- `ruff` and `mypy` are absent from the provided virtual environment; syntax
  compilation passed, but no linter/type-checker pass is claimed.
- Resolver ACL/sidecar/TOCTOU adversarial controls beyond the explicit A1.1
  R-01..R-10 contract are not represented as passed. This candidate claims
  the A1.1 scope and test IDs above, not A1.2 or final Gate acceptance.

## 6. Traceability and publication

The per-ID mapping is in
`docs/reviews/A1_1_REQUIREMENT_TRACEABILITY_20261216.md`; the evidence index
is `docs/reviews/A1_1_ACCEPTANCE_EVIDENCE_INDEX_20261216.md`.

This A1.1 candidate is returned for ChatGPT's independent review. It does not
self-declare Human stage acceptance and does not authorize A1.2.
