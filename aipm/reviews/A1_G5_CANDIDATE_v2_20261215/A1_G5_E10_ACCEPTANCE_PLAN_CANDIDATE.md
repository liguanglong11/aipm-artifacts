# A1-G5 — E-10 Acceptance Plan Candidate

**CANDIDATE ONLY — NOT APPROVED, NOT A HUMAN DECISION, NOT AUTHORIZATION**

Date: 2026-12-15 (Asia/Shanghai)

**Classification:** See `REQUIREMENT_CLASSIFICATION_MATRIX.md`. The A1-G5
Gate condition is that the E-10 acceptance plan and execution responsibility
be approved (Freeze §6, line 109). It does not require E-10 to have been
executed or passed yet. Methods and evidence-format rules below are candidate
plan content; they become the approved plan only if Human approves it.

**Current decision state:** A1-G2 is PASS by the separate 2026-12-15 Human
authorization record, limited to A1.1 ONLY. A1-G5 remains NOT VERIFIED; this
candidate is not approved.

## 1. Purpose and status

This document is the candidate completeness baseline for the A1-G5 Gate
condition:

> **E-10 验收计划与执行责任被批准**
> (`docs/M2_1_FORMAL_DESIGN_FREEZE_RECORD.md` §6)

It is not approved and does not authorize execution. The E-10 scenarios are
**unexecuted**. All ten are assigned by A1 Plan v0.4.5 §7.2/§10 to **A1.8,
after A1.7**, and A1.8 also requires ADR-059 and ADR-065 acceptance.
Those ADRs are currently **DEFERRED** by the 2026-12-15 Human disposition
and are not accepted; deferral blocks A1.2 and later stages. This candidate
does not change that status.

This plan does not replace or count as A1.2 `BK-01..BK-06` fixture evidence
or an A1.3 `A1.3-PROD-BACKUP` / ISO-6 evidence object. The A1 Plan §7.1
requires those to remain three distinct evidence objects.

## 2. Scope and acceptance rules

Unless marked otherwise, the rules in this section are candidate plan
content. They become the approved plan only if Human approves it; they are
not independent Gate conditions.

1. **[FROZEN-PLAN]** The required scope is **all** E10-01 through E10-10; all
   ten must pass. No single scenario may be treated as satisfied by an A1.2
   or A1.3 test (Plan §7.1–§7.2 and §10).
2. **[CANDIDATE-PLAN]** Execute only in an authorized A1.8 run using
   isolated temporary copies; the frozen baseline and real production data
   are not modified by this plan.
3. **[CANDIDATE-PLAN]** For every scenario, the run record must include: test ID, source/target
   database hashes, source revision/fingerprint, commands or script
   identifier, environment, start/end timestamps, result, and evidence-file
   SHA-256. The evidence must be reproducible from the record.
4. **[CANDIDATE-PLAN]** A criterion is accepted only when the stated observation is reproduced
   and retained. A crash, timeout, missing evidence, or partial result is
   **FAIL**; it is not waived by a later successful rerun without recording
   both runs.
5. **[CANDIDATE-PLAN]** Any failed criterion stops A1.8 acceptance and
   prevents a completion claim. Rerun after remediation with a new record;
   do not overwrite the original failure.
6. **[FROZEN-PLAN]** A1.8 executes after A1.7 and requires ADR-059/ADR-065
   acceptance (currently DEFERRED); each stage, including A1.8, remains
   subject to its stage acceptance.
   This candidate performs none of those steps.

## 3. E10-01 through E10-10 — requirements, deliverable, and verification

The standards below preserve the frozen A1 Plan §7.2 wording and the
detailed upstream acceptance table in
`docs/M2_1_A0_4_FINAL_FREEZE_PREPARATION.md` §9.

| ID | Required acceptance standard | Source (Plan §7.2 / WAL §4) | Operation / verification | Required evidence / deliverable | Stage |
| --- | --- | --- | --- | --- | --- |
| **E10-01** | 并发读写 + Backup API；**快照完整** | L529 / L43 | Under WAL with concurrent reads/writes, use SQLite `Connection.backup()` to a new snapshot; open it read-only; `integrity_check=ok` | Snapshot SHA-256, backup log, integrity result, timing log | A1.8 |
| **E10-02** | 备份期间写入；**写者不受破坏** | L530 / L44 | Hold an active write transaction/writer while backup runs; complete backup; verify writer succeeds and its state is intact | Time-ordered log, writer-before/after evidence, backup result | A1.8 |
| **E10-03** | FK / 完整性 | L531 / L45 | Open the completed snapshot read-only and run `foreign_key_check` | `foreign_key_check=[]` output plus integrity context | A1.8 |
| **E10-04** | 行数/哈希一致 | L532 / L46 | Compare per-table row counts and rebuilt per-row hashes against the backup-time source | Per-table count/hash manifest and comparison result | A1.8 |
| **E10-05** | 恢复独立库可打开 | L533 / L47 | Restore the snapshot to an independent DB using the required copy/WAL-SHM procedure; open and verify version/fingerprint | Restore command/log, file hashes, open/version/fingerprint result | A1.8 |
| **E10-06** | 恢复后 G0–G9 通过 | L534 / L48 | Run the restored DB's equivalent G0–G9 Gate checks | Per-gate output, overall gate result, failure evidence if any | A1.8 |
| **E10-07** | 备份中断；无半文件、原库不受影响 | L535 / L49 | Kill the backup mid-run; inspect files; rerun; verify source integrity and file set | kill/timing log, before/after file list, hashes, integrity result | A1.8 |
| **E10-08** | 空间不足；显式失败，不降级 | L536 / L50 | Constrain target space so backup / `VACUUM INTO` cannot complete; verify explicit error and no fallback to unsupported file copy | failure log/error code, disk condition, file state; no silent alternative | A1.8 |
| **E10-09** | 保留策略；至少一份 + 迁移前快照 | L537 / L51 | Exercise retention cleanup; verify at least one valid snapshot and the migration pre-snapshot remain | before/after snapshot list, hashes, retention rule and cleanup log | A1.8 |
| **E10-10** | 迁移/备份并发；串行或明确失败 | L538 / L52 | While migration holds its lock, attempt backup; verify serialized execution or an explicit failure, never a race/corrupted result | lock/timing log, result code, integrity before/after | A1.8 |

All ten are A1.8 items. Do not move any to A1.2 or treat the A1.2
`BK-01..06` plan as a substitute for the full E-10 set.

## 4. Verification product and acceptance decision

For each run, produce a single evidence directory containing:

- a scenario record (ID, requirement, verdict, commands, timestamps,
  environment, revisions/fingerprints, hashes);
- raw logs and machine-readable results;
- input and output file lists with SHA-256 values;
- the named executor's signed/attributed run statement;
- the independent verification record **if Human adopts this RECOMMENDED control** (see §5);
- the stage-acceptance decision, which is distinct from execution.

Acceptance requires the A1.8 stage acceptance authority to review all ten
records and record **PASS only if all criteria are met**. It must not turn
this candidate into an approval.

## 5. Responsibility matrix — slots, not appointments

**G5-NECESSARY:** A1-G5 requires that the **execution responsibility** be
approved (Freeze §6, line 109). It does not require a named natural person,
a separate verifier, or separation of duties. No approved responsibility is
found in the current governance records; the entries below are unconfirmed
role slots; this candidate appoints no one.

| Responsibility | Proposed slot | Current status / classification |
| --- | --- | --- |
| **Execution** for E10-01..E10-10 | `E10-EXECUTOR` | **G5-NECESSARY** (the single execution-responsibility role must be approved). **UNASSIGNED.** This one role covers E10-01 through E10-10. Human approves the specific execution-responsibility subject at the G5 decision. Harness capability is not an appointment. |
| **Independent verification** of evidence (not the executor) | `E10-VERIFIER` | **RECOMMENDED, not a Gate condition.** UNASSIGNED; Human may adopt it or choose another arrangement. |
| **G5 approval** of this plan and its execution responsibilities | `E10-G5-APPROVER` | **Approval is required by the Gate; the approving authority is not named in Freeze §6.** The decision record must show the approval; no specific job title or individual is prescribed. |
| **A1.8 stage acceptance** | `E10-STAGE-ACCEPTOR` | **FROZEN-PLAN:** A1 Plan §10 says "阶段验收"; no role or person is named. UNASSIGNED. |

One unified execution-responsibility role, `E10-EXECUTOR`, covers all
E10-01 through E10-10. The role is **UNASSIGNED**; Human approves the
specific execution-responsibility subject at the G5 decision. This does
not require ten independent execution responsibility holders.

### Conflict and authority review

- No conflicting named assignments exist to review today because no approved
  assignments are recorded.
- Separation of execution, verification, and acceptance is **RECOMMENDED,
  not required by the freeze text**. Human may adopt separation or decline
  it; A1-G5 must not be failed solely because a recommendation is declined.
- The G5 approver, executor, verifier, and A1.8 stage acceptor may overlap;
  the source does not forbid this. If Human wants separation, record that
  choice explicitly.
- No Harness execution capability, task assignment, or review role is
  treated as a formal appointment.

### Per-scenario responsibility matrix

Every entry below is a proposed slot. **No individual has been appointed.**
The execution role is G5-necessary only in that a specific responsibility
for `E10-EXECUTOR` must be approved; the particular responsible party
remains Human's decision.

| ID | Execution responsibility | Approval responsibility | Acceptance responsibility |
| --- | --- | --- | --- |
| E10-01 | `E10-EXECUTOR` — UNASSIGNED | Approval required; approving authority not named by freeze | `E10-STAGE-ACCEPTOR` — UNASSIGNED (plan) |
| E10-02 | `E10-EXECUTOR` — UNASSIGNED | Approval required; approving authority not named by freeze | `E10-STAGE-ACCEPTOR` — UNASSIGNED (plan) |
| E10-03 | `E10-EXECUTOR` — UNASSIGNED | Approval required; approving authority not named by freeze | `E10-STAGE-ACCEPTOR` — UNASSIGNED (plan) |
| E10-04 | `E10-EXECUTOR` — UNASSIGNED | Approval required; approving authority not named by freeze | `E10-STAGE-ACCEPTOR` — UNASSIGNED (plan) |
| E10-05 | `E10-EXECUTOR` — UNASSIGNED | Approval required; approving authority not named by freeze | `E10-STAGE-ACCEPTOR` — UNASSIGNED (plan) |
| E10-06 | `E10-EXECUTOR` — UNASSIGNED | Approval required; approving authority not named by freeze | `E10-STAGE-ACCEPTOR` — UNASSIGNED (plan) |
| E10-07 | `E10-EXECUTOR` — UNASSIGNED | Approval required; approving authority not named by freeze | `E10-STAGE-ACCEPTOR` — UNASSIGNED (plan) |
| E10-08 | `E10-EXECUTOR` — UNASSIGNED | Approval required; approving authority not named by freeze | `E10-STAGE-ACCEPTOR` — UNASSIGNED (plan) |
| E10-09 | `E10-EXECUTOR` — UNASSIGNED | Approval required; approving authority not named by freeze | `E10-STAGE-ACCEPTOR` — UNASSIGNED (plan) |
| E10-10 | `E10-EXECUTOR` — UNASSIGNED | Approval required; approving authority not named by freeze | `E10-STAGE-ACCEPTOR` — UNASSIGNED (plan) |

For independent verification, the same proposed `E10-VERIFIER` (UNASSIGNED)
applies to all ten result records; it is a control proposed by this candidate,
not an appointment or a claim that existing governance already requires it.

## 6. Candidate G5 decision record — required core and optional fields

**Required for the literal A1-G5 condition:**

1. an explicitly approved E-10 acceptance plan covering the ten required
   criteria;
2. an explicitly approved execution responsibility (role/office or named
   person; form chosen by Human);
3. a recorded approval, its date, and the approving authority.

**Audit-recommended fields (recommended, not Gate conditions):**

- the exact candidate-plan hash or version;
- a named independent verifier or an explicit alternative;
- identity of the future A1.8 stage-acceptance authority;
- scope of any chosen separation of duties;
- any retention/evidence rule or extra evidence-format rule.

This candidate also recommends recording that **A1-G5 approval is not A1-G2
authorization, not an ADR acceptance, and does not authorize E-10 execution
or A1.1 now**. This is a clarity measure, not an extra admission condition.

## 7. Decision asked of Human

**Decide A1-G5:** approve / revise / deny this E-10 acceptance plan and an
identified execution responsibility. Until then A1-G5 remains NOT VERIFIED
and E-10 remains unexecuted.
