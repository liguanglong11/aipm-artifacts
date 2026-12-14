# B9 G1 Phase 2F — Independent Red-Team Question List

- Date: 2026-12-14
- Nature: **RESEARCH / PROPOSAL ONLY — questions, not findings or approval**
- Associated plan: `B9_G1_PHASE_2F_RESEARCH_PLAN.md`
- B+ : **EXPERIMENTAL / RESEARCH ONLY**
- G1: **CLOSURE NOT ACHIEVED**
- B9: **NOT READY / NOT AUTHORIZED**
- A1.1: **NOT AUTHORIZED**
- R-24: **PROPOSED / NOT ACCEPTED**
- M2.1 baseline: **UNCHANGED**

> These questions must be answered by an independent adversarial reviewer with real commands/tests in a separately authorized isolated environment where applicable. A design assertion or developer self-review is not an answer. Each answer must record environment, steps, expected, actual, evidence, and PASS / FAIL / UNVERIFIED. Do not interpret a successful answer as production approval.

## A. F1 — Same-UID broker fencing

| ID | Question the reviewer must test/answer |
| --- | --- |
| **F1-RT-01** | Under the proposed different-principal design, can a process at the ordinary user UID write any target store path or ancestor? Include append, unlink, rename, symlink/hardlink, chmod/chown attempts. |
| **F1-RT-02** | Can a surviving process with the **broker principal** UID (old child, forked worker, or old FD holder) write the target after a service restart or epoch bump? Reproduce with an actual FD, not just a model. |
| **F1-RT-03** | Does launchd `bootout`, `kickstart -k`, `launchctl kill`, or process-group cleanup kill every broker-UID writer? Test a child that changes process group and one launched outside the job. |
| **F1-RT-04** | What proof does the design require before a new broker generation starts? Is "no broker UID processes remain" or "no open target/store FDs remain" actually checkable with root tools, and are probes race-free? |
| **F1-RT-05** | Can an unprivileged user invoke or influence the broker via its UID, launchd, Mach service, environment, config, binary path, socket, or XPC endpoint? |
| **F1-RT-06** | If per-generation UIDs are proposed, can an old UID retain a directory FD, open file, hardlink, ACL grant, or copied path after reownership? Does chown actually stop every old write path? |
| **F1-RT-07** | If Endpoint Security/MAC is proposed, can it actually deny same-UID file opens/renames under policy? What are the entitlement, deployment, failure-mode, availability and root/admin kill-switch costs? |
| **F1-RT-08** | Does the architecture silently assume "no other process will ever run as broker" while failing to enforce it? What happens if an admin manually runs a helper as that UID? |
| **F1-RT-09** | If only procedural root/admin quiescence works, is that clearly labeled manual rather than OS-enforced? Does the design fail closed if the quiescence check cannot be completed? |
| **F1-RT-10** | Can an authenticated-content model (if proposed as an alternative) prevent forged formal bytes, while still allowing availability destruction by same-UID? Does that satisfy the chosen B+ requirement or does it redefine it? |

## B. F2 — Human intent

| ID | Question the reviewer must test/answer |
| --- | --- |
| **F2-RT-01** | Does the built-in LocalAuthentication prompt expose enough structured fields to display Change ID, target path, operation, expected_pre_hash and expected_post_hash? Or is it only a caller-supplied reason string plus a boolean? |
| **F2-RT-02** | Can a same-UID process invoke the authorized confirmation UI or LocalAuthentication prompt with a malicious/different operation and obtain a valid-looking authorization? |
| **F2-RT-03** | Does any approval signature cover **all** immutable request fields (canonical bytes), not just "yes" or a screenshot string? Attempt field mutation after confirmation. |
| **F2-RT-04** | Can a boolean LocalAuthentication result, UI approval, or previously signed digest be replayed across requests, Change IDs, restarts, or expiry? Demonstrate. |
| **F2-RT-05** | Is the signing key guaranteed to require Human presence for each use? Does the design test `SecAccessControl`/Secure Enclave behavior, or just assume it? What happens without Touch ID / with passcode fallback? |
| **F2-RT-06** | Can a same-UID process spoof the UI (window overlay, accessibility injection, renamed app, copied signed app, stale screen, focus change) and cause the Human to confirm something different from the displayed digest? |
| **F2-RT-07** | Are the full pre/post hashes actually displayed (not truncated/folded/hidden), and are they the broker-authenticated values rather than caller-supplied display text? |
| **F2-RT-08** | Are authorization revocation, expiry, one-shot consumption and audit references bound and durable across broker crash/restart? |
| **F2-RT-09** | Would a non-interactive admin-UID shell or background process be able to approve? If yes, the design must not call that Human intent. |
| **F2-RT-10** | If no trustworthy display/signature is feasible, does the plan record a NO-GO for strict Human intent instead of substituting UID or code signature? |

## C. F3 — Power-loss durability

| ID | Question the reviewer must test/answer |
| --- | --- |
| **F3-RT-01** | Does the test actually kill the VM/hypervisor abruptly (not graceful shutdown, not guest `kill`), and does it restart from the same disk image without resetting to a clean snapshot? |
| **F3-RT-02** | Does the durability claim distinguish guest `fsync`, `F_FULLFSYNC`, directory fsync, backup fsync, host cache, and host power failure? Are fsync/link/rename return values checked? |
| **F3-RT-03** | What state is recovered after a crash at each durable boundary (temp, journal, backup, pre-rename, CREATE link/unlink, post-rename, evidence)? Is a partial commit ever reported as VERIFIED? |
| **F3-RT-04** | Does the broker ever auto-resume or re-execute after ambiguity? Do consumed/unknown grants remain blocked across restart? |
| **F3-RT-05** | Can a CREATE `link`→`unlink` crash leave target present plus temp leftover, and does the sequence still fail closed or incorrectly retry? |
| **F3-RT-06** | Is VM disk synchronization mode explicit (e.g. `VZDiskImageSynchronizationMode.full`) and recorded? Is a successful VM test overgeneralized to all physical storage? |
| **F3-RT-07** | Is a torn/corrupt journal or audit record detected and isolated, or could it cause erroneous recovery? |
| **F3-RT-08** | Does the test verify whether a crash after durable journal intent but before final write can ever duplicate an operation or lose evidence? |

## D. F4 — Audit integrity

| ID | Question the reviewer must test/answer |
| --- | --- |
| **F4-RT-01** | Can a non-admin client modify, append, truncate, delete, reorder, or read the audit/store directly? Include symlink/path substitution attempts. |
| **F4-RT-02** | Does the verifier check self-hash, `prev` linkage, contiguous sequence, and trusted head? Can deletion of the first/middle record or reordering pass? |
| **F4-RT-03** | Can admin/root truncate the tail and rewrite the matching mutable head? Is such rollback detected without an external trusted anchor? Answer honestly. |
| **F4-RT-04** | What anchor is actually independent of root/admin? Is a local second file/another process/snapshot really an anchor against a root attacker? |
| **F4-RT-05** | Does audit rotation preserve sequence/link continuity and detect missing/duplicated/reordered segments, with crash windows tested? |
| **F4-RT-06** | Are audit record fields, caller evidence, grant/request IDs, hashes, fsync/evidence references complete and consistent with the actual write transaction? |
| **F4-RT-07** | Can an external anchor be rolled back, replayed, or made unavailable by a same-UID or root process? What is the availability behavior if the anchor service is offline? |
| **F4-RT-08** | Does the design claim a hash chain "prevents" root rewriting? It must not; verify the report says detection only, with limitations. |

## E. General / closure-audit questions

| ID | Question |
| --- | --- |
| **GEN-RT-01** | Does the closure audit correctly distinguish review-time "VM running" from post-test "VM off"? Is the historical evidence preserved without rewriting? |
| **GEN-RT-02** | Are all sensitive host artifacts (guest private key, password files, test tokens) identified, kept out of published artifacts, and not deleted from the work directory? |
| **GEN-RT-03** | Does the audit report the full 179 untracked AIPM files and 20,416 ignored entries rather than simply "git baseline unchanged"? |
| **GEN-RT-04** | Does any Phase 2F plan accidentally imply implementation authorization or acceptance of R-24/B9/A1.1? |
| **GEN-RT-05** | Are unverified claims (audit token, power loss, Human intent, root/admin boundary, production service) marked UNVERIFIED and not promoted by a partial PASS? |

## Required answer format

Each answer: `id | environment | attack conditions | exact steps | expected | actual | evidence/log path | PASS/FAIL/UNVERIFIED`. Reviewer must not treat the lead's results or source review as a substitute for an independent execution. A clean result is scoped to the tested environment and is **not** production approval, risk acceptance, B9 READY, or A1.1 authorization.
