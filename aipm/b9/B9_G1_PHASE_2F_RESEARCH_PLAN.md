# B9 G1 Phase 2F — Research Plan

- Date: 2026-12-14
- Nature: **RESEARCH / PROPOSAL ONLY**
- Phase 2E status carried forward: **BPLUS_ISOLATED_PROTOTYPE_VALIDATION_COMPLETE_WITH_LIMITATIONS**
- Phase 2F plan status: **RESEARCH_PLAN_READY — NO IMPLEMENTATION**
- B+ : **EXPERIMENTAL / RESEARCH ONLY**
- G1: **CLOSURE NOT ACHIEVED**
- B9: **NOT READY / NOT AUTHORIZED**
- A1.1: **NOT AUTHORIZED**
- R-24: **PROPOSED / NOT ACCEPTED**
- M2.1 baseline: **UNCHANGED**

> Phase 2F is a research/design phase only. It does **not** create a new prototype, boot/modify the Phase 2E VM, modify real system permissions/accounts, install services, accept R-24, authorize B9 landing, or authorize A1.1. All future implementation/probe work requires separate Human approval.

## 1. Starting position and scope

Phase 2E demonstrated, in a disposable VM, cross-UID target-write isolation (ordinary UID 503 blocked; broker UID 502 writes), pinned-ad-hoc caller authentication, one-shot grant mechanics, process-crash fail-closed recovery, and a corrected audit verifier. It did **not** establish:

1. elimination of same-UID **broker-principal** processes (old broker children/old FD remained writable; no broker/OS-enforced fence);
2. real **Human intent** (UID-501 admin simulation authorized arbitrary content with no presence factor);
3. actual **power-loss durability** (only process exit was tested; fsync return values were not validated in the prototype);
4. **root/admin-resistant audit anchoring** or audit rotation (rotation not implemented; trusted head mutable);
5. production signing, production service/path migration, or full B9 protocol integration.

Phase 2F research questions are F1–F4 below. Its success criterion is a defensible **architecture/evidence decision**, not a new prototype or a production feature.

## 2. F1 — Same-UID broker fencing

### 2.1 Core finding to keep fixed

The Phase 2E boundary is **UID-based file permission**. If the store and targets are owned by b9broker UID 502, then *any* process running as UID 502—including an old broker child, a forked worker, or a stale writable FD process—can write the target without using the broker. An epoch/sequence token is checked by cooperative broker code; it is not enforced by the kernel. `launchctl kickstart -k` restarts the managed job, but it did not kill an unrelated b9broker-UID child in Phase 2E. [VERIFIED: 2E; INFERRED: architecture consequence]

### 2.2 Candidate architecture families

| Family | How enforcement could work | Enforcement class | Same-UID broker child/old FD | Root/admin | Preliminary assessment |
| --- | --- | --- | --- | --- | --- |
| **F1-A Dedicated principal + no other processes; service lifecycle** | Target/store owned by dedicated non-login principal; only broker launched as that principal; use launchd job lifecycle; explicit admin quiescence gate before generation change | OS permission for other UIDs + service lifecycle; quiescence is manual if not automated | Still same UID: launchd kills managed job/PG process group when configured, but process groups can change; out-of-job/root-launched children survive. Phase 2E showed stale child; **not fully solved** | Root outside guarantee | Best minimal candidate for further study, but cannot be called brute-force-free without proving UID-wide cleanup. |
| **F1-B Per-generation dedicated principal** | New UID owns target after each broker generation; old UID loses directory access; old FD refers to replaced inode | OS permission (with root reowning) + lifecycle | Old-generation UID or FD cannot access new path after reown, but new-generation children same issue; old content/availability effects remain | Root/admin | Theoretically addresses stale generation, but requires root reowning/dir-fd work and many UIDs; no evidence it is practical. |
| **F1-C OS MAC / Endpoint Security authorization** | A privileged security daemon controls file-op authorization and allows only designated broker | OS-enforced MAC if successfully deployed | Could deny even same-UID/other processes (subject to policy correctness) | Root/security-daemon compromise; entitlement/MDM | High-complexity system extension/Apple entitlement; not a small-team product path without evidence; policy errors can break host. |
| **F1-D Broker-exclusive FD/capability** | Broker opens target dir/file once; pass/retain only FD; maybe use a sealed object | Not a write lock by itself | Same-UID processes can still open the path if directory permissions allow; advisory `flock`/FD ownership does not deny them | Root | Not sufficient as the sole mechanism. Could be an implementation detail with a different owner. |
| **F1-E Authenticated content store** | Consumers verify broker-signed content; direct writes cannot produce valid accepted data | Integrity not write-exclusion | Same-UID can overwrite/truncate the bytes (availability) but not forge accepted content if verification is outside attacker control | Root | May change the requirement from "only broker can write" to "only broker can authorize content". This is a different security property; not B+ write isolation as currently defined. |
| **F1-F Trusted separate device/VM** | Target/authority on a separate security boundary or service | Different principal/system boundary | Depends on isolation of the other system; may be strong but not local-first | External | Potential fallback; needs product decision. |

### 2.3 Mechanism classifications (must not be conflated)

- **OS permission**: owner/mode/ACL, different principal, mandatory policy (e.g. Endpoint Security). For ordinary UID processes, UID separation is the active boundary in Phase 2E. `launchd`, code signing, ad-hoc entitlements, application sandbox logic, and advisory locks do **not** turn a same-UID write into a denial.
- **Service lifecycle**: launchd `KeepAlive`, job bootstrap/bootout, job termination, process-group cleanup. Apple's `AbandonProcessGroup` description says launchd kills remaining same-process-group members when a job dies (setting it true disables that behavior); a child can change its process group, and processes launched outside the job are not covered. Lifecycle management is not a UID-wide security invariant.
- **Program protocol**: epochs, durable sequence, broker grant validation, request nonces, `flock`, quiescence checks in broker. These apply only to cooperating/current broker code and cannot stop an old process with write permission.
- **Human operation**: root/admin runs a gate, kills leftover processes, verifies lsof. It can work when correct, but is procedural, prone to omission and not a security guarantee.

### 2.4 F1 research deliverables and gates

Research should answer, with evidence:

1. Can a **different principal** own all store/audit/target paths while preserving acceptable product/installer/path/migration constraints? (Reuse Phase 2D path analysis; no path changes authorized.)
2. Can the design guarantee **no other process can run as the broker UID**, including old children, fork workers, helper tools, and processes launched by admin? If not, what exact trusted authority (root/admin quiescence, service lifecycle, MAC) is required?
3. Does `launchd` process-group cleanup (`AbandonProcessGroup` default/documentation), `bootout`, `kickstart`, `ExitTimeOut`, or `launchctl kill` provide any *UID-wide* guarantee? Test process group escapes and out-of-job children; likely no, but must document.
4. Can a **per-generation principal** or a MAC policy enforce stale-writer exclusion without unacceptable root/ops costs? What failure modes (FD to old inode, path chown, data availability) exist?
5. If only **procedural quiescence** is feasible, is that acceptable to Human? If not, is this a **NO-GO for strict B+**? Cannot label procedural cleanup as OS-enforced fencing.
6. Is an **authenticated-content** model (F1-E) permissible as a different requirement, or is "mandatory write broker/no direct writes" non-negotiable? This requires Human policy decision, not a workaround.

Suggested research evidence: an architecture decision memo comparing families; documented launchd/MAC/SE behavior; isolated tests only after separate approval; explicit result labels `OS-ENFORCED`, `LIFECYCLE-MANAGED`, `PROTOCOL-ONLY`, `MANUAL`. **Do not build a new prototype in Phase 2F.**

## 3. F2 — Human intent

### 3.1 Requirement

Human intent must be bound to the **specific immutable operation** (Change ID, target path, operation, expected pre/post hashes, request ID/nonce/expiry) with a verifiable record that cannot be produced by an arbitrary background/admin process merely because it has a UID or code signature. Admin UID is not Human intent. Code signature proves code identity; neither proves an informed Human approved this digest.

### 3.2 Options and limitations

| Option | What it provides | Can it clearly display required fields? | Limits to research |
| --- | --- | --- | --- |
| **LocalAuthentication / Touch ID only** | Human presence evaluation via `LAContext.evaluatePolicy`; policies are biometric or device-owner authentication | **No structured display.** The API takes a policy and an app-provided `localizedReason`; Apple documents the string as a short clear app-provided authentication reason. It does not take Change ID/path/hash fields or a structured digest. A boolean result is not a signed grant. | Same-UID process can invoke its own prompt; text is caller-controlled; replay must still be prevented; Touch ID may be unavailable; passcode fallback may be allowed; no durable operation binding by itself. |
| **LocalAuthentication + Secure Enclave key** | `SecAccessControl` with key-use constraints (e.g. biometric/user-presence flags + private-key usage) gates a non-exportable key; after presence, key can sign data | Prompt content still only app-provided reason; signing a digest is possible if the app calls the key correctly | Need prove key ACL requires presence on every signature; key accessibility/group isolation; absence of Touch ID; prevents UI spoofing only if signed app/UI is trusted; policy flags must be verified on target hardware. |
| **System authorization dialog (Authorization Services / admin auth)** | Authenticates administrator privileges for a privileged operation | Designed as an admin authorization dialog, not a structured operation digest display | Historically `AuthorizationExecuteWithPrivileges` is deprecated; authorization is a right/privilege decision; cannot assume it binds code/operation bytes; not a Human-intent proof. |
| **Independent confirmation UI + Secure Enclave-signed operation digest** (candidate) | Signed, hardened confirmation app renders broker-authenticated canonical fields and full hashes; Human confirms; a presence-gated key signs canonical digest; broker verifies signature + all fields and consumes nonce | **Yes in principle for a custom UI**: it can render full Change ID, path, operation, expected_pre_hash, expected_post_hash, expiry/nonce. The built-in LA prompt alone cannot show these structured fields. | Must establish UI authenticity/anti-spoofing; full 64-hex visibility/usability; same-UID process may launch same UI with a different legitimate request; no local UI can prove a user read/understood a hash; high product/UX and signing/key-management cost. |
| **Out-of-band Human-held device/QR confirmation** | Human approves digest on a separate trusted device/account; broker verifies signature/counter | Could show full fields on the other device | Requires a trusted external device/service; conflicts with simple local-first/small-team deployment; still needs digest binding and replay protection. |

### 3.3 Specific Human-display question

**Can the Human confirmation clearly show Change ID, target path, operation type, expected_pre_hash and expected_post_hash?**

- **Built-in LocalAuthentication prompt: NO (by API).** It accepts only a policy and an app-provided localized reason; it does not accept structured fields. Putting a long digest into the reason is not a structured, reliable field display and is not signed by the prompt. [DOCUMENTED; see Apple LocalAuthentication docs]
- **A custom signed confirmation UI: possible in principle, not validated.** It can display the full fields and the full expected hashes. However, display clarity is not the same as Human comprehension or intent; a red-team must test truncation, overlay/spoofing, hidden scroll, focus stealing, stale/updated data, and user-confusion attacks. It must show values from the broker-signed canonical request, not caller-supplied free text.
- **Secure Enclave alone: not a substitute for display.** A signature over the digest must be generated only after user presence; the digest must be shown/approved by a trusted UI. The API-level behavior of `SecAccessControl` flags and hardware availability must be tested before claiming this. [DOCUMENTED APIs; designed capability; UNVERIFIED]

### 3.4 F2 research plan

1. Review exact LocalAuthentication and SecAccessControl semantics on the target macOS 27.x and Apple silicon: `LAPolicy` options, `localizedReason` UI, passcode fallback, policy availability, Secure Enclave + biometric/user-presence key usage, `SecKeyCreateSignature`/`kSecAccessControl` flags, key access groups and code requirements. [Apple docs: LAContext/evaluatePolicy, SecAccessControlCreateFlags, Protecting keys with the Secure Enclave]
2. Design a separate **signed confirmation UI** and canonical operation envelope; determine whether it can show all fields without truncation and whether it can be replaced/overlaid/modified by a same-UID process. Do not implement in 2F.
3. Determine whether the signature binds **all** canonical fields (not just "yes"), and whether nonce/expiry/replay/revocation are included. Compare to Phase 2E one-shot state machine.
4. Evaluate whether a pre-generated static admin credential/UID/background process can satisfy any of this (must be NO).
5. If no trustworthy presence-gated digest signature + display can be achieved, record **F2 NO-GO for strict B+** rather than substituting UID/code signature.

A future F2 prototype/test must include UI screenshots/full field display checks, same-UID spoofing attempts, key replay/withdraw tests, absent-biometric fallback, and human-factors review. Those are **future work, not performed in 2F**.

## 4. F3 — Power-loss durability

### 4.1 Current evidence gap

Phase 2E tested abrupt process exit and fail-closed recovery; it did not test loss of host power or kernel crash. Its source ignores some `fsync` return values and only calls the current filesystem APIs; it cannot claim durable storage based on process-crash tests. [VERIFIED source review; UNVERIFIED durability] The VM disk attachment in 2E used the default synchronization mode; F3 must explicitly record and choose a synchronization configuration (Apple documents `VZDiskImageSynchronizationMode.full` as synchronizing to the permanent storage holding the disk image and ensuring data leaves the disk's internal cache; `.fsync` is best-effort). [DOCUMENTED]

### 4.2 Test design to research (future; requires separate approval)

- Use a **fresh disposable VM clone** of the installed snapshot, not the Phase 2E evidence VM. Do not reuse or alter Phase 2E VM/snapshot.
- Record exact VM disk attachment, caching/sync mode, host filesystem, guest macOS/APFS versions; mark host-cache and firmware uncertainty.
- Inject faults around **every durable boundary**:
  1. temp write before fsync;
  2. after file fsync, before journal intent;
  3. after journal intent fsync, before backup;
  4. after backup fsync and reread, before file move;
  5. after same-FD final reread, before rename/link;
  6. between CREATE `link` and `unlink` of temp;
  7. after UPDATE rename, before directory fsync;
  8. after directory fsync, before evidence/audit;
  9. after evidence fsync, before final grant/result state.
- Force-power-off the VM by abrupt host runner termination (not graceful guest shutdown), keep the VM disk, reboot a fresh hypervisor process against the same disk image, and observe. Do not restore a clean snapshot between test start and recovery; record which point was reached before crash.
- Inspect journal, temp/backup/target inodes, directory entries, evidence, audit and grant state. Validate sequence/consumption; **never auto-resume**; if state is ambiguous → `RECOVERY_BLOCKED`/STOP. A duplicate grant after restart must not rewrite.
- Check **all** file/dir fsync/link/rename return values; test fsync failure injection and full device errors (not only success paths). Determine whether `fsync` vs `F_FULLFSYNC` is required for macOS APFS; Apple's docs describe F_FULLFSYNC as a stronger drive-cache flush. [DOCUMENTED; exact implementation unverified]
- CRC/hash-check journal/evidence and handle partial records; differentiate a cleanly fsynced record from a torn record.

### 4.3 Evidence limits

A VM power cut tests the **virtual disk and guest software ordering under one VM configuration**, not all physical storage, device firmware, external disks, SMB/NFS, encryption, host crashes, or power supplies. `VZDiskImageSynchronizationMode.full` can strengthen host-side synchronization but does not prove that every target deployment is durable. Report must state the test harness, cache mode, code path, crash point, observed state and uncertainty; cannot infer "power-loss safe" generally.

## 5. F4 — Audit integrity

### 5.1 Current state and hard limit

Phase 2E's fixed verifier detects self-hash/link/sequence/head mismatch when a trusted head snapshot is supplied; client tampering is blocked; root/admin can rewrite log + head. Hash chains are tamper-evident only relative to an anchor outside the attacker's control. **A hash chain does not prevent root/admin rewriting the entire chain.** No audit rotation exists. [VERIFIED: 2E; DOCUMENTED cryptography] The broker trusts a mutable `head.json` on start; a tail truncation with a matching rewritten head was accepted in Phase 2E testing. [VERIFIED]

### 5.2 Research directions

| Direction | What it could detect | Limits |
| --- | --- | --- |
| **Trusted external head** on a different principal/device/service | Local deletion/rollback/hash rollback if attacker cannot update the anchor | Needs external dependency; local root/admin can plausibly forge local evidence; must define trust and availability |
| **Remote append-only log / transparency service** | History inclusion, old-head presentation, rollback resistance | Privacy, network dependency, service trust, key management, availability; not established for local-first product |
| **Hardware-backed signing key / Secure Enclave** | Protects a signing key from export; can authenticate broker records | Does not itself provide a rollback-resistant monotonic counter; presence policy and key-lifecycle need testing; root can still delete/rollback logs unless an external verifier stores the head. No general macOS hardware monotonic counter was identified in this review. |
| **APFS/Time Machine snapshots** | Convenience recovery | Not an independent same-host adversarial anchor; root/admin can delete snapshots |
| **Audit rotation with linked segment heads** | Detect missing/reordered segments if head check is trusted | Must verify cross-segment previous hash, seq continuity, segment boundary; rotation itself may create crash windows; not implemented in 2E |
| **Monotonic sequence + grant one-shot ledger** | Detect/reject duplicate sequence/grant state under correct broker code | Application-level only; root/admin can rewrite; no independent trust |

### 5.3 F4 research plan

1. Define threat split: client/non-admin vs admin/root. Root prevention is out of scope; any claim of admin tamper detection requires an **external trusted anchor**.
2. Evaluate anchor options (separate principal on same machine, separate device, remote append-only service, user-held signed heads) for product fit, privacy, availability, and cost. Require an explicit assumption that the attacker cannot write the anchor.
3. Design rotation segment schema: segment header/footer, seq, previous chain, last-head verification, crash windows during rotation, partial segment recovery. Test missing segment, duplicated segment, reordered segments, tail truncation, head rollback, and a truncated/partial last record.
4. Audit auth/change/result records schema: all required request fields, grant/request IDs, caller evidence, hash chain, durable fsync, audit ref; rotate and back up.
5. Any future anchor implementation/prototype needs separate Human approval; Phase 2F only evaluates feasibility.

## 6. Research sequencing and decision gates

1. **F1 first:** If no architecture can prevent same-UID stale broker processes from writing (other than unacceptable root/MAC complexity), strict B+ is not defensible. Determine whether procedural quiescence is acceptable to Human; a "manual-only guarantee" must be labeled as such.
2. **F2 in parallel/next:** No operation grant can be called Human-authorized without a real, digest-bound, presence-gated confirmation. Built-in LocalAuthentication alone cannot display the required structured fields; investigate a signed independent UI + Secure Enclave path.
3. **F3/F4 after F1/F2:** both are evidence-integrity questions; do not claim them solved by protocol design.

**Decision-gate language (proposed for future reports):**

- **GO for further work only if** an acceptable principal/quiescence boundary, a credible Human intent design, a feasible external audit anchor, and power-loss test method are identified.
- **NO-GO** if the only protection is cooperative/epoch/protocol-only or unverifiable manual roots, if Human intent remains UID/admin-only, if no trusted audit anchor is acceptable, or if host/-VM tests are claimed as universal durability.
- Current phase status is **research only**; no GO for implementation is granted.

## 7. Independent review requirements

Use a separate adversarial reviewer; developer self-review is not enough. The reviewer must attack the planned claims, not just read the plan. Detailed question list: `B9_G1_PHASE_2F_REDTEAM_QUESTIONS.md`. At minimum they must challenge:

- whether any proposed architecture truly removes same-UID broker-principal writes rather than relying on protocol/epochs/manual cleanup;
- whether a same-UID process can invoke/spoof the Human-confirmation UI or replay a boolean/Signature;
- whether operation hashes are actually displayed and bound, not just an app-provided prompt reason;
- whether VM power-loss tests generalize falsely or miss host cache/flush semantics;
- whether audit anchors are independent or can be rolled back with the log.

Every claim in the eventual reports must carry evidence level: **VERIFIED / DOCUMENTED / EXPERIMENTALLY TESTED / INFERRED / UNVERIFIED**.

## 8. External references (accessed 2026-12-14; target OS/platform behavior must be re-verified)

- LocalAuthentication `LAContext` — https://developer.apple.com/documentation/localauthentication/lacontext
- `LAContext.evaluatePolicy(_:localizedReason:reply:)` — https://developer.apple.com/documentation/localauthentication/lacontext/evaluatepolicy(_:localizedreason:reply:)
- `SecAccessControlCreateFlags` — https://developer.apple.com/documentation/security/secaccesscontrolcreateflags
- Protecting keys with the Secure Enclave — https://developer.apple.com/documentation/security/protecting-keys-with-the-secure-enclave
- Apple Authorization Services / AuthorizationExecuteWithPrivileges (deprecated) — https://developer.apple.com/documentation/security/authorizationexecutewithprivileges
- Daemons and Agents (TN2083) — https://developer.apple.com/library/archive/technotes/tn2083/_index.html
- Apple Developer Forums — AbandonProcessGroup and process-group cleanup — https://developer.apple.com/forums/thread/852113
- Apple, VZDiskImageSynchronizationMode — https://developer.apple.com/documentation/virtualization/vzdiskimagesynchronizationmode
- Apple, VZDiskImageSynchronizationMode.full — https://developer.apple.com/documentation/virtualization/vzdiskimagesynchronizationmode/full
- Apple, Endpoint Security ES_EVENT_TYPE_AUTH_OPEN — https://developer.apple.com/documentation/endpointsecurity/es_event_type_auth_open
- Apple Platform Security — System Integrity Protection — https://support.apple.com/en-al/guide/platform-support/sup898b4a0db/web
- Apple Developer Forums — APFS directory-entry durability after creating an Application Support subdirectory — https://developer.apple.com/forums/thread/857061

```text
PHASE 2F RESEARCH PLAN: READY
NO IMPLEMENTATION IN THIS PHASE
B+ : EXPERIMENTAL / RESEARCH ONLY
R-24: PROPOSED / NOT ACCEPTED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
M2.1 BASELINE: UNCHANGED
```
