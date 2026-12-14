# UPDATED_RISK_AND_ROLLBACK_PLAN — Round 21 Phase 2A.2C

- Precedence rule: global site readiness gate AND batch-specific precondition AND Human implementation authorization; missing any ⇒ stop, do not delete legacy.
- Any UNKNOWN/PROPOSED field ⇒ site_readiness BLOCKED and legacy_deletion BLOCKED; batch-level test success (e.g. A1 static mapping) cannot override.
- Current all 70 sites NOT_READY; fully_verified_sites=0; human authorization NOT GRANTED.
- A2/C2 special gates are additional requirements, never a bypass; E gate cannot be met by grep alone.
- On gate failure: restore checkpoint, preserve evidence, stop batch, report; no automatic bypass.
- NOT_APPLICABLE without a verified reason = not passing.
- All prior risk items (Parse Error/value_state, provenance, dedup) remain.
