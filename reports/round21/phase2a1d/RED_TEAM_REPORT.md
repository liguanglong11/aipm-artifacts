# RED_TEAM_REPORT — Round 21 Phase 2A.1D

Checks performed on the corrected documents:

1. Field count/name contradiction: FIXED — `risk` was missing from the 2A.1C prose list; corrected list has all 19 actual fields in JSON; all other statements retained.
2. Evidence-state misstatement: none — docs still say IR coverage for S007–S012 is not fully proven, proof pending, legacy retained; retention explicitly NOT described as migration complete.
3. Implicit authorization to retire legacy: none — no text authorizes removal/retirement; Batch A–E not executed; S007–S012 remain legacy.
4. Finding ID design vs implementation confusion: FIXED/CLARIFIED — R3 now lists implemented (current SHA-256 prefix mechanism) vs not implemented (full SHA-256 internal identity, short ID collision detection, deterministic extension, value_state, source_evidence).
5. Batch boundary change: none — A/B/C/D remain S001–S006 / B ids / C 39 / D (enum+global) 15 = 6/10/39/15; one primary_batch per site.
6. Governance change: none.
7. JSON integrity: sites_v3.json republished byte-identical (sha 80c17113…), 70 records, 19 fields, source_id unique 70, migration_precondition 70/70 non-empty.
8. Other contradictions in 2A.1C docs: none found (DUP_REPORT_DATAFLOW, FINDING_ID_SPEC, RED_TEAM_REPORT consistent with corrected closure).
9. No source/test changes; no GitHub history rewrites: only new directory reports/round21/phase2a1d/.

No unresolved documentation blocking issue.
