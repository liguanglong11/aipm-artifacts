# HD-02 — Crash-Point and Failure-Mode Matrix

> **RESEARCH CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

Conceptual state-machine analysis for the two candidate designs. Exact test
node IDs and evidence schema are not assigned here (HD-04 remains OPEN).
All crash scenarios below are unexecuted.

## 1. Common startup classification

The state record and recorded hashes must be readable **before** normal
startup opens the DB. Outcome classes:

- **COMPLETED** — terminal successful state recorded, post-replacement
  checks passed, and current DB matches the recorded validated hash.
  Normal startup Gate may be attempted.
- **FAILED** — an explicit pre- or post-replacement failure is recorded.
  Service remains blocked; no automatic destructive action.
- **UNRESOLVED** — state is partial, missing, corrupt, not a known state,
  or current file matches neither recorded original nor candidate hash.
  Service blocked; Human review.
- **PRE-REPLACE** — state proves replacement did not happen and original
  is still at the DB path. Service remains in the restore workflow; no
  replacement is assumed.

Service is never opened merely because the file “looks like a database”.

## 2. Candidate A — verified SQLite backup anchor

| ID | Crash / failure point | Durable state just before or at crash | What may exist after restart | Classification / startup action |
| --- | --- | --- | --- | --- |
| A-01 | Before any durable intent record | none | Old DB unchanged | No restore record → ordinary startup path; no state mutation occurred. |
| A-02 | During/after INTENT before restore-snapshot validation | `INTENT` | Old DB; no proven anchor | **BLOCK**—pre-replace. Revalidate read-only; never replace. |
| A-03 | During restore-snapshot pre-validation (read-only failure or crash) | `INTENT` | Old DB; no changes | **ABORTED_PRE_REPLACE** on explicit failure; after crash `UNRESOLVED` until rechecked. |
| A-04 | During creation of original backup (including disk full) | `PRESERVING` | Old DB is intact; partial temp may exist | **BLOCK**—original still at DB path; discard/ignore unverified temp; no replace. |
| A-05 | After backup file flush/validation but before durable `ORIGINAL_PRESERVED` record | `PRESERVING` | Old DB; possible unrecorded anchor file | **UNRESOLVED**—do not rely on unrecorded anchor; old DB still intact. |
| A-06 | After `ORIGINAL_PRESERVED` record, before durable `REPLACING` record | `ORIGINAL_PRESERVED` | Old DB; verified anchor | **BLOCK**—pre-replace; resume/abort through authorised restore flow. |
| A-07 | After `REPLACING` record but before/during `os.replace` | `REPLACING` | DB may match old original hash or new candidate hash; anchor exists | Hash-match old → pre-replace; hash-match new → post-replace unvalidated; neither → **UNRESOLVED**; block service. |
| A-08 | After successful `os.replace` + directory flush, before post-replace validation | `REPLACING` or `REPLACED_UNVALIDATED` | New candidate; verified anchor | **BLOCK**; read-only revalidation; never start service from this state. |
| A-09 | During post-replacement validation | `REPLACED_UNVALIDATED` | New candidate; anchor | **BLOCK**; revalidate; if result is pass, record VALIDATED; failure → POST_REPLACE_FAILED. |
| A-10 | After validation pass but before durable VALIDATED record | `REPLACED_UNVALIDATED` | New candidate; anchor | **UNRESOLVED**—repeat read-only checks; do not assume success. |
| A-11 | Post-replacement check fails (including fsync error) | `REPLACED_UNVALIDATED` → `POST_REPLACE_FAILED` | Candidate may be bad; original anchor remains | **FAILED**—stop, no service, preserve evidence; Human decides rollback/forward. |
| A-12 | After VALIDATED but before normal Gate/COMPLETED | `VALIDATED` | New candidate; anchor | Re-run required Gate; block on mismatch; no destructive action. |
| A-13 | During Human-approved rollback after POST_REPLACE_FAILED | `ROLLBACK_PENDING` | Old anchor; candidate evidence | Must first preserve current failed state; crash → `UNRESOLVED`; never overwrite last anchor. |
| A-14 | During cleanup/retention of old anchor | terminal plus cleanup record | Possibly extra/deleted copy | Do not delete the last anchor; crash leaves extra evidence; block until verified. |

### Additional failure-mode rows (Candidate A)

| Failure mode | Effect without design control | Required control |
| --- | --- | --- |
| Disk full while creating anchor | Temp incomplete; original still at DB path | No replace; explicit fail; retain diagnostic temp; never downgrade to file copy. |
| fsync/OS returns success but storage does not persist | Restart sees missing/partial anchor | Use documented platform sync (macOS F_FULLFSYNC where applicable); crash test; otherwise no absolute guarantee. |
| Anchor deleted/overwritten after success | Only remaining DB is candidate; original lost | Retain last anchor; restrict write/delete; no cleanup without explicit authority and verified newer copy. |
| State record corrupt / missing | Unknown restore phase | Treat as UNRESOLVED; block; use read-only file hashes and external evidence only to investigate. |
| Original DB corrupt so backup fails | Cannot create anchor | Do not replace; original stays; operator decides alternative recovery. |
| Concurrent external writer | Anchor snapshot may be stale/incorrect | HD-03/HD-02 interface; exclusive locks and no active connections; fail closed on identity change. |
| Old anchor path accidentally chosen as output of future operation | Could overwrite sole recovery copy | Separate immutable anchor names; guard; explicit no-overwrite; verify path identity using ADR-064 contract. |

## 3. Candidate B — quiescent exact-inode anchor

Candidate B has the same state categories, with an additional WAL-drain
gate and two rename/link variants.

| ID | Crash / failure point | State / evidence | Classification / action |
| --- | --- | --- | --- |
| B-01 | Before INTENT | no mutation | ordinary path. |
| B-02 | During WAL checkpoint / close | old DB path; WAL maybe retained | **BLOCK**—do not anchor or replace until WAL drained and proved empty. |
| B-03 | After WAL drained, before anchor operation | original path, no WAL | **BLOCK** pre-replace; can re-verify and proceed in authorised flow. |
| B-04 | During hard-link operation or rename-aside | original may be at anchor; DB path may be missing | **UNRESOLVED/BLOCK**; do not delete anchor; recover only from anchor with Human-approved protocol. |
| B-05 | After anchor completed, before replacement | both original anchor and DB (hard-link) or DB missing (rename-aside) | **BLOCK**; exact original is in anchor; verify and continue only through an authorised state. |
| B-06 | During replacement | DB may be old/new depending on name operation; anchor exists | Classify by hashes; unknown → **UNRESOLVED**; block. |
| B-07 | After replacement, before post-validation | new candidate; anchor old | **BLOCK**; same as A-08 through A-13. |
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
| Missing/corrupt state file | Treat UNRESOLVED and block | Same |
| Unknown DB content | Hash-mismatch → block | Same |
| Disk full | Anchor cannot complete → no replace | Anchor negligible but checkpoint needs space; fail |
| External writer | Lock/no-connection precondition, identity checks | Same; WAL drain adds risk |
| Storage lies about fsync | unavoidable residual; use F_FULLFSYNC/macOS, test | same |
| Deletion of last anchor | retain/permission/Human cleanup policy | same |
| Failed rollback | block and retain previous anchors; never auto-chain destructive retries | same |

No row in this matrix is an executed test. They are required future
test cases.
