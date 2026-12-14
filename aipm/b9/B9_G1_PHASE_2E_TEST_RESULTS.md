# B9 G1 Phase 2E — Test Results

- Date: 2026-12-14
- Phase: **2E — B+ Split Store isolated prototype validation**
- Environment: disposable macOS 27.2.1 VM created with Apple Virtualization.framework
- Test status: **COMPLETE FOR ISOLATED PROTOTYPE; LIMITED AND NOT PRODUCTION-READY**
- B+ : **EXPERIMENTAL / RESEARCH ONLY**
- G1: **CLOSURE NOT ACHIEVED**; B9: **NOT READY / NOT AUTHORIZED**; A1.1: **NOT AUTHORIZED**
- R-24: **PROPOSED / NOT ACCEPTED**; M2.1 baseline: **UNCHANGED**

> Every positive result is scoped to this disposable VM, ad-hoc signatures, and simulated admin authorization. Results do not establish production security, production identity, or Human intent.

## 1. Test method and counts

- Lead-test records: **56 rows** in `tests/group_*_results.json`: **52 PASS**, **4 UNVERIFIED/known-limitation** rows (never counted as property PASS).
- Independent red-team: **54 initial structured attack rows** plus **20 independent recheck rows** in `redteam_artifacts/recheck/recheck_results.json`.
- Initial independent verdict: **BLOCKING FINDING F-01** (audit verifier did not check chain linkage) plus non-blocking defects F-02–F-05.
- After fixes: independent verdict **NO_BLOCKING_FINDINGS**; F-01, F-02, F-03, F-05 resolved; F-04 remains test-only fault injection.
- Test VM was left with broker running, store reset clean after review (target ABSENT, epoch 1, audit_seq 1).

> **Post-test closure annotation (does not alter test records):** The preceding bullet describes the handoff state immediately after the independent recheck (~20:25 CST). Before shutdown the lead verified clean state again (target ABSENT, epoch 1, audit_seq 1, blocked null), then issued guest `shutdown -h now`. The host VM runner did not self-exit and was terminated after shutdown; by the closure audit no VM process or disk handle remained. The guest broker is therefore not running now. See `B9_G1_PHASE_2E_CLOSURE_AUDIT.md`.

## 2. Security-property results (separate statuses)

| Required property | Result | Evidence |
| --- | --- | --- |
| **ISOLATED ENVIRONMENT VALIDATION** | **PASS** | real separate VM; host unchanged; see isolated environment report |
| **TARGET WRITE ISOLATION** | **PASS across UID boundary** (UID 503); **not established** vs b9broker UID 502 or root/admin (declared boundary) | store 700/target 600/root ancestors; direct append/unlink/hardlink/symlink/chmod/chown/rename all denied; broker is only UID-503 writer path; tests T1-* |
| **CALLER AUTHENTICATION** | **PASS for ad-hoc prototype model**; full audit_token_t UNVERIFIED | NSXPC code-signature requirement pinned two cdhashes + EUID role gate; rogue and same-identifier/different-cdhash rejected; exact copy accepted (same code identity); T2-* |
| **HUMAN ONE-SHOT AUTHORIZATION** | **PARTIAL — one-shot mechanics PASS; HUMAN authorization NOT ESTABLISHED** | UID-501 admin simulation can authorize arbitrary content with no TTY/presence factor; token/replay/expiry/revoke/change-binding tests pass; T3-* |
| **WRITE / RECOVERY PROTOCOL** | **PASS for tested process-crash scope; UNVERIFIED power-loss + CREATE link→unlink window** | staging, same-FD hash, backup verify, journal, no-replace, replace, evidence, fault blocking; T4-* |
| **FENCING / QUIESCENCE** | **NOT ESTABLISHED as broker/OS invariant**; procedural admin gate works | epoch rejects unexecuted grants; surviving b9broker-UID child wrote target via old FD after launchctl restart; b9quiesce.sh killed and verified no store FDs; T5-* |
| **AUDIT INTEGRITY** | **PASS after F-01 fix within explicit limits**; audit rotation NOT IMPLEMENTED | client cannot write; self-hash/link/seq + optional trusted head detect deletions/reordering/head mismatch; root/admin can rewrite head+log; T6-* |
| **INDEPENDENT RED-TEAM** | **NO_BLOCKING_FINDINGS after F-01 fix and recheck** | separate `B9_G1_PHASE_2E_REDTEAM_REVIEW.md`; 54 initial + 20 recheck rows; not production approval |
| **SECURITY DESIGN ADEQUACY** | **NOT ESTABLISHED** | human intent, same-UID broker fencing, audit rotation/anchor, power-loss all outstanding |
| **IMPLEMENTATION READINESS** | **NOT READY** | test-only source, ad-hoc signing, test config; no production service/path/implementation approval |

No single PASS implies another property PASS.

## 3. T1 — Target write isolation (cross-UID)

Passed tests (lead + independent):

- direct UID-503 read/append/unlink/hardlink/symlink/chmod/chown/rename directory attempts all failed with Permission denied; target hash/epoch unchanged;
- `/` through store ancestors owned by root/admin, store `drwx------` b9broker, target `-rw-------` b9broker;
- broker write path is staged temp + fsync + same-FD hash + rename/link, not client target writes;
- *target symlink substitution* at authorize rejected; *final-file swap after authorize* is safe (rename replaces symlink entry, does not follow);
- pre-existing writable FD survives chmod/chown: after migration it can still write (reproduced; requires quiescence);
- old FD to replaced inode after UPDATE cannot alter new target;
- UID-503 cannot use sudo or launchctl kickstart.

Defects found and fixed during validation:

- F-02: per-transaction RW FD leak fixed (`lsof` target FD count 0 after three updates; independent recheck).
- F-03: static parent-directory swap after authorization now rejected by execution-time path revalidation (`TARGET_PATH_REVALIDATION_FAILED`; no outside write). Residual privileged TOCTOU race is outside cross-UID boundary; not claimed fully race-free.

**Boundary:** UID 502 (broker) and root/admin can write target directly without broker; this is the declared B+ boundary and reproduced. The protection is not against same principal.

## 4. T2 — Broker authentication

Passed tests:

- XPC peer EUID 503, broker UID 502; peer PID/auditSessionIdentifier recorded;
- UID 503 cannot authorize/revoke; UID 501 cannot execute; caller field spoofing does not alter role;
- different signature identifier `b9rogue` rejected; same identifier with different cdhash (`b9fakeclient`) rejected after cdhash pin;
- exact copy of signed `b9client` accepted (same cdhash) — code identity, not path identity;
- wrong-role binary execution still follows EUID gate; malformed UID-503 XPC payload survived (10 cases).

Limits: ad-hoc signatures (no Team ID/Developer ID); `NSXPCConnection` exposes peer UID/PID/audit session, not a full public audit token; `audit_token_t` UNVERIFIED. Code signature does not prove Human intent.

## 5. T3 — One-shot/human authorization

Passed authority-binding tests:

- mutated change_id/path/hash rejected (`AUTHORIZATION_MISMATCH`), target unchanged;
- consumed grant replay returns only stored result (`idempotent:true`, same tx, no rewrite/inode/mtime change); new valid grants still work after rejected mutation;
- expiry → `EXPIRED`; revoked → `REVOKED`; cross-Change-ID reuse rejected; token change rejected;
- broker crash after consumption: retry → `STALE_EPOCH`, target unchanged; after restart fresh grants permitted only when no unfinished journal;
- authorized one-shot execution succeeds once and produces expected target/evidence.

**HUMAN part NOT established:** all grants in tests were issued by non-interactive SSH UID 501 (b9admin) with NOPASSWD root, no Touch ID/UI/presence factor. This is a test simulation, not a production human-intent proof.

## 6. T4 — Write/recovery protocol

Passed tests:

- CREATE with expected pre ABSENT, no-replace `link`; CREATE when target exists → `TARGET_EXISTS`;
- UPDATE expected pre hash, backup created/verified, same-FD reread/hash, `os.replace`-style rename, parent fsync, final hash and evidence;
- pre-hash mismatch → `PRE_HASH_MISMATCH`; content/expected post mismatch at authorize → `AUTHORIZE_CONTENT_HASH_MISMATCH`;
- journal reaches VERIFIED; evidence content matches expected; backup hash equals prior target;
- process-fault before replace → target unchanged, journal RECOVERY_BLOCKED, blocked state; new valid grant → `RECOVERY_BLOCKED`; after replace → target new, blocked, no auto-complete; after consume → no journal, retry STALE_EPOCH;
- post-fix FD leak and parent TOCTOU regressions pass; admin malformed field type returns BAD_TYPE, no crash.

Limits: fsync calls exist but actual power-loss/kernel crash not tested. CREATE link→unlink crash window not fault-injected. Process kill is abrupt exit(137), not kernel crash; results cannot be extrapolated to power-loss durability.

## 7. T5 — Fencing/quiescence

Passed:

- 8 concurrent same-grant executes: one non-idempotent success, seven idempotent results; one target write;
- unexecuted grant after broker restart → STALE_EPOCH; epoch persists/advances;
- root/admin `b9quiesce.sh`: during a live b9broker-UID child holding target FD, bootout → kill all b9broker UID processes → root lsof verifies no store FD → bootstrap; gate output `QUIESCE_OK`, target unchanged, epoch advanced;
- qgate path is root-only (UID 503 cannot invoke launchctl).

**FAIL as invariant:** `launchctl kickstart -k` kills managed broker main but not a surviving same-UID b9broker child; that child wrote via old FD after epoch bump. Epoch is application-level, not a kernel fence. Quiescence is procedural, not enforced by broker. Same principal/root bypass remains outside guarantee.

## 8. T6 — Audit integrity / recovery

- client UID 503 cannot modify audit (Permission denied);
- normal audit chain: verifier report records=20/30, final hash equals status head, errors=0;
- F-01 initial blocking: old verifier accepted middle deletion/reorder because it didn't check `prev` linkage. Fixed verifier checks self-hash, prev-link, contiguous seq, optional head hash/seq;
- after fix: middle delete, first delete, reorder, head mismatch, tail truncation with original head all rejected (independent recheck 20 rows all PASS);
- admin single-field edit detected; restoring original verifies; tail truncation + matching rewritten head is accepted (root/admin rewrite outside guarantee);
- audit rotation **not implemented / NOT TESTED**;
- full audit token UNVERIFIED; power-loss not tested.

## 9. Independent red-team disposition

Initial independent review: **BLOCKING F-01** (verifier accepted broken chain), plus F-02 FD leak, F-03 privileged parent TOCTOU, F-04 test fault injection enabled, F-05 admin malformed authorize crash.

Fixes: F-01 chain/link/seq/head verifier; F-02 close staging FD; F-03 execute-time path revalidation; F-05 request field type validation. Independent recheck: **NO_BLOCKING_FINDINGS**; F-01/F-02/F-03/F-05 resolved. F-04 remains explicitly test-only fault injection in deployed prototype. See the separate red-team report; this is not Human approval.

## 10. Gate to next phase

Current results justify only continuing **research/prototype work**, not production implementation. Unresolved before any B+ security adequacy claim: human intent proof, same-UID stale broker/fencing, audit rotation/trusted anchor, power-loss durability, production signing/audit token, and full B9 protocol integration.

```text
ISOLATED ENVIRONMENT VALIDATION: PASS
TARGET WRITE ISOLATION: PASS ACROSS UID BOUNDARY / NOT SAME-PRINCIPAL OR ROOT
CALLER AUTHENTICATION: PASS FOR AD-HOC PROTOTYPE / FULL AUDIT TOKEN UNVERIFIED
HUMAN ONE-SHOT AUTHORIZATION: PARTIAL — HUMAN PROOF NOT ESTABLISHED
WRITE/RECOVERY PROTOCOL: PASS PROCESS-CRASH SCOPE / POWER-LOSS UNVERIFIED
FENCING/QUIESCENCE: NOT ESTABLISHED AS BROKER INVARIANT — PROCEDURAL GATE
AUDIT INTEGRITY: PASS WITH TRUSTED HEAD LIMIT / ROTATION NOT IMPLEMENTED
INDEPENDENT RED-TEAM: NO_BLOCKING_FINDINGS AFTER F-01 FIX
SECURITY DESIGN ADEQUACY: NOT ESTABLISHED
IMPLEMENTATION READINESS: NOT READY
B+ : EXPERIMENTAL / RESEARCH ONLY
R-24: PROPOSED / NOT ACCEPTED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
M2.1 BASELINE: UNCHANGED
```
