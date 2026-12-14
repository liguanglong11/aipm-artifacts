# B9 G1 Phase 2D — Independent Red-Team Review Record

- Phase: **2D — B+ Architecture Decision Readiness**
- Date: 2026-12-14
- Reviewer role: **DSH subagent `b9-bplus-architecture-redteam`** (separate read-only adversarial reviewer role; **not** a Human signature or independent Human verification)
- Review type: **read-only adversarial review of architecture design and decision materials**
- Conclusion: **NO_BLOCKING_FINDINGS** after two initial blocking findings were corrected and rechecked

> This is a separate review record artifact, distinct from the main architecture report and Human Decision Matrix. It is not an architecture approval, risk acceptance, implementation authorization, or B9 formal landing authorization.

## 1. Inputs

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `B9_G1_PHASE_2D_BPLUS_ARCHITECTURE_DECISION_REPORT.md` (final publication text; §12 records this review) | 40,001 | `e3569274d8f66e650f4a8f52706898d5763afe58bee63bcd9cc14c531c3e6ae2` |
| `B9_G1_PHASE_2D_HUMAN_DECISION_MATRIX.md` | 13,568 | `9ceb75dc2a857324e337e98b698481d75126d5995081b6ff0356521ebcb72aef` |
| G1 technical validation (fixed source) | 16,375 | `f668566e37ce9e99c9169f65e66687ababf5dd154c9e89bc5ecb784171a56569` |
| Phase 2C feasibility report (fixed source) | 35,068 | `5a624b9bb11234b1300f329c76f02c7e45e1053e77035b70451d919cbbf36343` |

Reviewer examined the corrected report and matrix through the revision that added the Root/home/ACL facts and migration gap, then the revised fencing/quiescence text. The final publication main report adds only this review record in §12 after the substantive review; the review result is recorded here. [This is a provenance statement; the reviewer role is DSH subagent, not a Human signer.]

## 2. Scope and attack questions

The review attacked, among others:

- same-UID impersonation and same signed-client invocation;
- Broker IPC bypass and peer-identity confusion;
- old writable FDs and pre-migration processes;
- directory/parent/house/home ancestor replacement;
- permission inheritance, ACL/xattr assumptions, ownership lifetime;
- stale Broker/child/open FD under same principal;
- replay/duplicate/concurrent requests and fencing;
- journal/audit crash recovery and hash-chain tamper;
- user bypass of broker; service update/uninstall permission holes;
- root/admin trust boundary and no-ownership-change false claims.

It also checked whether B+ Full, B+ Split Store, B+ Minimal, hardened flock and C-only were correctly distinguished; whether B+ Minimal was not improperly called strict when advisory; and whether the Human Decision Matrix covers all requested decisions with alternatives, costs, residual risks, and no-decision defaults.

## 3. Blocking findings and disposition

### RF-1 — Human Decision Readiness claimed before separate review record existed (BLOCKING; resolved)

- The draft declared `HUMAN DECISION READINESS: PASS` / `BPLUS_ARCHITECTURE_DECISION_READY` while pointing to a red-team report that was not yet delivered.
- Resolution: the main report now only asserts PASS together with this separate review artifact; this record exists as a distinct fixed artifact. The review record does not grant approval.
- Recheck: resolved for the final artifact set.

### RF-2 — Fencing could not stop a stale same-principal Broker (BLOCKING; resolved)

- Draft §9 and decision row D09 implied durable epoch/sequence prevents stale Broker/child from writing. A stale Broker running as the store owner has the same OS write permission and can ignore epoch; launchd single-instance is not proof all old processes/FDs are gone.
- Resolution: fencing is limited to requests within a correctly running Broker. Main §9 now explicitly requires root/admin **Broker-UID quiescence gate** before service update/new generation: stop all Broker-principal processes/children, verify no old FD remains, start only new signed generation; fail STOP/BLOCKED if unverifiable. Matrix D09/D11 updated. [UNVERIFIED design/test]
- Recheck: corrected; no remaining blocking technical-evidence finding.

## 4. Non-blocking checks and verified-in-review items

- Current permission facts were consistent with the read-only ownership inspection: `/Users/wang`/Downloads have `group:everyone deny delete`; `AIPM-Workspace` has `com.apple.macl`; docs/targets have no ACL; home is owner-writable; UID 501 admin group. The ACLs do not stop owner chmod/rename or protect descendants. [VERIFIED by reviewer/read-only source]
- B+ Full vs B+ Split Store vs B+ Minimal vs hardened flock vs C-only: B+ Split Store is the minimal candidate; B+ Minimal is strict only if target/store and mandatory broker isolation remain; B+ Lite/advisory flock are not strict. [reviewed PASS]
- Decision Matrix D01–D18 covers target path, ownership, privileged principal, deployment, caller auth, Human authorization, one-shot/replay, fencing/lease, audit, recovery, root/admin trust, migration, rollback, R-24/new risks, cross-platform, whether to invest; each has recommendation/alternative/security benefit/cost/unresolved risk/default. [reviewed PASS]
- No approval/implementation/authorization overclaim: B+ research/proposal only; R-24 unaccepted; G1 closure not achieved; B9 NOT READY/NOT AUTHORIZED; A1.1 NOT AUTHORIZED; §10 blank; M2.1 unchanged. [reviewed PASS]

## 5. Review limitations

- This review is a read-only DSH-subagent design review; no B+ prototype, service, ownership migration, ACL/ACL-change, or sandbox experiment was run.
- Apple API availability/behavior (XPC audit token, code signing, launchd, TCC/SIP, App Sandbox) was not experimentally verified on the target macOS 27.0.1; report claims marked UNVERIFIED remain so.
- The reviewer did not run Git commands; baseline state was checked by the lead and Phase 2C fixed evidence.
- The review is not a Human signature, technical implementation certification, independent Human verification, or formal landing authorization.

## 6. Final review status

**NO_BLOCKING_FINDINGS** for the architecture decision materials after corrections.

This conclusion does not imply Human approval, architecture approval, R-24 acceptance, implementation authorization, B9 READY, or B9 Formal Landing AUTHORIZED.

```text
INDEPENDENT RED-TEAM REVIEW: NO_BLOCKING_FINDINGS (DESIGN MATERIALS)
REVIEWER ROLE: DSH subagent b9-bplus-architecture-redteam
NOT A HUMAN SIGNATURE / NOT HUMAN APPROVAL
B+ ARCHITECTURE: RESEARCH / PROPOSAL ONLY — NOT APPROVED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
R-24: PROPOSED / NOT ACCEPTED
M2.1 BASELINE: UNCHANGED
```
