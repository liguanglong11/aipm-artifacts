# A1.2 Normative Alignment — Impact Analysis and Open Issues

> **REVIEW CANDIDATE — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

## 1. Effect by candidate document

| Candidate | Normative change | Explicitly unchanged |
| --- | --- | --- |
| ISOLATION 1.0.3-review-candidate | §2 line 43 old doctor bullet → accepted errata classification. Candidate metadata added: version, date, change basis. | All other ISOLATION 1.0.2 clauses, including lock paths, legacy→db order, ISO/OP sequence, handoff, failure branches, Resolver and OPEN list. |
| STARTUP_GATE_SPEC 1.0.1-review-candidate | §5 old `doctor --read-only`: no lock → `doctor --env` / `doctor --db` classification, required pre-SQLite application-layer DB lock, read-only non-exemption and non-authoritative lockless output. | G0–G9, check definitions, hot-journal rules, version matrix, startup timing/failure behavior, state section. |
| A1 Plan v0.4.5 alignment candidate | P-01 §4.3 line 320 doctor behavior; P-02 §6.1 line 462 current ISOLATION reference to proposed 1.0.3. | Stage order, A1.2 admission requirements, scope, dependencies, Gate conditions, authorization, STOP/rollback, test IDs/counts, Appendix A non-binding status, accepted A1.1 baseline. |
| Manifest 1.2.8-review-candidate | #10 and #12 version/SHA rows; candidate §7 record. | 18-member set and the other 16 hashes; baseline ID and unrelated acceptance history. |
| Formal change record candidate | Records the proposed three-file aligned change set and boundaries. | No acceptance, landing, Gate result or baseline change is effected by the record candidate itself. |

## 2. Command, doctor-mode and compatibility impact

- Accepted A1.1 has no `doctor` command; its CLI surface is `init`, `migrate`,
  `serve`. No existing executable doctor behavior changes in this task.
- For future doctor implementation: `doctor --env` is pure environment/config
  inspection, **does not access DB and gets no DB lock**. `doctor --db` (any
  actual DB read, including a read-only inspection) **must acquire the
  required AIPM application-layer DB lock before SQLite is opened**. A
  lockless doctor must not access DB; its output is non-authoritative and
  cannot be Gate/backup/Migration/recovery evidence.
- The existing planning name `doctor --read-only` is explicitly treated as a
  DB-reading mode in the STARTUP candidate: after adoption it is subject to
  the same lock. `mode=ro`, single snapshot, `incomplete_migration`, no
  repair and no service rules are retained.
- No new lock type, path, retry rule, timeout, process whitelist, or Gate is
  introduced. The old CLI still ignores advisory locks; old-CLI residual and
  non-atomic handoff remain unchanged.
- No current code, database, or migration is run or changed. The candidate
  does not make any doctor mode executable.

## 3. Lock set and acquisition order — what is not established

The accepted sources establish an **application-layer DB lock before opening
SQLite** and a read-only non-exemption. The general ISOLATION §2 order
`legacy → db` (second failure releases first) remains unchanged.

**OPEN, not guessed:**

1. Whether a DB-reading doctor's exact required lock set is only `db_lock` or
   both `legacy_lock` and `db_lock`. The accepted doctor wording requires the
   applicable DB application-layer lock, but does not expressly assign the
   `db_lock` user list a doctor row or resolve both-lock applicability.
2. The precise lock wait/timeout/retry behavior and error surface for a
   doctor operation. No new rule is supplied here.
3. Whether `doctor --read-only` is a supported public CLI name in a future
   implementation, and how it maps to `doctor --db`. The planning text uses
   that name, but accepted A1.1 has no doctor command.
4. Whether a successor-version/Manifest landing may be done together with
   A1.2 implementation authorization, or must precede it. This candidate
   requires its own future authorized landing; it does not decide ordering
   beyond “not effective until landing.”

## 4. Governance open issues and required future Human decisions

- **Landing decision:** independent review and an explicit Human landing
  authorization are required before any official ISOLATION/STARTUP/Plan/
  Manifest change. This packet does not grant that.
- **Acceptance record:** the 2026-12-16 decisions are supplied as a direct
  Human statement; no separate new repository acceptance-record file was
  found. A future formal record should capture exact content, hashes, scope
  and landing boundary.
- **A1.2 prerequisites still separate:** ADR-059 acceptance and evidence,
  H-1..H-7, handle capability, old-CLI residual, non-atomic handoff,
  BK-01..BK-06, LL-01..LL-08, §6.1 fields, E-10 and A1.3-PROD-BACKUP remain
  as stated in the updated admission assessment. Accepting ADR-065 v0.3.0 or
  the errata does not resolve them.
- **A1.2 authorization:** not granted. No A1.2 implementation, lock
  implementation, database operation, or migration may start from this
  packet.
- **Startup and Plan candidates:** their wording needs independent review and
  acceptance. The Plan alignment is an erratum overlay, not a full reissued
  0.4.6 plan file; a complete successor would need to be generated and
  hash-verified during an authorized landing.
- **A1.2 acceptance evidence remains future work:** the missing tests/evidence
  is not an admission prerequisite already earned; it is to be produced only
  after authorization, and its absence must not be presented as a failed run.

## 5. Impact conclusion

The accepted design decisions and these candidates remove the identified
doctor-lock text contradiction at design/candidate level. They are not
accepted baseline changes, not a Gate result, and not an A1.2 authorization.
The proper recommendation remains **NOT READY** for A1.2.
