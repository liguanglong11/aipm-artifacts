# UPDATED_MIGRATION_PLAN — Round 21 Phase 2A.2A

## Primary batches (unchanged from sites_v3)
A=6 (S001–S006), B=10 (S039–S070), C=39 (S007–S066), D=15 (S014–S038); every site exactly one primary_batch.

## Refined sequencing (design; no evidence file modified)
| Step | Site IDs | Count | Precondition | Exit criterion |
|---|---|---|---|---|
| A1 | S003,S004,S005,S006 | 4 | structured cf exists & static mapping verified; behavioral equivalence test executed for each | per-site replacement finding exists; legacy tuple removed; expected/actual from IR; baseline still 0 |
| A1b | S001 | 1 | S001-T1/T2 executed and pass (static 1:1 mapping done) | same as A1 |
| A2 | S002 | 1 | G1 IR/provenance implemented; missing-key no longer KeyError; per-record tests pass | structured IR/provenance per record; legacy aggregate removed |
| B | S039–S070 | 10 | each structural rule's expected/actual provenance defined | site tests pass; no drop |
| C1 | C minus S007–S012 | 33 | comparison object fields available | site tests pass |
| C2 | S007–S012 | 6 | G2 six independent tests show IR coverage + no double report | legacy dup_report removed; exactly one finding |
| D | S014–S038 | 15 | enum/global tests designed | site tests pass |
| E | all | 70 | all above done; grep diffs.append( 0 and make_findings( 0; dataflow & behavior tests | baseline 0, 87 injections, C3 13 matrix, POSITIVE_reorder both, G01/G04 unique, JSON=human |

Note A1 excludes S001 and S002 (both gates). C1/C2 mutually exclusive (33+6=39). Sum=70. Full primary batch assignment remains in SOURCE_DATAFLOW_MATRIX.json; source of truth for ids.
