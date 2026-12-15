# A1-G2 / A1-G5 — Requirement Classification and Source Alignment

Date: 2026-12-15 (Asia/Shanghai)

**Candidate analysis — A1-G2 is separately recorded as PASS (A1.1 ONLY, 2026-12-15); A1-G5 is not approved.**

## Legend

| Tag | Meaning |
| --- | --- |
| **FROZEN-GATE** | Explicit condition in `docs/M2_1_FORMAL_DESIGN_FREEZE_RECORD.md` §6 (lines 101–111). Must be satisfied for A1 admission. |
| **FROZEN-PLAN** | Explicit scope, prerequisite, test requirement, or boundary in A1 Plan v0.4.5. Binding for the stage, but not itself a new Gate condition. |
| **G5-NECESSARY** | Inherent in the literal A1-G5 condition "E-10 验收计划与执行责任被批准": an E-10 acceptance plan and an execution responsibility must be approved. This says nothing about separate natural persons or particular record fields. |
| **CANDIDATE-PLAN** | Proposed content for the E-10 acceptance plan. It becomes the approved plan only if Human approves that plan; it is not an additional condition independent of G5. |
| **RECOMMENDED** | Governance suggestion. Not a Gate blocker unless Human explicitly adopts it. |
| **HUMAN-OPTION** | No frozen answer; Human may choose or decline. |

## 1. Frozen Gate and plan requirements

| # | Statement | Class | Exact source |
| --- | --- | --- | --- |
| R1 | All A1-G1..A1-G7 must be satisfied before entering A1; they are separate requirements | **FROZEN-GATE** | Freeze §6, lines 101–111 |
| R2 | A1-G2 is explicit authorization: user/governance written or explicit authorization for A1 implementation; the freeze record is not authorization | **FROZEN-GATE** | Freeze §6, line 106 |
| R3 | A1-G5 is: E-10 acceptance plan **and** execution responsibility are approved | **FROZEN-GATE** | Freeze §6, line 109 |
| R4 | The ten E-10 standards are as listed, E10-01 through E10-10 | **FROZEN-PLAN** | Plan §7.2, lines 525–538; WAL_BACKUP_SPEC §4, lines 39–52 |
| R5 | All ten are A1.8 scope; A1.8 comes after A1.7 and requires ADR-059/ADR-065 | **FROZEN-PLAN** | Plan §10 A1.8, lines 1012–1023; sequence §2 |
| R6 | E-10 is unexecuted; the present status forbids claiming backup/restore is verified | **FROZEN-PLAN** | Plan §7.2 heading; WAL_BACKUP_SPEC §5, line 56 |
| R7 | A1.2 BK fixture evidence, A1.3-PROD-BACKUP evidence, and ISO-6 Gate results are three non-substitutable evidence objects | **FROZEN-PLAN** | Plan §7.1, lines 503–523 |
| R8 | A1.1 is a no-DB-change stage with the listed objective, prerequisites, scope, tests, rollback, stop, and stage acceptance | **FROZEN-PLAN** | Plan §10 A1.1, lines 900–911 |
| R9 | Plan v0.4.5 is the stage-order authority; its unmodified header records the pre-authorization status | **FROZEN-PLAN / pre-decision snapshot** | Plan header; sequence §2; §10; later authorization record below |
| R10 | A1-G5 does not require E-10 to be executed or passed yet; it requires the acceptance plan and execution responsibility to be approved | **FROZEN-GATE reading** | Freeze §6 line 109; E-10 is an A1.8 test item per Plan §7.2/§10 |

## 2. What A1-G5 does and does not require

**Required to satisfy the literal Gate condition**

- an E-10 acceptance plan covering the required E-10 scope;
- an identified, approved **execution responsibility**;
- a recorded approval (the freeze text says "被批准"; it does not prescribe
  a particular document template).

**Not stated in the frozen Gate condition**

- a named natural person as executor;
- a named independent verifier;
- separation of execution, verification, and acceptance;
- different natural persons for those roles;
- a unified/consolidated Gate register;
- particular evidence filenames, hashes, timestamps, or a mandated record
  schema.

Those are categorized as **RECOMMENDED** or **HUMAN-OPTION** below. None
should be used to mark A1-G5 FAIL unless Human explicitly adopts it as part
of the approved plan.

## 3. Requirement classification of packet content

| Item | Class | Note |
| --- | --- | --- |
| All ten E10-01..10 criteria | **FROZEN-PLAN** | Required A1.8 scope; all must pass for A1.8 |
| A1.8 is after A1.7 and requires ADR-059/065 | **FROZEN-PLAN** | Preconditions in Plan §10, line 1017 |
| E-10 remains unexecuted until A1.8 | **FROZEN-PLAN** | Do not claim verification now |
| "E-10 acceptance plan and execution responsibility approved" | **G5-NECESSARY** | Exact Gate condition |
| Candidate uses one unified `E10-EXECUTOR` role for all ten E10 scenarios | **CANDIDATE-PLAN** | A convenience proposal; not a frozen role model; the role is UNASSIGNED |
| Candidate per-run evidence metadata (hashes, timestamps, commands, environment) | **CANDIDATE-PLAN** | Proposed for auditability; not frozen text |
| Candidate plan's fail-closed rerun/no-overwrite rule | **CANDIDATE-PLAN** | Proposed plan rule |
| Independent verification by a non-executor | **RECOMMENDED** | Not a frozen condition; do not gate A1-G5 on it |
| Separation of execution / verification / acceptance | **RECOMMENDED** | Not required by the freeze text |
| Distinct natural persons for the roles | **RECOMMENDED / HUMAN-OPTION** | Not required |
| Named verifier, G5 approver identity, or stage-acceptor identity | **RECOMMENDED** | A valid recorded approval is required, but no specific job title or natural person is named by the freeze text |
| Consolidated Gate-decision register for G1/G3/G4/G6/G7 | **RECOMMENDED** | Evidence-quality improvement; not an A1 Gate requirement |
| Whether roles are combined or separated | **HUMAN-OPTION** | Human decides; no default assumption |
| Whether G2 and G5 are one or multiple decision records | **HUMAN-OPTION** | Clarity choice; must not obscure the distinct Gates |

## 4. A1-G2 authorization boundary

**FROZEN-GATE (line 106):** "用户/治理方对 A1 的书面或显式授权；
本冻结记录不构成该授权."

The gate text requires an explicit authorization; it does not prescribe a
specific wording or a fixed document name. The proposed scope choices in the
G2 candidate (A1.1 only / A1.1–A1.8 / other) are a helpful disambiguation,
not four certified legal forms. An authorization should be unambiguous to
be usable; the exact form remains Human's choice.

**Recorded on 2026-12-15:** Human authorized **A1.1 ONLY**. See
`docs/A1_G2_HUMAN_A1_1_ONLY_AUTHORIZATION_RECORD_20261215.md`.
**A1-G2 = PASS. A1.1 authorization = GRANTED, A1.1 ONLY; A1.1 has not
started and still requires A1-G5 and applicable preconditions.** A1.2–A1.8
remain NOT AUTHORIZED. The frozen plan header's NOT AUTHORIZED text is the
pre-decision snapshot and was not edited.

## 5. Source boundary summary

- Freeze §6 (lines 101–111): all Gate definitions.
- A1 Plan §7.2 (lines 525–538): E10-01..E10-10 and exact pass standards.
- A1 Plan §10 A1.8 (lines 1012–1023): E-10 is an A1.8 test item.
- A1 Plan §7.1 (lines 503–523): three non-substitutable evidence objects.
- A1 Plan §10 A1.1 (lines 900–911): A1.1 boundary.
- WAL_BACKUP_SPEC §4 (lines 39–52): same E-10 acceptance table.
- WAL_BACKUP_SPEC §1–§2 (lines 13–29): backup/restore procedure.

The detailed operations and evidence lists in the candidate plan are
source-derived interpretations from these clauses and from the upstream
`docs/M2_1_A0_4_FINAL_FREEZE_PREPARATION.md` §9; they are candidate plan
content, not a second independent set of Gate clauses.

**No additional Gate conditions are introduced by this classification.**
