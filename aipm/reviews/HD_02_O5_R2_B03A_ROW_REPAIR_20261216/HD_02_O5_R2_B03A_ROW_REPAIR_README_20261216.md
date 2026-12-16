# HD-02-O5 R2 — R2-B03A Markdown Row Repair

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

Single-row Markdown formatting repair for the published crash-matrix
correction. **READY FOR INDEPENDENT REVIEW** at documentation level.

## What changed

`HD_02_O5_CRASH_POINT_MATRIX_20261216.md` §2.1 R2-B03A is now one compact
single-line seven-column row with:

1. durable state: `NORMAL_SESSION_ACTIVE`; HD-03 exclusion held continuously;
2. restart knowledge: denial with no DB/WAL/SHM change and continuity/no-effect
   proven; this event alone does not publish a clean baseline;
3. normal startup: **No** until a valid clean record exists and verification/
   Gates pass;
4. clean reseal: **Yes**, only while exclusion remains continuous and
   denial/no-effect is proven; and
5. Human intervention: **No** if proved; **Yes** on any doubt.

R2-B03B (actual open/uncertainty) is separate and unchanged. No other row,
decision, technical clause or document changed.

## Baseline note

Inspection of the predecessor raw Markdown at artifact head `085416c9…` found
R2-B03A on one physical line (673 chars, 7 columns). The literal reported
two-line split was not reproducible. The requested repair was nevertheless
applied as a shorter single-line rewrite preserving meaning. The exact
one-line replacement diff and mechanical results are included.

## Files

- `HD_02_O5_CRASH_POINT_MATRIX_20261216.md` — repaired matrix
- `HD_02_O5_R2_B03A_ROW_REPAIR.diff` — exact predecessor→repair diff
- `HD_02_O5_R2_B03A_ROW_REPAIR_SUMMARY_20261216.md` — summary
- `HD_02_O5_R2_B03A_ROW_REPAIR_VALIDATION_20261216.md` — validation
- `HD_02_O5_R2_B03A_ROW_REPAIR_20261216_EVIDENCE/` — checks and suite context
- `hd02_o5_r2_b03a_row_repair_candidate_hashes.tsv` — SHA-256 list

No SQLite, BK/LL/E-10, A1.2, code, official ADR/WAL, Manifest or main-branch
change occurred. No PR, merge or tag was created.
