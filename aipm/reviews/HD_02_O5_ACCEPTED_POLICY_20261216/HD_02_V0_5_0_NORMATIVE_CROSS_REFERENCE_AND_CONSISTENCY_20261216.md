# HD-02 v0.5.0 — Normative Cross-Reference and Consistency Check

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

## 1. Checked scope

- `ADR_M2_059_v0_5_0_REVIEW_CANDIDATE_20261216.md`
- `WAL_BACKUP_SPEC_1_2_0_REVIEW_CANDIDATE_20261216.md`
- `HD_02_O5_ACCEPTED_DECISIONS_RECORD_20261216.md`
- `HD_02_O5_N1_N6_TRACEABILITY_MATRIX_20261216.md`
- `HD_02_V0_5_0_STATE_MACHINE_20261216.md`
- `HD_02_V0_5_0_CRASH_POINT_FAILURE_MODE_MATRIX_20261216.md`
- `HD_02_V0_5_0_OPEN_ITEM_REGISTER_20261216.md`

Inputs checked for relation: the accepted HD-02-M1..M6 decisions,
accepted HD-02-O5-N1..N6 policy (Option B), O5 R2 N5 semantics, O5 R2 HD-03
Exclusive Reseal Window clarification, O5 R2 WAL/SHM consistency
clarification, ADR-059 v0.4.0, WAL 1.1.0, ISOLATION 1.0.2 and the A1 Plan
0.4.5.

## 2. Result

**PASS at documentation-consistency level.** No unresolved contradiction was
found. The successor adds the accepted O5 design policy without turning the
ADR or WAL candidate into an accepted/effective document and without closing
HD-03, HD-04, HD-02-O1/O2/O3/O4/O6 or A1 gates.

| Check | Result | Anchor evidence |
| --- | --- | --- |
| O5-N1–N6 all represented in the ADR | PASS | ADR v0.5.0 §8.2 O5-N1..N6 |
| O5 clean-session policy represented in WAL | PASS | WAL 1.2.0 §2.2.7–11, §2.9, §2.11–2.12 |
| M1–M6 accepted clause lines preserved without renumbering | PASS | all old `M1.1..M6.4` lines still present |
| Existing WAL HD-02 acceptance points E1–E15 preserved | PASS | WAL §4.2 E1–E15 retained; E16–E30 added |
| Normal startup permits only positively verified `CLEAN_NEVER_RESTORED` / `CLEAN_AFTER_RESTORE` | PASS | ADR §8.1 M3.5; WAL §2.2.2, §2.9 |
| `NORMAL_SESSION_ACTIVE` is durable before normal connection and never startup authority | PASS | ADR §8.2 O5-N2; WAL §2.2.7, §2.9 |
| Normal writes/checkpoints do not form or claim a clean reseal | PASS | ADR §8.2 O5-N2; WAL §2.9, §2.12.4 |
| Clean-shutdown reseal requires the continuous HD-03 Exclusive Reseal Window | PASS | ADR §8.2 O5-N3; WAL §2.2.8–9, §2.12.2–6 |
| HD-03 excludes no lock design: lock set/order/ownership/lifecycle/timeout/legacy CLI remain OPEN | PASS | ADR §8.2 closing paragraph, §13, §15; WAL §2.10.1, §2.12.1 |
| No automatic reseal without verified HD-03 capability | PASS | ADR §8.2 O5-N3, §13; WAL §2.2.9, §2.12.7 |
| Abnormal exit/power loss/ambiguous state/missing bad record/fingerprint mismatch → UNRESOLVED | PASS | ADR §8.2 O5-N4; WAL §2.2.10, §2.9, §2.12.6 |
| `baseline_generation` is positive, lineage-scoped, contiguous, never reset, +1 per success | PASS | ADR §8.2 O5-N5; WAL §2.11; §4.2 E17/E28 |
| `database_lineage_id`, `bootstrap_id`, `restore_lineage_id`, `state_record_sequence` separate from generation | PASS | WAL §2.1, §2.11 |
| Generation is not content proof; composite fingerprint still required | PASS | ADR §8.2 O5-N5; WAL §2.11 |
| Alternative mechanism needs new Human approval | PASS | ADR §8.2 O5-N6 |
| WAL/SHM is observed after exclusion; no last-close or checkpoint-success assumption | PASS | WAL §2.12.3–5 |
| M2 original-preservation/checkpoint boundaries intact | PASS | ADR §8.1 M2.4–M2.9; WAL §2.4–§2.5 |
| M4 no-auto-rollback / Human authority intact | PASS | ADR §8.1 M4.1–M4.6; WAL §2.7 |
| M5 retention/cleanup boundary intact | PASS | ADR §8.1 M5; WAL §2.8 |
| HD-04 report/evidence schema not selected | PASS | ADR §13, §15; WAL §2.10.5 |
| Official ADR/WAL/Manifest baseline unchanged | PASS | git diff / source-hash evidence; no official path changed |

Detailed mechanical results are in
`HD_02_V0_5_0_INTEGRATION_20261216_EVIDENCE/hd02_v0_5_0_document_checks.txt`.

## 3. Conflict-resolution log

| Prior candidate text | Successor treatment | Effect |
| --- | --- | --- |
| ADR v0.4.0 §15 `HD-02-O5 OPEN` | Replaced by `HD-02-O5 — ACCEPTED 2026-12-16 (no longer OPEN)` with the HD-03 condition retained | status corrected; no new decision |
| WAL 1.1.0 §2.2.7 says clean-baseline advancement is OPEN | Replaced by accepted §2.2.7–11 | status and procedure integrated |
| ADR v0.4.0 subsections §8.2 migration rules | Renumbered to §8.3; new O5 clauses inserted as §8.2 | navigation only; old M1–M6 clauses unchanged |
| WAL 1.1.0 versions in companion references | Updated to 1.2.0 for the successor; v1.1.0 retained as historical predecessor in source trace | version/trace only |
| `NORMAL_SESSION_ACTIVE` absent from state vocabulary | Added to WAL §2.9 and state machine; startup classification treats a durable active record as UNRESOLVED | integration of accepted O5-N2/N4 |
| WAL 1.1.0 had no generation identities | Added `database_lineage_id`, `bootstrap_id`, `restore_lineage_id`, `baseline_generation`, `state_record_sequence` in §2.1/§2.11 | integration of accepted O5-N5 |

No wording conflict required broadening the scope, changing the accepted
wording, or choosing an HD-03/HD-04 detail. Historical candidate files and
historical review artifacts were not edited.

## 4. Still-OPEN boundaries carried forward

- **HD-03 OPEN:** lock set, acquisition order, ownership, lifecycle, timeout
  and legacy-CLI compatibility for the Exclusive Reseal Window and restore
  locks; the required continuous-exclusion safety property is fixed by O5-N3,
  but the lock design is not.
- **HD-04 OPEN:** evidence/report schema and state serialization.
- **HD-02-O1 OPEN:** Bootstrap storage and trust.
- **HD-02-O2 OPEN:** exact WAL/SHM quarantine and recovery mechanics.
- **HD-02-O3 OPEN:** platform durability capability and failure behavior.
- **HD-02-O4 OPEN:** state record format/serialization, ordering algorithm and
  other implementation mechanics.
- **HD-02-O6 OPEN:** retention period/capacity parameters.
- **Acceptance/A1-policy dependencies:** ADR-059 v0.5.0 and WAL 1.2.0 remain
  NOT ACCEPTED; A1.2 is NOT READY / NOT AUTHORIZED; no E-10, BK/LL or O5
  acceptance point was executed; no landing or Manifest change occurred.
