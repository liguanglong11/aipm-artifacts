# HD-02 v0.5.0 — Accepted HD-02-O5 Policy Integration Change Record

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

## 1. New candidate versions

- `ADR_M2_059_v0_5_0_REVIEW_CANDIDATE_20261216.md` — successor of
  ADR-M2-059 v0.4.0-review-candidate.
- `WAL_BACKUP_SPEC_1_2_0_REVIEW_CANDIDATE_20261216.md` — successor of
  WAL_BACKUP_SPEC 1.1.0-review-candidate.

Both are **review candidates only**, not accepted, not landed and not
effective. The Human decision accepted HD-02-O5-N1..N6 (design policy);
it did not accept either candidate document.

## 2. ADR-059 v0.5.0 changes

- Version/header/metadata now identify the successor and add the 2026-12-16
  Human-accepted HD-02-O5-N1..N6 decision input. Companion candidate is
  WAL 1.2.0.
- New **§8.2 HD-02-O5 accepted decisions — Option B** adds clauses **O5-N1
  through O5-N6** (active state, clean-shutdown reseal, HD-03 precondition,
  fail-closed, `baseline_generation`, alternative-mechanism approval).
- The old §8.2 migration section is **§8.3**; its rule text is unchanged.
- **§8.1 M1–M6 clause lines are preserved** (no renumbering or deletion).
  Added cross-references to the O5 clauses from scope, consequences,
  security, implementation constraints, dependencies, sources and
  acceptance requirements.
- The prior `HD-02-O5 OPEN` line is replaced by `ACCEPTED 2026-12-16
  (no longer OPEN)` while retaining the HD-03 condition. HD-03's OPEN text
  now explicitly includes the Exclusive Reseal Window lock design and
  `timeout`/legacy-CLI questions.
- Version history adds v0.5.0; no old revision-history row is removed.
- No HD-03/HD-04/O1–O4/O6 answer is chosen. No official ADR, WAL, Manifest or
  other baseline is edited.

## 3. WAL_BACKUP_SPEC 1.2.0 changes

- Version/header/status/source trace identify the accepted O5 policy input
  and the v0.4.0 ADR companion successor; all E-10/HD-02/O5 points remain
  **unexecuted**.
- §2.1 adds `database_lineage_id`, `bootstrap_id`, `restore_lineage_id`,
  `baseline_generation` and `state_record_sequence`.
- §2.2 startup gate adds generation/sequence validity and replaces the old
  O5 OPEN item with accepted points 7–11 (`NORMAL_SESSION_ACTIVE`,
  HD-03-window clean shutdown, fail-closed, non-recovery).
- §2.9 adds `NORMAL_SESSION_ACTIVE` to the state vocabulary and the
  clean-session transition notes. It is never a normal-startup state; a
  durable active record at startup is UNRESOLVED.
- §2.10 states the HD-03 Exclusive Reseal Window dependency; all lock-design
  details and HD-04 remain OPEN.
- Adds **§2.11** baseline identity/restore lineage/generation and **§2.12**
  clean-shutdown reseal, HD-03 Exclusive Reseal Window and WAL/SHM state.
- §4.2 retains E1–E15 and adds candidate **HD-02-E16–E30** (all unexecuted).
- §5 status and §6 source trace are updated. No E-10, BK/LL or O5 point is
  reported as executed/passed.

## 4. Supporting successor documents

- `HD_02_O5_ACCEPTED_DECISIONS_RECORD_20261216.md` — Human acceptance and
  boundary transcription.
- `HD_02_O5_N1_N6_TRACEABILITY_MATRIX_20261216.md` — accepted decision →
  clause trace.
- `HD_02_V0_5_0_STATE_MACHINE_20261216.md` — state model adding the active
  clean-session shape and generation gate.
- `HD_02_V0_5_0_CRASH_POINT_FAILURE_MODE_MATRIX_20261216.md` — adds
  generation/active startup classification and incorporates the reviewed
  O5 §2.1 rows by reference.
- `HD_02_V0_5_0_OPEN_ITEM_REGISTER_20261216.md` — O5 closed; HD-03 (including
  Exclusive Reseal Window), HD-04, O1/O2/O3/O4/O6 and governance items remain OPEN.
- `HD_02_V0_5_0_NORMATIVE_CROSS_REFERENCE_AND_CONSISTENCY_20261216.md` —
  cross-document checks and conflict-resolution log.
- `HD_02_V0_5_0_VALIDATION_AND_LIMITATIONS_20261216.md` — what was checked and
  what was not.
- `HD_02_V0_5_0_SOURCE_MANIFEST_20261216.md` — inputs and evidence anchors.
- `HD_02_V0_5_0_REVIEW_PACKAGE_README_20261216.md` — package index.

## 5. What did not change

- No accepted HD-02-M1..M6 clause wording or clause ID changed.
- No alternative mechanism is authorized; any non-Option-B proposal needs
  new Human approval.
- No new lock protocol, state-record format, evidence schema, storage medium
  or implementation is chosen.
- No official ADR/WAL/Manifest/ISOLATION/A1 Plan was modified.
- No source code, SQLite operation, migration/schema change, BK/LL/E-10 test
  or A1.2 work occurred.

## 6. Version placement note

The O5 research proposed adding the policy as ADR M3.9 and referred to a
future WAL 1.1.1. The accepted policy is instead integrated in the new ADR
§8.2 O5-N1..N6 block and WAL 1.2.0. This is a transparent placement/version
choice only: every accepted decision is preserved and traced in
`HD_02_O5_N1_N6_TRACEABILITY_MATRIX_20261216.md`; it changes no policy meaning.
