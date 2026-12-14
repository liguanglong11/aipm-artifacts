# T03-02 — Task definition and dependency audit (Stage R)

**Baseline planning commit**: 3505ba5decc162772c4c05d6187683b39de81144 (BLOCKER_DEPENDENCY_GRAPH.json; exact node below).
**Latest Stage R evidence commit**: 237c43c7abbb31ba1abf54cedcffdf839bdb970d (2A.4).
**Current round**: only T03-02 executed; no other task executed.

## Frozen task definition (exact from graph at planning commit)

```json
{
  "id": "T03-02",
  "blocker": "BLK-03",
  "title": "Decide sole duplicate responsibility (duplicates vs ir_dups) with trace evidence",
  "stage": "Stage R",
  "status": "PLANNED",
  "dependencies": [
    "T03-01"
  ],
  "inputs": [
    "trace"
  ],
  "outputs": [
    "single-owner decision"
  ],
  "acceptance": [
    "exactly one logical owner and no double report path"
  ]
}
```

- **Stage**: Stage R (read-only preparation; no source modification).
- **Dependency**: T03-01 (only); verified `edges` contains T03-01→T03-02; no other prerequisite; T03-01 status was PLANNED in planning graph.
- **T03-01 completion verification**: 2A.4 evidence at commit 237c43c7abbb31ba1abf54cedcffdf839bdb970d, `STAGE_R_EXECUTION_REPORT.md` lists T03-01 COMPLETED_READONLY_PASS and `T03_DUPLICATE_SITE_TRACE.json` exists (sha256 c6418b4a451460f1d0f80cfb8c303525e8557bc9f2452065ce5c779eb701cbdd, 5633 B). Dependency satisfied.
- **Inputs** (per definition): "trace". **Outputs**: "single-owner decision". **Acceptance**: "exactly one logical owner and no double report path".
- **Stage R permission** (2A.3A plan): source reading, test inventory, dataflow tracing, test design, migration sequencing, rollback design, evidence templates, risk analysis; no source modification. Authorization classes: Stage I requires H-01+H-02 and is not authorized.
- **Synthetic fixture determination**: T03-02 does not explicitly authorize running new tests/fixtures; its required input is the static trace. Temporary in-memory isolated synthetic fixture execution is not used as acceptance evidence in this round and no C3/C4 source, test results, site state or readiness is changed. Any such fixture result would be labeled synthetic (not 70-site evidence) and could not substitute for accepted tests. No fixture was executed.
- **Conflict check**: the task requires no C3/C4 modification, no formal test-result change, no Batch, no state change. No conflict; proceed read-only.

## Execution boundaries preserved
C3/C4 source unchanged; sites_v3 unchanged; no legacy deletion; no Batch; no Stage I; no Stage H decision; no ADR/Review Notes/governance change; no SQLite/PoC experiments.
