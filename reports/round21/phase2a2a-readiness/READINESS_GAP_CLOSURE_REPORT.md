# Round 21 Phase 2A.2A — Readiness Gap Closure Report

**Status: READINESS_GAP_CLOSURE_PASS** (design/evidence closure only; no source change, no Batch, no implementation authorization)
**Baseline**: readiness HEAD 96443a90fcdf9567668cafeba1d6a143e9a44e8b; C3 sha 0d540860…47a023; C4 sha 940d5673…181854; sites_v3 sha 80c17113…5617a (all unchanged and verified this round: 68875/71413/50906 bytes).

## R1 — S001 migration semantics (single-site review)

- Source: /tmp/verify_r21_c4.py line 732 (legacy tuple): `for op,f,st,row in IR['duplicates']: diffs.append(('IR/'+op, f+' 同状态重复证据: '+st+' @row'+str(row)))`.
- Input: `IR['duplicates']` produced in build_ir lines 435–438: for authoritative §51.2 records, comparing (operation,field) against first seen; same status → append `(operation, field, status, source_row)`; different status → conflicts.
- Structured counterpart: line 731 `cf.append(mk_finding('IR/duplicate', ..., op=op, field=f, expected=st, actual=st, token=str(row), category='INTEGRITY'))` iterating the **same** `IR['duplicates']` list.
- Mapping: 1:1 (each tuple → one structured IR/duplicate finding). Expected = st; actual = st (same evidence value by duplicate definition); source_token = str(row); operation/field identical; both derive from the same IR list. Rule id differs only in text form ('IR/'+op legacy vs 'IR/duplicate') — the single responsibility for the future canonical rule is IR/duplicate.
- Limitation: this is a static source-level equivalence; the behaviour equivalence test is PLANNED, not executed. Per this phase's conservative rule **S001 is excluded from A1 deletion this round** (A1 = S003–S006 only); S001 may enter A1b only after its two independent tests pass (T1 duplicate same-status → structured IR/duplicate with expected==actual==st; T2 different status → IR/conflict not duplicate).

## R2 — G1 missing-row semantics (actual code analysis)

bad_provenance = `[r for r in recs if not isinstance(r['source_row'],int) or r['source_row']<2]` (line 440).

| case | current build_ir behavior |
|---|---|
| key absent | **KeyError** at r['source_row'] — not classified, build crashes (uncaught) — GAP |
| None | not isinstance int → enters bad_provenance |
| 0 | int, <2 → enters |
| 1 | int, <2 → enters |
| 2 | int, >=2 → valid, not enters |
| non-int e.g. '2', 2.0 | not isinstance int → enters |
| bool True/False | isinstance(...,int) True; True=1<2 → enters; False=0<2 → enters |

- Only ONE legacy tuple exists for all bad_provenance (line 733 aggregate count) — no structure; design: new `IR/provenance` finding per offending record with expected/actual/source_token/section/role etc.
- Required fixture: construct IR records directly (unit fixture) with source_row absent / None / 0 / 1 / 2 / '2' / 2.0 / True, call finding-builder; absent key must produce MISSING finding, not KeyError. Coverage must include missing-key handling change in build_ir (`r.get('source_row', MISSING)`) — PLANNED implementation.
- Until fixture passes: legacy retained for S002.

## R3 — 70-point source dataflow

`SOURCE_DATAFLOW_MATRIX.json`: 70 entries; each has legacy_expression (exact source line), ir_object_or_comparison, expected_source, actual_source, condition_source, source_token_source, source_evidence_source, expected_canonical_rule, equivalence_test, unresolved_unknowns. 6/10/39/15. Only sites actually verified (S001,S003–S006, S002 partial) have filled field-level sources; the rest remain UNKNOWN (not guessed, not uniform "direct mk_finding").

## R4 — Canonical semantics closure

1. PARSE_ERROR is **NOT** a canonical finding; it is a parse diagnostic. It must not count in findings/differences.
2. Unified structure: JSON envelope should include `parse_errors: [{rule_id:"PARSE_ERROR", message, source_token?, section}]` and human prints the same; **currently exit-2 path prints plain text and prints no JSON** → design target (not yet implemented).
3. Count: parse errors excluded from findings count; exit 2 separately.
4. source_evidence vs identity: identity payload includes semantic provenance fields (section, role, operation, field, source_token, condition_expression, inheritance_origin) but excludes pointer objects (ir_index, row index) — pointers are for audit, not identity.
5. Never merge when provenance fields differ: different section, role, operation, field, condition_expression, inheritance_origin or source_token → different identity (must stay separate).
6. Identity same but evidence pointer differs (e.g. same logical finding encountered in two aggregate contexts): treat as one logical finding; aggregate source_evidence sorted list; do not emit twice (needs test; design).
Example (JSON): {"rule":"IR/duplicate","section":"§51.2","role":"authoritative","operation":"submit","field":"nonce","expected":{"state":"PRESENT","value":"REQUIRED"},"actual":{"state":"PRESENT","value":"REQUIRED"},"source_token":"nonce","source_evidence":[{"ir_index":123,"source_section":"§51.2","logical_row":5,"source_role":"authoritative"}], "comparison_result":"MISMATCH"}.
Example parse error: {"rule_id":"PARSE_ERROR","message":"duplicate conditional field: approval_id","exit_code":2} (not a finding).

## R5 — test additions (status)

| Test | Status |
|---|---|
| S001-T1/T2 | PLANNED |
| G1 missing-row suite (None/0/1/2/non-int/'x'/missing key) | PLANNED |
| 70-point dataflow assertions | PLANNED |
| Parse error boundary tests | PLANNED |
| provenance identity tests | PLANNED |
| JSON/human consistency | PLANNED |
| prior C3 13 / 87 injections / baseline | EXECUTED in earlier phases (unchanged, not rerun this round) |

Details in UPDATED_TEST_AND_ADVERSARIAL_MATRIX.md.

## Migration plan update

- A1 now excludes S001 (behavior equivalence PLANNED) → A1 = {S003,S004,S005,S006}; S001 → **A1b** after tests; S002 → **A2** after G1; C1/C2 split (C1 = 33 comparisons, C2 = six dup sites) mutually exclusive; B=10, D=15; all 70 still accounted (4+1+1+10+33+6+15 = 70). E only after all 70 independent acceptance.
- Original primary_batch in sites_v3 unchanged; the sub-batch sequence is a design refinement only (no evidence file changed).
- See UPDATED_MIGRATION_PLAN.md.

## Files and verification

Files: this report; UPDATED_MIGRATION_PLAN.md; SOURCE_DATAFLOW_MATRIX.json; UPDATED_CANONICAL_FINDING_SPEC.md; UPDATED_TEST_AND_ADVERSARIAL_MATRIX.md; UPDATED_RISK_AND_ROLLBACK_PLAN.md; RED_TEAM_REPORT.md; MANIFEST.json. All SHA-256 in MANIFEST.json. Not published before; publication results in final delivery.
No source/test/ADR/governance change; no Batch executed.
