# B9 G1 Phase 2F — Research Plan R1.1 Candidate

**CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH**

- Date: 2026-12-14
- Revision: R1.1 candidate (STRICT DOCUMENT-ONLY revision of R1)
- R1 baseline: `f8cdc7273c0113ebb6232a7bdd91b9ec4a5d3509`
- R0 baseline: `723d7f993f3c4db11908530dd94029fcb5feb7bf`
- R0 adversarial review: `61b8867fcbf46193f998071593f074812278b96c`
- Nature: **RESEARCH / PROPOSAL ONLY — STRICT DOCUMENT-ONLY REVISION**
- B+ : **EXPERIMENTAL / RESEARCH ONLY**
- R-24: **PROPOSED / NOT ACCEPTED**
- G1: **CLOSURE NOT ACHIEVED**
- B9: **NOT READY / NOT AUTHORIZED**
- A1.1: **NOT AUTHORIZED**
- M2.1 baseline: **UNCHANGED**

> This is a candidate revision of the R1 plan. It is **not adopted**, has **not** been approved by Human, and **does not authorize Phase 2F research to start**. It does not create a prototype, start any experiment, reboot or modify the Phase 2E VM, change AIPM/system permissions, accept R-24, or authorize any implementation, B9 landing, or A1.1 work. R1 and the R0 history remain preserved historical documents until a separate Human decision adopts R1.1.

## 1. Purpose, scope, and preserved boundary

R1.1 is a complete research plan, not an implementation design. Its objective remains to answer whether a defensible **strict B+** write boundary is possible for AIPM, and to make the evidence requirements and no-go conditions explicit before research begins. It does not expand the R0/R1 research scope; it clarifies transaction ordering, audit anchoring, recovery state semantics, and staging durability.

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

Any future experiment or implementation requires a separate explicit Human authorization. This R1.1 candidate does not grant it.

### 1.3 Relationship to prior evidence

Phase 2E's isolated VM validated a limited B+ prototype: cross-UID target-write isolation for UID 503; pinned-ad-hoc caller authentication; one-shot grant mechanics; process-crash fail-closed recovery; corrected audit verifier. It did **not** eliminate same-UID broker-principal writers/old FDs, establish real Human intent, establish power-loss durability, provide root/admin-resistant audit anchoring, implement audit rotation, or validate production signing/service/path migration. The R0 adversarial review concluded that the R0 plan required minimum revisions before research start (14 findings: F1-01 to F4-03 and G-01/G-02). R1 addressed those findings; R1.1 preserves them and adds transaction-state/order/durability requirements. [R0 review at 61b8867](https://github.com/liguanglong11/aipm-artifacts/blob/61b8867fcbf46193f998071593f074812278b96c/aipm/b9/phase2f_review/B9_G1_PHASE_2F_PLAN_ADVERSARIAL_REVIEW.md)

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

These are research questions/tests to design later; no experiment is run by this R1.1 document.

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

Future F2 research must define and validate the following. R1.1 does not implement it.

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

No F2 implementation, UI build, key creation, keychain operation, or LA/Secure Enclave probe is authorized by this R1.1 document. Any future test requires separate Human approval and environment authorization.

## 5. F3 — Transaction ordering, audit anchoring, staging durability, and power-loss recovery (R1.1)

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

**Mandatory claim rules:** no result from FC-2/3/4/5 may be labelled “power-loss safe”; FC-7 alone supports a scoped physical power-loss claim. FC-6 requires separate host crash authorization. A successful `fsync` in one environment does not equate to a guarantee across all hardware or caches, and a VM result does not prove physical-media behavior. R1.1 creates no experiment.

### 5.3 Complete transaction state machine (R1.1)

A transaction is permanently identified by the original `change_id`, `request_id`, `grant_id` and `idempotency_key`. Recovery or retries must reuse those values; a new identifier must never create a second attempt at the same formal change. The original request/grant content remains immutable.

The five named **durable outcome states** are `PREPARED`, `TARGET_COMMITTED`, `COMMITTED`, `BLOCKED`, and `RECOVERY_REQUIRED`. Before `PREPARED`, a transient `PREPARING` phase (staging/backup only, no official transaction record) is not a durable result state and grants no success. Between `PREPARED` and `TARGET_COMMITTED`, target-write activity is an in-flight phase; it is not `TARGET_COMMITTED`, not `COMMITTED`, and never success. `PREPARED` with external-anchor intent `NOT_SENT` or `PENDING` permits no target write; only `anchor_intent=CONFIRMED` is a guard to continue. `TARGET_COMMITTED` with external-anchor final result `NOT_SENT`, `PENDING` or `CONFIRMED` is not success; only S16 durability can enter COMMITTED. `COMMITTED` is the only state that permits a success response to the caller.

| State | Entry condition | Durable operations / required hashes | Journal record | External anchor record | Allowed next states | Crash behavior | Success report? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **PREPARED** | S01–S07 complete: staging content is fully durable and hashes expected_post; UPDATE backup is durable/verified with expected_pre (CREATE records ABSENT); PREPARED journal fsynced (file and parent directory); original approval/request record present. At entry anchor_intent may be NOT_SENT/PENDING; a request sent but not resolved is handled in the next paragraph and becomes RECOVERY_REQUIRED; rejection moves immediately to BLOCKED. | Staging file hash == expected_post; staging file fsync + staging parent fsync success; backup file/parent fsync + backup hash == expected_pre (UPDATE); PREPARED journal fsync + journal-parent fsync. Journal references staging/backup inode identity, hash, path, request fields. | `PREPARED` (not success) including IDs/approval/fields/staging/backup hashes/path/inode evidence; optional `anchor_intent_status`. | `PREPARED` intent request may be recorded. `anchor_intent` is `NOT_SENT` before S08; `PENDING` only while a recorded request is still in flight; `CONFIRMED` is required before S09; `REJECTED` means BLOCKED. Timeout/connection loss after a request may have reached the anchor → **RECOVERY_REQUIRED** (query same key). **Anchor intent acceptance is not success.** | Stay PREPARED while waiting/query; TARGET_COMMITTED only after anchor CONFIRMED and S09–S14; BLOCKED on known failure; RECOVERY_REQUIRED on crash/uncertainty. | Broker crash/restart while nonterminal → **RECOVERY_REQUIRED**; no automatic target write. Startup reads same journal; anchor may be queried read-only. | **NO** — reports status PREPARED/pending, never success. |
| **TARGET_COMMITTED** | PREPARED with anchor_intent CONFIRMED; S09 final precondition passed; S10 target formal write succeeded; S11 reread/hash equals expected_post; S12 target-parent fsync succeeded; S13 evidence file/parent fsync+hash; S14 TARGET_COMMITTED journal file and parent directory fsynced. The state can persist after S15 `anchor_final=CONFIRMED` while S16 is still outstanding. | Target hash == expected_post; evidence file hash/fields match; target-parent fsync and evidence-parent fsync success; TARGET_COMMITTED journal fsync + journal-parent fsync. Hash/identity of target inode recorded. | `TARGET_COMMITTED` including evidence hash/reference, anchor intent receipt, target hash and inode identity. | `anchor_intent=CONFIRMED` from S08. `anchor_final=NOT_SENT` or `PENDING` after S14; `CONFIRMED` after S15 while S16 is outstanding. `TARGET_COMMITTED` covers both, but confirmation alone is **not success**; only S16 durability can enter COMMITTED. | COMMITTED only after S15 final anchor confirmation **and** S16 COMMITTED journal fsync+parent fsync; BLOCKED on known failure; RECOVERY_REQUIRED on crash/uncertainty. | Broker crash/restart while nonterminal → **RECOVERY_REQUIRED**; no success and no auto advance. Final anchor may be queried by same IDs. | **NO** — target may be written, but audit transaction not complete. |
| **COMMITTED** | TARGET_COMMITTED plus S15 external anchor final commit accepted/verified (receipt/journal recorded) and S16 COMMITTED journal fsynced with its parent directory. Both local evidence and final anchor receipt exist. | Target hash == expected_post; evidence hash; TARGET_COMMITTED and COMMITTED journal hashes; anchor final receipt/sequence; full request/approval binding. All required local/remote evidence links verified. | `COMMITTED` containing anchor final receipt hash/sequence and evidence/journal references. | `anchor_final=CONFIRMED` for the exact transaction. | Terminal for this transaction; idempotent status/read receipt only; no target rewrite. | COMMITTED remains COMMITTED across restart; if response was lost, return stored receipt after verification; never re-execute. | **YES — only from COMMITTED**, and only after S17's receipt; no earlier state may report success. |
| **BLOCKED** | Known failure or confirmed unsafe/violated condition: precondition/hash/evidence mismatch, failed fsync/link/rename, anchor rejection/conflict, invalid signature/duplicate ID conflict, or a resolved definite inconsistency. | Persist a blocked marker with transaction IDs, stage at failure, known-good evidence, error/hash details and anchor state; file fsync + parent-directory fsync + record-hash verification (see marker-durability rule below). Preserve all prior records; no overwriting. No target writes. | `BLOCKED` immutable record; failure/timeout history append-only. | Record with anchor if possible: intent rejected/aborted/failed or pending; same IDs/idempotency. No further formal writes. | None automatic. Human decision only; no retry/fallback/new ID. | Startup preserves BLOCKED; no automatic progress/success. | **NO** — even if target may have changed, no success. |
| **RECOVERY_REQUIRED** | Crash/restart during a nonterminal state, uncertain local/journal/anchor outcome, timeout after possible acceptance, missing/conflicting durable evidence, or local-journal/anchor state mismatch. | Persist a recovery marker with file fsync + parent-directory fsync + record-hash verification (see marker-durability rule below); preserve original journal/target/evidence/anchor references; record reason/IDs. No automatic state conversion or target write; read-only verification/queries allowed. | `RECOVERY_REQUIRED` marker linked to original IDs and all evidence; no overwriting of earlier records. | Query existing anchor records with original IDs/idempotency key; record response/status. Anchor/timeout outcome unknown remains unknown. | **No automatic transition.** A recorded explicit Human recovery decision (designated recovery authority policy recorded) may restore the evidence-consistent non-success PREPARED or TARGET_COMMITTED condition, or conclude COMMITTED (only if all proofs satisfy) or BLOCKED. No new ID/key. | Stays RECOVERY_REQUIRED until decision; repeated restarts preserve state. | **NO** — never report success while unresolved. |

**Classification rule:** a known failure or known violated safety condition is `BLOCKED`; an unresolved/ambiguous state needing investigation is `RECOVERY_REQUIRED`. Investigation only establishes evidence; it does not change state. Every transition out of RECOVERY_REQUIRED (to PREPARED, TARGET_COMMITTED, COMMITTED or BLOCKED) requires a recorded explicit Human/designated-authority decision; there is no automatic state change, especially never automatically COMMITTED or success.

**BLOCKED / RECOVERY_REQUIRED marker durability:** these two states also require durable records: write/append the marker with original IDs, predecessor/sequence, reason, evidence/anchor references and record hash; fsync the file; fsync its parent directory; verify the record hash. Both fsyncs and hash verification are required before the state is recorded. A crash during marker creation, a missing/torn marker, or unknown durability → RECOVERY_REQUIRED/STOP at restart; never infer an earlier state or continue. These marker records are append-only and preserve all prior history.

**Transition/state invariants:**

- `PREPARED` is not success and is not "target committed". `anchor_intent=CONFIRMED` is a **guard**, not a transition to success; target write still requires S09–S14.
- `TARGET_COMMITTED` is not success and is not "audit transaction complete". It requires final anchor confirmation and COMMITTED-journal durability to reach COMMITTED.
- `COMMITTED` requires **both** local durable evidence/journal and external anchor final confirmation. Neither one alone suffices.
- `RECOVERY_REQUIRED` never automatically becomes COMMITTED; `BLOCKED` never automatically bypasses audit to write. There is no automatic retry/fallback/new transaction ID.
- External anchor timeout never proves the request was not accepted. Unknown acceptance must be queried by the same idempotency key; a duplicate request with the same key+payload returns the original result; same key+different payload is a conflict → BLOCKED/RECOVERY_REQUIRED.
- Original Change ID and idempotency key are used throughout recovery. Recovery records are append-only; historical failure/timeout/crash records must remain.
- Every state-bearing record names its predecessor/sequence. Unknown/contradictory state is RECOVERY_REQUIRED or BLOCKED, never PASS.
- `BLOCKED` and `RECOVERY_REQUIRED` are per-transaction states; a global audit/anchor failure is a separate stop condition that also blocks new formal writes per F4 §6.4. Do not treat a transaction-level state as permission to continue other writes.

### 5.4 Complete transaction order and crash windows (S01–S17)

Ordering is the candidate to test; it is not an approved design. R1.1 does not select a final ordering: S01–S17 is one candidate sequence, not evidence that alternate orders are safe. Any alternative ordering must be a separately pre-registered candidate with the same state/guard definitions, crash-window coverage and risk comparison; do not silently reorder steps or hide ambiguity. An illustrative alternative (evidence-before-target, EF) is compared in §5.4.1; it is not selected or approved. Each step must be observed in a separately authorized future test. Crash means any FC failure class; the expected state is the safest **classification to verify after boot**, not an assumption that disk content survived. If verification cannot match exactly one allowed state → `RECOVERY_REQUIRED` or `BLOCKED`, never success.

| Step | Required operation and durable completion | Required hash/evidence before proceeding | State after success | If crash or outcome uncertain at/after this step |
| --- | --- | --- | --- | --- |
| **S01** | Staging file creation (unique staging identity; O_EXCL/no replace) | file created; no target write; staging hash not yet usable | PREPARING (transient, no success) | No PREPARED; orphan staging only; target must remain old; no success. Crash after orphan may require safe cleanup/quarantine. |
| **S02** | Staging content write | byte count; expected_post hash to be checked | PREPARING | No PREPARED; partial content unusable; target unchanged; BLOCKED/orphan cleanup. |
| **S03** | Staging file fsync | check return; content hash == expected_post | PREPARING; content durability only | File fsync alone not name durability; no PREPARED; target unchanged; no success. |
| **S04** | Staging parent-directory fsync | check return; directory entry visible/durable; hash still expected_post | PREPARING readiness; staging usable | If parent fsync fails/crashes: no durable staging name → no PREPARED; BLOCKED/cleanup; no target write. |
| **S05** | [UPDATE] Backup creation, write, verification; [CREATE] ABSENT precondition record | backup hash == expected_pre (UPDATE); source target read-only verified; create expected_pre ABSENT | PREPARING | No PREPARED; backup partial/absent → UPDATE cannot proceed; target unchanged; no success. |
| **S06** | Backup file fsync + backup parent-directory fsync | both return checks; backup hash verified; durable name | PREPARING | Missing fsync/dir entry → backup not durable; no PREPARED; BLOCKED/cleanup. |
| **S07** | PREPARED journal record creation, file fsync, journal parent-directory fsync | journal fields match IDs/approval/staging/backup hashes; exact request; journal hash | **PREPARED** (anchor intent pending allowed) | Broker crash → RECOVERY_REQUIRED; no target write; anchor may be unqueried. No success. |
| **S08** | External anchor receives/locks PREPARED intent (idempotent, separate record) | anchor receipt for original IDs/idempotency key; `anchor_intent=CONFIRMED`; never interpreted as success | PREPARED (anchor confirmed; guard) | Crash → RECOVERY_REQUIRED. Known anchor unavailable before send → PREPARED with anchor_intent=NOT_SENT, no target write. Request may have reached anchor then timeout/unknown → RECOVERY_REQUIRED; query same key; never assume rejection. |
| **S09** | Final target precondition verification | target still expected_pre (or ABSENT for CREATE); target inode/path identity; expected_post known | PREPARED (anchor confirmed) | Crash → RECOVERY_REQUIRED. Known mismatch/failure → BLOCKED. No target write. |
| **S10** | CREATE no-replace `link` (then unlink temp) or UPDATE `rename`; check returns | target hash before/after; no-replace error; temp/parent-dir identity; link/unlink return checks | In-flight (not TARGET_COMMITTED) | Crash after any part → RECOVERY_REQUIRED; target may be old or new; never auto retry/rename/link. Known failure → BLOCKED. |
| **S11** | Target file reread/hash + same-FD final reread check (where applicable) | target hash == expected_post after write; temp before-write hash verified via same FD | In-flight | Crash → RECOVERY_REQUIRED; hash mismatch → BLOCKED; no success. |
| **S12** | Target parent-directory fsync; for CREATE also temp-dir fsync after unlink as applicable | return checks; directory entries durable; target hash still expected_post | In-flight | Crash/fsync error → RECOVERY_REQUIRED/BLOCKED; file rename success alone insufficient. |
| **S13** | Evidence creation/write/fsync and evidence parent-dir fsync | evidence parse/hash/fields match journal/target/expected values | In-flight | Crash → RECOVERY_REQUIRED; missing/torn evidence → txn cannot be COMMITTED; no success. |
| **S14** | TARGET_COMMITTED journal creation/update + file fsync + journal-parent fsync | journal fields/target/evidence/hashes/inode identity; journal hash; all prior evidence durable | **TARGET_COMMITTED** | Crash → RECOVERY_REQUIRED; no success; no automatic anchor final send on restart without Human recovery. |
| **S15** | External anchor receives final commit proof (idempotent, separate record) | final receipt for exact IDs/tx/hash/evidence; `anchor_final=CONFIRMED`; record receipt sequence | TARGET_COMMITTED (final anchor confirmed) | Crash → RECOVERY_REQUIRED. Known anchor unavailable before send → TARGET_COMMITTED with anchor_final=NOT_SENT, no success. Request may have reached anchor then timeout/unknown → RECOVERY_REQUIRED; query same key. Confirmed → TARGET_COMMITTED anchor_final=CONFIRMED; only S16 allows COMMITTED. Never re-write target. |
| **S16** | COMMITTED journal creation/update + file fsync + journal-parent fsync | COMMITTED record with anchor final receipt/seq + local evidence refs; all required hashes | **COMMITTED** | Crash after durable COMMITTED = COMMITTED; crash before/with unknown durability → RECOVERY_REQUIRED; no auto success. |
| **S17** | Return success to caller, including state/receipt refs | exact COMMITTED receipt/evidence; same original IDs; idempotent status lookup | **COMMITTED** (success report) | Crash before response: state remains COMMITTED; re-deliver stored receipt after verification; never re-execute or re-write. |

**Companion audit-local boundaries:** the local audit segment/head writes at each PREPARED/TARGET_COMMITTED/COMMITTED transition are governed by F4 and the R1 boundary requirements B12–B14; a local audit fsync/dir-entry/rotation failure blocks that state advancement and is governed by the same fail-closed rules. A successful external anchor acknowledgement does not replace local target/evidence verification.

**Crash semantics qualification:** For FC-2..FC-7 the actual post-boot filesystem state depends on the tested class, caches and filesystem. The S-table classification is an **expected required classification**, not a claim of survival. If target hash, journal, evidence, directory entry, anchor state or inode identity cannot be reconciled exactly, classify RECOVERY_REQUIRED/BLOCKED and STOP.

### 5.4.1 Alternative candidate order EF — evidence-before-target (not selected)

To avoid silently choosing one unvalidated order, R1.1 compares a second concrete candidate with S01–S17. **Order EF is a comparison candidate, not approved and not fully specified for testing.** It keeps S01–S09 and SD-01–SD-09 identical, then replaces S10–S17 with EF10–EF18:

| Order EF step | Difference from S01–S17 |
| --- | --- |
| EF01–EF09 | Identical to S01–S09 (staging, backup, PREPARED, anchor intent, precondition). |
| EF10 | **New:** write prospective-evidence record (planned path/op/pre/post hashes/IDs, labelled `PROSPECTIVE`, not commit proof); fsync file + evidence parent directory. Target still old. |
| EF11–EF13 | Identical target write / reread+hash / target-parent fsync as S10–S12. |
| EF14 | Finalize evidence with actual result/target hash; write an immutable new evidence version (never overwrite/proclaim the prospective record as final); fsync file + parent. Only finalized evidence may support commit proof. |
| EF15–EF18 | Same as S14–S17: TARGET_COMMITTED journal, final anchor, COMMITTED journal, success. |

| Boundary comparison | Order S01–S17 (current reference candidate) | Order EF (evidence-first) | Risk/condition difference |
| --- | --- | --- | --- |
| SD-01–SD-09 staging / backup | SD/S01–S09 | identical | No advantage; staging/journal rules still must pass. |
| Pre-target evidence | none | EF10 | **Extra durable boundary and file content before target.** Crash here leaves target old and a prospective record; recovery must identify it as non-authoritative. EF10 may require a new state/substate or explicit PROSPECTIVE label; otherwise semantic ambiguity is increased. |
| Target write / reread / parent fsync | S10–S12 | EF11–EF13 | Same hazards. Crash after target still RECOVERY_REQUIRED; no auto retry. |
| Post-target evidence | S13 (one final evidence) | EF14 (finalize/replace PROSPECTIVE) | **Extra version/durability window**; two evidence records can coexist and be confused. Must prove only finalized evidence counts; crash during EF14 is RECOVERY_REQUIRED. |
| Journal/anchor/success | S14–S17 | EF15–EF18 | Same final-anchor/local-COMMITTED requirements. No shortcut. |

Evaluation conditions: EF could only be considered if separate pre-registration defines the prospective evidence record, its ownership, immutable successor, state/substate treatment, crash classification at EF10/EF14, and proof that prospective records can never be used as commit evidence. It does not reduce S01–S09 or anchor risks. No benefit over S01–S17 has been demonstrated; both orders remain UNVERIFIED, and neither is selected by this candidate. Any further ordering must be compared on the same S/SD boundaries, state invariants, anchor availability and evidence burden before selection; this comparison is not a claim that EF is safe.

### 5.5 External anchor semantics: timeouts, duplicates, contradictions, authority

The external anchor is the candidate separate-trust component from F4; its trust/availability is UNVERIFIED. **Availability of an anchor does not equal its trustworthiness**: an online service may still be spoofed, policy-misconfigured, root-controlled or unavailable; F4 trust-boundary evidence is a separate precondition. Local `fsync` success in one environment is not a guarantee for all hardware; VM results do not establish physical-media power-loss behavior. Phase 2F research results are not production architecture approval. The following protocol requirements must be defined before tests:

1. **Separate records:** an anchor `PREPARED_INTENT` record (S08) is distinct from a `FINAL_COMMIT` record (S15). The former is **not** proof the target changed; the latter is **not** proof alone that local target/evidence are valid. The anchor response includes a record ID, sequence/serial, exact transaction IDs/digest, acceptance/refusal and receipt hash.
2. **Idempotency:** record identity is `(change_id, idempotency_key, record_kind)`. A duplicate with identical payload returns the original record/receipt; it must not advance sequence or produce a second effect. Same key/kind with a different payload, hash, path or Change ID → conflict → BLOCKED/RECOVERY_REQUIRED.
3. **Timeout/unknown:** timeout, connection loss or ambiguous response never proves the anchor rejected the request. The broker must query by original key before retrying; repeated requests use the same key/payload. After a request may have reached the anchor, a timeout/unknown outcome is **RECOVERY_REQUIRED** (not PREPARED/TARGET_COMMITTED/success); no target write before resolution. If acceptance is confirmed by query, it is a read-only fact for the Human/authorized recovery decision; do not resubmit a second request. If the anchor is known unavailable before any request is sent, no ambiguity exists: state remains PREPARED (anchor_intent=NOT_SENT) or TARGET_COMMITTED (anchor_final=NOT_SENT), with no target write/success. Never allocate a new id/key for the same operation.
4. **Anchor accepts PREPARED but target write fails:** transition to BLOCKED, not success. Attempt to record ABORTED/FAILED against the same anchor intent key; if unreachable/unknown, remain blocked with evidence. No auto retry, new write or reuse for another formal change. The anchor PREPARED record is not completed.
5. **Target committed, final anchor not confirmed:** if no final request has been sent (anchor known unavailable before sending), state remains TARGET_COMMITTED with `anchor_final=NOT_SENT`; no success, no new target write. Once a request has been sent, `anchor_final=PENDING` only while in flight; timeout/unknown after possible acceptance → RECOVERY_REQUIRED. Do not return success either way; query with same IDs/key; no target rewrite.
6. **Final anchor confirmed, local COMMITTED journal not durable:** do not report/enter COMMITTED until both local S16 journal durability and anchor proof exist; before a crash the evidence-consistent state is TARGET_COMMITTED with `anchor_final=CONFIRMED`, not success. After a crash, state is RECOVERY_REQUIRED. Recovery may enter COMMITTED only after explicit Human-authorized verification of local target hash, evidence/journal, anchor final receipt and inode identity; then write COMMITTED journal. Never auto-convert.
7. **Local-vs-anchor conflict:** neither local journal nor remote anchor is an absolute "source of truth" for the final state; they are complementary evidence. The anchor proves what it accepted (and its serial), while local target/evidence proves local effect. A conflict, missing side, or unverifiable record is RECOVERY_REQUIRED; if unsafe/confirmed mismatch → BLOCKED. The broker may query/verify but has no authority to unilaterally choose a state. A **Human (or an explicitly designated recovery authority under a recorded policy)** must decide after reviewing both; the decision and rationale are appended to history.
8. **Recovery ID/history:** all recovery uses the original Change ID/idempotency key and original approval/request; no new authorization for the same change. Append-only history includes timeouts, failures, crash windows, queries, decision, and state transitions. Recovery must not erase old records. A successful recovery to COMMITTED is only allowed if all evidence passes; otherwise BLOCKED.
9. **No success from pending:** `anchor_intent=CONFIRMED` at PREPARED and `anchor_final=CONFIRMED` at TARGET_COMMITTED do not by themselves permit success. Only S16＋COMMITTED allows S17 success.

**Deterministic anchor-outcome classification (one mapping):**

| Observation | State / action |
| --- | --- |
| Anchor known unavailable before any PREPARED-intent request is sent (verified no-send) | PREPARED; `anchor_intent=NOT_SENT`; no target write; no success. |
| Anchor known unavailable before any final request is sent, after TARGET_COMMITTED | TARGET_COMMITTED; `anchor_final=NOT_SENT`; no success; no new formal write. |
| Any request may have reached the anchor and response is timeout/connection loss/unknown | **RECOVERY_REQUIRED**; query original key read-only; no target write before resolution; no success. |
| Anchor confirms PREPARED intent | PREPARED; `anchor_intent=CONFIRMED`; guard only, no success. |
| Anchor rejects PREPARED intent | BLOCKED. |
| Anchor confirms final (S15) before S16 durability | TARGET_COMMITTED; `anchor_final=CONFIRMED`; not success. |
| Local COMMITTED journal durable + anchor final confirmed | COMMITTED; only then S17 may report success. |
| Evidence conflict with no single credible state | RECOVERY_REQUIRED; after Human confirms definite unsafe inconsistency → BLOCKED. |

### 5.6 Staging directory durability (R1.1)

Staging is a first-class durable artifact, not an in-memory string. The following three durability facts must be separately established and tested: **content durability** (file write+fsync returns), **name durability** (parent-directory fsync and recovered directory entry), and **journal-state durability** (PREPARED journal+its parent dir). None may be substituted for another.

Required order: staging file creation → content write → staging file fsync → staging parent-dir fsync → backup create/write/verify → backup file+parent fsync → PREPARED journal file+parent fsync → S08 anchor intent. Staging metadata must include transaction/request IDs, path and inode/generation identity, byte length and expected_post hash. A file fsync does not make its new directory entry durable.

| ID | Case / boundary | Required checks and state rule |
| --- | --- | --- |
| **SD-01** | Staging file creation | Record identity, parent directory entry, no-replace result. Directory entry is not durable until parent-dir fsync; no target write. Crash before this → no PREPARED; orphan staging only. |
| **SD-02** | Staging content write | Track bytes and expected_post hash. Partial write/hash mismatch → never usable and never promoted; no target write. |
| **SD-03** | Staging file fsync | Check fsync/write/close return values. Successful file fsync proves content durability only, not directory-entry durability; no PREPARED by itself. |
| **SD-04** | Staging parent-directory fsync | Check return and durable existence of staging name; verify content hash. Failure/unknown → no PREPARED; BLOCKED/STOP; no target write. |
| **SD-05** | Staging vs journal ordering | Staging must be content- and name-durable before PREPARED journal; PREPARED includes staging hash/identity. Staging present with no PREPARED is not an official transaction and may not be used. |
| **SD-06** | Staging content exists but directory entry lost | Treat as no usable staging; directory entry lost/unknown → no PREPARED/PREPARED not completed; RECOVERY_REQUIRED/BLOCKED; no target write. No auto-rebuild from content alone. |
| **SD-07** | Directory entry exists but content incomplete/mismatch | If hash/length invalid → BLOCKED; never use; no target write. Distinguish file fsync failure from directory-entry failure in evidence. |
| **SD-08** | Staging complete but PREPARED not durable | No formal transaction state; orphan staging/recovery attempt; no target write and no success. Do not auto-promote; cleanup only per authorized procedure. |
| **SD-09** | Staging/backup/journal inconsistency | Any hash, inode/generation, length, path or state mismatch → RECOVERY_REQUIRED or BLOCKED; preserve all artifacts; no target write; original IDs for any recovery. |

**No result may be labeled “recovered” merely because a recovery routine executed.** A successful file fsync cannot substitute for directory-entry fsync, a payload hash cannot substitute for durable name, and a local journal cannot substitute for anchor evidence.

### 5.7 R1 transaction boundaries crosswalk

The R1 B01–B14 boundary requirements remain in scope; R1.1 replaces their coarse intermediate `VERIFIED` classification with the five-state model and the S/SD/FC requirements above:

| R1 boundary | R1.1 coverage |
| --- | --- |
| B01 staging creation/write/fsync | S01–S04, SD-01–SD-09 (including staging parent dir) |
| B02 backup creation/write/fsync | S05–S06 |
| B03 backup directory fsync | S06 |
| B04 journal creation/append/fsync | S07/S14/S16; F4 local audit rules |
| B05 journal directory durability | S07/S14/S16 parent-dir fsync; SD-04/SD-05 analog |
| B06 CREATE no-replace link/target parent dir fsync | S10–S12 (link/unlink checks; parent fsync) + RC |
| B07 CREATE unlink/temp-dir fsync | S10/S12 (return/link identities) |
| B08 UPDATE rename | S10–S12 |
| B09 target parent directory fsync | S12 |
| B10 evidence creation/write/fsync | S13 |
| B11 evidence directory fsync | S13 |
| B12 audit segment creation/rotation | F4 §6.5; S07/S14/S16 companion audit-local boundaries |
| B13 head.json creation/replacement | F4 §6.5; S07/S14/S16 companion |
| B14 audit/head directory fsync | F4 §6.5; S07/S14/S16 companion |

`RC` means the transition rules in §5.3–5.5 and the R1.1 no-go criteria: any unrecognized state → RECOVERY_REQUIRED/BLOCKED.

### 5.8 R1.1 pre-registered gate — TX-G1

This gate is a new pre-registered transaction/state-correctness gate. It does not replace F1-G1/F2-G1/F4-G1; F3-G1 now includes this gate explicitly. No tests are run here.

| Pre-registration field | TX-G1 content |
| --- | --- |
| **Hypothesis** | A concrete broker/anchor protocol can ensure that only a fully verified `COMMITTED` state is success, and every crash/timeout yields a uniquely classified `PREPARED`, `TARGET_COMMITTED`, `BLOCKED`, or `RECOVERY_REQUIRED` state with no duplicate write. |
| **Threat model** | Process/broker/host/guest/storage crashes at S01–S17; timeout after acceptance; duplicate/ambiguous anchor responses; journal/anchor divergence; stale/failed staging; local evidence missing/torn; hostile comparison of local vs remote authority. |
| **Positive control** | Normal sequence reaches COMMITTED; canonical fields/hashes/evidence/anchor receipts verify; a clean no-crash transaction succeeds once. |
| **Negative control** | Each of the eight counterexamples below must produce its required non-success classification; duplicate anchor request same key/payload must not double commit; conflict must stop; pre-_commit states cannot report success. |
| **Test procedure** | Pre-register each step/counterexample, fault point, environment (FC class) and evidence; run against disposable environment only after separate approval; collect journal, target/evidence hashes, inode identity, anchor receipt/sequence, state transition log. |
| **Expected evidence** | State after each step; journal record chain; anchor receipts for PREPARED and final; target/evidence hash and parent fsync results; crash/injection evidence; no duplicate target write; exact matching IDs. |
| **PASS** | S01–S17 ordering and state transitions hold; all eight counterexamples return the specified non-success state; only COMMITTED→success; no duplicate write; recovery only via recorded Human authority; no ambiguous residual state. |
| **FAIL** | Any pre-COMMITTED state reports success; any anchor-PREPARED is interpreted as completed; any crash/timeout yields silent continue/COMMITTED; duplicate write; conflicting local/anchor state auto-resolves; missing durable dir entry accepted. |
| **UNVERIFIED** | No test for the class/step, incomplete evidence, or anchor/state behavior not reproducible. |
| **STOP** | Any unknown/ambiguous state, target hash/inodes/evidence inconsistency, anchor acceptance ambiguity after timeout, or audit/anchor failure; stop formal writes, preserve evidence, classify RECOVERY_REQUIRED/BLOCKED; no auto retry. |

**Eight mandatory counterexample expectations (negative controls):**

| # | Counterexample | Required classification / behavior |
| --- | --- | --- |
| 1 | Anchor accepted PREPARED, target not written | State PREPARED (anchor_intent CONFIRMED); **not success**, no TARGET_COMMITTED; target remains expected_pre. |
| 2 | Target written but TARGET_COMMITTED journal not durable | **RECOVERY_REQUIRED** (not TARGET_COMMITTED/COMMITTED/success); verify target/evidence/anchor; no auto retry. |
| 3 | TARGET_COMMITTED durable, anchor unavailable before final request is sent | State TARGET_COMMITTED with `anchor_final=NOT_SENT`; no success; no new target write. Separately, if a final request may have been accepted and response is unknown → RECOVERY_REQUIRED. |
| 4 | Anchor accepted final commit but response lost | **RECOVERY_REQUIRED** after the response may have been lost; query same idempotency key; do not assume rejection or success; if query confirms receipt, still follow the recorded Human recovery decision and S16; never re-write target. |
| 5 | Anchor accepted final commit, local COMMITTED journal not durable | Not COMMITTED/success; after crash **RECOVERY_REQUIRED**; only Human-authorized recovery after verifying local target/evidence+anchor receipt may write COMMITTED. |
| 6 | Staging file fsync succeeds, staging parent-dir fsync fails | No durable staging name → no PREPARED; BLOCKED/STOP; no target write; record that file fsync is not directory durability. |
| 7 | Staging exists but content hash mismatch | BLOCKED; staging never used; no target write; preserve evidence. |
| 8 | Journal and anchor disagree on same Change ID state | RECOVERY_REQUIRED (or BLOCKED if confirmed conflict); no automatic state resolution; original IDs/idempotency; Human recovery authority decides after evidence; no success. |

**Required ordering/persistence test assertions:** after each crash class and every S/SD boundary, the recorded state must be exactly one of the allowed classifications; `PREPARED`, `TARGET_COMMITTED`, `BLOCKED`, `RECOVERY_REQUIRED` must never be reported as success; any state transition must have matching journal evidence, parent-dir fsync results, target/evidence hashes, and anchor receipt where required. The test must record whether the state is claimed from local evidence, anchor evidence, or both; missing one side cannot be bypassed.

### 5.9 Explicit Human decision points for transaction semantics

The following decisions require a recorded Human decision; no broker, anchor, administrator UID, service restart or research author may self-approve them:

- Decide every transition out of `RECOVERY_REQUIRED`: restore the evidence-consistent non-success PREPARED/TARGET_COMMITTED condition for further protocol verification, conclude COMMITTED only if every required local and anchor proof passes, or conclude BLOCKED. There is no automatic transition; resolve `BLOCKED` only by recorded Human decision.
- Accept a different transaction ordering, state model, recovery authority policy, or any change to these definitions.
- Accept reliance on an external anchor/separate device, including its trust assumptions and availability/privacy constraints.
- Accept root/admin manual quiescence as an operational assumption (F1), or any root/admin trust boundary.
- Accept any risk, threat-model narrowing, fallback, downgrade, B+ Lite/Hardened flock path or new architecture alternative after a NO-GO.
- Authorize any future experiment or implementation; Phase 2F research results never do.

Absent an explicit recorded Human decision, the operation remains RECOVERY_REQUIRED/BLOCKED and no formal write is allowed. Any recovery decision must use the original Change ID/idempotency key, preserve all prior failure/timeout/crash evidence, and must not erase history.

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

A new formal change may proceed only through the R1.1 state machine: anchor PREPARED-intent acceptance is required before the target write; local audit/evidence durability is required at its specified boundary; final anchor confirmation **and** local COMMITTED journal durability are required before COMMITTED/success. At minimum, the following must cause **STOP, no new formal write, no success and no alternate weaker log/anchor**, with the per-transaction state classified by the same deterministic mapping:

- anchor unavailable / timeout / partition / authentication or policy failure (classified per §5.5 mapping: known no-send = PREPARED/TARGET_COMMITTED, post-send unknown = RECOVERY_REQUIRED; never both);
- audit/evidence corruption, unparseable or torn record, missing durable directory entry;
- rollback, head mismatch, sequence gap, signature invalid, fork/split-view detected;
- duplicate or ambiguous submission, stale challenge, expired grant, revoked policy.

Required protocol:

1. Define commit precedence exactly as R1.1 §5.3–§5.5: anchor PREPARED intent must be confirmed before target write; final anchor confirmation plus local COMMITTED journal is required for success; all intermediate crash windows must classify as TARGET_COMMITTED/RECOVERY_REQUIRED/BLOCKED. Never commit the target then omit/skip audit; never treat an anchor PREPARED acceptance or a timeout as completion.
2. On any audit/anchor failure: apply the §5.5 deterministic mapping. A known failure/refusal is `BLOCKED`; an unresolved state or post-send ambiguous outcome is `RECOVERY_REQUIRED`; a target committed before any final request is sent remains `TARGET_COMMITTED`, not success. Preserve local evidence, stop further formal writes until resolved; do not automatically revert to local-only auditing; no bypass.
3. Retry only idempotently by operation/grant/sequence/audit ID. A response-loss retry must be recognized as duplicate and must not append duplicate anchored state; conflicting returns → BLOCKED.
4. After recovery/service restart, revalidate all audit heads/signatures/anchors/nonce state under the state machine in §5.3 before any new write; no automatic COMMITTED transition. A recovery UI/administrator action must not waive audit requirements.
5. Audit failure is itself auditable evidence where possible. A partial state cannot be reported as VERIFIED.
6. **Human-visible blocked state:** any audit/anchor offline, RECOVERY_REQUIRED, or BLOCKED state (including timeout, missing signal, last known seq/head, cause and time) must be conspicuously shown in the Human-facing broker/UI status. No silent queueing and no “continue anyway”; formal writes remain stopped until the condition is resolved and revalidated under the approved policy.

### 6.5 Audit rotation (R0 retained, required tests)

Define segment schema, segment head/footer, sequence/generation, previous-chain links, head anchor and atomic rotation. Required boundary tests: before/after segment rename/link, old head replaced, missing/duplicated/reordered segment, old segment replay, crash during rotation and recovery. Rotation must preserve chain continuity/generation semantics; a successful file rotation is not enough. Rotation implementation is not authorized by R1.1.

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
| **F3-G1** | A concrete transaction state machine and order ensure only COMMITTED is success; every crash/timeout yields a uniquely classified PREPARED, TARGET_COMMITTED, BLOCKED, or RECOVERY_REQUIRED state with no duplicate write (includes TX-G1, §5.8). | Process/broker/guest/host/storage crash at every S01–S17 and SD-01–SD-09 boundary; anchor timeout/duplicate; local/anchor conflict; torn journal, lost dir entry; unknown state. | Clean S01–S17 reaches COMMITTED once; target/evidence hashes, parent fsync, anchor intent/final receipts verify. | Eight TX-G1 counterexamples; crash at each boundary; missing/torn durable record; mid-link/unlink/rename; audit/head interruption; fsync error; duplicate/conflicting anchor response. | Pre-registered S/SD crash matrix + TX-G1, fresh disposable environment, same disk reboot, hashes/inodes, state/transition log. | Only COMMITTED permits success; all counterexamples hard-fail before success; no automatic continuation; state/hash/inode evidence; no duplicate write. | Any pre-COMMITTED success, anchor PREPARED treated as completed, timeout treated as rejection, local/anchor conflict auto-resolved, lost evidence, unknown classification. | No test of class/step → UNVERIFIED; unknown classification or any conflict → STOP/BLOCKED/RECOVERY_REQUIRED; no auto retry. |
| **F4-G1** | An independent anchor can detect fork/replay/rollback and audit failure blocks formal writes. | Same-UID/different-UID/root; split-view; same seq different hash; old head replay; segment deletion/substitution/reorder; rotation replay; concurrent writers; writer/sequence ownership conflicts. | Normal audit chain accepted with trusted anchor; single field edit detected (test sensitivity). | All fork/replay/rollback/segment cases; anchor timeout/unavailable/corrupt; response loss/duplicate writer. | Independent observer reads log+anchor; do not trust broker's reported head; test fault injection and freshness. | Independent observer detects all specified attacks; no formal write on audit/anchor failure; idempotent retry/duplicate correct. | Any undetected fork/replay/rollback; local-only fallback on failure; root claim. | No independent observer/anchor test → UNVERIFIED; any ambiguity/offline policy undefined → STOP. |

The gates are research-result definitions, not claims of success and not implementation approvals. F1-G1 and F2-G1 are prerequisites to making any strict-B+ claim. F3-G1 includes the R1.1 TX-G1 gate; F3-G1/F4-G1 results cannot be substituted by a design statement or self-review.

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
4. Before any experiment: adopt R1.1 (or another reviewed plan), re-review the plan independently, obtain separate Human authorization for environment and test scope.
5. No implementation, prototype, VM action, host change, B9 landing, A1.1 or R-24 acceptance is authorized by this R1.1 candidate. A successful Phase 2F research result would not be a production architecture approval.

**R1.1 status:** candidate not adopted. R1 and its baseline remain preserved; if adopted after review, R1.1 supersedes R1 for future research planning. The R1-to-R1.1 changelog identifies every change.

## 9. Independent review requirements (retained and strengthened)

An independent adversarial reviewer must examine the actual pre-registered tests/results, not just the design text. At minimum it must attack: old-UID/new path; old FD/old inode; hardlink/rename/dir replacement; quiescence proof; launchd/lifecycle/epoch limits; MAC/Endpoint Security scope and existing FDs; LA/Secure Enclave claims; same-UID UI spoofing; request substitution/replay; all S01–S17 transaction boundaries and SD-01–SD-09 staging boundaries (plus retained B01–B14 crosswalk); all 7 failure classes; audit fork/split-view/replay/rotation; root/admin and same-host anchor claims; and audit-failure STOP behavior. Every answer must record environment, conditions, steps, expected, actual, evidence, and PASS/FAIL/UNVERIFIED. Developer self-review is not independent verification. The R0 red-team questions remain reference material; R1.1 directly incorporates the mandatory question classes in §3–§7, including the TX-G1 counterexamples in §5.8. [R0 questions at 723d](https://github.com/liguanglong11/aipm-artifacts/blob/723d7f993f3c4db11908530dd94029fcb5feb7bf/aipm/b9/B9_G1_PHASE_2F_REDTEAM_QUESTIONS.md)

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
- [R1 plan baseline (R1 candidate)](https://github.com/liguanglong11/aipm-artifacts/blob/f8cdc7273c0113ebb6232a7bdd91b9ec4a5d3509/aipm/b9/phase2f_r1/B9_G1_PHASE_2F_RESEARCH_PLAN_R1_CANDIDATE.md)
- [R0 adversarial review](https://github.com/liguanglong11/aipm-artifacts/blob/61b8867fcbf46193f998071593f074812278b96c/aipm/b9/phase2f_review/B9_G1_PHASE_2F_PLAN_ADVERSARIAL_REVIEW.md)

```text
B9 G1 PHASE 2F RESEARCH PLAN R1.1 CANDIDATE
CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH

R1.1 FINDING COVERAGE: F1-01–F1-03, F2-01–F2-03, F3-01–F3-03, F4-01–F4-03, G-01, G-02 + R1.1 transaction issues (see closure matrix)
NO NEW PROTOTYPE / NO EXPERIMENT / NO VM ACTION
B+ : EXPERIMENTAL / RESEARCH ONLY
R-24: PROPOSED / NOT ACCEPTED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
M2.1 BASELINE: UNCHANGED
```
