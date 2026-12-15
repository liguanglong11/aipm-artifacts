# Doctor-Lock Errata Candidate — Impact Analysis

Date: 2026-12-16 (Asia/Shanghai)

Candidate: `ISO-1.0.2-DOCTOR-LOCK-ERRATA-01` — review candidate only.
Base: ISOLATION_AND_LOCK_SPEC 1.0.2
(`8fa2f36d1426ce2032a377a1ea124eb317eff61a772c0c59aa35bd548f9850da`).

## 1. Current implemented command surface

The accepted A1.1 CLI has only `aipm init`, `aipm migrate`, and `aipm serve`
(`backend/aipm_backend/cli.py`). There is **no `doctor` command and no
`doctor --env` / `doctor --db` flags in the accepted code**. The errata
therefore changes no current executable behavior; it controls future
implementation and the specification interpretation.

The old M1.1 `InstanceLock` remains a legacy `home/aipm.lock`; A1.1's Resolver
derives the separate `<db>.lock` path but implements neither dual-lock
acquisition nor doctor. No code in this task changes that.

## 2. Doctor modes after the proposed errata

| Mode | Does it read the DB? | Required behavior after errata | Compatibility consequence |
| --- | --- | --- | --- |
| `doctor --env` (pure environment/config check) | No | No database lock; must not open/read the DB. | Compatible with existing no-lock environment diagnostics. |
| `doctor --db` (any actual DB read) | Yes | Must acquire the required application-layer lock before opening the SQLite connection; read-only is not exempt. Lock failure → no DB connection, fail closed. | Changes the old blanket claim. A DB-reading check may be blocked or fail while a lock is held; this is intended. |
| `doctor --read-only` as used in existing planning text | Yes — it is described as `mode=ro` single snapshot | After this errata's principle, it is a DB-reading doctor and must take the required application-layer lock. | **Conflict remains** in `docs/STARTUP_GATE_SPEC.md` line 66 (“不取锁”) and A1 Plan v0.4.5 line 320 (“doctor 只读、不取锁…”); these need a separate decision/errata. |
| Any unclassified doctor subcommand | Unknown | Must be classified as environment-only or DB-reading before use; if it may read DB, fail closed without the lock. | No new CLI syntax is authorised by this errata. |

The `--env` / `--db` names come from the ADR-065 v0.3.0 review candidate,
not from accepted current code. They are descriptive classification labels
for this review; their CLI spelling is not implemented or settled here.

## 3. Lock acquisition and scope

- The obligation is to acquire the required **AIPM database application-layer
  lock before opening SQLite**, not to rely on SQLite's file lock and not to
  treat `mode=ro`/read-only as an exemption. This mirrors ADR-064 D16 lines
  244–255.
- The errata adds no new lock type, lock path, timeout, retry rule, or
  process whitelist. Existing §2 fixed order legacy→db, hold/release rules,
  handoff and failure handling remain unchanged. §2's order is not redefined
  by this clause.
- It does not state whether every DB-reading doctor needs both locks; D16's
  "DB application-layer lock" and the existing §2 order must be applied by
  the eventual implementation. That detail is not invented here and remains
  for authoritative interpretation.
- An acquisition failure must not fall through to an unlocked read. The
  existing “fail closed” principles apply; no silent fallback is allowed.
- `doctor --env` must be truly environment-only: no SQLite connection and no
  DB read. It is not an exemption for a DB-backed doctor.

## 4. Other commands and compatibility

- `aipm init`, `aipm migrate`, `aipm serve`, migration, backup, restore and
  maintenance operations are unaffected by this one-clause errata. Their
  existing ADR-065/§6 rules, including the legacy→db ordering, remain.
- The old CLI still does not take the lock; the errata does not change that
  residual.
- There is no current doctor command to break, so no command compatibility
  test can be claimed. Future doctor implementation must add both
  environment-only and DB-reading behaviors without a no-lock DB path.
- The proposed change is a narrowing/safety-preserving clarification, not a
  new Gate requirement and not a new execution authorization.

## 5. Compatibility gaps that remain (not silently fixed)

The conflicting blanket “doctor 不取锁” text still appears in governing
documents other than ISOLATION:

- `docs/STARTUP_GATE_SPEC.md` 1.0.0, line 66:
  `doctor --read-only：不取锁、mode=ro、单快照...`;
- `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` v0.4.5, line 320:
  `doctor 只读、不取锁、不修复、不服务。`;
- `docs/adr/ADR-M2-065.md` v0.2.1 line 32 (the companion ADR revision
  candidate addresses this separately; v0.2.1 stays unchanged).

The first two are accepted-plan/startup-spec texts and need their own
authorised errata or an explicit interpretation. This ISOLATION-only errata
does not amend them. Older review/prep documents may quote the old wording
as history and are not independent normative authority.

## 6. Effect on A1.2

This errata candidate does not admit or authorize A1.2. It removes one
specific conflict at the text-candidate level only if Human accepts it and
the applicable successor-version/freeze updates are made. ADR-065 v0.3.0
acceptance, ADR-059, H-1..H-7, BK-01..06 evidence, and A1.2 authorization
remain separate requirements.
