# B9 G1 Phase 2F Plan — Independent Adversarial Review

- Date: 2026-12-14
- Review mode: **STRICT READ-ONLY INDEPENDENT ADVERSARIAL REVIEW**
- Baseline commit reviewed: `723d7f993f3c4db11908530dd94029fcb5feb7bf`
- Objects reviewed:
  - `B9_G1_PHASE_2E_CLOSURE_AUDIT.md`
  - `B9_G1_PHASE_2F_RESEARCH_PLAN.md`
  - `B9_G1_PHASE_2F_REDTEAM_QUESTIONS.md`
  - Phase 2E design/test/red-team evidence only to verify facts
- Review verdict: **FINDINGS — PLAN REQUIRES MINIMUM REVISIONS BEFORE PHASE 2F RESEARCH STARTS**
- Research status: **RESEARCH / PROPOSAL ONLY — NO IMPLEMENTATION**
- B+ : **EXPERIMENTAL / RESEARCH ONLY**
- R-24: **PROPOSED / NOT ACCEPTED**
- G1: **NOT CLOSED**
- B9: **NOT READY / NOT AUTHORIZED**
- A1.1: **NOT AUTHORIZED**
- M2.1 baseline: **UNCHANGED**

> This review did **not** start the Phase 2E VM, run any new experiment, modify AIPM, or change the original Phase 2F plan. It is not approval of any implementation, risk, landing, or escalation. The revision proposal is a separate proposed amendment; it does not overwrite the reviewed plan.

## 1. Overall conclusion

The Phase 2F plan is directionally sound and much more careful than a typical architecture plan: it explicitly distinguishes UID separation from lifecycle/protocol/manual controls, rejects admin UID as Human intent, states that hash chains cannot stop root, and preserves research-only boundaries. Those parts are **PASS**.

However, the plan **cannot be treated as a complete research plan as written**. It omits several mandatory distinctions and acceptance criteria that could let a later report classify a non-solution as success:

1. **F1 — old FD versus old inode:** the per-generation-UID candidate says an old UID/FD loses access to the *new path* but does not state that a pre-existing open FD remains writable to the *old inode*, nor define how old inode reuse is prevented/tested. This directly conflicts with the task's mandatory distinction. **Blocking (F1-01).**
2. **F2 — Human fallback and display/trust:** the plan correctly says the built-in LocalAuthentication prompt is not enough, but it does not define fail-closed handling for absent Touch ID/Secure Enclave, remote sessions, passcode fallback, or recovery; nor does it specify an acceptance-level trust chain for the candidate signed UI and presence-gated key. **Blocking (F2-01/F2-02).**
3. **F3 — recovery and failure classes:** the boundary list is good, but there is no per-boundary expected-recovery decision table; the plan also conflates host-runner termination with VM forced power-off/physical loss without an explicit evidence classification. **Blocking (F3-01/F3-02).**
4. **F4 — fork/replay and fail-closed audit:** `fork`/split-view and replay of old anchored heads are absent, and the plan does not require formal writes to stop when audit/anchor is unavailable or corrupt. **Blocking (F4-01/F4-02).**
5. **Cross-cutting — vague success terms:** "credible", "acceptable", "feasible" and "sufficient" in the decision gates are not converted into observable PASS/FAIL/UNVERIFIED criteria. **Blocking (G-01).**

### Status matrix

| Review area | Status | Must revise plan before starting? |
| --- | --- | --- |
| Governance scope / non-authorization boundary | **PASS** | No |
| F1 — same-UID broker fencing | **FINDING** | Yes — F1-01/F1-02; F1-03 clarification |
| F2 — Human intent | **FINDING** | Yes — F2-01/F2-02/F2-03 |
| F3 — power-loss durability | **FINDING** | Yes — F3-01/F3-02/F3-03 |
| F4 — audit integrity | **FINDING** | Yes — F4-01/F4-02/F4-03 |
| Evidence labels / test reporting intent | **PASS WITH FINDINGS** | Add acceptance criteria (G-01) |
| Decision gates / outcome handling | **FINDING** | Yes — G-01/G-02 |
| Research-only boundary | **PASS** | No |

### Direct answers to the required final questions

1. **Is the Phase 2F research plan rigorous enough to start research?**  
   **Not as written.** It may start only after the minimal revisions in `B9_G1_PHASE_2F_RESEARCH_PLAN_REVISION_PROPOSAL.md` are accepted. The current plan has correct caution but lacks required definitions/acceptance criteria that affect whether F1/F2 are even solvable.
2. **Are there blocking issues requiring revision first?**  
   **Yes.** The mandatory plan-level blockers are F1-01 (old FD/old inode), F2-01/F2-02 (fallback and trusted UI/key binding), F3-01/F3-02 (recovery decision matrix and failure-class definitions), F4-01/F4-02 (fork/replay and audit fail-closed), and G-01 (measurable gates).
3. **Most important unresolved security question per area?**
   - **F1:** Can an old broker-principal FD still write an old inode and can that old inode re-enter the formal flow? Does any proposed design revoke that write, or only prevent opening the new path?
   - **F2:** Can a Human actually see and approve the exact operation fields through a trustworthy UI whose signature is required and bound to the digest?
   - **F3:** At every crash boundary, what is the exact permitted recovery state, and does an abruptly terminated VM test really represent the claimed failure class?
   - **F4:** How can audit fork/replay/tail rollback be detected with an anchor that root/admin cannot control, and does audit failure stop writes?
4. **Is there risk that requires explicit Human acceptance to continue?**  
   **Yes.** Dependence on a privileged OS mechanism or root/admin quiescence gate; an external anchor/service or another device; and any fallback in Human authentication that weakens the presence-digest proof. The plan itself correctly says not to call manual/admin procedures OS-enforced; a positive Human decision would still be needed before accepting such dependence.
5. **Can Phase 2F remain research-only without implementation?**  
   **Yes.** This review finds no need to expand authorization. Phase 2F should stay research-only; no new prototype, VM modification, service, permission change, or B9/A1.1 work is implied. No implementation authorization is granted.

## 2. Review basis and evidence limits

- The review examined the three files at the fixed commit and cross-checked the Phase 2E test/recording statements. [Phase 2E Test Results at 723d](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2E_TEST_RESULTS.md).
- No new commands/tests against a VM were run. Phase 2E's **experimentally tested** old-FD result (pre-existing writable FD still wrote after chown/chmod; stale b9broker child wrote after epoch bump) is used as evidence where stated.
- Public Apple documentation was read for the API and mechanism statements; this review performed no API probes. External docs are current at 2026-12-14; they do not prove behavior on every macOS/hardware version. Applicable target is macOS 27.x on Apple silicon where specified. **Any claim about actual behavior of LocalAuthentication, security enclave key ACLs, Endpoint Security, launchd cleanup, or VM disk sync remains a future test, not a result of this review.**
- The reviewed plan's use of "2E default synchronization mode" is not an instrumented measured value; a revised plan should record the actual initializer/sync mode or label it UNVERIFIED. [Plan §4.1](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L101)
- No system, VM, prototype, test, AIPM source, ADR, manifest, frozen spec, or historical Phase 2E evidence was modified.

## 3. F1 — Same-UID broker fencing: review

### 3.1 What is correct

- The plan correctly states the Phase 2E boundary is **UID-based file permission** and that epoch/sequence/launchd single-job state do not stop another same-UID process. [Plan §2.1](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L30)
- It correctly separates **OS permission / service lifecycle / program protocol / manual** categories and avoids labeling manual quiescence as OS enforcement. [Plan §2.3](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L45)
- It acknowledges launchd process-group cleanup is limited: children can change process group and processes launched outside the job are not covered. [Plan §2.2–2.3](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L38)
- It correctly rejects broker-exclusive FD/advisory `flock` as a same-UID write barrier and identifies authenticated-content as a different requirement. [Plan §2.2](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L41)

### 3.2 Critical gap — old FD remains writable to old inode

**Finding F1-01 (blocking).** The plan's per-generation-UID candidate states:

> “New UID owns target after each broker generation; old UID loses directory access; old FD refers to replaced inode … Old-generation UID or FD cannot access new path after reown, but new-generation children same issue; old content/availability effects remain.” [Plan line 39](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L39)

This is ambiguous in the exact place where precision is mandatory. **`chown`/`chmod` does not close existing file descriptors; an old process with an open writable FD can continue writing the old inode after its UID loses the new path.** Phase 2E experimentally observed a pre-existing writable FD write after chown/chmod; a stale b9broker-UID child wrote via an old FD after `launchctl kickstart -k` and an epoch increase. [2E Test Results §3, §7](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2E_TEST_RESULTS.md)

The plan does mention "FD to old inode" as an open question at line 59, but its candidate table/classification does not require the three-way distinction the task mandates:

| Required distinction | What the plan currently says |
| --- | --- |
| **Block new path access** | Says old UID loses directory access / cannot access new path (conditional on UID ownership actually changing). |
| **Revoke existing FD write ability** | **Not stated.** Open FDs are not closed by chown/chmod; old FD can still write old inode. The plan must state this and not imply new path denial solves it. |
| **Prevent old inode from being reused by formal flow** | **Not defined.** No required invariant, test, or acceptance criterion for hardlinks, leftover paths, backup/recovery promotion, rename, or inode identity. |

**Counterexample/attack sequence:** broker generation G1 (UID U1) opens target inode I1 with a writable FD; generation G2 (UID U2) is created and the path is moved/chowned to a new inode I2; the old U1 child still writes I1 through its FD. If I1 is still reachable by a hardlink, old path, an exported snapshot, a backup/recovery path, or can ever be treated as formal content by an automated step, the old UID can affect formal state without opening the new path. Denying `open(I2)` does not prevent any of this. This must be tested, not assumed.

**Required minimum revision:** add an explicit `PATH_ACCESS`, `EXISTING_FD_WRITE`, `OLD_INODE_REENTRY` table to F1 that:
- explicitly says chown/chmod/rename/unlink do not revoke an already-open writable FD; an unchanged old inode persists while an FD/hardlink exists;
- defines the required invariants for old inode re-entry through hardlink/rename/directory replacement/backup/recovery and an explicit `st_dev/st_ino` identity check or equivalent;
- treats F1-B per-generation UID as **UNVERIFIED**, not an approaching solution, until the old-inode cases are resolved;
- adds acceptance tests: old FD write after UID change/rename; hardlink/rename/unlink/directory replacement; new path access; old inode attempted formal reuse; if any cannot be proven → NO-GO for this architecture.

### 3.3 High gap — quiescence proof is not specified

**Finding F1-02.** The plan says manual root/admin gate “kills leftover processes, verifies lsof” and asks whether quiescence is acceptable, but it does not define **what a complete proof of no old writer consists of** or what the gate must check. [Plan §2.3–2.4](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L50)

Missing checks include: processes running as the broker UID that were launched outside the launchd job; children that changed process group; processes holding writable FDs to **old inodes** not visible under the current path; hardlinks; directories removed/replaced; and whether an apparently empty process list is race-free when starting a new generation. The phrase “verifies lsof” appears only in a classification note, not as a normative gate with evidence requirements.

**Required minimum revision:** define the trusted authority and the exact negative proof required before generation start; require explicit enumeration of broker-UID processes and all target/store/old-inode FDs, plus handling for detached/out-of-job processes. If any cannot be verified → STOP/BLOCKED; never fall back to protocol-only epoch checks. Record the gate output as evidence.

### 3.4 Clarifications required for candidate families

**Finding F1-03.**

- **F1-C Endpoint Security/MAC:** the plan says a MAC “could deny even same-UID/other processes (subject to policy correctness).” It must also state that a policy that only applies from its installation point onward cannot retroactively revoke already-open FDs; a design must specify how pre-existing FDs are drained or denied. [Plan §2.2 line 40](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L40) Endpoint Security authorization events are documented (e.g. AUTH_OPEN), but their exact scope for existing FDs, open-vs-write, deactivation, and deployment entitlement is **UNVERIFIED** and must be explicitly tested/limited. [Apple ES_EVENT_TYPE_AUTH_OPEN](https://developer.apple.com/documentation/endpointsecurity/es_event_type_auth_open)
- **F1-B per-generation UID:** its enforcement class should not be labelled “OS permission” in a way that suggests it revokes existing FDs. The only OS-permission claim supportable before testing is that old UID loses **future path access** under conditions in 3.2; existing FDs and old inode reuse stay unresolved. [Plan line 39]
- **Root/admin quiescence:** explicitly state that all same-host anchors/controls remain under root/admin control; no local different-UID anchor is an independent security boundary against that actor.

### 3.5 F1 verdict

**FINDING — not ready to start F1 research until the old FD/inode distinction and quiescence proof requirements are written into the plan.** The rest of F1's candidate taxonomy is useful and can remain as research scope. No mandatory requirement to build a new prototype is introduced.

## 4. F2 — Human intent: review

### 4.1 What is correct

- The plan explicitly rejects admin UID/code signature as proof of Human intent, and the unassisted LocalAuthentication prompt cannot display structured Change ID/path/hashes or produce a signed approval. [Plan §3.1–3.3](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L67)
- It correctly treats a custom signed UI plus presence-gated Secure Enclave signature as a candidate only, with spoofing/full-hash/UX caveats, rather than a solved mechanism. [Plan §3.2](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L73)
- It says no display is proof that the User read/understood a hash, and proposes a NO-GO rather than substituting UID if the proof cannot be achieved. [Plan §3.3–3.4](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L81)

Apple's LA API documents only a policy and an app-supplied localized reason, and a success boolean; it does not take structured Change ID/path/pre-hash/post-hash fields. This is a documented API limitation; actual prompt appearance on macOS 27 was not tested here. [Apple `evaluatePolicy(_:localizedReason:reply:)`](https://developer.apple.com/documentation/localauthentication/lacontext/evaluatepolicy(_:localizedreason:reply:)) [LocalAuthentication](https://developer.apple.com/documentation/localauthentication/lacontext)

### 4.2 Blocking gap — no defined fallback / stop policy

**Finding F2-01.** The plan mentions Touch ID absence, possible passcode fallback, remote operations and recovery only as items to consider; it does not define an outcome. [Plan lines 75–78, 91, 97](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L75) Missing decisions include:

- Does a device passcode fallback via `deviceOwnerAuthentication` count as Human presence for strict B+?
- If Touch ID is absent/unavailable or the Secure Enclave key ACL cannot require presence, is the operation **BLOCKED/NO-GO**, or is there an approved out-of-band/detached confirmation path?
- In a remote SSH/non-GUI session, or during recovery after a key is lost, what happens? Is any approval possible without a local trusted UI and device?
- If no Human confirmation UI can run, does the broker stop or can a fallback use admin credentials? The plan must say the fallback cannot be UID/sudo/admin.

**Required minimum revision:** add a mandatory "Human Authority Failure Matrix" with allowed outcomes for each absence/recovery case; default **fail closed / no-go** unless a Human-approved trusted alternative exists. `admin UID` is explicitly never an acceptable fallback. Tests must include unavailable biometrics, missing Secure Enclave-capable hardware, passcode fallback, remote/headless session, key loss/rotation, and restart.

### 4.3 Blocking gap — independent UI trust chain/acceptance not defined

**Finding F2-02.** The plan proposes a “signed, hardened confirmation app” but does not define the concrete trust chain that would allow the broker to accept its approval: which code identity identifies the UI, how the UI proves it received a **broker-authenticated** canonical request (rather than attacker-supplied text), how signing keys are access-controlled to that UI/app, how broker verifies the signature and exact fields, and what prevents a same-UID attacker from launching/spoofing/copying an approval UI. [Plan §3.2–3.4](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L73)

The plan lists these as research items/limits, but its candidate assessment calls the custom UI “possible in principle” without defining the minimum acceptable protocol. That could let a later report treat a code-signed UI and boolean prompt as a confirmed intent token.

**Required minimum revision:** specify the minimum prerequisite protocol to research/verify: broker-issued immutable canonical challenge + UI displays fields from that exact signed payload + presence-gated Secure Enclave signature over the whole digest + unique nonce/expiry/one-shot grant; broker verifies UI identity/key ACL, signature, field equality, nonce consumption; all failure paths stop. The independent red-team must attack same-UID/UI spoofing, request replacement, stale display, keyboard/accessibility injection, and copied signed app. No implementation is requested in 2F.

### 4.4 Medium gap — acceptance test for “clearly display”

**Finding F2-03.** The plan lists visibility/usability and human-factors review but no pass/fail criteria for “clearly display” full Change ID, path, operation, pre-hash and post-hash. [Plan §3.2–3.4](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L78) It also does not define how full 64-hex hashes must be shown without truncation (format, scrolling/expansion, copy verification) or how user comprehension is assessed. The phrase “human-factors review” is not an acceptance criterion.

**Required minimum revision:** define an observable UI acceptance checklist (all fields present in full; no truncation; exact match with broker-signed canonical request; displayed digest binding; screenshot/automated UI evidence; reviewer sign-off on spoofing/usability). Keep actual UX validation as 2F research output.

### 4.5 F2 verdict

**FINDING — not ready to start F2 research planning as-is.** The core rejection of LocalAuthentication-only, admin-UID, and code-signature-as-Human is correct; missing fallback policy and UI/key trust acceptance criteria are blocking plan revisions.

## 5. F3 — Power-loss durability: review

### 5.1 What is correct

- The plan explicitly distinguishes process-exit testing from actual power loss and states that the prototype's ignored fsync return values mean durability is not proved. [Plan §4.1](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L101)
- It recognizes `VZDiskImageSynchronizationMode.full` as stronger host-side virtualization synchronization but not a general physical-storage promise, and it plans a new disposable VM. [Plan §4.2–4.3](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L105)
- It includes most critical boundaries: temp fsync, journal intent, backup, same-FD read, CREATE link/unlink, UPDATE rename, directory fsync, evidence, grant state, and absent torn-record handling. [Plan lines 109–122](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L109)

Apple's docs: `.full` synchronizes to permanent storage holding the disk image; `.fsync` is best-effort; exact macOS host cache interactions must be recorded. [VZDiskImageSynchronizationMode.full](https://developer.apple.com/documentation/virtualization/vzdiskimagesynchronizationmode/full) [VZDiskImageSynchronizationMode](https://developer.apple.com/documentation/virtualization/vzdiskimagesynchronizationmode) These do not prove power-loss durability of physical storage.

### 5.2 Blocking gap — failure classes not actually separated

**Finding F3-02.** The plan says “Force-power-off the VM by abrupt host runner termination” and then calls that “VM power cut,” with a general limitation paragraph. [Plan lines 119, 126](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L119) It does not explicitly define and discriminate all of:

1. guest OS kernel panic/crash while VM remains under hypervisor;
2. abrupt host runner process termination (VM disappears; host OS/page cache may still flush);
3. VM forced power-off/reset (hypervisor invalidates guest state; host disk may still be fully powered and cached);
4. host power loss / physical media and storage-controller power loss.

These are not equivalent durability evidence. A host `SIGKILL` cannot simulate loss of host cache or controller cache; killing the VM process may let the host filesystem finish pending writes. The plan's generic limit is not enough to prevent overclaiming these as one test class. The user specifically required this distinction; it is absent as an explicit test matrix.

**Required minimum revision:** define four experiment classes (or more precise equivalents) with what is lost at each and allowed claims; state that only a separate host power-loss procedure can test host/device caches and even that cannot generalize across all hardware. No new experiment required now.

### 5.3 Blocking gap — no per-boundary recovery decision table

**Finding F3-01.** The plan lists crash points but does not define the expected post-crash classification/decision for each: which states are independently verifiable `VERIFIED`, which trigger `RECOVERY_BLOCKED`, whether any safe resume is permitted, and how to distinguish "state can be determined" from "ambiguous". [Plan lines 119–120](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L119) "Never auto-resume; if state is ambiguous → BLOCKED" is a useful default but not a recovery algorithm/success criterion. The user's required review asks whether recovery can safely choose recover/continue/BLOCKED at every interruption point; this cannot be assessed without a table.

**Required minimum revision:** require a table per boundary with persisted state (fsynced), target/backup/temp post-state, expected classification, allowed next action, evidence required, and explicit STOP conditions. For example: after durable evidence but before final grant result, whether the grant is treated as at-most-once complete/needs admin; after target rename before journal verify, whether target is new and blocked; if a transaction can be deterministically identified from hashes/journal, whether status is `RECOVERY_REQUIRED` or `BLOCKED`. No automatic continuation should be assumed; default BLOCKED unless explicitly proved safe.

### 5.4 Medium gap — directory fsync/audit boundary omissions

**Finding F3-03.** The listed boundaries include "after UPDATE rename, before directory fsync" but do not explicitly inject a crash after creation of `backup/` and `evidence/` directory entries, around `head.json`/audit state fsync, or after unlink of temp following CREATE link. [Plan lines 109–118](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L109) The line "Check all file/dir fsync..." is a general instruction, not an enumerated boundary. The Phase 2E source also showed `appendAudit` fsyncs file and dir but head.json durability ordering; future F3 must include it. Without this, a power loss could lose a directory entry (backup/evidence) or stale audit head while bytes survived.

**Required minimum revision:** add explicit durability requirements and crash points for each created directory entry and parent fsync (temp, backup, evidence, audit segment, head) and check all return values. Note that a file fsync does not make its newly created directory entry durable.

### 5.5 F3 verdict

**FINDING — not ready to start F3 as written.** The boundary list is a good start; it must define failure classes, per-boundary classification, and missing fsync/audit-head points. The VM test can remain research only.

## 6. F4 — Audit integrity: review

### 6.1 What is correct

- The plan correctly states hash chains need an anchor outside the attacker's control and that root/admin can rewrite log+head; root prevention is out of scope, and admin detection requires an external trusted anchor. [Plan §5.1](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L130)
- It identifies tail truncation, head rollback, segment deletion, rotation crash windows, and external anchor tradeoffs. [Plan §5.2–5.3](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L134)
- It does not propose a local-only mechanism as root-proof; the remote/device anchors are candidates needing trust assumptions. [Plan §5.2](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L138)

### 6.2 Blocking gap — no fork/split-view or replay analysis

**Finding F4-01.** F4's test list covers missing/duplicated/reordered segments, tail truncation, head rollback, truncated partial last record; it does **not** cover audit **fork/split-view** (two chains share sequence numbers/prefix before diverging, both local-valid) or **replay** of an older trusted head/signature (an attacker presents a valid old anchor as current). [Plan lines 149–150](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L149) The task explicitly requires fork and replay. Without freshness/anti-rollback binding (anchor nontransferable, latest point, unique writer), a remote anchor or signed head that accepts old states can miss forks.

**Required minimum revision:** add fork/split-view and replay tests: same-prefix divergent tails, same seq different hash, rollback to an older valid anchor, duplicated signed anchor, two writer processes after crash, and proof of freshness/non-transferability. Require an explicit acceptance for "what breaks a fork" and how broker/anchor chooses the only valid head. If this cannot be defined → NO-GO for that anchor.

### 6.3 Blocking gap — no audit-failure STOP policy

**Finding F4-02.** The plan mentions availability/retries only as anchor evaluation concerns; it does not state that **formal writes must fail closed** if the audit/evidence append or trusted anchor cannot be confirmed. [Plan §5.2](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L138) It also does not define offline anchor behavior, retries, duplicate submissions, or crash between write and audit. A design that commits the target first and logs later can produce un-audited formal writes; a design that retries a signed head can double-submit or fork.

**Required minimum revision:** require a precedence/commit-gating rule: e.g. audit availability and durable recording are a precondition for formal commit; if unavailable/uncertain → STOP, no fallback to local-only log; use idempotency key/sequence to make retry duplicate-safe; define offline/Remote anchor timeout and response-loss rules. Validate for anchor write after target commit (ordering) and failure. This is a research requirement, not implementation authorization.

### 6.4 Clarification — same-host different-UID anchor is not root-independent

**Finding F4-03.** The plan includes "trusted external head on a different principal/device/service" and says "local root/admin can plausibly forge local evidence." [Plan line 138](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L138) The revision should explicitly classify **same-host different UID / same-host different principal / same-host snapshot** as root/admin-controlled and therefore **not** an independent anchor against root. Only separate trust domains/device/remote service (still with assumptions) can qualify. This must be an explicit rule, not left to reader inference. [Apple SIP](https://support.apple.com/en-al/guide/platform-support/sup898b4a0db/web) does not protect user-defined audit paths.

### 6.5 F4 verdict

**FINDING — not ready to start F4 as written.** Anchor caveats and rotation boundary are good foundations; fork/replay and audit-failure write gating are required additions.

## 7. Cross-cutting review

### 7.1 Vague acceptance gates

**Finding G-01 (blocking).** The plan's decision gates use undefined terms: "acceptable principal/quiescence boundary", "credible Human intent design", "feasible external audit anchor", "power-loss test method are identified" and "unverifiable manual roots". [Plan §6](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L159) These are not observable PASS/FAIL criteria. Without a rubric, a "credible" design may be accepted after a paper review; a `PASS` could rely on an unverified assertion. The plan already asks every claim to carry an evidence level; that is necessary but not sufficient.

**Required minimum revision:** for each F research question define the evidence threshold and a pre-registered acceptance condition, including a negative control/attack that must fail; e.g. "a same-UID old FD cannot change any formal target/inode", "same-UID process cannot produce a valid human approval", "forced stop at each boundary yields only VERIFIED or BLOCKED—never silent continuation", "fork/replay is detected by the chosen anchor". A plan is not to give answers now; it must make the eventual answers unambiguous.

### 7.2 Missing F1/F2 no-go disposition

**Finding G-02.** The plan says strict B+ is not defensible if no F1/F2 solution and mentions NO-GO, but it does not state what happens after a NO-GO (stop; do not substitute B+ Lite/Hardened flock; do not move to implementation; record evidence and return to Human). [Plan §6 lines 155–163](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L155) A clear decision rule is needed so later work does not treat a failed strict requirement as permission to weaken the requirement.

**Required minimum revision:** add: if F1 or F2 lacks a defensible result, Phase 2F records NO-GO for strict B+, stops; any B+ Lite/Hardened-flock/No-B+ alternative requires new Human decision and is not an automatic fallback. No implementation changes.

### 7.3 Evidence-label discipline

**PASS WITH FINDINGS.** The plan uses evidence tags and "not tested" warnings in many places. For every research candidate/classification it should mark the current status explicitly (`DOCUMENTED`, `UNVERIFIED`, `CONDITIONAL`). In particular "F1-B per-generation principal" and "F2 custom UI" must not be read as validated; the revision should add `UNVERIFIED` status labels to candidate families until research is done. No new scope needed.

### 7.4 Governance boundary

**PASS.** The plan states no implementation, no VM modification, no production permission, no R-24 acceptance, no B9/A1.1 authorization, and keeps B+ research only. [Plan lines 4–14](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md#L4) No review finding contradicts this; the review itself adds no authorization.

## 8. Technical facts and evidence boundaries

| Claim | Status/limit |
| --- | --- |
| chown/chmod does not close an existing writable FD; old UID/FD may keep writing old inode | **EXPERIMENTALLY TESTED in 2E** (old-FD test). POSIX semantics; safe to state as a required design fact. |
| Old FD after rename still references old inode; old inode permanence while FD/hardlinks exist | **INFERRED from POSIX/2E**; must be tested for each proposed generation/UID change. |
| launchd job cleanup does not cover out-of-job children; child can change process group | **DOCUMENTED** (Apple DTS forum/launchd.plist) and **VERIFIED** in 2E for kickstart child; exact defaults/pg escapes require controlled tests. |
| Endpoint Security can deny same-UID file opens | **DOCUMENTED** event type; capability, pre-existing FD/rollback scope, entitlement, deployment are **UNVERIFIED**. |
| LocalAuthentication prompt shows only app-supplied reason and yields boolean | **DOCUMENTED API limitation**; actual UI details at macOS 27 not tested here. |
| Secure Enclave key use with access control can require user presence/biometric and sign digest | **DOCUMENTED capability**; exact flags, access group, hardware availability, re-prompt semantics are **UNVERIFIED**. |
| VZDiskImageSynchronizationMode.full syncs host disk image to permanent storage | **DOCUMENTED**; VMs do not represent all physical storage/caches. |
| fsync return values in 2E not checked; durability not proven | **VERIFIED source review** in 2E; future F3 must check errors. |
| hash chain detects tampering only with trusted external anchor; root can rewrite log+head | **VERIFIED/ DOCUMENTED**; no local hash chain is root-proof. |
| Same-host different-UID anchor protects against admin/root | **UNVERIFIED/INFERRED no** (root controls); must explicitly classify. |

### External references (apple docs accessed 2026-12-14; applicable macOS 27.x where noted; no new probes in this review)

- [LocalAuthentication / LAContext](https://developer.apple.com/documentation/localauthentication/lacontext)
- [evaluatePolicy(_:localizedReason:reply:)](https://developer.apple.com/documentation/localauthentication/lacontext/evaluatepolicy(_:localizedreason:reply:))
- [SecAccessControlCreateFlags](https://developer.apple.com/documentation/security/secaccesscontrolcreateflags)
- [Protecting keys with the Secure Enclave](https://developer.apple.com/documentation/security/protecting-keys-with-the-secure-enclave)
- [AuthorizationExecuteWithPrivileges (deprecated)](https://developer.apple.com/documentation/security/authorizationexecutewithprivileges)
- [Daemons and Agents (TN2083)](https://developer.apple.com/library/archive/technotes/tn2083/_index.html)
- [Apple Developer Forums — AbandonProcessGroup/process-group cleanup](https://developer.apple.com/forums/thread/852113)
- [VZDiskImageSynchronizationMode](https://developer.apple.com/documentation/virtualization/vzdiskimagesynchronizationmode)
- [VZDiskImageSynchronizationMode.full](https://developer.apple.com/documentation/virtualization/vzdiskimagesynchronizationmode/full)
- [Endpoint Security ES_EVENT_TYPE_AUTH_OPEN](https://developer.apple.com/documentation/endpointsecurity/es_event_type_auth_open)
- [Apple Platform Security — System Integrity Protection](https://support.apple.com/en-al/guide/platform-support/sup898b4a0db/web)
- [Apple Developer Forums — APFS directory-entry durability](https://developer.apple.com/forums/thread/857061)

## 9. Conclusion and recommendation

**Overall status: FINDING — PASS WITH REQUIRED REVISIONS.** The plan's scope, security caution, failure vocabulary, and research-only boundary are appropriate. It should not, however, be presented as ready for Phase 2F work until the mandatory plan revisions in `B9_G1_PHASE_2F_RESEARCH_PLAN_REVISION_PROPOSAL.md` are accepted. Those revisions are limited to definitions, required acceptance criteria, and test design descriptions; they do not start research, build a prototype, alter the VM, or authorize any implementation.

No implementation, R-24 acceptance, G1 closure, B9 landing, or A1.1 authorization is granted. After correction, the plan should return for a focused re-review before any Phase 2F activity begins.

```text
PHASE 2F PLAN ADVERSARIAL REVIEW: FINDINGS — REVISE BEFORE START
F1: FINDING (old FD/old inode; quiescence proof; candidate limitations)
F2: FINDING (fallback matrix; UI/key trust chain; display acceptance)
F3: FINDING (failure classes; per-boundary recovery table; dir fsync)
F4: FINDING (fork/replay; audit fail-closed; local anchor root boundary)
GOVERNANCE RESEARCH-ONLY BOUNDARY: PASS
NO NEW EXPERIMENTS OR IMPLEMENTATION IN THIS REVIEW
B+ : EXPERIMENTAL / RESEARCH ONLY
R-24: PROPOSED / NOT ACCEPTED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
M2.1 BASELINE: UNCHANGED
```
