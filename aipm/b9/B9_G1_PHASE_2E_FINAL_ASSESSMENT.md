# B9 G1 Phase 2E — Final Assessment

- Date: 2026-12-14
- Phase: **2E — B+ Split Store isolated prototype validation**
- Final phase status: **BPLUS_ISOLATED_PROTOTYPE_VALIDATION_COMPLETE_WITH_LIMITATIONS**
- Scope: **EXPERIMENTAL / DISPOSABLE / NOT FOR PRODUCTION**
- B+ : **EXPERIMENTAL / RESEARCH ONLY**
- G1: **CLOSURE NOT ACHIEVED**
- B9: **NOT READY / NOT AUTHORIZED**
- A1.1: **NOT AUTHORIZED**
- R-24: **PROPOSED / NOT ACCEPTED**
- M2.1 baseline: **UNCHANGED**

> **Post-test final-state annotation (Phase 2E Closure Audit, 2026-12-14):** The test VM was later shut down after its final clean-store verification. No host VM process or open disk-image handle remained at the closure audit; the guest broker is not running now. The test-time state statements remain as recorded; see `B9_G1_PHASE_2E_CLOSURE_AUDIT.md`.

## 1. Overall result

A disposable, isolated macOS 27.2.1 VM was created via Apple Virtualization.framework without modifying host accounts, permissions, ACLs, launchd services or the real AIPM workspace. A minimal B+ Split Store test broker/prototype was implemented and attacked.

The prototype established **cross-UID target-write isolation** for the ordinary UID-503 client and same-UID adversarial process. It also demonstrated pinned-ad-hoc caller authentication, one-shot grant mechanics, process-crash fail-closed recovery, and a repaired audit hash-chain verifier. The independent red-team found one blocking audit-verifier defect and four non-blocking defects; after fixes it independently rechecked and returned **NO_BLOCKING_FINDINGS**.

It did **not** establish a production Human-intent proof, a broker-enforced stale-UID fencing/quiescence invariant, audit rotation, power-loss durability, or production deployment readiness.

## 2. Required separate statuses

| Dimension | Status |
| --- | --- |
| **ISOLATED ENVIRONMENT VALIDATION** | **PASS** — separate disposable VM, host unchanged |
| **TARGET WRITE ISOLATION** | **PASS across UID boundary** (UID 503); **NOT established** against same-UID b9broker UID 502 or root/admin (declared boundary) |
| **CALLER AUTHENTICATION** | **PASS for ad-hoc prototype** (NSXPC code-signing requirement with pinned cdhashes + EUID role checks); full audit_token_t / production signing UNVERIFIED |
| **HUMAN ONE-SHOT AUTHORIZATION** | **PARTIAL** — one-shot/replay/expiry/revoke/change-binding mechanics PASS; **HUMAN authorization NOT ESTABLISHED** (UID-501 admin simulation only) |
| **WRITE / RECOVERY PROTOCOL** | **PASS for process-crash scope**; actual power-loss and CREATE link→unlink crash window UNVERIFIED |
| **FENCING / QUIESCENCE** | **NOT ESTABLISHED as broker/OS invariant**; epoch is application-level; root/admin procedural `b9quiesce.sh` gate worked but is not enforced by broker |
| **AUDIT INTEGRITY** | **PASS after F-01 fix, within explicit limits** — verifier detects deletion/reordering/head mismatch; trusted head required; root/admin can rewrite; audit rotation NOT IMPLEMENTED |
| **INDEPENDENT RED-TEAM** | **NO_BLOCKING_FINDINGS after F-01 fix and independent recheck**; not production approval |
| **SECURITY DESIGN ADEQUACY** | **NOT ESTABLISHED** for production B+ |
| **IMPLEMENTATION READINESS** | **NOT READY** |

No single PASS implies another status.

## 3. What was validated

- UID 503 direct append/unlink/hardlink/symlink/chmod/chown/rename attacks denied; root-owned ancestor chain and 700/600 store/target evidence.
- Broker is only UID-503 ordinary write path; full test transaction has staging, same-FD hash, backup verification, no-replace CREATE, UPDATE rename, fsync, evidence, journal, audit.
- Pinned cdhash NSXPC caller requirement; wrong signature/same identifier/different cdhash rejected; UID role separation enforced.
- Mutated request, replay, idempotency, expiry, revocation, cross-Change-ID, crash-after-consume retry all rejected without unintended target write.
- Faults before/after replace fail closed (`RECOVERY_BLOCKED`); no auto-resume.
- Independent recheck after fixes: 20/20 recheck rows PASS, including audit chain deletion/reorder/head cases, FD leak=0, parent-swap revalidation, and malformed admin field type no crash.

## 4. What remains unresolved / not acceptable as production security

1. **Human intent/presence** not proven; UID-501 admin simulation can authorize without a human.
2. **Quiescence/fencing is procedural**: launchd restart left a b9broker-UID child with writable FD; epoch did not stop it. Root/admin gate works, but broker does not enforce it.
3. **Audit rotation** not implemented; trusted head required; root/admin rewrite/head rollback outside guarantee; full audit token UNVERIFIED.
4. **Power-loss durability** and CREATE link→unlink crash window unverified.
5. **Production signing/notarization, production launchd service, path migration, full B9 L0–L4 protocol** not implemented or approved.
6. **F-04** test-only `B9_TEST_ENABLE_FAULT=1` remains in test daemon; not deployable.
7. Same-UID b9broker and root/admin can write target directly by design boundary.
8. The prototype uses ad-hoc code signatures; self-authored test accounts and VM are disposable.

## 4a. Cross-file consistency check

Lead checked the four Phase 2E reports, test rows, red-team review and source markers after the final fixes. The same status terms appear across all documents: `ISOLATED ENVIRONMENT VALIDATION: PASS`; `TARGET WRITE ISOLATION` pass only across the UID boundary; `CALLER AUTHENTICATION` pass only for the ad-hoc pinned-cdhash model; `HUMAN ONE-SHOT AUTHORIZATION` partial with human proof not established; `WRITE/RECOVERY` process-crash scope only; `FENCING/QUIESCENCE` not a broker invariant; `AUDIT INTEGRITY` pass only with trusted head and no rotation; `SECURITY DESIGN ADEQUACY: NOT ESTABLISHED`; `IMPLEMENTATION READINESS: NOT READY`; independent review `NO_BLOCKING_FINDINGS` after F-01 fix. The 56 lead rows and 54 initial + 20 recheck independent rows are counted consistently. All prototype source/test files carry `EXPERIMENTAL / DISPOSABLE / NOT FOR PRODUCTION`.

## 5. Required next Human decision

Continue only as **research/prototype** or stop; no production implementation is authorized. If continuing, the next work must target the unresolved human-auth, broker-enforced quiescence, audit rotation/trusted anchor, power-loss and production-path questions, not relabel this prototype as a production architecture.

## 6. Explicit non-authorization

This final assessment does not:
- approve B+ production architecture, any B9 path, migration, ACL/ownership change, privileged service, or production implementation;
- accept R-24 or any new risk;
- authorize B9 Formal Landing or A1.1;
- change M2.1 baseline, ADR-065, ISOLATION, Manifest, L0–L4, or Authorization Request §10;
- establish that macOS production use is safe.

```text
BPLUS_ISOLATED_PROTOTYPE_VALIDATION_COMPLETE_WITH_LIMITATIONS

ISOLATED ENVIRONMENT VALIDATION: PASS (DISPOSABLE VM)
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
