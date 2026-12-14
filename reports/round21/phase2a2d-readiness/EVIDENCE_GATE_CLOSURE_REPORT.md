# Round 21 Phase 2A.2D — Twelve-Condition Evidence Gate Closure

**Status: EVIDENCE_GATE_CLOSURE_PASS** (design/JSON correction only; no C3/C4 source change, no Batch, no legacy deletion, no implementation authorization)
**Version**: v1.0 — 2026-12-14 18:14 +0800
**Input baseline**: Phase 2A.2C commit 6b001d1a71525b30531e77ea51d6ba47da38a953 (all input files fetched from that commit; hashes matched 2A.2C records).

## Problem

R9's 12-condition global gate was summarized partly through `independent_acceptance_status`, which could in principle be set to PASSED while conditions 4–10 were not actually passed. This phase makes each of the 12 conditions independently auditable and machine-derivable.

## State model (on every GATE-Sxxx)

Seven independent validation statuses, each with evidence/reason:
1. static_mapping_status
2. dataflow_verification_status
3. positive_test_status
4. negative_test_status
5. json_output_validation_status
6. human_output_validation_status
7. dedup_validation_status

Domain: PLANNED / PASSED / FAILED / NOT_APPLICABLE. PASSED requires evidence_ref; NOT_APPLICABLE requires na_reason and cannot be used to bypass an applicable check.

Mapping to the 12 conditions: 1–3 = seven source fields (VERIFIED/NA with evidence/reason); 4 = static mapping; 5 = dataflow; 6 = positive; 7 = negative; 8 = JSON; 9 = human output; 10 = dedup; 11 = independent acceptance record; 12 = human authorization.

## Derivation (single function, machine-enforced)

- `independent_acceptance_status = PASSED` only if: all seven source fields VERIFIED or NA-with-reason (+evidence for VERIFIED); ALL SEVEN validation records present and each PASSED-with-evidence or NA-with-reason; and an independent acceptance record with status PASSED, an evidence_ref, and covered_validations == all seven.
- `site_readiness = READY` only if additionally `human_authorization_status = GRANTED`.
- Any missing/UNKNOWN/PROPOSED/PLANNED/FAILED or manual spoof ⇒ NOT_STARTED/FAILED, NOT_READY, BLOCKED.
- Batch-local success has no parameter affecting readiness; it cannot override the global gate.

## Current state (derived from 2A.2C fixed inputs)

- 70/70: seven validation statuses = **PLANNED** (no tests executed)
- 70/70: `independent_acceptance_status = NOT_STARTED`
- 70/70: `site_readiness = NOT_READY`
- 70/70: `legacy_deletion_gate = BLOCKED`
- 70/70: `human_authorization_status = NOT GRANTED`
- `sites_with_at_least_one_verified_field = 12`; `fully_verified_sites = 0`
- No READY / ALLOWED / DELETE_ALLOWED anywhere.

## Adversarial verification (10/10 pass)

T1 all conditions met → candidate READY/ALLOWED; T2 PLANNED ⇒ BLOCKED; T3 FAILED ⇒ BLOCKED; T4 validation record missing ⇒ BLOCKED (the missing-key case initially exposed a derivation gap, fixed by requiring all seven keys); T5 PASSED without evidence ⇒ BLOCKED; T6 NA without reason ⇒ BLOCKED; T7 manually set independent PASSED with PLANNED validations is rejected; T8 Human NOT GRANTED ⇒ BLOCKED; T9 batch-local pass cannot override global failure; T10 JSON/human status rendering consistent. See GATE_LOGIC_TEST_RESULTS.json.

## Mechanical validation

`MECHANICAL_VALIDATION.json`: errors = []; 13 checks including unique 70, status domains, all-PLANNED, all NOT_STARTED/NOT_READY/BLOCKED/NOT GRANTED, no ALLOWED/DELETE_ALLOWED, derivation-equality for every gate, 10/10 adversarial tests, fully_verified_sites=0.

## Migration plan

R9 global 12-condition gate remains the only deletion rule. Sub-batches unchanged (A1 4, A1b 1, A2 1, B 10, C1 33, C2 6, D 15). Each batch precondition is still Global gate AND batch-specific AND Human authorization; all currently BLOCKED. E remains blocked.

## Files

EVIDENCE_GATE_CLOSURE_REPORT.md; UPDATED_TEST_GATE_MATRIX.json; UPDATED_MIGRATION_PLAN.md; MECHANICAL_VALIDATION.json; TEST_AND_ADVERSARIAL_REPORT.md; RED_TEAM_REPORT.md; GATE_LOGIC_TEST_RESULTS.json; MANIFEST.json.

## Governance

ADR DRAFT / NOT ACCEPTED; Implementation NOT GRANTED; B-1/B-2 BLOCKING; C2-F NOT APPROVED; PoC-1B NOT AUTHORIZED; SQLite runtime SPECIFICATION_REVIEW_ONLY; Phase 3 NOT AUTHORIZED; Batch A–E NOT AUTHORIZED. No source, legacy, ADR, Review Notes or governance change.
