# UPDATED_TEST_AND_ADVERSARIAL_MATRIX — Round 21 Phase 2A.2A

| Test | Status | Expected |
|---|---|---|
| C3 13 adversarial matrix | EXECUTED (Phase 1A) | PASS |
| 87 historical injections + baseline | EXECUTED (Phase 1A) | 1×65,2×20,0×2; baseline 0 |
| POSITIVE_reorder_std / reorder43 | PLANNED | exit 0 |
| G01 condconf; G04 inherit | EXECUTED (Phase 2; duplicates remain) | exit 1 |
| S001-T1 duplicate same-status | PLANNED | IR/duplicate 1:1, expected==actual==st, op/field |
| S001-T2 negative distinct-status conflict | PLANNED | IR/conflict, not IR/duplicate |
| G1 row absent | PLANNED | MISSING finding (not KeyError), exit 1 |
| G1 row None | PLANNED | bad_provenance → IR/provenance; actual None |
| G1 row 0 | PLANNED | bad_provenance |
| G1 row 1 | PLANNED | bad_provenance |
| G1 row 2 | PLANNED | valid, no finding |
| G1 row non-int '2', 2.0 | PLANNED | bad_provenance |
| G1 row bool | PLANNED | bad_provenance (True=1,False=0) |
| 70-point dataflow assertions | PLANNED | each site has expected_canonical_rule non-UNKNOWN before execution |
| Parse error boundary (OPT malformed; dup cond; header) | PLANNED | JSON parse_errors + human same; findings empty; exit 2; count excludes |
| Provenance identity: different section/role/field/token | PLANNED | different identity, never merged |
| Identity same different pointer list | PLANNED | one finding; source_evidence union |
| JSON/human consistency | PLANNED | same ids/count/order |
| G2 six-site dup tests | PLANNED | per site independent positive+negative |
