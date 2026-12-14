# B9 G1 Phase 2F — Findings Register

- Date: 2026-12-14
- Baseline commit: `723d7f993f3c4db11908530dd94029fcb5feb7bf`
- Status: **FINDINGS — PLAN NEEDS MINIMUM REVISION BEFORE RESEARCH START**
- Nature: **RESEARCH / PROPOSAL ONLY — NOT IMPLEMENTATION AUTHORIZATION**
- Fields per finding: ID, severity, area, original plan statement, issue/attack scenario, mandatory revision, acceptance criterion, resolution timing.

> Severity uses Critical / High / Medium. **"Blocking pre-start"** means the plan text/definitions/acceptance criteria must be revised before Phase 2F research begins. It does not mean the substantive research question must already be solved. The separate revision proposal is not an amendment to the original plan.

## Summary

| ID | Severity | Area | Blocking pre-start? | Resolution timing |
| --- | --- | --- | --- | --- |
| F1-01 | **Critical** | F1 same-UID fencing | **Yes** | Must add mandatory semantics/acceptance table before start; actual design proof remains 2F result |
| F1-02 | High | F1 quiescence proof | **Yes** | Must define proof/authority/STOP conditions before start |
| F1-03 | Medium | F1 candidate classification | No, but revise wording before start | Qualify MAC/per-generation claims; capability results during 2F |
| F2-01 | High | F2 Human intent fallback | **Yes** | Must add explicit fallback policy/failure matrix before start |
| F2-02 | High | F2 UI/key trust chain | **Yes** | Must specify minimum trust protocol/acceptance before start; actual validation during 2F |
| F2-03 | Medium | F2 display acceptance | **Yes** | Must add observable display/UX test criteria before start |
| F3-01 | High | F3 recovery algorithm | **Yes** | Must add per-boundary recovery decision table before start |
| F3-02 | High | F3 failure-class definitions | **Yes** | Must separate VM/host/guest/physical failure classes before start |
| F3-03 | Medium | F3 durability boundary omissions | **Yes** | Must add directory fsync/audit-head boundaries before start |
| F4-01 | High | F4 fork/replay | **Yes** | Must add fork/split-view/replay tests and trust criteria before start |
| F4-02 | High | F4 audit fail-closed | **Yes** | Must define audit/anchor outage STOP behavior and retry/duplicate rules before start |
| F4-03 | Medium | F4 local anchor root boundary | **Yes (clarification)** | Must explicitly classify same-host anchors as root-controlled before start |
| G-01 | High | Cross-cutting acceptance gates | **Yes** | Must replace vague "credible/feasible" gates with observable criteria before start |
| G-02 | Medium | Cross-cutting no-go disposition | **Yes** | Must define outcome if F1/F2 fail before start |

---

## F1-01 — Old FD write capability and old-inode re-entry are not separated

- **Severity:** Critical
- **Area:** F1 — same-UID broker fencing
- **Status:** FINDING — blocking pre-start plan revision
- **Original plan statement:** F1-B says: “*New UID owns target after each broker generation; old UID loses directory access; old FD refers to replaced inode … Old-generation UID or FD cannot access new path after reown, but new-generation children same issue; old content/availability effects remain.*” [Plan §2.2, line 39](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L39). Line 59 asks about “FD to old inode” only as an unresolved question.
- **Issue and attack scenario:** chown/chmod does not close an open FD. A process that already holds a writable FD to target inode **I1** can still write I1 after its UID loses path access and after a new generation creates target inode **I2**. The Phase 2E old-FD test demonstrated a pre-existing writable FD wrote after chown/chmod; a stale b9broker-UID child wrote through an old FD after epoch bump. The plan correctly denies re-opening the new path but leaves unclear whether this actually neutralizes old-FD write capability and how old inode I1 is prevented from re-entering formal state (hardlink, leftover/renamed path, backup/recovery promotion, environment snapshots, etc.). This is exactly the mandatory three-way distinction. [2E Test Results §3/§7](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2E_TEST_RESULTS.md)
- **Mandatory revision:** Add an explicit matrix covering: block future new-path access; existing FD write to old inode; old-inode formal re-entry. State that chown/chmod/rename/unlink do not revoke an existing FD and that per-generation UID is not proven to eliminate stale-FD writers. Require inode identity (e.g. st_dev/st_ino) and old-inode allowlist/exclusion rules plus hardlink/rename/dir-replacement tests. Reclassify per-generation UID as **UNVERIFIED** until old-inode cases are resolved.
- **Acceptance criterion:** Test evidence showing an old UID with an open writable FD cannot change any inode that formal flow can still read/accept, and that old inode I1 cannot be reintroduced by hardlink/rename/unlink/directory replacement/backup/recovery. Any unresolved case → NO-GO for that family.
- **Resolution timing:** Plan text must be corrected before start. Whether any family can satisfy it is a Phase 2F research result.

## F1-02 — Quiescence gate is named but not defined as a verifiable proof

- **Severity:** High
- **Area:** F1
- **Status:** FINDING — blocking pre-start plan revision
- **Original plan statement:** “*Human operation: root/admin runs a gate, kills leftover processes, verifies lsof.*” [Plan §2.3, line 50](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L50); research questions ask for exact trusted authority. The plan does not state what processes/FD/inodes must be checked and what constitutes proof.
- **Issue and attack scenario:** A process launched outside the launchd job, a child that changed process group, or an old FD to an old inode with no current path may not appear in a simple process/path check. A new broker generation could start while an old process is still able to write an old formal inode; or a race during enumeration could leave a writer in place. “lsof” is not a specified proof of absence and may be incomplete without root and inode-level checks.
- **Mandatory revision:** Define the trusted authority, exact checks, and evidence: all broker-UID processes (including out-of-job/detached); all store/target FDs and old-inode FDs; hardlinks; no target-inode reuse; ordering/blocking of new writers; how a failed/unverifiable check yields BLOCKED; no automatic new generation. Also state whether root/admin trust is assumed.
- **Acceptance criterion:** A reproduced stale writer is detected or killed by the gate; if a process/FD/inode cannot be enumerated or verified, the gate returns STOP/BLOCKED. Evidence captures process list, FD/inode mapping, gate result and generation start.
- **Resolution timing:** Plan definitions before start; gate implementation/tests are future separate work, not Phase 2F.

## F1-03 — Candidate implementation claims need explicit limits and UNVERIFIED labels

- **Severity:** Medium
- **Area:** F1
- **Status:** FINDING (clarification)
- **Original plan statement:** F1-C says a MAC “*Could deny even same-UID/other processes (subject to policy correctness)*” [Plan line 40](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L40); F1-B labels per-generation principal as OS permission [line 39]. The plan mentions Endpoint Security as a candidate.
- **Issue and attack scenario:** Open FDs pre-dating a MAC policy installation are not automatically revoked. Endpoint Security authorization applies to defined events (e.g. documented `AUTH_OPEN`); whether a policy can block already-open FD writes, what happens to legacy FDs, how deactivation/crash affects enforcement, and entitlement/deployment constraints are not established. Presenting Endpoint Security as a potential same-UID barrier without these caveats can overstate it.
- **Mandatory revision:** Label all such mechanisms **UNVERIFIED/conditional**, explicitly state existing FDs must be drained/denied separately, and list what tests/entitlement evidence are required. Do not use “OS-enforced” for per-generation UID until path+FD+inode cases are proven.
- **Acceptance criterion:** Report includes explicit capability/limits table and negative-control test requirement for existing FDs; any deployment entitlement/availability constraint is named.
- **Resolution timing:** Wording revision before start; capability results are Phase 2F research results.

## F2-01 — No required fallback/STOP policy for absent biometry, Secure Enclave, remote or recovery

- **Severity:** High
- **Area:** F2 — Human intent
- **Status:** FINDING — blocking pre-start plan revision
- **Original plan statement:** “*Touch ID may be unavailable; passcode fallback may be allowed*” [Plan line 75](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L75); the research asks to test “absent-biometric fallback” and mentions out-of-band device. It does not define acceptable/unacceptable fallback or remote/recovery behavior.
- **Issue and attack scenario:** Without an explicit rule, a future report could treat password fallback, admin credentials, SSH-driven approval, or no-confirmation UI as “equivalent human presence.” A remote/headless operation has no local presence display; key-loss recovery may require a new key. The plan must decide whether these are BLOCKED/NO-GO or require a specific trusted external path.
- **Mandatory revision:** Add a mandatory Human Authority Failure Matrix: no Touch ID; no Secure Enclave-capable hardware; biometric failure; passcode fallback; no graphical session/remote SSH; key loss/rotation; recovery; broker unavailable. State default STOP/NO-GO; admin UID/code signature is never a fallback; any alternative requires a trusted presence-gated out-of-band device and explicit Human policy.
- **Acceptance criterion:** Each unavailable/biometric/remote/recovery case has a defined outcome and test; no implementation path allows an admin/background process to approve. Any fallback that weakens presence-digest binding is explicitly either rejected or marked requiring Human acceptance.
- **Resolution timing:** Policy matrix in plan before start; actual API/hardware behavior is 2F research.

## F2-02 — Trust chain for candidate signed confirmation UI and key is not concrete

- **Severity:** High
- **Area:** F2
- **Status:** FINDING — blocking pre-start plan revision
- **Original plan statement:** A “signed, hardened confirmation app renders broker-authenticated canonical fields and full hashes; Human confirms; a presence-gated key signs canonical digest; broker verifies signature + all fields and consumes nonce.” [Plan line 78](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L78); line 92 says “determine whether it can be shown/replaced/overlaid/modified by a same-UID process.” These are left as open questions without minimum protocol requirements.
- **Issue and attack scenario:** A signed UI is not itself a trust chain. If the UI accepts display text from a caller, a same-UID attacker can request approval of one digest and later execute another; if the signing key is not access-controlled to the authorized UI, another app can sign a digest after a user-presence prompt; if the UI bundle has no pinned code identity/requirement, a lookalike can be launched; if the broker accepts a boolean or a digest not covering all fields, substitution/replay follows. The plan must state the minimum protocol that the research will test.
- **Mandatory revision:** Require a broker-issued immutable canonical challenge (all fields + nonce + expiry); UI must render that exact broker-signed payload; sign the full digest with a key whose `SecAccessControl` requires user presence for each signature and whose access group/code requirement is bound to the authorized UI; broker verifies signature/key ACL/UI identity/field equality/nonce consumption; all failures STOP. Add same-UID UI spoofing, launch-copy, request substitution, stale display, focus/injection, key ACL tests.
- **Acceptance criterion:** A test shows a same-UID process cannot obtain a valid approval signature for a request other than the one displayed/confirmed; broker rejects altered field/signature/nonce; signature covers all canonical fields. If not demonstrable, F2 NO-GO.
- **Resolution timing:** Minimum protocol/acceptance in plan before start; actual validation during 2F (no implementation now).

## F2-03 — “Clearly display” and human-factors acceptance are not observable

- **Severity:** Medium
- **Area:** F2
- **Status:** FINDING — blocking pre-start acceptance criteria
- **Original plan statement:** The plan lists “full 64-hex visibility/usability” and a future “human-factors review” [Plan lines 78, 97](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L78), but does not define a pass/fail check for display of Change ID, target path, operation, pre-hash and post-hash or comprehension.
- **Issue and attack scenario:** A UI that truncates hashes, hides them behind a collapsed element, presents only a summary, or conflates a digest with a textual label can be judged “clear” by its author. That allows a user to confirm one thing while signing another.
- **Mandatory revision:** Define an acceptance checklist: exact field labels/formats; full hashes shown without truncation or with unambiguous expansion; exact display match to broker-signed canonical request; screenshot/automated UI evidence; reviewer checks for focus/overlay/stale content; explicit statement that human comprehension remains fallible and cannot be proven solely by UI.
- **Acceptance criterion:** A recorded screen/UI test shows all required values and full hashes; a test with mutated/truncated fields fails; reviewer sign-off that no field is concealed. UX/comprehension remains a research limitation.
- **Resolution timing:** Checklist before start; actual human-factors testing in future 2F work.

## F3-01 — No per-boundary recovery decision table

- **Severity:** High
- **Area:** F3 — power-loss durability
- **Status:** FINDING — blocking pre-start plan revision
- **Original plan statement:** The plan lists crash boundaries and says “*Inspect journal, temp/backup/target inodes, directory entries, evidence, audit and grant state. Validate sequence/consumption; never auto-resume; if state is ambiguous → RECOVERY_BLOCKED/STOP.*” [Plan lines 119–120](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L119)
- **Issue and attack scenario:** “Ambiguous” is not defined. At a given boundary, the journal may be missing (clean pre-intent), present-but-torn, or present with a valid post-state; target may be old/new and backup may or may not have a durable directory entry. Without a pre-registered expected classification, an experimenter can choose whichever interpretation makes the outcome look safe, or resume a write that should be blocked. The user requires the recovery algorithm to choose recovery/continue/BLOCKED at each interruption point.
- **Mandatory revision:** Require a boundary × persisted-state × expected postcondition × allowed action × evidence table, including explicit `VERIFIED`, `RECOVERY_REQUIRED`, `BLOCKED` definitions. Default BLOCKED unless state is deterministically proven and action was authorized; no automatic continuation. Include partial journal/CRC failure.
- **Acceptance criterion:** For every planned crash point, a pre-specified expected class is tested; ambiguous/torn state never produces a write; verified state may only label evidence after fsync/hash proof. No false completion.
- **Resolution timing:** Table/definitions before start; actual crash results in F3.

## F3-02 — Failure classes (VM stop / host runner kill / guest crash / physical loss) are conflated

- **Severity:** High
- **Area:** F3
- **Status:** FINDING — blocking pre-start plan revision
- **Original plan statement:** “*Force-power-off the VM by abrupt host runner termination (not graceful guest shutdown)*” [Plan line 119](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L119), with only a general limitation that VM power-cut does not cover all physical storage [line 126](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L126).
- **Issue and attack scenario:** Host SIGKILL does not cut host disk power/cache; a guest OS panic differs from VM stop; a physical power loss can lose device-controller cache and host filesystem writes. Treating these as one "power-off" could let a SIGKILL test be reported as "power-loss durable." The plan must name which evidence each class can and cannot support.
- **Mandatory revision:** Add a definitions table for: guest OS crash, host runner process termination, hypervisor forced VM stop, host power loss/physical media loss. For each: what state is lost, required harness, permitted claim, known uncertainties (APFS, cache, controller, host FS). State a VM/runner test cannot establish host power or all physical storage.
- **Acceptance criterion:** Report must use the correct class; no claim of "power-loss safe" from SIGKILL alone. Future host/power test requires its own approved procedure, not inferred from VM stop.
- **Resolution timing:** Required definitions before start; actual tests later with separate approval.

## F3-03 — Directory-entry and audit-head ordering are missing from the boundary list

- **Severity:** Medium
- **Area:** F3
- **Status:** FINDING — blocking pre-start boundary list revision
- **Original plan statement:** Plan enumerates temp fsync, journal, backup fsync/reread, same-FD, CREATE link/unlink, UPDATE rename, directory fsync, evidence fsync, final grant state [Plan lines 109–118](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L109), and generically says check all fsync returns. It does not explicitly inject crash after backup/evidence directory-entry creation or around audit head.json/segment/rotation writes.
- **Issue and attack scenario:** A file fsync does not make a new directory entry durable. A crash after backup file fsync but before backup directory fsync could leave backup bytes but no directory entry; after evidence file fsync before evidence directory fsync could lose evidence after target commit; audit log/head ordering could leave a torn audit or stale trusted head. The plan's “directory fsync” example is only after UPDATE rename, not all created entries.
- **Mandatory revision:** Add crash points and return-value checks for backup dir, evidence dir, audit segment dir, head.json update, temp dir unlink, CREATE link→unlink→dir fsync, and rotation boundaries. Specify atomic head/journal update method and fsync order.
- **Acceptance criterion:** Each listed dir-entry/audit-head boundary has an expected state and classification; report includes explicit proof that file fsync alone is not treated as directory durability.
- **Resolution timing:** Plan boundary list before start; tests in F3.

## F4-01 — Fork/split-view and replay are omitted

- **Severity:** High
- **Area:** F4 — audit integrity
- **Status:** FINDING — blocking pre-start plan revision
- **Original plan statement:** F4 test list: “*missing segment, duplicated segment, reordered segments, tail truncation, head rollback, and a truncated/partial last record.*” [Plan line 149](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L149) It does not mention audit fork/split-view or replay of a valid older anchored head.
- **Issue and attack scenario:** Two local-valid audit chains could share a prefix then diverge (fork/split-view); two writers after crash could emit same seq/hash differently; a remote anchor accepting an older valid head could be replayed. Tail truncation/rollback tests alone do not detect divergent valid histories or old valid signatures.
- **Mandatory revision:** Add fork/equivocation/split-view and anchor replay tests; define sequence/writer uniqueness, freshness/non-transferability, and what evidence proves only one valid history. Include same seq/different hash, divergent valid fork with shared prefix, old signed head replay, two writers, duplicate signed head.
- **Acceptance criterion:** Each fork/replay scenario is detected or causes STOP; anchor protocol has an explicit freshness/non-transferability property and acceptance test.
- **Resolution timing:** Test/requirements in plan before start; actual anchor design/feasibility in F4.

## F4-02 — No mandatory fail-closed rule for audit/anchor failure

- **Severity:** High
- **Area:** F4
- **Status:** FINDING — blocking pre-start plan revision
- **Original plan statement:** Table mentions anchor availability and network dependency [Plan lines 138–139](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L138) and step 2 says evaluate product fit/privacy/availability, but it does not specify whether or how formal writes stop when audit write or anchor is unavailable/corrupt.
- **Issue and attack scenario:** If a target commit occurs before audit and the anchor fails, a formal write may be un-audited or the system may retry and duplicate. If local-only fallback is allowed on network outage, root/administrator can take the system offline to bypass external anchoring. Retry after response loss can duplicate a signed head/audit entry.
- **Mandatory revision:** Define commit gating: audit evidence durably recorded and anchor condition satisfied before formal commit or an explicitly approved ordering; on audit unavailable/corrupt/timeout → STOP/BLOCKED, no local-only fallback. Define idempotency key/sequence for retries and duplicate submissions, timeouts, response-loss handling, and offline state visible to Human.
- **Acceptance criterion:** Fault injection at audit/head/anchor boundaries always leads to STOP (not silent commit), no duplicate anchor entries, and no alternate weaker anchor path. Policy explicitly reviewed.
- **Resolution timing:** Fail-closed rule in plan before start; actual anchor tests in F4.

## F4-03 — Same-host different-UID anchor must be declared root-controlled

- **Severity:** Medium
- **Area:** F4
- **Status:** FINDING (clarification required before start)
- **Original plan statement:** F4 lists “*Trusted external head on a different principal/device/service*” [Plan line 138](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L138) and says local root/admin can plausibly forge local evidence.
- **Issue and attack scenario:** A different UID/principal on the same host is not an anchor against root/admin; SIP protects system paths, not user-defined audit locations. Without explicit classification, a future design might mistake "different UID" for independent trust.
- **Mandatory revision:** State explicitly that same-host different-UID/principal/snapshot anchors are under root/admin control and are not independent against that actor; only a separate trust domain/device/remote service with explicit trust assumptions can qualify. Record the assumption in F4 acceptance criteria.
- **Acceptance criterion:** The F4 report must classify every anchor by its trust boundary; root-control classification must be explicit for same-host alternatives.
- **Resolution timing:** Plan text clarification before start.

## G-01 — Decision gates contain vague, non-observable success terms

- **Severity:** High
- **Area:** Cross-cutting / decision gates
- **Status:** FINDING — blocking pre-start plan revision
- **Original plan statement:** “GO for further work only if an acceptable principal/quiescence boundary, a credible Human intent design, a feasible external audit anchor, and power-loss test method are identified” [Plan lines 161–163](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L161). “credible/acceptable/feasible” are undefined.
- **Issue and attack scenario:** A paper design can be labelled credible or feasible without testing. Without pre-registered PASS/FAIL evidence criteria and negative controls, a later report can claim success while failing the actual security property; Human review becomes unanchored.
- **Mandatory revision:** For each F1–F4 research question define measurable evidence thresholds and required negative tests (e.g. old-FD write, same-UID UI impersonation, every crash boundary → no silent continuation, fork/replay detection). Use the existing VERIFIED/DOCUMENTED/EXPERIMENTALLY TESTED/INFERRED/UNVERIFIED scale with explicit meaning; add a decision table mapping outcomes to GO/CONDITIONAL GO/NO-GO. No actual results needed now.
- **Acceptance criterion:** Every planned F1–F4 question has a pre-registered acceptance result; "credible/feasible" replaced by observable property/evidence and negative control.
- **Resolution timing:** Plan revision before start.

## G-02 — No explicit disposition after F1/F2 NO-GO

- **Severity:** Medium
- **Area:** Cross-cutting / governance
- **Status:** FINDING (clarification required)
- **Original plan statement:** Plan says NO-GO if only protocol/manual or no Human-intent/anchor etc. [Plan lines 159–163](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L159); it does not state whether B+ stops or falls back to a weaker design.
- **Issue and attack scenario:** Once F1/F2 fails, continuing could unconsciously drift to B+ Lite/Hardened flock and call it strict. A no-go must not be treated as an implicit permission to reduce the security requirement.
- **Mandatory revision:** Add that an F1 or F2 failure records NO-GO for strict B+ and stops; any B+ Lite/Hardened flock/No B+ alternative needs a new Human decision and is not an automatic fallback. No implementation may proceed.
- **Acceptance criterion:** Post-no-go disposition is explicit and does not authorize a weaker design or implementation.
- **Resolution timing:** Plan text before start.

## Overall finding disposition

**All findings are plan-completeness / requirement-definition findings, not new experimental results.** The plan's high-level caution, F1 taxonomy, distinction of evidence classes, F2 rejection of admin/UID as Human, F3 failure-warning and F4 root-boundary warning should be preserved. The mandatory plan revisions are listed in `B9_G1_PHASE_2F_RESEARCH_PLAN_REVISION_PROPOSAL.md`; this register does not overwrite the original plan and does not authorize research start.

```text
FINAL REVIEW STATUS: FINDINGS — PLAN REVISION REQUIRED BEFORE PHASE 2F RESEARCH
FINDINGS: 14 (1 Critical, 8 High, 5 Medium)
NO IMPLEMENTATION / NO VM / NO SYSTEM CHANGES IN THIS REVIEW
B+ : EXPERIMENTAL / RESEARCH ONLY
R-24: PROPOSED / NOT ACCEPTED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
M2.1 BASELINE: UNCHANGED
```
