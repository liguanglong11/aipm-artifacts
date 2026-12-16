# HD-02 — Crash-Point and Failure-Mode Matrix

> **RESEARCH CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

**R2 correction:** adds positive bootstrap/no-record classification and
Candidate A WAL checkpoint/sidecar-retirement crash rows. It supersedes the
predecessor A-01 row and its “no record → ordinary startup path” wording.

Conceptual state-machine analysis for the two candidate designs. Exact test
node IDs and evidence schema are not assigned here (HD-04 remains OPEN).
All crash scenarios below are unexecuted.

## 1. Common startup classification

Startup runs before any normal SQLite open. Normal service may proceed only
when a durable control ledger has (a) a valid bootstrap record created before
any restore could start, (b) a valid contiguous current record whose state
is a clean terminal state, and (c) a matching composite main-DB + sidecar
fingerprint. Outcome classes:

- **CLEAN_NEVER_RESTORED** — positive bootstrap record is valid; no restore
  has started. After fingerprint match, normal Gate may be attempted.
- **CLEAN_AFTER_RESTORE** — terminal record says the last restore validated
  and the Gate passed; its fingerprint must match. Normal Gate may be attempted.
- **FAILED** — an explicit pre- or post-replacement failure is recorded.
  Service remains blocked; no automatic destructive action.
- **UNRESOLVED** — bootstrap, ledger or state record is missing, unreadable,
  corrupt, partial or non-contiguous; an invalid/unknown state; a fingerprint
  mismatch (including a hash match with unexpected `-wal`/`-shm`); or current
  state matches neither recorded original nor candidate. **Block; Human review.**
- **PRE-REPLACE** — state proves replacement did not happen. Service remains
  in the restore workflow; no replacement is assumed.

**No record never means normal by itself after restore capability exists.**
Never-started is acceptable only by a positive bootstrap record, not by
absence. If a record or bootstrap is missing and a prior restore may have
occurred, the result is UNRESOLVED. Service is never opened merely because
the file “looks like a database”.

The classification fingerprint is the exact canonical main-DB SHA-256 plus
actual sidecar state (`-wal` presence/size/hash; `-shm` presence/identity
metadata) as recorded for that state. **Main-DB hash alone is insufficient
while WAL may exist.** A checkpoint changes the main-file SHA-256; after it,
record the actual post-checkpoint fingerprint before advancing state. A crash
before that record is UNRESOLVED, not success.

## 2. Candidate A — verified SQLite backup anchor

| ID | Crash / failure point | Durable state just before or at crash | What may exist after restart | Classification / startup action |
| --- | --- | --- | --- | --- |
| A-00 | Bootstrap record missing/corrupt, or capability enabled with no proof | unknown; no valid bootstrap | Old DB may be any state | **UNRESOLVED** — cannot prove never-started; block; no automatic bootstrap. |
| A-01 | After valid bootstrap, before any restore intent | `CLEAN_NEVER_RESTORED` | Old DB + matching clean fingerprint | Normal startup Gate may proceed after fingerprint recheck. |
| A-02 | After INTENT, before/during restore-snapshot validation | `INTENT` | Old DB; no mutation by validation | **BLOCK**—pre-replace. Revalidate read-only in authorized flow. |
| A-03 | Restore-snapshot validation explicitly fails | `INTENT` → `ABORTED_PRE_REPLACE` | Old DB unchanged | No replace; block; Human/operator may decide next authorized step. |
| A-04 | During original-anchor creation, including disk full | `PRESERVING` | Old DB intact; partial temp may exist | **BLOCK**—anchor not proven; no replace; retain diagnostic temp. |
| A-05 | After anchor write/validation but before durable `ORIGINAL_PRESERVED` record | `PRESERVING` | Old DB; possible unrecorded anchor file | **UNRESOLVED**—do not rely on unrecorded anchor; old DB still intact. |
| A-06 | After `ORIGINAL_PRESERVED`, before `WAL_CHECKPOINTING` record | `ORIGINAL_PRESERVED` | Original + possibly WAL; verified anchor | **BLOCK**—pre-replace; continue only through authorized flow. |
| A-07 | During/after WAL checkpoint intent, before checkpoint result is durable | `WAL_CHECKPOINTING` | Main may be unchanged or checkpointed; WAL state may differ | **UNRESOLVED/BLOCK** — do not install; use verified anchor; revalidate only under state-aware procedure. |
| A-08 | Checkpoint reports failure/busy, or actual sidecars not provable | `WAL_CHECKPOINTING` → `WAL_RETIREMENT_BLOCKED` | Original; possibly WAL remaining | **BLOCK** — no replacement; anchor remains; Human decision. |
| A-09 | Checkpoint succeeds and connection closes, before new fingerprint/`WAL_CHECKPOINTED` record | `WAL_CHECKPOINTING` | Main SHA-256 changed by checkpoint; WAL may be deleted, empty, or retained | **UNRESOLVED**—do not assume old hash still applies. Block; use anchor and state-aware verification. |
| A-10 | After `WAL_CHECKPOINTED` record, before `SIDECAR_RETIRING` | `WAL_CHECKPOINTED` | Original checkpointed main; old sidecars may remain | **BLOCK** until sidecar path is retired. |
| A-11 | Crash during sidecar quarantine/removal | `SIDECAR_RETIRING` | Any mix: old `-wal`/`-shm` present, absent, partially moved, quarantined | **UNRESOLVED/BLOCK** — inspect by recorded state/fingerprint; never install; use anchor; never blindly delete. |
| A-12 | After sidecars retired, before durable `SIDECARS_RETIRED` record | `SIDECAR_RETIRING` | Old sidecar(s) may be gone/quarantined but transition not recorded | **UNRESOLVED** until actual state and record reconcile; block service. |
| A-13 | After `SIDECARS_RETIRED`, before/during `os.replace` | `REPLACING` | Canonical old main or new candidate; anchor/evidence exist | Composite fingerprint: old main (no old sidecars) → pre-replace; new main → unvalidated; unexpected sidecar/neither → **UNRESOLVED**. Block service. |
| A-14 | After replacement + directory flush, before post-replace validation | `REPLACING` or `REPLACED_UNVALIDATED` | New candidate; verified anchor | **BLOCK**; read-only revalidation; never start service from this state. |
| A-15 | During post-replacement validation | `REPLACED_UNVALIDATED` | New candidate; anchor | **BLOCK**; revalidate; pass → VALIDATED; fail → POST_REPLACE_FAILED. |
| A-16 | Validation passes, before durable VALIDATED record | `REPLACED_UNVALIDATED` | New candidate; anchor | **UNRESOLVED** — repeat read-only checks; do not assume success. |
| A-17 | Post-replacement check fails (including fsync error) | `REPLACED_UNVALIDATED` → `POST_REPLACE_FAILED` | Candidate may be bad; original anchor remains | **FAILED** — stop, no service, preserve evidence; Human decides rollback/forward. |
| A-18 | After VALIDATED, before normal Gate / CLEAN_AFTER_RESTORE | `VALIDATED` | New candidate; anchor | Re-run required Gate; block on mismatch; no destructive action. |
| A-19 | During Human-approved rollback after POST_REPLACE_FAILED | `ROLLBACK_PENDING` | Old anchor; failed candidate evidence | Must first preserve current failed state; crash → UNRESOLVED; never overwrite last anchor. |
| A-20 | During cleanup/retention of old anchor or terminal record | terminal plus cleanup record | Possibly extra/deleted copy | Do not delete the last anchor or last valid terminal record; crash leaves extra evidence; block until verified. |

### Additional failure-mode rows (Candidate A)

| Failure mode | Effect without design control | Required control |
| --- | --- | --- |
| Bootstrap/current record lost or corrupt after bootstrap | Cannot tell never-started from missing state | UNRESOLVED and block; positive bootstrap proof required; do not automatically recreate. |
| Main-DB hash alone matches, but unexpected sidecars exist | Old WAL could be associated with new DB | Composite fingerprint includes actual sidecar state; block on unexpected old `-wal`/`-shm`. |
| Checkpoint incomplete/busy | WAL may hold uncheckpointed committed frames | Do not replace; `WAL_RETIREMENT_BLOCKED`; anchor remains. |
| Last close did not delete WAL/SHM | Old sidecars would sit at canonical names | Inspect actual state; quarantine/reliably retire before install; no assumption. |
| Crash after checkpoint changes main hash but before new fingerprint record | Old hash no longer matches and new identity is unrecorded | UNRESOLVED; block; anchor is complete; no auto guess. |
| Disk full while creating anchor | Temp incomplete; original at DB path | No replace; explicit fail; retain diagnostic temp; never downgrade to file copy. |
| fsync/OS returns success but storage does not persist | Restart sees missing/partial anchor | Use documented platform sync (macOS F_FULLFSYNC where applicable); crash test; otherwise no absolute guarantee. |
| Anchor deleted/overwritten after success | Only remaining DB is candidate; original lost | Retain last anchor; restrict write/delete; no cleanup without explicit authority and verified newer copy. |
| Original DB corrupt so backup fails | Cannot create anchor | Do not replace; original stays; operator decides alternative recovery. |
| Concurrent external writer | Anchor snapshot may be stale/incorrect | HD-03/HD-02 interface; exclusive locks and no other connection; fail closed on identity change. |
| Old anchor path accidentally chosen as output of future operation | Could overwrite sole recovery copy | Separate immutable anchor names; guard; explicit no-overwrite; verify path identity using ADR-064 contract. |

## 3. Candidate B — quiescent exact-inode anchor

Candidate B shares the bootstrap/no-record and composite-fingerprint rules.
`WAL_DRAINED` includes proof that old sidecars are empty/absent (or quarantined)
before the inode anchor operation; a non-empty WAL is never acceptable.

| ID | Crash / failure point | State / evidence | Classification / action |
| --- | --- | --- | --- |
| B-00 | Bootstrap/current record missing/corrupt after capability enabled | unknown | **UNRESOLVED** — block; cannot prove never-started. |
| B-01 | After valid bootstrap before INTENT | `CLEAN_NEVER_RESTORED` | Normal Gate after fingerprint recheck. |
| B-02 | During WAL checkpoint/close or sidecar handling | old DB path; WAL maybe retained | **BLOCK**—do not anchor or replace until WAL drained and sidecars retired/proved absent. |
| B-03 | After WAL drained, before anchor operation | original path, no WAL | **BLOCK** pre-replace; can re-verify and proceed in authorised flow. |
| B-04 | During hard-link operation or rename-aside | original may be at anchor; DB path may be missing | **UNRESOLVED/BLOCK**; do not delete anchor; recover only from anchor with Human-approved protocol. |
| B-05 | After anchor completed, before replacement | both original anchor and DB (hard-link) or DB missing (rename-aside) | **BLOCK**; exact original is in anchor; verify and continue only through an authorised state. |
| B-06 | During replacement | DB may be old/new depending on name operation; anchor exists | Classify by composite fingerprint; unexpected sidecar / unknown → **UNRESOLVED**; block. |
| B-07 | After replacement, before post-validation | new candidate; anchor old | **BLOCK**; same as A-14 through A-19. |
| B-08 | Crash after `rename(original, anchor)` before `rename(snapshot, db)` | DB path absent; anchor original | **BLOCK**; original is recoverable; startup must never assume missing DB means fresh init. |
| B-09 | Hard-link anchor is opened as a normal SQLite DB after a crash | alternate link name may change journal lookup | **Prohibited** by design; opening the anchor directly is a failure; use a copy for validation. |
| B-10 | WAL remained non-empty, but only main DB was linked | committed transactions may be absent from anchor | Candidate B precondition failed; do not treat anchor as sufficient; block. |

### Additional failure-mode rows (Candidate B)

| Failure mode | Effect | Requirement |
| --- | --- | --- |
| Hard link unsupported / link limit / same-FS error | Cannot create anchor | Fail closed; fall back only if a separately approved fallback exists (e.g. Candidate A); do not rewrite DB. |
| Rename-aside crash gap | DB path temporarily absent | Startup state check blocks; anchor remains; no normal startup until recovery. |
| Hard-link alias alters permissions/access | Could risk original evidence | Restrict, do not auto chmod/chown (ADR-064 D13); record identity; test. |
| Filesystem rename/hard-link semantics differ by platform | Implementation may not be portable | Platform capability tests; do not generalise from Linux to macOS. |
| Multiple hard links cause wrong hot-journal lookup (S4) | SQLite recovery may not find journal by another path | Never open anchor as SQLite; use working copy; record restriction. |

## 4. Global failure-mode cross-reference

| Failure category | Candidate A | Candidate B |
| --- | --- | --- |
| Bootstrap/state record missing or corrupt | UNRESOLVED and block; absence is not proof | same common invariant |
| Unexpected/stale WAL or SHM | Block; composite fingerprint failed; never install | Block; WAL drain precondition failed |
| Unknown DB content | Fingerprint mismatch → block | same |
| Disk full | Anchor cannot complete → no replace | Anchor negligible but checkpoint needs space; fail |
| External writer | Lock/no-connection precondition, identity checks | Same; WAL drain adds risk |
| Storage lies about fsync | unavoidable residual; use F_FULLFSYNC/macOS, test | same |
| Deletion of last anchor | retain/permission/Human cleanup policy | same |
| Failed rollback | block and retain previous anchors; never auto-chain destructive retries | same |

**R2 supersession:** the predecessor A-01 “No restore record → ordinary
startup path; no state mutation occurred” does not apply after restore
capability is enabled. A valid positive `CLEAN_NEVER_RESTORED` bootstrap
record is required; absence is UNRESOLVED. All prior “state hash” references
are interpreted as the composite main+sidecar fingerprint defined above,
unless a state is explicitly post-sidecar-retirement and the record says
sidecars must be absent.

No row in this matrix is an executed test. They are required future
test cases.
