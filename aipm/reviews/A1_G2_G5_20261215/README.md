# A1-G2 / A1-G5 Gate Decision Preparation — Candidate Packet

**Status: A1-G5 CANDIDATE MATERIAL ONLY — NOT APPROVED. A1-G2 is PASS by a separate Human authorization record dated 2026-12-15, limited to A1.1 ONLY.**

Date: 2026-12-15 (Asia/Shanghai)

This packet prepares the remaining A1-G5 decision and retains the G2 decision
rationale. The A1-G2 decision is in a separate formal Human record. This
packet does not modify the frozen baseline, an ADR, the A1 Plan, or any
governance status beyond pointing to that record. It does not start A1.1.

## Source baseline

- `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md`, version 0.4.5,
  SHA-256 `319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500`
- `docs/M2_1_FORMAL_DESIGN_FREEZE_RECORD.md` §6 — A1 admission Gates
- `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` v1.2.7 — frozen manifest
- `docs/WAL_BACKUP_SPEC.md` §4 — E-10 acceptance table
- `docs/A1_G2_HUMAN_GOVERNANCE_DECISION_RECORD.md` — gate definition decision,
  not implementation authorization
- `docs/A1_G2_HUMAN_A1_1_ONLY_AUTHORIZATION_RECORD_20261215.md` — the new
  formal A1-G2 authorization record: A1.1 only

## Prepared files

1. `A1_G2_HUMAN_DECISION_PACKAGE_CANDIDATE.md`
2. `A1_G5_E10_ACCEPTANCE_PLAN_CANDIDATE.md`
3. `REQUIREMENT_CLASSIFICATION_MATRIX.md`
4. `A1_GATE_EVIDENCE_AND_GAP_MATRIX.md`
5. `HUMAN_DECISIONS_REQUIRED.md`

The classification matrix separates **FROZEN-GATE**, **FROZEN-PLAN**,
**G5-NECESSARY**, **CANDIDATE-PLAN**, **RECOMMENDED**, and **HUMAN-OPTION**
statements. Independent verification, role separation, distinct natural
persons, and a consolidated gate register are recommended or Human options,
not Gate conditions.

## What already exists and is not duplicated

- The A1 Plan v0.4.5 is the formal implementation plan and remains the only
  stage-order authority. It already contains the short E-10 table at §7.2
  and the A1.8 stage block at §10.
- `docs/WAL_BACKUP_SPEC.md` §4 contains the E-10 scenario list.
- `docs/A1_G2_HUMAN_GOVERNANCE_DECISION_RECORD.md` records a prior Human
  decision about the *definition* of A1-G2 and confirms that the prior
  unsupported A1-G2 PASS is not accepted. It explicitly does **not**
  authorize A1 implementation.
- The subsequent dedicated A1-G2 implementation-authorization record is
  `docs/A1_G2_HUMAN_A1_1_ONLY_AUTHORIZATION_RECORD_20261215.md`.
- No dedicated G5-approved E-10 acceptance plan was found; this packet
  supplies the candidate.

The existing records above remain untouched. This packet adds only new
workspace-level candidate material; its source-alignment corrections do not
change any Gate status.

## Current gate snapshot after the A1-G2 authorization record

| Gate | Current state |
| --- | --- |
| A1-G1 | PASS — formally closed |
| A1-G2 | **PASS — explicit Human authorization recorded: A1.1 ONLY** |
| A1-G3 | PASS |
| A1-G4 | PASS |
| A1-G5 | NOT VERIFIED |
| A1-G6 | PASS |
| A1-G7 | PASS |

These states are recorded in
`A1_GATE_EVIDENCE_AND_GAP_MATRIX.md` together with source and evidence gaps.
The G2 entry is updated by
`docs/A1_G2_HUMAN_A1_1_ONLY_AUTHORIZATION_RECORD_20261215.md`; this packet
does not approve G5 or change any other Gate.

## Bottom line

- **A1-G2 is PASS** following the separate 2026-12-15 Human authorization.
- **A1.1 implementation authorization is GRANTED for A1.1 ONLY**, but A1.1
  has not started and remains subject to A1-G5 and all other applicable
  preconditions.
- **A1.2–A1.8 remain NOT AUTHORIZED.**
- **A1-G5 remains NOT VERIFIED** until the E-10 acceptance plan and an
  identified execution responsibility are approved.
- Even if both gates later pass, every other admission condition and stage
  prerequisite in the A1 Plan remains in force. G2 and G5 are independent
  gates and do not accept ADR-059/ADR-065 or waive other gates.
- This packet makes no G5 decision. The A1-G2 decision is recorded only in
  the separate Human authorization record named above.

## Approval semantics

Candidate files are not approvals. A1-G2 is recorded separately. If the
Human chooses to decide A1-G5, that decision should be recorded in its own
Human Governance Decision record identifying the decision maker, the exact
plan/candidate version and hash, the chosen execution responsibility, and
the date. The G5 record form proposed in this packet is a template, not an
executed record.
