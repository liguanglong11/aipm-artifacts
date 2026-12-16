# HD-02-O5 R2 — Crash-Matrix Correction Summary

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

## 1. Finding and predecessor

Independent review accepted the R2 O5-N5 generation semantics, HD-03 Exclusive
Reseal Window safety property, WAL/SHM clarification and proposed ADR/WAL
clause direction. It raised one P2 finding: the Option B crash matrix did not
explicitly enumerate every required R2 crash scenario.

Predecessor: R2 branch `review-aipm-hd02-o5-r2-20261216`, local commit
`9c4e6f2c7c6a56623df180a4eff8317a9b167790`, artifact branch head
`25ab63bd638617b494d735e866621312aab36017`. All R2 decisions and documents
are preserved; this correction changes only the crash-matrix document and
adds this correction package's supporting records.

## 2. Correction made

`HD_02_O5_CRASH_POINT_MATRIX_20261216.md` now has **§2.1 — R2 explicit
Option B cases**. The cases formerly only in the separate §6 R2 table are
explicit rows **under Option B**, with these columns:

- Durable state before crash/event
- What can be known after restart
- Normal startup allowed?
- Clean reseal permitted?
- Human intervention required?

The former §6 table is now a mapping table to the §2.1 rows. No parallel
matrix remains to conflict with §2.1. All prior R2 cases are retained.

**R2-B03 is split** to preserve the required distinction:

- **R2-B03A** — another process attempts to open the DB and the exclusion
  successfully denies it **without effect**.
- **R2-B03B** — an actual database open, or any uncertainty about access or
  effect (not merely a proved-denied attempt).

**R2-B11** separately covers HD-03 capability unavailable or lost; it is not
treated as a denied attempt.

## 3. Mapping of the nine required R2 scenarios

| Required scenario | Explicit Option B row |
| --- | --- |
| Crash after all connections close but before HD-03 exclusion is established | **R2-B02** |
| Another process attempts to open the DB and is successfully denied by the exclusion | **R2-B03A** — plus separate **R2-B03B** for actual open or uncertainty |
| Crash after fingerprint calculation but before generation publication | **R2-B05** |
| Crash during state-record publication | **R2-B06** |
| Crash after publication but before durability verification | **R2-B07** |
| Crash after successful durable verification but before exclusion release | **R2-B08** |
| Successful restore followed by clean-baseline generation advancement | **R2-B09** |
| Duplicate or stale generation record | **R2-B10** |
| HD-03 capability unavailable or lost during resealing | **R2-B11** |

Previously existing R2 rows **R2-B01** (crash before all connections close),
**R2-B04** (crash during fingerprint calculation), **R2-B12** (crash after
exclusion before observation) and **R2-B13** (crash during exclusion
acquisition) are retained in §2.1.

## 4. Consistency check result

Checked the revised matrix against:
`HD_02_O5_R2_N5_GENERATION_SEMANTICS_20261216.md`,
`HD_02_O5_R2_HD03_EXCLUSIVITY_DEPENDENCY_20261216.md`,
`HD_02_O5_R2_WAL_SIDECAR_CONSISTENCY_20261216.md`, ADR-059 v0.4.0 proposed
M3.9, and WAL_BACKUP_SPEC 1.1.0 proposed §2.2, §2.9, §2.11 and §2.12.

- **N5:** R2-B09 uses generation *n* → *n+1* in the same database lineage,
  with the new fingerprint and restore lineage link; no reset. All other rows
  block clean publication where generation cannot validly advance.
- **HD-03:** R2-B02, R2-B03A/B, R2-B08, R2-B11, R2-B12 and R2-B13 preserve
  the continuous Exclusive Reseal Window; no lock protocol is invented.
- **WAL/SHM:** the rows do not assume last-close cleanup or checkpoint-call
  success; R2-B04/B05 preservation of actual state and failure blocking is
  unchanged. No wording conflict found.
- **ADR M3.9 / WAL §§2.2/2.9/2.11/2.12:** the state, startup-permission and
  generation wording is consistent. No substantive wording conflict was
  found, so no other clause or document was changed.

The predecessor R2 correction summary's reference to a "§6" R2 table is
historical; §6 now maps the same cases to §2.1. This is a locational edit only,
not a change in any R2 decision.

## 5. Boundary

No accepted requirement, R2 decision, option analysis, threshold, lock rule,
generation rule, WAL rule or clause text was changed. No other prior document
was modified. No official ADR/WAL/Manifest, code, SQLite database, BK/LL/E-10
test, A1.2 work, source main or artifact main was touched.
