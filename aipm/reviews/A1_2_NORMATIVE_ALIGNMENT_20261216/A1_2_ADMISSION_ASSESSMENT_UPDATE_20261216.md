# A1.2 Admission Assessment — Update After 2026-12-16 Design Decisions

> **REVIEW CANDIDATE — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

## 1. Recommendation

**NOT READY — A1.2 is not authorized.**

The 2026-12-16 Human accepted design decisions for **ADR-M2-065 v0.3.0** and
**`ISO-1.0.2-DOCTOR-LOCK-ERRATA-01`** resolve the previously identified
doctor-lock conflict at the design-decision level. They do **not** make A1.2
ready: ADR-059 is still not accepted, H-1..H-7 remain OPEN, the handle
capability is not certified, all A1.2 tests and §6.1 evidence are still
unproduced, and no A1.2 implementation authorization exists.

This update does not change any Gate status or grant any authorization.

## 2. Accepted design decisions vs effective baseline

| Object | Accepted design decision (2026-12-16) | Official baseline still on disk |
| --- | --- | --- |
| ADR-M2-065 | **v0.3.0 accepted design direction and revised content** | `docs/adr/ADR-M2-065.md` is still **v0.2.1**, Candidate / NOT ACCEPTED / DEFERRED. v0.3.0 is present only as `docs/reviews/ADR_065_REVISION_CANDIDATE_20261216.md` (`59a6128e…afde3`). |
| Doctor-lock correction | **`ISO-1.0.2-DOCTOR-LOCK-ERRATA-01` accepted design correction** | `docs/ISOLATION_AND_LOCK_SPEC.md` is still **1.0.2** (`8fa2f36d…850da`). The correction appears only in review candidates. |
| Manifest / plan / startup gate | No landing authorization | Manifest **1.2.7** (`521eb175…c17590`), Plan **0.4.5** (`319de008…190500`), STARTUP_GATE_SPEC **1.0.0** (`46f139b4…01958`) are unchanged. |
| A1.1 | Accepted code candidate `60b8af773db9bb219df82494e69d45b68912a092`, review-record head `a88c582f5b48f7e21623cc2923d13bc30811a4aa` | A1.1 acceptance remains as supplied; this task does not modify it. |

The direct Human statement in the review request is the authority for the
two 2026-12-16 design decisions; no separately issued acceptance-record file
was found in the inspected repository. That is a record-location observation,
not a new Gate condition. Acceptance is design-level only: no official file,
Manifest hash, acceptance record, or change record was changed by this
candidate packet.

## 3. A1.2 admission prerequisites (Plan v0.4.5 §10, lines 913–925)

The Plan's A1.2 row names **A1.1** and **ADR 059/065 acceptance** as
preconditions. A1.2 authorization is separately required and has not been
given.

| Prerequisite | Status after 2026-12-16 |
| --- | --- |
| A1.1 accepted | **MET** (accepted code candidate and review record; supplied baseline). |
| ADR-059 accepted | **UNMET** — deferred, Candidate / NOT ACCEPTED; its evidence risks remain. |
| ADR-065 accepted | **ACCEPTED DESIGN DECISION** — v0.3.0 content accepted 2026-12-16, but official file remains v0.2.1 and no landing occurred. Do not cite the candidate as landed normative text. |
| A1.2 implementation authorization | **NOT GRANTED** — this task is candidate preparation and review publication only. |
| Relevant accepted A1 baseline gates | A1-G1..A1-G7 **PASS** is the supplied baseline; not re-adjudicated here and not an admission decision. |

The new doctor-lock alignment removes a text contradiction **only at design
level**. It neither satisfies ADR-059 nor closes H-1..H-7, and it does not
create A1.2 authorization.

## 4. Independent blockers and evidence still missing

| Blocking matter | Current status (must remain explicit) | Distinction |
| --- | --- | --- |
| H-1..H-7 | **All OPEN.** H-1 and H-7 require formal Human approval; H-2..H-6 require actual capability/coverage verification. No handle check has executed; no PASS exists. | Required before OP-4.1; an uncompleted handle-Gate prerequisite, not evidence that an executed check failed. |
| Handle capability | **尚未完成/准入未满足（BLOCKED）**; no actual Gate result. | BLOCKED means not certified, not a failed run. |
| Old CLI compatibility | Old CLI (M1.1) ignores advisory locks; package removal + maintenance window + ISO-3/4 + OP-7 remain the controls. This residual is not closed by accepting ADR-065. | Compatibility residual remains independent. |
| Non-atomic handoff | release-then-acquire has an intentional short window; no claim of atomicity or zero window. | Unchanged; no new assertion or waiver. |
| ADR-059 acceptance and evidence | Still **DEFERRED / Candidate / NOT ACCEPTED**; BK-01..06 and E-10 unexecuted; A1.3-PROD-BACKUP absent; recovery/reporting details OPEN. | A1.2 precondition unmet; accepting ADR-065 does not imply ADR-059. |
| BK-01..BK-06 | **NOT EVALUATED / AUTHORIZATION REQUIRED**; A1.2 fixture only, not production backup evidence. | Tests/evidence to produce during authorized A1.2 implementation; not pre-existing admission credentials. |
| LL-01..LL-08 basics | Not executed; no operational lock protocol evidence. LL remains assigned to A1.2 basic evidence in Plan §10 A1.2 test row. | In-stage evidence, not an admission prerequisite already met. |
| §6.1 maintenance-window and handle-Gate evidence | Fields not produced; no actual handle result. Required fields include canonical DB path, DB/-wal/-shm scope, UTC check time, related PIDs/commands, result, operator confirmation, failure reason. | Work/evidence to produce during authorized A1.2; absence now is expected, not a failed test. |
| E-10 | E10-01..E10-10 are A1.8, unexecuted. | Later-stage evidence; no A1.2 claim. |
| A1.3-PROD-BACKUP | Absent; belongs to A1.3 after A1.2; distinct from A1.2 BK fixture evidence and ISO-6. | Do not use BK fixtures to claim production backup. |
| A1.2 implementation authorization | **NOT GRANTED.** | No implementation or DB/lock operation is permitted by this candidate package. |

## 5. Admission prerequisites vs in-stage evidence

- **Entry prerequisites** from the Plan's A1.2 row: A1.1 accepted and
  ADR-059/065 accepted, plus the applicable A1 authorization decision.
  At this date ADR-059 and authorization remain unmet; ADR-065 is accepted
  only as a design decision and has not been landed.
- **Tests/evidence to be produced after authorization** are the A1.2 stage's
  own acceptance evidence: BK-01..BK-06, the LL-01..LL-08 basics, and the
  complete §6.1 evidence fields. Their current state is not a reason to call
  them failed; it does mean they cannot yet support acceptance.
- **Handle-gate prerequisites (H-1..H-7)** are a distinct conditional gate
  requirement for OP-4.1; they remain OPEN and are not resolved by this
  alignment. They must not be reported as passed or waived.
- **Later-stage evidence** (A1.3-PROD-BACKUP; E-10 at A1.8) is explicitly not
  an A1.2 test or admission prerequisite and cannot be claimed early.

## 6. What would change the admission result

A later, explicitly recorded Human decision must at minimum:

1. accept ADR-059 after its re-review and resolve its unresolved backup/
   recovery obligations without pretending they are verified;
2. complete H-1..H-7 with auditable evidence and formal approval of the
   applicable rules;
3. separately authorize A1.2 implementation; and
4. if the normative successor texts are to be relied on as the effective
   baseline, authorise their authorised landing and Manifest/change-record
   updates (this packet does not).

The completed A1.2 acceptance would still need the Plan's stage tests and
evidence. This assessment does not authorise any of the above.
