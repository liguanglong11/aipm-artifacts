# Round 21 Phase 2A.3 — Blocker Resolution Planning

**Phase status: PLANNING_ONLY — no blocker resolved; no implementation authorized**
**Baseline**: phase2a2-overall-readiness @ 7c2b102fbe1501246731b74c83fe09460a408d3a; overall verdict OVERALL_READINESS_BLOCKED.
**Date**: 2026-12-14 19:02 +0800

## 1. Purpose and boundary

This plan answers how to resolve BLK-01…BLK-06 from the accepted Overall Readiness Review. It does not resolve them. No source code, sites_v3, legacy, ADR/Review Notes or governance state changed. All tasks below are **PLANNED**; none is executed. Human authorization is absent.

## 2. Baseline facts (re-read from 7c2b102 commit files)

- 70 source sites, ids S001–S070 unique; primary batches A=6, B=10, C=39, D=15; sub-batches A1=4, A1b=1, A2=1, B=10, C1=33, C2=6, D=15; E is a global gate.
- All 70 gates: site_readiness NOT_READY, legacy_deletion_gate BLOCKED, independent acceptance NOT_STARTED, human authorization NOT GRANTED; 490 validation slots all PLANNED; fully_verified_sites=0.
- Source fields: VERIFIED 31, PROPOSED 11, UNKNOWN 436, NOT_APPLICABLE 12; unresolved 447; 70/70 sites have unresolved fields; evidence_ref 0.
- C3 `0d540860…47a023` (68875 B), C4 `940d5673…181854` (71413 B), sites_v3 `80c17113…5617a` (50906 B): unchanged baselines.

## 3. Six blockers and resolution path

| Blocker | Root cause (current evidence) | Resolution path | Key task ids |
|---|---|---|---|
| BLK-01 | 70 gates all NOT_READY; 490 validation slots PLANNED; 447 unresolved source fields; no evidence refs | Define 490-slot evidence requirements; produce source-field evidence; execute seven validations per site; independent acceptance; recompute gates | T01-01…T01-05 |
| BLK-02 | bad_provenance only legacy tuple at C4 line 733 (line 440 computation); missing source_row KeyError; no IR/provenance finding | Confirm boundary; implement fail-closed collection + IR/provenance finding; boundary tests; legacy equivalence; then S002 deletion | T02-01…T02-05 |
| BLK-03 | S007–S012 six dup_report sites; duplicates vs ir_dups possible double report; expand() may collapse duplicates; no per-site proof | Six-site trace; sole-owner decision; per-site test/equivalence packs; individual retirement | T03-01, T03-02, T03-04…T03-10, T05-05 |
| BLK-04 | C4 migration not executed; 70 legacy diff tuple sites remain; make_findings legacy path present | Refresh 70-site map; A1/A1b/A2/B/C1/C2/D migrations; full gate; final E removal | T04-01, T04-02…T04-10 |
| BLK-05 | source_evidence null, no value_state, no full SHA/collision; IR/duplicate+IR/dup double; legacy make_findings; JSON/human mix legacy | Field-level provenance map; value_state; source_evidence; full identity/collision; direct mk_finding; duplicate ownership; single canonical list | T05-01…T05-07 |
| BLK-06 | 70 gate tests, G1/G2/identity/rollback tests PLANNED; prior C3 evidence not rerun on final implementation | 13-group test roadmap; execute after implementation; per-site independent results; only then deletion | T06-01…T06-13 |

Detailed task register (unique ids, input, output, deps, acceptance, stage): BLOCKER_DEPENDENCY_GRAPH.json (52 nodes, 9 Stage R, 3 Stage H, 40 Stage I).

## 4. Evidence acquisition path for 490 validation slots

1. T01-01 defines the 7-dimension evidence requirement catalogue (per dimension required evidence, acceptance) — see SITE_LEVEL_RESOLUTION_MATRIX.json `validation_evidence_requirements`.
2. T01-02 produces source-field evidence for 447 unresolved fields (code-level trace by dimension; no guessing). No field may be VERIFIED without source line/evidence.
3. T01-03 executes the seven validations per site; a PLANNED slot becomes PASSED only with real evidence (R13–R17 artifact/semantic/binding) and expected test evidence.
4. T01-04 independent acceptance record with exact seven validation coverage; T01-05 gate recomputation.
5. If evidence missing/invalid/conflict/unclassifiable → slot stays PLANNED/blocked; no automatic pass, no NA for required dimensions; record UNKNOWN rather than guess.

## 5. Dependency analysis and executable order

Graph is acyclic: 52 nodes, 52 topological order entries, all dependency ids present, no cycle. Stage R tasks (can start now read-only): T01-01, T02-01, T03-01, T04-01, T04-10, T05-07, T06-11, T06-12.
- BLK-02 and BLK-05: T02-02 depends on T05-01/T05-03/T05-07 (value_state, identity, provenance map).
- BLK-03 and BLK-05: per-site tests depend T05-05 (single duplicate owner), themselves depend T03-02.
- BLK-05 and BLK-04: T05-04 depends on T05-01..03/T05-07/T04-01 and is prerequisite for batch tasks; batch A1…D provide the replacements; E (T04-09) depends on all batch tasks, T01-05 and T06-01..13.
- BLK-06 supports others: tests gate implementation; C3/T06-01..03 depend on batch implementation; gate tests T06-12.
- BLK-01 uses all sites' evidence and acceptance; T01-03 depends on test tasks T06-04…T06-08, T06-10, etc.
Parallelizable: independent per-site traces and verification tasks; serial required: implementation → tests → gate → Human approval → legacy deletion. Full dependency list: BLOCKER_DEPENDENCY_GRAPH.json.

## 6. Authorization boundaries

- **Stage R** (read-only): 9 tasks (including read-only T06-11/T06-12 resolver/gate tests); 8 have no unresolved prerequisite and may start now; no source change. Read-only tests do not alter source, results, site states or readiness and synthetic fixtures are not 70-site evidence.
- **Stage H**: H-01 plan acceptance/authorization scope; H-02 residual-risk/scope decision; H-03 per-batch approval before legacy deletion. None granted.
- **Stage I**: 40 implementation tasks; **every Stage I task depends on H-01 and H-02**; **legacy deletion tasks** T02-05, T03-10, T04-02…T04-09 additionally depend on **H-03** per-batch approval.
- Global gate unchanged: `Global site readiness gate AND Batch-specific precondition AND Human implementation authorization`. Local pass cannot override. Added dependency edges: H-01->all Stage I, H-02->all Stage I, H-03->all legacy deletion tasks (T02-05, T03-10, T04-02…T04-09). DAG remains acyclic (52 nodes, 256 edges; stage counts 9 R / 3 H / 40 I). H-01/H-02/H-03 remain PLANNED; no Human decision was made. All 70 current gates BLOCKED; no deletion may occur until full acceptance and authorization.
See AUTHORIZATION_BOUNDARY_MATRIX.json.

## 7. Completion evidence / acceptance per blocker

- BLK-01: 490 slots provided with real evidence; 70 sites all seven fields VERIFIED (or justified NA—not applicable in current policy); all tests per site pass; 70 independent acceptance records.
- BLK-02: IR/provenance finding per bad record; missing-key safe; G1 boundary tests; legacy equivalence; gate readiness before S002 legacy retire.
- BLK-03: six per-site traces/tests and sole owner; exactly one finding per issue; individual retirement only.
- BLK-04: batch replacements implemented; T04-09 only after all gate acceptance; grep diffs.append=0/make_findings=0 AND behavior tests; no silent drop.
- BLK-05: value_state/source_evidence/full identity/collision; single canonical output; duplicate elimination; provenance verified.
- BLK-06: 13 test groups executed after final implementation; no historical result presented as current; failures block/rollback.

## 8. Not in scope / not done

No source modifications; no new gate rules beyond reusing Phase 2A.2 accepted designs; no Batch; no legacy deletion; no PoC/SQLite; no ADR/Review Notes change. This plan is not implementation authorization.
