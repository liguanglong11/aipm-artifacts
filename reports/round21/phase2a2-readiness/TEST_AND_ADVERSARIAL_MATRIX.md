# TEST_AND_ADVERSARIAL_MATRIX — Round 21 Phase 2A.2

## Status vocabulary
- EXECUTED-PASS: actually run in earlier phases (evidence exists).
- PLANNED: to run in implementation (no execution yet).
- NO EVIDENCE: not designed/executed.

## Already executed (evidence from prior phases)
| Test | Result |
|---|---|
| C3 13-item adversarial matrix | EXECUTED-PASS (Phase 1A) |
| 87 historical injections + baseline | EXECUTED-PASS (Phase 1A; exit 1×65, 2×20, 0×2; baseline 0) |
| G01 (condconf), G04 (inherit) | EXECUTED (Phase 2: exit 1; but legacy+structured duplicates remain) |
| G03/G05/G06/F01 | EXECUTED-PASS (earlier phases) |
| POSITIVE_reorder_std / POSITIVE_reorder43 | PLANNED (not run in Phase 1A) |

## Planned for migration (not executed)
| Group | Count | Test design | Expected |
|---|---|---|---|
| baseline | 1 | unchanged ADR | exit 0, findings [] |
| G1 bad_provenance | 5 | unit fixture row None/0/'x'; row 1 boundary; row 2 valid; missing; aggregate vs per-record | exit 1 for bad, 0 for valid; rule IR/provenance; expected/actual/source_token present |
| G2 duplicate six sites | 6 pos + 6 neg | duplicate token in each of §51.2 intent/onlysig/forbidden, §43 intent/onlysig/forbidden | pos exit 1; exactly one IR finding after retire; neg exit 0 |
| G2 cross-source/implementation checks | 4 | duplicates vs ir_dups double-report; expand collapse; §51.2 forbidden; §43 inheritance duplicates | one finding per logical issue |
| G3 identity | 12 | repeat run; traversal order; explanation change; expected change; actual change; null vs MISSING; Unicode NFC; array order; synthetic short collision; extension order; same text diff source; full-id same display diff | per CANONICAL_FINDING_SPEC §5 |
| G4 per-site coverage | 70 | per source_id: legacy removal → replacement present; 70-site matrix | every site has one finding replacement, no silent drop |
| legacy path grep + dataflow | 2 | diffs.append( = 0; make_findings( = 0; no legacy output branch | pass only after Batch E |
| JSON/human identity equality | 1 | compare id sets/counts/ordering | identical |
| C4 previously failed cases | 20 | from Phase 2A list | all defined |

## C3 regression plan at gates
- Before Batch A: baseline, C3 13 matrix, G01/G04 (both currently have legacy duplication; expected reference result recorded).
- After A1: G01/G04 uniqueness, baseline.
- After A2: G1 tests.
- After B/C/D: corresponding historical injections.
- After E: 87 injections, C3 matrix, POSITIVE_reorder both, baseline, G01/G04.

None of the PLANNED tests has been executed; do not report as passing.
