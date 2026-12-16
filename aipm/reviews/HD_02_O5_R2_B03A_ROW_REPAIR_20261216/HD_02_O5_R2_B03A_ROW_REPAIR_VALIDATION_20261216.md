# HD-02-O5 R2-B03A Row Repair — Validation and Limitations

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

## 1. Verdict

**READY FOR INDEPENDENT REVIEW** at documentation level. This is the requested
single-row Markdown formatting repair. No technical decision was changed.

## 2. Mechanical table validation

Parsed §2.1 using the header row and separator row; all data rows were checked
as pipe-delimited rows (no escaped pipes in the cells).

- Header has seven columns.
- Exactly **14 data rows**: R2-B01–R2-B13 with R2-B03 split into R2-B03A/B.
- **All 14 data rows have exactly 7 columns.**
- IDs are exactly the expected R2-B01–R2-B13 set with B03A/B03B substituted for B03.
- **R2-B03A appears exactly once as a row in §2.1** and has all five
  determination fields in that row.
- **R2-B03B is byte-for-byte unchanged** from the predecessor.
- All other §2.1 rows are byte-for-byte unchanged.
- The matrix diff has exactly one removed line and one added line: the
  R2-B03A row replacement. No other matrix content changed.
- R2-B03A is now a 513-character single source line with exactly 8 pipe
  characters / 7 columns.

Evidence files:
`HD_02_O5_R2_B03A_ROW_REPAIR_20261216_EVIDENCE/hd02_o5_r2_b03a_row_repair_checks.txt`
and `hd02_o5_r2_b03a_row_repair_predecessor_hashes.tsv`.

## 3. Baseline split check

The independent-review statement that the predecessor published Markdown
split R2-B03A across two physical lines was **not reproducible in the raw
bytes at artifact head `085416c9…`**: the row was one physical line of 673
characters with 8 pipe characters / 7 columns. This is recorded as INFO, not
as a failed structural check. The requested repair was still applied by
rewriting the row into the shorter single-line form, preserving all
substantive meaning and distinctions.

## 4. Existing non-operational suite

Command:
`.venv/bin/python -m pytest -q -p no:cacheprovider --tb=short`

Result: **273 passed, 22 failed, 79 subtests passed in 31.89s**; exit 1.
The 22 failed node IDs equal the predecessor baseline expected-red set (cmp
exit 0); 0 non-contract failures. Logs are in the same evidence directory.

This is baseline context only, not HD-02/SQLite evidence.

## 5. What was not done / limits

- No SQLite database was opened or modified; no SQLite, backup, restore,
  migration, checkpoint, BK/LL/E-10, A1.2, code or lock work occurred.
- No other document or matrix row changed. N5, HD-03, WAL, ADR-059,
  WAL_BACKUP_SPEC, Manifest, source main and artifact main were untouched.
- No empirical validation; the matrix remains conceptual and unexecuted.
- The literal baseline newline split could not be reproduced; this repair is
  a shorter single-line rewrite, not an evidence-backed claim that such a
  newline existed at the published head.
