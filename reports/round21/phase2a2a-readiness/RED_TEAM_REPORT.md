# RED_TEAM_REPORT — Round 21 Phase 2A.2A

1. S001: static 1:1 mapping proven (line 732 ↔ 731 same IR['duplicates']); behavior test PLANNED → REMOVED from A1; stays legacy (A1b).
2. G1 missing source_row: direct r['source_row'] indexing raises KeyError when key absent (not bad_provenance); documented as gap to fix. None/0/1/non-int/bool paths classified. Tests PLANNED.
3. 70-point matrix: 70 entries with exact legacy_expression; per-site fields filled only where verified; UNKNOWN otherwise; no uniform claim.
4. Canonical spec: PARSE_ERROR not a finding; unified parse_errors envelope is a target (currently plain text exit 2, no JSON); documented.
5. Provenance: identity includes semantic provenance fields; pointer evidence excluded; merge rules documented.
6. Migration: A1=4, A1b=1, A2=1, B=10, C1=33, C2=6, D=15 → 70; disjoint; gates preserved.
7. Not executed this round: any source change, tests, Batch. Prior EXECUTED claims stay as prior evidence only.
8. Governance untouched.
