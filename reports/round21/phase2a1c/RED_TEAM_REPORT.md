# RED TEAM REPORT — Round 21 Phase 2A.1C

1. sites_v2 field count: actual 18 (not 20 claimed in 2A.1B plan text) — corrected in FINAL_EVIDENCE_CLOSURE; v3 adds migration_precondition (19) for per-site preconditions, not filler.
2. S002: no structured coverage for bad_provenance → legacy must remain; confirmed.
3. dup_report: six sites — IR record-layer detection exists for normal cases; §43 expand edge and §51.2 duplicates-vs-ir_dups double reporting remain; retirement blocked pending tests. Legacy retained.
4. sites_v2 ids/batches: 70 unique, 6/10/39/15, no missing target — consistent.
5. Unexplained diff sites: none (70/70, all check()).
6. Output-layer fabricated fields: mk_finding takes IR values; legacy still from message text → gap remains.
7. source_evidence: still None always → declared pending gap.
8. ID determinism: proposal only; no collision handling in code.
9. Output bypass: legacy tuple + make_findings still active → batch E gate.
10. Legacy tuples without test: all 70 mapped; but no individual test list fully executed in this read-only phase.
