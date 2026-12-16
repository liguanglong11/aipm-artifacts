# HD-02 — M1..M6 Decision Table

> **RESEARCH CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

This table maps the technical research to the open HD-02 mechanism decisions.
The HD-02 **requirement itself is confirmed**; all rows below remain
**Human decisions**, not accepted choices.

“Blocks acceptance” means: under this review's completeness standard, a
complete ADR-059 design cannot be accepted until the decision is made (or
Human explicitly accepts the item as an OPEN constraint). “Blocks A1.2
admission” includes the Plan's ADR-059-acceptance precondition. No
authorization is granted.

| Item | Technically recommended direction | Alternatives / tradeoff | Actual Human decision required | Blocks ADR-059 acceptance? | Blocks A1.2 admission? |
| --- | --- | --- | --- | --- | --- |
| **HD-02-M1** Preservation scope | **Verified logical SQLite state** of the pre-restore original: all committed DB content as seen through WAL, schema/indexes/data/audit chain, plus identity and integrity evidence. A SQLite backup snapshot is the primary artifact. Record that it is not byte-identical. | A: byte-exact original main-DB inode and raw metadata (Candidate B; needs WAL drain and FS support). B: raw DB+WAL+SHM copy (not recommended; multi-file/ WAL safety). C: logical snapshot only (recommended). | Decide whether “original database” means **recoverable logical state** or also byte-exact original-file/forensic state; decide whether an optional exact-inode anchor is required. | **Yes — this defines what preserved means.** | **Yes** via the ADR-059 acceptance prerequisite. |
| **HD-02-M2** Durable creation and verification | **Candidate A:** create a fresh pre-restore original snapshot via SQLite Backup API; close/flush; verify with `integrity_check`, `foreign_key_check`, head, table set, row counts, per-table hashes, audit chain; flush file + parent directory; record SHA-256/identity. Fail before replacement if it cannot be proved durable. On macOS plan for F_FULLFSYNC. | Use VACUUM INTO (logical; removes deleted content; interrupted output may be corrupt). Raw copy (requires proven checkpoint; less safe). Candidate B exact-inode anchor (cheap; FS/ WAL caveats). | Choose the preservation artifact and verification/durability standard; decide whether fsync + directory fsync is enough or macOS F_FULLFSYNC is mandatory; decide fail-closed behavior. | **Yes.** | **Yes.** |
| **HD-02-M3** Crash / interruption state machine | Durable intent/state record written before each destructive step; states INTENT → PRESERVED → REPLACING → REPLACED_UNVALIDATED → VALIDATED → COMPLETED, with ABORTED/PRE and POST_REPLACE_FAILED/UNRESOLVED. On startup, read the record **before** opening normal DB; compare recorded hashes to actual old/new; unknown/missing/partial → **block**. No reliance on multi-file atomicity. | Block on any marker regardless of content (simple, less automatic); use rename-swap/exchange where available (platform-specific, still multi-file problem); automatic brute retry (rejected). | Choose the state names/guarantees and startup decision authority; confirm that any ambiguous state blocks service; decide what if any automatic resume of read-only validation is permitted. | **Yes — restart behavior is part of the design.** | **Yes.** |
| **HD-02-M4** Rollback and recovery authority | **No automatic destructive rollback** after a post-replacement failure without Human authorisation. Automatic actions limited to read-only classification/validation and blocking. Any rollback must first make a fresh safety copy of the failed current state; never overwrite the last preserved original. | Automatic rollback on post-check failure (faster, can erase evidence/oscillate); always forward-fix only (may be impossible without anchor); manual-only everywhere. | Decide exactly when automatic recovery is allowed versus Human approval; who authorises rollback/forward-fix; how to protect the last anchor and evidence. | **Yes.** | **Yes.** |
| **HD-02-M5** Retention / cleanup | Keep the last preserved original until explicit Human release and until at least a newer independently verified recovery point exists. No time-based auto-delete. Never delete the only recoverable original. Record retention/cleanup events; same-directory permissions 0600/policy from ADR-064 D13/D14/D15. | Fixed retention period (e.g. days); keep indefinitely; automatic cleanup after successful Gate. | Decide minimum retention period/conditions, who may delete, and evidence/access policy. **No automatic deletion is the safe partial decision; the exact period is not a design-acceptance blocker if that invariant is accepted.** | **No**, provided the no-auto-delete/last-copy invariant is accepted; the exact period must be decided before cleanup automation. | **No**—retention is a later implementation policy, unless it is embedded in an accepted ADR requirement (it is not in the Plan). |
| **HD-02-M6** WAL_BACKUP_SPEC companion update | Update `WAL_BACKUP_SPEC` §2 (and affected references) to add: pre-replacement validation before any destructive replace; pre-restore original preservation; durable restore state; blocked/ambiguous startup behavior; post-replacement failure boundary; no cleanup of last anchor. Update §4/E-10 test list with crash/transition cases. Preserve all unrelated semantics. | Amend only ADR-059 and leave WAL inconsistent (rejected); replace WAL §2 wholesale (more review burden); new standalone spec (larger change). | Approve a separate WAL spec candidate/change record and test additions. | **Yes — current WAL §2 is insufficient and inconsistent with HD-02.** | **Yes** (via ADR acceptance and normative consistency). |

## Decisions that remain independently OPEN

| Item | Status | Blocks ADR-059 acceptance? | Blocks A1.2 admission? | Interface |
| --- | --- | --- | --- | --- |
| **HD-03** restore lock set, acquisition order, hold points, release rules | **OPEN** | Yes (prior review standard) | Yes (via ADR acceptance precondition) | Both candidates assume HD-03 locks and no active connections; this research does not choose them. The state machine's startup check must run before opening for service. |
| **HD-04** backup/restore reporting and evidence schema | **OPEN** | Yes | Yes via ADR acceptance; its evidence is in-stage | State record/evidence fields mentioned above are conceptual. §6.1 handle-Gate fields are not a generic restore evidence schema. |
| **H-1..H-7 / handle capability** | OPEN / BLOCKED | No | **Yes** | Independent gate prerequisite. |
| **A1.2 authorization** | Not granted | No | **Yes** | Required separately. |
| ADR-059 acceptance | Not accepted | — | **Yes** | v0.3.1 is candidate only. |

## Cross-cutting, non-negotiable requirements already stated in v0.3.1

- Pre-replacement validation must precede any destructive replacement;
  failure leaves the original untouched.
- Post-replacement failure/interruption: stop, do not start service,
  preserve all available evidence, and the original DB must remain
  recoverable and must not be permanently lost.
- `os.replace(snapshot, db)` alone is not sufficient and cannot be claimed
  to implement the guarantee.
- The requirement is mandatory; no mechanism has been silently selected.

## Blocking summary

- **M1–M4 and M6 remain acceptance blockers** until Human makes the
  indicated decisions (or explicitly accepts them as OPEN constraints).
- **M5's exact retention period** need not block design acceptance if the
  no-auto-delete/last-copy invariant is accepted, but it blocks cleanup
  automation and any deletion.
- **HD-03 and HD-04 remain separate OPEN decisions** and are not solved by
  this report.
- **A1.2 remains NOT READY / NOT AUTHORIZED** independently of this
  research.
