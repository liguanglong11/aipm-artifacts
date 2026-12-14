# UPDATED_MIGRATION_PLAN — Round 21 Phase 2A.2C (global gate precedence)

## Global gate (applies to every source_id; cannot be overridden)

A source_id may be proposed for legacy deletion only if ALL 12 conditions pass: (1) 7 fields VERIFIED or NOT_APPLICABLE; (2) VERIFIED evidence exists; (3) NA reason exists; (4) static source mapping passes; (5) expected/actual/condition/provenance dataflow verification passes; (6) positive behavior test; (7) negative behavior test; (8) JSON output validation; (9) human output validation; (10) dedup validation; (11) pointwise independent acceptance; (12) explicit Human implementation authorization.
UNKNOWN or PROPOSED ⇒ site_readiness BLOCKED / legacy_deletion BLOCKED (no override).
Each batch precondition is exactly: **Global site readiness gate AND Batch-specific precondition AND Human implementation authorization**.

## Exact sets (unchanged; script-verified in 2A.2B)

Primary: A {S001–S006} 6 | B {S039–S044, S067–S070} 10 | C {S007–S013, S017–S026, S045–S066} 39 | D {S014–S016, S027–S038} 15
Sub: A1 = S003, S004, S005, S006 | A1b = S001 | A2 = S002 | B = S039, S040, S041, S042, S043, S044, S067, S068, S069, S070 | C1 = S013, S017, S018, S019, S020, S021, S022, S023, S024, S025, S026, S045, S046, S047, S048, S049, S050, S051, S052, S053, S054, S055, S056, S057, S058, S059, S060, S061, S062, S063, S064, S065, S066 | C2 = S007, S008, S009, S010, S011, S012 | D = S014, S015, S016, S027, S028, S029, S030, S031, S032, S033, S034, S035, S036, S037, S038

## Batch preconditions (all now BLOCKED)

| Step | Batch-specific precondition (additional to global gate) | Current status |
|---|---|---|
| A1 (S003–S006) | structured cf exists + static mapping + behavior tests; **does NOT override UNKNOWN source_evidence** | BLOCKED: unresolved fields exist |
| A1b (S001) | S001-T1/T2 behavior tests | BLOCKED |
| A2 (S002) | G1 IR/provenance implemented + tests | BLOCKED |
| B (10) | structural rules dataflow defined + tests | BLOCKED |
| C1 (33) | comparison object fields verified + tests | BLOCKED |
| C2 (S007–S012) | G2 six-site coverage proof | BLOCKED |
| D (15) | enum/global tests | BLOCKED |
| E (not a site set) | only after all 70 pass global gate + independent acceptance; grep is never a substitute | BLOCKED |

Current: all 70 site_readiness = NOT_READY; all 70 legacy_deletion_gate = BLOCKED; human authorization NOT GRANTED. No site is READY.
