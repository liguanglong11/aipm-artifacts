# A1 Gate Evidence and Gap Matrix — Preparation Snapshot

Date: 2026-12-15 (Asia/Shanghai)

This is a planning record, not a gate-status change. The A1-G2 status below
reflects the separately recorded 2026-12-15 Human authorization; this packet
did not rerun independent gate reviews.

Requirement classes are defined in `REQUIREMENT_CLASSIFICATION_MATRIX.md`.
Recommendations do not become Gate blockers unless Human adopts them.

## 1. Current gate evidence

| Gate | Normative requirement (Freeze §6 unless noted) | Supplied state | Evidence found in repository | Gap / next step |
| --- | --- | --- | --- | --- |
| **A1-G1** | Independent implementation review | **PASS** (formally closed) | Independent A1-G1 closure result from the preceding review work in this session; no dedicated gate-record file was found by name in `docs/` | Persist the final independent report if a durable gate record is required. Do not reopen absent a contrary report. |
| **A1-G2** | Explicit written/explicit user/governance authorization for A1 implementation; freeze record is not authorization | **PASS — SATISFIED** | **2026-12-15 Human authorization record:** `docs/A1_G2_HUMAN_A1_1_ONLY_AUTHORIZATION_RECORD_20261215.md`; exact evidence “授权”, scope A1.1 ONLY | No longer open. A1.2–A1.8 are not authorized; A1.1 start still awaits G5 and other preconditions. |
| **A1-G3** | ADR 052–066 governance disposition recorded (accepted, or explicitly waived/deferred by authorized party) | **PASS** | Underlying Human disposition record: `docs/A1_G3_REMAINING_ADR_DEFERRED_HUMAN_DECISION_RECORD_20261215.md`. That record itself states it does not declare A1-G3 PASS. No separate consolidated PASS record was located. | Add a clear gate register/attestation if needed for audit traceability. Do not conflate it with G2 authorization. |
| **A1-G4** | A0.4.11/A0.4.12 test execution plan and pass criteria approved | **PASS** | No dedicated A1-G4 PASS decision file located in the repository; status is supplied here; A1 Plan contains the test baseline context | Record the underlying approval evidence in the gate register. |
| **A1-G5** | E-10 acceptance plan **and execution responsibility** approved | **NOT VERIFIED** | A1 Plan §7.2 lists all ten standards; §10 assigns them to A1.8; WAL_BACKUP_SPEC §4 repeats them. No approved plan or approved execution responsibility found. | Use `A1_G5_E10_ACCEPTANCE_PLAN_CANDIDATE.md`. Approval requires a plan and an identified execution responsibility; a named natural person or independent verifier is not required by the freeze text. |
| **A1-G6** | A1 plan includes migration, gates, Legacy, rollback, A1 Gate acceptance conditions | **PASS** | A1 Plan v0.4.5 §3–§10 and Gate section | None recorded for this preparation. |
| **A1-G7** | Do not claim M2.1 DB foundation complete/verified before A1 Gate | **PASS** | Plan headers retain NOT AUTHORIZED / not passed; no completion claim found in the documents inspected | None recorded for this preparation. |

## 2. Cross-gate dependencies that remain regardless of this packet

- **A1-G2** and **A1-G5** are independent Gate conditions. Passing one does
  not satisfy the other.
- ADR-059 and ADR-065 are **DEFERRED** by the 2026-12-15 Human disposition
  record; the source files remain Candidate / NOT ACCEPTED. They are
  prerequisites for A1.2 and A1.8 as stated in A1 Plan v0.4.5; this packet
  does not change their status.
- A1.1 now has A1 authorization limited to **A1.1 ONLY**; it has not started
  and still requires A1-G5, the listed ADR acceptances, and stage acceptance.
- A1.2 cannot begin until its prerequisites, including ADR-059/ADR-065
  acceptance and the applicable stage acceptance, are satisfied. The
  A1.3-PROD-BACKUP and ISO-6 evidence product is distinct from E-10.
- The Plan's stage sequence is the only order authority:
  `A1.0a → A1.1 → A1.2 → A1.3 → A1.4 → A1.5 → A1.6 → A1.0b → A1.7 →
  A1.8 → final A1 Gate`.

## 3. Recommended evidence-quality improvements (not Gate requirements)

1. There is no single consolidated A1-gate register recording all seven
   gate decisions, their basis, date, and the decision record SHA-256.
   Statuses are split across the Plan header, the G2 Human record, the G3
   decision record, and review/task records.
2. No dedicated A1-G4 PASS decision file or dedicated A1-G5 E-10 acceptance
   plan file exists yet.
3. No approved E-10 execution responsibility exists. Independent
   verification and role separation are optional recommendations.
4. The latest independent A1-G1 review exists in the session record but no
   durable gate-record file was found by filename; preserving it in an
   immutable review branch would improve traceability.

## 4. Human decision queue

| ID | Decision needed | Class | Blocked effect if not made |
| --- | --- | --- | --- |
| H-01 | **ANSWERED 2026-12-15 — A1.1 ONLY** (see formal authorization record) | **FROZEN-GATE** | No longer open |
| H-02 | A1-G5: approve/revise/deny the E-10 acceptance plan and criteria | **G5-NECESSARY** | A1-G5 stays NOT VERIFIED; A1 admission remains incomplete |
| H-03 | Identify and approve E-10 execution responsibility (a person, role/office, or other unambiguous responsible party) | **G5-NECESSARY** | A1-G5 condition incomplete if no execution responsibility is approved |
| H-04 | Optionally name an independent verifier, require role separation, or add further evidence-format fields | **RECOMMENDED** | Not a Gate blocker unless Human explicitly adopts it |
| H-05 | Choose whether G2 and G5 decisions are separate records or one clearly enumerated combined record | **HUMAN-OPTION** | Presentation choice; do not infer consent |
| H-06 | Confirm a consolidated gate-decision register for G1/G3/G4/G6/G7 evidence | **RECOMMENDED** | Audit traceability only; not a Gate blocker |

**No additional Human decision is made by this matrix.** Post-record state:
A1-G2 = PASS; A1-G5 = NOT VERIFIED; A1.1 = scope-authorized, not started,
and blocked by A1-G5; A1.2–A1.8 = NOT AUTHORIZED; E-10 = NOT EXECUTED.
