# ADR-M2-059 v0.2.1 — Deferred ADR Re-review

Date: 2026-12-16 (Asia/Shanghai)

**Review status: CANDIDATE FOR HUMAN DECISION — the ADR is not accepted and
is not modified by this document.**

## 1. Exact object and historical deferral

| Field | Value |
| --- | --- |
| Title | ADR-M2-059 — WAL 快照/恢复与 E-10 |
| Exact deferred version | **0.2.1** |
| File | `docs/adr/ADR-M2-059.md` |
| SHA-256 (recomputed) | `d521ca0c3dfb0f0763a2bc794aa84ac371d1cf7b268e3bfbe775518f0c816268` |
| Decision status / acceptance | **Reconstructed Draft / Candidate / NOT ACCEPTED** |
| Historical original | MISSING (the deferred object is the reconstructed draft) |
| Deferral authority | Human, 2026-12-15, `docs/A1_G3_REMAINING_ADR_DEFERRED_HUMAN_DECISION_RECORD_20261215.md` (SHA-256 `e5c3c71685cd02fae47d27d405f8fa0300ee6e999b13544449265767d886c3f5`), lines 83–93 |

The deferral record's exact terms for this ADR:

- Stage: **A1.2 准入前**; deferring this ADR blocks A1.2 and later stages.
- Re-review condition: **before A1.2 admission, confirm the backup and
  restore acceptance conditions, with no earlier claim that they are
  verified.**
- Dependencies: ADR-M2-057, 065, 064; A1.2 BK-01..06 fixture requirements
  and A1.3 `A1.3-PROD-BACKUP` remain distinct.
- Unresolved risks: BK-01..06 and E-10 unexecuted; A1.3-PROD-BACKUP absent;
  recovery/reporting details OPEN; cannot claim backup/restore verified.

The deferral record also states: **DEFERRED ≠ ACCEPTED**, **DEFERRED does
not mean the technical solution is validated**, and no ADR text or status
was changed (lines 140–152).

## 2. What A1.1 actually changed

The accepted A1.1 review-record head is
`a88c582f5b48f7e21623cc2923d13bc30811a4aa`; its accepted code candidate is
`60b8af773db9bb219df82494e69d45b68912a092`.

A1.1 supplied:

- the accepted Resolver contract (`ResolvedDatabase`, canonical path,
  lock path from the same object);
- Settings/path wiring, engine connect-arg use, and the migration-runner
  skeleton using the accepted SQLite transaction recipe.

It did **not** supply:

- a production WAL backup/restore implementation;
- BK-01..06 fixture execution or evidence;
- A1.3-PROD-BACKUP (by the stage boundary this belongs to A1.3 and has not
  been produced);
- E-10 execution (A1.8);
- any closure of the recovery/reporting details marked OPEN.

The `aipm_engine/db/migration_recovery.py` helper is explicitly test-only
and states that it is not the A1.3-PROD-BACKUP protocol or ADR-059 evidence.
It cannot be counted toward BK-01..06.

## 3. Re-review finding against the accepted baseline

**Status of the original reasons:** still valid.

| Deferral point | State after accepted A1.1 | Effect |
| --- | --- | --- |
| BK-01..06 unexecuted | No A1.2 implementation/authorization; not evaluated | Acceptance remains a design decision, not verification |
| A1.3-PROD-BACKUP absent | Expected: A1.3 is not reached | Distinct future object; must not be conflated with BK fixtures |
| E-10 unexecuted | Expected: A1.8 | No claim of backup/restore verified |
| Recovery/reporting details OPEN | No resolution recorded (ISOLATION §9 line 142) | Cannot represent them as closed |
| ADR-065 dependency | Still DEFERRED; v0.2.1 also needs doctor-lock revision | Blocks treating the dependency as accepted |
| ADR-064 path/lock contract | Accepted and implemented by A1.1 | This dependency is now usable, but does not establish backup evidence |

A1.1 does not create a textual contradiction with ADR-059. Its path/
lock-identity foundation is compatible with 059's use of the same
`ResolvedDatabase`; no WAL backup or recovery code path has been declared
implemented.

## 4. Unresolved dependencies, technical risks and evidence

- **Evidence:** BK-01..06 are NOT EVALUATED / AUTHORIZATION REQUIRED; no
  records exist. They test only fixture capability and cannot substitute
  for A1.3-PROD-BACKUP.
- **Dependency:** ADR-057 and ADR-064 are in the accepted A1.1 baseline;
  ADR-065 is still deferred and a revised ADR-065 candidate is required
  because of its doctor-lock conflict with accepted ADR-064 D16.
- **Implementation:** no A1.2 backup/restore delivery exists yet; no
  production backup exists.
- **Open items:** recovery/reporting details, the A1.2 evidence format,
  and the open recovery cases in ISOLATION §9 remain unresolved. Inventing
  their content here would exceed the authorized review.
- **Scope boundary:** acceptance of ADR-059 would not mean backup/restore
  is verified and would not be evidence for A1.3-PROD-BACKUP or ISO-6.

## 5. Proposed disposition

**CAN NOW BE RECONSIDERED — for Human acceptance decision on the exact
v0.2.1 object, without a textual revision candidate proposed by this
review.** It remains **DEFERRED / NOT ACCEPTED** until Human acts; this
review does not accept it.

Recommended conditions for any acceptance record:

1. cite the accepted object exactly (v0.2.1, SHA-256 above);
2. state that acceptance is a design decision only: BK-01..06, E-10 and
   A1.3-PROD-BACKUP remain unexecuted/absent;
3. require the ADR-065 dependency to be resolved (including its doctor-lock
   revision) before A1.2 admission is treated as complete;
4. keep all open recovery/reporting and evidence-format issues explicitly
   open and never represent them as verified.

No source ADR or status is changed by this review.
