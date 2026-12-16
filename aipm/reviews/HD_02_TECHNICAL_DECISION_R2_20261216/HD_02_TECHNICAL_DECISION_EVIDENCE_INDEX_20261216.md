# HD-02 Technical Decision Research — Evidence Index

> **RESEARCH CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

**R2 focused correction:** this index now includes the R2 correction summary,
exact diff and validation records. Predecessor evidence files remain as
historical records; the R2 files are authoritative for the corrected package.

## Review documents

| Document | Purpose |
| --- | --- |
| `HD_02_TECHNICAL_DECISION_REPORT_20261216.md` | Main report: context, candidates, recommendation, trade-offs, next steps |
| `HD_02_CANDIDATE_COMPARISON_20261216.md` | Candidate A vs B scorecard and screened alternatives |
| `HD_02_ARCHITECTURE_STATE_MACHINE_20261216.md` | Mermaid/ASCII state diagrams and startup decision model |
| `HD_02_CRASH_POINT_AND_FAILURE_MODE_MATRIX_20261216.md` | Crash points, ambiguous state classification, failure modes |
| `HD_02_M1_M6_DECISION_TABLE_20261216.md` | HD-02-M1..M6 recommended directions, alternatives, Human decisions, blocking status |
| `HD_02_WAL_BACKUP_SPEC_IMPACT_ANALYSIS_20261216.md` | Exact clause-level companion spec impact, no modification |
| `HD_02_RESEARCH_SOURCE_REFERENCES_20261216.md` | External source quotations and direct-doc vs engineering-conclusion labels |
| `HD_02_RESEARCH_SOURCE_MANIFEST_20261216.md` | Internal source versions, commit anchors, SHA-256 |
| `HD_02_R2_CORRECTION_SUMMARY_20261216.md` | R2 correction summary and superseded-wording map |
| `HD_02_R2_CORRECTIONS.diff` | Exact unified diff of the 8 corrected review documents |

## Evidence files

Under `docs/reviews/HD_02_TECHNICAL_DECISION_20261216_EVIDENCE/`:

- `hd02_source_hash_verification.tsv` — expected/computed source SHA-256 and match.
- `hd02_candidate_hashes.tsv` — SHA-256 for every current HD-02 candidate file and evidence file.
- `hd02_validation.txt` — predecessor document-only validation record.
- `hd02_document_checks.txt` — predecessor document checks.
- `hd02_existing_suite.log` and baseline-comparison files — predecessor
  documentation-only test record.
- `hd02_r2_predecessor_hashes.tsv` — predecessor manifest and per-file hashes
  recomputed from commit `357a180…`; 16/16 matched.
- `hd02_r2_source_hash_verification.tsv` — unchanged authoritative source set
  verification for R2.
- `hd02_r2_document_checks.txt` — R2 required-consistency/content checks.
- `hd02_r2_validation.txt` — R2 document-only validation record.
- `hd02_r2_existing_suite.log`, `hd02_r2_failure_ids.txt`,
  `hd02_r2_failure_comparison.txt` — documentation-only test record.
- `hd02_r2_changed_files.tsv` — names/status of corrected or added docs.

## Reading order

1. R2 correction summary and exact diff.
2. Main report.
3. Candidate comparison and state-machine diagrams.
4. Crash-point/failure-mode matrix.
5. M1–M6 decision table.
6. WAL_BACKUP_SPEC impact and source references.

## Boundary

This is technical decision support only. No official ADR, plan, WAL spec,
ISOLATION spec, Manifest or baseline was changed. No implementation, backup,
restore, SQLite, migration, lock, handle or A1.2 work was executed. The
mechanisms are recommendations for Human decision; they are not accepted.
