# CANONICAL_FINDING_IMPLEMENTATION_PLAN (BLK-05, with BLK-02/BLK-03/BLK-04 dependencies)

Purpose: split the accepted Phase 2A.2 Canonical Finding design into implementation tasks; no code changes in this phase. The rules already accepted (2A.2D–2A.2G) are NOT redesigned.

## Tasks and field sources

| Task | Implementation item | Data source | Acceptance |
|---|---|---|---|
| T05-07 | Field-level provenance map for all 70 sites | C4 comparison objects, IR records, site legacy_expression, sites_v3 field statuses | every expected/actual/condition/inheritance/source_token/source_evidence source documented per site; UNKNOWN explicitly retained |
| T05-01 | value_state: PRESENT/NA/MISSING/INSUFFICIENT for expected/actual. PARSE_ERROR is NOT a field-level state; document-level parse_errors are not findings and never count in findings_count | IR record status/absence; comparison outcome | null value only when state != PRESENT; "" is a PRESENT value; parse_errors JSON/human structure per 2A.2B spec |
| T05-02 | source_evidence | IR record pointer list: ir_index / source_section / source_role / logical_row / source_token / inheritance_origin (per 2A.2D spec) | every finding points to source IR records; pointer lifecycle immutable per report; no fabricated pointer |
| T05-03 | Finding identity | payload = rule, section, role, operation, field, expected+state, actual+state, condition_expression, inheritance_origin, source_token; canonical JSON sort_keys=True, ensure_ascii=False, NFC; full SHA-256 internal identity; display 16-hex; deterministic prefix collision extension | same input same id; different provenance no merge; collision extension deterministic across all conflicting members; exclude explanation/severity/category/comparison_result |
| T05-04 | Direct canonical finding construction for all 70 sites (replace legacy tuple diffs / make_findings) | comparison objects + IR; 70 site-specific legacy expressions | 1:1 or explicitly aggregated map per site; no info loss; expected/actual/condition/inheritance correct; no reliance on message text |
| T05-05 | Duplicate reporting ownership | trace from T03-02 (duplicates vs ir_dups) | single owner; exactly one finding per logical issue; no double output |
| T05-06 | JSON + human output | one canonical findings list | same ids, count, order; no legacy mix; no JSON-only/human-only finding |
| T02/T03 | G1/G2 dependencies | see BLOCKER_RESOLUTION_PLAN | T02-04 equivalence and T03 per-site tests must pass before corresponding deletions |

## Value state and identity summary (accepted design)
- expected/actual: `{state: PRESENT|NA|MISSING|INSUFFICIENT, value: ...}`. Missing source != "not applicable"; insufficient evidence != empty. PARSE_ERROR belongs only to the document-level parse_errors diagnostic channel (exit 2; not a canonical finding; findings_count excludes). Current C4 candidate lacks value_state entirely — T05-01 is a required implementation gap (BLK-05).
- `source_evidence` is an audit pointer list, NOT part of identity payload; semantic provenance fields (section, role, operation, field, condition_expression, inheritance_origin, source_token) ARE part of identity. Same identity with different pointer evidence: one logical finding, source_evidence sorted union; not emitted twice. Different semantic provenance: never merged.
- current C4 only uses `sha256(canonical JSON)[:16]` with no collision detection; full SHA/collision extension is design only (T05-03).
- Duplicate findings: for §51.2 same-status duplicate both `IR/duplicate` (duplicates) and `IR/dup` (ir_dups) may emit; single owner decision T03-02/T05-05. Historical G01 example showed legacy+structured double emission; migration must ensure one finding.
- Existing C4 `mk_finding` fills `source_evidence` as null; only IR integrity checks use it; other comparison paths still `make_findings()` from legacy tuples. T05-04 must not rely on old message parsing.

## Task dependencies
T05-01/02/03 ← T05-07. T05-04 ← T05-01..03, T05-07, T04-01. T05-05 ← T03-02. T05-06 ← T05-04. T02-02 ← T05-01/03/07. Batch tasks ← T05-04. T04-09 final deletion ← all batch tasks + T01-05 + T06-01..13 + H-03. Full graph: BLOCKER_DEPENDENCY_GRAPH.json.
