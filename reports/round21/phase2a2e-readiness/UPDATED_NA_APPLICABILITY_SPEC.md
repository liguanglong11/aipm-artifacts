# UPDATED_NA_APPLICABILITY_SPEC — Round 21 Phase 2A.2E

## Required fields on each validation record
applicability_status (NOT_ASSESSED|ASSESSED), applicability_reason, applicability_evidence_ref, applicability_reviewer, applicability_decision_id.

## Rules
1. A validation that genuinely applies MUST NOT be marked NOT_APPLICABLE. Policy for this migration gate: all seven validation types are REQUIRED for all 70 source_ids (each has at least one legacy finding to migrate); therefore NA is rejected for all seven.
2. NA requires applicability_status=ASSESSED + reason + applicability evidence ref + reviewer + decision id. Text-only reason is insufficient.
3. NA cannot substitute for FAILED, PLANNED, missing evidence or missing execution.
4. Even in a future approved optional-check policy, NA is accepted only if the applicability decision is evidenced and the check is not applicable to that source_id; a separate decision is required to introduce optional checks.
5. Current dataset: applicability_status=NOT_ASSESSED for all 490 slots; no NA is present.

## Negative tests
NA without reason/assessment → BLOCKED; NA for an applicable check → BLOCKED; NA missing applicability evidence → BLOCKED; NA used instead of FAILED/PLANNED → BLOCKED. See TEST_AND_ADVERSARIAL_REPORT.md.
