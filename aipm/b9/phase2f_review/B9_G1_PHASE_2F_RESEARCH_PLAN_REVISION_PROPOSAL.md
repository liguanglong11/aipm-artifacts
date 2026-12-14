# B9 G1 Phase 2F — Research Plan Revision Proposal

- Date: 2026-12-14
- Nature: **RESEARCH / PROPOSAL ONLY — does not overwrite the original plan**
- Original baseline: `B9_G1_PHASE_2F_RESEARCH_PLAN.md` at commit `723d7f993f3c4db11908530dd94029fcb5feb7bf`
- Accompanying review: `B9_G1_PHASE_2F_PLAN_ADVERSARIAL_REVIEW.md`
- Status: **PROPOSED AMENDMENT — NOT ADOPTED, NOT RESEARCH AUTHORIZATION**
- B+ : **EXPERIMENTAL / RESEARCH ONLY**
- R-24: **PROPOSED / NOT ACCEPTED**
- G1: **CLOSURE NOT ACHIEVED**
- B9: **NOT READY / NOT AUTHORIZED**
- A1.1: **NOT AUTHORIZED**
- M2.1 baseline: **UNCHANGED**

> This proposal only states the minimum plan-text revisions needed before Phase 2F research can start. It does not implement or run a prototype, restart the Phase 2E VM, change the original plan, approve a design, or authorize implementation. The original plan remains the reviewed baseline until a Human-adopted revision exists.

## 1. Scope of this proposal

The adversarial review found that the plan’s scope, caution, and research-only boundary are sound, but several mandatory distinctions and acceptance criteria are missing. This proposal adds no new research area; it tightens F1–F4 definitions and gates so future evidence cannot be misread. It does **not** pre-answer F1–F4; those remain research outputs.

### 1.1 Must be fixed in plan text before starting (not answers needed yet)

1. F1 old FD / old inode three-way distinction and required test matrix — `F1-01`.
2. F1 quiescence proof/authority and STOP conditions — `F1-02` (plus F1-03 candidate wording).
3. F2 unavailable biometry/Secure Enclave/remote/recovery fallback matrix — `F2-01`.
4. F2 candidate UI/key minimum trust chain and tests — `F2-02` (plus F2-03 display acceptance criteria).
5. F3 failure-class definitions and per-boundary recovery decision table — `F3-01`, `F3-02`, `F3-03`.
6. F4 fork/split-view/replay, audit fail-closed, and local-anchor classification — `F4-01`, `F4-02`, `F4-03`.
7. Measurable decision/acceptance criteria and post-NO-GO disposition — `G-01`, `G-02`.

### 1.2 May remain Phase 2F research results

- Whether any proposed different-principal/per-generation/lifecycle/MAC architecture can actually eliminate old-FD writes and old-inode re-entry.
- Whether a particular macOS deployment supports Endpoint Security / the required entitlement, and its true scope for existing FDs.
- Actual LocalAuthentication prompt behavior, biometric/passcode availability, Secure Enclave key ACL/presence behavior, and UI spoofability.
- Actual power-loss recovery outcomes at each boundary, after a separately approved disposable test environment.
- Choice and feasibility of an external audit anchor, including remote availability/privacy and its trust assumptions.
- Any implementation decision, production deployment, or path/ACL/service change — **not authorized by this phase.**

## 2. Proposed insertion — F1 mandatory FD/inode semantics (F1-01)

Add a subsection to F1 immediately after the candidate table (or replace the current F1-B description) with the following content. Do not use ambiguous "cannot access new path" language as a substitute for FD/inode analysis.

### Proposed text

> **F1 mandatory FD/inode distinction (must be tested, not assumed):**
>
> 1. **New-path access:** Later UID/generation permission may prevent old UID from opening a new path **only if** the path and every relevant ancestor's current ownership/mode denies it. This is conditional and does not by itself say anything about open FDs.
> 2. **Existing FD write:** chown, chmod, rename, unlink, and UID/generation changes do not close an already-open writable FD. An old process can continue to write the old inode (I1). A per-generation UID that only protects a new path is not proven to neutralize this; old FD write ability must be explicitly addressed or accepted as a residual only with a new Human decision.
> 3. **Old-inode re-entry:** It is not enough that old UID cannot open the new path. The design must prove that old inode I1 cannot re-enter formal authority via hardlink, leftover/renamed path, backup/recovery promotion, snapshot, or any other route. Use inode identity (e.g. `st_dev`/`st_ino`) and an explicit allowlist/exclusion rule. If re-entry cannot be excluded, the family is NO-GO.
>
> Required F1 test matrix: hold an old writable FD across chown/chmod/rename/unlink and UID change; test old UID access to new path; hardlink, rename, directory replacement, directory FD; old inode re-entry attempts; new-generation startup; stage a stale process/child. Record inode identity and evidence. Any unproven case → BLOCKED/NO-GO. Classify per-generation-UID as **UNVERIFIED** until these tests pass.

Add to F1 research question 4: "include old-inode write and old-inode formal re-entry, not only path-chown."

## 3. Proposed insertion — F1 quiescence proof and candidate caveats (F1-02/F1-03)

### Proposed text

> **Quiescence proof requirement:** If a human/root gate is used, define the trusted authority and a reproducible negative proof before a new generation starts: enumerate all broker-principal processes (including out-of-job/detached children and altered process groups), all target/store/old-inode FDs and hardlinks, and confirm none can write an inode formal flow may accept. Verification must be race-safe and root/admin-controlled. If complete proof cannot be obtained → STOP/BLOCKED, no new generation, no epoch-only fallback. `lsof` alone is not a defined proof.
>
> **Candidate limitations:** Endpoint Security/MAC or per-generation UID do not automatically revoke pre-existing FDs; whether any policy can block writes on an already-open FD must be explicitly tested and documented. Do not label per-generation UID "OS-enforced" until old-path, old-FD, and old-inode cases are tested. Same-host different-UID/quiescence gates remain under root/admin trust; root/admin is outside B+ guarantee.

## 4. Proposed insertion — F2 fallback matrix and candidate protocol (F2-01/F2-02/F2-03)

### 4.1 Human Authority Failure Matrix (must be present)

Add a table requiring an outcome for at least:

| Condition | Required default outcome until a Human-approved alternative exists |
| --- | --- |
| Touch ID unavailable / no biometric sensor | STOP/NO-GO; do not substitute password/admin UID automatically |
| Biometric authentication fails/cancelled | STOP |
| Secure Enclave-capable key / presence-gated signature unavailable | STOP; no unsigned/boolean fallback |
| Device passcode fallback offered by OS | Explicitly decide whether it meets B+ Human-presence policy; do not assume allowed |
| Remote SSH/headless operation without trusted local UI | STOP unless a separately approved out-of-band device path |
| Recovery/key rotation/key loss | STOP until human authorization and new trusted key are established |
| Broker/UI unavailable | STOP; no admin/UID fallback |

Write in the plan: "Admin UID, sudo, code signature, process identity, or a bare LocalAuthentication boolean is never Human intent or a valid authorization credential." Any fallback must be a trusted presence-gated digest confirmation; otherwise NO-GO.

### 4.2 Minimum signed-confirmation protocol to research/validate

Add a required precondition to the custom-UI candidate (do not implement in 2F):

> The broker issues an immutable canonical challenge covering Change ID, target path, operation, expected_pre_hash, expected_post_hash, request_id, nonce, expiration and grant policy; the authorized UI must display all fields/hashes from that exact signed challenge; a Secure Enclave key whose `SecAccessControl` requires user presence for each signature (and whose key access is bound to the authorized UI identity) signs the entire canonical digest; broker verifies UI identity/key ACL/signature/field equality/nonce consumption/expiry/revocation; any mismatch or unavailable component → STOP. The plan must state the UI code identity/requirement, broker-UI trust channel, key creation/rotation/recovery and what same-UID processes can invoke. Test spoofing, overlay/focus/stale display, copied UI, request substitution, boolean/old-signature replay, and key ACL bypass. If not demonstrable → F2 NO-GO.

### 4.3 Display acceptance

Define a checklist: exact required fields present; full 64-hex hashes shown without truncation or with unambiguous full expansion; exact field-match to broker canonical challenge; screenshot/UI evidence; tests for hidden content, stale updates, overlays, focus changes. Human comprehension remains a limitation and cannot be proven by UI code alone. [F2-03]

## 5. Proposed insertion — F3 definitions, failure classes, and recovery table (F3-01/F3-02/F3-03)

### 5.1 Required failure-class definitions

Add a subsection with distinct classes and evidence limits:

| Class | What is lost / tested | Not proved |
| --- | --- | --- |
| Guest OS crash/kernel panic (VM still under hypervisor) | guest memory state, VM remains; host/hypervisor caches intact | host/power/cache failure |
| Host runner process termination (e.g., SIGKILL) | process/VM context stops abruptly; host OS still running | host power loss, disk/controller cache loss |
| Hypervisor forced VM stop/reset | guest state lost, VM disk image remains; host still powered | physical media/host cache loss |
| Host power loss/physical-media failure (separate approved procedure) | host filesystem/page cache and device caches may be lost | still not all hardware/controllers/SMB/NFS |
| VM snapshot restore after crash | deliberately discards post-snapshot state; not power-loss evidence | ordinary recovery semantics |

State that only a separately approved host power procedure can investigate host/device cache loss; even that cannot be generalized to all macOS/hardware. [F3-02]

### 5.2 Required crash-recovery decision table

Add a table with at least these columns: boundary point, what was durably recorded before crash (fsynced file/dir/evidence/audit), what may survive, expected state classification (`VERIFIED`, `RECOVERY_REQUIRED`, `BLOCKED`), permitted action, evidence required and STOP condition.

At minimum cover: before temp fsync; after temp fsync before journal; after journal intent before backup; after backup file fsync before backup dir fsync; after backup verified before final; after same-FD read before move; CREATE link→unlink; after UPDATE rename before dir fsync; after dir fsync before evidence; after evidence fsync before evidence dir fsync; audit append/head updates; after final grant/result state. Define "ambiguous" precisely. Default: no automatic resume; if any required state/identity cannot be proven → BLOCKED. No state may be labeled VERIFIED without the required fsync/hash evidence. [F3-01, F3-03]

### 5.3 Required fsync/ordering additions

Require crash injection after creation of each directory entry (backup, evidence, audit segment, head) and fsync of parent; check all fsync/link/rename return values; test fsync failure; explicitly note file fsync does not make a newly created directory entry durable. Verify actual 2E disk synchronization mode from recorded initializer or mark it UNVERIFIED, and record future mode. [F3-03]

## 6. Proposed insertion — F4 fork/replay, fail-closed, anchor classification (F4-01/F4-02/F4-03)

### 6.1 Fork / split-view / replay tests

Add: "two valid divergent histories from a shared prefix; same sequence/different hash; duplicate/forked writer after crash; replay of an older valid signed head; duplicate signed head; stale anchor acceptance; network duplicate submission." Require the anchor to provide freshness/non-transferability or enough evidence to distinguish; if not, no anchor claim. Define how a single authoritative head is chosen. [F4-01]

### 6.2 Audit fail-closed policy

Add before F4 research detail: "Audit durability and anchor condition are a precondition for formal commit. If audit write, head/rotated segment, or anchor confirmation is unavailable/corrupt/timed out/unverifiable → STOP/BLOCKED; no local-only fallback or weaker anchor. Retry must be idempotent by grant/sequence/audit id; define timeout/response-loss and duplicate handling. Root/admin can rewrite; this is out of guarantee." [F4-02]

### 6.3 Anchor trust classification

Add explicit rule: "Same-host different UID/principal, second local file, local snapshot, same-host launchd job are root/admin-controlled and are not independent anchors against root/admin. Only a separate trust domain/device/remote service with stated assumptions can count; its availability/privacy trust is part of acceptance." [F4-03]

## 7. Proposed insertion — measurable decision gates / no-go disposition (G-01/G-02)

Replace the phrase “credible/acceptable/feasible” with a pre-registered rubric before Phase 2F starts. Minimum required form:

- Each research question gets an expected observable result and a negative test/attack that must fail. Use `VERIFIED`, `DOCUMENTED`, `EXPERIMENTALLY TESTED`, `INFERRED`, `UNVERIFIED` with explicit definitions and evidence links.
- For example: F1 accepted only if old FD/inode write path is closed (or explicitly accepted by Human as independent risk; then not "strict"); F2 accepted only if a presence-gated signature over the full canonical digest is required and same-UID spoof/replay fails; F3 accepted only if at every boundary the observed result is `VERIFIED` or `BLOCKED` with no silent continuation; F4 accepted only if chosen anchor detects fork/replay and audit failure stops writes. Do not answer these now; define them.
- Add outcome rule: **F1 or F2 failure → NO-GO for strict B+; stop.** No automatic fallback to B+ Lite/Hardened flock/No B+; any alternative requires a new Human decision. No implementation changes.
- Retain research-only boundary and require a focused adversarial re-review of the revised plan before research starts.

## 8. Minimal change list (for efficient revision)

1. Add F1 matrix/paragraph for PATH_ACCESS vs EXISTING_FD_WRITE vs OLD_INODE_REENTRY; label per-generation UID UNVERIFIED.
2. Add F1 quiescence proof, authoritative/root gate, STOP conditions; qualify MAC/per-generation claims.
3. Add F2 Human Authority Failure Matrix; no admin/UID/boolean fallback.
4. Add F2 minimum canonical signed-UI/key protocol, UI identity/key ACL, full-field display checklist and spoof tests.
5. Replace F3 boundary list with a recovery decision table; add failure-class definitions and missing dir-fsync/audit-head boundaries.
6. Add F4 fork/split-view/replay, anchor freshness/non-transferability, fail-closed audit/anchor and retry/idempotency rules.
7. Add measurable pre-registered decision gates and no-go disposition; keep original research-only boundary.

No new prototype, VM, experiment, service, permission change, implementation, risk acceptance, or B9/A1.1 authorization is proposed by this revision.

```text
REVISION PROPOSAL: PROPOSED AMENDMENT ONLY — NOT ADOPTED
ORIGINAL PHASE 2F PLAN: NOT OVERWRITTEN
PHASE 2F RESEARCH START: NOT AUTHORIZED BY THIS FILE
NO NEW EXPERIMENTS / NO VM RESTART
B+ : EXPERIMENTAL / RESEARCH ONLY
R-24: PROPOSED / NOT ACCEPTED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
M2.1 BASELINE: UNCHANGED
```
