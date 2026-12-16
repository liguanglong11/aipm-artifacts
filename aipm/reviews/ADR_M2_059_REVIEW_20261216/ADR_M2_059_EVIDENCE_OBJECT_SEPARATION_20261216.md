# ADR-M2-059 — Evidence-Object Separation

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

| Object | Authority / definition | Stage | Current state | May support | Must not be used as |
| --- | --- | --- | --- | --- | --- |
| **BK-01..BK-06** | Plan §7.1 lines 503–514; ADR-059 §10/§13 | A1.2 in-stage fixture capability | **NOT EVALUATED / AUTHORIZATION REQUIRED** | A1.2 fixture capability evidence; the A1.2 stage acceptance tests | A1.3 production backup; E-10; proof that real backup/restore has been verified |
| **A1.3-PROD-BACKUP** | Plan §7.1 lines 516–523; ISO §5; ADR-059 §8 | A1.3, a distinct production object created for a migration | **absent**, A1.3 not reached | The actual migration's backup evidence after ISO-6 | A1.2 BK result; historical snapshot; ISO-6 itself |
| **ISO-6** | ISO §3/§5; Plan §6.2/§7.1 | A1.3 Gate at OP-5B | **not executed / no result** | A completion/validation Gate result for this backup | The backup artifact; BK fixture; E-10 result |
| **E-10 / E10-01..10** | WAL §4; Plan §7.2 | A1.8 execution obligations | **unexecuted** | Later E-10 acceptance evidence | A1.2 fixture evidence; production backup evidence; startup/health result |
| **LL-01..LL-08 basics** | Plan §10 line 921; §6 test row line 437 | A1.2 in-stage lock/lifecycle tests (A1.2 basic) | not executed | Lock lifecycle / legacy-process evidence | Backup/restore correctness evidence; handle-Gate evidence |
| **H-1..H-7 and handle capability** | Plan §6.1 lines 443–478; ISOLATION §4 | pre-OP-4.1 conditional handle gate; A1.2 scope/status | **all OPEN; handle capability BLOCKED** | Eventual handle-Gate evidence and approval | Backup evidence, BK pass, LL pass, or a substitute for authorization |
| **§6.1 fields** | Plan §6.1 lines 466–476 | A1.2 maintenance-window / handle-Gate records | not produced | Handle-Gate evidence record | Backup reporting fields; A1.2 evidence format for BK/restore |
| **ADR-059 design acceptance** | Human decision only; ADR v0.2.1 currently DEFERRED | pre-A1.2 decision | **not accepted**; this review recommends revision first | One A1.2 admission prerequisite (design acceptance) | Any implementation/verification evidence or A1.2 authorization |
| **A1.1 accepted code** | `60b8af…` accepted; report/evidence | completed prior stage | accepted | Resolver/transaction foundation only | Proof of backup/restore correctness; BK/E-10 evidence |

## Classification of requirements

### Prerequisites to accepting ADR-059's design

None of BK-01..06, A1.3-PROD-BACKUP, ISO-6, E-10, LL-01..08 or H-1..H-7 need
to exist to accept a **design**. Acceptance still requires a Human decision on
the design text, including resolution of the open restore-failure,
restore-lock and reporting points identified by this review. No evidence object
substitutes for that decision. A1.1's accepted foundation does not prove the
design either.

### Prerequisites to A1.2 admission

From Plan §10 line 918 and the current admission record:

- A1.1 accepted — met by the supplied accepted baseline.
- ADR-059 accepted — **not met** (still DEFERRED; this review says revision
  required before acceptance).
- ADR-065 accepted — accepted design content 2026-12-16; official baseline
  still v0.2.1 / not landed. The normative alignment candidates are also
  not landed.
- A1.2 implementation authorization — **not granted**.
- H-1..H-7 / handle capability — remains OPEN / BLOCKED and is not satisfied
  by ADR-059 acceptance; it is an independent gate prerequisite in the Plan's
  A1.2 status/§6.1 boundary.

### Evidence to be produced during authorized A1.2

**BK-01..BK-06**, the **LL-01..LL-08 basics**, and the **§6.1 evidence fields**
are in-stage acceptance evidence to produce after authorization. This review
has not run any of them. Their absence at admission is not an executed
failure, and they are not pre-existing entry prerequisites.

### Later-stage obligations

**A1.3-PROD-BACKUP** and **ISO-6** belong to A1.3; **E10-01..E10-10** belong
to A1.8. They are not A1.2 tests and do not block ADR-059 design acceptance.

## No substitution rule

The five evidence objects remain non-interchangeable:
`A1.2 BK fixture evidence ≠ A1.3-PROD-BACKUP evidence ≠ ISO-6 Gate result ≠
E-10 execution evidence`, and `LL` lock-lifecycle evidence and `H` handle
evidence are independent. No acceptance or admission claim in this review
merges them.
