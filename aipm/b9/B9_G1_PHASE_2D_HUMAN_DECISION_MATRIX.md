# B9 G1 Phase 2D — Human Decision Matrix

- Phase: **2D — B+ Architecture Decision Readiness**
- Date: 2026-12-14
- Nature: **HUMAN DECISION PREPARATION ONLY**
- Status: **BPLUS_ARCHITECTURE_DECISION_READY**
- B+ architecture: **RESEARCH / PROPOSAL ONLY — NOT APPROVED**
- G1: **CLOSURE NOT ACHIEVED**; B9: **NOT READY / NOT AUTHORIZED**; A1.1: **NOT AUTHORIZED**
- R-24: **PROPOSED / NOT ACCEPTED**; M2.1 baseline: **UNCHANGED**

> This matrix decomposes decisions; it does not make them. No-decision default for every item is **no architecture approval, no implementation, no formal landing; fail closed**. Any “recommended” entry is a technical recommendation for Human consideration, not approval.

## 0. Decision scope and constraints

Human has selected only strict / B+ research. Current constraints:

- B+ architecture, prototype, privileged service, path/ownership migration, permission changes and implementation are **not approved**.
- No new risks, including R-24, are accepted.
- B9 Formal Landing and A1.1 are **NOT AUTHORIZED**.
- Authorization Request §10 is **blank**.
- Human may decide **NO-GO / stop B+**; Strict Mode selection is not a commitment to implement B+.

## 1. Decision matrix

| ID | Decision question | Recommended option | Alternatives | Security benefit | Cost / impact | Unresolved risk | No-decision default |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **2D-D01** | Which B+ architecture family should be continued? | **B+ Split Store (conditional research/prototype only)** — broker-owned protected formal store; user workspace remains drafts | B+ Full (protect existing docs tree); B+ Minimal (scoped broker); Hardened flock control; No B+ | Split Store avoids reowning entire docs tree; only protected store needs write isolation; still requires real auth and store | New privileged service, formal path mapping, separate authority; no prototype | Security design not established; target path/authority change; auth/recovery/audit unresolved | no architecture approved; no implementation; B9 remains not ready |
| **2D-D02** | What is the authoritative target path? | **A broker-owned protected store path outside the user home**, with a formally approved mapping for B9 L0–L4; exact path TBD | Keep `docs/...` with chown docs; new protected directory under home; whole docs tree; no B+ | Path outside user-writable ancestors is necessary for write isolation | Path change requires formal governance/authorization; Git/editor/tool integration changes | Current approved paths are under `/Users/wang`; user-owned home means current layout cannot protect; exact path not chosen | current B9 paths remain unchanged; B+ not usable as strict; no formal write |
| **2D-D03** | Ownership model for lock, store and targets? | **Dedicated trust principal owns store/lock/audit; B9 user has read-only/no write** | User-owned `0700/0600` (A); root-owned; group-owned via ACL; mixed ownership | Only different ownership creates same-UID write boundary; ACL alone cannot distinguish same UID | Account/store creation, ownership migration, upgrades | Root/admin bypass; ACL permission semantics; all ancestors; migration/open FDs | no ownership change; no strict boundary |
| **2D-D04** | Which privileged principal? | **Dedicated non-login system account** (example `_aipm_b9`) owning only B9 store; root admin only install/update | root-owned service; user-level service; existing admin user; launchd helper as root on demand | Least runtime privilege that can own protected store | System account provisioning; root/admin install/update; account compromise | Account compromise; peer auth; no implementation/test | no principal approved; no service |
| **2D-D05** | Broker deployment model? | **launchd LaunchDaemon running as dedicated system account**, code-signed, admin-installed; on-demand service | root LaunchDaemon; privileged helper; user LaunchAgent; SMAppService/sandboxed extension | Launchd lifecycle/restart; daemon independently owns store; user cannot modify root-owned service | Installer/upgrade/uninstall; signing; service availability; cross-platform | launchd/XPC availability; old service/version; no prototype | no service implementation; no install |
| **2D-D06** | Caller authentication approach? | **Layered: verified peer identity + code requirement + operation-level Human grant**; exact platform APIs to be validated | UID only; code signing only; entitlement only; audit token only | UID/signature alone allow same-UID/identical client; layered grant can bind intent | Significant design/code/API verification; XPC audit token semantics need per-OS test | Same-UID impersonation; signed-copy; audit token availability; no verified auth chain | no broker; all requests rejected |
| **2D-D07** | Human authorization mechanism? | **Immutable canonical authorization envelope bound to exact request and consumed once; Human approval through a trusted, verified UI/credential** (implementation unspecified) | §10 as implementation token; static secret; plain prompt; code-signature only | Binds Change ID/request/target/operation/pre+post hashes/expiry/nonce to Human decision | Needs secure issuance/display/storage; Touch ID/Secure Enclave or out-of-band grant not validated | No approved mechanism; §10 blank; malicious same-UID can invoke signed clients | no final B9 authorization; no operation grant |
| **2D-D08** | One-shot/replay/idempotency policy? | **Durable one-shot request ID + nonce + idempotency key; atomic consume; no replay; stale/duplicate rejected** | Reusable token; TTL-only; no idempotency; client-supplied nonce only | Prevents duplicate/replay; at-most-once semantics | Durable protected ledger; crash ambiguity; complexity | Exactly-once impossible on crash; need UNKNOWN/PARTIAL semantics; not implemented | no execution; duplicate rejection assumed |
| **2D-D09** | Fencing/lease/concurrency design? | **Durable monotonic epoch/sequence + one active op; fences requests within a correct Broker; stale Broker/child requires root/admin Broker-UID quiescence gate; no lease fallback** | In-memory lock; lease-only; OS flock; no fence | Fences requests within current Broker; stale same-principal Broker/child/FD cannot be stopped by token—requires verified quiescence; lease alone is not target permission isolation | Protected state, recovery, persistent journals; version coordination | Stale Broker/child/FD with same store-write permission; quiescence unverified; crash/reboot; lease not permission | no broker write; no fallback to flock |
| **2D-D10** | Audit/evidence integrity? | **Broker-only append-only protected audit + hash chain + fsync + rotated backups + independent anchor where available** | Client-writable log; unsigned flat log; no audit; hash chain alone | Detects ordinary client tamper; root rewrite cannot be prevented by chain | Storage/rotation/backup; external anchor design; recovery; logs may leak | Hash chain does not stop root; admin can rewrite; loss of anchor; no implementation | no audit guarantee; no formal write |
| **2D-D11** | Recovery protocol after crash/restart? | **Durable protected journal; reload state; unknown/partial → STOP/BLOCKED; at-most-once; no auto retry; explicit Human continuation; root/admin Broker-UID quiescence before new generation** | Auto-resume; auto retry; lease expiration re-grant; in-memory state | Avoids duplicate writes and ambiguous continuation | Complex transaction recovery; admin/Human effort; service downtime | Crash between consume/write/result; audit consistency; old FD/old service; no prototype | STOP/BLOCKED; no auto resume |
| **2D-D12** | Admin/root trust boundary? | **Explicitly treat admin/root as trusted but outside B+ defense; root can break B+** | Claim root resistance; enforce root restriction; no trust decision | Avoids false security claim | Administrative policy/audit may still be needed | Root can chown/kill/modify; SIP does not protect user docs; current UID admin group | no claim of root resistance; no formal write |
| **2D-D13** | Migration strategy from current docs paths? | **Formal maintenance/quiescence window; no writer; open-FD/hardlink/alias verification; migrate/verify; no old path authority** | In-place chown/chmod live; copy without quiescence; symlink current path; incremental migration | Prevents old open FDs/hardlinks and writers from bypassing new boundary | Downtime; verification tooling; user/admin coordination; rollback data | Open writable FDs survive chmod/chown; cannot prove absence → STOP; no implemented audit | no migration; current layout remains not feasible for B+ |
| **2D-D14** | Rollback strategy? | **Explicit rollback from protected store/backup with hashes, audit and Human decision; no auto-rollback to user-writable authority** | Automatic restore; overwrite current; delete store; leave old path authoritative | Preserves evidence and avoids accidentally re-opening write bypass | Recovery validation; availability; admin action | Partial commit, backup mismatch, stale paths; no implementation | no rollback/auto-restore; BLOCKED pending Human |
| **2D-D15** | R-24 and new B+ risks? | **Register new risks separately; do not extend R-19/R-23; no acceptance in Phase 2D; R-24 remains PROPOSED** | Extend R-19; declare no risk; accept R-24 now | Keeps lock-split and B+ privilege/auth risks visible | Governance/risk register maintenance; Human decisions | Risk IDs/owners not assigned; no acceptance; B+ adds service/auth/audit risks | no risk acceptance; no implementation |
| **2D-D16** | Cross-platform/product strategy? | **B+ Split Store as optional strict mode on macOS; separate OS-specific design before Windows/Linux claims** | Require uniform cross-platform B+; macOS-only product; no B+ | Avoids claiming unsupported cross-platform equivalence | Local-first product complexity; Linux/Windows service/ownership designs absent | Current product targets macOS and Linux; Windows future; no equivalent mechanisms evaluated | no cross-platform guarantee; current B9 still not ready |
| **2D-D17** | Is further B+ investment worthwhile? | **CONDITIONAL GO for bounded architecture/prototype research only, if Human accepts privileged service + path migration; NO-GO for implementation now** | GO to implement; NO-GO/stop B+; unconditional continue | Focused prototype can validate architecture before costly product change | Security engineering, admin/service and migration cost high | feasibility not proven; cost high for indie/small team; no measured effort | stop/no implementation; B9 remains NOT READY |
| **2D-D18** | Final B9 Human write authorization (§10)? | **Leave blank; not part of 2D; only after architecture, security adequacy and implementation readiness are separately established** | authorize now; decline; defer | Prevents architecture research from becoming authorization | none; Human authority only | §10 remains blank; Human decision pending | NOT AUTHORIZED |

## 2. Key choices that must remain separate

Do not combine these into one “approve B+” decision:

1. B+ architecture and target path;
2. ownership/protected store;
3. privileged principal/deployment/service;
4. caller authentication and Human authorization mechanism;
5. one-shot/replay/fencing;
6. audit/recovery design;
7. root/admin trust boundary;
8. migration/rollback;
9. R-24 and new risk acceptance;
10. cross-platform/product scope;
11. whether to invest in research/prototype;
12. final B9 Human write authorization §10.

## 3. Recommended immediate Human decision (for discussion only)

The minimum coherent **research continuation package** is:

- **2D-D01:** continue **B+ Split Store** research (not B+ Full; not advisory flock);
- **2D-D02/D03/D04/D05:** choose a protected store path, dedicated system account, and launchd deployment concept for a bounded prototype;
- **2D-D06/D07/D08/D09/D10/D11:** require a validated Human-intent grant, one-shot/replay, fencing, audit and recovery design before prototype final writes;
- **2D-D13/D14:** require a formal quiescent migration/rollback plan; no live chown/chmod;
- **2D-D12/D15/D16:** explicitly decide root trust, risk registration (R-24/other), and cross-platform scope;
- **2D-D17:** CONDITIONAL GO for research/prototype only if above conditions are acceptable; **2D-D18 must remain blank.**

**This is a recommendation for Human debate, not an approval. If Human does not accept the privileged service, formal path change, or security burden, NO-GO is a legitimate outcome and the current B9 strict-mode path remains blocked.**

## 4. Defaults and stop conditions

- No decision → **no B+ implementation; no path/ownership change; no service; no formal landing; fail closed.**
- Any unresolved target write isolation, same-UID auth, replay/fencing, migration/open-FD verification, audit or recovery property → **STOP/BLOCKED**; do not downgrade B+ to B+ Lite/Hardened flock and call it strict.
- R-19/R-23 remain unchanged and are not extended by this matrix; R-24 remains **PROPOSED / NOT ACCEPTED**.
- This matrix does not fill §10, does not authorize A1.1, and does not change M2.1 baseline.

## 5. Status

```text
HUMAN DECISION READINESS: PASS (DECISION MATERIALS ONLY)
BPLUS_ARCHITECTURE_DECISION_READY

B+ ARCHITECTURE: RESEARCH / PROPOSAL ONLY — NOT APPROVED
B+ IMPLEMENTATION: NOT AUTHORIZED
HUMAN APPROVAL: NOT GRANTED
FORMAL IMPLEMENTATION AUTHORIZATION: NOT AUTHORIZED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
R-24: PROPOSED / NOT ACCEPTED
M2.1 BASELINE: UNCHANGED
```
