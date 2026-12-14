# RED_TEAM_REPORT — Round 21 Phase 2A.2B

1. Batch ranges: prior text used S039–S070/B etc; corrected to exact non-contiguous sets from sites_v3.json (B: S039–S044,S067–S070; C: S007–S013,S017–S026,S045–S066; D: S014–S016,S027–S038). Script-verified: 6/10/39/15, union 70, disjoint.
2. Sub-batches: A1 4 (S003–S006), A1b S001, A2 S002, C1 33, C2 6 (S007–S012); C1/C2 disjoint 33+6=39; A total 6; B=10; D=15.
3. Matrix: all 7 fields have status; VERIFIED only where source-inspected (S001–S012); evidence reference required for VERIFIED; UNKNOWN 436/PROPOSED 11 => unresolved_unknowns matches; VERIFIED never in unresolved.
4. Gate: per-site test ids (GATE-S001..070) with expected input/finding/source statuses/exit 1/stop; all PLANNED; 65/70 not ready; no site cleared for deletion (even S001–S012 have source_evidence UNKNOWN).
5. Parse Error: not canonical finding; document-level parse_errors separate; exit 2; findings_count excludes; JSON/human diagnostics target unified (not yet implemented: exit-2 currently plain text no JSON).
6. value_state: PRESENT/NA/MISSING/INSUFFICIENT only; PARSE_ERROR not field-level; null only when state != PRESENT; "" is PRESENT.
7. No source/test/ADR/governance change; no Batch; no PoC/SQLite.
