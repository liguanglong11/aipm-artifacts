# UPDATED_MIGRATION_PLAN — Round 21 Phase 2A.2B (corrected batch sets)

## Primary batches (exact sets; match sites_v3.json)

| Batch | Count | Source IDs |
|---|---|---|
| A | 6 | S001, S002, S003, S004, S005, S006 |
| B | 10 | S039, S040, S041, S042, S043, S044, S067, S068, S069, S070 |
| C | 39 | S007, S008, S009, S010, S011, S012, S013, S017, S018, S019, S020, S021, S022, S023, S024, S025, S026, S045, S046, S047, S048, S049, S050, S051, S052, S053, S054, S055, S056, S057, S058, S059, S060, S061, S062, S063, S064, S065, S066 |
| D | 15 | S014, S015, S016, S027, S028, S029, S030, S031, S032, S033, S034, S035, S036, S037, S038 |

These are non-contiguous; do not substitute ranges. All 70 unique.

## Sub-batch (execution order; distinct from primary_batch; disjoint; verified by script)

| Step | Count | Source IDs |
|---|---|---|
| A1 | 4 | S003, S004, S005, S006 |
| A1b | 1 | S001 |
| A2 | 1 | S002 |
| B | 10 | S039, S040, S041, S042, S043, S044, S067, S068, S069, S070 |
| C1 | 33 | S013, S017, S018, S019, S020, S021, S022, S023, S024, S025, S026, S045, S046, S047, S048, S049, S050, S051, S052, S053, S054, S055, S056, S057, S058, S059, S060, S061, S062, S063, S064, S065, S066 |
| C2 | 6 | S007, S008, S009, S010, S011, S012 |
| D | 15 | S014, S015, S016, S027, S028, S029, S030, S031, S032, S033, S034, S035, S036, S037, S038 |

- A1+A1b+A2 = 6 = Batch A. C1+C2 = 39 = Batch C. C1/C2 disjoint by construction.
- E is a global gate (not a site set): executed only after all 70 sites pass independent acceptance.
- Special gates: S001 only in A1b (after S001 tests); S002 only in A2 (after G1 IR/provenance implemented+tested); S007–S012 only C2 (after G2 six-point IR coverage proof).

## Preconditions per step

- A1: structured cf exists & static mapping verified; execute per-site tests; remove legacy tuple only for those 4.
- A1b (S001): S001-T1/T2 pass.
- A2 (S002): implement IR/provenance, missing-key no KeyError, G1 fixture pass.
- B: structural rule expected/actual source defined.
- C1: comparison object fields available & verified.
- C2: G2 per-site proof + no duplicate reporting.
- D: enum/global tests pass.
- E: all 70 independent acceptance; grep `diffs.append(` 0 and `make_findings(` 0; dataflow + behavior tests.

## Readiness gating (from R8)

Per-site gate: static mapping + dataflow source verification + positive behavior + negative behavior + JSON output + human output + dedup + legacy-deletion acceptance. If any source field is UNKNOWN or PROPOSED → implementation NOT ready, legacy deletion BLOCKED. `expected_canonical_rule` non-UNKNOWN alone is NOT sufficient. See TEST_GATE_MATRIX.json.
