# B9 G1 Phase 2E — B+ Split Store Prototype Design (Implemented Test Prototype)

- Date: 2026-12-14
- Status: **IMPLEMENTED IN DISPOSABLE VM — EXPERIMENTAL / DISPOSABLE / NOT FOR PRODUCTION**
- B+ : **EXPERIMENTAL / RESEARCH ONLY**
- G1: **CLOSURE NOT ACHIEVED**; B9: **NOT READY / NOT AUTHORIZED**; A1.1: **NOT AUTHORIZED**
- R-24: **PROPOSED / NOT ACCEPTED**; M2.1 baseline: **UNCHANGED**

> This is a Phase 2E test prototype in an isolated macOS VM. It is not a production architecture, production service, approved B9 path, risk acceptance, or Human authorization.

## 1. Scope and boundary

The prototype tests the **B+ Split Store** candidate:

- normal test client and same-UID adversarial process run as UID 503;
- broker daemon runs as UID 502 and owns the test store;
- test administrator/authorizer runs as UID 501 inside the VM and simulates Human approval;
- root/admin can bypass and is explicitly outside B+ defense;
- only guest test paths are used; the real AIPM workspace is not mounted/modified.

## 2. Components and source

All source files are delivered under `phase2e_prototype/` in the artifacts repository and are marked EXPERIMENTAL / DISPOSABLE / NOT FOR PRODUCTION.

| Component | Source | Purpose |
| --- | --- | --- |
| `b9brokerd` | `source/b9brokerd.swift` + `source/B9XPC.swift` | test LaunchDaemon/broker; role UID checks; pinned cdhash code-signature requirement; grant ledger; full test write transaction; audit; recovery blocking |
| `b9xpcctl` → `b9client` / `b9authorizer` | `source/b9xpcctl.swift` | generic JSON-over-XPC test client; two signed copies with different cdhashes and UIDs |
| `b9auditverify` | `source/b9auditverify.swift` | host verifier: self-hash + `prev` link + contiguous seq + optional head comparison |
| `b9quiesce.sh` | `tests/b9quiesce.sh` | root/admin Broker-UID quiescence gate |
| Python harness | `phase2e_harness.py`, `run_group_*.py` | SSH orchestration, request generation, resets, assertions |
| Tests/evidence | `tests/group_*_results.json`, audit snapshots | local test evidence |
| Independent review | `B9_G1_PHASE_2E_REDTEAM_REVIEW.md` | separate adversarial reviewer report (initial + recheck) |

## 3. Guest environment and ownership

- Store: `/Library/Application Support/AIPM-B9Test/store`, owner b9broker:staff, mode 700.
- Target: `store/current/B9_TEST_TARGET.txt` (mode 600, owner b9broker).
- Store subdirs: `current/`, `tmp/`, `backup/`, `journal/`, `evidence/`, `audit/`, `state/`, `state/grants/`, `logs/`.
- All ancestors through `/` are root/admin-owned and not writable by UID 503.
- Broker LaunchDaemon: `system/com.aipm.b9.testbroker`; Mach service `com.aipm.b9.testbroker`; `UserName=b9broker`; KeepAlive true.
- Test principal UIDs: b9admin 501, b9broker 502, b9client 503.
- Code signatures: ad-hoc; allowed caller cdhashes pinned by `NSXPCConnection.setCodeSigningRequirement`; UID role checks are separate from code identity.
- The broker environment includes test-only `B9_TEST_ENABLE_FAULT=1`; do not deploy this configuration. Fault injection is test-only.

## 4. Request/grant design

Canonical authorization request fields:

`change_id`, `request_id`, `caller`, `target_path`, `operation`, `expected_pre_hash`, `expected_post_hash`, `expiration`, `nonce`, `idempotency_key`, `authorization_state`, `audit_reference`.

Signed/admin authorizer supplies the canonical request plus content; broker validates field presence/types, target allowlist, hashes, expiration, operation/precondition shape, and stores the canonical request. Returned grant token is stored only as SHA-256 in the broker state. Execute sends same request + content + token; broker compares canonical request and recomputes content hash. Mutated request fields/paths/hashes fail.

Role boundaries:

- only UID 501 can `authorize`/`revoke`;
- only UID 503 can `execute`;
- wrong UID / wrong code-signing role tests were rejected.

This simulates Human approval through UID 501. **The "Human" step is not proven:** non-interactive SSH as b9admin (no presence factor) can authorize arbitrary content. Production Human-intent proof remains unresolved.

## 5. Transaction protocol (implemented test subset)

- Grant consumed durably before target write.
- Staging: temp file in protected store/tmp, fsync.
- Same-FD final reread/hash before final write.
- UPDATE: backup via new FD, fsync, reread/hash; target pre-hash check; `rename`; parent fsync; final hash/evidence.
- CREATE: expected-pre ABSENT; `link(tmp, target)` no-replace then unlink temp; parent fsync; final hash/evidence.
- Journal states: `STARTING → INTENT_PERSISTED → [BACKUP_VERIFIED] → STAGED_SAME_FD_VERIFIED → FINAL_REPLACE_INTENT → FINAL_HASH_VERIFIED → VERIFIED`.
- Evidence JSON written after verification.
- Broker-only audit append with SHA-256 chain; verifier checks linkage/seq and optional head.
- Process-crash faults: `after_consume`, `before_replace`, `after_replace`; restart marks unfinished journal `RECOVERY_BLOCKED`; blocked state makes new writes fail closed; no auto-resume. `after_consume` has no journal; retry is `STALE_EPOCH`; fresh grant can proceed.
- Epoch: broker increments generation on startup; grants bind to epoch; unexecuted pre-restart grants are `STALE_EPOCH`.
- Epoch is application-level only; it does not fence old same-UID broker children/old FDs.

## 6. Path validation and controls

- Request target must exactly equal the hard-coded test target; symlink/traversal/other paths return `BAD_TARGET_PATH`.
- Parent and existing target must not be symlinks at authorize; execution now revalidates `allowedTarget` at entry and before final intent (mitigates the reproduced static parent-swap defect).
- Final target symlink is replaced by rename, not followed; an external hardlink is not affected by rename of target.
- Tests confirmed UID 503 direct create/append/unlink/hardlink/symlink/chmod/chown/rename attempts are denied.
- Pre-existing writable FDs survive chmod/chown (observed), so migration requires quiescence. `b9quiesce.sh` (root/admin) boots out, kills b9broker-UID processes, verifies no store FD via lsof, then bootstraps. It is procedural, not broker-enforced.

## 7. Audit design and limits

- Broker-only append to protected store/audit/audit.jsonl; fsync each record.
- Record hash = SHA-256(prev_head + canonical(record without hash)); head.json stores seq/hash.
- Verifier (post-fix) checks self-hash, contiguous seq, previous-hash linkage, and optional head hash/seq.
- Client tamper denied. Deleting/reordering records and head mismatch detected after fix.
- A trusted head snapshot is required for tail-truncation detection; truncation plus matching head rewrite is accepted (root/admin can rewrite log+head). Root/admin rewrite is outside B+ guarantee. Audit rotation is **not implemented** in this prototype.
- Full audit_token_t not exposed via tested NSXPCConnection surface; peer UID/PID/auditSessionIdentifier recorded; UNVERIFIED.

## 8. Test-only limitations / not established

- Human presence/intent authentication (UID-501 simulation only).
- Fencing/quiescence as broker/OS invariant (requires procedural admin gate).
- Power-loss durability and CREATE link→unlink crash window.
- Production signing/notarization, production service/path migration, full B9 landing protocol.
- Audit rotation and external trusted anchor; root/admin tamper.
- Full audit token; exhaustive fuzzing/DoS limits.

These limits remain explicit in the final assessment and independent review.
