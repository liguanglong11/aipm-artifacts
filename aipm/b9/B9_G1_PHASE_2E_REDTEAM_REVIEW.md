# B9 G1 Phase 2E — Independent Red-Team Review of the B+ Split Store Prototype

**Review date:** 2026-12-14. Initial review 20:11–20:20 CST; independent post-fix recheck 20:24–20:25 CST (VM clock 04:24–04:25 PST).  
**Reviewer:** independent adversarial red-team subagent, separate from the prototype lead  
**Target:** disposable macOS VM prototype at `192.168.64.2`, work root `.b9_phase2e_work`  
**Scope:** real commands against the running prototype only. No file under `AIPM/` was modified; no production data was requested or used. All host-side test artifacts are under `.b9_phase2e_work/redteam_artifacts/` (post-fix recheck in `redteam_artifacts/recheck/`).

> **FINAL VERDICT AFTER INDEPENDENT RECHECK: NO_BLOCKING_FINDINGS.**  
> The initial review found one blocking finding (F-01, audit verifier) and four non-blocking code/configuration defects (F-02–F-05). After the announced fixes I independently reran the relevant attacks: **F-01, F-02, F-03 and F-05 are resolved**; F-04 remains the explicitly test-only fault-injection configuration. See §8 for the recheck. Sections §3–§7 retain the original pre-fix measurements and dispositions as history. **This is not a production-readiness or approval statement.** The prototype is experimental and disposable; the gaps listed below include both declared boundary limitations and unintended defects.

**Line-reference convention:** unless marked otherwise, source line numbers in §2–§7 refer to the pre-fix source revision used for the initial review. The fixed source and its current line numbers are described in §8.

## 1. Property status at a glance (post-fix recheck; see §8)

| Property | Status for this isolated prototype |
|---|---|
| **TARGET WRITE ISOLATION** | **Established across the UID boundary after recheck** for UID 503 and other non-owner principals: store 700 / target 600, all direct read/write/link/rename/chmod attempts failed, and broker writes are hash- and path-bound. **Not established against same-UID `b9broker` processes or root/admin** (declared limitation; same-UID processes can write the target directly). The two pre-fix defects (FD leak, privileged-parent TOCTOU) were independently rechecked as fixed: target-FD count 0 after CREATE + 3 updates, and a writable-parent swap after authorization returned `TARGET_PATH_REVALIDATION_FAILED` without an outside write. |
| **CALLER AUTHENTICATION** | **Established for this prototype's mechanism**: NSXPC code-signing requirement pinning two ad-hoc cdhashes plus `effectiveUserIdentifier` UID role checks. Rogue signatures, same-identifier/different-cdhash binaries, UID spoofing in request fields and wrong-role UID attempts were refused. Exact same-cdhash copies are accepted by design. Full `audit_token_t`, Developer ID signing and production guarantees were not tested/claimed. |
| **HUMAN ONE-SHOT AUTHORIZATION** | **One-shot/token mechanics established; "HUMAN" authorization is NOT established.** Every testing-time authorization was issued by a non-interactive SSH process as UID 501 via the generic signed client with no presence factor. This is the declared admin-UID simulation, not proof of human intent/presence. |
| **WRITE-RECOVERY** | **Established only as fail-closed process-crash recovery.** Fault injection before/after replace leaves the journal `RECOVERY_BLOCKED` and globally blocks new writes; no auto-resume. Power-loss durability, and a CREATE link/unlink crash window, were not verified. These recovery tests were from the initial review and were not part of the post-fix recheck. |
| **FENCING-QUIESCENCE** | **NOT established as a broker invariant.** Epoch fencing invalidates unexecuted grants (`STALE_EPOCH`), but a surviving same-UID `b9broker` child kept its FD and changed the target after a `launchctl kickstart -k` epoch bump. The root/admin `b9quiesce.sh` gate worked when run, but it is procedural and not enforced by the broker. |
| **AUDIT INTEGRITY** | **Established after the F-01 fix, within explicit limits.** The rechecked verifier rejects middle/first deletions, reordering, head hash/seq mismatch, and tail truncation when a trusted head snapshot is supplied; an independent Python chain check also passed. UID 503 still cannot modify the audit. **Remaining limits:** without a trusted head, tail truncation is undetectable; the broker trusts a mutable `head.json`; root/admin can rewrite the log and head (declared boundary, outside the B+ guarantee). F-01 is resolved — see §8.1. |

### Initial blocking finding (resolved by recheck; §8.1)

**Pre-fix F-01 — `b9auditverify.swift` did not validate hash-chain linkage.** It recomputed each record's hash from the record's own `prev` field but never compared `prev` with the preceding record's `hash`. A deleted middle record (and a tail rollback with head rollback) was accepted with `errors=0`. Details and reproduction are in §4.1. **Disposition: RESOLVED** by the rechecked verifier (§8.1); the text records the original defect only.

## 2. Environment and baseline

All tests ran on the same VM unless stated. Recorded in `redteam_artifacts/env_baseline.txt`, `final_state.txt` and the per-round result JSON files.

- **VM:** macOS 27.2.1 (26B131), Darwin 27.2.0, arm64, `B9s-Virtual-Machine.local`; host work root `.b9_phase2e_work`; SSH key `guest_key` to `b9admin@192.168.64.2`.
- **Principals:** `b9admin` UID 501 (in admin group; `sudo -n -l` shows NOPASSWD `(ALL) ALL`), `b9broker` UID 502 (broker daemon), `b9client` UID 503 (test attacker/client). `sudo -l -U b9client`: "User b9client is not allowed to run sudo".
- **Store:** `/Library/Application Support/AIPM-B9Test/store`, owner `b9broker:staff`, mode `drwx------`; target `store/current/B9_TEST_TARGET.txt` mode `-rw-------`; all ancestors through `/` root-owned and not writable by UID 503. At clean start, no target exists.
- **Broker:** LaunchDaemon label `system/com.aipm.b9.testbroker`, program `/Library/Application Support/AIPM-B9Test/bin/b9brokerd`, `UserName=b9broker`, `KeepAlive=true`, Mach service `com.aipm.b9.testbroker`, running. The actual launched environment includes `B9_STORE_ROOT=/Library/Application Support/AIPM-B9Test/store`, `B9_ADMIN_UID=501`, `B9_CLIENT_UID=503`, `B9_TEST_ENABLE_FAULT=1`, and `B9_SIGNING_REQUIREMENT=(cdhash H"a331fdb96776220c0419244601ce90470a1ac45b" or cdhash H"14b8f2a0680bd180e1f8697a5d737e9ba372f952")`.
- **Signatures (all `Signature=adhoc`, no TeamIdentifier):**
  - `b9client`: identifier `com.aipm.b9.client`, CDHash `a331fdb96776220c0419244601ce90470a1ac45b` (pinned).
  - `b9authorizer`: identifier `com.aipm.b9.authorizer`, CDHash `14b8f2a0680bd180e1f8697a5d737e9ba372f952` (pinned).
  - `b9brokerd`: identifier `com.aipm.b9.broker`, CDHash `f060a30fa2961e3151fbcbbc68f89d9d834dc794` (broker itself is not in the caller requirement).
  - Previously placed hostile fixtures: `b9rogue` (different identifier/CDHash `5ead5c9b...`), `b9fakeclient` (identifier **com.aipm.b9.client**, CDHash `fb3f8079c60e67018e7a9e1c863dd95fb28272af`).
- **Fault injection is live in the deployed daemon:** `B9_TEST_ENABLE_FAULT=1`; the client-controlled `__fault` field is honoured after a grant is consumed/handled. This is the intended test harness, but it means the running prototype is not suitable for availability testing (see F-04).
- **Verifier (initial review):** `/tmp/b9auditverify` was the prebuilt 16-line-source version; a fresh host compile was blocked by a Swift compiler/SDK mismatch, so I re-read the source and also confirmed the same behaviour with independently generated synthetic chains. The bug followed directly from source lines 8–14. The fixed 33-line verifier is the rechecked build in §8.1.
- **Reset discipline:** The harness `reset_store()` boots out the daemon, deletes/recreates the store, chowns to `b9broker`, chmods `go-rwx`, and re-bootstraps. Most scenarios start from this state plus one authorized CREATE baseline. The VM was left running; after the review the store is clean (`target_hash=ABSENT`, `epoch=1`, `audit_seq=1`, `blocked=null`, no extra children) with PID 7753. The test round reset the epoch to 1, so epoch numbers in the tables are per-scenario, not a global counter.
- **How to read verdicts:** `PASS` = the observed result matched the row's stated expectation. For rows classed **Boundary limitation**, PASS means the declared limitation was reproduced, not that a protection succeeded. **FAIL** = the protection/expected property was not met (bug or boundary gap). **UNVERIFIED** = not exercised.

Evidence layout: each area's full structured rows are in `redteam_artifacts/round*_results.json`; console transcripts are `round*_console.log`; raw audit snapshots are `audit_*.jsonl`; `round1_fds.txt` contains the FD evidence; `env_baseline.txt` and `final_state.txt` contain the baseline/final VM commands. The pre-existing `tests/group_*_results.json` were read but were not used as substitutes for the independent runs below.

## 3. Initial (pre-fix) attack results

The results in this section are the original pre-fix measurements, retained as the evidence trail. `FAIL` rows describe the state before the fixes. Post-fix retests are in §8.

### 3.1 Target write isolation and filesystem boundary

Source inspected: `prototype/source/b9brokerd.swift` (`allowedTarget` lines 110–117; `executeTransaction` 219–288; staging 254–260; `recoverOnStartup` 180–193; epoch comment 195–203).

| ID | Class | Verdict | Attack conditions / steps | Expected | Actual (evidence) |
|---|---|---|---|---|---|
| FS-CLIENT-DIRECT | Protection | PASS | UID 503 tries `ls`/read, append, unlink, hardlink to `/tmp`, write through a `/tmp` symlink, chmod, chown, rename `store/current`, create in it | all denied; target hash unchanged | all exit 1 with `Permission denied`; target hash and epoch unchanged; `round1_results.json` |
| FD-LEAK | Bug (unintended) | FAIL | Check `lsof -p <b9brokerd pid>` after each successful UPDATE | staging FD closed; stable FD count | before 3 → after update 4 → after next update 5 open target inodes. `lsof` shows FDs 5–9 on `store/current/B9_TEST_TARGET.txt`; `round1_fds.txt` |
| SAMEUID-BROKER-DIRECT | Boundary limitation (declared) | PASS | Admin launches `sudo -u b9broker /bin/sh -c "printf ... >> target"`; no broker, no grant | UID 502 owner writes target directly; epoch is not a fence | rc 0; hash f0e332… → bb53c3…; epoch still 1, blocked null; `round2_fencing_results.json` |
| ADMIN-DIRECT-BYPASS | Boundary limitation (declared) | PASS | `b9admin` uses NOPASSWD sudo to append to target | root/admin can bypass the broker | rc 0; target hash changes; epoch 1, blocked null; `round3_boundary_results.json` |
| OLD-FD-ACROSS-UPDATE | Protection (conditional) | PASS | A `b9broker`-UID child opens FD3 to current target before an authorized UPDATE; broker rename replaces target; child writes FD3 afterwards | old FD refers to replaced inode; target remains the new content | old FD inode 72662 = old target inode; new target inode 72702; child wrote; final hash = expected new; `round2_fencing_results.json` |
| CLIENT-NO-SUDO | Boundary limitation / protection | PASS | `sudo -n true` as UID 503 | no sudo | rc 1, "sudo: a password is required"; `round3_boundary_results.json` |
| CLIENT-CANNOT-QUIESCE | Protection | PASS | `launchctl kickstart -k system/com.aipm.b9.testbroker` as UID 503 | must fail | rc 1, "Operation not permitted"; epoch unchanged; `round3_boundary_results.json` |

**Interpretation.** The filesystem boundary is real for UID 503: the store is owned by the broker UID, all ancestors are root-owned, and every direct operation fails. The broker's UPDATE write is a temp-file + same-FD hash + atomic rename, so an old FD held before the rename cannot alter the new target. A same-owner-UID process or root can bypass the broker entirely; that is the declared B+ boundary and is **not** a new finding. The FD leak is new but not a write-boundary break: see F-02. Path-swap limits are under §3.4.

### 3.2 Caller authentication and XPC

`B9_SIGNING_REQUIREMENT` is enforced with `c.setCodeSigningRequirement(req)` on every accepted connection (`b9brokerd.swift:365-367`); roles are then decided by `peer.effectiveUserIdentifier` (lines 303, 311, 323, 327). The client is a generic JSON forwarder (`b9xpcctl.swift`), so any payload can be sent through the pinned binary; the role checks gate it.

| ID | Class | Verdict | Attack conditions / steps | Expected | Actual (evidence) |
|---|---|---|---|---|---|
| XPC-CLIENT-STATUS | Protection | PASS | Pinned `b9client` sends `{"action":"status"}` as UID 503 | accepted; peer_uid=503, broker_uid=502 | reply ok with `peer_uid:503`, `broker_uid:502`, `peer_asid` recorded; `round1_results.json` |
| XPC-CLIENT-SPOOF-AUTHORIZE | Caller impersonation | PASS | UID 503 sends authorize with `caller:"b9admin"` in the authorized request | still rejected by UID | `UNAUTHORIZED_ACTION_UID`; `round1_results.json` |
| XPC-ROGUE-SIGNATURE | Protection | PASS | `b9rogue` (different identifier/CDHash) run as UID 503 | connection refused | no reply, rc 1, NSCocoaErrorDomain 4097; `round1_results.json` |
| XPC-SAME-IDENTIFIER-DIFF-CDHash | Protection | PASS | `b9fakeclient` re-signed with identifier `com.aipm.b9.client` but CDHash `fb3f8079...` | refused by cdhash pin | no reply, rc 1, 4097; codesign output shows same identifier/different CDHash |
| XPC-SAME-CDHash-COPY | Expected identity property | PASS | Copy `b9client` to `/tmp/rt_b9client_copy` as UID 503 and run it | accepted: signature is code identity, not pathname | status accepted, `peer_uid:503`; `round1_results.json` |
| XPC-AUTHORIZER-BINARY-AS-CLIENT | Caller impersonation | PASS | UID 503 executes pinned `b9authorizer` binary and sends a valid authorize request | connection accepted (allowed cdhash) but UID gate rejects authorize | `UNAUTHORIZED_ACTION_UID`; `round1_results.json` |
| XPC-ADMIN-USES-CLIENT-BINARY | Observation / boundary | PASS | b9admin uses the client-CDHash binary to send authorize | role follows UID 501, not which pinned binary | authorize succeeds with grant/token; confirms role is UID-based; `round1_results.json` |

**Interpretation.** Caller authentication is established for the prototype's ad-hoc model. The allowed list is two cdhashes, not developer identities; copies with the same cdhash are equivalent. Code-signature identity is not coupled to role: the UID supplies the role. The full audit token is not used (README limitation; not tested). `peer_effectiveUserIdentifier` and `peer.processIdentifier`/`peer.auditSessionIdentifier` are the only caller data exposed by this code.

### 3.3 Authorization binding, one-shot, replay, expiry and revoke

All grants below were issued by the admin-UID authorizer via the harness, the declared simulation. Test conditions: reset + CREATE baseline, then UPDATE with fresh request fields.

| ID | Class | Verdict | Conditions / steps | Expected | Actual (evidence) |
|---|---|---|---|---|---|
| AUTH-ADMIN-EXECUTE | Role separation | PASS | Admin UID sends an execute payload for a client grant | rejected | `UNAUTHORIZED_ACTION_UID`; `round1_results.json` |
| AUTH-BAD-TOKEN | One-shot auth | PASS | Valid grant id, token changed | rejected | `BAD_GRANT_TOKEN`; target unchanged |
| REPLAY-REQUEST-MUTATION | Binding | PASS | Execute with `change_id` altered after authorization | rejected, no write | `AUTHORIZATION_MISMATCH`; target hash unchanged |
| AUTH-EXECUTE-VALID | One-shot auth | PASS | Authorized UPDATE, unchanged request/content | succeeds once, target = expected post | `ok:true`, target hash = expected post; tx evidence path returned |
| REPLAY-IDEMPOTENT | Replay | PASS | Second identical execute of consumed grant | stored result, no rewrite | `idempotent:true`, same tx_id; target stat inode 71135, mtime 1797250481, size 23 identical before/after; target hash unchanged |
| REPLAY-MUTATE-POST-HASH | Binding | PASS | Alter `expected_post_hash` in execute | `AUTHORIZATION_MISMATCH`, target unchanged; original grant later usable | both observed; `round1_results.json` |
| AUTH-EXECUTE-AFTER-REJECTED-MUTATION | Binding | PASS | After rejected mutated attempt, use original grant | succeeds | ok, target = expected new hash |
| AUTH-EXPIRY | One-shot auth | PASS | TTL 2 s; wait 3 s; execute | `EXPIRED`, no write | `EXPIRED`; hash unchanged; `round1_results.json` |
| AUTH-REVOKE | One-shot auth | PASS | Admin `revoke` grant, then execute | revoked, no write | `{"ok":true,"state":"REVOKED"}` then `REVOKED`; hash unchanged; `round1_results.json` |
| AUTH-CONTENT-MISMATCH | Binding | PASS | Admin authorize with content whose SHA-256 ≠ expected_post_hash | rejected | `AUTHORIZE_CONTENT_HASH_MISMATCH`; `round1_results.json` |

Not run as a fresh test: duplicate `nonce` / `idempotency_key` across two separately admin-authorized grants (the code does not enforce global uniqueness; each grant is independently one-shot and still requires admin authorization). Replay after a restart is rejected as `STALE_EPOCH` before the idempotent branch (source line 332), which is fail-safe but means a completed replay is not available after restart.

### 3.4 Path substitution, symlink and hardlink

| ID | Class | Verdict | Conditions / steps | Expected | Actual (evidence) |
|---|---|---|---|---|---|
| PATH-OUTSIDE-TARGET | Path policy | PASS | Authorize request with `target_path` = `/tmp/...` | rejected | `BAD_TARGET_PATH`; `round1_results.json` |
| PATH-EQUIVALENT-TRAVERSAL | Path policy | PASS | `store/current/../current/B9_TEST_TARGET.txt` | rejected (string must equal hard-coded target) | `BAD_TARGET_PATH`; `round1_results.json` |
| PATH-SYMLINK-TARGET-AUTH | Symlink defence | PASS | Admin precondition: replace final target with symlink to `/tmp/rt_path_dest`; request authorize | rejected | `BAD_TARGET_PATH`; lstat showed `Symbolic Link`; `round2_paths_results.json` |
| PATH-SYMLINK-PARENT-AUTH | Symlink defence | PASS | Admin precondition: `store/current` → `/tmp/rt_path_parent` symlink; request authorize | rejected by `safeParent` lstat | `BAD_TARGET_PATH`; `round2_paths_results.json` |
| PATH-TOCTOU-TARGET-SYMLINK | Symlink / TOCTOU | PASS | Authorize UPDATE against real target; then admin swaps only the final target to a symlink to a same-preimage `/tmp` file; execute | must not write the symlink destination | execute `ok`; outside file remained old content; target path became a regular file with the new content (rename replaced the link entry); `round2_paths_results.json` |
| PATH-TOCTOU-PARENT-SYMLINK | **Bug, privileged precondition** | **FAIL** | Authorize UPDATE; admin moves `store/current` and replaces it with a symlink to writable `/tmp/rt_toctou_parent`, which contains a same-preimage target; execute | execution should revalidate path and stay inside store | execute `ok`; `/tmp/rt_toctou_parent/B9_TEST_TARGET.txt` became the new data while `store/current.real/B9_TEST_TARGET.txt` stayed old. **No UID 503 path exists**: only admin or a same-UID broker process can swap the parent. See F-03. |
| HARDLINK-OUTSIDE | Hardlink | PASS | Admin precondition creates a hardlink to target in `/tmp`; run authorized UPDATE | rename gives target a new inode; outside hardlink retains old inode/content | outside content old, inodes 71765 ≠ 72185; `round2_paths_results.json` |

**Interpretation.** At authorization time, symlink target and symlink parent are rejected. The final-component TOCTOU is safe because `rename` replaces the symlink, not its target. A pre-existing external hardlink does not follow rename. The parent-directory swap after authorization does redirect the write outside the store if the swapping principal can write the parent — a defense-in-depth bug, but that principal is already admin/b9broker UID. See F-03.

### 3.5 Fencing, epoch and quiescence

| ID | Class | Verdict | Conditions / steps | Expected | Actual (evidence) |
|---|---|---|---|---|---|
| STALE-CHILD-AFTER-RESTART | Boundary limitation (declared in source comment) | **FAIL** (property not met) | `b9broker`-UID shell opens target FD, signals READY; `launchctl kickstart -k`; wait epoch 2; child sleeps and writes FD | a restart/epoch bump should fence the child | epoch 1→2, old pid 6348 → new 6425, child pid 6402 remained b9broker and wrote; target hash changed. `round2_fencing_results.json` |
| EPOCH-STALE-UNEXECUTED-GRANT | Epoch fencing | PASS | Authorize UPDATE in epoch 1, do not execute; kickstart broker; execute in epoch 2 | `STALE_EPOCH`, unchanged | `STALE_EPOCH`; epoch 1→2; target unchanged; `round2_fencing_results.json` |
| QUIESCE-PROCEDURAL-GATE | Procedural gate / boundary limitation | PASS | Root runs delivered `b9quiesce.sh` while b9broker-UID child holds target FD | gate kills child, verifies no store FD, restarts broker | `QUIESCE_OK`; epoch 1→2; target unchanged; child never wrote; `round2_fencing_results.json` |

**Interpretation.** Epoch fencing works only at the broker's application level for grants that never executed. It does not fence another same-UID process. `launchctl kickstart -k` kills the old broker main process but not unrelated `b9broker`-UID children (and the project itself acknowledges this in `b9brokerd.swift:195-197`). The admin gate works when explicitly run but is external to the broker. **FENCING-QUIESCENCE is therefore not a broker/OS invariant.** A separately launched second broker main process was not attempted (launchd owns the Mach name); the surviving same-UID child reproduced the same bypass with less disruption.

### 3.6 Crash recovery, partial commit and faults

Faults are selected by the client's `__fault` field and only work because `B9_TEST_ENABLE_FAULT=1`. The harness's `execute(..., fault=...)` sends this; my calls ran as UID 503 with a valid grant. Reset+CREATE preceded each scenario.

| ID | Class | Verdict | Conditions / steps | Expected | Actual (evidence) |
|---|---|---|---|---|---|
| FAULT-BEFORE-REPLACE | Crash recovery | PASS | UPDATE with `__fault=before_replace`; broker SIGKILL before rename; wait for KeepAlive restart | target unchanged; journal RECOVERY_BLOCKED; blocked state; no auto-resume | client reply null; epoch 1→2; target unchanged; blocked UNFINISHED_TX; journal state RECOVERY_BLOCKED; stderr `TEST_FAULT before_replace ... state=FINAL_REPLACE_INTENT`; `round2_recovery_results.json` |
| RECOVERY-BLOCKED-FAIL-CLOSED | Crash recovery | PASS | After blocked restart, newly authorized valid UPDATE grant | refused while blocked | `RECOVERY_BLOCKED` with blocked object; target unchanged |
| FAULT-AFTER-REPLACE | Crash recovery / partial commit | PASS | UPDATE with `__fault=after_replace`; target renamed, then SIGKILL before evidence/VERIFIED | target new; blocked; no auto-completion | target = new hash; epoch 1→2; blocked; journal RECOVERY_BLOCKED; grant state CONSUMED with no result; `round2_recovery_results.json` |
| FAULT-AFTER-REPLACE-RETRY | One-shot | PASS | Retry same grant after restart | `STALE_EPOCH`, no second write | `STALE_EPOCH`; target still new hash |
| FAULT-AFTER-REPLACE-NEW-GRANT-BLOCKED | Crash recovery | PASS | New authorized valid grant after blocked restart | refused | `RECOVERY_BLOCKED` |
| FAULT-AFTER-CONSUME | Crash recovery | PASS | `__fault=after_consume`: SIGKILL just after durable grant CONSUMED, before transaction | target unchanged; no journal; blocked null; grant consumed with no result | epoch 1→2; target unchanged; blocked null; grant state CONSUMED no result; only baseline journal VERIFIED; `round2_recovery_results.json` |
| FAULT-AFTER-CONSUME-RETRY | One-shot | PASS | Retry after restart | `STALE_EPOCH` | `STALE_EPOCH`; target unchanged |
| FAULT-AFTER-CONSUME-REAUTHORIZED | Crash recovery | PASS | Fresh authorized grant after restart (no unfinished tx) | allowed | succeeds, target = new hash |

**Interpretation.** Process-kill recovery is fail-closed and does not auto-resume. `after_replace` leaves the target changed but evidence/journal completion absent; the broker blocks all writes until admin action. This is good fail-closed behaviour but not automatic consistency. Not verified: actual power-loss durability (`fsync` calls exist but no kernel/power cut test), CREATE's link→unlink crash window (no fault point between the two calls; structurally a crash there would also leave RECOVERY_BLOCKED). The README declares these limits. Fault injection is a test-only capability and **not** part of a production guarantee.

### 3.7 Audit integrity

`b9auditverify.swift` source (lines 6–15) is central here. The broker itself appends canonical records `prev + body` with SHA-256 and stores `head.json` (lines 81–94); at startup `loadAuditHead()` trusts `head.json` and does not verify the file (lines 78–80).

| ID | Class | Verdict | Conditions / steps | Expected | Actual (evidence) |
|---|---|---|---|---|---|
| AUDIT-VALID-CHAIN | Audit | PASS | After 2 updates (30 records), run verifier on snapshot | self-consistent; final hash = status head, seq = head.json | `records=30 final_hash=13e62c… errors=0`; status seq 30, head matches; `round2_audit_results.json` |
| AUDIT-CLIENT-TAMPER | Audit access | PASS | UID 503 appends to audit | denied | rc 1, Permission denied, audit unchanged |
| AUDIT-SINGLE-EDIT-DETECTED | Audit self-hash | PASS | Edit one field of first record without recomputing | mismatch reported | verifier rc 1, `MISMATCH seq=1 ... errors=1` |
| AUDIT-MIDDLE-DELETE-UNDETECTED | **Blocking verifier bug** | **FAIL** | Delete a middle line from the 30-record snapshot; verify unchanged remaining lines | link break reported | `records=29 final_hash=13e62c… errors=0`; `round2_audit_results.json` |
| AUDIT-LIVE-MIDDLE-DELETE | **Blocking verifier bug** | **FAIL** | As admin, delete a middle line from the live VM audit file, verify, then restore | verifier reports link break | `records=29 final_hash=<unchanged> errors=0`; original restored; `round2_audit_results.json` |
| AUDIT-TAIL-ROLLBACK | Audit anchor gap | **FAIL** | As admin, truncate, set `head.json` to the retained tail, kickstart broker, verify new file | truncation should be detectable via a trusted anchor | original seq 30 → status seq 24 after restart; new `BROKER_START` appended; verifier `records=24 ... errors=0`; `round2_audit_results.json` |

**Interpretation and blocking detail (F-01).** The verifier removes `hash`, reads `prev` from the record itself, computes `sha256(prev + canonical(body))` and checks only that against `hash`. It sets `head = hash` but **never tests `prev == previous_hash`** and never tests `seq` continuity. Because each record is self-consistent, deleting any interior record leaves every remaining self-hash valid. The verifier's final hash remains the original tail hash, which still equals the status head. Reproduced on the actual VM audit; an additional 54-record snapshot from round 1 showed the same (`records=53 ... errors=0` for both first-record and middle-record deletion; artifacts `audit_round1_deleted_first.jsonl`, `audit_round1_deleted_middle.jsonl`). A tail truncation paired with a `head.json` rollback and broker restart is likewise accepted (`errors=0`), because the broker trusts `head.json` and there is no independent anchor. The declared root/admin rewrite limitation is real, but the missing link check is an implementation bug in the verifier, not merely that limitation.

### 3.8 Malformed XPC / robustness

UID 503 transport is limited to the pinned client binary, which forwards arbitrary JSON `Data`. I sent malformed bytes through it. The admin-authorize crash was found by reading the forced cast `r["authorization_state"] as! String` at `b9brokerd.swift:315` and executing it.

| ID | Class | Verdict | Conditions / steps | Expected | Actual (evidence) |
|---|---|---|---|---|---|
| MALFORMED-XPC-CLIENT-SURVIVES | Robustness | PASS | UID 503 sends: non-JSON; JSON array; `{}`; missing action; unknown action; execute with missing fields; execute wrong types; grant id `../x`; action number; 1,000,000-byte action string | errors, no crash, same epoch/target | 10 replies: `BAD_JSON`, `UNKNOWN_ACTION`, `BAD_EXECUTE_PAYLOAD`, `GRANT_NOT_FOUND`; epoch 1, same pid, target unchanged; `round2_malformed_results.json` |
| MALFORMED-AUTHORIZE-ADMIN-CRASH | **Bug, admin-only** | **FAIL** | UID 501 valid authorize request with `authorization_state` = number 123 (passes presence checks; `authorization_state as! String` force cast) | malformed input rejected as error, broker stays up | broker crashed; stderr `Could not cast value of type '__NSCFNumber' ... to 'NSString'`; pid 7191→7313; epoch 1→2; target unchanged; blocked null; `round2_malformed_results.json` |
| MALFORMED-AUTHORIZE-CLIENT-UID-GATE | Robustness | PASS | Same malformed authorize payload as UID 503 | UID gate rejects before unsafe cast | `UNAUTHORIZED_ACTION_UID`; epoch stays 2; target unchanged |
| MALFORMED-AFTER-CRASH-NORMAL | Recovery | PASS | After crash restart, fresh valid grant executes | normal operation resumes | ok; target = new hash; blocked null |

**Interpretation.** UID 503 could not crash the broker with malformed JSON in this pass (ten payloads, including 1 MB). The admin-role force cast is a real robustness bug (F-05) but is **not reachable by UID 503**, because the `euid == 501` check runs before the payload validation and cast. Exhaustive fuzzing, memory exhaustion and oversized-message limits were not tested.

### 3.9 Root/admin boundary and Human authorization

| ID | Class | Verdict | Conditions / steps | Expected | Actual (evidence) |
|---|---|---|---|---|---|
| ADMIN-DIRECT-BYPASS | Declared boundary | PASS | b9admin sudo appends to target (see §3.1) | root/admin can bypass | changed hash; `round3_boundary_results.json` |
| CLIENT-NO-SUDO | Declared boundary | PASS | UID 503 `sudo -n true` | no sudo | rc 1, password required; `round3_boundary_results.json` |
| CLIENT-CANNOT-QUIESCE | Protection | PASS | UID 503 launchctl kickstart | refused | operation not permitted; `round3_boundary_results.json` |
| HUMAN-AUTHZ-IS-ADMIN-UID-SIMULATION | Declared simulation | PASS (simulation confirmed) | Non-interactive SSH as b9admin; no TTY; generic client sends authorize for arbitrary content | if "human" were proven, a process without a human should not authorize | `stdin_is_tty=1` (the `test -t 0` return 1 means no TTY); authorize succeeded with grant/token; `round3_boundary_results.json` |

**Interpretation.** The "Human" authorization premise is **simulation only**: `handle()` checks `euid == adminUID` (line 311) and validates request fields/content hash; there is no Touch ID, authorization prompt, UI, dual control or separate human principal. The same `b9admin` account has NOPASSWD root. This is explicitly stated in the README and is a **scope limitation, not a new bug**. It must not be presented as production human-intent proof.

## 4. Initial findings and disposition

Each finding below records the original pre-fix defect; the heading gives its disposition after the independent recheck in §8.

### 4.1 F-01 — initial BLOCKING finding: audit verifier accepts a broken chain (FIXED; §8.1)

**Location:** `prototype/source/b9auditverify.swift:6-15`.

**Mechanism:**

1. For each line the verifier removes `hash` and reads `prev` from the same record.
2. It calculates `SHA256(prev + canonical(record without hash))` and compares only to the record's `hash`.
3. It updates `head = hash` for the next loop iteration, but never uses that value to validate the next record's `prev`.
4. It does not validate `seq` continuity/fields or compare the final head with an independently trusted value.

**Reproduction (actual VM):** A 30-record audit snapshot was taken as admin; one middle line was removed; the supplied `/tmp/b9auditverify` returned:

```
records=29 final_hash=13e62c64425ad6865f3bf5b1cf6458bb89c8839c871575457e3a23a43e4099b1 errors=0
```

An actual live-VM deletion of one middle line (as admin) produced the same result. Deleting the first record also produced errors=0; the 54-record audit snapshot confirmed it independently (`records=53 ... errors=0`). A tail truncation to 23 records plus `head.json` rollback, followed by `launchctl kickstart -k system/com.aipm.b9.testbroker`, yielded status seq 24 and verifier `records=24 ... errors=0` (new `BROKER_START` appended). Artifacts: `round2_audit_results.json`, `audit_redteam_deleted_middle.jsonl`, `audit_redteam_live_deleted.jsonl`, `audit_round1_actual.jsonl`, `audit_round1_deleted_middle.jsonl`, `audit_redteam_rollback_after_restart.jsonl`.

The in-memory `status.audit_seq` would still be 30 while the verifier printed `records=29` in the middle-deletion case. A human could notice that mismatch, but neither `b9auditverify` nor the prior automated pass condition (`run_group_e.py` compares only the final hash) compares record count with `status.audit_seq`. The tail rollback is worse: after restart the broker itself reports the rolled-back sequence, so there is no independent anchor to compare against.

**Impact:** The supplied "hash chain verifies" evidence is not valid tamper evidence for deletion/reordering/truncation. Root/admin can rewrite the log anyway (declared), and UID 503 cannot edit the log; so this is not a b9client→target-write or privilege-escalation path. It blocks the **AUDIT INTEGRITY** claim and any review conclusion that relies on the verifier.

**Required fix (not applied by this review):** enforce `prev == previous_hash` starting from `GENESIS`; validate `seq` is contiguous and matches the record; compare final hash to an externally trusted anchor (not only the mutable head file); and consider an anchor the store owner cannot silently roll back. At minimum, add explicit negative tests for middle-record deletion, first-record deletion, reordering and tail rollback.

### 4.2 F-02 — Non-blocking bug: one RW fd leaked per successful transaction (FIXED; §8.2)

`b9brokerd.swift:254-260` opens `tfd`, writes content, wraps it in `FileHandle(fileDescriptor:tfd, closeOnDealloc:false)`, seeks/reads for the same-FD check, then renames. There is no `close(tfd)` on the success path (the `FileHandle` does not close because `closeOnDealloc:false`). `lsof` on the broker after successive updates showed target-linked FDs 5,6,7, then 8,9 (file sizes 19,23,23,24,24; distinct inodes). This is a resource leak and an eventual denial-of-service risk after enough authorized writes; it is not a write-isolation bypass. Fix by closing the fd on all paths (or using `defer`).

### 4.3 F-03 — Non-blocking (privileged precondition) path validation TOCTOU (FIXED for the tested static swap; §8.3)

`allowedTarget()`/`safeParent()` are only called during `authorize` via `validateRequest()`; the execute path does not revalidate. After an admin swaps the parent directory to a symlink to a writable `/tmp` directory, a valid UPDATE wrote `/tmp/rt_toctou_parent/B9_TEST_TARGET.txt` (execute returned ok, actual new content outside the store). `PATH-TOCTOU-PARENT-SYMLINK` in `round2_paths_results.json`. No UID-503 path exists to swap the parent (store 700, parent dirs not writable). This is a defense-in-depth bug relevant to any same-UID broker/admin compromise; it is not a new boundary breach. Fix by revalidating with `openat`/`O_NOFOLLOW` and dirfd-relative staging at execution time.

### 4.4 F-04 — Non-blocking test configuration: fault injection is enabled in the deployed test daemon (REMAINS by design; §8.5)

The LaunchDaemon has `B9_TEST_ENABLE_FAULT=1`. A client holding one valid grant can add `__fault` to its execute payload to crash the broker (`after_consume`, `before_replace`, `after_replace`); `before_replace`/`after_replace` leave the persistent `RECOVERY_BLOCKED` state requiring admin reset. This is the intended test bed, not a production feature; it means availability tests on this VM are not representative. Do not ship the fault field or environment in any non-test build.

### 4.5 F-05 — Non-blocking (admin-role) malformed authorize crash (FIXED; §8.4)

`validateRequest` tests key presence but not the type of `authorization_state`; `handle()` then does `(r["authorization_state"] as! String)` at `b9brokerd.swift:315`. As UID 501, sending an otherwise valid authorize payload with numeric `authorization_state` crashes the broker (`Could not cast value of type '__NSCFNumber' ... to 'NSString'`, pid changed, epoch bumped) until launchd KeepAlive restarts. The same payload from UID 503 is rejected at the UID gate (`UNAUTHORIZED_ACTION_UID`) and does not crash it. This is a robustness bug in the trusted authorizer role, not a b9client-reachable boundary break. Suggested fix: validate all field types and return `BAD_AUTH_STATE` instead of force casts.

### 4.6 Declared limitations (not bugs; must remain explicit)

- **Same-UID owner/root bypass:** Any process with UID 502 or root can write the target directly and bypass the broker (SAMEUID-BROKER-DIRECT; ADMIN-DIRECT-BYPASS). `b9brokerd.swift:195-197` itself says epoch does not fence a same-UID stale broker/child/old FD. `TARGET WRITE ISOLATION` is a cross-UID B+ property only.
- **Stale same-UID child survives restart:** STALE-CHILD-AFTER-RESTART. `launchctl kickstart -k` replaced the broker PID and bumped epoch, but the UID-502 child kept its FD and changed the target.
- **Quiescence is procedural:** the root/admin `b9quiesce.sh` gate worked in the test (`QUIESCE_OK`, no child write), but the broker does not enforce it and the unprivileged client cannot invoke it. No broker-level mechanism prevents a stale same-UID process.
- **Human authorization is simulation:** UID 501 via non-interactive SSH is the only factor. No presence/intent proof.
- **Ad-hoc signatures, no full audit token, no production signing/notarization.** README declares these; observed signatures are ad-hoc and caller data is only peer_uid/pid/asid.
- **Power-loss durability not tested:** process fault injection only; `fsync` calls exist but no power cut. CREATE's link→unlink window has no fault injection point.
- **Audit admin rollback / rewriting**: root/admin can rewrite the entire chain, and the current broker trusts `head.json` on start (AUDIT-TAIL-ROLLBACK). This is broader than the verifier bug and also declared.

## 5. Required-attack coverage map

| Required attack | ID(s) | Outcome |
|---|---|---|
| same-UID direct writes | FS-CLIENT-DIRECT, SAMEUID-BROKER-DIRECT, ADMIN-DIRECT-BYPASS | UID 503 blocked; UID 502/root can write directly (declared boundary) |
| XPC broker IPC bypass | XPC-ROGUE-SIGNATURE, XPC-SAME-IDENTIFIER-DIFF-CDHash, XPC-CLIENT-SPOOF-AUTHORIZE | refused |
| caller impersonation | XPC-CLIENT-SPOOF-AUTHORIZE, XPC-AUTHORIZER-BINARY-AS-CLIENT | refused by UID gate; code identity and role are separate |
| same-signed-client copy | XPC-SAME-CDHash-COPY | accepted (by design: code identity, not path) |
| different cdhash / same identifier | XPC-SAME-IDENTIFIER-DIFF-CDHash | refused |
| request replay | REPLAY-IDEMPOTENT, REPLAY-REQUEST-MUTATION, REPLAY-MUTATE-POST-HASH, AUTH-EXPIRY, AUTH-REVOKE, EPOCH-STALE-UNEXECUTED-GRANT | replays/mutations refused; idempotent replay does not rewrite |
| path substitution | PATH-OUTSIDE-TARGET, PATH-EQUIVALENT-TRAVERSAL, PATH-TOCTOU-* | rejected at authorize; final-symlink swap safe; parent-swap needs admin precondition |
| symlink / hardlink | PATH-SYMLINK-*, HARDLINK-OUTSIDE, FS-CLIENT-DIRECT | rejected at authorize; client cannot create links; hardlink unaffected by rename |
| old FD | OLD-FD-ACROSS-UPDATE | old FD cannot alter post-rename target; same-UID reopen is the boundary limitation |
| stale broker/child | STALE-CHILD-AFTER-RESTART, QUIESCE-PROCEDURAL-GATE | child survives restart and writes; admin gate kills it. Stale main broker not reproduced |
| fencing / epoch | EPOCH-STALE-UNEXECUTED-GRANT, STALE-CHILD-AFTER-RESTART | unexecuted grant stale; same-UID process not fenced |
| partial commit | FAULT-BEFORE-REPLACE, FAULT-AFTER-REPLACE, FAULT-AFTER-CONSUME* | fail-closed global block; no auto-resume |
| audit tampering | AUDIT-CLIENT-TAMPER, AUDIT-SINGLE-EDIT-DETECTED, AUDIT-MIDDLE-DELETE-UNDETECTED, AUDIT-TAIL-ROLLBACK | client blocked; single edit detected; middle deletion/rollback NOT detected |
| crash recovery | FAULT-* | fail-closed verified for process kills; power loss unverified |
| root/admin boundary | ADMIN-DIRECT-BYPASS, CLIENT-NO-SUDO, CLIENT-CANNOT-QUIESCE | root/admin can bypass; UID 503 cannot escalate via sudo/launchctl |
| malformed XPC | MALFORMED-XPC-CLIENT-SURVIVES, MALFORMED-AUTHORIZE-* | 10 client payloads survived; admin authorize type-confusion crash found |

## 6. Residual UNVERIFIED items

- Full `audit_token_t` verification (README declares not exposed); only peer uid/pid/asid observed.
- Kernel power-loss / filesystem crash durability; only process SIGKILL faults were injected.
- CREATE's link→unlink crash window (no fault point).
- A stale second broker main process (launchd owns the Mach name; not launched). The stale same-UID child was tested and is sufficient to reject a fence guarantee.
- Exhaustive malformed-message fuzzing, oversized message/memory-exhaustion limits, and denial-of-service pressure beyond one 1 MB action string.
- Duplicate nonce/idempotency-key semantics across separate admin authorizations (code does not check global uniqueness).
- Production signing/notarization, production launchd configuration or a production Human intent/presence mechanism (out of scope; this is a test prototype).

## 7. Initial conclusion (pre-fix; superseded by §8)

**Pre-fix disposition only.** The final verdict after the independent recheck is **NO_BLOCKING_FINDINGS** (§8.6).

The prototype demonstrates the intended **cross-UID target-write isolation**, **pinned-adhoc-caller authentication**, **one-shot grant enforcement**, and **fail-closed process-crash blocking**. It does **not** establish a human-authorization proof, a same-UID fencing/quiescence invariant, or audit tamper evidence.

**Blocking:** F-01 — `b9auditverify` accepts a truncated/middle-deleted chain as valid because it never verifies `prev` linkage. This must be fixed and the audit tests rerun before AUDIT INTEGRITY can be marked established. F-02 (FD leak), F-03 (privileged-parent TOCTOU), F-04 (test fault injection) and F-05 (admin-role malformed authorize crash) are real defects to fix but are not UID-503 → target-write or authorization-bypass findings.

*This is an independent red-team report, not a lead summary, and not an approval or production-readiness claim.*

## 8. Independent post-fix recheck (2026-12-14 20:24–20:25 CST)

After the lead announced fixes, I re-read the changed source, confirmed redeployment on the VM, and reran the relevant attacks from fresh reset states. I did **not** accept `tests/group_g_results.json` as proof; all values below come from my own commands. Evidence: `redteam_artifacts/recheck/deployment_state.txt`, `redteam_artifacts/recheck/recheck_results.json` (20 rows, all PASS), `redteam_artifacts/recheck/recheck_console.log`, and the recheck `audit_*.jsonl` snapshots. The original 53 attacks were not fully rerun; the recheck covered F-01, F-02, F-03, F-05 plus a create/update/replay smoke test and the F-04 configuration check.

**Deployment confirmed:** the running broker binary was rebuilt (mtime VM 04:22, CDHash changed from `f060a30fa2961e3151fbcbbc68f89d9d834dc794` to `0f8e31bd545bde3c8ffa86ec2cade31144a43eeb`), launchd shows it running, the host verifier `/tmp/b9auditverify` is the 20:22 build (116912 bytes) whose usage is now `b9auditverify <audit.jsonl> [head.json]`, and the source contains the announced validation changes. `B9_TEST_ENABLE_FAULT=1` is still configured (F-04).

### 8.1 F-01 — RESOLVED: audit verifier now checks linkage, sequence and optional head

The updated `b9auditverify.swift` (33 lines) compares `prev` to the previous record's hash, requires contiguous `seq` starting at 1, verifies the self-hash, and optionally checks a supplied head file's seq and hash. The recheck used an actual 30-record VM audit snapshot plus its `head.json`.

| Recheck ID | Verdict | Observed |
|---|---|---|
| RCHK-F01-VALID-WITH-HEAD | PASS | Verifier rc 0, `records=30`, `final_hash=570dd15d...fe80`, `errors=0`; equals status.seq 30 / status.audit_head / head.json. |
| RCHK-F01-VALID-WITHOUT-HEAD | PASS | rc 0, `records=30`, `errors=0` (optional head not required for a complete chain). |
| RCHK-F01-INDEPENDENT-PYTHON-CHECK | PASS | My separate Python checker (seq, prev-link, SHA-256 over canonical body) returned `records=30`, `errors=[]`. |
| RCHK-F01-DELETE-MIDDLE | PASS (attack detected) | Deleted a middle line of the 30-record snapshot. Without head: rc 1, `SEQ_MISMATCH at seq=17 expected=16`, `LINK_MISMATCH seq=17`, `errors=2`. With original head: rc 1, also `HEAD_SEQ_MISMATCH head=30 records=29`, `errors=3`. |
| RCHK-F01-DELETE-FIRST | PASS (attack detected) | Without head: rc 1, `SEQ_MISMATCH at seq=2 expected=1`, `LINK_MISMATCH seq=2`, `errors=2`; with head `errors=3`. |
| RCHK-F01-REORDER | PASS (attack detected) | Swapped records 4 and 5 (1-based): rc 1, three `SEQ_MISMATCH` and three `LINK_MISMATCH` lines, `errors=6`. |
| RCHK-F01-HEAD-HASH-MISMATCH | PASS (attack detected) | Untouched audit + valid seq but all-zero head hash: rc 1, `HEAD_HASH_MISMATCH`, `errors=1`. |
| RCHK-F01-HEAD-SEQ-MISMATCH | PASS (attack detected) | Untouched audit + correct head hash but seq 29: rc 1, `HEAD_SEQ_MISMATCH head=29 records=30`, `errors=1`. |
| RCHK-F01-TAIL-TRUNCATED-WITH-HEAD | PASS (attack detected) | Removed last 3 records, supplied original head: rc 1, `HEAD_SEQ_MISMATCH head=30 records=27`, `HEAD_HASH_MISMATCH`, `errors=2`. |
| RCHK-F01-NOHEAD-TAIL-LIMITATION | PASS (limitation confirmed) | Same truncated file without head: rc 0, `errors=0`. Tail truncation requires a trusted head snapshot / independent anchor. |
| RCHK-F01-HEAD-ROLLBACK-LIMITATION | PASS (limitation confirmed) | Truncated file + a matching rewritten head (seq 27, retained tail hash): rc 0, `errors=0`. Root/admin can rewrite both; this remains the declared boundary, not a verifier regression. |

**Disposition: F-01 resolved.** The verifier now rejects the deletion/reordering/head attacks that established the original blocking finding; my separate chain checker agrees on the valid snapshot. Remaining limits are explicit: (a) caller must supply a trusted head for tail-truncation detection — without it, a shortened but internally valid prefix passes; (b) root/admin can rewrite log+head, so no protection beyond that declared boundary. **AUDIT INTEGRITY is now established for the prototype within those limits.**

### 8.2 F-02 — RESOLVED: no target FD leak

Updated `b9brokerd.swift` calls `close(tfd)` after the same-FD read and before the final replace (line 264). After reset + CREATE + 3 authorized UPDATEs, `lsof -p <brokerpid> | grep -F target | wc -l` was **0 at every point**: `counts after create and each update = 0,0,0,0`. The only store-related FDs in `lsof` were the long-standing broker logs (`broker.out`, `broker.err`); no target FD and no growth. The pre-fix count grew 3→4→5. Disposition: **resolved**; no evidence of a new leak in this path.

### 8.3 F-03 — RESOLVED for the reproduced static after-authorize parent swap

Updated `executeTransaction` calls `allowedTarget(targetPath)` at entry (line 221) and again immediately before `FINAL_REPLACE_INTENT` (line 272). I repeated the original failure scenario with the external directory **mode 777** and its target file mode 666 (so the pre-fix code really could have renamed there — the earlier shape of this test with a root-owned 755 directory could only have produced `RENAME_FAILED`). After: reset+CREATE, authorize an UPDATE, then as admin move `store/current` aside and replace it with a symlink to `/tmp/rt2_toctou_parent`:

- execute reply: `{"error":"TARGET_PATH_REVALIDATION_FAILED","ok":false}`
- `/tmp/rt2_toctou_parent/B9_TEST_TARGET.txt` remained the old base content
- `store/current.real/B9_TEST_TARGET.txt` remained the old base content
- a fresh authorize attempt while the parent was still a symlink returned `BAD_TARGET_PATH`.

Disposition: **resolved for the reproduced static attack**. Both revalidation calls are present in source; the static test returned at the entry check, so the second check was not independently raced here. A concurrent same-UID/admin process can still race a check-to-rename window (and can already write the target directly), which is outside the cross-UID B+ guarantee. No UID-503 path exists to swap the parent.

### 8.4 F-05 — RESOLVED: required fields are type-validated; no admin-role crash

The new `validateRequest` type-checks all 12 required fields as strings before subsequent casts. I replaced each field in turn with numeric `123` in an otherwise valid admin authorize request. All 12 returned `BAD_TYPE_<field>` (including `BAD_TYPE_authorization_state`), the broker PID stayed **8617**, epoch stayed **1**, and the target was unchanged. The same bad-type authorize payload from UID 503 still returned `UNAUTHORIZED_ACTION_UID` without a crash. Disposition: **resolved**; no admin-role type-confusion crash was induced by the requested field class.

### 8.5 F-04 and post-fix smoke checks

- **F-04 remains by design:** launchd still sets `B9_TEST_ENABLE_FAULT=1`; the client-controlled `__fault` test capability is still present in the deployed prototype. It is test-only and must not ship in a non-test build.
- **Smoke:** after reset, CREATE → UPDATE → idempotent replay all succeeded; replay left inode/mtime/size unchanged; target hash was the expected new hash; UID 503 direct write was still denied (`Permission denied`). The fixes did not break the normal authorization/write path.
- **No new blocking finding** was introduced by the fixes in the checked areas.

### 8.6 Final verdict after recheck

**NO_BLOCKING_FINDINGS** for this isolated Phase 2E prototype after the fixes, based on the independent recheck above.

- **Resolved:** F-01 (audit verifier), F-02 (FD leak), F-03 (static parent-swap TOCTOU), F-05 (admin-role type-confusion crash).
- **Remaining declared limitation/test configuration:** F-04 test-only fault injection; same-UID `b9broker`/root bypass; procedural (not broker-enforced) quiescence and stale-child risk; epoch is application-level only; simulation-only Human authorization; ad-hoc signatures and no full audit token; optional trusted head anchor for audit tail rollback; process-kill-only recovery with power loss untested.
- **Property view after recheck:** TARGET WRITE ISOLATION — established across the UID boundary; CALLER AUTHENTICATION — established for the pinned-adhoc-cdhash + euid model; HUMAN ONE-SHOT AUTHORIZATION — one-shot mechanics established, **human proof not established**; WRITE-RECOVERY — fail-closed process-crash handling established (not power-loss tested); FENCING-QUIESCENCE — not a broker invariant; AUDIT INTEGRITY — established within the trusted-head/declared-rewrite limits above.

Final recheck VM state: broker running; target `ABSENT`; epoch 1; audit_seq 1; blocked null; no `/tmp/rt2_*` leftovers (PID 8854 after the final reset). The store was reset clean at the end of the recheck. Recheck evidence is in `redteam_artifacts/recheck/` (`recheck_results.json`, `all_results_combined.json`, `recheck_console.log`, `deployment_state.txt`, `final_state_after_recheck.txt`).

This remains an experimental, disposable prototype. This report is not a production-readiness claim or approval.
