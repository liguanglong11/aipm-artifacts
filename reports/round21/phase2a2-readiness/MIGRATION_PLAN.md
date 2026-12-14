# MIGRATION_PLAN — Round 21 Phase 2A.2 (design only)

## Batch boundary (from sites_v3.json, actual)

| Batch | Count | Source IDs |
|---|---|---|
| A | 6 | S001, S002, S003, S004, S005, S006 |
| B | 10 | S039, S040, S041, S042, S043, S044, S067, S068, S069, S070 |
| C | 39 | S007, S008, S009, S010, S011, S012, S013, S017, S018, S019, S020, S021, S022, S023, S024, S025, S026, S045, S046, S047, S048, S049, S050, S051, S052, S053, S054, S055, S056, S057, S058, S059, S060, S061, S062, S063, S064, S065, S066 |
| D | 15 | S014, S015, S016, S027, S028, S029, S030, S031, S032, S033, S034, S035, S036, S037, S038 |

Cross-check: total 70; unique. Note IDs are not contiguous by batch (scan order): A S001–S006; D S014–S038; B S039–S070; C S007–S066.

## Sequencing (refinement within same primary batches)

1. **A1** — delete legacy tuples for S001,S003,S004,S005,S006 only (already have structured cf lines 723–731 covering ir_dups/ir_conf/ir_condconf/ir_inherit/duplicates). Precondition: for each, assert structured finding exists with expected/actual from IR and legacy text equivalent.
2. **A2** — S002: implement missing IR/provenance finding FIRST (G1), then delete its legacy tuple. **S002 must remain legacy until then.**
3. **B** — structural sites (state/, ops, authority) → direct mk_finding.
4. **C1** — 33 comparison sites (§43/§39/§51.2/§50.1/§50.2) → mk_finding from actual comparison objects.
5. **C2** — six dup_report sites S007–S012: only after G2 proof; sole owner decision: IR duplicate detection (ir_dups as general rule; retire §51.2-only `duplicates` structured duplicate too — see G2); delete legacy dup_report.
6. **D** — enum/global (15) → mk_finding.
7. **E** — after A–D: delete `make_findings()` and `diffs` list entirely. Gates: grep diffs.append( 0, diffs+= 0, make_findings( 0; all 70 migrated; baseline exit 0 findings []; G01/G04 exactly one finding each; C3 matrix 13/13; 87 historical injections expected exits; POSITIVE_reorder_std/reorder43 exit 0; JSON finding ids == human DIFF ids and counts equal.

## G1 — S002 provenance finding design

- Trigger: in check(), iterate IR['bad_provenance'] (records with non-int/`<2` source_row; currently only legacy one aggregate tuple line 733).
- Emit one canonical finding per offending IR record: rule `IR/provenance`, category INTEGRITY, severity ERROR, section=rec['source_section'], role=rec['source_role'], operation, field, expected='int source_row >= 2', actual=repr(rec['source_row']), source_token=rec['source_token'], inheritance_origin=rec.get('inheritance_origin') or None, explanation; keep aggregate count as separate field only if needed.
- Coverage proof: bad_prov computed in build_ir over all recs (all six sources + inherited); after change every bad_prov entry yields a finding. Tests: baseline (none, exit 0); unit fixture injecting rec with row None / 0 / 'x' → finding present, exit 1; missing row; boundary row 1; row 2 valid. Must not delete legacy until these pass.

## G2 — S007–S012 six-point duplicate mapping & tests

Each site: duplicate token in the corresponding source cell must be observed at (a) current legacy dup_report and (b) current IR integrity at record level; then after migration exactly one canonical finding.

- S007 §51.2 intent; S008 §51.2 onlysig; S009 §43 intent; S010 §43 onlysig; S011 §43 forbidden; S012 §51.2 forbidden.
- Known current issue: `duplicates` (line 428–438, §51.2 authoritative) and `ir_dups` (441–448) both fire for §51.2 duplicates → IR double report. Decide sole owner: `ir_dups` general; remove `duplicates`/`IR/duplicate` (or merge). Must document and test.
- `expand()` may collapse repeated tokens in §43 before records: test each of S009–S011 explicitly; if collapse occurs → legacy cannot be retired for that site until expand preserves duplicates or an IR-level count is added.
- §51.2 forbidden duplicates: S012 — records for FORBIDDEN generated per token; test independently.
- Tests (each independent, no cross-inference): 6 duplicate injections (one per cell), expected exit 1; assert structured IR finding present and after retirement exactly one. 6 negative no-dup cases exit 0.

## G4 — legacy elimination and acceptance

- Responsibility table: all 70 sites get a single canonical replacement; no silent drop (each legacy tuple maps to one structured finding with same logical identity); no double output (legacy deleted when replacement in place).
- Acceptance per batch: (1) grep site count decreases exactly; (2) structured finding count for affected rules equals expected; (3) expected/actual/condition/inheritance provenance fields populated where applicable; (4) no new failures across affected historical tests; (5) JSON/human same list.
- Final: `diffs.append(` = 0 AND `make_findings(` = 0 (only supporting evidence, not sole criterion), plus dataflow: every finding originates from IR integrity or comparison object; run full matrix.

## Rollback

Before each batch: checkpoint copy to `/tmp/r21_phase2a2/batch_<X>/`; on any gate fail restore exact checkpoint; do not proceed to next batch. See RISK_AND_ROLLBACK_PLAN.md.
