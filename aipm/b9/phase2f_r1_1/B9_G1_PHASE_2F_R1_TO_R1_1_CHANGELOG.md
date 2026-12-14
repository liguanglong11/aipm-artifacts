# B9 G1 Phase 2F — R1 → R1.1 Changelog

- Date: 2026-12-14
- Revision type: **STRICT DOCUMENT-ONLY REVISION / RESEARCH CANDIDATE**
- R1 baseline: `f8cdc7273c0113ebb6232a7bdd91b9ec4a5d3509`
- R0 baseline: `723d7f993f3c4db11908530dd94029fcb5feb7bf`
- R0 review baseline: `61b8867fcbf46193f998071593f074812278b96c`
- R1.1 candidate file: `B9_G1_PHASE_2F_RESEARCH_PLAN_R1_1_CANDIDATE.md`
- Status: **CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH**
- B+ : **EXPERIMENTAL / RESEARCH ONLY**; R-24: **PROPOSED / NOT ACCEPTED**; G1: **CLOSURE NOT ACHIEVED**; B9: **NOT READY / NOT AUTHORIZED**; A1.1: **NOT AUTHORIZED**; M2.1 baseline: **UNCHANGED**

> This changelog compares R1 to the R1.1 candidate only. R1 files are preserved unchanged. It does not authorize Phase 2F research, an experiment, a prototype, VM action, implementation, risk acceptance or landing. Only plan text/requirements changed.

## 1. Input integrity (read-only verification)

R1 at commit `f8cdc7273c0113ebb6232a7bdd91b9ec4a5d3509` was read in full and verified byte-for-byte before this revision:

| R1 file | Bytes | SHA-256 |
| --- | ---: | --- |
| `B9_G1_PHASE_2F_RESEARCH_PLAN_R1_CANDIDATE.md` | 59,257 | `4205541f9d2c449f0e1d55b9da69e73a12b18e41c3493a7af31cb78160880396` |
| `B9_G1_PHASE_2F_R0_TO_R1_CHANGELOG.md` | 10,646 | `215a443ca5d944ec81c941d5ce6550915fb9ccbe79b1112abd70fc9908bc9de8` |
| `B9_G1_PHASE_2F_FINDINGS_CLOSURE_MATRIX.md` | 15,088 | `f2cd7c8f8cf445645fc4c157f552392aeb95958f059006b237289685da3592cb` |

R1 is not overwritten, deleted, modified or restaged by this task.

## 2. Section-level R1 → R1.1 changes

| R1 locus | R1.1 locus | Change | R1.1 issue ID(s) |
| --- | --- | --- | --- |
| Header: R1 candidate metadata | Header: R1.1 candidate metadata | Status remains CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH; adds R1 baseline commit and R1→R1.1 revision identity. | R11-GOV-01 |
| §1.1–1.3 scope and relationship | §1.1–1.3 retained/updated | Preserves all F1–F4 objectives and non-goals; states R1.1 is document-only and does not expand scope; adds R1→R1.1 relationship. | R11-GOV-01 |
| §2 evidence vocabulary | unchanged | No new evidence claims; existing UNVERIFIED/DOCUMENTED/etc. rules still apply. | all |
| §3 F1 | unchanged in substance | F1 targets, quiescence proof, candidate limits and gates retained. | no change |
| §4 F2 | unchanged in substance | Fallback matrix, trust chain, display criteria and gates retained. | no change |
| §5.1–5.2 F3 evidence/failure classes | retained | FC-1..FC-7 retained; adds explicit claim that one-environment fsync is not universal hardware guarantee and VM result is not physical-media proof. | R11-GOV-01 |
| §5.3 old B01–B14 boundary table / recovery classification | §5.3 new five-state machine; §5.7 B01–B14 crosswalk | Replaces coarse intermediate states with PREPARED, TARGET_COMMITTED, COMMITTED, BLOCKED, RECOVERY_REQUIRED; states separate anchor-intent, target commit and final-anchor-success milestones; defines entry, durability/hashes, journal, anchor record, next states, crash behavior and success rule. | R11-TX-01, R11-TX-02, R11-TX-03, R11-TX-06 |
| R1 §5.3 boundary list only | §5.4 S01–S17 order/crash table | Adds full ordered sequence through staging, backup, PREPARED journal, anchor PREPARED, precondition, target write, reread/hash, target-parent fsync, evidence, TARGET_COMMITTED journal, final anchor, COMMITTED journal, success response; maps crash/uncertain outcome per step. | R11-TX-02, R11-TX-04 |
| R1 §5.3 (B0x) | §5.5 anchor semantics | Adds separate PREPARED-intent vs FINAL_COMMIT records, idempotency key scope, timeout/unknown rules, duplicate/conflict handling, failure after intent acceptance, target-committed/final-anchor-unconfirmed, final-anchor-confirmed/local-journal-missing, local-vs-anchor conflict, evidence roles and Human recovery authority. | R11-TX-03, R11-TX-04, R11-TX-05, R11-TX-06 |
| R1 §5.3 staging requirement | §5.6 SD-01–SD-09 staging durability | Adds dedicated staging content-vs-parent-directory-vs-journal durability matrix, staging/journal order, lost entry, incomplete content, complete staging without PREPARED, and backup/journal inconsistency. | R11-STG-01 |
| R1 §5.3 boundary list | §5.7 crosswalk | Maps every R1 B01–B14 to S/SD coverage; no prior boundary silently dropped. | R11-TX-02, R11-STG-01 |
| R1 §7.2 F3-G1 (old wording) | §5.8 TX-G1 and updated §7.2 F3-G1 | Adds pre-registered gate with hypothesis/threat model/positive/negative controls/procedure/evidence/PASS/FAIL/UNVERIFIED/STOP and eight mandatory counterexamples; F3-G1 now includes TX-G1 and uses state terminology. | R11-GATE-01 |
| R1 §6.4 audit fail-closed | §6.4 updated | Aligns precedence with the new state machine: anchor PREPARED intent before target write; final anchor plus local COMMITTED journal required for COMMITTED/success; audit failure is BLOCKED or RECOVERY_REQUIRED (not both), and an already written target without final anchor remains TARGET_COMMITTED, never success. | R11-TX-01, R11-TX-03, R11-TX-04, R11-TX-05, R11-TX-06 |
| R1 §5.3/§6.2 human-authority implicit | §5.9 explicit Human decision points | Lists decisions that require recorded Human decision: RECOVERY_REQUIRED/BLOCKED resolution, changed ordering/state/recovery authority, external anchor trust, root/admin manual quiescence, risk/fallback/downgrade acceptance, any future experiment/implementation. | R11-TX-05, R11-TX-06, R11-GOV-01 |
| R1 §8 sequencing | §8 updated | Uses R1.1 for next plan adoption; explicitly says a research result is not production architecture approval; adds no implementation authorization. | R11-GOV-01 |
| R1 §9 independent review | §9 updated | Requires attacking S01–S17, SD-01–SD-09, retained B01–B14, state/timeout/duplicate/anchor-conflict cases and the TX-G1 counterexamples. | R11-GATE-01 |
| R1 §10 refs | §10 updated | Adds link to R1 baseline; retains existing references. | evidence traceability |
| R1 final status block | R1.1 final status block | References R1.1; retains all governance boundary statuses. | R11-GOV-01 |

## 3. Revision A — state machine

R1.1 §5.3 now defines five durable outcome states. Each state has entry conditions, required durable operations/hashes, journal record, external-anchor record, allowed next states, crash behavior and a no-success rule. It records these key distinctions:

- `PREPARED`: local PREPARED intent exists after S01–S07. This is **not success** and not a target commit. External anchor intent state is a separate field/guard; only `anchor_intent=CONFIRMED` permits S09–S14. Anchor PREPARED acceptance is not completion.
- `TARGET_COMMITTED`: target write, same-FD reread/hash, target-parent fsync, evidence and TARGET_COMMITTED journal (S10–S14) are durable. This is **not success** and not audit completion; final anchor confirmation and COMMITTED journal remain required.
- `COMMITTED`: final anchor confirmation plus local COMMITTED journal are both present. **Only COMMITTED may report success** (S17). No PREPARED/TARGET_COMMITTED/BLOCKED/RECOVERY_REQUIRED state can return success.
- `BLOCKED`: known failure/safety condition. No automatic continuation; no bypass of audit.
- `RECOVERY_REQUIRED`: unresolved state after crash/restart, timeout with possible acceptance, missing/conflicting evidence or journal/anchor mismatch. No automatic conversion to COMMITTED.

The anchor milestones are three distinct facts: (i) external anchor confirms operation intent (S08), (ii) target file formally commits (S10–S14), (iii) external anchor confirms final commit result (S15) and local COMMITTED journal persists (S16). None is substituted for another.

## 4. Revision B — full transaction order and crash windows

R1.1 §5.4 lists **S01–S17** in the required order, including every specified step: staging create/write/fsync/parent fsync; backup create/write/verify/file and parent fsync; PREPARED journal; anchor PREPARED; precondition; CREATE/UPDATE formal write; target reread/hash; target-parent fsync; evidence creation/durability; TARGET_COMMITTED journal; final anchor proof; COMMITTED journal; success return.

Each row states required evidence/hash before proceeding, state after success, and crash or outcome-uncertainty behavior. The table preserves that a process/guest/host/power crash may leave only one of the allowed classifications; if exact reconciliation fails, the result is RECOVERY_REQUIRED/BLOCKED, never PASS. R1.1 explicitly says S01–S17 is one candidate ordering, not an approved final ordering; alternative orderings must be separately pre-registered and compared, and ambiguities may not be hidden.

## 5. Revision C — BLOCKED / RECOVERY_REQUIRED semantics

R1.1 §5.3, §5.5 and §5.9 define and separate:

- known failure/security violation → **BLOCKED**; unresolved/ambiguous state needing investigation → **RECOVERY_REQUIRED**; investigation of an ambiguous state may resolve to BLOCKED but never automatically to COMMITTED.
- `RECOVERY_REQUIRED` never auto-converts to COMMITTED. It requires an explicit recorded Human/designated recovery authority decision after evidence verification.
- `BLOCKED` never bypasses audit or auto-writes. A new action requires Human decision; no automatic rollback/continue/new ID.
- Recovery must reuse the original Change ID and idempotency key; a new ID for the same change is prohibited.
- If it is uncertain whether a commit occurred, STOP and preserve evidence; no success.
- Human decision points are explicit in §5.9.
- Recovery may append new records, but must not erase prior failure, timeout or interruption history.
- Local journal and anchor are complementary evidence; a conflict is RECOVERY_REQUIRED (or BLOCKED if confirmed unsafe) and the Human/designated authority decides, not an automatic “higher state wins”.

## 6. Revision D — staging directory durability

R1.1 §5.6 adds SD-01–SD-09: staging file creation, content write, file fsync, parent-directory fsync, staging-vs-journal ordering, content exists while directory entry is lost, directory entry exists with incomplete/mismatched content, staging complete but PREPARED absent, and staging/backup/journal inconsistency. It separately requires content durability, name durability and journal-state durability; a file fsync is never treated as its parent-directory fsync. §5.4 S01–S04/S07 and §5.7 crosswalk preserve the boundary coverage.

## 7. Revision E — acceptance gate

R1.1 §5.8 defines **TX-G1** pre-registration fields (hypothesis, threat model, positive control, negative control, test procedure, expected evidence, PASS, FAIL, UNVERIFIED, STOP) and all eight required counterexamples:

1. anchor PREPARED confirmed, target not written → PREPARED, not success;
2. target written, TARGET_COMMITTED journal not durable → RECOVERY_REQUIRED;
3. TARGET_COMMITTED durable, anchor unavailable → TARGET_COMMITTED, no success;
4. anchor accepted final, response lost → query same idempotency key, no assumption;
5. anchor final accepted, local COMMITTED journal not durable → RECOVERY_REQUIRED after crash, no auto COMMITTED;
6. staging file fsync succeeds, staging parent-dir fsync fails → no PREPARED, BLOCKED/STOP;
7. staging exists but hash mismatch → BLOCKED;
8. journal vs anchor disagreement for same Change ID → RECOVERY_REQUIRED.

The gate forbids relaxing PASS criteria to manufacture a PASS; unclassified outcomes are UNVERIFIED/RECOVERY_REQUIRED/STOP. §7.2 F3-G1 is updated to include TX-G1 and the new state vocabulary.

## 8. Revision F — governance and evidence boundary

R1.1 §1.2, §5.2, §5.4, §5.5, §5.9 and §8 state: protocol design completeness is not experimental validation; local fsync success is not a universal hardware guarantee; VM testing does not prove physical media behavior; anchor availability is not anchor trust; final anchor confirmation does not replace local target verification; Phase 2F research results are not production architecture approval; no unverified ordering is automatically approved; multiple candidate orderings/ambiguities must be compared, not hidden. No experiment, code, VM, host permission, risk acceptance or landing is authorized.

## 9. Backward compatibility

- F1 and F2 sections, F4 fork/replay/trust/fail-closed requirements (except the precedence wording aligned to the state machine), G-01/G-02, and evidence labels are retained.
- All R1 B01–B14 boundaries remain covered through §5.7; R1 G-01 gate content remains; F3-G1 is extended, not removed.
- No requirements are deleted; no new evidence or experiment is claimed. All technical outcomes remain UNVERIFIED.

```text
R1 → R1.1 CHANGELOG: COMPLETE FOR PLAN REVISION
R1.1 CANDIDATE: NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH
R1 FILES: PRESERVED UNCHANGED
NO EXPERIMENTS / NO IMPLEMENTATION / NO VM ACTION
B+ : EXPERIMENTAL / RESEARCH ONLY
R-24: PROPOSED / NOT ACCEPTED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
M2.1 BASELINE: UNCHANGED
```

## 10. Post-draft semantic-review corrections

A read-only coverage review found five semantic inconsistencies in the first R1.1 draft. They were corrected in the same candidate before publication; no requirement was removed and no technical result was claimed.

| Correction | R1.1 locus | Issue ID |
| --- | --- | --- |
| `TARGET_COMMITTED` now explicitly covers `anchor_final=CONFIRMED` after S15 while S16 is outstanding; final anchor confirmation alone cannot enter COMMITTED or success. | §5.3, §5.4 S15 | R11-TX-01, R11-TX-04 |
| Anchor outcomes use one deterministic map: known unavailable before any send = PREPARED (`anchor_intent=NOT_SENT`) or TARGET_COMMITTED (`anchor_final=NOT_SENT`); a request that may have reached the anchor and is timeout/unknown = RECOVERY_REQUIRED; S08/S15, §5.5 item 3/5, §6.4 and TX-G1 cases 3–4 aligned. | §5.3–§5.5, §5.8, §6.4 | R11-TX-03, R11-TX-04, R11-TX-06 |
| Investigation does not change state; every transition out of RECOVERY_REQUIRED (PREPARED/TARGET_COMMITTED/COMMITTED/BLOCKED) requires a recorded Human/designated-authority decision. | §5.3 classification rule, §5.9 | R11-TX-06 |
| BLOCKED/RECOVERY_REQUIRED markers now require write/append + file fsync + parent-directory fsync + record-hash verification; a missing/torn/uncertain marker means RECOVERY_REQUIRED/STOP, never an inferred earlier state. | §5.3 marker durability | R11-TX-06 |
| Added concrete alternative Order EF (evidence-before-target) and comparison across shared S/SD boundaries, state invariants, crash windows and evidence burden; neither S01–S17 nor EF is selected/approved. | §5.4.1 | R11-TX-02 |
