# B9 G1 Phase 2E — B+ Split Store Prototype Design (Design Only)

- Date: 2026-12-14
- Status: **DESIGN ONLY — NOT IMPLEMENTED DUE ENVIRONMENT PRECHECK STOP**
- Marking required on any future code: **EXPERIMENTAL / DISPOSABLE / NOT FOR PRODUCTION**
- B+ : **EXPERIMENTAL / RESEARCH ONLY**
- G1: **CLOSURE NOT ACHIEVED**; B9: **NOT READY / NOT AUTHORIZED**; A1.1: **NOT AUTHORIZED**
- R-24: **PROPOSED / NOT ACCEPTED**; M2.1 baseline: **UNCHANGED**

> No source code exists for this phase. Phase 2E environment precheck failed before prototype implementation was allowed. This document defines the intended disposable prototype and acceptance tests for a future separately approved VM phase. It is not an implementation, production design, or approval.

## 1. Design boundary

The prototype would test the **B+ Split Store** candidate only inside a disposable macOS VM:

- User workspace remains user-owned; formal state becomes broker-owned.
- The broker is the only principal with effective write permission to the test formal store; the normal client and same-UID adversarial client do not have write permission to the store or any ancestor path.
- The prototype must be destroyed/snapshotted and never touch the real `AIPM-Workspace`, real B9 paths, real user accounts, real ACLs, or production launchd services.
- Root/admin is trusted in the VM for setup and quiescence verification; root is outside B+ defense.

## 2. Isolated environment layout (future)

```text
SHARED HOST: no shared folder / no real AIPM path
Disposable macOS VM (snapshot S0, no real credentials/network)
  root/admin: install test launchd service, create test principals, verify quiescence
  test broker principal (e.g. _b9_test_broker): owns store
  test client UID (e.g. b9client): ordinary AIPM client
  adversarial process: same UID as test client; tries direct writes/bypass
  test store: /Library/Application Support/AIPM/B9Phase2EStore (example)
    lock/ temp/ formal/ current/ backup/ journal/ evidence/ audit/
  all ancestors from / to store: root-owned, not client-writable
  test LaunchDaemon + XPC endpoint (test only; no production service)
  test runner: records log, hashes, snapshot IDs, exit codes
```

All names/paths are illustrative and must be chosen and recorded during a future VM precheck; none is an approved production path.

## 3. Components to implement only after precheck PASS

### 3.1 Disposable Formal Store

- Separate test-only directory; owner: broker principal; user has read only (or no access).
- Subpaths: `formal/` (test L-like files), `staging/`, `backup/`, `journal/`, `evidence/`, `audit/`, `state/`.
- All ancestors root/broker-owned; no client write/rename capability.
- Initialization records baseline hashes and permissions.

### 3.2 Test Write Broker

- Runs only in the VM as the dedicated test principal via test LaunchDaemon; accepts only a narrow test API.
- Validates peer identity/signature (where available), operation grant, canonical request envelope, target allowlist, expected pre/post hashes, nonce, expiry, idempotency, authorization state, and audit reference.
- Owns temp FD and performs the complete write transaction. It must not delegate target writes to the client.
- Not a production service; test endpoint/name/certificate must be unique and visibly marked.

### 3.3 Test Client

- Simulates a normal AIPM client. It submits a bounded request and receives receipt; it has no direct store write.
- No code path may fall back to direct filesystem writes.

### 3.4 Adversarial Client / harness

- Runs under the **same client UID**. Attempts direct create/modify/unlink/rename/hardlink/symlink attacks, stale/replayed request, modified fields, wrong Change ID, expired/revoked grant, same-signed-client use without a valid grant, and directory/path replacement.
- May use multiple processes and pre-opened writable FDs before a permission migration to test revocation limits.

## 4. Authorization envelope and state

Minimum canonical fields:

`change_id, request_id, grant_id, caller_identity, target_path, operation, expected_pre_hash, expected_post_hash, expiration, nonce, idempotency_key, authorization_state, audit_reference, policy_version, broker_version, human_approval_ref`.

Design expectations:

- Signature/MAC or equivalent binds all fields; canonical serialization; no ambiguous encoding.
- Broker validates grant against Human approval reference; UID/code signature alone never equals Human approval.
- One-shot atomically consumed in durable protected state. Duplicate request returns a stored result only; no re-execution.
- Revocation/expiry durable; replay after crash/restart fails.
- Unknown/partial after crash → STOP/BLOCKED; not auto-retry.
- `expected_pre_hash` and `expected_post_hash` are checked inside broker; target path allowlist and ancestors are validated without symlink/alias escape.

## 5. Minimum transaction state machine

```text
REQUEST_RECEIVED → AUTH_VALIDATED → GRANT_RESERVED/CONSUMED
→ LOCK_ACQUIRED → STAGED_TEMP_FSYNCED → INTENT_PERSISTED_FSYNCED
→ [UPDATE] BACKUP_VERIFIED_FSYNCED → TARGET_PRECONDITION_OK
→ SAME_FD_FINAL_HASH_OK → CREATE no-replace | UPDATE os.replace
→ PARENT_FSYNCED → FINAL_HASH_OK → POST_EVIDENCE/VERIFIED → AUDIT
```

Failures at any step: STOP/BLOCKED; no automatic retry; preserve evidence. R-19/R-23 constraints remain unchanged.

## 6. Future T1–T6 validation plan

| Test area | Required tests (future) | PASS requires |
| --- | --- | --- |
| **T1 Target write isolation** | Client direct create/update/unlink; same-UID adversary; symlink/hardlink/rename/directory replacement; ancestor protection; pre-opened FD after permission change | Normal user and attacker receive permission denied for all protected target/ancestor writes; broker is sole effective writer. Old FD behavior is explicitly characterized and cannot be assumed revoked. |
| **T2 Broker authentication** | XPC peer UID/EUID, audit token where public API verified, code signing identity/designated requirement, same signed client, unauthorized API, entitlement absence | Broker records real peer identity; denies unauthorized calls; code signature alone never grants Human operation authorization. |
| **T3 Human one-shot authorization** | Field mutation, replay, repeat consumption, expiry, revocation, crash duplicate, cross-Change-ID reuse | Only exact immutable request once; all altered/replayed/expired/cross-ID attempts denied. |
| **T4 Write protocol** | staging/journal/backup verification, pre-hash, same-FD reread, CREATE no-replace, UPDATE replace, fsync, evidence, STOP, recovery | Every success/failure state accounted; no weak variant replaces approved B9 rules. |
| **T5 Fencing/stale process** | concurrent requests, broker crash/restart, stale request/process, old FD/child, duplicate, fencing token, Broker-UID quiescence gate | Stale requests denied; same-principal old broker/child cannot be “fenced” by token and must be proven gone by admin quiescence or STOP. |
| **T6 Audit/recovery** | broker-only append, hash chain, rotation, crash/partial commit, restart consumption, client tamper, admin tamper detection | Client cannot modify audit; chain detects editing only relative to trusted anchor; root/admin rewrite is not prevented. |

Each future test result must record environment/snapshot, attack condition, steps, expected, actual, logs/evidence, and PASS/FAIL/UNVERIFIED. A successful test is scoped to the disposable VM only.

## 7. Quiescence and source rules

- Before any new broker generation, admin/root in the VM must stop all broker-principal processes, verify no old child/FD remains, then restart only the new signed test binary; otherwise STOP.
- “Old FD survives chmod/chown” must be tested by opening a writable FD before ownership change and observing results; no automatic assumption.
- No production code/accounts/paths; no real workspace mounts; no real secrets.
- All source/config/tests must carry `EXPERIMENTAL / DISPOSABLE / NOT FOR PRODUCTION`.

## 8. Prototype deliverables not produced in this phase

Because Phase 2E stopped at precheck:

- no prototype source, build files, test code, or test execution was produced;
- no independent prototype red-team report exists;
- `B9_G1_PHASE_2E_TEST_RESULTS.md` records **NOT RUN** for every T1–T6 test.

Only after Human separately approves/provides an isolated VM may this design be implemented and attacked. This design is not a guarantee.
