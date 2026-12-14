# UPDATED_RISK_AND_ROLLBACK_PLAN — Round 21 Phase 2A.2B

- Blocking rule: any site whose 7 source fields contain UNKNOWN or PROPOSED is not implementation ready; legacy must stay. Do not delete legacy based only on expected_canonical_rule.
- 65/70 sites blocked by unresolved status (all except S001–S012; and even those have source_evidence_source UNKNOWN → still blocked).
- Batch A1 = 4 (S003–S006), A1b = S001, A2 = S002, B = 10 (S039–S044,S067–S070), C1 = 33 (S013,S017–S026,S045–S066), C2 = 6 (S007–S012), D = 15 (S014–S016,S027–S038). Any deviation from exact list = stop.
- Failed gate: restore checkpoint `/tmp/r21_phase2a2b/batch_<step>/`; keep legacy; do not proceed.
- Parse error counting: parse_errors excluded from findings_count; mismatch JSON/human diagnostics = stop.
- value_state: PARSE_ERROR is NOT field-level; mixing dimensions = stop/fix.
- No auto-bypass. See previous 2A.2A risk plan; unchanged elsewhere.
