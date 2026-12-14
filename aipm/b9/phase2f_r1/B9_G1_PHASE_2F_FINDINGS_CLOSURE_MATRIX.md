# B9 G1 Phase 2F — Findings Closure Matrix

- Date: 2026-12-14
- R1 candidate: `B9_G1_PHASE_2F_RESEARCH_PLAN_R1_CANDIDATE.md`
- R0 baseline: `723d7f993f3c4db11908530dd94029fcb5feb7bf`
- Review baseline: `61b8867fcbf46193f998071593f074812278b96c`
- Status: **CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH**
- B+ : **EXPERIMENTAL / RESEARCH ONLY**; R-24: **PROPOSED / NOT ACCEPTED**; G1: **CLOSURE NOT ACHIEVED**; B9: **NOT READY / NOT AUTHORIZED**; A1.1: **NOT AUTHORIZED**; M2.1 baseline: **UNCHANGED**

> **Plan-gap closure vs technical-risk closure are different.** `CLOSED (PLAN)` means R1 now states the required distinction, test, evidence and acceptance criterion that was missing from R0. It does **not** mean any architecture or technical risk is proven solved. Every finding remains a technical question to be investigated under separate authorization. This matrix covers all 14 findings: F1-01..F1-03, F2-01..F2-03, F3-01..F3-03, F4-01..F4-03, G-01, G-02.

## Summary

| Finding ID | Severity | R1 sections | Plan gap truly closed? | Technical unknown still open? |
| --- | --- | --- | --- | --- |
| F1-01 | Critical | §3.2, §3.3, §3.6, §3.7 | **CLOSED (PLAN)** — triple target/test/negative control required | **YES — OPEN**: whether any design can revoke old FD writes/old-inode re-entry |
| F1-02 | High | §3.4, §3.5, §3.6, §3.7 | **CLOSED (PLAN)** — Q1–Q6 proof/gate/STOP required | **YES — OPEN**: feasibility of complete quiescence/root gate |
| F1-03 | Medium | §3.3, §3.4, §3.6 | **CLOSED (PLAN)** — candidate limits/UNVERIFIED labels added | **YES — OPEN**: actual MAC/endpoint/UID behavior |
| F2-01 | High | §4.3, §7.2, §7.3 | **CLOSED (PLAN)** — fallback matrix/default STOP added | **YES — OPEN**: behavior on unavailable biometrics/SE/remote/recovery; policy decisions |
| F2-02 | High | §4.4, §4.6, §7.2 | **CLOSED (PLAN)** — 8-part trust-chain requirement + attacks | **YES — OPEN**: whether Secure Enclave/signed UI chain is achievable |
| F2-03 | Medium | §4.5, §7.2 | **CLOSED (PLAN)** — display fields/no truncation/evidence criteria | **YES — OPEN**: actual UI/screenshot testing and comprehension limits |
| F3-01 | High | §5.3, §7.2 | **CLOSED (PLAN)** — 14-boundary decision table with classifications | **YES — OPEN**: actual per-boundary recovery outcomes |
| F3-02 | High | §5.2, §5.3 | **CLOSED (PLAN)** — FC-1..FC-7 definitions and proof boundaries | **YES — OPEN**: actual VM/host/power behavior; physical testing limits |
| F3-03 | Medium | §5.3 (B03,B05,B11,B12,B14), §5.3 durability rules | **CLOSED (PLAN)** — file vs dir fsync and audit/head entries | **YES — OPEN**: actual fsync/directory-entry behavior |
| F4-01 | High | §6.3, §7.2 | **CLOSED (PLAN)** — fork/split-view/replay/segment attacks required | **YES — OPEN**: whether anchor detects all forks/replays |
| F4-02 | High | §6.4, §7.2, §7.3 | **CLOSED (PLAN)** — audit/anchor fail-closed list + retry rules | **YES — OPEN**: actual availability/idempotence/stop design |
| F4-03 | Medium | §6.2 | **CLOSED (PLAN)** — explicit root-admin trust classification | **YES — OPEN**: any external anchor trust assumptions 
| G-01 | High | §2, §7.1–7.2 | **CLOSED (PLAN)** — pre-registered gate template for F1–F4 | **YES — OPEN**: test outcomes; must not post-hoc adjust criteria |
| G-02 | Medium | §7.3 | **CLOSED (PLAN)** — explicit F1/F2 NO-GO and no automatic fallback | **YES — OPEN**: Human decisions if strict requirements fail |

## Per-finding matrix

| Finding ID | R1 corresponding sections | Revision content | Acceptance criteria (as contained in R1) | Plan gap closed? | Remaining technical unknowns |
| --- | --- | --- | --- | --- | --- |
| **F1-01** | **§3.2, §3.3, §3.6, §3.7** | Defines F1-T1 new-path access, F1-T2 existing-FD write, F1-T3 old-inode re-entry. Explicitly: chown/chmod does not revoke open FD; path restriction is not FD revocation; old inode without path may re-enter through hardlink/backup/snapshot. Requires per-UID/generation tests. | Tests must show old UID cannot write new official path, old FD cannot write any formal inode, and old inode cannot be accepted via any link/backup/recovery path. Negative controls must show pre-change writes succeed. Any unproven target → NO-GO; per-gen UID remains UNVERIFIED until pass. | **Yes — requirement now explicit and testable.** | Whether any principal/generation design can actually satisfy all targets; old inode survival under real FS semantics; hardlink/reentry handling; backup/snapshot path. |
| **F1-02** | **§3.4, §3.5, §3.6, §3.7** | Adds Q1–Q6 distinct proof states, process enumeration scope including detached/out-of-job children, FD/inode checks, repeated stable scans, evidence retention, STOP/BLOCKED, and explicit manual-vs-OS classification with Human acceptance if only root/manual. | Gate must prove no old broker-UID processes/FDs/inode references after stop before new generation; two+ complete scans during write freeze; any ambiguity STOP; if manual only → must be labeled Human-accepted operational assumption. | **Yes — proof criteria are now explicit.** | Whether any enumeration is race-free/complete in macOS; availability of a trusted automated gate; feasibility of full quiescence; Human acceptance if manual. |
| **F1-03** | **§3.3, §3.4, §3.6** | Candidate table no longer asserts old FD loss on new path; labels per-gen UID/MAC/Endpoint/broker FD as UNVERIFIED; requires explicit limits, pre-existing FD scope, entitlement/deployment conditions, classification and negative controls. | Each control must be classified OS-enforced/lifecycle/protocol-only/manual, state scope and failure modes; MAC cannot be claimed to revoke existing FD without test; per-gen UID not OS-enforced until F1-T tests pass. | **Yes — language ambiguity removed.** | Endpoint Security actual capabilities/permissions; ability to block old FDs/rollback; OS MAC policy correctness; entitlement availability; operational cost. |
| **F2-01** | **§4.3, §7.2, §7.3** | Adds Human Authority Failure Matrix: no Touch ID/Face ID, no Secure Enclave, passcode, password/admin, remote/headless, key loss/device/recovery, unavailable broker/UI/key ACL, expired/replayed challenge; default STOP/NO-GO. | Every case must have a defined outcome; any weaker fallback (password/admin/UID/boolean) is prohibited; any alternate lowering presence/digest binding requires explicit Human decision; no fallback means STOP. | **Yes — missing fallback policy now mandatory.** | Whether a trusted out-of-band path exists if local biometry/SE unavailable; passcode policy needs Human decision; actual hardware/remote behaviors. |
| **F2-02** | **§4.4, §4.6, §7.2** | Adds 8-point trust chain: broker canonical challenge; field binding; UI verifies broker; UI code/update trust; key ACL; full-digest Secure Enclave signature; broker verification/nonce/expiry/revocation; spoof/replay/downgrade tests. | Broker must accept only a signature over exact canonical digest from presence-gated key bound to authorized UI; all fields must match; same-UID spoof/request substitution/replay/downgrade tests must fail; no LA boolean as authorization. | **Yes — minimum trust-chain required.** | Whether a signed UI + Secure Enclave implementation can meet this on macOS 27 and supported hardware; whether code-key binding/ACL is robust; UI spoofing feasibility. |
| **F2-03** | **§4.5, §7.2** | Requires full display of Change ID, operation, canonical path, full pre/post hashes, expiry/nonce and risk; no truncation/hiding/collapse; screenshot/machine comparison to broker challenge exact bytes. | UI evidence must show all required fields, full 64-hex hashes, exact field/challenge match; negative tests with mutations/truncation fail; reviewer checks hidden/overlay/stale content. | **Yes — observable display criteria now specified.** | Actual UI legibility/usability and comprehension; screen capture/automation; overlay/accessibility attack feasibility. |
| **F3-01** | **§5.3, §7.2** | Adds B01–B14 table with observations, auto recovery/continue rules, evidence, ambiguity definition, BLOCKED/Human outcomes. | Every boundary must yield only VERIFIED (with required fsync/hash proof) or BLOCKED; no auto continuation; RECOVERY_REQUIRED requires explicit Human approval; unknown state BLOCKED. | **Yes — recovery criteria now explicit.** | Actual crash states/outcomes at each boundary; valid deterministic recovery possibilities; whether any `VERIFIED` state can be established after all fsync proofs. |
| **F3-02** | **§5.2, §5.3** | Adds FC-1..FC-7 failure classes (process crash, broker SIGKILL, guest OS crash, host runner SIGKILL, hypervisor forced stop, host OS crash, physical power/cache loss) with simulation, proof limits, storage assumptions. | Report must use correct failure class; SIGKILL/VM-stop cannot prove host/physical power loss; FC-6/FC-7 require separate approved lab; no VM generalization. | **Yes — failure classes explicitly separated.** | Actual behaviors of each class; host/controller/file-system cache semantics; physical power test feasibility on one recorded hardware; not all macOS/hardware. |
| **F3-03** | **§5.3 B03,B05,B11,B12,B14; §5.3 durability rules** | Adds explicit directory-entry crash points for backup, journal dir, evidence dir, audit segment/rotation, head.json, audit/head dir; separates file fsync and parent-dir fsync; requires return checks and audit-head ordering. | Every new directory entry has an explicit fsync/crash test; file fsync is never treated as directory durability; all return values checked; audit/head sequence/durability specified. | **Yes — missing boundary requirements added.** | Actual fsync/dir-fsync behavior; fsync vs F_FULLFSYNC; host caching; actual torn/journal behavior. |
| **F4-01** | **§6.3, §7.2** | Adds tests for internally valid forked histories, same seq/different hash, old anchored head replay, segment deletion/substitution, rollback, rotation old segment replay, concurrent writers; requires independent observer and non-transferable/fresh anchor semantics. | Trusted observer (not current broker's own head) must detect every named fork/replay/rollback; if not → anchor not adequate. | **Yes — missing attack classes now required.** | Whether any anchor can actually be independent/detect all forks/replays; remote service/scenario; availability. |
| **F4-02** | **§6.4, §7.2, §7.3** | Adds mandatory audit/anchor fail-closed conditions (unavailable, timeout, corruption, rollback, head mismatch, seq gap, fork, invalid signature, duplicate/ambiguous), commit precedence, idempotent retry/duplicate recognition, post-recovery revalidation, no bypass. | No formal write until audit/anchor trust condition satisfied; any failure → STOP/BLOCKED; retries duplicate-safe; no local-only fallback; root/admin limit acknowledged. | **Yes — fail-closed policy now mandatory.** | Chosen anchor availability/performance/privacy; offline/partition semantics; idempotency implementation; actual failure response. |
| **F4-03** | **§6.2** | Adds trust table for same UID, different UID same host, root/admin, remote append-only, independent device, Human-held anchor; explicitly says same-host different UID/principal/snapshot is root/admin-controlled. | Every anchor classified by trust boundary; same-host alternatives cannot claim root resistance; external anchor assumptions stated. | **Yes — trust boundary classification explicit.** | Whether remote/device anchors are acceptable (privacy/availability/cost); root trust acceptance; system design choices. |
| **G-01** | **§2, §7.1–7.2** | Adds evidence definitions and mandatory pre-registration template; four gate rows with hypothesis/threat model/positive/negative/procedure/evidence/PASS/FAIL/UNVERIFIED/STOP. | Each F1–F4 research question must have a pre-registered verifiable outcome and negative control; post-hoc criteria prohibited; results must include evidence labels; vague “credible/feasible” removed. | **Yes — acceptance criteria now pre-registered.** | None for plan; actual research outcomes and whether any gate passes. |
| **G-02** | **§7.3** | Adds explicit no-go: F1/F2 strict failure cannot automatically fall back to B+ Lite/Hardened flock/password/admin; any threat-model narrowing/risk acceptance/new architecture requires Human decision. | After F1/F2 failure, record NO-GO and stop; no default fallback; any changed architecture requires new explicit decision; no implementation without approval. | **Yes — outcome rule explicit.** | Human decisions if F1 or F2 fails; whether a separate alternative track is requested; no implementation authorization exists. |

## Cross-check

- All 14 findings from `B9_G1_PHASE_2F_FINDINGS_REGISTER.md` are covered exactly once above; no finding omitted.
- R1 contains no claim that a plan-gap closure solves the underlying technical risk. Every "remaining technical unknowns" column is **OPEN / UNVERIFIED**.
- No phase 2F research/finding validation was performed; no experiment, no VM action, no code. The closure is a review of plan text against the findings.
- R1 candidate is standalone and includes the requirements listed; this matrix is a traceability aid, not a replacement for the full plan text.

```text
PHASE 2F FINDINGS CLOSURE MATRIX: 14/14 FINDINGS COVERED
PLAN GAPS CLOSED IN R1 CANDIDATE TEXT: YES (subject to adoption/review)
TECHNICAL RISKS CLOSED: NO — ALL REMAIN UNVERIFIED
R1 CANDIDATE: NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH
B+ : EXPERIMENTAL / RESEARCH ONLY
R-24: PROPOSED / NOT ACCEPTED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
M2.1 BASELINE: UNCHANGED
```

## Coverage-review addendum

A post-draft coverage check identified seven details that needed to be added before the plan gaps could be considered closed. They are now in the R1 candidate; the relevant closure rows above remain `CLOSED (PLAN)` only in the plan-definition sense.

| Finding | Additional coverage now present | Technical unknown remains? |
| --- | --- | --- |
| F1-02 | Q6 inode-number reuse/ABA proof; F1-G1 negative control; zero matches required in every scan | YES |
| F1-03 | MAC/Endpoint Security must drain/close or separately deny pre-existing FDs | YES |
| F2-03 | Fixed field labels/formats and independent-reviewer sign-off for no concealed fields | YES |
| F3-03 | B06/B07 include target/temp parent-directory fsync/return-value checks; atomic journal/head update method and fsync order required | YES |
| F4-01 | Writer/sequence uniqueness and single-writer ownership requirement | YES |
| F4-02 | Human-visible BLOCKED/offline audit state with last-known head/seq/cause | YES |
| G-01 | GO / CONDITIONAL GO / NO-GO mapping for recorded research-gate outcomes (not implementation authorization) | YES |

All 14 plan findings remain covered; no technical risk is closed by any of the above. The R1 candidate is still `NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH`.
