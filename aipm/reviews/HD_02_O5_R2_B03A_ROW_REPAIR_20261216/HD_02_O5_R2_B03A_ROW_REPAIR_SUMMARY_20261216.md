# HD-02-O5 R2 — R2-B03A Markdown Row Repair Summary

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

## 1. Scope and predecessor

This is a single-row Markdown formatting repair to the published crash-matrix
correction. It changes no R2 decision and no other matrix row.

- Predecessor branch: `review-aipm-hd02-o5-r2-crash-matrix-20261216`
- Predecessor local commit: `34d9ff48ed8d064db4ab9c46f60762bed5c90af3`
- Predecessor artifact head: `085416c9e1f4d06d8c5d2a62d1a11ebc160cb512`
- Predecessor artifact path:
  `aipm/reviews/HD_02_O5_R2_CRASH_MATRIX_20261216/`
- New repair branch: `review-aipm-hd02-o5-r2-b03a-row-repair-20261216`

## 2. The requested repair

The independent review reported that the §2.1 R2-B03A row was split across two
physical Markdown lines. The repaired row is now one valid seven-column row:

1. ID — R2-B03A
2. Scenario — an open attempt is successfully denied without effect by the HD-03 exclusion
3. Durable state — `NORMAL_SESSION_ACTIVE`; HD-03 exclusion held continuously
4. What can be known — denial without DB/WAL/SHM change with continuity/no-effect proven; this event alone publishes no clean baseline
5. Normal startup allowed? — **No** until a valid clean record exists and normal verification/Gates pass
6. Clean reseal permitted? — **Yes, only while exclusion remains continuous and denial/no-effect is proven**
7. Human intervention required? — **No** if denial/no-effect is proven; **Yes** on any doubt

This preserves all three required distinctions:

- a successfully denied open attempt with proven no effect does not itself
  publish a clean baseline;
- the shutdown/reseal flow may continue only while HD-03 exclusion remains
  continuous and denial/no-effect is proven;
- Human intervention is unnecessary only when the denied/no-effect outcome is
  proven; otherwise it is required.

## 3. Baseline check and scope

Mechanical inspection of the predecessor raw Markdown at
`085416c9…` found R2-B03A on one physical line (673 characters, 8 pipe
characters / 7 columns). The reported literal two-line split was not
reproducible from those bytes. The requested repair was nevertheless applied:
the row was rewritten into a shorter, unambiguously single-line seven-column
row with the same substantive meaning. No other matrix text or row was
changed.

- §2.1 now has 14 rows: R2-B01–R2-B13 with R2-B03 split into B03A/B03B.
- Every §2.1 data row parses to exactly 7 columns.
- R2-B03A occurs exactly once as a row in §2.1.
- **R2-B03B is byte-for-byte unchanged** from the predecessor.
- The §6 mapping and all other options/rows are unchanged.
- No ADR, WAL, N5, HD-03, Manifest, official source, code, SQLite database or
  other document was changed.

The exact predecessor→repaired matrix diff is
`HD_02_O5_R2_B03A_ROW_REPAIR.diff`; it contains only the B03A line replacement.
