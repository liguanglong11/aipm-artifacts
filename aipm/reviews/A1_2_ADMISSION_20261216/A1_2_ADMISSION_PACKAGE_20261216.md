# A1.2 Minimum Backup Admission — Admission Package

| Field | Value |
| --- | --- |
| Date | 2026-12-16 (Asia/Shanghai) |
| Status | **ADMISSION-PREPARATION REVIEW CANDIDATE — not an admission decision, not implementation authorization** |
| **Admission recommendation** | **NOT READY — admission conditions are not yet met** |
| Governing plan | A1 Implementation Plan v0.4.5 |
| Plan SHA-256 | `319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500` |
| Accepted A1.1 code candidate | `60b8af773db9bb219df82494e69d45b68912a092` |
| Accepted A1.1 review-record head | `a88c582f5b48f7e21623cc2923d13bc30811a4aa` |
| A1-G1 through A1-G7 | **PASS** (authorized baseline supplied for this review) |
| A1.1 | **Human ACCEPTED** (2026-12-16; authorization statement for this review) |

This is the A1.2 admission package only. It does not authorise A1.2
implementation, does not accept any deferred ADR, and does not claim Human
acceptance for any recommendation below.

## 1. Admission recommendation

**NOT READY.**

The A1.1 precondition is met, but the Plan's A1.2 admission row also requires
ADR-059 and ADR-065 to be accepted. As of this review both remain
**DEFERRED / Candidate / NOT ACCEPTED**. In addition, H-1..H-7 remain OPEN,
the A1.2 handle capability is recorded BLOCKED, the BK-01..06 fixture
evidence is NOT EVALUATED, and this task grants no A1.2 implementation
authorisation.

No new Gate requirement is proposed here. Every unmet condition below is
already in Plan v0.4.5 or the formal deferral record. A conditional path to
admission is stated in §6, but it does not change the present status.

## 2. Exact A1.2 scope and deliverables (Plan v0.4.5 §10, lines 913–925)

| Field | Plan v0.4.5 content |
| --- | --- |
| Goal | 可验证备份/独立恢复能力 |
| Precondition | A1.1；ADR 059/065 接受 |
| Scope | 备份/恢复工具、校验脚本、锁协议、§6.1 维护窗口/句柄 Gate；不改 Schema |
| Dependency | A1.1 |
| Tests | BK-01..BK-06；LL-01..LL-08 基础；§6.1 证据字段完整 |
| Current status | 句柄能力认证 **尚未完成/准入未满足（BLOCKED）**；H-1…H-7 OPEN；BK-01..06 **NOT EVALUATED / AUTHORIZATION REQUIRED** |
| Rollback | 代码回退；无 DB |
| Stop | 任一 BK 失败 |
| Approval | **阶段验收（0002a 准入门禁）** |

### 2.1 Deliverables derived directly from that scope

1. A fixture-only backup capability and an independent restore capability for
   SQLite databases and the required WAL/SHM handling.
2. Verification/checking scripts and recorded evidence satisfying BK-01..06.
3. The legacy→db lock protocol and maintenance-window/handle-Gate controls,
   with evidence fields required by §6.1.
4. LL-01..LL-08 basic evidence and the §6.1 evidence fields.
5. Stage-acceptance evidence suitable for the pre-0002a admission decision.

The scope is explicitly **“无 Migration / 不改 Schema”**. A1.2 must not create
0002a–0002d, change the schema, run a migration against a real database, or
claim A1.3-PROD-BACKUP evidence. The full E-10 set remains A1.8.

### 2.2 Evidence obligations

**BK-01..BK-06 (A1.2 fixture capability only).** These are capability tests;
they are not A1.3 production backup evidence.

| ID | Fixture requirement | Pass criterion |
| --- | --- | --- |
| BK-01 | Backup API snapshot in WAL/EX-lock context | snapshot opens; `integrity_check=ok` |
| BK-02 | Snapshot verification | `foreign_key_check=[]`; head, table set, row counts, fingerprint equal source |
| BK-03 | Restore to an independent DB | opens; BK-02 checks pass |
| BK-04 | Interrupted backup / disk full | source DB unaffected; no half file; explicit failure |
| BK-05 | WAL/SHM handling | only after confirmed no connection; no residue after restore |
| BK-06 | Block 0002a when backup validation fails | rule is correct in the fixture |

**LL-01..LL-08 basics.** The eight original targets (from the LL two-stage
evidence model) are: old service holds legacy lock and migration refuses;
migration holds both locks and old service fails; new service holds both and
old package fails; migration SIGKILL releases lock and rerun/recovery works;
two concurrent migrations — second fails; fixed legacy→db order without
deadlock; stale-pid legacy lock is acquirable; old CLI without locking cannot
be blocked and is recorded as residual. Plan v0.4.5 says “LL-01..LL-08
基础” without defining a smaller independent test set; the pre-existing
two-stage matrix is a review proposal, not an approved change to this plan.
Its proposed A1.1/A1.2 split must not be promoted to a Gate by this package.

**§6.1 evidence fields (required for every handle-gate record):**

- normalized absolute DB path;
- inspection scope: DB, `-wal`, `-shm` (existence recorded);
- inspection time in UTC ISO-8601;
- related processes: PID + process name/command line when found;
- result: no handle / handles listed / unable to check;
- operator confirmation of stopped old service/CLI;
- failure reason: missing tool / insufficient permission / handle remains.

The full H-1..H-7 completion evidence, including auditable tool-existence,
permission, coverage, parsing, exit-code, and self-handle verification,
remains required by §6.1 before OP-4.1. A blank/inconclusive scan is not a
PASS.

**Scope boundary:** `S-01..S-06`, `HJ-01..HJ-04`, and `HJ-05` are only
Appendix A suggestions in Plan v0.4.5 (lines 1052–1096). Plan §8.2.2
(lines 650–690) says those suggestions do not become a stage requirement.
They are therefore not added to the A1.2 admission obligations here.

## 3. Entry conditions and dependencies

| Condition/dependency | Source | Current state |
| --- | --- | --- |
| A1.1 accepted | Plan §10 line 918; 2026-12-16 Human acceptance supplied for this review | **MET** — accepted candidate and record exist; see §5 |
| A1-G1..A1-G7 remain PASS | Authorized baseline supplied for this review | **PASS** (not re-adjudicated here) |
| ADR-M2-059 accepted | Plan §9 lines 864–865; §10 line 918; deferral record lines 83–93 | **UNMET — DEFERRED / Candidate / NOT ACCEPTED** |
| ADR-M2-065 accepted | Same sources; deferral record lines 118–127 | **UNMET — DEFERRED; v0.2.1 needs revision before acceptance** |
| H-1..H-7 completed with auditable evidence and formal Human approval | Plan §6.1 lines 441–478; ISOLATION §4; §10 line 922 | **UNMET — all OPEN; handle capability BLOCKED** |
| A1.2 implementation authorization | This task is preparation only; Plan §10 approval column | **NOT GRANTED** |

A1-G1..A1-G7 PASS and A1.1 acceptance do not substitute for the two ADR
acceptances or the H gate (deferral record lines 140–152; Plan line 879
states that deferring 059 blocks A1.2 and later stages).

## 4. ADR-059 / ADR-065 disposition

| ADR | Exact deferred version / SHA-256 | Re-review finding | Proposed disposition |
| --- | --- | --- | --- |
| ADR-M2-059 | 0.2.1 / `d521ca0c3dfb0f0763a2bc794aa84ac371d1cf7b268e3bfbe775518f0c816268` | A1.1 supplies the accepted Resolver/path and transaction baseline, but no BK evidence or production backup exists. The original deferral reasons remain valid; the text is otherwise consistent with the accepted baseline. | **Can now be reconsidered** by Human for an explicit acceptance decision; no text revision is proposed here. It remains DEFERRED until that decision. Do not accept while treating it as proof of backup/restore. |
| ADR-M2-065 | 0.2.1 / `2d6de66e62d45c449ae71cb745290ad66b786210ee1ca891d95a2fb80a243b6e` | **Needs a reconstructed revision candidate**: its “doctor 不取锁” conflicts with approved ADR-064 D16 (doctor that reads DB must take DB lock; read-only not exempt). H-1..H-7 remain OPEN; no lock protocol/LL evidence was delivered by A1.1. | **Remain DEFERRED.** Refer to the proposed v0.3.0 review candidate in this package; do not accept v0.2.1 unchanged. |

The full findings, exact quotes, hashes, and the proposed ADR-065 revision
candidate are in:

- `docs/reviews/ADR_059_DEFERRED_REREVIEW_20261216.md`
- `docs/reviews/ADR_065_DEFERRED_REREVIEW_20261216.md`
- `docs/reviews/ADR_065_REVISION_CANDIDATE_20261216.md`

No source ADR was changed; all ADRs remain Candidate / NOT ACCEPTED until
Human decides.

## 5. Baseline verification actually performed

- `60b8af773db9bb219df82494e69d45b68912a092` is a commit and is an ancestor
  of accepted review-record head `a88c582f5b48f7e21623cc2923d13bc30811a4aa`
  (`git merge-base --is-ancestor` exit 0; main also ancestor).
- The working tree was clean at a88c582 on the admission branch.
- Source hashes were recomputed and checked against their version records:
  Plan 0.4.5, both ADR 0.2.1 files, the A1-G3 deferral record, the WAL and
  Isolation specs, and the linked review records. The manifest is
  `docs/reviews/A1_2_ADMISSION_SOURCE_MANIFEST_20261216.md`.
- Adding only these admission documents leaves the accepted test baseline
  unchanged: full suite **273 passed, 22 failed, 79 subtests passed**; the
  22 failed node IDs equal the accepted expected-red contract baseline
  (`cmp` exit 0). No A1.2 code or tests were added.
- No separate named A1.1 Human acceptance record was found in the AIPM
  repository or the review-artifact branches. The 2026-12-16 acceptance
  statement in the task instruction is the authority for this review. This
  is a record-location/traceability gap, not a new Gate condition.

## 6. Conditional path to a future admission decision

The following is the complete path supported by existing records; it creates
no new gate requirement:

1. Human makes an explicit decision on ADR-059 v0.2.1 (accept or not).
2. Human decides on a corrected ADR-065 revision candidate (v0.3.0 proposal)
   and the corresponding formal ISOLATION §2 errata; v0.2.1 must not be
   accepted unchanged because of the D16 conflict.
3. H-1..H-7 are completed, with auditable evidence and formal Human approval
   before OP-4.1; the existing handle Gate is not enabled by this package.
4. A separate explicit A1.2 implementation authorization is recorded.
5. The A1.2 evidence package follows the Plan's acceptance-record standards
   and includes the required §6.1 fields, rather than the item labels alone.

Until then, the state remains: **A1.2 NOT ADMITTED; A1.2 NOT AUTHORIZED**.
Even after admission, A1.2 acceptance is not A1.3 authorization; a separate
A1.3 admission and A1.3-PROD-BACKUP evidence remain required.

## 7. Open questions and risks carried forward

- **ADR-059 evidence is pending:** BK-01..06 and E-10 are unexecuted;
  A1.3-PROD-BACKUP is absent; recovery/reporting details remain OPEN
  (deferral record lines 91–93; ISOLATION §9 line 142).
- **ADR-065 conflict is substantive:** ADR-064 D16 accepted policy at lines
  254–257 says all actual DB-reading doctor invocations take the DB lock,
  while ADR-065 v0.2.1 line 32 says `doctor` does not take a lock. A text
  revision and a formal ISOLATION 1.0.2 §2 errata are still needed.
- **H gate is OPEN:** H-1..H-7; no real handle/tool capability evidence is
  present. “H1” (the without-hyphen governance direction) is not “H-1” and
  does not approve the handle Gate.
- **Non-atomic handoff and old-CLI residual:** release-then-acquire and the
  uncooperative old CLI remain explicit risks requiring acceptance; no new
  lock architecture or whitelist has been introduced.
- **Open recovery questions:** Migration/ISO-8/handoff failure recovery,
  MSP side-file cleanup/retention, and the A1.2 evidence format remain
  OPEN in ISOLATION §9; they must not be declared resolved.
- **A1.1 acceptance record location:** no standalone record was found; the
  direct Human acceptance statement is the only source identified. Capture
  it in the governance record without changing the candidate.
- **Do not silently expand scope:** Appendix A suggestions S/HJ are
  non-binding; A1.2 does not gain S/HJ tests from this review.

No database was accessed or modified during this task. No migration was
run, no 0002 structure was changed, and no A1.2–A1.8 implementation was
started. This package is submitted for ChatGPT's independent review.
