# UPDATED_RISK_AND_ROLLBACK_PLAN — Round 21 Phase 2A.2A

Additions:
- S001 remains legacy until its behavioral test passes; failing test → stop, keep S001 legacy, do not add to A1b.
- G1 missing-key KeyError: fix must be in build_ir using explicit presence check (not silent default). Test fixture covers absent/None/0/1/2/non-int/bool. Until fixed S002 stays legacy.
- Parse error counting: findings count must exclude parse diagnostics; mismatch → stop and rollback.
- Identity must include semantic provenance; do not merge differing provenance; if two identity-identical records with different pointer evidence occur → aggregate sorted, not duplicate emit.
- No auto-bypass; checkpoint before each sub-batch (/tmp/r21_phase2a2a/batch_<step>/); on any fail restore and stop.
- Other failure scenarios unchanged from 2A.2 RISK_AND_ROLLBACK_PLAN.md.
