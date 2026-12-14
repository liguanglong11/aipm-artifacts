# RISK_AND_ROLLBACK_PLAN — Round 21 Phase 2A.3 (planning only)

## Risk register
| Risk | Control | Residual |
|---|---|---|
| Local batch pass overrides global gate | Global gate is single predicate; gate_expression includes site_readiness/independent acceptance/human authorization; all 70 states BLOCKED; T04-09 requires all gates | none until Human changes gate; no override mechanism exists |
| Legacy deleted before evidence | T04-09 depends on all 70 gate acceptances, T06-01..13, Human H-03; task plan has evidence prerequisites | none; no deletion allowed now |
| UNKNOWN/PROPOSED treated as PASS | T01-02 must produce evidence; gate derivation excludes; current 70 gates all NOT_READY; no status change in this plan | future implementation must recheck |
| Test passes but wrong source | G3 evidence protocol (R13–R17) requires immutable Git commit, SHA, semantic content and per-record binding; expected/actual sources per T05-07 | implementation still must produce real evidence |
| Finding ID collision/wrong merge | T05-03 full SHA + deterministic extension; no merge of distinct semantic provenance; tests T06-07 | design only until implemented |
| source_evidence invalid | T05-02 pointer lists from immutable IR records; R13 resolver; evidence references include commit/path/SHA | no implementation now |
| Double finding (IR/duplicate + IR/dup; legacy+structured) | T05-05 single owner, T03 per-site tests, T06-05/T06-09 dedup checks | unresolved now (BLK-03/BLK-05) |
| Partial migration pollutes next batch | Per-batch checkpoint; T04-10 rollback plan; T06-13 rollback drills; stop on any fail; restore exact checkpoint | future execution risk |
| Planning misreported as implementation | All tasks PLANNED; requires Human authorization; this document states no code change | none; this phase is read-only |
| Test evidence stale | Test roadmap distinguishes EXECUTED-PASS prior phase vs PLANNED/NO EVIDENCE; TG-01/02 must rerun on final implementation | historically executed tests not current-version evidence |

## Rollback design (future implementation)
- Before each sub-batch: copy C4 source to a checkpoint `/tmp/r21_phase2a3/batch_<step>/`; record sha256; snapshot gate matrix and test results.
- On any failed gate: restore exact checkpoint, discard partial edits, keep legacy, re-run affected tests; do not proceed until cause fixed and gate re-run passes.
- Never partially delete legacy tuples; each site deletion is atomic per acceptance.
- If test result uncertain: stop; do not treat as pass.

## What cannot be resolved now
Human authorization, real implementation evidence, actual behavior tests, and runtime SQLite validation remain future obligations (Stage H/I). No operation in this plan is authorized.
