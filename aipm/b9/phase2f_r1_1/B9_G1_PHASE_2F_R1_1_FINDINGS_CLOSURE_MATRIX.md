# B9 G1 Phase 2F — R1.1 Findings Closure Matrix

- Date: 2026-12-14
- R1.1 candidate: `B9_G1_PHASE_2F_RESEARCH_PLAN_R1_1_CANDIDATE.md`
- R1 baseline: `f8cdc7273c0113ebb6232a7bdd91b9ec4a5d3509`
- R0 baseline: `723d7f993f3c4db11908530dd94029fcb5feb7bf`
- Review baseline: `61b8867fcbf46193f998071593f074812278b96c`
- Status: **CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH**
- B+ : **EXPERIMENTAL / RESEARCH ONLY**; R-24: **PROPOSED / NOT ACCEPTED**; G1: **CLOSURE NOT ACHIEVED**; B9: **NOT READY / NOT AUTHORIZED**; A1.1: **NOT AUTHORIZED**; M2.1 baseline: **UNCHANGED**

> **This task closes plan-document gaps only.** It does not close any technical risk, prove any protocol, accept any risk, or authorize any experiment or implementation. This matrix preserves all 14 original Finding IDs and adds R1.1 issue IDs for the transaction-ordering/state/staging revision.

## Legend

| Label | Meaning |
| --- | --- |
| **PLAN_GAP_CLOSED** | R1.1 now contains the required distinction, state/transition rule, test, negative control, evidence and acceptance criterion that was missing. |
| **TECHNICAL_RISK_CLOSED** | **NO for every row.** No implementation, reproduced experiment or production evidence exists here. Claims remain UNVERIFIED. |
| **Required experiment / evidence** | The future separately authorized work that could move the technical question from UNVERIFIED toward PASS/FAIL. It was not run here. |
| **Human decision** | Decision/acceptance that remains with Human (not the broker, anchor, admin UID or research author). |

## A. Original R1 findings — preserved IDs

All original finding IDs remain present. R1.1 does not remove, renumber or downgrade them. F3-01/F3-03 are refined by the new state/order/staging sections; the other requirements are retained.

| Finding ID | R1.1 sections | R1.1 revision content | Plan gap | Technical risk | Required experiment / evidence | Human decision needed? |
| --- | --- | --- | --- | --- | --- | --- |
| **F1-01** | §3.2, §3.3, §3.6, §3.7 | R1 triple target F1-T1/T2/T3 (new path/old FD/old-inode re-entry), tests/negative controls and no-go retained without change. | **PLAN_GAP_CLOSED** | **NO — UNVERIFIED** | Future F1-G1 FD/inode/hardlink/rename/backup tests with inode identity; see §3.2/§3.6. | Yes if any residual risk or design change is proposed; otherwise strict no-go. |
| **F1-02** | §3.4, §3.5, §3.6, §3.7 | Q1–Q6 quiescence proof, process/FD/inode scope, stable scans, evidence and STOP retained. | **PLAN_GAP_CLOSED** | **NO — UNVERIFIED** | Future complete process/FD/inode enumeration and stability evidence; §3.5. | Yes for manual root/admin quiescence acceptance and any alternate gate. |
| **F1-03** | §3.3, §3.4, §3.6 | Candidate limits, pre-existing-FD drain/deny, OS-enforced/lifecycle/protocol/manual labels retained. | **PLAN_GAP_CLOSED** | **NO — UNVERIFIED** | Future MAC/Endpoint/UID behavior tests including pre-opened FDs, entitlement scope, failures; §3.3–3.4. | Yes before relying on root/MAC or accepting any residual. |
| **F2-01** | §4.3, §7.2, §7.3 | Human Authority Failure Matrix and prohibited password/admin/weak fallbacks retained. | **PLAN_GAP_CLOSED** | **NO — UNVERIFIED** | Future tests of absence/failure/remote/key-loss/recovery paths and API behavior; §4.3/§4.6. | Yes to allow any passcode/out-of-band alternative or accept unavailable factor. |
| **F2-02** | §4.4, §4.6, §7.2 | Eight-point signed-confirmation/UI/key/verifier trust chain and spoof/replay/downgrade attacks retained. | **PLAN_GAP_CLOSED** | **NO — UNVERIFIED** | Future UI/key/ACL/signature tests with exact challenge bytes, replay ledger and spoof attempts; §4.4. | Yes to accept external device/anchor or alter presence/digest policy. |
| **F2-03** | §4.5, §7.2 | Full displayed fields/hashes, stable labels, no truncation, screenshot/machine comparison and reviewer sign-off retained. | **PLAN_GAP_CLOSED** | **NO — UNVERIFIED** | Future screenshots, machine field comparison, hash visibility and injected-field tests; §4.5. | Yes for final Human-factors acceptance; no fallback allowed without decision. |
| **F3-01** | §5.3–§5.9, §5.7, §7.2 | R1 B01–B14 recovery boundary requirements are retained via crosswalk and superseded classification now uses five-state model, S01–S17 crash table and TX-G1. | **PLAN_GAP_CLOSED** | **NO — UNVERIFIED** | Future S/SD boundary crash tests with target/evidence/journal/anchor state evidence; §5.4/§5.6/§5.8. | Yes for any RECOVERY_REQUIRED/BLOCKED resolution and changed ordering. |
| **F3-02** | §5.2, §5.4 | FC-1..FC-7 failure-class distinctions retained; claim limits and no VM-to-physical generalization retained; applies to S01–S17 crash analysis. | **PLAN_GAP_CLOSED** | **NO — UNVERIFIED** | Future class-specific tests; FC-6 and FC-7 require separate approved disposable lab procedures. | Yes for FC-6/FC-7 test authorization and any physical-power claim. |
| **F3-03** | §5.4 (S01–S16), §5.6 (SD-01–SD-09), §5.7 | Adds staging content/name/journal durability, backup/evidence dir-entry boundaries, and local audit/head companion boundaries; file vs parent fsync, return checks, atomic update/fsync order retained. | **PLAN_GAP_CLOSED** | **NO — UNVERIFIED** | Future SD/S boundary tests with fsync return values, directory entries, hashes, inode identity and crash injections; §5.6. | Yes for future test authorization and any changed durability requirement; no risk acceptance by research. |
| **F4-01** | §6.2–§6.3, §7.2 | Fork/split-view/replay, segment substitution/reorder, rotation replay, writer/sequence uniqueness, independent observer and external anchor freshness/trust requirement retained. | **PLAN_GAP_CLOSED** | **NO — UNVERIFIED** | Future independent observer tests using anchor/log evidence, fork/replay injections, duplicate writers; §6.3. | Yes to choose/accept an anchor trust boundary and privacy/availability tradeoffs. |
| **F4-02** | §5.3–§5.5, §6.4, §7.2 | Fail-closed list retained; commit precedence is aligned to R1.1: anchor intent before target write; final anchor + COMMITTED journal for success; no success on target-only or anchor-PREPARED-only; audit failure = BLOCKED or RECOVERY_REQUIRED. | **PLAN_GAP_CLOSED** | **NO — UNVERIFIED** | Future fault-injection at audit/anchor/timeout/conflict/duplicate boundaries; TX-G1 cases 3–5 and §6.4. | Yes to accept anchor availability/offline policy and any recovery decision. |
| **F4-03** | §6.2, §5.5 | Same-host different-UID/principal/snapshot anchor remains root/admin-controlled and not root-resistant; external anchor trust assumptions remain explicit. | **PLAN_GAP_CLOSED** | **NO — UNVERIFIED** | Future anchor trust-boundary review using §6.2; root/admin test states; no root guarantee. | Yes to rely on root/admin or an external anchor. |
| **G-01** | §2, §7.1–§7.2, §5.8 | Pre-registration template and F1-G1/F2-G1/F4-G1 retained; F3-G1 now includes TX-G1, state requirements and eight counterexamples; no post-hoc PASS standard. | **PLAN_GAP_CLOSED** | **NO — UNVERIFIED** | Future pre-registered gate records with all required fields/controls; §5.8/§7.1–§7.2. | Yes to accept a research gate outcome and next step; no implementation by research. |
| **G-02** | §7.3, §5.9 | Explicit NO-GO/fallback rules retained; no automatic B+ Lite/Hardened flock/password/admin path; weakened architecture/threat model needs new Human decision; any RECOVERY/BLOCKED resolution human-gated. | **PLAN_GAP_CLOSED** | **NO — UNVERIFIED** | Record actual gate outcomes and Human decision; §7.3. | Yes for any NO-GO alternative or risk acceptance; default is stop. |

## B. R1.1 new issue IDs — transaction semantics, staging and gate

These IDs are introduced by this R1.1 revision. They are traceability IDs for requirements added to R1.1, not independent experimental findings. All `PLAN_GAP_CLOSED` statuses mean only that R1.1 now states the requirement/test; none closes a technical risk.

| R1.1 issue ID | Theme | R1.1 sections | Revision content / acceptance criterion | Plan gap | Technical risk | Required experiment / evidence | Human decision needed? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **R11-TX-01** | State separation and success semantics | §5.3, §5.4, §5.8 | Five durable states defined with entry/durability/hashes/journal/anchor/next/crash/success fields. PREPARED, TARGET_COMMITTED, COMMITTED are not merged. Anchor intent confirmation, target commit and final anchor confirmation are distinct. Only COMMITTED may report success; PREPARED/TARGET_COMMITTED/BLOCKED/RECOVERY_REQUIRED never do. | **PLAN_GAP_CLOSED** | **NO — UNVERIFIED** | TX-G1 state-transition test and S01–S17 capture: state log, journal, anchor receipts, hashes; confirm no pre-COMMITTED success. | Yes to adopt/alter state definitions or accept a state result. |
| **R11-TX-02** | Complete order and crash-window coverage | §5.4, §5.7, §5.8 | S01–S17 covers staging, backup, PREPARED journal, anchor PREPARED, precondition, target write, reread/hash, parent fsync, evidence, TARGET_COMMITTED journal, final anchor, COMMITTED journal, success; crash/uncertain state per step; B01–B14 crosswalk; concrete alternative EF (evidence-before-target) compared across S/SD boundaries and neither order selected. | **PLAN_GAP_CLOSED** | **NO — UNVERIFIED** | TX-G1 crash matrix across S01–S17 and all FC classes; state/hash/inode/journal/anchor evidence. | Yes to choose an alternate order or accept crash-recovery outcome. |
| **R11-TX-03** | Anchor intent vs final, idempotency and timeout | §5.3, §5.5, §5.8 (cases 1,3,4,5) | Separate PREPARED_INTENT vs FINAL_COMMIT records; idempotency key scope `(change_id, idempotency_key, record_kind)`; timeout never means rejected; query same key before retry; same key different payload conflict; anchor acceptance never alone success. | **PLAN_GAP_CLOSED** | **NO — UNVERIFIED** | TX-G1 anchor timeout/duplicate/response-loss tests with receipts/sequences and no duplicate effect; §5.5. | Yes before trusting/accepting a specific anchor execution or conflict resolution. |
| **R11-TX-04** | Critical anchor/target failure combinations | §5.5 items 4–6, §5.8 cases 1–5 | Explicit treatment: anchor PREPARED accepted then target write fails → BLOCKED, no success; target committed but final anchor not confirmed → TARGET_COMMITTED no success/query; final anchor confirmed but local COMMITTED journal not durable → RECOVERY_REQUIRED after crash, no auto. | **PLAN_GAP_CLOSED** | **NO — UNVERIFIED** | TX-G1 counterexamples 1–5 with forced fault points and state/hash/receipt observations. | Yes for any resolution to COMMITTED/BLOCKED or new attempt; no automatic. |
| **R11-TX-05** | Local-vs-anchor conflict and evidence authority | §5.5 items 7–8, §5.9 | Neither local journal nor remote anchor alone is final-state truth: anchor proves receipts, local proves target/evidence; conflict/missing side = RECOVERY_REQUIRED/BLOCKED; broker may query/verify but may not unilaterally choose; Human/designated authority decides; evidence appended. | **PLAN_GAP_CLOSED** | **NO — UNVERIFIED** | Conflict injection (journal vs anchor) and evidence reconciliation review under TX-G1; audit append-only history. | Yes — required for any resolution of conflict/recovery. |
| **R11-TX-06** | BLOCKED vs RECOVERY_REQUIRED and history | §5.3, §5.5, §5.8, §5.9 | Known failure → BLOCKED; unresolved/ambiguous → RECOVERY_REQUIRED; no auto conversion to COMMITTED; no audit bypass; recovery uses original Change ID/idempotency key; stop and preserve evidence when unknown; append-only, failures/timeouts retained; Human decision list. | **PLAN_GAP_CLOSED** | **NO — UNVERIFIED** | State-machine restart/crash tests for BLOCKED/RECOVERY_REQUIRED; verify no auto transition/new ID/history loss in TX-G1. | Yes for resolving RECOVERY_REQUIRED/BLOCKED, any new action, risk/fallback acceptance. |
| **R11-STG-01** | Staging file vs directory-entry vs journal durability | §5.4 S01–S04/S07, §5.6 SD-01–SD-09, §5.7 | Dedicated staging matrix: content durability, name durability, journal-state durability separate; staging/journal order; lost directory entry; incomplete/mismatched content; staging complete without PREPARED; backup/journal inconsistency; no file-fsync-as-directory-fsync substitution. | **PLAN_GAP_CLOSED** | **NO — UNVERIFIED** | SD-01–SD-09 crash tests plus S01–S04/S07 observations: file fsync, parent fsync, journal fsync, hash/inode and RECOVERY/BLOCKED outcome. | Yes for any resolution and future test authorization; no risk acceptance by research. |
| **R11-GATE-01** | Pre-registered acceptance gate and eight counterexamples | §5.8, §7.2 F3-G1, §9 | TX-G1 has all required pre-registration fields and PASS/FAIL/UNVERIFIED/STOP; eight mandatory counterexamples 1–8 with required non-success classification; criteria frozen before test and cannot be relaxed to manufacture PASS; F3-G1 includes TX-G1. | **PLAN_GAP_CLOSED** | **NO — UNVERIFIED** | Future frozen TX-G1 record, counterexample matrix, logs/hashes/anchor receipts; no test was run here. | Yes to accept gate outcome; no post-hoc criterion change; any implementation still needs separate approval. |
| **R11-GOV-01** | Governance/evidence boundary and anti-hidden ambiguity | §1.2, §5.1–§5.5, §5.9, §8, §9 | Design completeness ≠ validation; fsync/VM/physical limits explicit; anchor availability ≠ trust; final anchor ≠ local target proof; research ≠ production approval; S01–S17 not auto-approved; alternate orders must be compared; no experiment/implementation authorized. | **PLAN_GAP_CLOSED** | **NO — UNVERIFIED** | Independent review of actual pre-registered results (if later authorized); document-stage verification only now. | Yes to any adoption, experiment authorization, architecture proposal or risk acceptance. |

## C. Verification cross-check

- Original Finding IDs preserved: **14/14** (F1-01–F3-03, F4-01–F4-03, G-01–G-02).
- New R1.1 issue IDs: **9** (`R11-TX-01`–`R11-TX-06`, `R11-STG-01`, `R11-GATE-01`, `R11-GOV-01`).
- All rows: `PLAN_GAP_CLOSED` = yes (in candidate text); `TECHNICAL_RISK_CLOSED` = **NO**; all technical unknowns remain **UNVERIFIED**.
- All 17 order steps S01–S17 and 9 staging SD-01–SD-09 are in the closure coverage; R1 B01–B14 mapping is retained in §5.7.
- All eight required counterexamples are explicit in §5.8. No experiment was run and no actual pass/fail result exists.

```text
PHASE 2F R1.1 FINDINGS CLOSURE MATRIX: 14 ORIGINAL + 9 R1.1 ISSUE IDS
PLAN_GAP_CLOSED: YES (R1.1 CANDIDATE TEXT ONLY)
TECHNICAL_RISK_CLOSED: NO — ALL TECHNICAL RISKS REMAIN UNVERIFIED
R1.1 CANDIDATE: NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH
B+ : EXPERIMENTAL / RESEARCH ONLY
R-24: PROPOSED / NOT ACCEPTED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
M2.1 BASELINE: UNCHANGED
```

## Post-draft semantic-review corrections

A read-only coverage review identified five semantic inconsistencies in the first R1.1 draft. They were corrected in the same R1.1 candidate before publication; this does not change the issue-ID set (14 original + 9 R1.1).

| Correction | R1.1 locus | Issue ID(s) | Plan gap still closed? | Technical risk still UNVERIFIED? |
| --- | --- | --- | --- | --- |
| TARGET_COMMITTED covers anchor_final=CONFIRMED after S15 before S16; confirmation alone not COMMITTED/success | §5.3, §5.4 S15 | R11-TX-01, R11-TX-04 | Yes (plan text) | Yes |
| Deterministic anchor outcome map: pre-send unavailability vs post-send ambiguous; post-send unknown → RECOVERY_REQUIRED; S08/S15, §5.5, §6.4 and TX-G1 cases 3–4 aligned | §5.3–§5.5, §5.8, §6.4 | R11-TX-03, R11-TX-04, R11-TX-06 | Yes (plan text) | Yes |
| Investigation cannot itself change state; every RECOVERY_REQUIRED transition requires a recorded Human/designated-authority decision | §5.3, §5.9 | R11-TX-06 | Yes (plan text) | Yes |
| BLOCKED/RECOVERY_REQUIRED markers require file fsync + parent-dir fsync + hash; missing/torn/uncertain marker → RECOVERY_REQUIRED/STOP | §5.3 marker durability | R11-TX-06 | Yes (plan text) | Yes |
| Added concrete alternative Order EF and comparison; neither order selected | §5.4.1 | R11-TX-02 | Yes (plan text) | Yes |
