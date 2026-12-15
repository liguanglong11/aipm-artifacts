# A1.1 Foundation — Requirement-to-Test Traceability (Candidate v2)

Date: 2026-12-16 (Asia/Shanghai)

Authority: A1 Implementation Plan v0.4.5 (SHA-256
`319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500`), §5.2
Resolver, §5.3 Tokenizer, §6, and §10 A1.1 Foundation (lines 900–911).
The requirement texts are quoted/summarized from those sections and the
accepted test-ID tables.

## 1. Foundation deliverables

| Plan deliverable | Implementation | Acceptance evidence |
| --- | --- | --- |
| Resolver | `aipm_engine/db/resolver.py`; `ResolvedDatabase`; single path/lock/connect-args derivation; Settings, engine, CLI, app-lifespan, migration-config integration | R-01..R-10; resolver tests |
| Manifest/fingerprint | `aipm_engine/db/schema_fingerprint.py`, `schema_manifest.py` and manifest builder remain the baseline implementation; no manifest content changed | CI-1..CI-7; Manifest 18/18 |
| Tokenizer | `aipm_engine/db/sql_normalize.py`; lexical canonicalization, CHECK/WHERE/trigger validation; added non-ASCII identifier rejection | TK-01..TK-12 |
| Migration runner skeleton | `aipm_engine/db/migrate.py` resolved config; `migrations/env.py` canonical URL, connect args, explicit SQLite transaction recipe | CI-5; existing seven-point rollback test `tests/integration/test_a1_migration_preparation.py::test_injected_failure_at_seven_points_rolls_back_then_retry_succeeds` |
| Test fixtures | four new `tests/unit/*_a11.py` files; one health-test setup now makes an empty file to mean "schema absent" | 41 acceptance tests collected/passed (40 v1 + 1 v2 regression) |

## 2. Resolver requirements R-01..R-10

| ID | Requirement | Test node (all passed) |
| --- | --- | --- |
| R-01 | Relative path resolves to the same `base_dir` path/lock under different CWDs | `tests/unit/test_resolver_a11.py::test_R01_relative_path_uses_base_dir_not_cwd` |
| R-02 | Symlink DB resolves to the real file and its lock is beside the real file | `tests/unit/test_resolver_a11.py::test_R02_symlink_is_canonicalized_and_lock_follows_real_file` |
| R-03 | `file:...?mode=ro&uri=true` gives `read_only=True`, opens, and uses no lock file | `tests/unit/test_resolver_a11.py::test_R03_read_only_uri_is_resolved_and_opens_without_lock_creation` |
| R-04 | `mode=memory` is rejected | `tests/unit/test_resolver_a11.py::test_R04_mode_memory_is_rejected` |
| R-05 | `:memory:` is rejected | `tests/unit/test_resolver_a11.py::test_R05_in_memory_databases_are_rejected` (two ids) |
| R-06 | Non-SQLite URL raises `UnsupportedDatabaseUrl` | `tests/unit/test_resolver_a11.py::test_R06_non_sqlite_backend_is_rejected` |
| R-07 | Missing parent raises `DatabaseParentMissing` | `tests/unit/test_resolver_a11.py::test_R07_missing_parent_is_rejected` |
| R-08 | Absolute SQLite URL is resolved correctly | `tests/unit/test_resolver_a11.py::test_R08_absolute_sqlite_url_resolves_exactly` |
| R-09 | Two entry paths under different CWDs produce the same lock path | `tests/unit/test_resolver_a11.py::test_R09_different_entrypaths_have_the_same_lock` |
| R-10 | `cache=shared` is rejected | `tests/unit/test_resolver_a11.py::test_R10_cache_shared_is_rejected` |

Additional Resolver tests in the same file cover strict URI allowlist
rejections, missing-file bootstrap opt-in (including "Resolver does not
create"), frozen records, immutable args, Settings URL integration, and
non-regular paths.

## 3. Tokenizer requirements TK-01..TK-12

| ID | Requirement | Test node (all passed) |
| --- | --- | --- |
| TK-01 | `a>0` and `a > 0` share a hash | `tests/unit/test_tokenizer_a11.py::test_TK_01_operator_spacing_is_normalized` |
| TK-02 | `IN('a','b')` and `IN ('a', 'b')` share a hash | `tests/unit/test_tokenizer_a11.py::test_TK_02_in_list_spacing_is_normalized` |
| TK-03 | `a!=1` and `a<>1` share a hash | `tests/unit/test_tokenizer_a11.py::test_TK_03_inequality_aliases_have_same_hash` |
| TK-04 | `-1` and `- 1` share a hash | `tests/unit/test_tokenizer_a11.py::test_TK_04_unary_minus_spacing_is_normalized` |
| TK-05 | Quotes preserve interior spaces | `tests/unit/test_tokenizer_a11.py::test_TK_05_quoted_string_internal_spacing_is_preserved` |
| TK-06 | Comments and unterminated quotes are rejected | `tests/unit/test_tokenizer_a11.py::test_TK_06_comments_and_unterminated_quotes_are_rejected` |
| TK-07 | `CASE WHEN ...` expression is rejected | `tests/unit/test_tokenizer_a11.py::test_TK_07_case_expression_is_rejected` |
| TK-08 | CHECK subquery is rejected | `tests/unit/test_tokenizer_a11.py::test_TK_08_check_subquery_is_rejected` |
| TK-09 | Trigger WHEN scalar subquery is accepted and normalized | `tests/unit/test_tokenizer_a11.py::test_TK_09_trigger_when_subquery_is_accepted_and_normalized` |
| TK-10 | Trigger body `UPDATE` is rejected | `tests/unit/test_tokenizer_a11.py::test_TK_10_trigger_update_body_is_rejected` |
| TK-11 | Unknown function `foo(x)` is rejected | `tests/unit/test_tokenizer_a11.py::test_TK_11_unknown_function_is_rejected` |
| TK-12 | Non-ASCII identifier is rejected | `tests/unit/test_tokenizer_a11.py::test_TK_12_non_ascii_identifier_is_rejected` |

## 4. CI drift requirements CI-1..CI-7

| ID | Requirement | Test node(s) (all passed) |
| --- | --- | --- |
| CI-1 | Manifest generation is byte-deterministic | `tests/unit/test_ci_manifest_a11.py::test_CI_01_manifest_generation_is_byte_deterministic` |
| CI-2 | Empty DB from Manifest DDL reverse-verifies | `tests/unit/test_ci_manifest_a11.py::test_CI_02_empty_db_from_manifest_ddl_reverse_verifies` |
| CI-3 | Preflight leaves the same DB unchanged | `tests/unit/test_ci_manifest_a11.py::test_CI_03_preflight_does_not_change_the_same_db` |
| CI-4 | Fingerprint computed twice is identical | `tests/unit/test_ci_manifest_a11.py::test_CI_04_fingerprint_is_repeatable` |
| CI-5 | After `0001 -> head`, fingerprint equals `manifest[head]` | `tests/unit/test_ci_manifest_a11.py::test_CI_05_0001_to_head_fingerprint_matches_manifest` |
| CI-6 | Schema mutation goes red (add column / drop index / change CHECK) | `tests/unit/test_ci_manifest_a11.py::test_CI_06_add_column_must_go_red`; `…::test_CI_06_drop_index_must_go_red`; `…::test_CI_06_change_check_must_go_red` |
| CI-7 | Injected table / unknown column / extra index is precisely reported | `tests/unit/test_ci_manifest_a11.py::test_CI_07_injected_unregistered_table_is_reported`; `…::test_CI_07_injected_unknown_column_is_reported`; `…::test_CI_07_injected_extra_index_is_reported` |

Manifest 18/18:
`tests/unit/test_frozen_manifest_18_a11.py::test_manifest_18_of_18_frozen_file_hashes_match`.

## 5. Independent-review correction regression (v2)

| Finding | Requirement | Test node (passed) |
| --- | --- | --- |
| A | After a resolved database file is deleted, default `make_engine(resolved)` fails closed and creates no replacement file | `tests/unit/test_resolver_a11.py::test_deleted_database_fails_closed_at_engine_creation` |

This is the additional v2 regression; it does not add or alter a numbered
A1.1 requirement. The 40 original explicit acceptance tests remain unchanged.

## 6. Status interpretation

The traceability set is **41/41 passing**. The full suite additionally has
22 pre-existing expected-red C8 contract tests, exactly the same set as the
pre-change snapshot (22 failed, 5 passed there). No new failure was
introduced. A passing R/TK/CI set supports the A1.1 foundation review only;
it does not declare Human stage acceptance or authorize A1.2.

LL-01..LL-08 / the double-lock protocol and later-stage operational tests
remain outside A1.1 per Plan §10.
