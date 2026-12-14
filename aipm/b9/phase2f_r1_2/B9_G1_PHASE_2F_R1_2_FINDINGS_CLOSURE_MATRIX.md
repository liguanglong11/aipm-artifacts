# B9 G1 Phase 2F — R1.2 Findings Closure Matrix

- Date: 2026-12-14
- R1.2 candidate: `B9_G1_PHASE_2F_RESEARCH_PLAN_R1_2_CANDIDATE.md`
- R1.1 baseline: `b6f0ed085bc409eea3a544847f2c8154a7db8cf2`
- R1 baseline: `f8cdc7273c0113ebb6232a7bdd91b9ec4a5d3509`
- R0 baseline: `723d7f993f3c4db11908530dd94029fcb5feb7bf`
- Review baseline: `61b8867fcbf46193f998071593f074812278b96c`
- Status: **COMPLETE CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH**
- B+ : **EXPERIMENTAL / RESEARCH ONLY**; R-24: **PROPOSED / NOT ACCEPTED**; G1: **CLOSURE NOT ACHIEVED**; B9: **NOT READY / NOT AUTHORIZED**; A1.1: **NOT AUTHORIZED**; M2.1 baseline: **UNCHANGED**

> **Document-gap closure only.** R1.2 is a plan-text candidate. It does not close any technical risk, prove any protocol, accept risk, approve any architecture, run an experiment, or authorize implementation. All technical risk rows remain **TECHNICAL_RISK_CLOSED = NO**. All previous R1.1 issue IDs and the 14 original finding IDs are preserved below, followed by the five R1.2 IDs required by this round.

## Legend

| Label | Meaning |
| --- | --- |
| **PLAN_GAP_CLOSED** | R1.2 now contains the required distinction, state/test rule, evidence or acceptance criterion that was missing. This is a document verdict only. |
| **TECHNICAL_RISK_CLOSED** | **NO for every row in this matrix.** No implementation or reproduced experiment exists; all technical claims remain UNVERIFIED. |
| **Future experiment?** | Whether actual technical questions still need separately authorized evidence. Yes does not authorize an experiment. |
| **Human?** | Whether a recorded Human/policy decision remains required where listed. No is not a waiver of future experiment authorization. |

## 1. Original R1 findings — preserved IDs (14/14)

| Finding ID | Original finding (short) | R1.1 status | R1.2 modification / location | Evidence in R1.2 | PLAN_GAP_CLOSED | TECHNICAL_RISK_CLOSED | Residual risk | Future experiment? | Human? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **F1-01** | Old FD can write old inode; old-inode re-entry; path denial is not FD revocation. | PLAN_GAP_CLOSED | Retained §3.2/3.6; no substantive change. | R1.2 §3.2, §3.6–3.7 | YES | **NO** | Old FD/inode write and re-entry remain technically unproven. | Yes — F1-G1 tests. | Yes if residual risk/design change proposed. |
| **F1-02** | Quiescence proof not specified; no single lsof/restart shortcut. | PLAN_GAP_CLOSED | Retained §3.4–3.5; no substantive change. | R1.2 §3.4–3.7 | YES | **NO** | Complete race-free enumeration and root/manual gate feasibility unknown. | Yes — Q1–Q6 scans. | Yes for manual/root gate acceptance. |
| **F1-03** | MAC/per-generation claims need pre-existing-FD drain/deny and scope limits. | PLAN_GAP_CLOSED | Retained §3.3–3.4; no substantive change. | R1.2 §3.3–3.4 | YES | **NO** | Actual OS MAC/FD behavior, entitlement and scope unknown. | Yes — F1-G1 FD tests. | Yes before root/MAC reliance. |
| **F2-01** | Fallback policy for unavailable biometry/SE/remote/recovery absent. | PLAN_GAP_CLOSED | Retained §4.3; no substantive change. | R1.2 §4.3, §7.2–7.3 | YES | **NO** | Availability/fallback outcomes and policy remain unverified. | Yes — F2 behavior tests. | Yes for any passcode/out-of-band alternative. |
| **F2-02** | Signed confirmation UI/key trust chain not defined. | PLAN_GAP_CLOSED | Retained §4.4; no substantive change. | R1.2 §4.4, §4.6 | YES | **NO** | Secure Enclave/UI identity/key ACL and spoof resistance unverified. | Yes — F2-G1 tests. | Yes for anchor/device/change decisions. |
| **F2-03** | Observable display criteria and full hash visibility absent. | PLAN_GAP_CLOSED | Retained §4.5; no substantive change. | R1.2 §4.5, §7.2 | YES | **NO** | Actual UI visibility, screenshots, comprehension and overlay behavior unknown. | Yes — F2-G1 UI tests. | Yes for final Human-factors acceptance. |
| **F3-01** | Per-boundary recovery decision table missing. | PLAN_GAP_CLOSED | R1.2 §5.3.1 adds BLOCKED/RECOVERY target-effect boundary; §5.3.2 adds pre-PREPARED classifications; S/SD updated. | R1.2 §5.3–5.3.2, §5.4, §5.6, §5.8 | YES | **NO** | Actual crash outcomes; target-effect boundary still requires experiments. | Yes — S/SD/TX-G1 tests. | Yes for any recovery/BLOCKED decision. |
| **F3-02** | Failure classes (VM/guest/host/power/storage) conflated. | PLAN_GAP_CLOSED | Retained FC-1..FC-7 in §5.2; applies to revised crash table. | R1.2 §5.2, §5.4 | YES | **NO** | Actual class-specific behavior; no VM result equals physical loss. | Yes — FC tests; FC-6/7 need separate lab. | Yes for FC-6/FC-7 authorization/claims. |
| **F3-03** | Missing directory-entry fsync/audit-head durability boundaries. | PLAN_GAP_CLOSED | SD-01–SD-09 and B01–B14 crosswalk revised for pre-PREPARED; S07 split into S07a/b/c. | R1.2 §5.4 S01–S16, §5.6, §5.7 | YES | **NO** | Actual fsync/directory-entry/parent-date behavior unverified. | Yes — SD/TX-G1 tests. | Yes for future experiment authorization. |
| **F4-01** | Fork/split-view/replay omissions. | PLAN_GAP_CLOSED | Retained §6.3; no substantive change. | R1.2 §6.2–6.3, §7.2 | YES | **NO** | Independent anchor capabilities and fork/replay detection unverified. | Yes — F4-G1 tests. | Yes to accept anchor trust boundary. |
| **F4-02** | Audit fail-closed policy absent. | PLAN_GAP_CLOSED | R1.2 §6.4 aligned to target-effect boundary and anchor identity model; fail-closed rules retained. | R1.2 §5.3.1, §5.5.1, §6.4, §7.2 | YES | **NO** | Anchor availability/stop/retry behavior and identity conflicts untested. | Yes — fault injection. | Yes to accept anchor availability policy. |
| **F4-03** | Same-host different-UID anchor is root/admin-controlled, not independent. | PLAN_GAP_CLOSED | Retained §6.2; no substantive change. | R1.2 §6.2 | YES | **NO** | Root/admin trust boundary remains a limitation; external anchor trust unverified. | Yes — trust-boundary review. | Yes to rely on root or external anchor. |
| **G-01** | Subjective decision gates need pre-registered observable criteria. | PLAN_GAP_CLOSED | §7.1–7.2 retained; F3-G1 updated to TX-G1 v12+3 and target_effect. | R1.2 §7.1–7.2, §5.8 | YES | **NO** | Test outcomes and gate PASS/FAIL remain to be produced. | Yes — pre-registered tests only. | Yes to accept a future gate outcome. |
| **G-02** | No explicit F1/F2 NO-GO and automatic fallback disposition. | PLAN_GAP_CLOSED | Retained §7.3; §5.9 human decision list retained. | R1.2 §7.3, §5.9 | YES | **NO** | Alternative risk acceptance/changed threat model would need new Human decision. | No new experiment implied; policy disposition. | Yes for any NO-GO alternative. |

## 2. R1.1 issue IDs — preserved IDs (9/9)

| R1.1 issue ID | R1.1 issue (short) | R1.1 status | R1.2 change / location | Evidence in R1.2 | PLAN_GAP_CLOSED | TECHNICAL_RISK_CLOSED | Residual risk | Future experiment? | Human? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **R11-TX-01** | State separation and success semantics (five durable states). | PLAN_GAP_CLOSED (R1.1); F-01 found remaining target-effect ambiguity, corrected in R12-STATE-01. | Retained; state rows now include target_effect and BLOCKED boundary §5.3.1; pre-PREPARED classifications §5.3.2. | R1.2 §5.3–5.3.2 | YES | **NO** | State transitions and target-effect boundary need tests. | Yes — TX-G1. | Yes for adoption/change. |
| **R11-TX-02** | Complete S01–S17 order/crash and alternative EF comparison. | PLAN_GAP_CLOSED (R1.1); F-03 adds pre-PREPARED classification in R12-PREPREP-01. | Retained; S01–S07 and S10–S16 crash columns revised; S07a/b/c split; pre-PREPARED class added. | R1.2 §5.3.2, §5.4, §5.4.1, §5.7, §5.8 | YES | **NO** | Actual crash outcomes and alternate-order comparison unverified. | Yes — S/SD tests. | Yes to select alternate order. |
| **R11-TX-03** | Anchor intent/final distinction, idempotency and timeout. | PLAN_GAP_CLOSED (R1.1); F-02 found identity inconsistency, corrected in R12-ANCHOR-01. | R1.2 §5.5.1 replaces ambiguous tuple with compared Model A/B; Model A recommended candidate; conflict/concurrency/query rules explicit. | R1.2 §5.5.1, §5.5 item 2, §5.8 cases 9–11 | YES | **NO** | Anchor identity choice, collision behavior and concurrency unverified. | Yes — TX-G1 cases 9–11. | Yes to select model/key scope. |
| **R11-TX-04** | Critical anchor/target failure combinations. | PLAN_GAP_CLOSED (R1.1); F-01 target-effect boundary added in R12-STATE-01. | Updated by §5.3.1 target-effect boundary and §5.5.1 identity model; case expectations updated. | R1.2 §5.3.1, §5.5, §5.8 cases 1–8 | YES | **NO** | Actual failure classification remains unverified. | Yes — fault injection. | Yes for any recovery/BLOCKED resolution. |
| **R11-TX-05** | Local-vs-anchor conflict and evidence authority. | PLAN_GAP_CLOSED | Retained and narrowed by §5.3.1; conflict remains RECOVERY_REQUIRED, later BLOCKED only with complete evidence fully determining target_effect and durability. | R1.2 §5.3.1, §5.5 item 7, §5.9 | YES | **NO** | Conflict reconciliation and authority evidence unverified. | Yes — TX-G1 case 12. | Yes for conflict resolution. |
| **R11-TX-06** | BLOCKED vs RECOVERY_REQUIRED and history. | PLAN_GAP_CLOSED (R1.1); F-01 refines the target-effect boundary in R12-STATE-01. | Refined by §5.3.1 target_effect rule; §5.3.2 pre-PREPARED classifications; markers durable; history append-only. | R1.2 §5.3.1–5.3.2, §5.5, §5.9 | YES | **NO** | Actual classification and recovery behavior unverified. | Yes — TX-G1/S/SD tests. | Yes for recovery decisions. |
| **R11-STG-01** | Staging file-vs-directory-vs-journal durability and nine SD boundaries. | PLAN_GAP_CLOSED (R1.1); F-03 refines pre-PREPARED coverage in R12-PREPREP-01. | Updated §5.3.2 and SD-01–SD-09 classifications; S07 split; pre-PREPARED crash classification. | R1.2 §5.3.2, §5.4 S01–S04/S07, §5.6 | YES | **NO** | Actual staging crash/hash/entry behavior unverified. | Yes — SD tests. | Yes for any cleanup/recovery. |
| **R11-GATE-01** | Pre-registered gate and initial 8 counterexamples. | PLAN_GAP_CLOSED (R1.1); expanded by R12-GATE-01. | R1.2 TX-G1 has 12 required cases plus retained 13–15 with the required per-case columns; gate fields updated. | R1.2 §5.8, §7.2 F3-G1 | YES | **NO** | Test outcome unverified. | Yes — TX-G1 only. | Yes to accept outcome; no implementation. |
| **R11-GOV-01** | Governance/evidence boundary and anti-hidden ambiguity. | PLAN_GAP_CLOSED | Retained; R1.2 adds target-effect/anchor-model/pre-PREPARED caveats; no scope expansion. | R1.2 §1.2, §5.1–5.5, §8, §9 | YES | **NO** | No technical evidence claimed; all decisions remain Human. | Yes — future independently reviewed research. | Yes to adoption/experiment. |

## 3. R1.2 new findings — required IDs (5/5)

| R1.2 finding ID | Original independent-review finding (short) | R1.1 status | R1.2 modification / location | Evidence in R1.2 | PLAN_GAP_CLOSED | TECHNICAL_RISK_CLOSED | Residual risk | Future experiment? | Human? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **R12-STATE-01** | **F-01:** target may already have changed but durability unclear; BLOCKED vs RECOVERY_REQUIRED boundary ambiguous. | OPEN / not previously defined. | §5.3 target-effect field; §5.3.1 decision table and fsync rules; revised BLOCKED/RECOVERY state entry and crash behavior; S10–S14/S16; §5.5 anchor failure; §6.4; TX-G1 cases 3–6,8,12; §7.2 F3-G1. | §5.3.1 states BLOCKED only when target effect and durability are fully determined; fsync failure after target write cannot be inferred unchanged; S10–S14/S16 and TX cases give unique classes. | YES | **NO** | Actual target-effect/durability behavior; classification must be tested and is not proven. | Yes — fsync-after-target, link/unlink, rename/parent-fsync tests. | Yes for any recovery/BLOCKED decision or change to boundary. |
| **R12-ANCHOR-01** | **F-02:** anchor idempotency tuple and conflict rules were logically inconsistent. | OPEN / R1.1 wording inconsistent. | §5.5.1 A/B model comparison and recommended Model A; §5.5 item 2; §5.9 decision; §5.8 cases 9–11; §6.4 retry. | Compared uniqueness, security, operability and recovery; Model A exact 10 rules (primary/aux indexes, lifecycle, concurrency, receipts, payload conflicts, cross-Change reuse, crash query, append-only conflict, no-new-key bypass); model not approved. | YES | **NO** | Global key collisions/DoS, atomic dedupe, anchor crash-loss and conflict protocol remain untested; Model B alternative not fully chosen. | Yes — TX-G1 cases 9–11 and anchor fault tests. | Yes — must select model and key scope before tests. |
| **R12-PREPREP-01** | **F-03:** pre-PREPARED crash may have no formal transaction state and was not covered by TX-G1 acceptance. | OPEN / R1.1 only had transient PREPARING. | New §5.3.2 non-formal classifications and 7-scenario map; §5.3 intro; S01–S07 and SD-01–SD-09; §5.7 crosswalk; §5.8 case 1; §5.9 decision list. | NO_DURABLE_TRANSACTION / ORPHAN_STAGING not formal state; staging existence/hash/file fsync not PREPARED; S07 file-fsync vs parent-fsync split; no auto promote/use/cleanup; evidence required. | YES | **NO** | Crash artifact/journal detection and fsync behavior unverified. | Yes — S01–S07/SD/TX-G1 case 1–2. | Yes for any cleanup/recovery decision. |
| **R12-GATE-01** | **F-03/F-01/F-02 acceptance:** TX-G1 had only the old 8 cases and no required per-case precondition/fault/evidence/unique class/forbidden/PASS-FAIL columns. | OPEN / gate not sufficient for new cases. | §5.8 rebuilt: 12 required cases + retained cases 13–15; gate fields updated; §7.2 F3-G1; §9 review requirements. | Each case 1–15 has precondition, fault point, expected evidence, unique classification, forbidden action and PASS/FAIL/UNVERIFIED; no unique class → UNVERIFIED/STOP; PASS not widened. | YES | **NO** | Actual gate results unknown; all cases must be run only after separate approval. | Yes — TX-G1 tests. | Yes to accept results; any implementation still needs separate decision. |
| **R12-GOV-01** | **Governance/risk boundary:** R1.2 must remain strict document-only, not close technical risk or authorize research. | OPEN / this revision governance requirement. | §1.2 boundaries; §5.1–5.5 caveats; §5.9 decisions; §8 sequencing; footer; all docs marked candidate. | R1.2 explicitly says design completeness ≠ experimental validation; fsync/VM/physical limits; anchor availability ≠ trust; final anchor ≠ local target proof; no auto order/model selection; no experiment authorized; all technical risk NO. | YES | **NO** | All technical risk remains; future research requires separate Human authorization and independent review. | Yes — only future authorized research. | Yes for any adoption/experiment/implementation. |

## 4. Coverage and cross-check

- Original R1 findings: **14/14** present (F1-01–F1-03, F2-01–F2-03, F3-01–F3-03, F4-01–F4-03, G-01, G-02).
- R1.1 issue IDs: **9/9** present (R11-TX-01–06, R11-STG-01, R11-GATE-01, R11-GOV-01).
- New R1.2 IDs: **5/5** present exactly as requested (R12-STATE-01, R12-ANCHOR-01, R12-PREPREP-01, R12-GATE-01, R12-GOV-01); total 28 IDs.
- Every row: `PLAN_GAP_CLOSED=YES` (document text only); `TECHNICAL_RISK_CLOSED=NO`; all residual technical questions remain UNVERIFIED.
- **S01–S17** and **SD-01–SD-09** and **B01–B14**, **FC-1–FC-7** remain covered in R1.2; no previous requirement deleted. F-03 pre-PREPARED classification is explicitly non-formal.
- **TX-G1**: 12 required R1.2 cases plus retained R1.1 cases 13–15. Old R1.1 cases map: old 1→13, old 2→5, old 3→14, old 4→7, old 5→8, old 6→1, old 7→15, old 8→12. All have unique classification and PASS/FAIL/UNVERIFIED; no outcome may be forced to PASS.
- No experiment, code, VM action, host/system change, implementation, risk acceptance, R-24 acceptance, B9 landing, or A1.1 was performed. R1/R1.1 baseline files are unchanged.

```text
PHASE 2F R1.2 FINDINGS CLOSURE MATRIX
14 ORIGINAL + 9 R1.1 + 5 R1.2 ISSUE IDS = 28
PLAN_GAP_CLOSED: YES (R1.2 CANDIDATE TEXT ONLY)
TECHNICAL_RISK_CLOSED: NO — ALL TECHNICAL RISKS REMAIN UNVERIFIED
R1.2 CANDIDATE: COMPLETE CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH
B+ : EXPERIMENTAL / RESEARCH ONLY
R-24: PROPOSED / NOT ACCEPTED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
M2.1 BASELINE: UNCHANGED
```
