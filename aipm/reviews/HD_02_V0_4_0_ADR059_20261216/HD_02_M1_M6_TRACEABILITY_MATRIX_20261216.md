# HD-02 M1–M6 — Clause-Level Traceability Matrix

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

Accepted-decision source: `HD_02_V0_4_0_ACCEPTED_DECISIONS_RECORD_20261216.md`
(Human accepted all six decisions on 2026-12-16).

Candidate clause sources:

- `ADR_M2_059_v0_4_0_REVIEW_CANDIDATE_20261216.md` — `M1.1`…`M6.4` in §8.1.
- `WAL_BACKUP_SPEC_1_1_0_REVIEW_CANDIDATE_20261216.md` — §§2.1–2.10
  (a reference like `2.4.3` means §2.4 item 3).
- `HD_02_V0_4_0_OPEN_ITEM_REGISTER_20261216.md` — unresolved dependencies.

## A. Every accepted decision bullet

The left column gives the accepted-decision ID assigned for traceability.
The text is the accepted wording (abbreviations preserved). Coverage is **exact
normative integration** in both candidate documents; open implementation
dependencies are listed separately and are not silently resolved.

| ID | Accepted decision (Human 2026-12-16) | ADR-059 v0.4.0 clause | WAL 1.1.0 clause | Coverage / dependency |
| --- | --- | --- | --- | --- |
| M1.1 | Require complete logical-state preservation. | M1.1 | §2.1; §2.3.1 | Exact |
| M1.2 | All committed transactions must be recoverable, including transactions still in WAL. | M1.2 | §2.1 | Exact |
| M1.3 | A validated SQLite logical-consistent snapshot is sufficient. | M1.3 | §2.1 | Exact |
| M1.4 | Byte-for-byte original database identity and deleted-page forensic recovery are not required. | M1.4 | §2.1 | Exact; not imposed as extra condition |
| M2.1 | Use SQLite Online Backup API. | M2.1 | §2.4.1 | Exact |
| M2.2 | Create a separate new preservation file; never overwrite an existing preservation copy. | M2.2 | §2.4.1; §1.2 | Exact |
| M2.3 | Validate using integrity_check, foreign_key_check, database head, table set, row counts, per-table hashes and audit chain. | M2.3 | §2.1; §2.4.2; §2.3.1 | Exact |
| M2.4 | Flush completed output and sync its parent directory. | M2.4 | §2.4.3 | Exact |
| M2.5 | Prefer macOS F_FULLFSYNC. Do not silently downgrade durability requirements if unavailable. | M2.5 | §2.4.3 | Exact; capability/failure detail HD-02-O3 OPEN |
| M2.6 | Only after the preservation copy is confirmed durable may the original database be checkpointed. | M2.6 | §2.4.5 | Exact ordering |
| M2.7 | After checkpoint, verify WAL/SHM and quarantine residual sidecars rather than blindly deleting them. | M2.7 | §2.5.4–2.5.5 | Exact; mechanics HD-02-O2 OPEN; HD-03 locks |
| M2.8 | Any preservation, checkpoint or sidecar validation failure blocks replacement. | M2.8 | §2.4.6; §2.5.1; §2.5.5; §2.6.4 | Exact |
| M2.9 | Never overwrite the original preservation copy. Before rollback, create and validate a new safety copy. | M2.9 | §2.4.7; §2.7.3–2.7.4 | Exact |
| M3.1 | Require a durable positive Bootstrap record before first restore-capable startup. | M3.1 | §2.2.1 | Exact; storage/trust HD-02-O1 OPEN |
| M3.2 | Persist state before every destructive operation. | M3.2 | §2.9 | Exact |
| M3.3 | Every phase must have explicit success, failure and interruption classification. | M3.3 | §2.9 | Exact |
| M3.4 | Missing, corrupt, partial, non-contiguous state or fingerprint mismatch means UNRESOLVED and blocks service startup. | M3.4 | §2.2.3; §2.9 | Exact; composite fingerprint definition §2.1; O5 baseline advancement OPEN |
| M3.5 | Only positively verified CLEAN_NEVER_RESTORED or CLEAN_AFTER_RESTORE permits normal startup. | M3.5 | §2.2.2; §2.9 | Exact |
| M3.6 | Failed/interrupted restore must not start the service or overwrite the original preservation copy. | M3.6 | §2.6.4; §2.2.3 | Exact |
| M3.7 | Cover process crash, power loss and reboot recovery. | M3.7 | §2.2.4; §2.9 | Exact |
| M3.8 | State storage medium and implementation mechanism remain OPEN. | M3.8 | §2.2.6; §2.10.5 | OPEN — HD-02-O1/O4 |
| M4.1 | No automatic rollback. | M4.1 | §2.6.5; §2.7.1 | Exact |
| M4.2 | Post-restore validation failure means stop service, preserve evidence and enter UNRESOLVED. | M4.2 | §2.6.4 | Exact |
| M4.3 | Rollback requires separate, explicit Human approval; restore authorization does not imply rollback authorization. | M4.3 | §2.7.2 | Exact |
| M4.4 | Before rollback, create and validate a new safety copy. | M4.4 | §2.7.3 | Exact |
| M4.5 | Never overwrite the original pre-restore preservation copy. | M4.5 | §2.7.4 | Exact |
| M4.6 | If rollback safety cannot be established, prohibit rollback and require Human handling. | M4.6 | §2.7.5 | Exact |
| M5.1 | Retain the original preservation copy at least until restore completion and Human confirmation. | M5.1 | §2.8.1 | Exact |
| M5.2 | Never automatically delete the sole original preservation copy. | M5.2 | §2.8.2 | Exact |
| M5.3 | No cleanup of related copies, sidecars or evidence while UNRESOLVED. | M5.3 | §2.8.3 | Exact |
| M5.4 | Each copy/evidence item needs independent identity, creation time, source fingerprint and linked restore record. | M5.4 | §2.8.4 | Exact; evidence schema HD-04 OPEN |
| M5.5 | Cleanup requires explicit Human authorization and prior verification that sufficient recoverable copies remain. | M5.5 | §2.8.5 | Exact |
| M5.6 | No fixed retention duration or capacity limit is established at this time. | M5.6 | §2.8.6 | Exact |
| M6.1 | Integrate M1–M5 into the WAL_BACKUP_SPEC successor. | M6.1 | §2; §4.2 | Exact |
| M6.2 | Align terminology and references with ADR-059, ISOLATION and the A1 Plan. | M6.2 | §2.10 | Exact; cross-document report |
| M6.3 | Keep undecided implementation details explicitly OPEN. | M6.3 | §2.2.6; §2.10.5; §4.2 | Exact; OPEN register |
| M6.4 | Do not invent normative decisions for unresolved matters. | M6.4 | §2.10.1; §2.10.5 | Exact; unresolved list not closed |

**Coverage count:** 37/37 accepted bullets mapped; 0 omitted.
**"Exact"** means the candidate states the accepted requirement without
softening. It does **not** mean the implementation is done or tested.

## B. Mandatory safety and consistency checks

| # | Check | ADR-059 v0.4.0 clause | WAL 1.1.0 clause | Result |
| --- | --- | --- | --- | --- |
| 1 | Preservation anchor durable before original DB checkpoint or destructive replacement | M2.6; M2.4 | §2.4.3–2.4.5 | **PASS (document alignment)** |
| 2 | WAL-resident committed transactions included in logical preservation snapshot | M1.2 | §2.1 | **PASS (document alignment)** |
| 3 | Old WAL cannot be associated with replacement DB | M2.7 | §2.5.4–2.5.5 | **PASS (document alignment)** |
| 4 | Sidecar handling has explicit crash/interruption states | M3.2; M3.3 | §2.5.4–2.5.5; §2.9 | **PASS (document alignment)** |
| 5 | Main-DB hash alone never sufficient when sidecars may exist | M3.4; §13 | §2.1 (composite fingerprint); §2.9 | **PASS (document alignment)** |
| 6 | No missing record interpreted as proof restore never started | M3.1; M3.4 | §2.2.1; §2.2.3 | **PASS (document alignment)** |
| 7 | Normal startup requires positive Bootstrap/terminal evidence and matching composite fingerprint | M3.1; M3.4; M3.5 | §2.2.1–2.2.3; §2.9 | **PASS (document alignment)** |
| 8 | No automatic rollback exists | M4.1 | §2.6.5; §2.7.1 | **PASS (document alignment)** |
| 9 | Rollback requires separate Human authorization and new validated safety copy | M4.3–M4.5 | §2.7.2–2.7.4 | **PASS (document alignment)** |
| 10 | Original preservation copy cannot be overwritten or automatically deleted | M2.2; M2.9; M5.2 | §2.4.1; §2.4.7; §2.8.2 | **PASS (document alignment)** |
| 11 | UNRESOLVED blocks startup and all cleanup | M3.4; M4.2; M5.3 | §2.2.3; §2.6.4; §2.8.3 | **PASS (document alignment)** |
| 12 | No conflict with accepted ISOLATION doctor-lock rules or A1 Plan boundaries | §13; §14 | §2.10 | **PASS (document alignment)** — see consistency report; HD-03/HD-04 stay OPEN |

These checks are documentation-to-document traceability assertions only.
They are **not** operational SQLite, BK-01..06, LL, or E-10 evidence.
