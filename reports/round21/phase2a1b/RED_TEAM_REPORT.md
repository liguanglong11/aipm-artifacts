# RED TEAM REPORT — Round 21 Phase 2A.1B

1. S002 deletion = data loss: CONFIRMED gap — bad_provenance has no structured covering; S002 stays legacy until new IR/provenance finding is implemented. Batch A cannot delete S002.
2. global double-batched: FIXED — global/ now only Batch D (12 sites); Batch B = state/ops/authority only (10).
3. dup_report vs IR duplicate: CONFIRMED overlap (six sites S007–S012); sole responsibility = IR integrity (ir_dups/duplicates); retire legacy dup_report in C.
4. sites.json completeness: original sites.json lacked batch/source_id — FIXED in sites_v2.json (70 unique source_id, one primary_batch each); remaining provenance fields UNKNOWN intentionally.
5. Unclassifiable diff sites: none — 70/70 mapped; all inside check().
6. Output-layer fabricated expected/actual: current mk_finding fills from IR for 6 IR checks; legacy make_findings still null and inferred origin → retained gap for 2A.2 migration.
7. source_evidence loss: mk_finding sets source_evidence to null (never filled) — recorded as UNKNOWN gap; no per-site source evidence yet.
8. ID stability/collision: repeated baseline run showed stable IDs earlier, but 16-hex truncation has no collision policy — proposal only (extend on collision); full matrix pending.
9. Output path bypassing canonical findings: legacy tuple → make_findings() → merged list remains; so yes, legacy path exists (70 sites) — not eliminated; Batch E addresses.
10. Uncovered legacy tuples: none outside the 70; all listed; bad_provenance is the only Batch A site without structured cover.

Open blockers for migration (not for this analysis phase): R1 implementation (IR/provenance finding) and value_state/source_evidence fields in schema.
