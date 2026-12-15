# A1-G5 E-10 Candidate — Version Note

Date: 2026-12-15 (Asia/Shanghai)

**Candidate version: `A1-G5-E10-CANDIDATE-v2`**

This version supersedes the A1-G5 candidate previously published at
`aipm/reviews/A1_G2_G5_20261215/` on the review branch
`review-a1-g2-g5-20261215`. The previous version remains untouched at that
path.

## Sole semantic change

The execution-responsibility definition is normalized to one unified role:

- role identifier: `E10-EXECUTOR`;
- assigned to all E10-01 through E10-10;
- current appointment status: **UNASSIGNED**;
- the Human approves the specific execution-responsibility subject in the
  A1-G5 decision;
- no ten independent execution responsibility holders are required;
- DeepSeek Harness is not pre-appointed;
- no Human decision is made by this candidate.

This removes the inconsistency between the "same per-scenario execution
slot" prose and the previous per-item `E10-EXEC-01` through
`E10-EXEC-10` labels.

## Unchanged

- All E10-01..E10-10 acceptance standards and evidence requirements.
- All ten items remain A1.8 scope.
- A1-G5 remains approval of the E-10 acceptance plan and execution
  responsibility only.
- ADR-059 and ADR-065 remain DEFERRED.
- A1.2 BK-01..06, A1.3-PROD-BACKUP, ISO-6 and full E-10 remain distinct.
- The other A1 Gate statuses and the A1.1-only A1-G2 authorization are
  unchanged.
- Independent verification, role separation, distinct natural persons, and a
  Gate register remain recommendations / Human options, not Gate conditions.

## Changed files

Only two of the six previous narrative candidate files differ:

1. `A1_G5_E10_ACCEPTANCE_PLAN_CANDIDATE.md`
2. `REQUIREMENT_CLASSIFICATION_MATRIX.md`

The other four narrative files (`README.md`,
`A1_G2_HUMAN_DECISION_PACKAGE_CANDIDATE.md`,
`A1_GATE_EVIDENCE_AND_GAP_MATRIX.md`, and
`HUMAN_DECISIONS_REQUIRED.md`) are byte-identical. The previous
`SHA256SUMS` is replaced by a refreshed checksum list for this version;
`VERSION_NOTE.md` and the diff file are version/packaging additions.

## Review artifact

`A1_G5_E10_ACCEPTANCE_PLAN_CANDIDATE_v1_to_v2.diff` is the exact unified
diff for the two changed files.

This is a candidate revision for independent review, not G5 approval,
not E-10 execution, and not implementation authorization.
