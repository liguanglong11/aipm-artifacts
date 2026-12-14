# B9 Single-Writer Lock Architecture Decision Package

- Phase: **2B — Human Lock Architecture Decision Package**
- Date: 2026-12-14
- Status: **G1_HUMAN_DECISION_PACKAGE_READY**
- Nature: **DECISION INPUT ONLY — NOT APPROVAL / NOT AUTHORIZATION**
- Lock path: **PROPOSAL ONLY — NOT HUMAN APPROVED**
- B9 formal landing: **NOT AUTHORIZED**

> This document prepares Human choices. It does not approve a lock architecture, approve a path, accept a new residual risk, authorize implementation, authorize tests, fill Authorization Request §10, or grant B9 formal landing/A1.1 authority.

## 1. Source baseline and evidence

- G1 technical validation: `B9_SINGLE_WRITER_LOCK_TECHNICAL_VALIDATION.md`
  - fixed commit `0c385e454e5c3430f5ccb57dfa85b899ce75bb2f`
  - 16,375 bytes
  - SHA-256 `f668566e37ce9e99c9169f65e66687ababf5dd154c9e89bc5ecb784171a56569`
  - status `G1_TECHNICAL_VALIDATION_PASS`; **G1 CLOSURE: NOT ACHIEVED**
- Gap-closure plan: `B9_READINESS_GAP_CLOSURE_PLAN.md`
  - fixed commit `397b114d724b75d2fa4043bf3eaa0a689b7b9b6b`
  - 27,203 bytes; SHA-256 `c1763ea8e8e2ca2630f8835516fabab73704460c3ac88b559fbcacb05d8af1bb`
- Final precheck report: `B9_FINAL_AUTHORIZATION_PRECHECK_REPORT.md`
  - fixed commit `b3b39c7d1e131c7831fd076044abadb80e9d65a5`
  - 11,459 bytes; SHA-256 `14bc9d26fd855b9c4863505dd5033e78d503e3d91a00684937e91f689cf39631`
  - judgment **NOT READY**
- Current proposal status: no approved lock path; no B9 lock implementation; no formal lock file created.
- Phase 2B read-only baseline recheck: Git HEAD `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182`, branch `main`, staged empty, tracked diff 6 files / +127 / −64; 18/18 frozen-file hashes; L0/L1/L4 ABSENT; formal lock path ABSENT. This package changed no AIPM file.

Evidence from the fixed G1 validation (not re-tested in 2B):

- cooperative same-path `flock`: second process `EAGAIN`; 0.516 ms; no wait/retry;
- normal close and SIGKILL: kernel releases lock; return `-9` on SIGKILL;
- symlink final-component with `O_NOFOLLOW`: `ELOOP`; hardlink and `..` aliases: same inode, `EAGAIN`;
- **lock-file replacement and parent-directory replacement: lock split demonstrated; old holder alive; new lock acquired** (HIGH residual);
- lock-file content is not authority; external non-cooperative target writes succeed;
- FD dup keeps lock until all descriptors close;
- R-19 remains ACCEPTED (2026-12-14; risk not eliminated); R-23 remains ACCEPTED BY HUMAN — 2026-12-14 with CHATGPT independent content verification (no lock guarantee).

## 2. Threat model and security boundary

### 2.1 Actors and capabilities

- **Cooperative process:** B9 participants that follow this specification and use the same canonical lock path.
- **Same-UID non-cooperative process:** can ignore `flock`, modify lock content, signal/kill B9, write files owned by that UID, and (for a path owned by that UID) unlink/rename/replace lock files or parent directories.
- **Different-UID process:** subject to POSIX permissions and ACLs; cannot be assumed harmless; effective rights depend on directory ownership, ACL allow/deny rules and admin status.
- **root / effective root:** can bypass normal permission checks and modify/terminate user-space coordination. No user-space lock or ACL design can guarantee exclusion against root.
- **OS/kernel compromise:** outside the lock design and outside this decision package's guarantee.
- **Target writer:** a process that writes the B9 target docs directly; a lock file does not protect target files unless write access itself is restricted or mediated.

### 2.2 Core conclusion

No candidate in A–D can guarantee "only this B9 process can ever write the targets" under the full stated actor set. A cooperative lock is **coordination evidence**, not a proof of exclusive write authority. The architecture must:

1. never treat lock existence, content, or acquisition alone as ownership proof;
2. fail closed on lock/path identity mismatch or unavailable authority;
3. keep R-19 and R-23 limitations explicit;
4. if Human requires protection against same-UID non-cooperative path replacement or direct target writes, choose a privilege-separated write authority (Option B+/C) and accept the deployment/ownership costs; this capabilities set is not yet implemented or validated.

### 2.3 Evidence scope and path-component rule

- The G1 tests apply to the **same host, local APFS** data volume and a disposable temporary directory. NFS/SMB or other network filesystems were not tested; no network-filesystem support is claimed.
- Any protected-directory design must protect **every ancestor path component from `/` through the lock directory**, not only the immediate lock directory. A same-UID-writable ancestor can be renamed/redirected and defeats a protected immediate directory.
- POSIX/ACL permissions are UID-based: a same-UID process shares the B9 user's grants. They cannot separate two processes of the same UID; root bypasses both.

### 2.4 Threat table

Legend: **Prevent** = an incompatible operation cannot occur; **Detect** = a hash/path/identity check can observe it; **STOP** = required fail-closed response; **A** = hardened flock; **B+** = protected lock authority with write broker; **C** = dedicated lock service; **D** = other native coordination.

| # | Scenario | Premise | Current A prevents? / detects? | STOP behavior | Residual / Human decision |
| ---: | --- | --- | --- | --- | --- |
| 1 | Cooperative process | Same UID and follows protocol, stable path | **Prevent** (EAGAIN) / n/a | lock unavailable → ABORTED | None for this scope; not a guarantee against non-cooperative actors |
| 2 | Same-UID non-cooperative process | Can ignore lock, replace owned lock path or write owned targets | **No** / optionally detect path identity, not intent | STOP/ABORTED when detected; cannot guarantee detection before write | New lock-split residual; Human accept/reject or choose B+/C |
| 3 | Different-UID process | Non-root different UID; directory/ACL policy applies | **Not generally; may prevent** only if protected ownership/ACL truly denies it; not tested | fail closed on permission/identity failure | Permission policy/ACL evidence; root remains outside |
| 4 | root | Effective root can bypass POSIX/ACL and kill service | **No** / not reliably | Do not claim support; administrative trust boundary | Human must explicitly accept root as trusted/out-of-scope or not authorize |
| 5 | Lock-file replacement | Same UID/root replaces/renames/creates new lock path | **No** / Detect with FD/parent checks; T4 proved split | STOP/ABORTED after detection; old holder may already be split | New risk R-24 candidate; no automatic extension of R-19 |
| 6 | Parent-directory replacement | Same UID/root replaces/renames parent directory | **No** / `fstatat(parent_fd)` alone misses it; parent-path check required | STOP/ABORTED on detected identity mismatch | New risk R-24; B+ needed for ownership separation |
| 7 | symlink / hardlink | Path alias to lock; symlink final component; hardlink same inode | final symlink: reject with `O_NOFOLLOW`; hardlink alias shares same lock; `nlink>1` not yet enforced | reject/normalize; mismatch → ABORTED | Enforce `nlink==1`; test aliases; root/copying still possible |
| 8 | FD dup / inheritance / lifecycle | Same process duplicates FD or passes it across fork/exec | dup holds lock (T7); inheritance can prolong lock after parent exit | `O_CLOEXEC`; no passing; abnormal exit STOP; lock not auto-resumed | FD lifecycle spec must be approved; no stale auto-clean |
| 9 | Crash / SIGKILL / OS restart | Process terminates; lock file persists | kernel releases lock; no content authority | recovering process must read journal and STOP if state unknown; no auto-resume | Kernel release is not permission; persistence/journal still required |
| 10 | Path aliases / canonicalization | Relative path, `..`, different spellings, symlinked parents | canonical path + one inode share lock in tested aliases; parent symlink not tested | canonicalization failure → ABORTED; never use alternate lock path | Must approve exact canonical path and parent resolution; no fallback path |
| 11 | External direct target write | Non-cooperative process writes `docs/...` targets directly | **No**; lock does not protect target files | hash checks may detect later; STOP/BLOCKED | R-19 remains; B+ only across an enforced non-user-writable target/protected write path and authenticated broker policy |
| 12 | Lock service unavailable/failed | C service down, restarted, partitioned, or state lost | A n/a; C must fail closed; no local fallback claiming guarantee | ABORTED/STOP; no fallback; preserve evidence | Service availability/lease/fencing decision; root can terminate service |

## 3. Option A — Hardened `flock`

**Design:** dedicated lock path, current-user-owned directory `0700`, regular lock file `0600`, `O_NOFOLLOW`, `fstat` owner/mode/nlink checks, held FD for entire landing, identity revalidation before phases/final writes, no wait/retry/auto-deletion.

**Strengths:** low deployment cost; no daemon; matches existing AIPM `flock` pattern; cooperative exclusion validated; kernel releases on close/crash.

**Hard limits:** same-UID process owns the directory/file and can replace the lock file or parent directory; root bypasses everything; non-cooperative direct target writes are unconstrained; identity checks are detection, not prevention; test T4 proved lock split.

**A cannot be called "single-writer" against the full threat model.** It is a cooperative coordination primitive with a newly disclosed lock-split residual (proposed R-24). It must not be presented as a proof that B9 owns the only write path.

**Necessary additions if A is considered:** T4/T5 mitigations (parent path check, `nlink==1`, fstat), FD/CLOEXEC spec, explicit new risk acceptance, STOP policy, no fallback. These are not implemented/tested.

## 4. Option B — Protected Directory / Privilege Separation

**Design:** lock object lives in a directory owned by a different trusted principal (for macOS: root/admin-installed directory, restrictive POSIX mode/ACL; or a dedicated service principal). Current B9 user is not the owner of the lock directory/object and cannot unlink/replace it. **Every path component from `/` through that directory must be owned by a trusted principal and not user-writable**; protecting only the immediate directory is insufficient (a writable ancestor can be renamed). If `flock` on a read-only root-owned FD is used, macOS semantics must be verified; otherwise a privileged helper holds the FD.

**What B can establish:** protection of lock file/parent path from ordinary same-UID non-owner replacement (assuming admin/root installation and no effective-root access). **What B alone cannot establish:** protection from root; protection from same-UID direct writes to B9 target files that remain user-owned; protection from B9 user killing its own process; exact write authority. A protected lock path does not equal protected target write capability.

**POSIX and macOS ACLs are UID/group based; an ACL that grants B9 user write access also grants every same-UID process. Neither ACL nor POSIX mode bits constrain root; ACL cannot be claimed to block root. To meet the core "no false unique-write belief", B must be extended to a write broker / protected write path** (written below as **B+**): the separate principal or service is the only writer of the B9 targets, and the B9 client supplies staged content/expected hashes to it. Alternatively targets themselves would need to be owned/protected by the separate principal, with ownership/migration consequences.

**Costs:** admin/root installation; ownership changes; launchd/helper; updates; recovery; audit; operational privilege risks. Not implemented, not validated in Phase 1/2A. Root remains unconstrained; no ACL claim against root.

**Verdict:** the only candidate class with a credible ownership boundary against ordinary same-UID path replacement; **B alone is insufficient for target-write exclusivity; B+ is the recommended strong target, not an approved implementation.**

## 5. Option C — Dedicated Lock Service

**Design:** an independently installed launchd service (root or dedicated principal) is the only authority that grants B9 write leases. Clients authenticate over XPC/Unix socket using audit token/code-signing/entitlement/authorization credential; service holds duplicate-checked lock state, issues one-shot lease/fencing token, records durable evidence. Service failure → STOP; no local fallback.

**What C can establish:** centralized serialization and audit for clients that use it; service can hold the lock independently of client lifetime; structured one-writer lease and fencing if client obeys.

**Hard limits:** a non-cooperative local writer does not need to ask C; direct target writes remain possible unless the service also owns or gates target writes. Same-UID code can connect/impersonate unless peer authentication is real; code-signing copies or replay require credential/audit-token/nonce design. Service crash/restart can lose lease state; durable state/fencing is required. Root can kill/impersonate service. Service unavailable = no fallback.

**Service identity and trust:** root or dedicated service principal; launchd-managed; protected executable/socket path; client peer identity via XPC audit token/code-signing entitlement, not UID alone. Same-UID clients may be indistinguishable without a real authorization credential/design; code-signing alone does not create per-process secrecy.
- **Single instance:** launchd `KeepAlive` plus protected state; a duplicate instance must fail before granting leases.
- **Leases/fencing:** durable one-shot lease and monotonic fence; expiry/renewal; clients must verify fence before every final write; if clients write targets directly, fencing cannot be enforced.
- **Replay/duplicate:** bind run/change/layer/expected hashes to a nonce/idempotency key; reject replay/duplicate requests; retain audit evidence.
- **Crash/restart:** durable lease state; lost state → STOP all clients, no double grant; service unavailable → STOP; no fallback to A claiming same guarantee.
- **Costs:** daemon install/update, IPC protocol, key/code-signing, audit, lease/fencing, crash recovery, new single point of failure. This is a major product change, not validated here.

**Verdict:** useful if centralized lease/fencing is desired; **C-only is not sufficient for the full threat model**, and is not recommended as a near-term path. It can supply the service mechanics for B+.

## 6. Option D — Alternative Native Mechanisms

| Mechanism | What it is | Why it is not a security upgrade |
| --- | --- | --- |
| `O_EXLOCK` / `open` exclusive | macOS/BSD atomic exclusive flock at open | Same advisory `flock` semantics; no protection from same-UID/root replacement or non-cooperative writers; not a security boundary |
| `fcntl` record locks (`F_SETLK`) | Advisory byte-range locking | Per-process/close semantics, still advisory; not enforced against non-cooperative writers |
| POSIX named semaphore | Kernel/user-space named semaphore | Named object persistence and crash cleanup are not a safety boundary; no general owner-revocation for the B9 path |
| `O_CREAT｜O_EXCL` / `mkdir` lock | Atomic creation | Crash leaves stale object; no automatic release; cleanup creates destructive race |
| SQLite `BEGIN EXCLUSIVE` / SQLite file lock | SQLite connection serialization | Only cooperating SQLite clients; ignores arbitrary file writers; not a docs landing lock |
| `NSFileCoordinator`/XPC-like coordination | Cooperative platform coordination | Not a global enforcement mechanism; non-participants ignore it; service-based Option C if made authoritative |

**Verdict:** D is not recommended as a substitute for A–C. Name alone ("exclusive lock") does not create permission isolation or constrain non-cooperative processes.

## 7. Comparison matrix

| Option | Prevents cooperative same-path | Blocks same-UID path replacement? | Blocks root? | Controls direct target writes? | New infrastructure | Recommendation |
| --- | --- | --- | --- | --- | --- | --- |
| A hardened flock | Yes | **No** (detect only) | **No** | **No** | Low | Only cooperative fallback with new residual |
| B protected lock directory | Yes | Yes for ordinary same-UID **only if every ancestor and object are protected from that UID** | **No** | **No** (locks only) | Medium/high | Needed for strong target when combined with write broker (B+) |
| B+ protected lock + write broker | Yes | Conditional: all ancestors/object protected from serving UID and service/client auth works | **No** | **Conditional only**: all target writes enforced through a non-user-writable protected path **and** broker authenticates caller/operation/replay; not established | High | **Preferred target for strict threat model — not implemented/validated** |
| C dedicated lock service | Yes for clients | If service/path owned by separate principal | **No** | Only if service performs/controls writes | High | Not C-only; may provide B+ mechanics |
| D other native mechanisms | Often | No | **No** | No | Varies | **Not recommended as security boundary** |

## 8. Recommended architecture (decision proposal, not approved)

### 8.1 Preferred: B+ — protected lock authority plus protected write path

For the stated full threat model, **no option A–D as currently described is sufficient**. The preferred target is **B+**:

- separate principal (root-installed or dedicated service account) owns the lock directory/object **and every ancestor from `/` to it is trusted and not user-writable**;
- the same authority is the only principal allowed to install B9 target files through an enforced non-user-writable write path; **any same-UID client can invoke a broker if its authorization/credential policy accepts it** — peer identity, code-signing/audit-token, one-shot nonce, and replay resistance must be designed and validated;
- B9 user is a client; it submits staged bytes + expected hash + change/layer/operation identity;
- authority holds the exclusive lock FD, validates identity, performs/permits final writes, writes evidence; client cannot bypass via direct path;
- root remains explicitly outside the guarantee; no claim against effective root.

**This is a new architecture, not an implementation.** It would require a formal change scope, threat review, code, privilege model, tests, deployment/upgrade/recovery design and Human approval. **B9 remains NOT READY until such work is complete.**

### 8.2 Second: Option A only under a narrowed threat model

If Human explicitly narrows the threat model to cooperative same-path processes and **accepts the new lock-split residual (new risk record; not R-19 automatically)**, A may be the lowest-cost interim architecture. It cannot satisfy the statement "all local processes may ignore the lock"; it must continue to report R-19/R-23 and the new lock-split risk.

**Not recommended:** C-only as a lock coordinator without target-write protection, D, or any claim that A/B locks prevent root or non-cooperative target writes.

### 8.3 Required lifecycle / verification for any chosen architecture

1. **After Human final authorization** (still blank), before any staging/doc mutation: acquire authority/lock; lock failure → ABORTED, no wait/retry.
2. Verify canonical path, parent directory identity/ownership/mode, lock object regular file, owner, `0600`/`0700`, `nlink==1`; `O_NOFOLLOW`; hold FD with `O_CLOEXEC`.
3. Hold lock throughout; no release/reacquire per layer. A service lease has an explicit fence; no fallback to A if service unavailable.
4. Before each B9 phase and every final write: parent-path and lock-object identity revalidation; any mismatch → STOP/BLOCKED; no write. The G1 T4 parent-directory replacement must be handled by a parent-path check, not only `fstatat(parent_fd, ...)`.
5. Before no-replace/replace: final same-FD temp reread/hash == `expected_post_hash`; any failure → STOP/BLOCKED and no final write (CREATE no-replace or UPDATE `os.replace`).
6. After writes: final parent fsync, final hash, evidence, verified journal; only then completion.
7. Crash/SIGKILL/restart: kernel/service releases lease per semantics; lock file content is never ownership proof. Recovery reads journal and existing evidence; no auto-resume, no auto stale deletion, no automatic retry. Human decides continuation.
8. No guarantee against same-UID/root/non-cooperative direct target writes; a new risk register entry (proposed `R-24` lock split) or B+ write authority is required. R-19/R-23 are not automatically extended.

### 8.4 R-19 / R-23 / new risk

- R-19 remains accepted only for cooperative flock, external writer and UPDATE hash/replace TOCTOU; does not cover path replacement/parent-directory lock split.
- R-23 remains accepted with its human/detection limits; lock changes do not mitigate temp-content modification.
- **New risk, proposed ID `R-24` (name: lock path/parent replacement → lock split; unaccepted):** same UID/root replacing lock path/parent can make a second process acquire; old holder may still write. Needs explicit risk registration and separate Human accept/reject decision; do not auto-extend R-19.
- Any B+ service/write-broker introduces its own risks (privilege, IPC auth, availability, stale leases) requiring separate review.

## 9. Human Decision Matrix

Default for every undecided item: **no implementation, no path approval, no formal landing; stop/fail closed.** Decisions are separate; no single "approve lock" bundle.

| ID | Decision question | Options | Security impact | Ops cost | Residual | Recommended | No-decision default |
| --- | --- | --- | --- | --- | --- | --- | --- |
| G1-D01 | Which architecture is the target? | A / B / B+ / C / D | A cooperative only; B+ can protect lock+write path (not root); C alone insufficient; D not a boundary | A low; B/B+ high; C high; D varies | lock split/R19/R23; B+ new risks | **B+ for strict threat; A only if narrowed + new residual** | NOT READY; no implementation |
| G1-D02 | Exact canonical lock path | `$HOME/Library/Application Support/AIPM/locks/B9_FORMAL_LANDING.lock` (A proposal) / root-owned path / service-managed path | User-owned path replaceable by same UID; root-owned path blocks ordinary same UID | Admin installation; ownership migration | Path replacement/root | **Decide only after architecture; do not approve user-owned A path as strong** | no path approved |
| G1-D03 | Permission/directory protection | user-owned `0700/0600`; separate-principal root-owned with all ancestors protected; ACL-only; no protection | ACL/POSIX grants are shared by all same-UID processes; cannot block owner/root; root bypasses | Medium/high | ACL owner/root bypass | **Separate owner + verified POSIX/ACL; B+ write protection** | no access claimed |
| G1-D04 | FD lifecycle and identity checks | full spec (CLOEXEC, fstat, nlink, parent path, phase revalidation); partial; none | Partial/none preserves split and FD inheritance risks | Low/medium | undetected replacement | **Full spec; approve after tests** | no implementation |
| G1-D05 | Lock-split residual (new R-24) | accept / reject / require B+ / defer | Accepting allows A with HIGH residual; reject blocks A | none/architecture | same UID/root path split | **Reject for strict threat; if A chosen, explicit R-24 acceptance** | block/no formal landing |
| G1-D06 | Implementation authorization for lock | authorize / not authorize / defer | Only after D01–D05; no implementation now | code/test/ops | new service/privilege risks | **Not authorized in Phase 2B** | no implementation |
| G1-D07 | Testing authorization | authorize future tests / none / defer | Need two-process, SIGKILL, replacement, parent, fd, root/noncooperative tests | test environment | tests cannot prove root security | **Authorize only after arch decisions; not now** | no tests beyond isolated G1 evidence |
| G1-D08 | New risk registration/extension | new R-24 / extend R-19 explicitly / no register | Must not silently extend R-19 | governance | missing risk ownership | **New R-24 registration, pending Human decision** | R-19/R-23 not expanded |
| G1-D09 | Final B9 Human write authorization (§10) | authorize / decline / defer | Only after architecture + closure; not this package | n/a | authority remaining Human | **Defer; §10 remains blank** | NOT AUTHORIZED |
| G1-D10 | Root threat disposition | trusted admin / out-of-scope / require system-level controls | Root can bypass all A–D; must be explicit | system/admin controls | root remains | **Explicitly decide; no guarantee claimed** | no formal landing |
| G1-D11 | Canonical path and alias policy | one canonical path + parent identity / alias tolerance / no policy | Aliases/parent symlinks can split locks | low/medium | alias ambiguity | **one canonical path + parent path check; no alternate fallback** | fail closed |
| G1-D12 | Acquisition/failure policy | `flock(LOCK_EX｜LOCK_NB)` + no wait/no retry/no auto stale deletion / wait-retry / auto cleanup | Waiting can hide ownership uncertainty; cleanup can delete active locks | low | stale lock content/process | **No wait, no retry, no auto deletion; ABORTED** | no lock use |
| G1-D13 | Filesystem/scope precondition | same-host local APFS only / require NFS-SMB validation / no filesystem claim | Network FS flock semantics not tested; local-only scope excludes network writers | low/medium | untested FS behavior | **Local APFS only; fail/ABORT on other FS; no network claim** | no lock use |
| G1-D14 | Holder lifetime/release/STOP | after Human auth before staging; hold through verified completion; release after recorded STOP / per-layer release / auto resume | Per-layer release or auto resume can create split/unsafe retry | low/medium | crash recovery/ownership | **Single hold; no per-layer release; no auto resume; release only after evidence** | no implementation |
| G1-D15 | B+/C broker authorization policy (if chosen) | authenticated caller+operation with nonce/replay resistance / UID-only / no policy | UID-only lets any same-UID process request writes; no policy leaves B+ claim unsupported | high (design/code/deployment) | same-UID impersonation, replay, service availability | **Require explicit policy and tests; not designed/validated** | no B+/C implementation |

## 10. Unresolved questions / conditions

- Can B+ be installed as a root-owned/dedicated-principal authority without harming target ownership/developer workflow?
- Will Human accept root as an explicit trust boundary (no local mechanism can guarantee against root)?
- Will Human require direct target-write exclusion, and therefore a write broker, or only lock-path coordination?
- What exact ownership/mode/ACL policy is approved for the lock path and targets?
- Can a root-owned lock FD be held read-only via macOS `flock`, or is a helper required? (not verified)
- How are XPC/IPC peer identity, code signing, replay/nonce, leases/fencing, and service failure defined for C/B+? (not designed/implemented)
- How is R-24 registered, accepted or rejected? No acceptance exists.
- How will implementation and test scope be separately authorized? §10 remains blank.

## 11. Recommendation summary

1. **Do not present Option A as sufficient for the stated same-UID/root/non-cooperative threat model.** G1 technical PASS is only cooperative evidence; G1 closure is NOT achieved.
2. For strict threat requirements, target **B+ (protected lock authority + protected write broker)**; root remains outside; it is not implemented or validated.
3. If Human explicitly narrows the threat model and accepts a new lock-split risk, **A hardened flock** remains the low-cost cooperative fallback; it still does not prevent same-UID/root direct writes and requires separate R-24 acceptance.
4. **C-only and D are not recommended as security substitutes**; C may provide mechanics for B+.
5. All decisions remain with Human; no path approval, no implementation authorization, no formal landing.

## 12. Evidence, self-review, and independent red team

- Evidence base: fixed G1 validation report at commit `0c385e...`; gap-closure plan `397b...`; precheck report `b3b39...`; current Git/protected baseline unchanged.
- No new implementation or lock test was run in Phase 2B; this is threat-model architecture analysis and decision preparation.
- Self-review: DSH lead checked source hashes, scope, decision labels, and no-approval boundaries.
- Independent read-only review: DSH subagent `b9-lock-architecture-redteam` reviewed this draft; initial findings were missing acquisition/scope/lifetime decisions, incomplete ancestor-path protection, and an overbroad B+ target-write claim. After correction, the subagent rechecked and returned **NO_BLOCKING_FINDINGS**. This record line was added after that recheck; it changes no substantive finding.
- Publication metadata (commit, bytes, SHA-256, HTTP status/type/length, byte-for-byte verification) is supplied in the external delivery receipt; this file cannot self-contain its own SHA-256.

```text
G1_HUMAN_DECISION_PACKAGE_READY
G1 CLOSURE: NOT ACHIEVED
LOCK ARCHITECTURE: NOT APPROVED
LOCK PATH: NOT APPROVED
LOCK IMPLEMENTATION: NOT AUTHORIZED
B9 FORMAL LANDING: NOT AUTHORIZED
A1.1: NOT AUTHORIZED
R-19: ACCEPTED（2026-12-14；风险未消除）
R-23: ACCEPTED BY HUMAN — 2026-12-14
M2.1 BASELINE: UNCHANGED
```
