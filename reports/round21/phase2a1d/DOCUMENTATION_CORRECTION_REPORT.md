# DOCUMENTATION_CORRECTION_REPORT — Round 21 Phase 2A.1D

**Status: DOCUMENTATION_CORRECTION_PASS**
**Base**: Phase 2A.1C commit 7d02df59998bfef28117cdd451265c933a5527ac, reports/round21/phase2a1c/
**Date**: 2026-12-14 17:21:23 +0800

## Defect found

`FINAL_EVIDENCE_CLOSURE.md` §R1 field list (line 10 of the 2A.1C document) enumerated 17 field names then "+ v3 的 migration_precondition", omitting the field **`risk`**. The JSON itself (sites_v3.json) has 19 fields per record, and `risk` is present in all 70 records (value 'UNKNOWN'). The prose also used the heading "sites_v2.json" while discussing both v2 (18 fields) and v3 (19 fields), and wrote "SH-256" once.

## Corrections applied (document text only)

1. Added `risk` to the full field list; full 19-field list now matches the JSON exactly.
2. Heading renamed "sites_v2.json / sites_v3.json 字段一致性".
3. Typo "SH-256" corrected to "SHA-256".
4. Added explicit R2 status bullets and R3 implemented vs not-implemented bullets (unchanged facts; clarifies that IR coverage is not fully proven, all six legacy sites retained, no retirement, retention ≠ migration complete; implemented = current SHA-256 prefix mechanism only; full SHA-256 identity, collision detection, deterministic extension, value_state, source_evidence are NOT implemented).
5. No JSON content changed. No source/test/governance change.

## Verification of actual JSON from the pinned commit (GitHub raw, commit 7d02df59…)

- records: 70
- field count: 19; fields equal the corrected list including `risk`
- field sets identical across 70 records; no missing/extra field
- types: line int; unknowns list; other 17 fields str (no type inconsistency)
- source_id unique: 70; primary_batch: A=6, B=10, C=39, D=15
- migration_precondition: present 70/70, non-empty 70/70
- sites_v3.json SHA-256 unchanged: 80c17113b0415a820e9ffb337b457d112bb0ec7deefd3239ef9d6927f9c5617a (50906 B) — republished byte-identical in this directory.

## Cross-file status consistency (2A.1C docs)

- closure (2A.1C) R2/R4: IR coverage proof pending; six legacy retained; retirement only after proof — consistent.
- DUP_REPORT_DATAFLOW.md: "UNRESOLVED → keep legacy until per-site counterexample test passes", "S007–S012 remain legacy; retirement only after tests" — consistent.
- FINDING_ID_SPEC.md: "proposal, not implemented"; value_state/source_evidence unimplemented — consistent.
- RED_TEAM_REPORT.md (2A.1C): legacy retained; gaps recorded — consistent.
No other contradictions found. The corrected closure supersedes only the field-list statement; all conclusions unchanged.

## Not done (forbidden)

No C3/C4 source change; no Batch A–E; no legacy removal; no Phase 2A.2; no ADR/Review Notes change; no governance change; no SQLite/PoC experiments.
