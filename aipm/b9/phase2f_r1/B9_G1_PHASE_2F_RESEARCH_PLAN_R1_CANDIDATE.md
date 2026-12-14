# B9 G1 Phase 2F — Research Plan R1 Candidate

**CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH**

- Date: 2026-12-14
- Revision: R1 candidate (controlled revision of R0)
- R0 baseline: `723d7f993f3c4db11908530dd94029fcb5feb7bf`
- R0 adversarial review: `61b8867fcbf46193f998071593f074812278b96c`
- Nature: **RESEARCH / PROPOSAL ONLY — STRICT DOCUMENT-ONLY REVISION**
- B+ : **EXPERIMENTAL / RESEARCH ONLY**
- R-24: **PROPOSED / NOT ACCEPTED**
- G1: **CLOSURE NOT ACHIEVED**
- B9: **NOT READY / NOT AUTHORIZED**
- A1.1: **NOT AUTHORIZED**
- M2.1 baseline: **UNCHANGED**

> This is a candidate replacement for the reviewed R0 plan. It is **not adopted**, has **not** been approved by Human, and **does not authorize Phase 2F research to start**. It does not create a prototype, start any experiment, reboot or modify the Phase 2E VM, change AIPM/system permissions, accept R-24, or authorize any implementation, B9 landing, or A1.1 work. R0 and its review remain preserved historical documents until a separate Human decision adopts R1.

## 1. Purpose, scope, and preserved boundary

R1 is a complete research plan, not an implementation design. Its objective remains to answer whether a defensible **strict B+** write boundary is possible for AIPM, and to make the evidence requirements and no-go conditions explicit before research begins. It does not expand R0's research scope.

### 1.1 Preserved R0 objectives

The research must cover:

- **F1 — Same-UID broker fencing:** Can a design prevent old broker-principal processes, existing writable file descriptors (FDs), and old inodes from affecting formal targets?
- **F2 — Human intent authentication:** Can a design bind a real Human's presence/approval to the exact immutable operation digest, with trustworthy display and credential verification?
- **F3 — Power-loss durability:** What recovery states are safe at every durable boundary, and which failure classes can actually be tested?
- **F4 — Audit integrity:** What anchoring, fork/replay detection, rotation, and fail-closed rules are required for credible audit evidence?

R0 candidate families remain within scope for comparison: dedicated principal; per-generation principal; OS MAC/Endpoint Security; broker-exclusive FD/capability; authenticated-content store; trusted separate device/VM; LocalAuthentication; signed independent confirmation UI plus Secure Enclave; system authorization dialog; out-of-band Human-held device; external audit anchors. A candidate's presence in this document is **not** evidence that it works.

### 1.2 Non-goals and forbidden actions for Phase 2F

Phase 2F remains document/research-only. It does not:

- implement any architecture, service, broker, UI, helper, launchd job, ACL/permission setup or path migration;
- create or boot any VM, modify the Phase 2E VM/snapshot/test/red-team evidence, or run experiments;
- modify host accounts, permissions, ACLs, ownership, launchd, system security settings, AIPM source, ADR, Manifest, frozen specs, or Authorization Request §10;
- accept R-24 or any new risk; authorize B9 Formal Landing or A1.1; or change M2.1 baseline.

Any future experiment or implementation requires a separate explicit Human authorization. This R1 candidate does not grant it.

### 1.3 Relationship to prior evidence

Phase 2E's isolated VM validated a limited B+ prototype: cross-UID target-write isolation for UID 503; pinned-ad-hoc caller authentication; one-shot grant mechanics; process-crash fail-closed recovery; corrected audit verifier. It did **not** eliminate same-UID broker-principal writers/old FDs, establish real Human intent, establish power-loss durability, provide root/admin-resistant audit anchoring, implement audit rotation, or validate production signing/service/path migration. The R0 adversarial review concluded that the R0 plan required minimum revisions before research start (14 findings: F1-01 to F4-03 and G-01/G-02). R1 explicitly addresses those findings. [R0 review at 61b8867](https://github.com/liguanglong11/aipm-artifacts/blob/61b8867fcbf46193f998071593f074812278b96c/aipm/b9/phase2f_review/B9_G1_PHASE_2F_PLAN_ADVERSARIAL_REVIEW.md)

## 2. Evidence and decision vocabulary

Use these levels for all future Phase 2F claims; no claim may silently move to a higher level:

| Label | Meaning |
| --- | --- |
| **VERIFIED** | Direct reproducible read-only observation of the fixed artifact/system evidence in scope. |
| **DOCUMENTED** | Stated in provided Apple/published technical documentation (record link, access date and applicable OS version); not reproduced here. |
| **EXPERIMENTALLY TESTED** | Controlled isolated test with pre-registered procedure, positive and negative controls, logs and hashes. |
| **INFERRED** | Reasoned from verified/documented facts without direct test. |
| **UNVERIFIED** | Hypothesis or unknown; cannot be used as a guarantee. |

Review-result labels are separate: **PASS / PASS WITH FINDINGS / FINDING / UNVERIFIED / NOT APPLICABLE**. Evidence labels and review labels must appear near the claims they qualify. Existence of an API is not evidence that a security property holds. An isolated VM result does not establish production OS/device guarantees.

A design proposal may be **conditionally acceptable for research** only if it supplies all pre-registered criteria in §7. A candidate remains UNVERIFIED until the test evidence exists.

## 3. F1 — Same-UID broker fencing

### 3.1 Core fact to preserve

If target/store ownership is granted to a principal P, any process with P's effective UID has the same filesystem rights; `epoch`, broker protocol checks, `flock`, code signature, and a normal launchd job do not make an OS-enforced same-UID write barrier. In Phase 2E, a b9broker-UID child persisted after `launchctl kickstart -k` and wrote through an old FD after epoch changed. [VERIFIED: Phase 2E; INFERRED: general UID-permission consequence]

### 3.2 Three independent security targets (mandatory, non-interchangeable)

| Target ID | Security target (must be separately proved) | Counterexample if confused | Observable test and evidence | Negative control | Failure criterion |
| --- | --- | --- | --- | --- | --- |
| **F1-T1 New-path access** | An old UID/process cannot obtain a new writable access to the new formal path or any relevant ancestor after ownership/generation change. | Old UID fails `open(newpath,O_WRONLY)`, but holds FD to old inode and keeps writing it. | As old process after UID/generation change: attempt `openat`/open with write flags, create/unlink/rename in parent, symlink/hardlink, directory FD operations; record errors and inode identities. | Same path before change is writable as expected (proves test could succeed); new principal's broker can still write. | Any old-UID write path to new official path; any ancestor still old-UID writable; or affected state not denied by OS permissions. |
| **F1-T2 Existing-FD write** | An old process cannot continue writing a formal inode through an FD opened before the change. | New path denied but old FD still changes I1; a later recovery/formal flow could use/accept I1. | Hold writable FD to both target and backup/staging inodes before change; after chown/chmod/rename/unlink/UID change attempt writes; verify inode hash before/after. Repeat with old process, child, and backup/evidence FDs. | Pre-change write via same FD succeeds; a new process denied. | Old FD can modify any inode the formal flow can still read/accept; revocation is not demonstrated; or revocation relies on unverified assumption. |
| **F1-T3 Old-inode re-entry** | Old inode I1 cannot re-enter formal data/recovery authority through any reference. | I1 is no longer current path, but a hardlink/leftover path/backup/recovery or snapshot still promotes it. | Enumerate all links/aliases and `st_dev`/`st_ino`; attempt old inode via hardlink, leftover/renamed path, rename replacement, directory swap, backup/recovery and snapshot paths; try to make formal resolution choose it. | The new target inode I2 is the only accepted inode by an explicit allowlist/identity check; no old-inode path exists. | Any formal path/recovery accepts I1; identity check missing; backup/recovery can promote old data without explicit Human approval. |

**Mandatory statements:**

- `chown`/`chmod` do **not** automatically revoke an already-open writable FD.
- Restriction of old path access does **not** equal revocation of old FD write capability.
- An old inode without its current path does **not** mean it cannot re-enter via another reference.
- Change of UID, generation, or directory ownership must be separately tested against all three targets; none is presumed to solve the others.
- An `UNVERIFIED` result for any target cannot be reported as an OS-enforced fence. A design that cannot meet any target is **NO-GO** for strict B+; any residual acceptance requires a separate new Human risk decision and must not be labeled strict.

Acceptance requires pre-registered tests with actual FD/inode evidence and negative controls; not a paper proof only. Recording of `st_dev`/`st_ino`, link count, mode/owner, process UID/PID/ASID, timestamps and whether the operation succeeded is mandatory.

### 3.3 Candidate architecture families (R0 families retained, statuses explicit)

| Family | Enforcement class | What it could enforce | Critical limits/status |
| --- | --- | --- | --- |
| **F1-A Dedicated non-login principal + service lifecycle + quiescence gate** | OS permission for other UIDs; lifecycle-managed; manual gate | May prevent ordinary UID users from accessing store; root can start broker. | If broker principal processes remain, same-UID write risk. Launchd job management is not UID-wide cleanup. Quiescence must meet §3.5. **UNVERIFIED** as a complete fence. |
| **F1-B Per-generation dedicated principal** | Conditional OS permission (future) + lifecycle; requires root ownership changes | Could deny old UID future new-path opens after reown. | **Does not revoke pre-existing FDs; old inode may survive; must satisfy F1-T2/T3 or NO-GO.** Requires per-generation UID/root/ownership operations and inode registry. **UNVERIFIED**; not a solved design. |
| **F1-C MAC / Endpoint Security authorization policy** | OS-enforced only if successfully deployed, correctly scoped and still active; entitlement/MDM needed | Could authorize file operations by designated broker and deny others in policy scope. | Does not automatically revoke FDs opened before policy; AUTH events and coverage/existing FD behavior must be tested; deployment/entitlement complexity; root/security daemon compromise out of scope. **UNVERIFIED**. |
| **F1-D Broker-exclusive FD / capability** | Not an OS write barrier by itself; implementation detail | May restrict which FD the broker uses internally. | Another same-UID process can still open a path if permissions allow; `flock` is advisory and not a kernel write lock. Cannot be sole mechanism. |
| **F1-E Authenticated content store** | Integrity/authenticity (different property), not write-exclusion | Could prevent forgery of accepted content if verifier trust is outside attacker control. | Same UID can overwrite/truncate bytes (availability); changing from “only broker may write” to “only broker can authorize content” is a scope/requirement change requiring Human decision. Not current B+ write isolation. |
| **F1-F Trusted separate device/VM** | Different system/trust boundary (conditional) | Could provide a distinct principal/enclave. | Depends on external isolation; may not be local-first. Can be considered a research alternative, not a presumption. |

For any MAC/Endpoint Security design, **drain and close or separately deny every pre-existing usable FD** before relying on the policy; installing a policy after an FD exists is not a revocation. Any claim about existing-FD behavior must include a pre-opened-FD test. No MAC result may be reported unless this drain/deny and its evidence are stated.

A successful architecture must state: OS enforced vs lifecycle-managed vs protocol-only vs manual. **`epoch`/monotonic sequence is protocol-only**, never kernel fencing. `launchd` KeepAlive/bootout/process-group cleanup is lifecycle-managed, not a UID-wide invariant; a child can change process group, and out-of-job processes can survive. [DOCUMENTED/VERIFIED: Phase 2E and Apple process-group documentation]. Endpoint Security is a candidate OS mechanism, conditional on entitlement/deployment and tests; pre-existing FD behavior is unverified. [Apple ES_EVENT_TYPE_AUTH_OPEN](https://developer.apple.com/documentation/endpointsecurity/es_event_type_auth_open)

### 3.4 Mechanism/attribution classification requirement

For every proposed control, future reports must complete:

- enforcement class: **OS-enforced / lifecycle-managed / protocol-only / manual**;
- scope: new opens / existing FD / inode re-entry / audit / path / process;
- activation condition and lifetime;
- failure mode and fallback;
- list of things it does **not** enforce.

No mechanism may be called "OS-enforced" for per-generation UID until F1-T1/T2/T3 tests pass. Code signing proves code identity, not file-write exclusion. Same-host root/admin can control any local UID/launchd/anchor; trust assumption must be explicit.

### 3.5 Quiescence proof (F1-02)

Quiescence is a required **proof**, not a label. A complete proof must separately establish:

- **Q1** broker main process has exited;
- **Q2** all broker descendants/helper processes have exited;
- **Q3** all relevant processes under the old broker UID have exited (including detached/out-of-job children and processes whose process group changed);
- **Q4** all old writable FDs are closed (not merely absent from the current path);
- **Q5** old inodes are no longer referenced by formal data/recovery flows (allowlist/registry/hardlinks checked);
- **Q6** target inode-number reuse is addressed: an inode number is not a stable identity by itself; after delete/recreate the allocator may reuse numbers. Any identity proof must account for ABA/reuse (e.g. persistent object UUID/generation + content/hash, or a fresh immutable inode allocated and no-replace checked); an old inode number must not make a recycled inode look like the old formal inode.

Q1 does **not** imply Q2–Q6. `launchctl restart`, `kickstart -k`, an epoch increment, or one `lsof` snapshot is not proof. Required gate criteria:

1. **Trusted authority:** root/admin or an equivalent approved trusted principal must execute and attest the gate; classify the control **manual** unless a trusted OS mechanism enforces it.
2. **Process scope:** enumerate every process whose effective/real UID is broker UID (not just launchd job children); include children that changed process group/session and those launched outside the job; list PID, UID, start time, parent/process group, command.
3. **FD/inode scope:** enumerate all writable FDs from those processes referring to store/target/staging/backup/evidence/audit inodes, including old inodes with no current path; enumerate hardlinks/link counts and old-inode identity (`st_dev`/`st_ino`). A path-only `lsof` view is insufficient. Treat inode numbers as potentially reusable: add an ABA/reuse proof (persistent object identity, generation key and/or fresh inode allocation with no-replace verification), not st_ino alone.
4. **Stability/repetition:** after stopping/removing old processes and before starting the new generation, perform at least two full scans separated by a pre-registered interval, with new writer creation frozen (or otherwise prevented); zero matches are required in every scan. The procedure must state its race-control mechanism. Any new process/ FD or inability to enumerate → STOP. Prove no inode-number reuse/ABA ambiguity (Q6).
5. **Evidence:** retain scan time (monotonic/reference wall clock), scope, command/tool versions, per-process list, FD→inode mapping, path/link list, result, operator/root identity, and start time of new generation. A failed/incomplete gate returns `STOP/BLOCKED`; no generation starts.
6. **Human acceptance:** if only root/admin manual gates are feasible, the plan/result must mark it as a **Human-accepted operational safety assumption**, not a broker guarantee. Without explicit Human acceptance → NO-GO for strict B+.

No proof may be inferred from a successful service restart alone.

### 3.6 F1 research plan and pre-registered tests

These are research questions/tests to design later; no experiment is run by this R1 document.

- Compare F1-A/B/C/D/E/F against F1-T1/T2/T3, quiescence quality, root/admin assumptions, install/path/migration cost and cross-platform impact.
- For each candidate, record a claim table with enforcement class and `UNVERIFIED` status until tests.
- Required negative controls include: a pre-change FD write that succeeds; a new open/write path; a hardlink/leftover path old inode; a child launched outside the launchd job; a child changing process group; an old FD after chown/rename; a directory replacement; a simulated snapshot/recovery path; a read-only/locked filesystem.
- Required successful condition: OS-enforced or lifecycle/required manual gate meeting the specified Q-gates and all F1 targets; if only protocol/epoch or unverifiable manual controls remain → **F1 FAIL → strict B+ NO-GO** (not a protocol-only redesign).

### 3.7 F1 no-go criteria

Any of the following is a F1 failure (record evidence and stop strict B+ track):

- old FD writes any inode formal flow can still read/accept; or old inode re-entry cannot be prevented;
- only launchd/epoch/`flock`/protocol checks protect target; or quiescence proof cannot be completed;
- reliance on a manual gate without Human acceptance, or root/admin trusted boundary not explicitly accepted;
- an OS MAC/permission mechanism's scope cannot be validated or deployment entitlement is unavailable.

No automatic fallback to B+ Lite/Hardened flock is permitted (see §7.3).

## 4. F2 — Human intent authentication

### 4.1 Requirement

Human intent must be bound to the **specific immutable operation** — at least Change ID, operation type, canonical target path, expected_pre_hash, expected_post_hash, request ID, nonce, expiration, and authorization/policy state — with a verifiable record that an arbitrary background/admin process cannot produce merely by having a UID, sudo, code signature, or a process-derived boolean. Admin UID, code signature, and a bare LocalAuthentication success are not Human intent. [R0 requirement retained]

### 4.2 Mechanism assessment (R0 options retained, limits explicit)

- **LocalAuthentication / Touch ID alone:** The API takes an `LAPolicy` and app-provided `localizedReason`, and reports success/failure; Apple describes `localizedReason` as a short clear app-supplied authentication reason. It does not accept structured Change ID/path/pre-hash/post-hash fields and does not return a signed approval over them. [DOCUMENTED: Apple LocalAuthentication docs]
- **LocalAuthentication + Secure Enclave key:** a presence-gated key may be used to sign data, but Secure Enclave/LA do not automatically provide a trusted display or bind what the Human saw; key ACLs, per-signature user presence, access groups, code requirement, hardware availability and UI trust must be verified. [DOCUMENTED capability; UNVERIFIED security claim]
- **System authorization dialog / Authorization Services:** designed for administrator privileges/rights; not a structured operation digest and not a Human-intent proof. `AuthorizationExecuteWithPrivileges` is deprecated. [DOCUMENTED]
- **Independent signed confirmation UI + presence-gated Secure Enclave signature:** candidate only; its trust chain is specified in §4.4 and remains UNVERIFIED.
- **Out-of-band Human-held device/QR:** candidate only; separate trust domain/device may show full fields but needs digest binding, freshness/non-transferability and recovery rules.
- **No mechanism is allowed to fall back to admin UID, sudo, a background process, or an unauthenticated local socket.**

### 4.3 Human Authority Failure Matrix (mandatory)

Default outcome for every row is **STOP / NO-GO** unless a new Human-approved trusted alternative is separately authorized. This document does not authorize any such alternative.

| Condition | Required default outcome |
| --- | --- |
| Touch ID / Face ID absent, unavailable, or no biometric sensor | **STOP/NO-GO**; no automatic password/admin-UID substitution |
| Biometric authentication fails/cancelled, sensor unavailable, or policy cannot evaluate | **STOP** |
| Secure Enclave-capable hardware/key or presence-gated signing unavailable | **STOP**; no unsigned/software-only or boolean-only fallback |
| Device passcode fallback offered by the OS | **Not assumed allowed.** Requires explicit Human policy; until then **STOP/NO-GO**. Passing `deviceOwnerAuthentication` with passcode is not automatically Human intent |
| Only password, admin UID/sudo, or background-process identity is available | **NOT EQUIVALENT — prohibited as Human intent** |
| Remote / headless / no graphical session | **STOP/NO-GO** unless a separately approved out-of-band trusted device/recovery path exists |
| Key loss, device replacement, key rotation, recovery after lost presence device | **STOP** until Human re-authorizes enrollment of a new trusted key and no old signature can be accepted |
| Broker, UI, keychain, key ACL, or required verifier unavailable | **STOP**; no alternate unauthenticated fallback |
| Existing challenge expired, revoked, consumed, stale, or from an older policy/key generation | **STOP**; no automatic reissue without new Human approval |

Any alternative that lowers presence or digest-binding strength must be recorded as a **Human decision**, not silently accepted by research. If no valid path is possible, F2 = NO-GO for strict B+.

### 4.4 Required trust chain for the realistic candidate

Future F2 research must define and validate the following. R1 does not implement it.

1. **Broker canonical challenge generation.** After validating a request against the broker's role/policy, the broker generates an immutable canonical challenge. It includes a format/version, a unique challenge ID, Change ID, operation, canonicalized target path, expected_pre_hash, expected_post_hash, request ID, nonce, expiration, authorization policy/identity and any required preconditions. Canonical serialization/digest must be unambiguous (e.g. length-prefixed or clearly delimiter-free fields); no two distinct logical requests may collide. The challenge is bound to the transaction/grant, not a free-text message.
2. **Field binding.** The challenge digest must cover all fields listed in item 1. Changing any field, including path normalization/alias, operation, hashes, expiry, nonce, request ID or Change ID, must invalidate approval. Use the exact broker-calculated bytes, not caller-supplied display strings.
3. **UI verifies broker authenticity.** The UI must verify the challenge really came from the trusted broker (broker signature/pubkey or authenticated channel bound to broker identity), not just receive attacker-supplied text. Define anti-confusion for user identity and replay state.
4. **UI code identity and update trust chain.** The authorized UI must be identified by a pin-able code-signing identity/designated requirement, not just app name; its Developer ID/team, stable identifier, binary hash/entitlement and update mechanism must be part of the trust model. A same-UID attacker must not be able to install/replace a malicious UI or use a lookalike to obtain a valid signature. Notarization/update/recovery policy must be defined.
5. **Signing-key access control.** A Secure Enclave-backed non-exportable key (where available) must be access-controlled via `SecAccessControl` and keychain/access-group policy so it requires presence for each use and is bound to the authorized UI's code requirement. Verify available flags, key lifecycle, code-signing/development/test signing, access group, backup/export prohibition and fallback behavior. [DOCUMENTED APIs; exact behavior UNVERIFIED]
6. **Full-digest signature.** The presence-gated private-key operation signs the canonical digest (including Change ID, operation, path, both hashes, request ID, nonce, expiry and all policy fields), not a boolean, screenshot, short code, or freely worded phrase. Test that every field mutation invalidates verification.
7. **Broker verification.** Broker verifies: UI identity and key access-control/code binding (as available), signature over exact canonical bytes, challenge ID/nonce/expiration, one-time consumption, revocation state, all field equality and policy version. A boolean LocalAuthentication response is never accepted as authorization. Revocation and expiry must persist across crash/restart. The broker must record the full audit reference.
8. **Attack resistance.** Tests must cover same-UID spoofing, lookalike/copied UI, overlay/focus injection, accessibility input injection, request substitution, stale/rollback display, downgrade to passcode or no-UI, boolean/signature replay, key-ACL bypass, altered path/hash, crash/restart after consumption, race between display and execute, and a hostile broker-request issuer. The design must not assume Secure Enclave provides trusted display or that LocalAuthentication binds specific operation content.

### 4.5 Observable display criteria (F2-03)

The confirmation UI must present, in full, human-readable and unambiguously formatted form:

- Change ID;
- operation (CREATE/UPDATE, with target state);
- canonical target path (the exact approved path, not an alias/hardlink);
- full expected_pre_hash (64 hex digits, not truncated);
- full expected_post_hash (64 hex digits, not truncated);
- authorization expiration and nonce/request ID (as required to prevent replay);
- clear warning of the impact/irreversibility of the operation.

**No** truncation, hiding, collapsing, or partial-digest-only display is allowed; any expansion/scroll view must keep the full value exact and be usable. Use predefined stable labels/formats (or a separately approved deterministic schema), e.g.: `Change ID: <value>`, `Operation: CREATE|UPDATE`, `Canonical target path: "<value>"`, `expected_pre_hash (64 hex): <value>`, `expected_post_hash (64 hex): <value>`, `Authorization expires: <UTC ISO-8601>`, `Request ID: <value>`, `Nonce: <value>`, and a conspicuous `Warning: formal write / no-replace / risk` banner. Acceptance evidence must include an actual screenshot/screen capture, machine-comparable field values, exact equality to the broker canonical challenge, and a negative test with mutated/truncated fields. An independent reviewer must explicitly sign off that no field is concealed or truncated; reviewers must check overlay/stale/focus/accessibility issues. A clean UI cannot prove comprehension; human-factors findings remain a research limitation, not a guarantee.

### 4.6 F2 research tasks and acceptance

F2 research must compare the candidates in §4.2, document LA/SecAccessControl API facts and hardware availability, design the signed confirmation protocol, define fallback outcomes in §4.3, and attempt the attacks in §4.4 item 8. It must distinguish code-signature verification from Human approval and record evidence levels. The acceptance gate is that a same-UID process cannot obtain a valid approval for a request different from the one displayed/confirmed, no admin/UID/boolean fallback exists, and all required fields are fully displayed and cryptographically bound. If that cannot be demonstrated → **F2 NO-GO for strict B+**, not a weaker substitute.

No F2 implementation, UI build, key creation, keychain operation, or LA/Secure Enclave probe is authorized by this R1 document. Any future test requires separate Human approval and environment authorization.

## 5. F3 — Power-loss durability and recovery

### 5.1 Current evidence boundary

Phase 2E tested process-level exits and fail-closed recovery only. Its source did not check some `fsync` return values, and its tests cannot demonstrate host power-loss durability. `fsync`/directory fsync semantics and storage caches must be separated. [VERIFIED source review; UNVERIFIED durability]

### 5.2 Failure classes (seven required, not equivalent)

| Class | Meaning / possible simulation (future, separately approved) | What it can test/prove | What it cannot prove |
| --- | --- | --- | --- |
| **FC-1 Ordinary process crash** | Client/helper process exits unexpectedly while broker/VM continue. Test client recovery only. | Process-level request/ownership handling; no formal write state proof if broker did not commit. | Does not prove broker crash or storage durability. |
| **FC-2 Broker SIGKILL** | Kill only the broker process by signal while OS/VM stay up. | Broker crash/fail-closed, orphan children, in-memory loss; if all relevant data were file-backed and host caches survive. | Not kernel/host/device crash; no proof that `fsync` reached permanent media. |
| **FC-3 Guest OS crash / kernel panic** | Cause guest kernel crash/panic in a disposable VM; reboot same disk. | Guest memory loss, filesystem/APFS recovery under guest crash, fsync ordering in the guest. | Hypervisor/host and storage-controller cache loss remain untested. |
| **FC-4 Host runner SIGKILL** | SIGKILL the host process running the VM (`VZ...` runner), leave host OS running; restart runner from same VM disk. | Abrupt loss of guest vCPUs; host OS page cache may continue, so disk state may differ from physical power loss. | Not host OS crash, not host power loss, not controller/cache loss. Must not be called physical power loss. |
| **FC-5 Hypervisor forced stop/reset** | Force-stop/reset VM via hypervisor API/second harness; guest cannot flush. | Guest/hypervisor abrupt-stop behavior and disk-image persistence under that virtualization stack. | Host power loss/cache loss and arbitrary hardware still out of scope. |
| **FC-6 Host OS crash** | Crash/reboot host OS (requires a separate disposable lab/host, not the main workstation). | Host filesystem/APFS cache recovery and VM/disk-image durability across host crash. | Still not physical power loss/controller cache loss across all hardware. |
| **FC-7 Physical power loss / storage-cache loss** | Remove host power and/or device power in a controlled lab; never on the shared workstation without explicit approved procedure. | Hardware/power-loss cache behavior on one recorded configuration. | Never universal across all Macs, drives, controllers, filesystems, SMB/NFS, firmware. |

All tests must record: OS/storage versions, VM configuration, `VZ` caching/sync setting (e.g. `VZDiskImageSynchronizationMode.full` where applicable), filesystem, host cache state, harness, fault point, bytes/hashes, boot IDs and timestamps. [DOCUMENTED: VZDiskImageSynchronizationMode docs; `.full` synchronizes to permanent storage holding the disk image; `.fsync` is best-effort]. This does not guarantee physical media durability.

**Mandatory claim rules:** no result from FC-2/3/4/5 may be labelled “power-loss safe”; FC-7 alone supports a scoped physical power-loss claim. FC-6 requires separate host crash authorization. R1 creates no experiment.

### 5.3 Per-boundary recovery decision table (F3-01/F3-03)

**Atomic update/fsync order requirement (before starting tests):** specify the exact method for journal and head updates (e.g. create-new temp→write→fsync→rename→parent-dir fsync, or append with durable record framing), the directory entries each method creates/replaces, the fsync order relative to the target commit, and the crash points at each step. Do not rely on an unspecified “atomic update”; see B04/B05/B13/B14 and the CREATE dir fsync requirements in B06/B07.

For every boundary below, future research must record **potential observed states**, **automatic recovery allowed (yes/no)**, **continuation allowed**, **when BLOCKED**, **required evidence**, **how ambiguity is judged**, and **Human intervention required**. Default for every incomplete/ambiguous state is **NO automatic continuation → BLOCKED**. `RECOVERY_REQUIRED` may be presented as a deterministic proposal only if the pre-registered state/identity proofs pass; actual target writes need explicit Human authorization, never auto-retry. A “successful recovery run” is not by itself acceptance; state/hash/identity must be proved.

| ID | Boundary / possible crash points | Potential observations after reboot (to be explicitly enumerated by test) | Auto recovery / continue allowed | Required state/evidence to be proven; BLOCKED/ Human rule |
| --- | --- | --- | --- | --- |
| **B01** | Staging creation/write/fsync | No temp or torn temp; temp exists with partial/complete bytes; hash mismatch; no journal intent. | **No automatic target write.** Pre-intent safe abort only if no durable intent and target old. | Prove temp not promoted, target pre-hash unchanged, no journal/intent; fail/unknown → BLOCKED. Any unparseable row → BLOCKED. |
| **B02** | Backup creation/write/fsync | No backup or torn/partial backup; file exists with hash good/bad; backup directory entry perhaps not durable. | No auto restore/commit. | Verify backup file hash and that no target was changed; absent/ambiguous backup prevents UPDATE commit. | Same; recovery uses old target only if pre-hash proof; otherwise BLOCKED/Human. |
| **B03** | Backup directory fsync | Backup file may exist in page cache but directory entry may be absent/torn after reboot. | No auto recovery. | Prove directory entry durability + hash; if cannot, treat backup absent → UPDATE blocked. | Missing entry after file fsync proves file fsync ≠ directory durability; BLOCKED. |
| **B04** | Journal creation/append/fsync | No journal; empty/partial/torn record; valid record; stale head; extra partial line. | No automatic retry. | CRC/canonical parse + fsync proof; sequence and previous-state match; torn/unparseable → BLOCKED. | Ambiguity defined as any parse/CRC/sequence/identity mismatch or missing required state. Human required for recovery write. |
| **B05** | Journal directory entry durability | Journal content existed in cache but newly created name missing after crash; journal name present but corrupt. | No auto continue. | Verify entry exists and fsync of journal parent; absent/torn → BLOCKED for any affected transaction. | If transaction state cannot be established → STOP; no fallback. |
| **B06** | CREATE no-replace link; target parent-directory fsync durability | Target absent; target exists (maybe linked); temp exists; both names same inode; unrelated target inode; link returned success but parent dir entry may not be durable; link return error/unknown. | No automatic unlink/retry. | Check `link` return; require fsync of target parent directory (and path-specific evidence); if target exists verify same expected post-hash/inode and evidence proves this transaction; otherwise BLOCKED. Do not replace existing target. | Existing target/unknown inode/conflicting hash; parent fsync unverified → BLOCKED; Human decision. |
| **B07** | CREATE unlink (temp after link); temp-directory fsync | Target and temp both present (same inode) or temp gone; temp dir entry still present after crash; link count inconsistent; unlink return unverified. | No auto unlink/rename. | Check unlink return; require temp-directory fsync; verify inode identity/link count and target hash; if same inode and target matches classify; never promote old inode. | Temp dir fsync/entry unknown, link/hardlink/old-inode state unknown → BLOCKED. |
| **B08** | UPDATE rename | Target old or new; backup present; temp present/absent; torn rename ambiguity. | No automatic reapply. | Verify target hash equals expected_pre or expected_post; use journal/inode evidence; otherwise BLOCKED. Renaming old/new may be `RECOVERY_REQUIRED` with Human approval; no auto retry. | Target hash neither pre nor post; mismatched inode → BLOCKED. |
| **B09** | Target parent directory fsync | Rename may or may not survive; target old/new; directory entry missing. | No auto recovery. | Require parent-dir fsync proof and inode identity; unknown durability → BLOCKED. | File rename returning success without dir sync is not enough; ambiguous → BLOCKED. |
| **B10** | Evidence creation/write/fsync | Evidence absent/partial/good; evidence file hash mismatches; dir entry not durable. | No auto commit/cleanup. | Verify evidence parse/hash/fields against journal and target; if missing/torn, transaction cannot be `VERIFIED`; BLOCKED for that tx. | Evidence content proves only what it contains; lack → no verification. |
| **B11** | Evidence directory fsync | Evidence file bytes exist but new directory entry may not survive; entry missing after crash. | No auto retry. | Require parent dir fsync proof and content hash; absence → treat as no evidence → BLOCKED. | Parent fsync required separately from file fsync. |
| **B12** | Audit segment creation/rotation | Old segment intact; new segment missing/torn; rotation rename/link state; both/duplicate segments; seq gap. | No auto insertion/duplication; no formal commit if audit incomplete. | Verify sequence contiguous, segment hashes/links, rotation metadata and directory fsync; ambiguous/torn → BLOCKED. | Missing/duplicate/reordered/seg gap → BLOCKED; recovery only after verified head. |
| **B13** | `head.json` creation/replacement | Old head or new head; torn/partial head; head missing; head/segment mismatch. | No automatic copying/rollback. | Verify against segments/records and external anchor if available; seq/hash must equal proven ledger head. | Head missing/torn/mismatch → BLOCKED; root/admin may rewrite → outside guarantee. |
| **B14** | Audit/head directory fsync | Head/audit segment file content may not have durable directory entry; rotation entry missing. | No auto continue. | Verify parent dir fsync for each new name; absent entry = no durable audit evidence → BLOCKED. | Required audit gate fails → no formal write. |

**Definitions:** `VERIFIED` means all required preconditions/hashes/durable entries are proven by evidence; `RECOVERY_REQUIRED` means a deterministic recovery classification is possible but requires explicit Human authorization; `BLOCKED` means required state or evidence cannot be proved, a precondition fails, or `RECOVERY_REQUIRED` is not approved. Any ambiguity (torn record, missing required fsync proof, unknown inode, missing directory entry, sequence mismatch, conflicting hash, unknown origin) is BLOCKED. A process's report of “recovery succeeded” without these proofs is insufficient.

**Mandatory durability rules:** check every return from `fsync`/write/link/rename/close; separate file-content fsync from parent-directory entry fsync; use a durable ordering for journal before target write; use crash tests for each boundary and each newly created directory entry (backup, evidence, audit segment, head). Ensure `F_FULLFSYNC` vs `fsync` requirements are studied for APFS and recorded, including device caches. A normal file `fsync` does not make a new directory entry durable. [DOCUMENTED: Apple fsync/F_FULLFSYNC and APFS discussion; exact behavior unverified]

**No result may be labeled “recovered” merely because a recovery routine executed.** Acceptance requires pre-registered classification at each boundary, correct target/inode hashes, no silent continuation and no duplicate execution. R1 does not execute any test.

## 6. F4 — Audit integrity

### 6.1 What hash chains can and cannot prove

A record's self-hash and its `prev` link prove internal consistency only relative to a trusted starting point. A trusted head snapshot can detect local tail truncation/deletion if the attacker cannot rewrite the head. It does not prevent an attacker with write access to both log and head from recomputing the entire history. Root/admin can rewrite local logs/heads and are outside any B+ guarantee. Hash chains do not provide an independent external anchor by themselves. [VERIFIED: Phase 2E evidence; general cryptographic property; DOCUMENTED]

### 6.2 Trust boundary classification (F4-03)

| Actor / anchor class | Trust classification for audit | What it can/cannot resist |
| --- | --- | --- |
| **Same-UID client process** | Adversarial ordinary client; not trusted | Must not be able to write audit; must not be accepted as authority. |
| **Different UID on same host (ordinary user)** | OS permission separation, but same host root/admin can control it | May block non-root writes if permissions correct; **not an independent anchor against root/admin**. |
| **root / administrator** | Trusted out-of-scope actor for B+ guarantee; can rewrite local logs+head, change permissions, stop services | Cannot be resisted by a local hash chain or local second service. Any claim otherwise is false. |
| **Remote append-only service** | Separate trust domain only if controlled/attested independently of local root; network/availability/privacy trust assumptions | Could detect local rollback if it receives and protects a fresh head; if local root can authenticate/rewrite it or suppress traffic, no guarantee. Offline/partition behavior must be specified. |
| **Independent device** | Separate hardware/principal with its own protection; key/counter/state must not be controlled by local root | Could anchor freshness/rollback if protocol is non-transferable and state is not local-root controlled; hardware/key recovery/loss and availability are part of trust. |
| **Human-held external anchor** | Out-of-band trusted human record/device | Could provide an external checkpoint; needs authentic freshness, manual burden, recovery/loss policy; not an automatic availability guarantee. |

**Mandatory statement:** any same-host different-UID/principal, second local file, same-host launchd service, local snapshot, APFS/Time Machine snapshot, or local unified log is **still controlled by root/admin** and is **not** an independent anchor against root/admin. SIP protects system paths; it does not make a user-defined audit path root-proof. [DOCUMENTED: Apple SIP; INFERRED trust consequence]

### 6.3 Audit integrity threats/tests (F4-01)

Future tests must include both locally valid chains and divergent histories:

- two histories with valid internal self-hash/link chains from a shared prefix (fork/split-view);
- same sequence number, different content/hashes;
- old valid anchored head replayed after newer records;
- segment deletion, segment substitution, segment reorder, tail truncation, head rollback;
- rotation followed by replay of an old segment/old generation head;
- two concurrent writers producing divergent sequence/hash branches after crash or split-brain;
- duplicate signed head/anchor response, stale remote state, response-loss and retry.

**Writer/sequence uniqueness requirement:** define single-writer ownership (writer ID/epoch) and unique sequence allocation; sequence numbers must not be reused or allocated by two live writers. State how ownership is granted, stored, revoked, and recovered; a new writer may start only after the quiescence/identity gate and revalidation. A second writer or duplicate/reused sequence is a blocking split-view failure, not a retry. Test concurrent writers and duplicate writer starts explicitly.

A **trusted independent observer** must be able to detect a split-view without relying only on the current broker's claimed head. The plan must define what the observer reads (log segments, trusted anchor), what authenticated freshness/non-transferability property it verifies, and how it accepts exactly one history. If any fork/replay cannot be detected by the chosen anchor, that anchor is not adequate for that threat.

### 6.4 Audit fail-closed policy (F4-02)

Formal writes may commit only after the pre-defined audit and anchor trust condition is satisfied. At minimum, the following must cause **STOP/BLOCKED; no formal write, no alternate weaker log/anchor**:

- anchor unavailable / timeout / partition / authentication or policy failure;
- audit/evidence corruption, unparseable or torn record, missing durable directory entry;
- rollback, head mismatch, sequence gap, signature invalid, fork/split-view detected;
- duplicate or ambiguous submission, stale challenge, expired grant, revoked policy.

Required protocol:

1. Define the commit precedence: audit/evidence durability + anchor confirmation is a precondition to final target commit, or an explicitly specified ordering whose crash windows are covered by §5.3. Never commit the target then omit/skip audit.
2. On any audit/anchor failure: mark transaction `BLOCKED`, preserve local evidence, stop further formal writes until resolved; do not automatically revert to local-only auditing; no bypass.
3. Retry only idempotently by operation/grant/sequence/audit ID. A response-loss retry must be recognized as duplicate and must not append duplicate anchored state; conflicting returns → BLOCKED.
4. After recovery/service restart, revalidate all audit heads/signatures/anchors/nonce state before authorizing any new write. A recovery UI/administrator action must not waive audit requirements.
5. Audit failure is itself auditable evidence where possible. A partial state cannot be reported as VERIFIED.
6. **Human-visible blocked state:** any audit/anchor offline or BLOCKED state (including timeout, missing signal, last known seq/head, cause and time) must be conspicuously shown in the Human-facing broker/UI status. No silent queueing and no “continue anyway”; formal writes remain BLOCKED until the condition is resolved and revalidated under the approved policy.

### 6.5 Audit rotation (R0 retained, required tests)

Define segment schema, segment head/footer, sequence/generation, previous-chain links, head anchor and atomic rotation. Required boundary tests: before/after segment rename/link, old head replaced, missing/duplicated/reordered segment, old segment replay, crash during rotation and recovery. Rotation must preserve chain continuity/generation semantics; a successful file rotation is not enough. Rotation implementation is not authorized by R1.

### 6.6 F4 acceptance / no-go

An F4 PASS requires an independent trusted observer to detect all fork/replay/rollback tests for the chosen threat model, and audit/anchor failure must stop formal writes. If only local mutable anchors or a current-broker-reported head are available, F4 is **FAIL** relative to root/admin and only a local (non-root) tamper-evidence claim can be recorded, not a strict B+ / root-resistant claim. No anchor acceptance is pre-approved.

## 7. F1–F4 pre-registered decision gates (G-01)

### 7.1 Mandatory pre-registration template

Before any future Phase2F test, each research task must commit to a verdictable record (in a fixed research log) containing:

`task_id; hypothesis; threat_model; positive_control; negative_control; test_procedure; expected_evidence; pass_criteria; fail_criteria; unverified_criteria; stop_criteria; preregistration_reference`.

The standard/criteria must be registered before running the tests. After data are observed, criteria may not be changed to manufacture a PASS; a post-hoc criterion is a new research task requiring independent review. Every result must report its environment, exact steps, observed state, evidence hashes/paths, and one of PASS/FAIL/UNVERIFIED. A “plausible” design or missing experiment is UNVERIFIED, not PASS.

### 7.2 Pre-registered gates for F1–F4

| Gate | Hypothesis | Threat model (at minimum) | Positive control | Negative control | Procedure / expected evidence | PASS | FAIL | UNVERIFIED / STOP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **F1-G1** | A named design can satisfy F1-T1/T2/T3 and quiescence with an explicit enforcement class, without lower-strength substitution. | Same-UID broker-principal old child/FD; old inode/hardlink/backup; out-of-job process; root/admin; MAC/policy failures. | Broker/approved principal legitimately writes new target, writes after valid grant; before-change FD write succeeds (test sensitivity). | Old UID/new path; old FD after chown/chmod/rename/unlink; hardlink/old-inode re-entry; detached child; dir replacement; stale process; inode-number reuse/ABA. | F1 test matrix + Q1–Q6 quiescence scans + evidence; subprocess/UID/FSIDs; inode-number reuse/ABA; no production. | All three targets proven against listed attacks; enforcement class accurate; negative controls fail to bypass. | Any target/negative control bypass, missing inode proof, or only protocol/epoch/manual without Human acceptance. | No adequate negative control → UNVERIFIED; ambiguity/unknown FD/inode/quiescence proof → STOP/BLOCKED. |
| **F2-G1** | A trusted UI whose presence-gated signature binds the full canonical operation digest can make arbitrary same-UID background approval impossible. | UID spoof, UI copy/overlay, request substitution, stale/rollback display, passcode fallback, replayed boolean/signature, key ACL bypass. | Authorized UI shows full fields and gets valid signature for the exact benign request; normal approval succeeds. | Altered field; wrong UI/code; boolean only; old signature; same-UID launched spoof; fallback; timeout/revocation. | Protocol/prototype test (separate approval) with screenshots, exact field/challenge bytes, signature verify, replay ledger. | Same-UID cannot get valid approval for non-displayed request; full fields/hashes visible; expiry/nonce/revocation enforced. | Missing Human fallback rejection, any substitution/replay, signature not covering all fields, no trusted observer/UI identity. | No actual trusted hardware/UI test → UNVERIFIED; any unavailable factor or ambiguous policy → STOP/NO-GO. |
| **F3-G1** | Every boundary can be classified safely under an explicitly named failure class; unknown state never yields a write. | Process/host/guest/storage crash at every B01–B14 boundary; torn journal, lost dir entry; duplicate/unknown state. | Pre-crash durable write/readback works and positive verified transaction; non-crash control. | Crash at each boundary; missing/torn durable record; mid-link/unlink/rename; audit/head interruption; fsync return error. | Pre-registered per-boundary crash matrix, fresh disposable environment, same disk reboot, hashes/inodes. | All boundaries produce only VERIFIED, Human-authorized RECOVERY_REQUIRED, or BLOCKED; no automatic continuation; state/hash/inode proofs; no duplicate. | Any silent continue, false VERIFIED, loss of evidence, unrecognized ambiguous state. | No driver/test of class → UNVERIFIED; unknown classification → STOP. |
| **F4-G1** | An independent anchor can detect fork/replay/rollback and audit failure blocks formal writes. | Same-UID/different-UID/root; split-view; same seq different hash; old head replay; segment deletion/substitution/reorder; rotation replay; concurrent writers; writer/sequence ownership conflicts. | Normal audit chain accepted with trusted anchor; single field edit detected (test sensitivity). | All fork/replay/rollback/segment cases; anchor timeout/unavailable/corrupt; response loss/duplicate writer. | Independent observer reads log+anchor; do not trust broker's reported head; test fault injection and freshness. | Independent observer detects all specified attacks; no formal write on audit/anchor failure; idempotent retry/duplicate correct. | Any undetected fork/replay/rollback; local-only fallback on failure; root claim. | No independent observer/anchor test → UNVERIFIED; any ambiguity/offline policy undefined → STOP. |

The gates are research-result definitions, not claims of success and not implementation approvals. F1-G1 and F2-G1 are prerequisites to making any strict-B+ claim. F3-G1/F4-G1 results cannot be substituted by a design statement or self-review.

### 7.2.1 GO / CONDITIONAL GO / NO-GO mapping

These labels are **research-result decisions**, not implementation authorizations. Apply them only after the corresponding pre-registered gate results are recorded.

| Decision | Precondition (after gate results) | Permitted next step | Not permitted |
| --- | --- | --- | --- |
| **GO (research result)** | All applicable gates for F1–F4 have PASS evidence within the recorded scope, with required negative controls; no open FAIL/UNVERIFIED on a mandatory F1/F2 target. | Write a separate next-step research/architecture proposal for Human review; no implementation or Phase 2F start is implied by this label. | Do not authorize services, code, path/ACL, production, B9 landing, A1.1. |
| **CONDITIONAL GO (research only)** | No gate has a FAIL result; at least one gate is UNVERIFIED or has pre-registered bounded conditions explicitly listed. | Only a separately approved, bounded follow-up test/research scope for those specific conditions; no strict-B+ claim until they PASS. | No implementation, no production claim, no weakening of security requirement, no automatic fallback. |
| **NO-GO** | Any F1-G1 or F2-G1 FAIL; any mandatory requirement demonstrably impossible for acceptable cost/assumptions; F3/F4 core FAIL removes that claim. | Record evidence and stop the strict B+ track; return to Human. | No automatic B+ Lite/Hardened flock/password/admin fallback; no implementation. |

The gate criteria must be frozen before tests; post-hoc criteria changes require a new reviewed plan. Final research recommendation remains a Human decision.

### 7.3 G-02 — explicit NO-GO and fallback rule

- If F1 strict requirements fail: do **not** automatically move to B+ Lite or Hardened flock. Record `PHASE_2F_F1_NO_GO` and stop; any alternative security model requires a new Human decision.
- If F2 strict requirements fail: do **not** substitute passwords, administrator UID, sudo, code signature or weaker confirmation. Record `PHASE_2F_F2_NO_GO` and stop; any alternative requires a new Human decision.
- Any risk acceptance or threat-model narrowing needed to continue must be submitted to Human as a new explicit decision; it is not a result that research can self-approve. Any architecture downgrade needs a new explicit decision and must not be the default recovery path.
- If F1/F2 fail, do not imply F3/F4 research validates strict B+. If F3/F4 fail, the corresponding claim is removed or NO-GO; no weaker standard silently accepted.

## 8. Research sequencing and current authorization boundary

1. **F1 first** (foundational): if no design can satisfy the three FD/inode targets and quiescence proof without unacceptable root/MAC/manual dependence, strict B+ is not defensible. Record NO-GO; stop.
2. **F2 next/parallel**: without a trustworthy presence-gated full-digest confirmation path, strict Human intent fails; do not treat UID/admin as fallback.
3. **F3/F4 after**: durability and audit-anchor evidence; neither can establish F1/F2.
4. Before any experiment: adopt R1 (or another reviewed plan), re-review the plan independently, obtain separate Human authorization for environment and test scope.
5. No implementation, prototype, VM action, host change, B9 landing, A1.1 or R-24 acceptance is authorized by this R1 candidate.

**R1 status:** candidate not adopted. The R0 plan and its review remain the fixed historical baseline until a Human decision adopts this R1. If adopted, R1 supersedes R0 for future research planning; the changelog identifies every change.

## 9. Independent review requirements (retained and strengthened)

An independent adversarial reviewer must examine the actual pre-registered tests/results, not just the design text. At minimum it must attack: old-UID/new path; old FD/old inode; hardlink/rename/dir replacement; quiescence proof; launchd/lifecycle/epoch limits; MAC/Endpoint Security scope and existing FDs; LA/Secure Enclave claims; same-UID UI spoofing; request substitution/replay; all 14 recovery boundaries; all 7 failure classes; audit fork/split-view/replay/rotation; root/admin and same-host anchor claims; and audit-failure STOP behavior. Every answer must record environment, conditions, steps, expected, actual, evidence, and PASS/FAIL/UNVERIFIED. Developer self-review is not independent verification. The R0 red-team questions remain reference material; R1 directly incorporates the mandatory question classes in §3–§7. [R0 questions at 723d](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_REDTEAM_QUESTIONS.md)

## 10. External references and applicability

Accessed 2026-12-14; documentation applies to macOS 27.x unless noted. This document performed no new tests; Apple-doc references do not prove security properties on all hardware.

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
- [System Integrity Protection](https://support.apple.com/en-al/guide/platform-support/sup898b4a0db/web)
- [APFS directory-entry durability discussion](https://developer.apple.com/forums/thread/857061)
- [Phase 2E Test Results (evidence for old FD/epoch limitations)](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2E_TEST_RESULTS.md)
- [R0 Phase 2F Plan](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_RESEARCH_PLAN.md)
- [R0 adversarial review](https://github.com/liguanglong11/aipm-artifacts/blob/61b8867fcbf46193f998071593f074812278b96c/aipm/b9/phase2f_review/B9_G1_PHASE_2F_PLAN_ADVERSARIAL_REVIEW.md)

```text
B9 G1 PHASE 2F RESEARCH PLAN R1 CANDIDATE
CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH

R1 FINDING COVERAGE: F1-01,F1-02,F1-03,F2-01,F2-02,F2-03,F3-01,F3-02,F3-03,F4-01,F4-02,F4-03,G-01,G-02
NO NEW PROTOTYPE / NO EXPERIMENT / NO VM ACTION
B+ : EXPERIMENTAL / RESEARCH ONLY
R-24: PROPOSED / NOT ACCEPTED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
M2.1 BASELINE: UNCHANGED
```
