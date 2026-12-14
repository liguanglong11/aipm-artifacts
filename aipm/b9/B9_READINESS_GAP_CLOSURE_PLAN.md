# B9 Readiness Gap Closure Plan

- Phase: **1 — Blocker Decomposition & Closure Plan**
- Date: 2026-12-14
- Nature: **PREP ONLY / READ-ONLY ANALYSIS / NOT AUTHORIZED**
- Plan status: **GAP_CLOSURE_PLAN_READY**
- Current B9 formal authorization state: **NOT READY / NOT AUTHORIZED**

> This plan is a proposal. It does not approve a lock path, fill Authorization Request §10, accept any residual risk, modify any protected artifact, or authorize B9 formal landing or A1.1.

## 0. Baseline and source

Source precheck report:

- `aipm/b9/B9_FINAL_AUTHORIZATION_PRECHECK_REPORT.md`
- commit `b3b39c7d1e131c7831fd076044abadb80e9d65a5`
- 11,459 bytes
- SHA-256 `14bc9d26fd855b9c4863505dd5033e78d503e3d91a00684937e91f689cf39631`
- Judgment: **NOT READY**

Source fixed versions (from the report and re-fetched for this plan):

| Artifact | Fixed commit | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| R23_HUMAN_RISK_ACCEPTANCE_RECORD.md | `ea66938376498fd6757a32cb3d7bb036aba8c3fd` | 2,967 | `bd9b18e0800ea1e4a4a2b572de94c6ec844d90ab7a40fb049aae3222c4c63928` |
| B9_FORMAL_LANDING_AUTHORIZATION_PACKAGE.md | `2a6102c8788ae968153c188a342f1d755ed32916` | 13,096 | `4741df8488d802a374b20d7b3fc3f053377161a1a3381b5ce18a55c98256136c` |
| B9_FORMAL_LANDING_PRECHECK_MATRIX.md | `623eb3e6c954069fdcf97c299fc031b865a0be3a` | 9,003 | `52c0f02b21456b5fe938402322dc663f084bc27e22f71fa7839b8bf658ecb424` |
| B9_FORMAL_LANDING_STOP_AND_RECOVERY_PLAN.md | `d7b85b17be0bbb1fd2de7e8164aa1d27ca19a986` | 13,360 | `aafc57168804aab6b0645ac6e965f278b5861fdbad4d787f2632b5d1c95ef567` |
| B9_FORMAL_LANDING_EXECUTION_PLAN.md | `9bf0f139b9c157268a3f5510e15f48f555c74ab7` | 15,038 | `28c278a0f6beb88bc13558dda389b3cc3ecff01b07b82f458120b3f741e1aa4d` |
| B9_AUTHORIZATION_PACKAGE_FINAL_REPORT.md | `8660ab25c4df5da035b90aafc4127df29a89a741` | 12,593 | `f63b6b7976040c8a9602a7dbc64906981ec4bd1e5ec66c932c1020802533fb0b` |
| B9_FINAL_FORMAL_LANDING_AUTHORIZATION_REQUEST.md | `73a7b97b3915d6c416dcf8b0b7a5e86d22d6456a` | 17,393 | `f0edb89e79e57995dd67d1e130716f4bac9475c8fbd3fe77b831f1e03a99a823` |

Current baseline facts:

- R-19: **ACCEPTED（2026-12-14；风险未消除）**.
- R-23: **ACCEPTED BY HUMAN — 2026-12-14**; verification **CHATGPT INDEPENDENT CONTENT VERIFICATION PASS — 2026-12-14**.
- Overall Formal Landing Precheck: **FAIL — FINAL B9 WRITE AUTHORIZATION NOT GRANTED; OTHER REQUIRED CHECKS INCOMPLETE**.
- Authorization Request §10: **blank; no final B9 write authorization**.
- Git HEAD `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182`; branch `main`; staged empty; tracked diff 6 files / +127 / −64; 18/18 freeze hashes; L0/L1/L4 ABSENT; L2/L3 at expected pre-hashes.
- This Phase 1 did not alter any checked object or protected file.

## 1. G1 — Single-Writer Lock

### 1.1 Original requirement and current state

- Execution Plan §2 (stage 0) says: “获取单写者锁（建议路径待批准）；失败 → `ABORTED`。”
- STOP/Recovery Plan and Request require a single-writer lock and treat lock conflict as STOP/BLOCKED.
- Current state: **no approved lock path, no implementation evidence, no two-process test evidence, no crash-release evidence**.
- R-19 already records Human acceptance of the cooperative `flock` + external-writer + hash/replace TOCTOU risk. That acceptance is not a lock-path approval and does not prove a lock has been obtained.

### 1.2 Existing mechanism and scope

- The AIPM service/DB protocol has `legacy_lock = home/aipm.lock` and `db_lock = <db>.lock`, acquired in legacy → db order with `flock`; `doctor` is described as not taking locks in ISOLATION 1.0.2 §2.
- That is a **database/service lock protocol**. It is not a lock for B9 document landing and cannot be cited as evidence that B9 has an approved single-writer lock.
- B9 landing also needs a dedicated lock: its target files are document paths under `docs/`, not SQLite database files. Reusing the DB lock path would conflate scopes.

### 1.3 Option comparison

| Option | Atomic acquisition | Multi-process exclusion | Crash behavior | Stale-lock handling | macOS | External writer | Assessment |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Dedicated lock file + `flock(LOCK_EX｜LOCK_NB)` on an open FD | Lock acquisition after open is atomic at kernel lock layer | Yes, cooperating processes using same canonical file | Kernel releases on close/process termination; lock file remains non-authoritative | No destructive stale-file cleanup; content is diagnostic only | Supported; existing AIPM pattern | Advisory only; non-cooperating writers ignored | **Recommended** |
| `open(..., O_CREAT｜O_RDWR｜O_EXLOCK｜O_NONBLOCK)` | Atomic exclusive lock at open | Yes for cooperating processes | Kernel releases on close/process termination | Lock file remains; no stale content authority | macOS/BSD-specific; not Linux-portable | Advisory only | Viable alternative; not recommended for this phase because it adds macOS-specific API surface and needs new implementation evidence |
| `O_CREAT｜O_EXCL` lock file or `mkdir` lock directory | Creation is atomic | Yes only while file/dir exists | Crash leaves stale object | Requires unsafe/manual stale cleanup or lease logic | Portable | Advisory only | Not recommended: abnormal exit ambiguity and stale deletion risk |
| No lock; rely only on hash checks | No | No | N/A | N/A | N/A | No protection | Rejected: does not provide single-writer coordination |

### 1.4 Recommended design (PROPOSAL ONLY — not approved)

- **Primitive:** dedicated cooperating `flock` exclusive, non-blocking lock, held on an open FD (same OS behavior already used by AIPM; implementation wrapper to be reviewed).
- **Proposed path (Human approval required):** `$HOME/Library/Application Support/AIPM/locks/B9_FORMAL_LANDING.lock`.
  - Canonical absolute path; resolve symlinks before comparison; reject a path alias/alternate file that could split the lock.
- **Directory/file:** parent directory owned by the current OS user, mode `0700`; lock file mode `0600`; no symlink; local filesystem only (APFS expected; no SMB/NFS/network-volume claim).
- **Lifetime:** acquire after Human final write authorization and before any B9 staging/document mutation; hold across the complete landing sequence; release only after all normal completion evidence or after a STOP decision has recorded the evidence. Do not release and reacquire per layer.
- **Failure:** lock unavailable → `ABORTED`; no waiting loop, no automatic retry, no automatic deletion of the lock file. If the process crashes, the kernel releases the lock; recovery still depends on journal/evidence and must not auto-resume.
- **Authority:** kernel lock state, not lockfile contents. PID/process/change_id/time content is diagnostic only.
- **Non-cooperative writers:** the lock does not stop any process that ignores it, any same-user/root process, or direct writes. R-19 remains accepted only as residual risk; R-23 remains a separate temp-content residual.

### 1.5 Relationship to R-19 / R-23

- R-19: cooperative flock, external writers, UPDATE hash/replace TOCTOU. A dedicated B9 lock **does not eliminate** R-19. The recommended lock is cooperative and advisory; no new claim of absolute exclusion.
- R-23: temp content may change after hashing. A lock **does not mitigate** R-23's same-user/root temp-content risk; same-FD reread and final hash remain detection measures only.
- This plan does not change R-19/R-23 or treat their acceptance as authorization.

### 1.6 Human approval required

Human must approve before implementation/use:

1. exact canonical lock path;
2. primitive `flock` and non-blocking/no-wait policy;
3. owner/mode requirements and local-filesystem precondition;
4. holder lifetime and release/STOP behavior;
5. acknowledgement that it is cooperative only and does not close R-19/R-23.

### 1.7 Closure evidence / completion criteria

- Human decision record naming the exact path and scope;
- reviewed helper implementation (not part of this plan publication);
- actual macOS test evidence: two local processes on same path → one holds, second gets lock failure; SIGKILL/close → kernel releases; canonical path/symlink tests; lock unavailable → ABORTED without retry;
- external-writer test records the advisory limitation, not a false exclusion claim;
- B9 Execution/Precheck/Request updated in a separate authorized change, with new fixed hashes;
- no claim that the lock eliminates R-19/R-23.

## 2. G2 — D14 / D16 / D17 / HDC-6

Important distinction: HDC-1…5 remain approved. HDC-6 is DEFERRED. Those approvals do **not** close D14/D16/D17/HDC-6's remaining evidence or formal-revision gaps.

### 2.1 D14 — macOS ACL actual verification

| Field | Content |
| --- | --- |
| Source | ADR-064 candidate D14 / HDC-4; Request §9; Final Report §9; Authorization Package §6 |
| Original requirement | Parent directory must be owned by current user or explicitly allowlisted trusted principal; reject unauthorized write/delete/replace via POSIX/ACL; no allowlist/ambiguous identity → fail closed; no implicit root/admin trust; no auto chmod/chown/ACL change |
| Current status | Policy **HUMAN APPROVED (HDC-4)**; **actual macOS ACL verification not completed** |
| Missing evidence | Real macOS tests of allowlist identity resolution via Directory Service/ACL; allowed vs unauthorized principals; write/delete/replace cases; no allowlist fail-closed; ambiguous ACL fail-closed; no reliance on POSIX-only check |
| Dependencies | macOS test host; implementation of ACL adapter/policy; stable principal-ID allowlist supplied by Human; test fixtures |
| Closure steps | Implement controlled ACL evaluation; produce reproducible test matrix; record commands/OS/filesystem/principals/outcomes; have results reviewed; if a residual remains, present a separate explicit risk decision (do not assume acceptance) |
| Human decision | Confirm the allowlist/trusted principal policy execution assumptions and accept the verification evidence; explicit decision required if any residual remains |
| Baseline impact | Evidence-only if no policy change. Any ADR policy change or new freeze input must go through formal change; do not silently alter M2.1 baseline |

### 2.2 D16 — ADR-065 / ISOLATION doctor formal revision

| Field | Content |
| --- | --- |
| Source | ADR-064 candidate D16 / HDC-5; ISOLATION 1.0.2 §2; Authorization Package §7; Request §9 |
| Original requirement | `doctor` that does not access the DB takes no DB lock; any doctor that actually reads the DB must take the application-layer DB lock; ADR-064 does not define lock order; ADR-065 doctor clause must be revised to remove the conflict |
| Current conflict | ISOLATION 1.0.2 says “doctor 不取锁”; candidate D16/HDC-5 requires any DB-reading doctor to take the DB app lock. ADR-065 remains Candidate/NOT ACCEPTED; ISOLATION not revised |
| Missing evidence | Approved formal ADR-065/ISOLATION amendment distinguishing pure-environment doctor from DB-reading doctor; updated lock order/scope; formal review and new hashes |
| Dependencies | Separate ADR-065/ISOLATION formal change process; Human approval; protected baseline change record |
| Closure steps | Prepare a change proposal only (outside B9 prep edits); classify doctor modes; amend wording; record approval; re-freeze; update B9 references after formal change; no edit to formal files in this phase |
| Human decision | Approve the separate formal amendment and any M2.1 re-freeze; no B9 authorization implied |
| Baseline impact | **Yes** if ADR-065/ISOLATION files change: their hashes, freeze record, M2.1 baseline and B9 precheck evidence change. This cannot be silently absorbed as a B9 docs edit |

### 2.3 D17 — runtime WAL / sync / isolation parameter gap

| Field | Content |
| --- | --- |
| Source | ADR-064 candidate D17 / HDC-6; Request §9; Authorization Package §7; Final Report §9 |
| Original requirement | Unified connection policy for WAL, synchronous, busy timeout, transactions/isolation; callers must not override; explicit approved defaults/precedence; post-connect verification; fail closed; HDC-6 currently DEFERRED SPEC GAP |
| Current status | Boundary accepted; **complete runtime parameter contract is missing** |
| Missing evidence | A formal runtime parameter specification: exact allowed parameters/defaults/precedence/order, connection setup and read-back verification, caller override prohibition, behavior for migration/read/write/doctor, relevant tests |
| Dependencies | SQLite transaction spec and connection layer; ADR-065 lock/doctor context; possibly new formal spec; HDC-6 disposition |
| Closure steps | Prepare separate runtime parameter spec/change proposal; define exact table and failure rules; execute tests; Human disposition; update B9 references only after formal acceptance |
| Human decision | Decide whether to (a) commission/approve the runtime spec to close D17, or (b) explicitly accept a precisely scoped deferral and its non-blocking boundary; HDC-6 cannot be called closed by silence |
| Baseline impact | New formal spec / acceptance may alter the M2.1 baseline; if it is a new frozen input, re-freeze explicitly. No A1.1 authorization by this plan |

### 2.4 HDC-6 — deferred state

- HDC-6 is **DEFERRED / SPEC GAP**, not an approval of D17.
- Closure options:
  - Option A (preferred for completeness): create and approve the missing runtime parameter spec, then mark HDC-6 closed by a Human decision record with a fixed reference.
  - Option B: Human explicitly accepts a documented, bounded deferral with clearly stated residual and gates; do not claim D17 is closed.
- HDC-1…5 remain approved; this plan does not reopen or reinterpret them.

### 2.5 G2 completion criteria

- D14: actual macOS ACL evidence reviewed and accepted; no unapproved residual.
- D16: formal ADR-065/ISOLATION change approved and re-frozen; conflict removed; B9 references current.
- D17/HDC-6: approved runtime spec or explicit bounded Human deferral; no false "closed" claim.
- No protected baseline change made by this Phase 1; any change happens only through its own authorized process.

## 3. G3 — R-22 and stage gates

### 3.1 Meaning

R-22 records a real evidence limitation: final L0–L4 files do not exist yet, so actual final-file bytes/hashes cannot be verified before they are created. It is not a missing candidate document that can be supplied during preparation. It must not be misused as a preparation-stage failure, nor used to claim final acceptance early.

Current facts:

- L0/L1/L4 paths are ABSENT.
- L2/L3 paths exist at their pre-update hashes (`71c6199e…537b3`, `b62c6c1c…3fc4a`); they are not the final post-change artifacts.
- Final output hashes remain `TBD_AT_STAGING` / `TBD_AT_APPLY`.

### 3.2 Recommended stage-gate design

| Gate | Purpose | R-22 treatment | Exit condition |
| --- | --- | --- | --- |
| 0. Preparation Readiness | Are candidate inputs, policies, protections, and evidence sufficient to prepare for a Human decision? | R-22 is `POST-LANDING GATE`, not a missing prep artifact. The report must show pre-write pre-hash/path/candidate checks only. | Fixed candidate/pre-hash/protection checks pass; no unresolved docs/hash gaps; G1/G2/G4/G5 preconditions dispositioned |
| 1. Human Decision Readiness | Can Human evaluate and decide? | R-22 remains disclosed as not yet verifiable; no claim of final file verification. | All objective gaps closed or explicitly accepted; this plan's closure criteria met; final authorization remains blank until decision |
| 2. Formal Landing Authorization | Has Human signed the actual §10 authority? | Still no final files; authorization is not execution evidence. | Only a signed §10 with explicit scope and date; no authority from DSH/plan/risk acceptance |
| 3. Post-Landing Acceptance | Did the authorized landing produce acceptable final files? | **R-22 is evaluated here**: read back actual L0–L4, verify five exist, full hashes, 10 references, Manifest, journal/evidence, no PARTIAL; only then `LANDED`. | R-22 evidence PASS; actual post-write values recorded; otherwise PARTIAL/BLOCKED, no LANDED claim |

### 3.3 What can and cannot be checked before authorization

- Can check: candidate source hash (19,776 / `22d680e9…6456f`), explicit pre-hashes, path states (L0/L1/L4 ABSENT; L2/L3 pre-hash), DAG contract 5/4 and 5/10, protected file hashes, create/update protocol, STOP/Journal/evidence design.
- Cannot check before authorization: actual final bytes/hash of new or updated L0–L4, final reference hashes, final `exists=true`/receipt reality, final post-landing acceptance.
- Must not: mark final-bytes PASS by inference, prefill hashes, treat pre-update L2/L3 as final, or call a plan/ready report an authorization.

### 3.4 Recommended treatment

- Change future precheck reporting to separate:
  - `Preparation Readiness` (pre-write checks), and
  - `Post-Landing Acceptance` (R-22).
- R-22 current status is **NOT VERIFIED — POST-LANDING**, not a failed preparation deliverable and not a completed final verification.
- The current NOT READY remains driven by G1/G2/G4/G5; no waiver of final R-22 acceptance is permitted.

## 4. G4 — Red-team evidence traceability

### 4.1 Current evidence

- DSH session subagent `b9-verification-sync-redteam` returned **NO_BLOCKING_FINDINGS** after checking the current seven fixed files (2026-12-14).
- A subsequent report-review subagent `b9-final-precheck-redteam` reviewed the precheck report, found three factual wording/attribution issues, and after correction returned **NO_BLOCKING_FINDINGS**.
- This is **DSH session evidence**, not a formal public fixed-commit review report. The fixed files and hashes are public; the reviewer event and conclusion are not bundled into a separate public artifact.
- No human signature, message ID, or cryptographic signature is available; none may be invented.

### 4.2 Proposed public evidence artifact

Proposed path (not created in this phase): `aipm/b9/B9_FINAL_AUTHORIZATION_REDTEAM_REVIEW.md`.

Required fields:

- Review ID, date, scope, and review type (independent DSH subagent read-only review);
- exact inputs: seven fixed-commit hashes/bytes plus precheck report commit;
- method: files actually read, checks executed, tools/tests, limitations (no independent SHA-256 recomputation unless actually done);
- findings with severity, file/section/line, disposition; state `NO_BLOCKING_FINDINGS` only if true;
- reviewer identity as actually available (session role/name), and statement that it is not a Human signature or ChatGPT independent verification;
- provenance: DSH session evidence and, where available, actual session/event locator; no fabricated IDs;
- conclusion and expiry: review is version-bound; a new file commit/hash needs a new review or explicit delta re-review.

### 4.3 Closure conditions

- Publish the report at a new fixed commit with URL/bytes/SHA-256 and byte-for-byte verification;
- verify its cited input commits match the final readiness-set hashes;
- record that the report's conclusion applies to that exact input set;
- add the fixed report reference to the next preparation/precheck report;
- do not claim that NO_BLOCKING_FINDINGS means B9 READY or AUTHORIZED.

## 5. G5 — Human decisions

### 5.1 Decisions

| Decision | Needed for | Current status | Required before |
| --- | --- | --- | --- |
| G1 exact single-writer lock path, primitive, lifetime, owner/mode | G1 closure | **NOT DECIDED / path pending approval** | Formal Landing Authorization |
| G2 D14 verification evidence acceptance; any residual decision | G2/D14 | HDC-4 policy approved; verification evidence missing | Formal Landing Authorization |
| G2 D16 formal ADR-065/ISOLATION doctor amendment | G2/D16 | Conflict unresolved; separate formal change needed | Formal Landing Authorization |
| G2 D17 runtime parameter spec; HDC-6 closure or bounded deferral | G2/D17/HDC-6 | HDC-6 DEFERRED | Formal Landing Authorization |
| Final B9 Human write authorization (§10) | Formal Landing Authorization | **blank; not granted** | Any staging/formal write |
| R-19 / R-23 | Existing risk acceptance | R-19 ACCEPTED; R-23 ACCEPTED+content-verified | Not reopened by this plan; not authorization |

### 5.2 Objective conditions before §10 is signed

1. G1: exact lock path and lifecycle approved; implementation/test evidence accepted.
2. G2: D14 evidence accepted; D16 formal change approved/re-frozen; D17/HDC-6 formally resolved or explicitly accepted as a bounded deferral.
3. G3: stage-gate terminology accepted so R-22 is not falsely passed pre-write.
4. G4: fixed public red-team review published and referenced.
5. A new read-only readiness check on the newly fixed versions returns `READY FOR HUMAN FINAL DECISION` (not `AUTHORIZED`).
6. No unresolved blocker remains; §10 is still blank at that point.

### 5.3 Non-negotiable boundaries

- This plan does **not** fill Authorization Request §10.
- This plan does **not** approve any lock path.
- This plan does **not** accept D14/D16/D17/HDC-6 gaps.
- This plan does **not** modify ADR-065/ISOLATION/A1 or any freeze baseline.
- No formal writes, staging, migration, SQL, A1.1, or Git commit in AIPM.

## 6. Gap Dependency Matrix

| Gap | Depends on | Blocks | Owner / authority | Closure evidence |
| --- | --- | --- | --- | --- |
| G1 Single-writer lock | G5 lock-path/lifecycle decision | Formal Landing Authorization; readiness rerun | Human + B9 execution owner | Human decision; two-process + crash-release tests; implementation review; updated hashes |
| G2-D14 ACL | macOS test environment; ACL implementation; allowlist | Formal Landing Authorization | AIPM engineering + Human acceptance | Reproducible macOS ACL test report; policy/residual disposition |
| G2-D16 doctor/ADR-065 | Separate ADR-065/ISOLATION formal change and re-freeze | Formal Landing Authorization | Formal governance + Human | Approved changed docs, new hashes, re-freeze record; no B9-only edit |
| G2-D17/HDC-6 runtime parameters | Runtime spec; Human disposition | Formal Landing Authorization | Formal governance + Human | Approved spec or explicit bounded deferral; test/verification evidence |
| G3 R-22 | R-22 post-landing evaluation; no pre-write file creation | **Post-Landing Acceptance/LANDED**, not authorization as such | B9 execution owner + acceptance reviewer | Post-write actual-file hash/reference verification and LANDED gate |
| G4 Red-team traceability | Final fixed version set | Readiness rerun | DSH red-team reviewer + publisher | Public fixed-commit review report; exact inputs; conclusion |
| G5 Final B9 authorization | G1–G4 closures and readiness rerun | Actual formal writes | **Human only** | Signed §10 with scope/date; absent until then |

Dependency chain: `G3 definitions → G1/G2/G4 closure → readiness rerun → G5 final authorization → staging/formal writes → G3/R-22 post-landing acceptance`. G1, G2-D14, G2-D16, G2-D17 and G4 may be investigated in parallel, but each must close before the readiness rerun.

## 7. Recommended closure order

1. **Adopt G3 stage-gate vocabulary** in the next report so R-22 is not counted as a pre-write deliverable and is not waived post-write.
2. **Start G4 evidence preparation** only against the final fixed readiness set; do not label the current session-only review as a public report.
3. **G1**: choose and document the exact lock path/primitives, run two-process/crash tests, submit the lock decision to Human; do not use the lock until approved.
4. **G2**: run D14 macOS ACL verification; prepare D16 formal change proposal; commission/decide D17 runtime spec and HDC-6 disposition. No formal protected-file edits inside this B9 plan.
5. **Re-freeze/re-hash** whatever is formally changed under separate approved change records; then regenerate G4 public report against the new final fixed set.
6. **Rerun B9 Final Authorization Precheck** in read-only mode. It may become `READY FOR HUMAN FINAL DECISION` only after G1–G4 closure, not before.
7. **Human §10 decision**: if granted, execute only the authorized landing; then run the post-landing R-22 acceptance gate. Until then B9 is NOT AUTHORIZED.
8. Do not treat `GAP_CLOSURE_PLAN_READY` or a future `READY` report as permission.

## 8. Completion criteria

| Gap | Completion criterion | Required evidence |
| --- | --- | --- |
| G1 | Lock path + lifecycle approved; same-path local exclusion verified; crash release verified; no claim against non-cooperative writers | Human decision record; fixed helper/test report; updated B9 fixed versions |
| G2-D14 | macOS ACL verification complete and accepted; no unapproved residual | macOS principal/ACL test matrix, reproducible outputs, review disposition |
| G2-D16 | ADR-065/ISOLATION doctor amendment formally accepted and re-frozen | Separate formal change record with new hashes and approvals |
| G2-D17/HDC-6 | Runtime parameter contract approved, or explicit bounded deferral decision; no silent closure | New spec or decision record; verification evidence; HDC-6 disposition |
| G3 | Stage-gate model adopted; R-22 correctly labeled `POST-LANDING` and final gate never waived | New readiness/precheck report using gate model; no false PASS |
| G4 | Public fixed-commit red-team report exists for the exact readiness set | Fixed report URL/commit/bytes/SHA-256 and references |
| G5 | Human final §10 authorization is present only after G1–G4 | Signed Human authorization; no prefill by DSH |
| Precheck rerun | New read-only report explicitly separates Preparation, Human Decision Readiness, Authorization, Post-Landing | Fixed report with explicit scopes; output not `AUTHORIZED` unless §10 signed |

## 9. Formal Landing Precheck relaunch conditions

A relaunch is valid only when:

- all G1–G4 completion evidence exists at fixed commits;
- the seven source artifacts are re-fetched and their hashes/commit references are current;
- D14/D16/D17/HDC-6 each have a recorded disposition with evidence or explicit deferral;
- G4 public report exists and cites the same fixed input set;
- any formal baseline changes were authorized and re-frozen;
- §10 is still blank before the Human decision; the precheck can be READY for a Human decision but must not say AUTHORIZED;
- no claim of final L0–L4 byte verification is made before the actual writes;
- the rerun is read-only and preserves Git/protected baseline.

## 10. Current recommendation

**GAP_CLOSURE_PLAN_READY** — the plan decomposition is ready, but the B9 readiness state remains **NOT READY**.

Current blockers are G1 lock path approval, G2 D14/D16/D17/HDC-6, G4 public red-team evidence, and G5 final Human authorization. R-22 is a post-landing acceptance gate, not a missing pre-write file, and remains **NOT VERIFIED — POST-LANDING**.

This plan does not authorize B9 Formal Landing, A1.1, SQL/Migration, or any formal write. R-19 and R-23 acceptance remain risk decisions only.

```text
GAP_CLOSURE_PLAN_READY
B9 FINAL AUTHORIZATION PRECHECK: NOT READY
R-19: ACCEPTED（2026-12-14；风险未消除）
R-23: ACCEPTED BY HUMAN — 2026-12-14
B9 FORMAL LANDING: NOT AUTHORIZED
A1.1: NOT AUTHORIZED
M2.1 BASELINE: UNCHANGED
```
