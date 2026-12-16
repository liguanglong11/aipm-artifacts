# HD-02-O5 R2 Crash-Matrix Correction — Validation and Limitations

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

## 1. Verdict

**READY FOR INDEPENDENT REVIEW** at documentation level. This is the narrow
P2 correction to the R2 crash matrix, not a new decision or a broader rewrite.

## 2. What was actually checked

- Predecessor matrix at R2 commit
  `9c4e6f2c7c6a56623df180a4eff8317a9b167790`:
  SHA-256 `a7c9e6c23872aac8ba510c634cc81c870d576b635041d2b99054fb04ef59d17f`.
  New matrix hash is recorded in
  `HD_02_O5_R2_CRASH_MATRIX_20261216_EVIDENCE/hd02_o5_r2_crash_matrix_predecessor_hashes.tsv`.
- Only one existing R2 document changed: `HD_02_O5_CRASH_POINT_MATRIX_20261216.md`.
  All other R2 documents and evidence remain unchanged in this correction
  branch's commit.
- §2.1 is inside Option B and contains **14 explicit rows** (R2-B01, R2-B02,
  R2-B03A, R2-B03B, R2-B04–R2-B13). All nine required scenario texts are
  present in §2.1.
- The row schema has explicit columns: Durable state before crash/event;
  What can be known after restart; Normal startup allowed?; Clean reseal
  permitted?; Human intervention required?
- R2-B03A is the successfully denied, no-effect open attempt. R2-B03B is the
  separate actual-open or uncertainty row. R2-B11 is the unavailable/lost
  HD-03 capability row.
- R2-B08 permits normal startup only after re-verification and Gates and says
  no new reseal until a new clean session starts/stops. R2-B09 records
  generation *n* → *n+1* in the same database lineage.
- The prior separate §6 table is replaced by a mapping table; no parallel
  matrix or conflicting old R2-B03 row remains.
- Consistency checks against the R2 N5 semantics, HD-03 Exclusive Reseal
  Window, WAL/SHM clarification, proposed ADR M3.9 and WAL §§2.2, 2.9, 2.11,
  2.12 found no substantive wording conflict. No other clause was changed.
- Exact diff of the matrix: `HD_02_O5_R2_CRASH_MATRIX_CORRECTIONS.diff`.

Detailed check output:
`HD_02_O5_R2_CRASH_MATRIX_20261216_EVIDENCE/hd02_o5_r2_crash_matrix_document_checks.txt`.

## 3. Existing non-operational suite

Command:
`.venv/bin/python -m pytest -q -p no:cacheprovider --tb=short`

Result: **273 passed, 22 failed, 79 subtests passed in 38.14s**; exit 1.
The 22 failed node IDs equal the R2/predecessor baseline expected-red set
(cmp exit 0); 0 non-contract failures. Log, failure IDs and comparison are in
the R2 crash-matrix evidence directory.

This is baseline context only, not HD-02/SQLite evidence.

## 4. Not validated / limitations

- No SQLite database was opened or changed; no SQLite, backup, restore,
  checkpoint, sidecar, migration, BK-01..06, LL-01..08 or E-10 test was run.
- No code/implementation and no lock design was made. No accepted requirement
  or R2 decision changed.
- No empirical crash/power-loss assessment was performed; matrix rows remain
  conceptual and unexecuted.
- No official ADR/WAL/Manifest or source-main/artifact-main change occurred.
- Independent review is still required.
