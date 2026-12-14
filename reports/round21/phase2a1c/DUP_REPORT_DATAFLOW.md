# DUP_REPORT_DATAFLOW — Round 21 Phase 2A.1C

C4 source: /tmp/verify_r21_c4.py (71413 B, sha 940d5673…). All line numbers in that file.

## Shared pipeline
- `dup_report(items, sec, op)` defined lines 118–123: iterates list, dict seen; reports duplicate tokens by first/again index.
- §51.2 records: `build_ir` line 274; loop over `raw` table rows: line 299–305, records for REQUIRED/SIGNER_ONLY/FORBIDDEN appended at line 302 (`'status':status ... source_section:'§51.2'`). Conditional records appended later (cond_list).
- §43 records: `build_ir` lines ~318–360: intent/onlysig/forbidden statuses appended at lines 332, 352, 371 (plus inherited records via `_resolve43`).
- IR integrity duplicate detection: lines 428–438 (`duplicates`: same operation+field same status among authoritative §51.2 pre-dedup records), and lines 441–448 (`ir_dups`: group by section/role/op/field/condition/origin — same status duplicate).
- canonical cf: line 725 `mk_finding('IR/dup', ...)` from ir_dups; line 731 `mk_finding('IR/duplicate', ...)` from duplicates. Legacy tuples duplicate same info lines 732, 734 (Batch A).
- project_ir lines 468–504: exp/p43 field lists built from IR records (REQUIRED→intent, SIGNER_ONLY→onlysig, FORBIDDEN→forbidden at 476–478, 484–486) then joined into strings at 502–503.
- Legacy six calls at 742,743,745,746,747,749 receive those joined strings via `toks_ordered`/`' '.join(...)`.

## Per-site

| Site | Line | Call | Input object | dup_report input | IR record site | IR detector | resulting rule |
|---|---|---|---|---|---|---|---|
| S007 | 742 | dup_report(toks_ordered(e['intent']),'§51.2',op+'/intent') | exp[op]['intent'] (project_ir line 476 then join 502) | §51.2 REQUIRED token list | line 302 (status REQUIRED) | duplicates line 428-438; ir_dups line 441-448 | legacy tuple '§51.2/<op>/intent duplicate …'; structured IR/duplicate or IR/dup |
| S008 | 743 | …e['onlysig']… | project_ir line 477/502 | §51.2 SIGNER_ONLY list | line 302 (SIGNER_ONLY) | same | same |
| S009 | 745 | dup_report(' '.join(v['intent']),'§43',op+'/intent') | p43[op]['intent'] from IR §43 records (line 484) | §43 intent list | lines 332/352/371 | ir_dups (derived role); duplicates only §51.2 (not §43) | legacy '§43/<op> duplicate…'; structured IR/dup |
| S010 | 746 | …p43 onlysig | p43[op]['onlysig'] line 485 | §43 onlysig | lines 332/352/371 | ir_dups | same |
| S011 | 747 | …p43 forbidden | p43[op]['forbidden'] line 486 | §43 forbidden | lines 332/352/371 | ir_dups | same |
| S012 | 749 | dup_report(toks_ordered(e['forbidden']),'§51.2',op+'/forbidden') | exp[op]['forbidden'] project_ir line 478/503 | §51.2 FORBIDDEN | line 302 (FORBIDDEN) | duplicates; ir_dups | same |

## Counterexample analysis

1. Duplicate token present in source cell (e.g. §51.2 intent "a a") → toks_ordered yields ['a','a'] → build_ir appends two REQUIRED records for op/field a → duplicates (428–438) detects same status → IR/duplicate cf; ir_dups also reports (two records same group) → IR/dup cf; legacy dup_report also emits → **double/triple emission**. Under single responsibility: delete legacy dup_report; keep structured (need dedupe design between duplicates and ir_dups which both cover §51.2 authoritative same-status duplicates — currently cf emits both IR/duplicate and IR/dup for the same event; this is an existing structured duplication gap to resolve in migration).
2. A token that dup_report catches but IR does not: not yet proven impossible or possible — e.g. §43 `expand()` might collapse repeated tokens before records (needs test); §51.2 `forbidden` cell duplicates — records appended per token so IR likely catches. **UNRESOLVED → keep legacy until per-site counterexample test passes.** (Required tests: duplicate in each of 6 lists; assert IR finding exists.)
3. Two duplicate issues from different sources: legacy text includes sec/op; IR records carry section/role/op/field/row; rule IR/dup has section in source_section but current mk_finding called without section for ir_dups at line 725! (mk_finding('IR/dup', ..., section=sec…) — check: current call passes `section=sec`? in my code line 725: cf.append(mk_finding('IR/dup',f'{f} 重复{st} 行{r1}与{r2}',section=sec,op=op,field=f,...)) yes section=sec. So distinguishable by section; ID includes section → distinct IDs. Good.
4. §43 vs §51.2 same token different semantic: §51.2 authoritative status vs §43 derived/inherited; IR roles distinguish; must not merge (ID includes section and role). Duplicate reporting should be per-source — if both sections each have duplicates, two findings with different rule text/section; fine.

## Conclusion
All six = same mechanism (duplicate token in single op field list). IR covers at record layer for §51.2 (authoritative) and §43 (ir_dups) in the straightforward case; **but proof not sufficient for retirement yet** (counterexample #2 unresolved; duplicates vs ir_dups double report for §51.2 remains). S007–S012 remain legacy; retirement only after tests.
