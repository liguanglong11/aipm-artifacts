# Round 21 / Phase 2A.1B — Corrected Inventory & Migration Plan

**Status**: INVENTORY_CORRECTED_PASS（仅盘点文档修正；未修改源码、未执行迁移、未开始 Phase 2A.2）
**Date**: 2026-12-14 17:02
**Read-only sources**: `/tmp/verify_r21_c4.py` (71413 B, 940d5673…181854), `/tmp/r21_checkpoint/verify_r21_c3.py` (68875 B, 0d540860…47a023)
**Original Phase 2A.1 artifacts**: untouched.

## R1 — Batch A / S002 (bad_provenance) coverage gap — CONFIRMED

- Structured cf construction block (lines 723–730 of C4) covers: conflicts, ir_dups, ir_conf, ir_condconf, ir_inherit, duplicates.
- **No structured finding covers `IR['bad_provenance']`**: only legacy `diffs.append(('IR', '来源行号缺失/非法: '+str(len(IR['bad_provenance']))))` at line 733 (S002) exists. Therefore Batch A as previously described was incomplete; S002 is **NOT** covered and remains legacy-only.
- Proposal: add `mk_finding('IR/provenance', ...)` with source_section, source_role, operation, field, source_token from the offending IR record, expected='source_row int >= 2', actual=repr(source_row), origin if inherited. Tests: invalid source row (row<2) and missing row → exit 1, finding rule IR/provenance, JSON expected/actual populated. **Until implemented, S002 must retain its legacy output and Batch A must not delete it.**

## R2 — Batch boundaries (unique primary batch per site)

| Batch | Primary scope | Site IDs | Count |
|---|---|---|---|
| A | IR tuple copies already structured (lines 732–739), **except S002 uncovered** | S001, S002, S003, S004, S005, S006 | 6 |
| B | state/, ops, authority | S039, S040, S041, S042, S043, S044, S067, S068, S069, S070 | 10 |
| C | §43/§39/§51.2/§50.1/§50.2 comparisons + six dup_report | S007, S008, S009, S010, S011, S012, S013, S017, S018, S019, S020, S021, S022, S023, S024, S025, S026, S045, S046, S047, S048, S049, S050, S051, S052, S053, S054, S055, S056, S057, S058, S059, S060, S061, S062, S063, S064, S065, S066 | 39 |
| D | enum/§51.1 (3) + global/ (12) | S014, S015, S016, S027, S028, S029, S030, S031, S032, S033, S034, S035, S036, S037, S038 | 15 |

Correction: the previous Batch B description text said "state/, ops, authority, global/" while the table classified global/ under D — conflict. Resolution: **global/ belongs only to D**; B = state/ (6), ops (3), authority (1) only. Each site exactly one primary_batch in sites_v2.json (verified).

## R3 — Six dup_report sites (S007–S012)

| Site | Line | Call | Input | Granularity |
|---|---|---|---|---|
| S007 | 742 | dup_report(toks_ordered(e['intent']),'§51.2',op+'/intent') | §51.2 exp intent token list | duplicate token within one op cell |
| S008 | 743 | dup_report(…onlysig…,'§51.2',op+'/onlysig') | §51.2 onlysig | same |
| S009 | 745 | dup_report(' '.join(v['intent']),'§43',op+'/intent') | §43 p43 intent list | within one op list |
| S010 | 746 | …p43 onlysig | §43 | same |
| S011 | 747 | …p43 forbidden | §43 | same |
| S012 | 749 | dup_report(toks_ordered(e['forbidden']),'§51.2',op+'/forbidden') | §51.2 forbidden | same |

Semantics: these detect a field token appearing twice in one operation's field list. The same duplicated token produces duplicate IR evidence records, which `ir_dups` (same status within section/role/op/field/cond/origin) and `duplicates` (pre-dedup §51.2) also report → **double emission risk**. Unique responsibility decision: **IR integrity (ir_dups/duplicates) is the sole owner**; the six `dup_report` calls are retired in Batch C (legacy removal), no new dup_report finding rule. Tests: D01/D04/D05-type duplicated tokens; after migration assert exactly one finding per duplicate (rule IR/dup or IR/duplicate), no legacy §51.2/§43 duplicate finding.

## R4 — sites_v2.json field status

Fields present for all 70: source_id (S001–S070 unique, scan order), line, func, rule, current_output, primary_batch. Provenance fields (evidence_origin, expected_source, actual_source, condition_source, inheritance_source, source_token_source) are set to **UNKNOWN** for comparison/structural sites (no per-site source reading performed in this analysis phase) and 'IR integrity array referenced in line' for Batch A; **not silently null**. duplicate_risk flagged YES for A (with S002 exception) and dup_report sites; UNKNOWN elsewhere. migration_target, dependencies filled; risk/test_coverage unknown → assessed per batch in Phase 2A.2; unknowns array per site.

## R5 — Canonical finding closed design (proposal; not implemented)

- value_state enum (new, to distinguish): PRESENT | NA | MISSING | PARSE_ERROR | INSUFFICIENT. **Currently schema has no value_state** — null-only, so those four cases are conflated; this is a known gap to implement in 2A.2.
- expected/actual null allowed only when value_state != PRESENT. Missing field → MISSING (not null), not applicable → NA.
- source_evidence: proposed per-finding `ir_index` plus source_section/row/token; currently source_evidence hardcoded null in mk_finding → gap.
- finding_id inputs: rule, section, role, operation, field, expected, actual, condition_expression, inheritance_origin, source_token. Excluded: explanation, severity, category, comparison_result (display-only). Canonical JSON sort_keys, null encoded as JSON null, arrays keep semantic order.
- Current ID = SHA-256(canonical JSON)[:16] (64-bit); **no collision detection** → proposal: on same 16-hex collision with different payload, extend to 32 hex (or abort). Not implemented.
- Determinism tested only by repeated baseline run earlier; full matrix pending 2A.2.
- JSON findings and human DIFF currently render the same merged list (after legacy conversion) — same source, but list still includes legacy-converted entries.

## R6 — Batch plan (corrected)

- **Batch A** (S001–S006): precondition — implement IR/provenance cf for S002 first; positive test G01 (single IR/condconf), G04 (single IR/inherit); negative: S002 legacy must remain until covered. Exit codes unchanged 1 for G01/G04, 0 baseline.
- **Batch B** (B ids): 10 structural sites; test state/ops/authority injections expected exit 1 (or 2 for parse errors per historical), JSON expected/actual where applicable.
- **Batch C** (39 sites): comparisons + six dup_report retirement; test §43/§39/§51.2/§50 injections, dup_report tests (previously §51.2 duplicate tests), expected exit 1; after migration assert no legacy dup_report findings and IR/dup single responsibility.
- **Batch D** (enum 3 + global 12): tests E01–E10, G05, G06; expected exit 1 for semantic variants, 0 for E03/D17 formatting variants.
- **Batch E**: delete make_findings() and diffs after all 70 migrated. Gate: grep `diffs.append(` 0, `diffs+=` 0, `make_findings(` 0; run baseline (0), G01/G04 (1, unique), 87 historical injections (expected per historical), 13 C3 matrix PASS, POSITIVE_reorder_std/reorder43 exit 0, JSON/human id sets equal.

Rollback: each batch saved to `/tmp/r21_phase2a1b/batch_<X>/` before edit; any failing gate → restore.

## Test assignment

- BEFORE Batch A: baseline exit 0; C3 13-case matrix (must PASS); 87 historical injection sanity (expected 1/2/0) on current C4.
- After A: G01 single IR/condconf; G04 single IR/inherit; bad_provenance tests.
- After B/C/D: corresponding historical injections.
- After E: full suite as above + POSITIVE_reorder_std/reorder43 (exit 0 both) + JSON/human consistency.
- bad_provenance test: mutate a §51.2 source row to invalid/missing row and verify legacy (pre-2A.2) vs structured after; six dup_report: duplicate field token in each of §51.2 intent/onlysig/forbidden + §43 intent/onlysig/forbidden; expect exactly one finding (IR) after migration.

## Red team (see RED_TEAM_REPORT.md)

## Files
- sites_v2.json: 70 records, 20 fields.
- Manifest with hashes in MANIFEST.json.

**INVENTORY_CORRECTED_PASS** — no source modified; Phase 2A.2 not authorized.
