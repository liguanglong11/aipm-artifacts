# B9 G1 Phase 2D — B+ Architecture Decision Report

- Phase: **2D — B+ Architecture Decision Readiness**
- Date: 2026-12-14
- Nature: **ARCHITECTURE RESEARCH / HUMAN DECISION PREPARATION ONLY**
- Status: **BPLUS_ARCHITECTURE_DECISION_READY**
- B+ architecture: **RESEARCH / PROPOSAL ONLY — NOT APPROVED**
- G1: **CLOSURE NOT ACHIEVED**
- B9: **NOT READY / NOT AUTHORIZED**
- A1.1: **NOT AUTHORIZED**
- R-24: **PROPOSED / NOT ACCEPTED**
- M2.1 baseline: **UNCHANGED**

> This report is decision material, not an architecture decision record, implementation authorization, or Human approval. It does not fill Authorization Request §10.

## 1. Executive Summary

Phase 2C established that **B+ cannot be made strict within the current approved B9 path layout**: `docs`, `docs/adr`, the targets, and the home ancestor `/Users/wang` are user-owned and owner-writable. [VERIFIED: Phase 2C fixed report; current read-only ownership]

This Phase 2D answers the next question: what **minimal but sufficient** architecture could create a genuinely enforced local write boundary if Human chooses to continue?

**Recommended target candidate: B+ Split Store with a minimal dedicated-account Write Broker.**

- User workspace and Git working tree remain user-owned and editable as **drafts**.
- Authoritative B9 formal state (L0–L4 plus the B9 transaction journal, backup, evidence, audit) lives in a **separate broker-owned protected store** under a system-owned path.
- A dedicated system-account launchd daemon is the only principal allowed to write that store; ordinary user processes have read-only access (if any).
- A Human-authorized, immutable, one-shot operation grant binds the request to caller, target, operation, hashes, nonce and expiry; the broker validates it and performs the **complete B9 final-write protocol** itself.
- The current existing `docs/...` paths cannot remain authoritative without changing the approved B9 paths. The formal path mapping and ownership migration require explicit Human decision and formal change.

**This is a candidate for further research/prototype, not an approved design.**

### Independent judgments

| Dimension | Judgment |
| --- | --- |
| **ARCHITECTURE RESEARCH** | **COMPLETE for decision preparation** — architecture options, threat model, required mechanisms and open security problems identified. |
| **TECHNICAL FEASIBILITY** | **B+ Full in current layout: not feasible.** **B+ Split Store: conditionally feasible in principle** — requires privileged service + formal path/store redesign; no B+ prototype. |
| **SECURITY DESIGN ADEQUACY** | **NOT ESTABLISHED** — target-write isolation, caller/one-shot authorization, fencing, audit tamper resistance, crash recovery not validated. |
| **IMPLEMENTATION READINESS** | **NOT READY** — no code, prototype, approved ownership migration, or tests. |
| **HUMAN DECISION READINESS** | **PASS** — this report + separate Human Decision Matrix provide the choices, costs, and risks; this is readiness to decide, not approval. |
| **HUMAN APPROVAL** | **NOT GRANTED** — strict mode and continued research only; no B+ architecture/path/prototype implementation approval. |
| **FORMAL IMPLEMENTATION AUTHORIZATION** | **NOT AUTHORIZED** — Authorization Request §10 remains blank. |

No dimension's PASS implies another dimension's PASS.

## 2. Human Decision Scope

Human has selected strict / B+ research only. Current boundaries [VERIFIED: task scope]:

- B+: **RESEARCH / PROPOSAL ONLY**
- G1: **CLOSURE NOT ACHIEVED**
- B9: **NOT READY / NOT AUTHORIZED**
- A1.1: **NOT AUTHORIZED**
- R-24: **PROPOSED / NOT ACCEPTED**
- no B+ architecture, prototype, privileged service, path migration, permission change or implementation is approved
- M2.1 baseline changed? **No — UNCHANGED**
- ADR-065/ISOLATION decisions unchanged
- no new risks accepted
- Authorization Request §10 remains blank

The decision question for Human is not "authorize B+" but **"is any minimal architecture worth further research/prototyping, and if so under what precise constraints?"** [INFERRED from task]

## 3. Threat Model

B+ must defend against ordinary **same-UID non-cooperative processes**, not assume all local processes follow the lock. Root remains outside guarantee.

| Actor | Reach / capability | B+ boundary |
| --- | --- | --- |
| Cooperative B9 client | same normal UID; follows protocol; sends requests | allowed only with valid one-shot grant; no direct target writes |
| Same-UID non-cooperative | shares same UID grants, can write user-owned files, connect to IPC, signal client; can run same signed client binary | must fail direct store permission; broker must verify per-operation Human authorization, not just UID/signature |
| Different-UID ordinary | POSIX/ACL decides; not trusted | should fail if no grant; permission rules must be validated |
| Broker principal | dedicated account/root service owns store; trusted service code | must be protected, code-signed, installed under trusted admin |
| Administrator/root | bypasses VFS permissions, may stop/restart/replace service, modify files | **outside B+ guarantee** |
| OS/kernel/hardware compromise | controls everything | outside guarantee |

Required security properties [INFERRED from Phase 2C and permission model]:

1. Only the broker principal can write the authoritative store targets; ordinary same-UID clients must have no target write permission.
2. Every ancestor from `/` to protected target must be owned/controlled by the trusted principal, not user-writable.
3. Caller + operation + target + hashes + Human approval are bound into an immutable request; replay/duplicate/concurrency is prevented.
4. One-shot durable state survives broker crash and restart; stale client/broker/request cannot execute in a new cycle.
5. Broker crash, reboot, permission/identity mismatch, unavailable service, or unknown journal state → fail closed (STOP/BLOCKED), no fallback to advisory flock.
6. Audit/evidence is broker-owned; ordinary clients cannot change it. Root can tamper; hash chains cannot prevent root from rewriting the whole chain.
7. B9 final-write rules (temp/fsync/journal/backup/expected hash/same-FD/no-replace/replace/recovery) must be preserved, not weakened by broker refactoring.

## 4. macOS Permission Architecture

### 4.1 Verified current state [VERIFIED, Phase 2C fixed report / current readonly]

- UID 501, GID 20, admin group present.
- `/Users/wang` is user-owned and owner-writable (mode 750); `/Users/wang/Downloads` mode 700; project directories and B9 targets under it are user-owned.
- `docs` and `docs/adr` are user-owned mode 755; L2/L3 target files are mode 600.
- `docs`, `docs/adr` and targets have no ACL entries (provenance xattr only).
- `/Users/wang` and `/Users/wang/Downloads` have `group:everyone deny delete` ACLs; `AIPM-Workspace` has `com.apple.macl`. These do not stop the owner from chmod/rename and do not protect descendants from user-directed writes.
- Existing approved L2/L3 pre-hashes match. L0/L1/L4 are absent.

**Consequence:** changing only `docs` permissions would not establish a boundary; the owner-writable home ancestor remains a path-rename bypass. Protecting the existing approved paths requires changing an ancestor outside the repository, or moving the formal targets out of the user home. [VERIFIED ownership; INFERRED consequence]

### 4.2 Mechanism boundaries [DOCUMENTED / INFERRED]

- POSIX owner/group/mode and macOS ACLs are UID/group based. Two processes with the same UID share grants; ACLs cannot distinguish them. An owner can change ACL/POSIX settings; ordinary user-owned paths cannot be protected against their owner. [INFERRED from documented permission model]
- Root can bypass normal permission checks; SIP protects system paths, not arbitrary user workspace docs. B9 targets under `docs/` are not SIP-protected. [DOCUMENTED: Apple SIP]
- TCC is per-app privacy consent, not a system-wide same-UID write lock; App Sandbox and Hardened Runtime do not constrain unsandboxed same-UID processes. They cannot substitute for ownership separation. [DOCUMENTED / INFERRED]
- macOS has multiple permission layers (BSD, ACL, App Sandbox, MAC); naming one API does not create a boundary. [DOCUMENTED: Apple DTS "On File System Permissions"]
- Direct target write protection depends on the target's **parent directory** ownership/mode, not just file mode: a same-UID user who can write/rename in the parent can replace the file. [INFERRED]
- Already-open writable FDs survive `chown`/`chmod`; permissions are checked at open time. A migration must quiesce/kill old writers, account for inherited FDs, hardlinks and cached/writable mappings, and verify no residual writers before claiming isolation. A plain `chown` is not a safe migration. [INFERRED; UNVERIFIED test]
- TCC/SIP and Apple API behavior on the target macOS 27.0.1 need explicit tests before any guarantee; Phase 2C did not test ACL/App Sandbox/root experimentally. [UNVERIFIED]

### 4.3 What must be protected

For each formal target path, protect:

1. every ancestor directory from `/` to the target directory (owner trusted, not user-writable);
2. the target's parent directory (cannot unlink/rename target);
3. the target file itself (owner/mode/ACL/hash; no write by ordinary UID);
4. any staging, journal, backup, evidence and audit paths;
5. the lock path and its ancestors (no separate user-owned lock root).

## 5. Protected Directory Design — D1 Target Path & Ownership Strategy

| Option | Ownership / permissions | Ancestors / same-UID / aliases | Tool/workflow compatibility | Migration/rollback | Verdict |
| --- | --- | --- | --- | --- | --- |
| **A. Keep existing docs layout; adjust docs tree** | Would require chown docs/docs-adr (and likely home ancestors); ordinary user should lose write. | Fails unless `/Users/wang`, Downloads, workspace and all ancestors are reowned or moved; current owner can rename. `docs` tree also used by other docs. | Breaks normal doc editing, Git/harness writes and agents that edit docs. | Invasive; rollback must restore ownership; open FDs persist. | **Not viable** |
| **B. Move B9 formal target files to a standalone protected dir** | Dedicated principal owns directory; user read-only. | All ancestors from `/` to that dir must be protected and system-owned; do not place under user home. | Formal path changes; editors/Git need read-only export; harness uses broker. | Need migrate approved paths and all references, migration/re-hash; rollback complex. | Viable candidate; formal path change required |
| **C. Move entire AIPM formal docs tree to dedicated principal** | Whole docs tree owned by broker principal; user read-only/no-write. | Can be protected if outside user home and ancestors controlled. | **Most disruptive**: all docs editing, Git workflow, editors, tests, docs generation. | Very large migration/rollback. | **Not recommended** |
| **D. Keep user workspace; broker-managed formal state store (Split Store)** | User workspace stays user-owned drafts; broker-owned protected **formal store** holds authoritative L0–L4, journal, backup, evidence, audit. | Store outside user home and every ancestor protected. | Workspace edits remain normal; formal authority not editable—needs explicit approval/export/read-only view. Existing B9 paths must be re-mapped to store paths. | Candidate can be introduced alongside workspace; path mapping/approval required; rollback to previous formal files explicit. | **Recommended minimal candidate (conditional)** |
| **E. Other: encrypted/protected disk image or isolated volume owned by broker** | Broker-mounted protected volume; user not owner. | Ancestors/mount path must be root controlled; mounting/unmounting, boot, backup, crash recovery, updates. | More operational complexity; read-only export needed. | Complex mount/rollback; no evidence. | Not recommended at this phase |

### D1 recommended treatment: D, B+ Split Store

- **User workspace** remains editable: drafts, Git branches, tests, docs authoring continue as ordinary user files.
- **Formal store** is a distinct protected directory, e.g. a root-owned `/Library/Application Support/AIPM/B9FormalStore` (example; not approved) with a dedicated broker principal; final B9 L0–L4, transaction journal, backup, evidence and audit live there.
- The authoritative B9 formal path is in the protected store, not the current `docs/...` paths. This is a **formal path change requiring Human/governance approval**; current Authorization Request path decisions remain unchanged until then.
- A read-only projection/export in the workspace can be generated for review/Git visibility, but it **is not authoritative**; user can replace it, so it must be labeled as a projection. Consumers needing assurance must query broker evidence/hashes.
- Every ancestor to the store must be owned/controlled by trusted principal; the store must not be under `/Users/wang`.
- Current user-owned paths cannot be used as the strict store. A's "just chmod docs" is rejected.

### D1 migration / FD safety [INFERRED; UNVERIFIED]

A safe migration must not simply chown/chmod live files:

1. establish a maintenance/quiescence window; stop B9, AIPM app/CLI, agents, all doc writers; block new writers;
2. identify and stop processes that may hold writable FDs to targets; existing FDs are not revoked by chmod/chown; if cannot prove no residual writer → STOP/BLOCKED;
3. account for hardlinks/aliases, copied/mapped writable files, temp files, backup/sync jobs, editor/recovery snapshots;
4. migrate/store copy with full hash verification; validate from an unprivileged process that write/rename/delete are denied;
5. reopen formal authority from the protected store; no old path remains authoritative; no automatic rollback to user-writable path;
6. verify no old open FD/hardlink can still write; if unverifiable, keep B9 BLOCKED and require human/admin intervention.

## 6. Privileged Broker Deployment Strategy — D2

| Option | Runtime identity | Store access | Client write blocked? | Lifecycle/install | Root exposure | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| **launchd privileged helper** | Root helper on demand via authenticated IPC | System-owned store | Yes if target perms | LaunchDaemon/helper installation by admin; sign/upgrade; on-demand service | High privilege; broad filesystem/root | Not recommended if dedicated account suffices |
| **Dedicated system account Broker (launchd LaunchDaemon)** | Dedicated non-login system account (`_aipm_b9` example) | Account-owned protected store only; no other user files | Yes with store ownership | `launchd` lifecycle; root/admin install; code-signed; update; audit | Limited runtime privilege; dedicated account can write store; account compromise | **Recommended deployment candidate** |
| **Root-owned service** | Root | Target and store | Yes, but broad | launchd root daemon | Highest; any bug = root compromise | Avoid; only if dedicated account impossible |
| **User-level service/LaunchAgent** | Same UID | User-owned store | **No** against same-UID process | Easy | Low | **Not strict**; advisory only |
| **Other official service models** | SMAppService login item / app extension / sandboxed service | App-scoped permissions | Not host-wide for same-UID | Platform-managed but limited | Varies | Not sufficient for strict write-isolation; no evidence |

**Recommended:** dedicated system account + launchd LaunchDaemon, installed by admin/root, running without interactive login. It owns only the formal store and its own minimal executable/state; root is used for install/upgrade/config only. This is a **design candidate**, not an implementation or approved deployment.

Required lifecycle:

- root/admin creates protected store parent and dedicated account; normal user has read-only (or no) access; store ownership/modes verified or abort.
- broker is code-signed with a pinned team/identifier requirement; launchd path root-owned, non-writable by ordinary user; config not user-writable.
- launchd single instance; duplicate/stale service must fail; upgrades signed, versioned, admin-reviewed; old service stopped before new starts.
- service unavailable → STOP/ABORTED; no fallback local flock; no direct write.
- broker crash/restart → durable state check; unknown state → STOP; no auto-resume; restore from protected backup with hash/audit. Stale Broker/child under same principal requires admin quiescence verification before a new generation; launchd alone is not proof.
- uninstall: remove service and key/config only through admin; never silently delete formal store/audit; preserve or export evidence under explicit Human policy.

### D2 mechanisms vs AIPM logic

macOS provides process lifecycle (launchd), IPC transport (XPC), signing/entitlement checks (Security APIs), permissions/ACL. AIPM must itself implement: allowlist path/identity policy, trusted installation/update, one-shot grant binding, replay/fencing ledger, complete B9 transaction, audit, crash recovery, and refusal semantics. **A launchd/XPC service is not automatically a security solution.**

### D2 AIPM local-first impact [VERIFIED from architecture docs; INFERRED implications]

AIPM is currently local-first: user-run backend, loopback HTTP and SQLite; no privileged daemon in the current path. B+ Split Store adds a persistent system daemon and separate authoritative state. This is a product-level shift; it conflicts with the current lightweight local-first workflow, especially for an independent developer/small team. [INFERRED; no effort/performance estimate measured]

## 7. Human Intent & Caller Authentication — D3

### 7.1 Required authorization chain

```text
Human Approval
   → Authenticated Caller
   → Authorized Operation
   → Immutable Request
   → One-Time Execution
   → Verified Result
   → Durable Audit Evidence
```

A strict Request/Grant should at least bind:

- `change_id`, `request_id`, `grant_id`;
- authenticated caller identity and service requirement;
- target path and operation type (CREATE/UPDATE);
- `expected_pre_hash`, `expected_post_hash`;
- expiration, nonce, idempotency key;
- one-shot consumption state;
- expected result / audit reference;
- Human approval reference, policy version, service version.

The serialized envelope must be canonicalized and hashed; changing any field invalidates the authorization. The broker must verify all fields and reject extra/path-aliased variants. [INFERRED]

### 7.2 Comparison

| Mechanism | Evidence / specificity | Limits |
| --- | --- | --- |
| UID/EUID | easy to check | all same-UID processes share; **insufficient** |
| XPC audit token | kernel Mach-sender identity; Apple APIs exist (`SecTaskCreateWithAuditToken`, `SecCodeCreateWithXPCMessage`); NSXPCConnection exposes security attributes | exact public API/availability differs by macOS; needs per-OS verification; does not prove Human intent |
| Code signing / designated requirement | code identity / signature | same-UID attacker can execute same signed client; signature identifies code, not operation or authorizer |
| Entitlement | signed-code capability | not per-operation authorization; copies/same code |
| Independent authorization credential | can bind a specific Human decision/operation | design needs secure issuance/storage/replay resistance; not defined; static user-readable token is insufficient |
| Operation-level policy | broker validates allowed scope/hashes | required; but must be bound to authenticated Human grant and nonce |
| Human second confirmation | explicit user presence/intent | needs trusted UI; API/UX not verified; cannot rely on untrusted client display |
| Full chain | needed for strict boundary | not designed/tested; no claim |

### 7.3 Attack questions

| Question | Answer at current design stage |
| --- | --- |
| 1. Can same-UID malicious process call Broker? | It can connect if endpoint/auth permits; UID alone accepts it. Need code signature + operation grant; **not sufficient alone**. |
| 2. Can same-UID run same signed client and impersonate? | **Yes, potentially**; code signature is not a Human-intent boundary. Must require a per-operation authorization credential/nonce bound to Human approval. |
| 3. How prevent captured request replay? | broker-issued single-use nonce + expiry + durable atomic consumption + idempotency ledger; design not implemented. |
| 4. How prevent modified target/hash? | immutable canonical request hash bound to signature/grant; broker validates target allowlist and all hashes; any mismatch reject; not designed. |
| 5. Prevent approval of one Change ID, execution of another? | grant binds change_id/request_id/operation/target/pre/post hashes/nonce; broker stores and validates; need implementation/test. |
| 6. Ensure expiry/revocation/one-shot durable? | protected append-only state + fsync + transaction journal + revocation; must survive crash; design pending. |
| 7. If Broker crashes, avoid duplicate execution? | durable at-most-once state: persist consumption/intent/outcome before final write; unknown state → STOP; no automatic retry. Not implemented. |

### 7.4 Human authorization mechanism

No `§10` approval, no real grant exists. For future, possible approaches:

- A local approval UI showing immutable envelope with Touch ID/Secure Enclave-backed signature or an explicit second confirmation, **if** the display path and key policy are verified; [UNVERIFIED]
- an out-of-band one-time high-entropy grant token delivered to the broker through a channel not available to other same-UID processes; [UNVERIFIED]
- signed Human policy/grant artifact from an external trusted device. [UNVERIFIED]

A static token stored in a user-owned file is accessible to same-UID processes; it cannot be a sole Human intent proof. No approach is chosen/approved. [INFERRED]

## 8. Write Broker & Transaction Boundary — D4

### 8.1 Roles

| Step | Client | Broker | Human |
| --- | --- | --- | --- |
| request/nonce/envelope | prepare proposal only | validate canonical request, identity, grant, allowed path/operation/hashes | final approval/grant (future; §10 blank) |
| staging/temp | **no target writes**; may supply staged bytes | creates temp in protected store; owns FD; fsync | — |
| hashing/expected | cannot be trusted; supplies prior hash | reads exact bytes, computes SHA-256, validates `expected_post_hash` | approves scope |
| journal/backup | none | owns intent/BACKUP_VERIFIED states, fsync | — |
| target precondition/final write | none | target precondition; same-FD final reread; CREATE no-replace / UPDATE os.replace; fsync | — |
| final verification | read-only receipt | final hash, post-evidence, verified journal, audit | — |
| recovery | may request status only | owns recovery state; STOP on unknown | decides continuation when required |

### 8.2 Broker state machine (proposal)

```text
REQUEST_RECEIVED
→ AUTH_VALIDATED (caller + grant + canonical envelope)
→ LOCK_ACQUIRED
→ STAGED_TEMP_FSYNCED
→ INTENT_PERSISTED_FSYNCED
→ [UPDATE] BACKUP_VERIFIED_FSYNCED
→ TARGET_PRECONDITION_OK
→ SAME_FD_FINAL_HASH_OK
→ FINAL_WRITE (CREATE no-replace | UPDATE os.replace)
→ PARENT_FSYNCED
→ FINAL_HASH_OK
→ POST_EVIDENCE_FSYNCED
→ VERIFIED
```

Any failure: STOP/BLOCKED; no final write; preserve evidence; no automatic retry. Broker must not rely on client-supplied target state or hashes; target state must be checked inside broker. `expected_pre_hash`/`expected_post_hash` and same-FD rule retained. [INFERRED]

### 8.3 Broker internal transaction vs B9 L0–L4

- Broker transaction journal (locks, requests, attempts, consumption, state) and formal files L0–L4 are distinct layers; both must be protected. A state of `VERIFIED` in broker does not itself make B9 `LANDED`; B9 acceptance still requires its defined post-landing checks.
- Broker must not overwrite/mix formal L0–L4 content prematurely; each layer follows B9 operation order and separate Human authorization scope.
- Broker must never treat its own audit receipt as a substitute for the B9 Human decision or the full L0–L4 final acceptance.
- Current B9 `R-19`/`R-23` semantics are preserved; broker refactoring is not a waiver.

## 9. Fencing / Lease / Concurrency — D5

- Use a durable, protected, monotonically increasing `(epoch, sequence)` fencing token in broker state; increments must be persisted/fsynced before issuance. This fences **requests within a correctly running Broker** if every actor honours its checks. It is an application-level check, not a kernel write fence: a stale Broker, forked child or old FD running as the Broker principal has the same OS store-write permission and can ignore the epoch. [INFERRED; corrected]
- **Broker-UID quiescence gate (mandatory before service update/new generation):** admin/root must stop all processes/children running as the Broker principal, verify no old Broker/child or writable FD remains and that only the new signed generation starts, then start new. launchd unload/KillMode controls the managed job but does not by itself prove all Broker-UID processes/FDs are gone. If this cannot be verified → STOP/BLOCKED; no new generation; no auto-update. [UNVERIFIED design/test]
- One request grant = one attempt; durable nonce/idempotency record; consumption and outcome state must survive restart. Exactly-once impossible on crash; choose **at-most-once** and record `UNKNOWN/PARTIAL`; do not re-execute automatically. [INFERRED]
- Broker crash/restart: reload protected state; perform no new writes until state verified; if ambiguity, STOP/BLOCKED. `launchd` single instance, protected store lock; a stale Broker is same-principal and is **not stopped by fencing** — root/admin Broker-UID quiescence gate is required before new generation.
- **Lease expiry is not a substitute for target write permission isolation.** An expired/stale client cannot write target directly only if permissions deny it. With A/B+ Lite target user-writable, lease/fencing is advisory and can be bypassed.
- System reboot: epoch persists; new epoch only after reading state; old processes gone; no auto resume; human decision needed for continuation if uncertain.
- Old Broker/old client/old request: old client has no direct store-write permission; old Broker/child has same-principal permission and cannot be fenced by epoch. Update requires root/admin Broker-UID quiescence verification; no fallback; no new grants while an old Broker/FD may remain. [UNVERIFIED]
- Concurrent requests: one broker serialization; unique request IDs; one active grant; reject duplicates; audit conflict.

## 10. Audit & Evidence Integrity — D6

- Broker-only append to a protected audit log; ordinary clients cannot write/open-write. Record schema should include request/grant IDs, change/layer/operation, target, pre/post hashes, caller identity evidence, nonce, state transitions, outcome, timestamps, broker version, audit anchor. [INFERRED]
- Hash chain + per-record fsync + segment rotation; retain previous segment heads and durable anchor. [INFERRED]
- Hash chain is **tamper-evident only relative to an independent trusted anchor**; it does not prevent someone with write access from rewriting the entire chain and recomputing hashes. Ordinary clients denied; root/admin can modify/recompute; do not claim root-proof. [DOCUMENTED/general cryptography; INFERRED]
- Backups must preserve audit and state; restore must verify chain/head; missing/invalid anchor → STOP/BLOCKED.
- Audit rotation: segment metadata/head chain must be fsynced; off-store anchor (if any) requires a separate trusted principal/medium; no such anchor is approved.

## 11. Attack Surface

- Broker endpoint spoofing, same-UID connection, signed-client copy, code-signing identity confusion, audit-token API confusion, entitlement assumptions.
- IPC message parsing/path traversal/symlink/hardlink targets, unexpected FDs, protocol fuzzing, token replay/nonce reuse, malformed envelope field, canonicalization mismatch.
- Protected directory ancestors: any user-writable ancestor, home directory symlink/replacement, chown/chmod/ACL misconfig, ACL inheritance/default ACEs, hardlink aliases, root-owned dir under user-owned parent.
- Already-open writable FDs / mappings from before migration, old processes, Editor backup/sync, Time Machine, staging/temp files.
- Broker/service compromise, launchd plist/config injection, unsafe installer/updater, code signing/notarization, world-writable socket/config/log, version rollback, stale service.
- Crash windows in lock/request/one-shot/intent/backup/temp/replace/final hash/audit; state loss/partial state; lease/fencing failure.
- Audit log client tamper, missing anchor, broker logging failure; root rewrite.
- Root/admin bypass, TCC/SIP misapplication, sandbox assumptions.

## 12. Independent Red-Team Findings

The independent adversarial review record is delivered separately in `B9_G1_PHASE_2D_REDTEAM_REVIEW.md` (a separate artifact, not this report). Reviewer: DSH subagent `b9-bplus-architecture-redteam`, read-only adversarial review.

Initial review blocking findings were: (a) claiming Human Decision Readiness PASS before the separate review report existed; and (b) overclaiming that durable fencing alone stops a stale same-principal Broker/child/FD. Corrections are reflected here: this package is published together with the separate review record, and fencing is limited to requests within a correctly running Broker; a mandatory root/admin Broker-UID quiescence gate with STOP-if-unverifiable is specified for new generations. After correction the reviewer returned **NO_BLOCKING_FINDINGS** for the final artifact set.

This review is DSH-subagent evidence, not a Human signature or independent Human verification, and does not grant any approval. See the separate report for scope, exact input hashes, findings and limitations.

## 13. Unresolved Risks

1. **Current path layout/ancestors:** `/Users/wang`/Downloads owner-writable; immediate docs directory protection is insufficient. Split Store requires formal path mapping and protected system path.
2. **Migration/open FDs:** existing writable FDs and hardlinks survive chmod/chown; quiescence/revocation/reboot design and verification not implemented. [INFERRED/UNVERIFIED]
3. **Caller authorization:** same-UID impersonation and same signed client remain; no verified Human-intent grant design. XPC audit-token exact API/version behavior unverified.
4. **One-shot/fencing/stale Broker:** durable nonce/consumption/fencing state design is not implemented; fencing cannot stop same-principal old Broker/child/FD; Broker-UID quiescence gate not designed/tested; crash has ambiguity.
5. **Crash recovery:** broker state and target transaction recovery not designed/tested; at-most-once semantics need formal specification.
6. **Audit integrity:** client tamper protection not built; root can rewrite chain; no external anchor/HSM/MDM scheme approved.
7. **Privileged service surface:** dedicated account/root helper install/upgrade/signing/attack surface not reviewed or validated.
8. **Root boundary:** root/admin cannot be constrained; must be explicitly trusted or out of scope.
9. **Product/cross-platform:** macOS-only daemon conflicts with local-first; Windows/Linux equivalent architecture absent; user migrations/backups/uninstall not designed.
10. **New risks:** R-24 and B+ risks are not accepted; no risk owner/register entry.
11. **No B+ prototype:** all B+ conclusions are architecture design, not experimentally verified B+ implementation.

## 14. Implementation Complexity & Operational Cost — D7

**Minimal scope candidate:** B+ Split Store + dedicated-account launchd broker for only the B9 formal store (L0–L4, journal, backup, evidence, audit), no general docs write daemon.

Necessary components [INFERRED; not implemented]:

- privileged installer and dedicated system account; launchd daemon and protected store; code signing/versioning; XPC endpoint;
- request/authorization envelope, nonce/one-time ledger, fencing/epoch; protected audit/journal/backup/recovery;
- full B9 final-write state machine in broker; migration/read-only projection; rollback; admin audit; uninstall/upgrade; health/diagnostics.

### 14.1 Product architecture impact

| Product dimension | B+ Split Store impact |
| --- | --- |
| macOS single-machine | Feasible in principle with launchd/dedicated account; new installer/service/store; current local-first UX changed |
| Future Windows/Linux | No equivalent design proven; each OS needs a different privileged service/ownership model; cross-platform parity complexity high |
| local-first | User workspace remains local, but authoritative state/store is mediated by a system service—product becomes service-dependent |
| MCP / multi-Agent | Every writer client must use broker grants; direct harness/MCP write access must be removed; adds coordination/auth and failure modes; no performance data |
| Single user / small team | Service install/admin, ownership, signing, backup/recovery and support burden likely disproportionate; no effort estimate fabricated |
| Multi-user server | B+ local macOS model does not fit; separate server-side authorization/DB design required |
| Installation / OS updates | Admin install, account/permission management, code signing; OS/launchd/permission behavior revalidation; TCC prompts possible |
| Uninstall / migration | Must not silently delete protected store/audit; migration/rollback and user-owned draft reconciliation required |
| Service failure / support | B9 operations STOP without broker; diagnostics/recovery support; outages transfer authority to Human/stop, not bypass |
| Product positioning | High complexity and operational overhead for current local-first target; B+ may be a specialized strict mode rather than default |

Cost drivers (no quantitative estimate fabricated): security design/review; privilege management; macOS version differences; service installation; user education/support; migration; backup/restore; incident response; cross-platform replication. **Complexity: very high relative to current local-first app; likely unsuitable for an independent developer/small team without dedicated security/release/ops capacity.** [INFERRED; no measured effort]

## 15. Alternative Architecture Comparison

| Scheme | Strict boundary? | Owns targets? | Same-UID bypass closed? | Root protection | Main cost |
| --- | --- | --- | --- | --- | --- |
| **B+ Full** | Yes in theory | Protected existing docs/targets | Only if path/ownership fully protected | No | Very high; breaks docs editing |
| **B+ Split Store** | **Conditionally yes** | Separate protected store; workspace drafts | Only with protected store + mandatory broker/auth | No | High; formal path change; service |
| **B+ Minimal** | **Only if it retains strict store/target isolation**; if broker advisory or target user-writable it is B+ Lite | Broker store only | Only with mandatory write + auth | No | Medium-high; needs all auth/recovery |
| **Hardened flock** | **No** | No | No | No | Low; advisory cooperative only |
| **No B+** | No (redefine product guarantee) | No | No | No | Low; accept R-19/R-23 only; no strict write isolation |

**B+ Minimal cannot be called Strict Mode if it only returns "may write" or leaves targets writable. "Minimal" may reduce scope (B9 only), not remove the security boundary.**

## 16. Exit Strategy — D8

Decision framework ([INFERRED] recommendations):

- **GO (for implementation)** only if: Human accepts privileged architecture and path migration; all formal targets/store are protected from ordinary user; caller/auth/one-shot validated by security review and tests; crash/recovery/audit/fencing design adequate; root boundary accepted; operational/cross-platform cost accepted.
- **CONDITIONAL GO (for bounded prototype/research only)** if the above are unproven but the concept remains worth testing; no production/implementation authorization.
- **NO-GO** if any critical property cannot be demonstrated:
  1. cannot establish/verify target write isolation;
  2. cannot authenticate caller + Human intent / prevent same-UID impersonation/replay;
  3. privileged service/ownership cost or risk unacceptable;
  4. macOS permissions/ancestor model cannot meet requirement;
  5. operational/cross-platform complexity unacceptable;
  6. residual R-24/new risks not accepted by Human.
- Current recommendation: **NO-GO for implementation now; CONDITIONAL GO for further research/prototype only if Human accepts that path** — B+ Split Store is the minimal candidate to explore, not an approved build.

## 17. Next Human Decisions and Non-Authorization

See separate `B9_G1_PHASE_2D_HUMAN_DECISION_MATRIX.md` for each decision (target path, ownership, principal, deployment, caller auth, Human authorization, one-shot/replay, fencing/lease, audit, recovery, root, migration, rollback, R-24/new risks, cross-platform, whether to continue). No decision is made by this report.

**Explicit non-authorization:** this report is RESEARCH / PROPOSAL ONLY. It does not approve B+ architecture, target paths, ownership change, privileged service, prototype, implementation, risk acceptance, B9 Formal Landing, or A1.1. Authorization Request §10 remains blank. [VERIFIED current state]

## 18. Evidence and Sources

Evidence levels: VERIFIED (read-only observation); EXPERIMENTALLY TESTED (G1 fixed report only); DOCUMENTED (Apple docs); INFERRED (design reasoning); UNVERIFIED (requires prototype/test).

Fixed inputs:

- G1 technical validation: commit `0c385e454e5c3430f5ccb57dfa85b899ce75bb2f`, 16,375 bytes, SHA-256 `f668566e37ce9e99c9169f65e66687ababf5dd154c9e89bc5ecb784171a56569`.
- Phase 2C feasibility report: commit `1cad5b213d4b7e2daa1a44b90bbd87f4a9a16e81`, 35,068 bytes, SHA-256 `5a624b9bb11234b1300f329c76f02c7e45e1053e77035b70451d919cbbf36343`.
- Gap plan: commit `397b114d724b75d2fa4043bf3eaa0a689b7b9b6b`, 27,203 bytes, SHA-256 `c1763ea8e8e2ca2630f8835516fabab73704460c3ac88b559fbcacb05d8af1bb`.
- Precheck report: commit `b3b39c7d1e131c7831fd076044abadb80e9d65a5`, 11,459 bytes, SHA-256 `14bc9d26fd855b9c4863505dd5033e78d503e3d91a00684937e91f689cf39631`.

Apple sources (accessed 2026-12-14; exact APIs/availability require verification on target OS):

- NSXPCConnection — https://developer.apple.com/documentation/foundation/nsxpcconnection
- Code Signing Services — https://developer.apple.com/documentation/security/code-signing-services
- SecCodeCreateWithXPCMessage — https://developer.apple.com/documentation/security/seccodecreatewithxpcmessage(_:_:_:)
- SecTaskCreateWithAuditToken — https://developer.apple.com/documentation/security/sectaskcreatewithaudittoken(_:_:)
- App Sandbox — https://developer.apple.com/documentation/security/app-sandbox
- Hardened Runtime — https://developer.apple.com/documentation/security/hardened-runtime
- System Integrity Protection — https://support.apple.com/en-al/guide/platform-support/sup898b4a0db/web
- TCC — https://support.apple.com/en-ge/guide/mac-help/mchld5a35146/mac
- Daemons and Agents (TN2083) — https://developer.apple.com/library/archive/technotes/tn2083/_index.html
- On File System Permissions — https://developer.apple.com/forums/thread/678819

This phase performed no prototype, no service/ACL/permission changes, no formal writes, and no new B+ experiments.

```text
BPLUS_ARCHITECTURE_DECISION_READY
ARCHITECTURE RESEARCH: COMPLETE
TECHNICAL FEASIBILITY: CURRENT LAYOUT NOT FEASIBLE;
                        SPLIT STORE CONDITIONALLY FEASIBLE (UNVERIFIED PROTOTYPE)
SECURITY DESIGN ADEQUACY: NOT ESTABLISHED
IMPLEMENTATION READINESS: NOT READY
HUMAN DECISION READINESS: PASS (DECISION MATERIALS ONLY)
HUMAN APPROVAL: NOT GRANTED
FORMAL IMPLEMENTATION AUTHORIZATION: NOT AUTHORIZED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
R-24: PROPOSED / NOT ACCEPTED
M2.1 BASELINE: UNCHANGED
```
