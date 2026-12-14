# RED_TEAM_REPORT — Round 21 Phase 2A.2F

1. Replaced FIX-dict resolver with real `git cat-file` object resolution at full commit; commits 3642d68… and ba0dea3… verified present; same path different content confirmed. No Git dependency gap.
2. Rejected traversal/absolute/directory/nonexistent/malformed commits; tested worktree mutation does not affect resolved bytes.
3. Semantic checks read content protocol; external evidence_result alone not accepted; missing/FAILED records rejected.
4. Acceptance requires internal records cover all seven and external covered_validations all seven; not only external array.
5. Test fixtures published at commit bc97d2e…; explicitly S900 test fixtures, not the 70 sites; current states unchanged (70 NOT_READY/BLOCKED/NOT_STARTED/NOT GRANTED; 490 PLANNED; fully_verified_sites=0).
6. Counts: 17 mechanical checks, 30/30 adversarial tests; check consistency validated. R11 policy (all seven REQUIRED, NA rejected) retained.
7. No C3/C4 source, legacy, ADR, Review Notes or governance change.
