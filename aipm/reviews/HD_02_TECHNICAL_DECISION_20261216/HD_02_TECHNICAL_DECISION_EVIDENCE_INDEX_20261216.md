# HD-02 Technical Decision Research — Evidence Index

> **RESEARCH CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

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

## Evidence files

Under `docs/reviews/HD_02_TECHNICAL_DECISION_20261216_EVIDENCE/`:

- `hd02_source_hash_verification.tsv` — expected/computed source SHA-256 and match.
- `hd02_candidate_hashes.tsv` — SHA-256 for every HD-02 candidate file and evidence file.
- `hd02_validation.txt` — document-only validation record.
- `hd02_document_checks.txt` — required concepts/links/source-quote checks.
- `hd02_existing_suite.log` and baseline-comparison files — existing test suite
  after adding documents only.

## Reading order

1. Main report.
2. Candidate comparison and state-machine diagrams.
3. Crash-point/failure-mode matrix.
4. M1–M6 decision table.
5. WAL_BACKUP_SPEC impact and source references.

## Boundary

This is technical decision support only. No official ADR, plan, WAL spec,
ISOLATION spec, Manifest or baseline was changed. No implementation, backup,
restore, SQLite, migration, lock, handle or A1.2 work was executed. The
mechanisms are recommendations for Human decision; they are not accepted.
