# HD-02-O5 R2 Crash-Matrix Completion — Review Candidate

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

This is a **narrow documentation correction** to the published HD-02-O5 R2
review candidate. It addresses the one P2 finding: the required R2 crash
scenarios were not explicitly enumerated as Option B rows.

**Status: READY FOR INDEPENDENT REVIEW at documentation level.**
No accepted requirement and no R2 decision changed.

## Files

- `HD_02_O5_CRASH_POINT_MATRIX_20261216.md` — updated matrix; new §2.1
  enumerates the R2 cases directly under Option B, and §6 maps the former
  R2 IDs to §2.1.
- `HD_02_O5_R2_CRASH_MATRIX_CORRECTION_SUMMARY_20261216.md` — finding,
  correction, required-case mapping, and consistency result.
- `HD_02_O5_R2_CRASH_MATRIX_CORRECTION_VALIDATION_20261216.md` — checks and
  limitations.
- `HD_02_O5_R2_CRASH_MATRIX_CORRECTIONS.diff` — exact predecessor→correction
  diff of the crash-matrix document.
- `hd02_o5_r2_crash_matrix_candidate_hashes.tsv` — SHA-256 list.

All other R2 documents and decisions are preserved unchanged. The old R2
package path remains the predecessor. This correction is based on R2 local
commit `9c4e6f2c7c6a56623df180a4eff8317a9b167790` and artifact head
`25ab63bd638617b494d735e866621312aab36017`.

## Result

The nine required cases now appear as explicit Option B rows with durable
state, restart knowledge, startup permission, reseal permission and Human
intervention:

R2-B02 (close→exclusion gap), R2-B03A (successfully denied attempt without
effect), R2-B03B (actual open or uncertainty), R2-B05, R2-B06, R2-B07,
R2-B08, R2-B09, R2-B10 and R2-B11. **R2-B03A/B03B are deliberately separate.**
HD-03 capability unavailability/loss is separately R2-B11.

No lock protocol was invented. No ADR, WAL, Manifest, accepted decision or
other R2 choice was changed. No SQLite/database operation, BK/LL/E-10 test,
implementation, A1.2 work, source-main or artifact-main change occurred.
