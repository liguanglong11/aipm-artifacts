# B9 G1 Phase 2F — R1.3 Findings Closure Matrix

- Date: 2026-12-14
- R1.3 candidate: `B9_G1_PHASE_2F_RESEARCH_PLAN_R1_3_CANDIDATE.md`
- R1.2 baseline: `d6810f905a3c22f43f7d8e7344b4c9956bd6d6dd`
- R1.1 baseline: `b6f0ed085bc409eea3a544847f2c8154a7db8cf2`
- R1 baseline: `f8cdc7273c0113ebb6232a7bdd91b9ec4a5d3509`
- R0 baseline: `723d7f993f3c4db11908530dd94029fcb5feb7bf`
- Status: **COMPLETE CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH**
- Governance: **B+ EXPERIMENTAL / RESEARCH ONLY; R-24 NOT ACCEPTED; G1 NOT CLOSED; B9 NOT READY / NOT AUTHORIZED; A1.1 NOT AUTHORIZED; M2.1 UNCHANGED**

> **Document-gap closure only.** R1.3 is a plan candidate; it does not close technical risk, approve an architecture, accept risk, run an experiment or authorize implementation. Every row below has **TECHNICAL_RISK_CLOSED = NO**. No historical finding ID is deleted, renamed, merged or silently dropped. All previous IDs remain visible; status terms below are plan-text verdicts only.

## Legend

- **CLOSED AT PLAN LEVEL** — the plan text now contains the required distinction, test/evidence requirement and acceptance criterion. It does **not** mean implemented or proven.
- **PARTIALLY CLOSED** — some plan requirement is still incomplete. It must not be used if the corresponding R1.3 text fully covers the identified plan gap.
- **OPEN** — no adequate plan response.
- **SUPERSEDED** — allowed only with explicit evidence of replacement. Not used as a substitute for closure in this matrix.
- **TECHNICAL_RISK_CLOSED** — **NO for every row.** All technical claims remain UNVERIFIED until separately authorized evidence exists.

## 1. Preserved historical findings — original 14 R1 IDs

| Finding ID | Original finding (short) | R1.2 status | R1.3 status | R1.3 location / note | TECHNICAL_RISK_CLOSED | Residual technical risk / required future evidence |
| --- | --- | --- | --- | --- | --- | --- |
| **F1-01** | Old FD can write old inode; old-inode re-entry; path denial not FD revocation. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §3.2, §3.6–3.7 retained; no new change. | **NO** | Old FD/inode behavior and re-entry unverified; F1-G1 test required. |
| **F1-02** | Quiescence proof incomplete; no lsof/restart shortcut. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §3.4–3.5 retained. | **NO** | Race-free complete enumeration/manual-root feasibility unverified; Q1–Q6 tests. |
| **F1-03** | MAC/per-generation limits; drain/deny existing FDs. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §3.3–3.4 retained. | **NO** | MAC/FD behavior, entitlement and scope unverified; F1-G1 tests. |
| **F2-01** | Missing fallback policy for absent biometry/SE/remote/recovery. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §4.3 retained. | **NO** | Hardware/fallback outcomes and policy unverified; F2 tests. |
| **F2-02** | Missing signed-confirmation UI/key trust chain. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §4.4–4.6 retained. | **NO** | Secure Enclave/UI/key ACL/attestation unverified; F2-G1 tests. |
| **F2-03** | Missing observable display/full-hash acceptance. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §4.5 retained. | **NO** | Actual UI display, screenshot and human-factors evidence unknown. |
| **F3-01** | Recovery decision table missing, now extended for target observation and Registry. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §5.3–5.3.6, §5.4, §5.6, §5.8 add explicit target/observation, registry, and boot discovery requirements. | **NO** | Crash/registry/discovery behavior needs experiments; prior closure retained/refined. |
| **F3-02** | Seven failure classes conflated. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §5.2, §5.4 retained FC-1..FC-7. | **NO** | Class-specific behavior; FC-6/7 require separate approved lab. |
| **F3-03** | Directory-entry fsync and audit-head durability missing. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §5.3.3–5.3.6 add Registry Head/file/parent durability; §5.4 S06R/S07R/S14R/S16R; §5.6 retained. | **NO** | Registry, Head, parent fsync and crash behavior unverified. |
| **F4-01** | Fork/split-view/replay omitted. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §6.2–6.3 retained. | **NO** | Independent anchor and detection capability unverified. |
| **F4-02** | Audit fail-closed missing; now also requires boot discovery gate. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §6.4 adds §5.3.6 startup gate, Registry loss/conflict fail-closed; retained. | **NO** | Actual audit/anchor/registry fault behavior unverified. |
| **F4-03** | Same-host different-UID anchor not root-independent. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §6.2 retained. | **NO** | Root/admin trust limit remains; external anchor assumptions unverified. |
| **G-01** | Decision gates vague; now includes new TX-G1 cases. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §7.1–7.2; F3-G1 updated for three dimensions, Registry and all cases. | **NO** | Gate outcomes not run. |
| **G-02** | No explicit F1/F2 NO-GO disposition. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §7.3, §5.9 retained. | **NO** | No-go alternative decisions still Human. |

## 2. Preserved R1.1 issue IDs (9/9)

| R1.1 ID | Issue (short) | R1.2 status | R1.3 status | R1.3 location / note | TECHNICAL_RISK_CLOSED | Residual unknown / future evidence |
| --- | --- | --- | --- | --- | --- | --- |
| **R11-TX-01** | State separation/success semantics. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §5.3; state definitions refined by §5.3.1 three dimensions. | **NO** | State model and evidence unverified; TX-G1. |
| **R11-TX-02** | S01–S17 order/crash and EF comparison. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §5.4 adds S06R/S07R/S14R/S16R and updated crash cells. | **NO** | Full S/Registry crash matrix not run. |
| **R11-TX-03** | Anchor identity/idempotency/timeout. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | Anchor Model A/B comparison retained §5.5.1; R1.3 anchor IDs added to object table. | **NO** | Identity/concurrency/anchor crash not tested. |
| **R11-TX-04** | Critical anchor/target failure combinations. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §5.3.1 split dimensions and §5.5 updated; TX cases T01–T10/G. | **NO** | Failure classification/effect attribution unverified. |
| **R11-TX-05** | Local-vs-anchor conflict/evidence authority. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §5.3.1, §5.5 item 7, §5.3.5 G, §5.3.6. | **NO** | Conflict/boot reconciliation untested. |
| **R11-TX-06** | BLOCKED vs RECOVERY_REQUIRED/history. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §5.3.1 replaces one field with three dimensions; no auto transition. | **NO** | Classification/recovery behavior unverified. |
| **R11-STG-01** | Staging/SD durability boundaries. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §5.3.2, §5.4 S06R/S07R, §5.6 retained; Registry pre-entry before S07a. | **NO** | Staging/registry durability interactions unverified. |
| **R11-GATE-01** | Pre-registered gate/8 counterexamples. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §5.8 retains cases 1–15 and adds T01–T10/G01–G12. | **NO** | Gate results not produced. |
| **R11-GOV-01** | Governance/evidence boundary. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §1.2, §8, §9, footers retained. | **NO** | All future research/implementation requires Human authority. |

## 3. Preserved R1.2 issue IDs (5/5)

| R1.2 ID | Issue (short) | R1.2 status | R1.3 status | R1.3 location / note | TECHNICAL_RISK_CLOSED | Residual unknown / future evidence |
| --- | --- | --- | --- | --- | --- | --- |
| **R12-STATE-01** | BLOCKED vs RECOVERY_REQUIRED target-effect boundary. | CLOSED AT PLAN LEVEL (R1.2) | **CLOSED AT PLAN LEVEL** (completed by R13-TARGET-01 and three-dimension model) | R1.3 §5.3.1 supersedes its one-field formulation; §5.4 S09–S16; §5.5, §6.4, TX T01–T10. | **NO** | Whether implementation can establish each dimension and map states unverified. |
| **R12-ANCHOR-01** | Anchor identity and conflict semantics. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §5.5.1 retained; Anchor Identity object in §5.3.4; T/G conflict cases. | **NO** | Identity model selection/concurrency/crash untested. |
| **R12-PREPREP-01** | Pre-PREPARED crash classification. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §5.3.2 retained; Registry pre-entry adds discovery cases. | **NO** | Pre-PREPARED/journal/directory behavior unverified. |
| **R12-GATE-01** | TX-G1 12 cases + retained 15. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §5.8 retains all 15 and adds T01–T10/G01–G12; F3-G1 updated. | **NO** | All test outcomes unverified. |
| **R12-GOV-01** | Strict document-only governance. | CLOSED AT PLAN LEVEL | CLOSED AT PLAN LEVEL | R1.3 §1.2, §5.3.6, §8, §9 retained. | **NO** | No technical closure. |

## 4. New external findings and R1.3 issue IDs

| ID | Source / issue | R1.2 status | R1.3 status | R1.3 response and location | PLAN_GAP_CLOSED | TECHNICAL_RISK_CLOSED | Residual technical risk / evidence needed | Future experiment? / Human? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **F-R12-01** | ChatGPT review: RECOVERY_REQUIRED durability and restart discovery incomplete. | OPEN | **CLOSED AT PLAN LEVEL** | Registry §§5.3.3–5.3.6: candidate comparison, 8 objects, faults A–L, boot gate, non-formal state vocabularies; S06R/S07R/S14R/S16R; §6.4/§8. | YES | **NO** | No actual Registry/Head/scan behavior tested; all models UNVERIFIED. | Yes — future registry fault tests; Human selects model/authorizes rebuild. |
| **F-R12-02** | ChatGPT review: target_effect mixes transaction write effect and actual target state. | OPEN | **CLOSED AT PLAN LEVEL** | §5.3.1: three independent dimensions + formal mapping; S09; state table; TX T01–T10, case 6; §5.5/§6.4/F3-G1. | YES | **NO** | Attribution and observation evidence not experimentally validated. | Yes — T01–T10 tests; Human for recovery/BLOCKED decisions. |
| **R13-RECOVERY-01** | Recovery Registry durability and restart discovery. | N/A — new R1.3 ID | **CLOSED AT PLAN LEVEL** | §5.3.3–5.3.6: Registry Models A/B/C compared, Registry Model B + C-scan recommended candidate, objects/durability, faults A–L, startup gate; §5.4; §6.4; §8. | YES | **NO** | Registry architecture, boot locator, Head, cross-store ordering, scan completeness and failure behavior UNVERIFIED. Registry loss/unconfirmed checkpoint = global STOP; it must not automatically downgrade a formal state independently established by intact Journal + target/evidence + Anchor. | Yes — G01–G12 plus all boundary tests; Human for model/locator/rebuild. |
| **R13-TARGET-01** | transaction_effect and target_observation separation. | N/A — new R1.3 ID | **CLOSED AT PLAN LEVEL** | §5.3.1 definitions and mapping; §5.3 state definitions; §5.4 S09–S16; §5.5, §6.4; TX T01–T10 and updated case 6. | YES | **NO** | No evidence that implementation can establish all dimensions uniquely or attribute writes. | Yes — T01–T10 and S/SD tests; Human for uncertain states. |
| **R13-GATE-01** | New gate coverage (22 new cases). | N/A — new R1.3 ID | **CLOSED AT PLAN LEVEL** | §5.8: all prior 15 cases retained, R1.3 T01–T10 and G01–G12 added; fields include preconditions, fault, evidence, classification, forbidden, PASS/FAIL/UNVERIFIED/STOP; only 22 new cases. | YES | **NO** | Gate results absent; all cases remain unexecuted. | Yes — after separate authorization; no PASS claimed. |
| **R13-GOV-01** | Strict governance/authorization boundary. | N/A — new R1.3 ID | **CLOSED AT PLAN LEVEL** | §1.2, §1.3, §5.1–5.2, §8, §9, footers; candidate not adopted; no experiment/implementation/risk acceptance. | YES | **NO** | No technical risk closed; future decisions remain Human. | Yes — future independent review only. |

## 5. Coverage and cross-consistency check

- Historical IDs preserved: **14 original + 9 R1.1 + 5 R1.2 = 28**; new review findings **F-R12-01/F-R12-02** and R1.3 issue IDs **R13-RECOVERY-01, R13-TARGET-01, R13-GATE-01, R13-GOV-01** are listed. No ID is removed/renamed/merged.
- Every historical row is marked **CLOSED AT PLAN LEVEL** for plan text; none is marked SUPERSEDED, and no technical row is closed. `TECHNICAL_RISK_CLOSED=NO` throughout.
- The five formal transaction states remain `PREPARED`, `TARGET_COMMITTED`, `COMMITTED`, `BLOCKED`, `RECOVERY_REQUIRED`; `NO_DURABLE_TRANSACTION`, `ORPHAN_STAGING`, recovery discovery state and Registry persistence state are explicitly non-formal.
- `transaction_effect` (NO_WRITE_EFFECT_PROVEN / WRITE_EFFECT_CONFIRMED / WRITE_EFFECT_UNCERTAIN), `target_observation` (EXPECTED_PRE / EXPECTED_POST / OTHER / MISSING / AMBIGUOUS) and `durability_evidence` (DURABLE_CONFIRMED / DURABILITY_UNPROVEN / NOT_APPLICABLE_NO_WRITE) are independently defined and mapped in §5.3.1. Hash equality is explicitly not attribution.
- S01–S17, SD-01–SD-09, B01–B14 and FC-1–FC-7 remain present; R1.3 adds Registry substeps S06R/S07R/S14R/S16R and Registry fault cases G01–G12. S09 now distinguishes external target change from transaction write. TX-G1 retains cases 1–15 and adds T01–T10 (10) and G01–G12 (12).
- Registry vs Journal: neither is absolute state truth; §5.3.4 assigns Registry a discovery index/hint role; formal state requires Journal + target/evidence + Anchor. Boot gate §5.3.6 requires no formal-write service until complete clean scan. Registry loss/unconfirmed checkpoint/Head issue → global STOP; a formal state independently established from intact Journal + target/evidence + Anchor is retained, not downgraded. If the transaction state itself is unresolved or contradicted → RECOVERY_REQUIRED/STOP.
- The §5.3.3 comparison covers persistence dependency, single point failure, directory-entry loss, file-without-entry, Registry/Journal conflict, Registry corruption, broker/system crash, discovery completeness, concurrency, verifiability, complexity and security boundary. Registry Model B + C-style scan is only a recommended candidate, not adopted; all models remain UNVERIFIED.
- **No experiment/test was run; no code/prototype/VM/host/system change; no AIPM edit; no risk acceptance, R-24 acceptance, landing, A1.1 or R1.3 adoption.** This check is document consistency only, not independent technical validation.

```text
PHASE 2F R1.3 FINDINGS CLOSURE MATRIX
14 ORIGINAL + 9 R1.1 + 5 R1.2 IDs PRESERVED
F-R12-01, F-R12-02 + R13-RECOVERY-01, R13-TARGET-01, R13-GATE-01, R13-GOV-01 RECORDED
ALL HISTORICAL / NEW PLAN-GAP STATUS: CLOSED AT PLAN LEVEL
TECHNICAL_RISK_CLOSED: NO — ALL TECHNICAL RISKS REMAIN UNVERIFIED
R1.3: COMPLETE CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH
B+ : EXPERIMENTAL / RESEARCH ONLY
R-24: PROPOSED / NOT ACCEPTED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
M2.1 BASELINE: UNCHANGED
```
