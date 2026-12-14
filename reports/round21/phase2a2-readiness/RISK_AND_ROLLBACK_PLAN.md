# RISK_AND_ROLLBACK_PLAN — Round 21 Phase 2A.2

| Failure scenario | Stop? | Evidence preservation | Continue criterion |
|---|---|---|---|
| single finding cannot be generated | YES stop batch | save diff output, IR record, checkpoint | fix and rerun batch tests |
| same issue multiple findings | YES | snapshot findings JSON with duplicate ids | dedupe at source responsibility, not output filter |
| finding ID collision | YES | record both payloads, full sha256 | apply collision algorithm; if same full hash abort |
| source evidence missing | YES for that site | keep legacy, record site id | implement evidence; don't fabricate |
| expected/actual undeterminable | YES | record site id + comparison object | define value_state; if truly missing use MISSING |
| legacy vs structured mismatch | YES stop before delete | save both outputs | equivalence proof; update design if legacy wrong |
| C3 regression fails | YES stop | save failing test id/output | fix or rollback to checkpoint |
| test result uncertain | YES | log | rerun; never bypass |
| interruption/partial batch | STOP | checkpoint per batch; don't mix states | restore checkpoint before retry |
| G1/G2 prerequisite unmet | STOP | notes | no legacy deletion before coverage proof |

- Checkpoint: copy C4 candidate before each sub-batch to /tmp/r21_phase2a2/batch_<X>/; new independent commits (GitHub) only after gate pass; no auto-bypass.
- On any fail: restore exactly that checkpoint; do not advance; report.
