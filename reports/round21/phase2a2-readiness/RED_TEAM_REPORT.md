# RED_TEAM_REPORT — Round 21 Phase 2A.2 readiness

1. Baseline: C3 sha 0d540860…, C4 sha 940d5673… match prior phases; workspace dirty files pre-existing unrelated (git HEAD 98acba8a…). C3/C4 not tracked in repo.
2. 70 sites: 6/10/39/15; IDs by batch non-contiguous; recorded.
3. G1 gap confirmed: no structured bad_provenance finding; design supplies.
4. G2 gap confirmed: six legacy dup_report remain; design tests; also noticed duplicates (line 428–438) and ir_dups (441–448) both emit structured findings for §51.2 same-status duplication → double report; decide sole owner.
5. G3: current sha256[:16] no collision; design gives deterministic extension; value_state/source_evidence absent.
6. G4: 70 legacy tuples all mapped; no silent drop design; acceptance not just grep.
7. G5: only prior-executed tests claimed EXECUTED; new matrix PLANNED; POSITIVE_reorder not executed.
8. Risk: expand() may collapse duplicate tokens in §43 (needs tests); cannot claim full coverage.
9. No source/test changes in this round; no batches executed; no governance change.
