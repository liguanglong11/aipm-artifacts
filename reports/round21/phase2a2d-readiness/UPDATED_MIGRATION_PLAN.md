# UPDATED_MIGRATION_PLAN — Round 21 Phase 2A.2D

## Global 12-condition gate (single rule; unchanged in substance, now machine-derived)

For each source_id:
1–3. Seven source fields VERIFIED/NA with evidence/reason.
4–10. Seven explicit validation statuses each PASSED-with-evidence or NA-with-reason: static_mapping, dataflow, positive, negative, JSON output, human output, dedup.
11. Independent acceptance record PASSED, with evidence_ref covering all seven validations.
12. Human implementation authorization GRANTED.

`independent_acceptance_status` is DERIVED from 1–11; it may never be set manually. `site_readiness = READY` requires 1–11 plus 12. Any UNKNOWN/PROPOSED/PLANNED/FAILED/missing evidence/NA-without-reason ⇒ NOT_READY / BLOCKED.

## Batch preconditions

Every batch = **Global 12-condition gate AND batch-specific precondition AND Human implementation authorization**. Batch-specific success (e.g. A1 static mapping) cannot override any of the 12.

| Step | Sites | Current |
|---|---|---|
| A1 | S003–S006 (4) | BLOCKED (validations PLANNED) |
| A1b | S001 (1) | BLOCKED |
| A2 | S002 (1) | BLOCKED (provenance design only) |
| B | 10 (S039–S044, S067–S070) | BLOCKED |
| C1 | 33 (S013, S017–S026, S045–S066) | BLOCKED |
| C2 | 6 (S007–S012) | BLOCKED (G2 proof pending) |
| D | 15 (S014–S016, S027–S038) | BLOCKED |
| E | all 70 | BLOCKED; grep never substitutes independent acceptance |

Current: 70/70 NOT_READY, BLOCKED, NOT_STARTED, NOT GRANTED; fully_verified_sites=0.
