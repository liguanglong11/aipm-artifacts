# HD-02 — M1..M6 Decision Table

> **RESEARCH CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

**R2 focused correction:** M2 and M3 now include the WAL/SHM retirement
decision and the positive bootstrap / composite-fingerprint state invariant.
These are sub-decisions inside the same HD-02 top-level items, not a new
decision ID. All top-level choices remain Human decisions. See
`HD_02_R2_CORRECTION_SUMMARY_20261216.md`.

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
| **HD-02-M1** Preservation scope | **Verified logical SQLite state** of the pre-restore original: all committed DB content as seen through WAL, schema/indexes/data/audit chain, plus identity and integrity evidence. WAL is persistent state; `-shm` is transient, not a durable data copy. A SQLite backup snapshot is the primary artifact. Record that it is not byte-identical. | A: byte-exact original main-DB inode and raw metadata (Candidate B; needs WAL drain and FS support). B: raw DB+WAL+SHM copy (not recommended; multi-file/WAL safety). C: logical snapshot only (recommended). | Decide whether “original database” means **recoverable logical state** or also byte-exact original-file/forensic state; decide whether an optional exact-inode anchor is required. | **Yes — this defines what preserved means.** | **Yes** via the ADR-059 acceptance prerequisite. |
| **HD-02-M2** Durable creation and verification | **Candidate A:** create a fresh pre-restore original snapshot via SQLite Backup API; close/flush; verify with `integrity_check`, `foreign_key_check`, head, table set, row counts, per-table hashes, audit chain; flush file + parent directory; record SHA-256/identity. After the anchor is durable, **checkpoint the original, close, verify actual `-wal`/`-shm` state, and retire old sidecars from the canonical path before install** (see R2 alternatives below). Record the post-checkpoint main+sidecar fingerprint. Fail before replacement if durability, checkpoint or sidecar proof fails. On macOS plan for F_FULLFSYNC. | Use VACUUM INTO (logical; removes deleted content; interrupted output may be corrupt). Raw copy (requires proven checkpoint; less safe). Candidate B exact-inode anchor (cheap; FS/WAL caveats). Sidecar options: checkpoint→quarantine (recommended), checkpoint→safe removal only after proof, whole old-file-set quarantine without checkpoint. | Choose the preservation artifact and verification/durability standard; choose the WAL checkpoint/sidecar-retirement policy and whether to quarantine or remove; decide whether fsync + directory fsync is enough or macOS F_FULLFSYNC is mandatory; decide fail-closed behavior. | **Yes.** | **Yes.** |
| **HD-02-M3** Crash / interruption state machine | Positive durable bootstrap record must predate any restore; then `CLEAN_NEVER_RESTORED` → INTENT → validations/preservation → `WAL_CHECKPOINTING` → `WAL_CHECKPOINTED` → `SIDECAR_RETIRING` → `SIDECARS_RETIRED` → REPLACING → REPLACED_UNVALIDATED → VALIDATED → `CLEAN_AFTER_RESTORE`, with ABORTED/PRE, `WAL_RETIREMENT_BLOCKED`, POST_REPLACE_FAILED, UNRESOLVED. Write state before each action. On startup, read the ledger before opening normal DB; require valid bootstrap and current terminal clean record plus **composite main+sidecar fingerprint**. Missing/corrupt/partial record or missing bootstrap → **block**; absence never means normal. No reliance on multi-file atomicity. | Block on any marker regardless of content (simple, less automatic); use rename-swap/exchange where available (platform-specific, still multi-file problem); automatic brute retry (rejected). Bootstrap options: separate durable ledger (recommended), in-DB record (replacement complicates it), trusted external registry, manual-confirm fallback (safe but operationally costly). | Choose the bootstrap ledger/record design, state names/guarantees, state identity (main+sidecar fingerprint), and startup decision authority; confirm that any ambiguous or unproven state blocks service; decide whether any automatic read-only resume is permitted. | **Yes — restart behavior and bootstrap proof are part of the design.** | **Yes.** |
| **HD-02-M4** Rollback and recovery authority | **No automatic destructive rollback** after a post-replacement failure without Human authorisation. Automatic actions limited to read-only classification/validation and blocking. Any rollback must first make a fresh safety copy of the failed current state; never overwrite the last preserved original. | Automatic rollback on post-check failure (faster, can erase evidence/oscillate); always forward-fix only (may be impossible without anchor); manual-only everywhere. | Decide exactly when automatic recovery is allowed versus Human approval; who authorises rollback/forward-fix; how to protect the last anchor and evidence. | **Yes.** | **Yes.** |
| **HD-02-M5** Retention / cleanup | Keep the last preserved original until explicit Human release and until at least a newer independently verified recovery point exists. No time-based auto-delete. Never delete the only recoverable original. Never delete the last valid terminal/bootstrap record to manufacture a clean state; only old, non-last records may be retired. Record retention/cleanup events; same-directory permissions 0600/policy from ADR-064 D13/D14/D15. | Fixed retention period (e.g. days); keep indefinitely; automatic cleanup after successful Gate. | Decide minimum retention period/conditions, who may delete, and evidence/access policy. **No automatic deletion is the safe partial decision; the exact period is not a design-acceptance blocker if that invariant is accepted.** | **No**, provided the no-auto-delete/last-copy invariant is accepted; the exact period must be decided before cleanup automation. | **No**—retention is a later implementation policy, unless it is embedded in an accepted ADR requirement (it is not in the Plan). |
| **HD-02-M6** WAL_BACKUP_SPEC companion update | Update `WAL_BACKUP_SPEC` §2 (and affected references) to add: pre-replacement validation; original anchor; **complete original checkpoint, actual WAL/SHM verification and safe retirement before install**, durable bootstrap/state; blocked/ambiguous startup; composite fingerprint; post-replacement failure boundary; no cleanup of last anchor. Update §4/E-10 with checkpoint/sidecar crash cases. Preserve all unrelated semantics. | Amend only ADR-059 and leave WAL inconsistent (rejected); replace WAL §2 wholesale (more review burden); new standalone spec (larger change). | Approve a separate WAL spec candidate/change record and test additions. | **Yes — current WAL §2 is insufficient and inconsistent with HD-02.** | **Yes** (via ADR acceptance and normative consistency). |

## R2-specific choices still OPEN under M2/M3

These are explicit alternatives, not silently selected mechanisms.

| Sub-decision | Recommended direction | Viable alternatives / tradeoff | Actual Human decision | Blocking |
| --- | --- | --- | --- | --- |
| **WAL/SHM retirement inside M2/M3** | After anchor durable, complete `wal_checkpoint(TRUNCATE)` + close + verify actual sidecars; quarantine leftovers by rename (flush dir); only then install. | **Checkpoint→delete** only after complete-checkpoint + no-connection proof of no uncheckpointed frames (less evidence); **whole old-file-set quarantine without checkpoint** (leaves the original DB+WAL coherent as an evidence set, avoids rewriting main, but has three-way rename crash states and must prove the set is complete). Blind delete while WAL is non-empty is invalid. | Choose the checkpoint/retirement policy, specifically quarantine vs proof-backed deletion or whole-file-set quarantine; approve the resulting state names/crash handling. | Yes (inside M2/M3). |
| **State identity inside M2/M3** | Composite fingerprint of canonical main SHA-256 + actual `-wal` presence/size/hash + `-shm` presence/identity metadata (and expected absence after retirement), recorded at each state; logical fingerprint as validation evidence. | Main hash alone (unsafe while WAL exists); logical fingerprint only (cannot be computed before a safe open and may change sidecars); full raw file-set hash without open (defensible but depends on exact canonical set and may be costly). | Adopt the classification fingerprint and evidence format; HD-04 must later define the reporting schema without changing this invariant. | Yes (inside M2/M3). |
| **Bootstrap/never-started proof inside M3** | Durable restore-control ledger initialized before first restore; positive `CLEAN_NEVER_RESTORED` record and generation; normal startup requires it and latest terminal clean record. | In-DB state record (but restoring old snapshot can revert it; more ambiguity); trusted external registry/supervisor record; no bootstrap → block every startup until Human confirms; “absence means clean” is invalid. | Choose bootstrap mechanism and its protected lifecycle; decide how an existing DB is one-time initialized and how “feature never enabled” is proven. | Yes (inside M3). |
| **Terminal record lifecycle inside M3/M5** | Keep `CLEAN_AFTER_RESTORE` as positive terminal record; a new restore starts a new generation; only old non-last records may be retired. | Delete completed record after success (reintroduces absence ambiguity — rejected); compress old history while preserving a sealed current generation (needs design). | Choose retention/archival of completed records; never allow “delete last record means clean”. | M3 yes; exact retention period M5 as above. |

## Decisions that remain independently OPEN

| Item | Status | Blocks ADR-059 acceptance? | Blocks A1.2 admission? | Interface |
| --- | --- | --- | --- | --- |
| **HD-03** restore lock set, acquisition order, hold points, release rules | **OPEN** | Yes (prior review standard) | Yes (via ADR acceptance precondition) | Both candidates assume HD-03 locks and no other connection; this research does not choose them. **Interfaces:** exclusive ownership before anchor; permission to open the checkpoint/validation connection; lock held over checkpoint, sidecar quarantine/rename, replace, validate and recovery; safe startup ledger read before DB open; crash re-acquisition. All are HD-03 decisions, not assumed here. |
| **HD-04** backup/restore reporting and evidence schema | **OPEN** | Yes | Yes via ADR acceptance; its evidence is in-stage | State-record, sidecar, fingerprint and checkpoint-result fields are conceptual. §6.1 handle-Gate fields are not a generic restore evidence schema. |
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
