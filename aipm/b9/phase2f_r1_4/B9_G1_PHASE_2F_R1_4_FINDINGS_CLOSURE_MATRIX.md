# B9 G1 Phase 2F — R1.4 Findings Closure Matrix

- Date: 2026-12-14
- R1.4 candidate: `B9_G1_PHASE_2F_RESEARCH_PLAN_R1_4_CANDIDATE.md`
- R1.3 baseline: `879b1fe339e128f5bb983113ad444ad7ecc663df`
- R1.2 baseline: `d6810f905a3c22f43f7d8e7344b4c9956bd6d6dd`
- R1.1 baseline: `b6f0ed085bc409eea3a544847f2c8154a7db8cf2`
- R1 baseline: `f8cdc7273c0113ebb6232a7bdd91b9ec4a5d3509`
- R0 baseline: `723d7f993f3c4db11908530dd94029fcb5feb7bf`
- Status: **COMPLETE CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH**
- Governance: **B+ EXPERIMENTAL / RESEARCH ONLY; R-24 NOT ACCEPTED; G1 NOT CLOSED; B9 NOT READY / NOT AUTHORIZED; A1.1 NOT AUTHORIZED; M2.1 UNCHANGED**

> **Document-gap closure only.** R1.4 is a plan candidate; it does not close technical risk, approve an architecture, accept risk, run an experiment or authorize implementation. Every row below has **TECHNICAL_RISK_CLOSED = NO**. No historical finding ID is deleted, renamed, merged or silently dropped. All previous IDs remain visible; status terms below are plan-text verdicts only.

## Legend

- **CLOSED AT PLAN LEVEL** — the plan text now contains the required distinction, test/evidence requirement and acceptance criterion. It does **not** mean implemented or proven.
- **PARTIALLY CLOSED** — some plan requirement is still incomplete. Not used for any R1.4 row.
- **OPEN** — no adequate plan response. Only used as the historical pre-response status of the new F-R13 findings.
- **SUPERSEDED** — allowed only with explicit evidence of replacement. Not used as a substitute for closure in this matrix.
- **TECHNICAL_RISK_CLOSED** — **NO for every row.** All technical claims remain UNVERIFIED until separately authorized evidence exists.

## 1. Preserved historical findings — original 14 R1 IDs

| Finding ID | Original finding (short) | R1.3 status | R1.4 status | R1.4 location / note | TECHNICAL_RISK_CLOSED | Residual technical risk / required future evidence |
| --- | --- | --- | --- | --- | --- | --- |
| **F1-01** | Old FD can write old inode; old-inode re-entry; path denial not FD revocation. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §3.2, §3.6–3.7 retained; no new change. | **NO** | Old FD/inode behavior and re-entry unverified; F1-G1 test required. |
| **F1-02** | Quiescence proof incomplete; no lsof/restart shortcut. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §3.4–3.5 retained. | **NO** | Race-free enumeration/manual-root feasibility unverified; Q1–Q6 tests. |
| **F1-03** | MAC/per-generation limits; drain/deny existing FDs. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §3.3–3.4 retained. | **NO** | MAC/FD behavior, entitlement and scope unverified; F1-G1 tests. |
| **F2-01** | Missing fallback policy for absent biometry/SE/remote/recovery. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §4.3 retained. | **NO** | Hardware/fallback outcomes and policy unverified; F2 tests. |
| **F2-02** | Missing signed-confirmation UI/key trust chain. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §4.4–4.6 retained. | **NO** | Secure Enclave/UI/key ACL/attestation unverified; F2-G1 tests. |
| **F2-03** | Missing observable display/full-hash acceptance. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §4.5 retained. | **NO** | Actual UI display, screenshot and human-factors evidence unknown. |
| **F3-01** | Recovery decision table missing; extended for historical attribution, Recovery Event persistence and Boot Locator. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §5.3, §5.3.1–5.3.6, §5.4, §5.6, §5.8 retain and extend explicit target/observation, registry, recovery-event, boot-locator and boot-discovery requirements. | **NO** | Crash/registry/recovery-event/locator behavior needs experiments; prior closure retained/refined. |
| **F3-02** | Seven failure classes conflated. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §5.2, §5.4 retains FC-1..FC-7. | **NO** | Class-specific behavior; FC-6/7 require separate approved lab. |
| **F3-03** | Directory-entry fsync and audit-head durability missing. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §5.3.3–5.3.6 retains Registry Head/file/parent durability and adds RE parent fsync/Boot Locator parent fsync; §5.4 S06R/S07R/S14R/S16R retained. | **NO** | Registry, Head, Recovery Event, Locator, parent fsync and crash behavior unverified. |
| **F4-01** | Fork/split-view/replay omitted. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §6.2–6.3 retained. | **NO** | Independent anchor and detection capability unverified. |
| **F4-02** | Audit fail-closed missing; now also requires boot discovery gate. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §6.4 retains Registry loss/conflict; adds Locator/Recovery Event fail-closed; no service before full scan. | **NO** | Actual audit/anchor/registry/recovery-event/locator fault behavior unverified. |
| **F4-03** | Same-host different-UID anchor not root-independent. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §6.2 retained. | **NO** | Root/admin trust limit remains; external anchor assumptions unverified. |
| **G-01** | Decision gates vague; now includes new TX-G1 cases. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §7.1–7.2; F3-G1 includes the 45-combination map, RE-first and Boot Locator, and 70 cases. | **NO** | Gate outcomes not run. |
| **G-02** | No explicit F1/F2 NO-GO disposition. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §7.3, §5.9 retained. | **NO** | No-go alternative decisions still Human. |

## 2. Preserved R1.1 issue IDs (9/9)

| R1.1 ID | Issue (short) | R1.3 status | R1.4 status | R1.4 location / note | TECHNICAL_RISK_CLOSED | Residual unknown / future evidence |
| --- | --- | --- | --- | --- | --- | --- |
| **R11-TX-01** | State separation/success semantics. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §5.3; state definitions refined by §5.3.1 three dimensions and §5.3.1.E historical precedence. | **NO** | State model and evidence unverified; TX-G1. |
| **R11-TX-02** | S01–S17 order/crash and EF comparison. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §5.4 retains S06R/S07R/S14R/S16R and updates B1/B2 crash cells. | **NO** | Full S/Registry/recovery-event crash matrix not run. |
| **R11-TX-03** | Anchor identity/idempotency/timeout. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | Anchor Model A/B comparison retained §5.5.1; R1.4 anchor failure mapping follows B1/B2. | **NO** | Identity/concurrency/anchor crash not tested. |
| **R11-TX-04** | Critical anchor/target failure combinations. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §5.3.1 full map, historical attribution and §5.5; TX T01–T15/G. | **NO** | Failure classification/effect attribution unverified. |
| **R11-TX-05** | Local-vs-anchor conflict/evidence authority. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §5.3.1, §5.5 item 7, §5.3.5 G, §5.3.6. | **NO** | Conflict/boot reconciliation untested. |
| **R11-TX-06** | BLOCKED vs RECOVERY_REQUIRED/history. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §5.3.1 full 45-combination map, finite B1/B2 only; no automatic transition. | **NO** | Classification/recovery behavior unverified. |
| **R11-STG-01** | Staging/SD durability boundaries. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §5.3.2, §5.4 S06R/S07R, §5.6 retained; RECOVERY_REQUIRED and RE preserve recovery facts. | **NO** | Staging/registry/RE durability interactions unverified. |
| **R11-GATE-01** | Pre-registered gate/8 counterexamples. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §5.8 retains 1–15 and adds/updates T01–T15, G01–G12, M01–M16, L01–L10. | **NO** | Gate results not produced. |
| **R11-GOV-01** | Governance/evidence boundary. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §1.2, §8, §9, footers retained. | **NO** | All future research/implementation requires Human authority. |

## 3. Preserved R1.2 issue IDs (5/5)

| R1.2 ID | Issue (short) | R1.3 status | R1.4 status | R1.4 location / note | TECHNICAL_RISK_CLOSED | Residual unknown / future evidence |
| --- | --- | --- | --- | --- | --- | --- |
| **R12-STATE-01** | BLOCKED vs RECOVERY_REQUIRED target-effect boundary. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §5.3.1 completes the two-time semantics, 45-combination map and B1/B2 closed list; §5.4 S09–S16; §6.4; TX T01–T15. | **NO** | Whether implementation can establish each dimension and map states unverified. |
| **R12-ANCHOR-01** | Anchor identity and conflict semantics. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §5.5.1 retained; Anchor Identity object retained; T/G/M conflicts mapped; B1/B2 for BLOCKED. | **NO** | Identity model selection/concurrency/crash untested. |
| **R12-PREPREP-01** | Pre-PREPARED crash classification. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §5.3.2 retained; Registry pre-entry and RE-not-Journal branches added. | **NO** | Pre-PREPARED/journal/recovery-event behavior unverified. |
| **R12-GATE-01** | TX-G1 cases + retained 15. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §5.8 retains all previous cases and adds T11–T15, M01–M16, L01–L10; total 70 rows. | **NO** | All test outcomes unverified. |
| **R12-GOV-01** | Strict document-only governance. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.4 §1.2, §5.3.6, §8, §9 retained; no authorization. | **NO** | No technical closure. |

## 4. Preserved R1.3 findings and R1.3 issue IDs (6/6)

| ID | Source / issue | R1.3 status | R1.4 status | R1.4 response and location | PLAN_GAP_CLOSED | TECHNICAL_RISK_CLOSED | Residual technical risk / evidence needed | Future experiment? / Human? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **F-R12-01** | ChatGPT review: RECOVERY_REQUIRED durability and restart discovery incomplete. | CLOSED AT PLAN LEVEL | **CLOSED AT PLAN LEVEL** | R1.3 Registry §§5.3.3–5.3.6 retained; R1.4 §5.3.4 adds RE-first/RE/Marker/Boot Locator; §5.4; §6.4; §8. | YES | **NO** | No actual Registry/Head/scan/RE/Locator behavior tested; all models UNVERIFIED. | Yes — registry/RE/Locator fault tests; Human selects model/authorizes rebuild/migration. |
| **F-R12-02** | ChatGPT review: target_effect mixes transaction write effect and actual target state. | CLOSED AT PLAN LEVEL | **CLOSED AT PLAN LEVEL** | R1.3 §5.3.1 three-dimension split retained and completed by R1.4 historical/time semantics, full 45-combo map, T10/T11–T15. | YES | **NO** | Attribution, historical durability and observation evidence not experimentally validated. | Yes — T01–T15 and S/SD tests; Human for recovery/BLOCKED decisions. |
| **R13-RECOVERY-01** | Recovery Registry durability and restart discovery. | CLOSED AT PLAN LEVEL | **CLOSED AT PLAN LEVEL** | R1.3 models A/B/C and object/fault/boot gate retained; R1.4 §5.3.4.1–5.3.4.5 defines RE-first and Boot Locator closure; §5.3.5 A–L. | YES | **NO** | Registry architecture, Recovery Event durability, Marker pointer, boot locator, cross-store ordering, scan completeness and failure behavior UNVERIFIED. Registry/RE/Marker loss or unconfirmed checkpoint = global STOP, not automatic formal downgrade. | Yes — G01–G12, M01–M16, L01–L10 and boundary tests; Human for model/locator/rebuild/migration. |
| **R13-TARGET-01** | transaction_effect and target_observation separation. | CLOSED AT PLAN LEVEL | **CLOSED AT PLAN LEVEL** | R1.4 §5.3.1 historical effect, current observation, D-WRITE/D-HISTORY; §5.4 S09–S16; §5.5; §6.4; T01–T15. | YES | **NO** | No evidence that implementation can establish all dimensions/time scopes uniquely or attribute writes. | Yes — T01–T15 and S/SD tests; Human for uncertain states. |
| **R13-GATE-01** | New gate coverage (22 new cases in R1.3). | CLOSED AT PLAN LEVEL | **CLOSED AT PLAN LEVEL** | R1.3 all 15+10T+12G retained; R1.4 adds/updates T10/T11–T15/M01–M16/L01–L10; total 70 rows. | YES | **NO** | Gate results absent; all cases remain unexecuted. | Yes — after separate authorization; no PASS claimed. |
| **R13-GOV-01** | Strict governance/authorization boundary. | CLOSED AT PLAN LEVEL | **CLOSED AT PLAN LEVEL** | R1.4 §1.2, §1.3, §5.1–5.2, §8, §9, footers; candidate not adopted; no experiment/implementation/risk acceptance. | YES | **NO** | No technical risk closed; future decisions remain Human. | Yes — future independent review only. |

## 5. New R1.4 external findings and R1.4 issue IDs (7/7)

| ID | Source / issue | Prior status | R1.4 status | R1.4 response and location | PLAN_GAP_CLOSED | TECHNICAL_RISK_CLOSED | Residual technical risk / evidence needed | Future experiment? / Human? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **F-R13-01** | ChatGPT R1.3 review: Recovery Marker/Journal write order inconsistent; no complete recovery-record branch when Journal unavailable. | OPEN | **CLOSED AT PLAN LEVEL** | §5.3.4 rebuilt: §5.3.4.1 comparison selects RE-first; §5.3.4.2 Recovery Event (RE), Marker pointer; §5.3.4.3–4 write order/A–H; §5.3.4.5 scan reconciliation; §5.3.6 mandatory RE scan; §5.8 M01–M16; §6.4. | YES | **NO** | RE file/parent fsync, Marker pointer, Journal safety cases, RE/Journal/Registry discovery and scan behavior all UNVERIFIED. | Yes — M01–M16 plus S/SD/G cases; Human for recovery actions. |
| **F-R13-02** | ChatGPT R1.3 review: T10 conflated historical transaction write effect with current target observation; durability time undefined; BLOCKED map incomplete. | OPEN | **CLOSED AT PLAN LEVEL** | §5.3.1 temporal definition and full 45-combo map; B1/B2 closed list; §5.3/§5.4/§5.5/§6.4 updated; T10 rewritten; T11–T15 added; §7.2/§9 updated. | YES | **NO** | Historical attribution, D-WRITE/D-HISTORY scope and the 45-combo behavior remain unexecuted/unverified. | Yes — T01–T15 and 45-combo map tests; Human for recovery. |
| **F-R13-03** | ChatGPT R1.3 review: Recovery Registry Model B fixed boot locator lacks independent object definition and persistence/recovery rules. | OPEN | **CLOSED AT PLAN LEVEL** | §5.3.4.2 Boot Locator object row; §5.3.4.3 BL-1–BL-10 identity/init/path/durability/binding/detection/migration/missing/Human/threat; §5.3.6 validation state; §5.9; §5.8 L01–L10. | YES | **NO** | Actual Locator file/path/protection/fsync/rollback/migration behavior UNVERIFIED; root/admin and same-device limits remain. | Yes — L01–L10 and migration tests; Human for path/generation/recovery authorization. |
| **R14-MARKER-01** | R1.4 issue: independent Recovery Event-first record strategy and Journal-unavailable branch. | N/A — new R1.4 ID | **CLOSED AT PLAN LEVEL** | §5.3.4.1–5.3.4.5: RE-first comparison; RE/Recovery Event Log; Marker pointer; optional Journal mirror only case A; A–H/M cases; §5.4/§5.3.6/§6.4; footer. | YES | **NO** | No actual recovery-event durability/order/Journal-failure behavior tested; no implementation. | Yes — M01–M16 + S boundaries; Human chooses/authorizes recovery. |
| **R14-HISTORY-01** | R1.4 issue: historical transaction effect and time-scoped durability. | N/A — new R1.4 ID | **CLOSED AT PLAN LEVEL** | §5.3.1.A–C historical effect vs current observation; D-WRITE/D-HISTORY; §5.3.1.E post-COMMITTED drift; §5.4 S09–S16; T10–T15. | YES | **NO** | Historical causal proof and post-restart evidence survival unverified; no test results. | Yes — T10–T15/45-combo tests; Human for recovery classification. |
| **R14-LOCATOR-01** | R1.4 issue: Boot Locator independent identity, persistence, validation and migration rules. | N/A — new R1.4 ID | **CLOSED AT PLAN LEVEL** | §5.3.4.2 Boot Locator row; §5.3.4.3 BL-1–BL-10; §5.3.6; §5.9; §6.4; §5.8 L01–L10. | YES | **NO** | Same root/admin and storage/rollback limits; no locator/migration experiment. | Yes — L01–L10 and Boot Locator migration tests; Human for locator creation/recovery. |
| **R14-MAP-01** | R1.4 issue: exhaustive 3×5×3 mapping and finite BLOCKED whitelist. | N/A — new R1.4 ID | **CLOSED AT PLAN LEVEL** | §5.3.1.D all 45 combinations; B1/B2 only BLOCKED; all other determined/uncertain → RECOVERY_REQUIRED or invalid/STOP; T14/T14b/T14c; §5.4 S/§6.4/§7.2/§9. | YES | **NO** | Mapping not exercised by authorized tests; all outcomes UNVERIFIED. | Yes — full TX-G1; no PASS claimed. |

## 6. Coverage and cross-consistency check

- **Finding ID retention:** original **14** (F1-01–F1-03, F2-01–F2-03, F3-01–F3-03, F4-01–F4-03, G-01, G-02) + R1.1 **9** (R11-TX-01–06, R11-STG-01, R11-GATE-01, R11-GOV-01) + R1.2 **5** (R12-STATE-01, R12-ANCHOR-01, R12-PREPREP-01, R12-GATE-01, R12-GOV-01) + R1.3 **6** (F-R12-01, F-R12-02, R13-RECOVERY-01, R13-TARGET-01, R13-GATE-01, R13-GOV-01) + R1.4 **7** (F-R13-01, F-R13-02, F-R13-03, R14-MARKER-01, R14-HISTORY-01, R14-LOCATOR-01, R14-MAP-01) = **41 rows**. No prior ID is removed, renamed or merged.
- **Plan status:** every historical row and every new R1.4 row is **CLOSED AT PLAN LEVEL** for plan text; no row is marked SUPERSEDED, and none is technically closed. Every row has **TECHNICAL_RISK_CLOSED = NO**.
- **Recovery-record order:** §5.3.4 no longer says "marker → Journal → Registry". It selects RE-first: immutable Recovery Event file → RE file fsync + RE parent fsync → optional (non-authoritative) Marker pointer → Registry `RECOVERY_EVENT_POINTER` (segment file fsync + Registry parent fsync + atomic Head temp file fsync → rename → Registry parent fsync) → optional Journal mirror only case A (file fsync + Journal parent fsync → Registry mirror pointer). The A–H cases and M01–M16 state each branch. Marker, RE and Registry are not formal-state evidence.
- **Historical effect vs current observation:** `transaction_effect` remains `WRITE_EFFECT_CONFIRMED` after later external modification/deletion of the target (T10–T12/T14/T15). `target_observation` changes to OTHER or MISSING. `durability_evidence` evaluates D-WRITE and D-HISTORY separately; current target preservation is `target_observation`. All 45 combinations are present, and B1/B2 are the only BLOCKED cases. No vague "another fully determined unsafe state" remains.
- **Boot Locator:** §5.3.4.2–§5.3.4.3 define the object's identity (locator_id, registry_id, generation, hash), first creation, fixed path/protection boundary, content/parent fsync ordering, binding to Registry ID/generation/head baseline, deletion/replacement/rollback/wrong-Registry detection, migration/upgrade; missing/corrupt/unreadable STOP; Human-authorized recovery; independence from Journal paths; root/admin and same-device limits. §5.3.6 validates Locator before Registry; L01–L10 cover the failure classes.
- **Recovery state vocabularies:** the five formal states remain `PREPARED`, `TARGET_COMMITTED`, `COMMITTED`, `BLOCKED`, `RECOVERY_REQUIRED`. `NO_DURABLE_TRANSACTION`, `ORPHAN_STAGING`, discovery state, Registry persistence state, Boot Locator state and Recovery Event/Marker state are non-formal. No RE/Marker/Registry/Locator is a formal state proof.
- **TX-G1 integrity:** R1.3's 37 rows are retained; T10 is revised; R1.4 adds T11–T15 (T14/T14b/T14c; 7 new T rows), M01–M16 and L01–L10. Total **70 rows** = 15 original + 17 T rows (T01–T15 with T14/T14b/T14c) + 12 G + 16 M + 10 L. The complete 45-combination map is §5.3.1.D. No case gets more than its specified allowed classification; unresolved outcomes are UNVERIFIED/STOP.
- **Cross-reference checks:** §5.3.1.D/E, §5.3.4.1–5.3.4.5, §5.3.5, §5.3.6, §5.4, §5.5.1, §5.7, §5.8, §5.9, §6.4, §7.2 F3-G1 and §9 reference the same three dimensions, RE-first order, Boot Locator and B1/B2 whitelist. No remaining "marker→Journal→Registry required" statement and no open-ended BLOCKED phrase.
- **No action side effects:** no experiment/test/code/prototype/VM/host/system/AIPM change; no risk acceptance, R-24 acceptance, B9 landing, A1.1, R1.4 adoption or Phase 2F start. This section is document consistency only, not independent technical validation.

```text
PHASE 2F R1.4 FINDINGS CLOSURE MATRIX
14 ORIGINAL + 9 R1.1 + 5 R1.2 + 6 R1.3 + 7 R1.4 IDs PRESERVED/RECORDED
F-R13-01, F-R13-02, F-R13-03 + R14-MARKER-01, R14-HISTORY-01, R14-LOCATOR-01, R14-MAP-01 RECORDED
ALL HISTORICAL / NEW PLAN-GAP STATUS: CLOSED AT PLAN LEVEL
TECHNICAL_RISK_CLOSED: NO — ALL TECHNICAL RISKS REMAIN UNVERIFIED
R1.4: COMPLETE CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH
B+ : EXPERIMENTAL / RESEARCH ONLY
R-24: PROPOSED / NOT ACCEPTED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
M2.1 BASELINE: UNCHANGED
```
