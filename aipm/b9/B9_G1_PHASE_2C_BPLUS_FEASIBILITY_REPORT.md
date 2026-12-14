# B9 G1 Phase 2C — B+ Protected Write Architecture Feasibility Report

- Phase: **2C — B+ Protected Lock + Protected Target + Mandatory Write Broker**
- Date: 2026-12-14
- Research status: **BPLUS_FEASIBILITY_RESEARCH_COMPLETE**
- Human decision: **strict mode (B+) selected for research only**
- B+ architecture: **RESEARCH / PROPOSAL ONLY**
- B+ implementation: **NOT AUTHORIZED**
- B9: **NOT READY / NOT AUTHORIZED**
- A1.1: **NOT AUTHORIZED**
- R-24: **PROPOSED / NOT ACCEPTED**
- M2.1 baseline: **UNCHANGED**

> This report is a feasibility study, not an architecture decision record or an implementation approval. Human selected strict mode for further research; that selection does not approve B+, its path, its service, any risk, or implementation.

## 1. Executive Summary

**B+ is technically constructible in principle on macOS, but it is not feasible as a drop-in change to the current AIPM local-first deployment and is not implementation-ready or security-design-adequate yet.** [INFERRED from verified repo state + documented macOS APIs; no B+ prototype was built.]

Key findings:

1. **Protecting only a lock file is insufficient.** The G1 test showed lock-file and parent-directory replacement produce lock split. A strict boundary requires protected ownership of every ancestor component and of the target files/directories. [EXPERIMENTALLY TESTED: G1 report; VERIFIED: current ownership]
2. **B+ requires a privilege/ownership boundary, not a cooperative lock.** Ordinary same-UID processes share all POSIX/ACL grants of that UID; ACL/POSIX cannot distinguish two same-UID processes; root bypasses both. [DOCUMENTED / INFERRED]
3. **Current B9 paths cannot be made broker-only without a major ownership/path decision.** `docs`, `docs/adr`, and the existing L2/L3 target files are owned by the current UID (501); `docs` and `docs/adr` are mode 755, target files 600. `docs`, `docs/adr` and the targets have no ACL entries; the home ancestors `/Users/wang` (mode 750) and `/Users/wang/Downloads` (mode 700) carry `group:everyone deny delete` ACLs, and `AIPM-Workspace` has a `com.apple.macl` xattr. Those ACLs/xattrs do not stop the owner from chmod/rename and do not grant/deny descendant writes. **The home ancestor `/Users/wang` is also owned by the current UID and owner-writable (mode 750).** Even chowning `docs`/`docs/adr` to root would not protect them while an ancestor is user-writable; a same-UID process could rename the home child. B+ therefore requires targets outside the user-owned home or a governance-approved change to ancestor ownership/path layout. [VERIFIED read-only inspection; INFERRED consequence]
4. **A Write Broker must perform the B9 final-write protocol itself**, not merely grant permission. It must own temp creation, fsync, journal, backup, expected hashes, same-FD final reread/hash, CREATE no-replace/link or UPDATE `os.replace`, final fsync/readback/evidence. A broker that only returns “yes, go write” leaves the direct-write bypass open. [INFERRED]
5. **Caller authentication is the hardest unresolved layer.** UID/EUID alone is insufficient; code signing identifies code, not Human intent; a same-UID process can run the same signed binary. XPC audit-token APIs require exact platform/API verification; a per-operation authorization credential, nonce/one-time use and replay resistance are not designed or tested. [DOCUMENTED; UNVERIFIED design]
6. **Root is outside B+ protection.** Root can modify user-owned targets, change ownership/mode/ACL, kill the broker, or change the service configuration. SIP protects system paths, not the B9 user workspace; TCC is not a same-UID write-exclusion boundary. [DOCUMENTED / INFERRED]
7. **For an independent developer/small team, B+ is operationally heavy**: admin/root installation, launchd daemon, code signing, ownership migration of directories, secure IPC, nonce/replay/fencing, audit, crash recovery, upgrades and support. It is a substantial product/security redesign, not a single lock improvement. [INFERRED from documented mechanisms + current architecture]

### Five independent judgments

| Dimension | Judgment | Basis |
| --- | --- | --- |
| **TECHNICAL FEASIBILITY** | **Not feasible in the current approved path layout; conditionally feasible only after formal path/ownership redesign** — no B+ prototype | DOCUMENTED APIs + G1 primitive tests; VERIFIED home/docs ownership; no B+ prototype |
| **SECURITY DESIGN ADEQUACY** | **NOT ESTABLISHED** — target-write isolation, caller auth, replay, lease/fencing, audit tamper resistance and crash recovery are not fully designed/tested | design analysis; open gaps |
| **IMPLEMENTATION READINESS** | **NOT READY** — no service, no ownership migration, no tests, no deployment design approved | VERIFIED absence of implementation |
| **HUMAN APPROVAL** | strict mode **selected for research only**; B+ architecture/path not approved; no new risk accepted | Human decision scope |
| **FORMAL IMPLEMENTATION AUTHORIZATION** | **NOT AUTHORIZED** | current state |

**No one dimension's result is a PASS for any other dimension.**

## 2. Human Decision Scope

The Human decision recorded for this phase:

- choose **strict / B+** for further research;
- **do not** approve implementation;
- **do not** accept any new risk, including R-24;
- **do not** approve B9 Formal Landing;
- **do not** approve A1.1;
- **do not** change M2.1 freeze baseline;
- **do not** change ADR-065/ISOLATION decisions.

Therefore:

- B+ is **RESEARCH / PROPOSAL ONLY**; G1 closure is **NOT ACHIEVED**; B9 **NOT READY / NOT AUTHORIZED**;
- R-24 remains **PROPOSED / NOT ACCEPTED**;
- this report does not fill Authorization Request §10, create formal paths, implement permissions, or accept risk.

## 3. Threat Model

### 3.1 Actors

| Actor | Capability | B+ boundary |
| --- | --- | --- |
| Cooperative B9 client | follows protocol, asks broker | allowed only through authenticated operation |
| Same-UID non-cooperative process | shares same POSIX/ACL grants; can write user-owned target, signal/kill client; can connect to broker if endpoint/auth allows | must be blocked from direct target writes; caller auth must reject unauthorized use |
| Different-UID ordinary process | POSIX/ACL applies; not automatically trusted | should be denied if no grant; ACL/POSIX must be verified |
| Broker principal | trusted service authority; must be owned/installed by trusted admin | must itself be protected; root-managed code |
| Administrator/root | can bypass permissions, change ownership, stop service, install/replace binaries | **outside B+ guarantee**; explicit trust boundary |
| OS/kernel/hardware compromise | controls kernel/permissions | **outside any B+ guarantee** |

### 3.2 Required security properties

1. No ordinary same-UID process may directly replace/modify a protected target or lock path.
2. A non-cooperative process must not be able to write the final target files by knowing their path.
3. The broker must be the sole final-write authority for B9 targets.
4. A client request must be bound to authenticated identity, intended operation, target, expected hashes, and a single-use authorization; replay must fail.
5. If the broker/lock authority cannot prove its state or identity, B9 must STOP/BLOCKED; no fallback to advisory flock; no automatic retry.
6. Audit/evidence must be broker-owned and resistant to ordinary-client modification; root tamper remains outside guarantee.
7. The protocol must retain the approved B9 same-FD/expected-hash/no-replace/final-gate rules, not weaken them.

### 3.3 Attack/failure surface summary

| Attack/failure | B+ requirement / status |
| --- | --- |
| Same-UID directly writes target | **Not blocked currently** (target user-owned). Requires target ownership + no-write grant; [VERIFIED current state] |
| Parent directory rename/replacement | Must protect all ancestors; otherwise lock/target path split; G1 T4 proved user-owned parent replacement. [EXPERIMENTALLY TESTED] |
| Lock file replacement | B+ lock authority must live in protected directory and broker must be sole lock holder; root exception. [INFERRED] |
| Symlink/hardlink/path alias | Canonical path, O_NOFOLLOW, fstat/nlink; B+ still needs same; untested for B+ dirs. [G1 tested flock aliases only] |
| Broker IPC spoof/replay | Requires peer identity + operation authorization + nonce/fencing; **not designed/tested**. |
| Root bypass | Cannot block; explicit trust boundary. |
| Broker crash/restart | Durable state/lease fencing; fail closed on state uncertainty; **not designed**. |
| Audit tampering | Broker-owned protected log; client must not write audit store; root remains. **not designed**. |
| TCC/SIP confusion | TCC is per-app privacy access, SIP protects system paths, neither is a same-UID write lock for user docs. [DOCUMENTED] |
| Service unavailable | STOP/ABORTED; no fallback; install/ops recovery required. |

## 4. macOS Permission Architecture

### 4.1 Current state (VERIFIED read-only, 2026-12-14)

```text
uid=501, primary gid=20, admin group present
docs                owner wang  group staff  mode 755
Docs/adr            owner wang  group staff  mode 755
/Users/wang         owner wang  group staff  mode 750 (owner-writable)
/Users/wang/Downloads/AIPM-Workspace/AIPM is under the user-owned home

docs/adr/ADR-M2-064.md             owner wang mode 600
docs/M2_1_DESIGN_FREEZE_MANIFEST.md owner wang mode 600
docs/... L0/L1/L4 absent
```

`docs`, `docs/adr` and the target files have no ACL entries (only `com.apple.provenance` xattr); `/Users/wang` (750) and `/Users/wang/Downloads` (700) have ACL `group:everyone deny delete`, and `AIPM-Workspace` has `com.apple.macl` xattr. These ACLs/xattrs do not prevent the owner from chmod/rename and do not protect descendants from user-directed writes. [VERIFIED via `ls -ldeO@`/`stat`; no ACL modification was performed.] `docs` has **84 entries (83 non-hidden; link count 86)**; changing ownership is not a local B9 edit.

Current AIPM is local-first: direct user backend, loopback HTTP, SQLite single-writer; macOS and Linux are first-line targets. No privileged daemon or XPC service is part of this path. [DOCUMENTED: repository architecture docs; VERIFIED read-only]

### 4.2 POSIX/ACL/root facts relevant to B+

- POSIX owner/group/other and macOS ACL permissions are evaluated against the effective identity; same-UID processes share grants, so ACLs cannot distinguish two processes with the same UID. [INFERRED from UID-based permission model; no ACL experiment in 2C]
- The owner of a file/directory can change its permissions/ACL; therefore an owner UID cannot be treated as an enforced boundary against another same-UID process. To protect a path from a UID, the path must be owned by a different trusted principal and its writable/rename-capable ancestors must also be protected. [INFERRED]
- Root can bypass normal VFS permission/ACL checks and modify user-owned files. SIP restricts root on system-protected locations, not on arbitrary user-owned repository targets; SIP does not make B9 targets root-proof. [DOCUMENTED: Apple SIP documentation]
- TCC controls per-app privacy access to user data and asks for user approval in Settings; it is not a global same-UID mutual exclusion or a B9 write lock. [DOCUMENTED: Apple TCC support pages; INFERRED applicability]
- App Sandbox and Hardened Runtime constrain sandboxed/hardened apps; they do not automatically constrain unsandboxed same-UID processes. App Sandbox access to user-selected files is entitlement-based, not a system-wide lock. [DOCUMENTED; INFERRED]
- macOS uses a blend of BSD permissions, ACLs, App Sandbox and MAC; choosing one permission API by name does not prove a boundary. [DOCUMENTED: Apple DTS "On File System Permissions"]

### 4.3 Required protected-path design

To make a target directory broker-only:

1. Every component from `/` to the target directory must be owned by a trusted principal and non-writable by the B9 user; use `stat`, ACL evaluation, and `O_NOFOLLOW`/directory FD checks, not just the immediate directory.
2. The target files must be owned by broker principal (or by a principal the broker controls) and have no write/delete/rename grant for the ordinary user.
3. The target parent directories must be non-writable by ordinary users; unlinking/renaming a target depends on parent directory permissions, not only file mode.
4. A broker-owned journal/backup/evidence directory must be protected from client writes and ordinary same-UID replacement.
5. Admin/root installation and ownership migration must be explicit; root remains outside guarantee.

**Consequence for current B9:** the approved L2 target is under `docs/adr`, and L3 is under `docs`; every path is below `/Users/wang`, which is owned by the same UID and owner-writable (mode 750). Protecting the immediate docs directories is insufficient. A same-UID process can rename a child of the home directory and redirect the path. B+ would need the targets to live on a system-owned protected path (for example under a root-owned `/Library/Application Support/AIPM` subtree — just an example, not approved) and a formal change to the approved B9 target paths, or an explicit HOME/ancestor ownership remodel. Changing the home/ancestor ownership is not a B9-local change and would disrupt normal user workflows. [VERIFIED ownership; INFERRED consequence]

## 5. Protected Directory Design

### 5.1 B+ target layout (proposal, not approved)

- A privileged principal (root-installed launchd service or dedicated local service account) owns:
  - lock directory and lock object;
  - protected target staging and final directories (or is the only writer via protected access);
  - broker journal, backup, evidence and audit store.
- Current `docs`/`docs/adr` ownership is incompatible with the "ordinary same UID cannot write" requirement. Possible options:
  - **re-own/protect the existing docs tree** — high operational impact to all documentation work;
  - **change B9 target paths to a broker-owned protected subtree** — requires formal path/Human approval and changes to approved inputs;
  - **use a service principal that owns both lock and write path and perform all B9 writes there, while retaining an approved copy path** — still a path/ownership/tooling change.
- All ancestors from `/` to the protected directory must be non-user-writable; protecting only the immediate directory was inadequate in G1 T4. [EXPERIMENTALLY TESTED]
- An ACL alone is not sufficient if the file/dir is owned by the user or root is trusted; ACL cannot turn a same-UID owner into a different security principal. [INFERRED]

### 5.2 TCC/SIP/App Sandbox boundary table

| Mechanism | Can it provide B9 same-UID target protection? | Notes |
| --- | --- | --- |
| POSIX/ACL | Only with different owner and protected ancestors | same UID shares grants; owner can change ACL; root bypasses |
| App Sandbox | No, not host-wide | Only constrains sandboxed apps; same-UID unsandboxed process can write user-owned files |
| Hardened Runtime | No | Hardens code but does not prevent another same-UID process from writing accessible files |
| TCC | No | Privacy consent per app; not a global write lock; not a substitute for file ownership |
| SIP | No for B9 targets | Restricts root on system-protected paths; default user repo targets are not within those paths |
| root | No | root is outside guarantee |
| OS/kernel compromise | No | outside guarantee |

## 6. Write Broker Architecture

### 6.1 Required authority

B+ is **not** "clients hold a lock and then write." The broker must be the **only principal able to final-write** B9 target paths. It must enforce authorization and perform final writes atomically, or the ordinary user retains a direct-write bypass. [INFERRED from permission model and G1 T4]

Proposed architecture (research only):

```text
B9 client (user UID)
   └─ authenticated, one-shot operation request (change_id, layer, operation,
      target path, pre_hash, expected_post_hash, temp/staged bytes, nonce)
          ↓
Trusted B9 broker (separate principal / launchd service)
   • validates caller identity + Human authorization binding
   • validates operation, path, expected hashes, replay/nonces
   • owns exclusive lock and protected journal/backup/evidence
   • writes temp in protected target directory, fsyncs
   • writes journal intent; fsync
   • reads same FD -> expected hash; validates staging
   • UPDATE: backup + fsync + reread backup == pre_hash; BACKUP_VERIFIED
   • target precondition
   • same-FD final reread/hash == expected_post_hash
   • CREATE: renamex_np(RENAME_EXCL) or link fallback; UPDATE: os.replace
   • fsync parent; read final == expected_post_hash
   • post-evidence + verified journal; audit
          ↓
B9 client receives result evidence (no direct target write)
```

- The broker must implement the **entire** final-write path (not just permission). B+ must not weaken R-19/R-23 or existing same-FD and no-replace requirements.
- The declared target `docs/...` must be protected. If the ordinary user can still write `docs`, the broker is only advisory (B+ Lite). [VERIFIED current ownership]
- A broker service may be root-owned launchd daemon; that is a major privileged component. The service must be code-signed and installed under trusted admin control; same-UID clients can still attempt connection.
- Service should hold no user-secret in a client-readable location; operation authorization must be one-shot and bound to Human-approved data, not a static UID/code-signature alone.

### 6.2 Failure policy

- Broker unavailable, identity mismatch, stale/unverifiable state, duplicate/replay, unknown lease → **STOP/BLOCKED**; no fallback to A; no direct write; no auto retry.
- Broker crash/restart → durable state check; if uncertain, stop all operations; do not grant a new lease solely because old process is gone.
- Broker's own kill/restart is a new lease/fencing risk; root can kill it.
- Audit log/evidence is broker-owned; missing/corrupt audit → STOP/BLOCKED.

## 7. Caller Authentication

### 7.1 Authentication options and limits

| Mechanism | What it proves | Limit / evidence |
| --- | --- | --- |
| UID/EUID | Same OS principal | **All same-UID processes share it; not sufficient** [VERIFIED logic] |
| Code signing identity | Which signed code is speaking | A same-UID process can execute the same signed binary; signature does not prove Human intent or one authorized run [DOCUMENTED APIs; INFERRED threat] |
| XPC audit token | Kernel-provided audit identity of Mach sender | Apple documents `SecTaskCreateWithAuditToken` and `SecCodeCreateWithXPCMessage`; NSXPCConnection exposes session/PID/EUID security attributes. Exact audit-token retrieval API/availability must be verified per OS; no assumption [DOCUMENTED; UNVERIFIED for B+ design] |
| Entitlement / Hardened Runtime | Code capabilities / restrictions | Not a per-request Human authorization; signing copies can satisfy same requirement [INFERRED] |
| Human approval record / operation token | Specific approval for a change | Must be separately issued and protected; §10 is blank; no such token implementation exists [VERIFIED current state] |
| Nonce / expiry / one-use | Replay resistance | Needs broker atomic consumption and durable ledger; design not done [UNVERIFIED] |

**No single mechanism above is sufficient alone.** B+ needs: verified peer identity + trusted installation + operation-level authorization bound to Human-approved change/hash + single-use nonce + replay/idempotency ledger + audit. This combination is not implemented or validated. [UNVERIFIED]

### 7.2 Same-UID impersonation

- Same-UID process can use same UID, environment, files, and potentially same signed binary. It may connect to same broker endpoint.
- UID check is not an authorization boundary. Code signature identifies code, not which caller/human intended this operation.
- Without a separate unforgeable authorization credential/channel, B+ cannot distinguish the legitimate B9 client from another same-UID process. Even with a credential, a same-UID process with access to the same user secrets may impersonate it; keychain/secure-enclave/credential design is unresolved. [UNVERIFIED]
- Therefore B+ cannot claim "only this process" based on UID/code signing alone; a Human-approved one-shot operation policy is required.

## 8. Write / Recovery Protocol

B+ must preserve B9's approved execution order, with the broker performing the writes:

1. After Human final authorization (currently blank), client requests a one-shot operation; broker verifies caller, operation, change ID, layer, target path, pre-state/pre-hash, expected_post_hash, request nonce/expiry, Human approval binding.
2. Broker takes the protected lock; failure → ABORTED; no wait/retry.
3. Broker creates temp in protected target directory, fsyncs; computes expected_post_hash; journal intent; fsync journal; first-create parent fsync only when journal created.
4. UPDATE: backup/fsync/parent fsync/reread backup==pre_hash; BACKUP_VERIFIED; fsync.
5. Recheck target pre-hash/ABSENT; same-FD final reread/hash == expected_post_hash.
6. CREATE: `renamex_np(RENAME_EXCL)` or link fallback; UPDATE: `os.replace`.
7. fsync parent; read final == expected_post_hash; post-evidence; verified journal; audit; no auto retry.
8. Crash/SIGKILL/restart: broker reloads protected journal; unknown state → STOP/BLOCKED; no auto-resume; no automatic stale deletion; lease/fence must prevent stale client; root/administrator intervention required if corrupted.
9. Do not allow the client to create temp/journal/backup/target itself. If client writes target before broker, the protocol is bypassed and B+ has failed.

### R-19/R-23 compatibility

- R-19's accepted cooperative flock/external writer/UPDATE TOCTOU risks remain; B+ must not describe them as eliminated. [DOCUMENTED]
- R-23's temp-content risk remains; broker same-FD reread/final hash are detection measures, not elimination. [DOCUMENTED]
- B+ introduces new risks (privilege, identity, replay, service availability, ownership) beyond R-19/R-23; they require new review/registration. R-24 lock split remains proposed/unaccepted. Do not auto-extend prior acceptances. [INFERRED]

## 9. Architecture Comparison

| Criterion | B+ full | B+ Lite | Hardened flock (control) | Dedicated Lock Service (C) |
| --- | --- | --- | --- | --- |
| Security boundary | Protected lock + protected target + mandatory broker | Protected dir + broker without enforced write isolation | Cooperative path/path check only | IPC coordination/leases |
| Same-UID bypass | Direct write blocked only if target/path ownership enforced; auth still needed | Direct write remains possible | Yes; noncooperative can ignore/replace | Direct write remains possible unless C also owns target |
| Direct-write bypass | Must be closed by non-user-writable target path | **Open** | **Open** | **Open** unless write broker included |
| Root threat | Not defended | Not defended | Not defended | Not defended |
| Caller auth | Required (peer + operation + one-shot nonce) | Required but broker is advisory | None (cooperative) | Required; harder due direct writers |
| Crash recovery | Broker journal/lease/fence; complex | Broker journal/lease; still bypass | Kernel release; journal | Lease/fence; restart/reset risks |
| Audit | Broker-owned append log; tamper-resistance unresolved | Broker-owned but bypassable target | User-owned journal; tamper/root risk | Service audit; IPC trust |
| Complexity | Very high | High | Low | High |
| Ops cost | Very high (root daemon, ownership migration, signing, upgrades) | High | Low | High |
| macOS compatibility | native primitives exist; not tested | partial | tested at G1 | native APIs—verify audit token |
| Deployment | privileged service / different principal; conflicts with local-first | service + protected dir; partial | current-user local | launchd/service; availability dependency |

**B+ Lite is not strict mode.** It leaves target write access user-writable; a non-cooperative same-UID process can bypass the broker. `Hardened flock` is a control, not a strict architecture. C without a write broker is only a coordinator, not an enforcement boundary.

## 10. Root Trust Boundary

- Root/administrator: can bypass POSIX/ACL, chown/chmod targets, replace lock/parent directories, kill/restart/replace broker, modify launchd/service config, and read/modify user files. **B+ cannot reliably defend against root.** [DOCUMENTED / INFERRED]
- SIP restricts root on protected system locations (`/System`, `/usr`, `/bin`, `/sbin`, `/var` and preinstalled apps) under normal operation; B9 targets under user-owned docs are not among those protected paths. SIP does not make B9 workspace files root-proof. [DOCUMENTED: Apple SIP]
- TCC is an app privacy consent mechanism, not a same-UID lock or a root exclusion boundary; it cannot substitute for ownership separation. [DOCUMENTED / INFERRED]
- The current invoking UID is in the admin group (observed), so practical root access may be available to an admin user; Human must explicitly define whether root is trusted/out of scope. B+ never claims root defense.
- Only a higher assurance boundary could include secure boot/verified boot/Secure Enclave/enterprise MDM/admin policy; these are outside B+ proposal and not evaluated.

## 11. Attack Surface and Independent Red-Team Findings

### 11.1 Attack surface checklist

- IPC endpoint spoofing/impersonation; same-UID client; code-signing reproduction; audit-token retrieval confusion; malformed messages; path traversal/symlink/hardlink in request.
- Broker process compromise/privilege escalation; launchd plist/environment injection; unsafe installation/upgrade; world-writable socket/config/log paths; inherited FDs; temp file race.
- Target directory ancestor replacement; ACL misconfiguration; POSIX owner/mode changes; `O_NOFOLLOW`/`nlink` enforcement gaps; parent-path identity check not implemented.
- Replay/duplicate/idempotency errors; stale lease/fencing gaps; crash between lock acquisition, journal, backup, temp and replace; service restart before state recovery.
- Audit tampering/client-forged evidence; missing fsync; inconsistent journal; service unavailable fallback.
- Root bypass and kernel compromise — explicitly outside guarantee.

### 11.2 Independent red-team result

- **Reviewer:** DSH subagent `b9-bplus-feasibility-redteam` (independent read-only role; not a Human signature).
- **Scope:** corrected report draft SHA-256 `2bcb21df6a658d375735fe8324f27e21cc2daa09d5175c06f95110ca9502c946`, fixed G1 report `0c385e...`, and read-only current ownership/ancestor evidence.
- **Findings:** blocking evidence error B1 (incorrect “no ACL” claim for ancestors) was corrected; the optional count/xattr wording and missing open-FD/migration risk were addressed. The reviewer re-read the full corrected report and returned **NO_BLOCKING_FINDINGS**.
- **Disposition:** all review findings resolved. This record was inserted after the recheck; it records the review and changes no substantive finding. The reviewer did not grant Human approval, implementation authorization, or B9 READY.
- **Self-review:** DSH lead checked source hashes, current ownership/mode/ACL facts, evidence classifications, decision boundaries, and non-authorization statements.
- No experimental B+ test was claimed; the B+ verdict remains a design/feasibility analysis over documented and G1-tested primitives.

## 12. Unresolved Risks

1. **Target ownership/path:** existing user-owned `docs` and `docs/adr` make direct writes unavoidable; path/ownership migration is not approved and may break docs workflow.
2. **Broker identity:** no authenticated per-operation caller design; same-UID can use UID/code signature; secure credential channel unresolved.
3. **XPC audit token:** exact public API and version behavior not verified; no B+ prototype.
4. **Replay/one-shot/fencing:** no nonce ledger/durable lease design validated.
5. **Crash recovery:** broker crash/restart/lease-loss states not implemented; no fencing enforcement in target writes.
6. **Audit tamper:** broker-owned audit design not implemented; client can see/modify if stored in user-owned paths; root can tamper.
7. **Privilege/service attack surface:** root launchd daemon, upgrades, signing, IPC not designed/reviewed.
7a. **Migration/revocation:** an already-open writable FD (held by wang before any chown/chmod) can survive an ownership migration; existing hardlinks/aliases and inherited ACL/default-ACE effects must also be addressed. The migration needs a quiescence/revocation/reboot design and tests; it is not just a `chown` operation. [INFERRED; UNVERIFIED]
8. **Root/admin:** outside guarantee; current admin-group capability requires explicit trust decision.
9. **Cross-platform:** AIPM targets macOS and Linux; macOS-specific privileged service would need separate design for Linux.
10. **New risk registration:** B+ risks and R-24 not accepted; no owner/acceptance.
11. **No B+ test:** no protected directory or service was created/tested; all B+ architecture claims are design inference, not experimental proof.

## 13. Implementation Complexity & Operational Cost

- **Prototype:** launchd daemon/service principal, XPC/IPC, code signing/notarization (distribution), authorization credential, protected state/journal/audit, nonce/replay ledger, lease/fence, full B9 write protocol, target ownership migration, recovery and upgrade paths.
- **Deployment:** root/admin install; per-machine ownership/ACL changes; service upgrade; logs; failure diagnosis; rollback; security update path; macOS version support; separate Linux story.
- **Maintenance:** new privileged component and key/secret management; regression risk; service availability dependency; operator training; possible TCC prompts/enterprise management.
- **Small-team assessment:** very high relative to current local-first app; likely not suitable for an independent developer/small team without a dedicated security engineering and release/ops budget. [INFERRED; no estimate of effort was measured]

## 14. Feasibility Verdict

| Dimension | Verdict |
| --- | --- |
| **TECHNICAL FEASIBILITY** | **Not feasible in current approved path layout; conditionally feasible only after formal path/ownership redesign**; no B+ prototype/test; requires privileged service |
| **SECURITY DESIGN ADEQUACY** | **NOT ESTABLISHED**; caller authentication/replay/fencing/audit/recovery and target-write enforcement unresolved |
| **IMPLEMENTATION READINESS** | **NOT READY**; no code, no tests, no approved ownership change |
| **HUMAN APPROVAL** | Strict mode selected for research only; B+ not approved; no new risk accepted |
| **FORMAL IMPLEMENTATION AUTHORIZATION** | **NOT AUTHORIZED** |

**Bottom line:** B+ is **not feasible within the current approved B9 path layout** because the targets and their home ancestor are user-owned; it can plausibly provide a stronger boundary only after a major privileged architecture **and a formal path/ownership redesign** (for example system-owned target directory), which is not approved or demonstrated. It cannot be recommended for implementation authorization at this stage.

## 15. Next Human Decisions

1. Approve/deny further B+ research/prototype (not implementation).
2. Decide whether privileged launchd service/root installation is acceptable for this local-first product.
3. Decide target ownership/path strategy: re-own existing docs tree vs change approved paths vs abandon B+.
4. Define trusted principals and root threat exclusion.
5. Require/deny caller authentication & one-shot authorization design; choose key/code-signing/audit-token approach.
6. Define crash/lease/fencing/audit/recovery requirements.
7. Decide R-24 registration/acceptance (not accepted now).
8. Authorize implementation/testing only after architecture and risk decisions; §10 remains blank.

## 16. Evidence and Sources

Evidence levels used:

- **VERIFIED** — direct read-only command/output in this session.
- **EXPERIMENTALLY TESTED** — actual G1 harness results in fixed report `0c385e...`.
- **DOCUMENTED** — Apple documentation/technical notes (links below).
- **INFERRED** — design conclusion from verified facts/documented behavior.
- **UNVERIFIED** — requires prototype/test/decision.

### Fixed evidence inputs

- G1 technical validation: `B9_SINGLE_WRITER_LOCK_TECHNICAL_VALIDATION.md`, commit `0c385e454e5c3430f5ccb57dfa85b899ce75bb2f`, 16,375 bytes, SHA-256 `f668566e37ce9e99c9169f65e66687ababf5dd154c9e89bc5ecb784171a56569`.
- Gap plan: commit `397b114d724b75d2fa4043bf3eaa0a689b7b9b6b`, 27,203 bytes, SHA-256 `c1763ea8e8e2ca2630f8835516fabab73704460c3ac88b559fbcacb05d8af1bb`.
- Precheck report: commit `b3b39c7d1e131c7831fd076044abadb80e9d65a5`, 11,459 bytes, SHA-256 `14bc9d26fd855b9c4863505dd5033e78d503e3d91a00684937e91f689cf39631`.

### External sources (accessed 2026-12-14; future/current OS versions require recheck)

- Apple, *NSXPCConnection* — https://developer.apple.com/documentation/foundation/nsxpcconnection
- Apple, *Code Signing Services* — https://developer.apple.com/documentation/security/code-signing-services
- Apple, *SecCodeCreateWithXPCMessage* — https://developer.apple.com/documentation/security/seccodecreatewithxpcmessage(_:_:_:)
- Apple, *SecTaskCreateWithAuditToken* — https://developer.apple.com/documentation/security/sectaskcreatewithaudittoken(_:_:)
- Apple, *App Sandbox* — https://developer.apple.com/documentation/security/app-sandbox
- Apple, *Accessing files from the macOS App Sandbox* — https://developer.apple.com/documentation/security/accessing-files-from-the-macos-app-sandbox
- Apple, *Hardened Runtime* — https://developer.apple.com/documentation/security/hardened-runtime
- Apple, *System Integrity Protection* — https://support.apple.com/en-al/guide/platform-support/sup898b4a0db/web
- Apple, *Control access to files and folders on Mac* — https://support.apple.com/en-ge/guide/mac-help/mchld5a35146/mac
- Apple, *Daemons and Agents* (Technical Note TN2083) — https://developer.apple.com/library/archive/technotes/tn2083/_index.html
- Apple Developer Forums, *On File System Permissions* — https://developer.apple.com/forums/thread/678819

The current ownership/mode output and repo architecture claims were read from the current local AIPM workspace; no source code or protected file was changed.

```text
README/RESEARCH ONLY — NOT HUMAN APPROVAL, NOT IMPLEMENTATION AUTHORIZATION

BPLUS_FEASIBILITY_RESEARCH_COMPLETE
TECHNICAL FEASIBILITY: NOT FEASIBLE IN CURRENT PATH LAYOUT; CONDITIONALLY FEASIBLE AFTER PATH/OWNERSHIP REDESIGN (NO PROTOTYPE)
SECURITY DESIGN ADEQUACY: NOT ESTABLISHED
IMPLEMENTATION READINESS: NOT READY
HUMAN APPROVAL: STRICT MODE SELECTED FOR RESEARCH ONLY
FORMAL IMPLEMENTATION AUTHORIZATION: NOT AUTHORIZED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
R-24: PROPOSED / NOT ACCEPTED
M2.1 BASELINE: UNCHANGED
```
