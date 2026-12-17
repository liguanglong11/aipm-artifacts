# HD-02-O5 P1 Fix — Human Final Acceptance Archive README

> **ACCEPTED: DOCUMENT CANDIDATES ONLY — NOT LANDED — NOT EFFECTIVE AS A FORMAL RELEASE**

Date: 2026-12-16 (Asia/Shanghai)

This archive records, without changing the accepted candidate snapshot, the
Human Final Acceptance Decision dated 2026-12-16. The accepted review artifact
is branch `review-aipm-hd02-o5-p1-fix-20261216` at head
`58789a990ea73c7fcb52e4fe5a4ea79016d94d34`, candidate path
`aipm/reviews/HD_02_O5_ACCEPTED_POLICY_P1_FIX_20261216/`.

## Archive file locations

### Source repository (LOCAL_ONLY source locations)

These paths are rooted at the AIPM **source repository** checkout; they are
not paths in the artifact repository:

- `docs/reviews/HD_02_O5_P1_FIX_HUMAN_FINAL_ACCEPTANCE_DECISION_RECORD_20261216.md`
  — formal decision record, record version 1.0 — final.
- `docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_STATUS_INDEX_20261216.md`
  — synchronized O5 status index and accepted-anchor summary.
- `docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_ARCHIVE_SOURCE_MANIFEST_20261216.md`
  — source branches, commits, hashes and provenance.
- `docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_ARCHIVE_VALIDATION_20261216.md`
  — archive consistency check and limits.
- `docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE/`
  — document-check and SHA-256 records.

### Artifact repository (archive branch)

The archive is at
`aipm/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216/` in the artifact repository.
It contains the same four Markdown records above, the formal decision record,
`README.md`, `SHA256SUMS`,
`hd02_o5_final_acceptance_candidate_hashes.tsv`,
`hd02_o5_final_acceptance_source_hashes.tsv`, and
`HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE.zip`.

The artifact branch has **no extracted**
`HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE/` directory. Its archived
evidence is the ZIP above; ZIP-internal paths are rooted at
`docs/reviews/HD_02_O5_FINAL_ACCEPTANCE_20261216_EVIDENCE/` and are not
artifact-branch filesystem paths. `SHA256SUMS` records the ZIP hash.
The ZIP contains the original document-check and SHA-256 records plus the
2026-12-17 reconstructed document-check method, checker and rerun output
(`hd02_o5_final_acceptance_document_checks_method_20261217.md`,
`..._round12.py`, `..._round12.txt`). Those new files do not backdate or
replace the original 2026-12-16 evidence.

## Reading rule

The decision record and status index are the current status authority for the
2026-12-16 acceptance. Older review-candidate files retain their pre-acceptance
banner as historical snapshots and remain unchanged. Acceptance of ADR-M2-059
v0.5.1 and WAL_BACKUP_SPEC 1.2.1 is as normative candidates only: it does not
Land them, change main or official specifications, authorize implementation,
or close any OPEN item.
