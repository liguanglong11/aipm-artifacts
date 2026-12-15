# A1-G2 — Human Implementation Authorization Decision Package

**A1-G2 DECISION NOW RECORDED SEPARATELY — this file is supporting decision material, not the authorization record itself.**

Date: 2026-12-15 (Asia/Shanghai)

**Classification:** See `REQUIREMENT_CLASSIFICATION_MATRIX.md`. The single
normative A1-G2 condition is the explicit authorization quoted below.
Record-content suggestions and scope menus are audit aids, not separate Gate
conditions.

> **Post-decision update (2026-12-15):** Human authorized **A1.1 ONLY**.
> The formal record is
> `docs/A1_G2_HUMAN_A1_1_ONLY_AUTHORIZATION_RECORD_20261215.md`.
> **A1-G2 is now PASS — SATISFIED.** A1.2–A1.8 remain NOT AUTHORIZED;
> A1-G5 remains NOT VERIFIED. The historical text below is retained as the
> decision-preparation rationale and is superseded on status by that record.

## 1. State when this candidate was prepared (superseded on status)

- A1-G2 then: **FAIL — NOT SATISFIED**.
- A1 then: **NOT AUTHORIZED**.
- A1.1 then: **NOT AUTHORIZED**.
- The unmodified A1 Plan v0.4.5 header records that pre-decision status.

The subsequent 2026-12-15 Human record states the current A1-G2 state and
authorized A1.1-only scope; this candidate is no longer an open request.

## 2. Normative gate text

`docs/M2_1_FORMAL_DESIGN_FREEZE_RECORD.md` §6, line 106:

> **A1-G2 — 明确授权：用户/治理方对 A1 的书面或显式授权；
> 本冻结记录不构成该授权。**

The prior Human record,
`docs/A1_G2_HUMAN_GOVERNANCE_DECISION_RECORD.md`, confirms A1-G2 is the
**HUMAN AUTHORIZATION GATE**. That record only settles the gate definition
and its conflict history; it explicitly does not authorize A1
implementation.

## 3. Exact pass condition

A1-G2 can pass only when the user/governance authority makes a **separate,
explicit, written or recorded authorization for A1 implementation**. The
record must be identifiable as an authorization decision, not as an
implementation report, ADR disposition, stage acceptance, or plan approval.

The following are **not** sufficient by themselves:

- A1-G1 PASS, or any other Gate PASS;
- acceptance of an ADR, including ADR-052/057/061/062/064;
- approval of the A1 Plan or any revision candidate;
- A1.0a baseline acceptance;
- an independent review report;
- a G5 E-10 plan approval;
- a task assignment, a recommendation, silence, or the Harness's own
  execution capability.

A gate status of PASS is a governance determination that the explicit
authorization exists; this candidate cannot create that determination.

## 4. What the authorization may cover — Human must choose

The freeze record requires authorization for "A1"; this package does not
choose the boundary for Human. The freeze text does not prescribe one of the
following boundaries; they are a convenience menu for a clear record. If
Human chooses one, it should state the boundary unambiguously:

1. **A1.1 only** — authorize only A1.1 Foundation. A1.2 and later stages
   remain separately unauthorized until a further explicit act or a later
   valid decision.
2. **A1.1 through A1.8 under Plan v0.4.5** — an umbrella authorization for
   the A1 implementation sequence, expressly subject to every remaining
   Gate, stage acceptance, ADR prerequisite, and stop condition.
3. **Another explicitly bounded scope** — write the exact stages, work
   packages, and exclusions into the record.

An ambiguous reference to "proceed" is not recommended as a scope statement.
Choosing an umbrella scope does not pre-approve any stage result. The scope
menu itself is not an additional Gate-element list.

## 5. What a G2 authorization would permit and would not permit

If a valid G2 authorization exists **and** the applicable preconditions
for the stated scope are met:

- it makes the authorized scope eligible to proceed under Plan v0.4.5;
- for A1.1, this means only the stage described in §7 below can begin,
  subject to its own preconditions and subsequent stage acceptance.

It does **not** itself:

- authorize A1.1 without its other preconditions and the G5 gate;
- authorize A1.2, A1.3, A1.4, A1.5, A1.6, A1.0b, A1.7, A1.8, or the final
  A1 Gate as a result of passing this gate alone;
- accept ADR-059 or ADR-065 (both remain **DEFERRED** per the 2026-12-15
  Human disposition; the source files remain Candidate / NOT ACCEPTED);
- approve the E-10 acceptance plan or name E-10 execution responsibility;
- waive any A1-G1..A1-G7 condition, stage acceptance, ADR requirement, or
  stop condition;
- authorize a real database migration, Landing, a completion claim, or
  A1.1 without the other required decisions.

## 6. A1.1 stage boundary (A1 Plan v0.4.5 §10)

| Field | Boundary |
| --- | --- |
| Objective | Resolver, Manifest/fingerprint, Tokenizer, migration-runner skeleton, test fixtures |
| Preconditions | A1.0a; ADR-052/057/061/062/064 accepted; A1 authorization |
| Scope | `schema/**`, `aipm_engine/db/**`, tests |
| Explicit exclusion | **No 0002 database schema is created; no DB change** |
| Tests | CI-1..7; TK-01..12; R-01..10; Manifest 18/18 |
| Rollback | Code revert; no DB |
| Stop | Manifest not reproducible / Resolver inconsistent |
| Approval | Stage acceptance |

A1.1 is a no-database-change foundation stage. It is the first implementation
stage only after its preconditions are met. Starting it does not start A1.2
or authorize any migration.

## 7. Recommended content of a Human G2 decision record

The freeze text requires an explicit written or recorded authorization but
does not prescribe a document template. For an auditable record, the
following recommended content is offered; these are not additional Gate
conditions:

1. **Decision type:** explicit Human/governance A1 implementation
   authorization (A1-G2).
2. **Decision maker / authority:** a named user or governance body.
3. **Decision:** an unambiguous statement that A1 implementation is
   authorized.
4. **Plan basis:** A1 Implementation Plan v0.4.5 with its SHA-256
   `319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500`;
   if the plan changes, identify the replacement explicitly.
5. **Scope and exclusions:** one of the bounded choices in §4 above.
6. **Conditions:** preserve every remaining A1-G1..A1-G7 and applicable
   ADR/stage prerequisite; state any additional conditions the authority
   chooses to impose.
7. **Date/time and decision provenance:** when and in what record the
   decision was made; who recorded it.
8. **Non-substitution:** this G2 decision does not replace G5, ADR
   acceptance, or any other admission condition.

## 8. Proposed record wording (template for Human — not executed)

> **A1-G2 Human Implementation Authorization**
>
> I, [AUTHORIZER NAME], acting as [USER / GOVERNANCE AUTHORITY], decide on
> [DATE] to authorize A1 implementation under A1 Implementation Plan
> v0.4.5 (SHA-256 `319de008...`), limited to [A1.1 ONLY / A1.1–A1.8 /
> EXACT BOUNDED SCOPE]. This authorization is subject to all remaining
> A1-G1..A1-G7 conditions, every applicable ADR prerequisite, and each
> stage acceptance and stop condition. It does not accept ADR-059 or
> ADR-065, approve the A1-G5 E-10 acceptance plan, waive another Gate, or
> authorize a stage outside the stated scope.

This is a template only. The file naming and format may follow the existing
Human Governance Decision record convention. The candidate does not create
such a record.

## 9. Decision asked of Human

**Decision recorded:** Human authorized A1.1 ONLY on 2026-12-15 — see
`docs/A1_G2_HUMAN_A1_1_ONLY_AUTHORIZATION_RECORD_20261215.md`. This
candidate does not itself grant authorization.
