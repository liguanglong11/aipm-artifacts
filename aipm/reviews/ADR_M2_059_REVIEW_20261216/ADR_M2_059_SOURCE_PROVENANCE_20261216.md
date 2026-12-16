# ADR-M2-059 — Source and Provenance Verification

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

## 1. Exact object under review

| Field | Value |
| --- | --- |
| ADR | **ADR-M2-059 — WAL 快照/恢复与 E-10** |
| File | `docs/adr/ADR-M2-059.md` |
| Version | **0.2.1** |
| SHA-256 (freshly recomputed) | `d521ca0c3dfb0f0763a2bc794aa84ac371d1cf7b268e3bfbe775518f0c816268` |
| Decision status in source | **Candidate / NOT ACCEPTED** |
| Historical original | **MISSING**; this is a **Reconstructed Draft**, not the original ADR text |
| Human status | **DEFERRED / NOT ACCEPTED** by the 2026-12-15 decision record |
| Source snapshot | commit `0cea80f8e29c5bcd520d5edbf02b7902b5df9e6a` |

The task-supplied hash was independently recomputed from the file and matched
byte-for-byte. The file's own header says `Reconstructed Draft`,
`Historical Original: MISSING`, `Decision Status: Candidate`,
`Acceptance: NOT ACCEPTED`.

## 2. Governing decision / deferral sources

- `docs/A1_G3_REMAINING_ADR_DEFERRED_HUMAN_DECISION_RECORD_20261215.md`
  (SHA-256 `e5c3c71685cd02fae47d27d405f8fa0300ee6e999b13544449265767d886c3f5`),
  ADR-M2-059 entry at lines 83–93.
  It says:
  - **Stage:** A1.2 准入前; deferring this ADR blocks A1.2 and later.
  - **Re-review condition:** before A1.2 admission, confirm the backup and
    restore acceptance conditions, with no earlier claim that they are
    verified.
  - **Dependencies:** ADR-M2-057, 065, 064; A1.2 BK-01..06 fixture
    requirements and A1.3 `A1.3-PROD-BACKUP` remain distinct.
  - **Unresolved risks:** BK-01..06 and E-10 unexecuted; A1.3-PROD-BACKUP
    absent; recovery/reporting details OPEN; cannot claim backup/restore
    verified.
- `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` v0.4.5
  (SHA-256 `319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500`),
  line 918: A1.2 precondition includes `ADR 059/065 接受`; lines 913–925:
  A1.2 scope/tests/status.
- The 2026-12-16 accepted context: A1.1 is Human accepted; ADR-M2-065 v0.3.0
  design content and `ISO-1.0.2-DOCTOR-LOCK-ERRATA-01` are accepted design
  decisions; the A1.2 pre-admission normative alignment candidate passed
  ChatGPT independent review but is not landed.

No separate file recording the 2026-12-16 design acceptance decisions was
found in the inspected repository. The direct Human statements in the review
request are used; they do not create a baseline change.

## 3. Provenance references and a detected citation defect

The v0.2.1 source footer/header cites:

- `WAL_BACKUP_SPEC` 1.0.0 — file SHA-256
  `0dbf67a1a63d94b2f47ef769e33666316bd4060b6e7667e2191a1020137fc38d`;
- `ISOLATION_AND_LOCK_SPEC` 1.0.2 — SHA-256
  `8fa2f36d1426ce2032a377a1ea124eb317eff61a772c0c59aa35bd548f9850da`;
- **A1 v0.4.3 §6.2/§7.1** at source lines 15, 74 and 91.

The current governing A1 Plan is **v0.4.5**, SHA-256
`319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500`.
The v0.4.3 references are stale. v0.4.5 still contains the relevant
§6.2/§7.1 text and is the version to cite. This is a documentation/provenance
defect, not evidence of a substantive conflict; the minimal revision candidate
updates the three non-historical instances to v0.4.5. The historical v0.2.1
entry in the revision-history table is intentionally retained.

## 4. What accepted A1.1 does and does not provide

The accepted A1.1 candidate is
`60b8af773db9bb219df82494e69d45b68912a092` with accepted review-record head
`a88c582f5b48f7e21623cc2923d13bc30811a4aa`.

- A1.1 supplies the accepted Resolver/path/lock identity and transaction
  baseline, with tests as recorded in its accepted evidence.
- `aipm_engine/db/migration_recovery.py` contains only local verification
  helpers. Its own docstring says they are **NOT the A1.2/A1.3 backup
  protocol** and must not be counted as production WAL backup evidence.
- It supplies no BK-01..06 execution evidence, no A1.3-PROD-BACKUP, no E-10
  result, and no operational restore protocol proof.

**A1.1 foundation is not proof that ADR-059 backup/restore is correct.**

## 5. Baseline and candidate status

No official ADR-059 file, Plan, Manifest, or baseline was modified. The
reviewed candidate is a separate file
`docs/reviews/ADR_M2_059_v0_3_0_REVIEW_CANDIDATE_20261216.md` with
**REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE** status.
The official source remains v0.2.1, Candidate / NOT ACCEPTED / DEFERRED.
