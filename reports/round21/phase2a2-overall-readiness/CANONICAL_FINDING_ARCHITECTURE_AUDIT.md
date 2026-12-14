# CANONICAL_FINDING_ARCHITECTURE_AUDIT (G5)

## Sources reviewed
- 2A.2B UPDATED_CANONICAL_FINDING_SPEC.md (value_state/identity design; canonical difference record).
- 2A.2D CANONICAL_FINDING_SPEC.md / 2A.2E UPDATED_CANONICAL_FINDING_SPEC.md / 2A.2F UPDATED_SEMANTIC_EVIDENCE_SPEC.md / 2A.2G UPDATED_SEMANTIC_EVIDENCE_SPEC.md.
- C4 candidate /tmp/verify_r21_c4.py (71413 B, sha256 940d5673…).
- 2A.2G gate matrix and test results at c6fe442.

## Design completeness (documented)
- Finding schema includes difference_id, category, severity, rule, section, role, operation, field, expected, actual, condition_expression, inheritance_origin, source_token, source_evidence, comparison_result, explanation. Value_state semantics (PRESENT/NA/MISSING/INSUFFICIENT) and explicit null rules are specified.
- Provenance: expected/actual from comparison objects; condition expressions from IR; inheritance origin from inheritance chain; source_token from source evidence; source_evidence as IR pointer list; source semantic provenance included in identity.
- Identity: full SHA-256 internal identity; 16-hex display; deterministic prefix collision extension; canonical JSON + NFC; excludes explanation/severity/category/comparison_result; honest limitation that current 16-hex code has no collision detection.
- JSON/human output from one canonical list; ordering deterministic.
- Separate EV evidence protocol: R13–R17 enforce immutable Git object resolution, SHA-256, EVIDENCE-v1 semantic content, strict per-record source_id/validation_id binding, external/internal result consistency, independent acceptance coverage.

## Implementation status in C4 candidate (NOT complete)
- 70 legacy `diffs.append` tuple sites remain (verified: 70 in /tmp/verify_r21_c4.py); `make_findings()` legacy conversion still present.
- Structured `mk_finding` exists for IR integrity checks only (conflict/dup/cond-conflict/inherit/duplicate); other comparison findings (enum/global/state/§43/§39/§50 comparisons) remain legacy tuples with fields inferred from message text.
- `source_evidence` is null in mk_finding; not populated.
- `value_state` absent; null is used without the designed state distinctions.
- Full SHA-256 internal identity and collision algorithm are design only; code uses sha256(... )[:16] and does not detect collisions.
- Duplicate findings: for §51.2 same-status duplicates both `IR/duplicate` (from pre-dedup duplicates) and `IR/dup` (from ir_dups) can be emitted; legacy+structured double emission observed in G01 history. Single responsibility for duplicates not yet implemented.
- JSON and human outputs do share the merged findings list in C4, but that list still contains legacy-converted entries, so canonical single-source architecture is not complete.
- No legacy tuple may be deleted before equivalence; all 70 GATE-Sxxx tests are PLANNED; gate state NOT_READY.

## Assessment
Design complete (G5 design PASS). Implementation correctness not established → BLOCKING (see BLK-04/BLK-05 in BLOCKING_AND_CONDITIONS_REGISTER.json). No silent-loss conclusion can be drawn yet because legacy is retained and migration is not executed. No unverified source mapping has been converted into a PASSED gate.
