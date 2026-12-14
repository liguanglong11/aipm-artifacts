# Round 21 / Phase 2A.1A — Evidence Index (Independent Review Package)

**Phase**: Round 21 / Phase 2A.1A — Independent Review Evidence Packaging
**Original package**: /tmp/r21_phase2a1/ (Phase 2A.1, status INVENTORY_PASS)
**This round**: read-only copy + mechanical verification + GitHub publication. **No original file modified. No source modified. No Phase 2A.2 started.**
**Generated**: 2026-12-14 16:59:51 +0800

## Files

| Published path (repo) | Original local path | Bytes | SHA-256 |
|---|---|---|---|
| reports/round21/phase2a1/DIFF_INVENTORY_AND_MIGRATION_PLAN.md | /tmp/r21_phase2a1/DIFF_INVENTORY_AND_MIGRATION_PLAN.md | 17806 | 0162a68a3beb0420bf24b42bdccefe83ac0185a44ac3b84294afc25fa10f56fa |
| reports/round21/phase2a1/sites.json | /tmp/r21_phase2a1/sites.json | 11558 | a30bedd159fce12fa5130d209acae06c79797aae3aea4d66558967be71851792 |
| reports/round21/phase2a1/MANIFEST.json | /tmp/r21_phase2a1/MANIFEST.json | 414 | 4190302e81ee241522aa980237d8d35272aa1f92b6a440978242a27006413853 |
| reports/round21/phase2a1/EVIDENCE_INDEX.md | (this file, created this round) | see GitHub | see GitHub |

Relations:
- `DIFF_INVENTORY_AND_MIGRATION_PLAN.md` is the Phase 2A.1 narrative report (70-row site table, rule responsibility matrix, Batch A–E plan, test plan, red-team notes).
- `sites.json` is the machine-readable list of the same 70 tuple diff write sites scanned from `/tmp/verify_r21_c4.py` (keys: code, func, line, rule).
- `MANIFEST.json` is the Phase 2A.1 manifest listing the plan and sites.json with byte counts/SHA-256.
- This index records publication, byte-level verification, and mechanical-review findings. It does not alter any conclusion of the Phase 2A.1 report.

## Mechanical verification results (this round, actual execution)

| Check | Result |
|---|---|
| Copy byte-identical to /tmp/r21_phase2a1 (3 files) | PASS (`cmp` equal) |
| JSON parse | PASS, top-level is list of 70 objects, keys = code/func/line/rule |
| Report table rows S001–S070 | 70 |
| sites.json records | 70 |
| Source count of diffs.append/diffs+=/diffs.extend | 70 (all inside check()) |
| Batch distribution in report table | A-IR-dup 6; B-structural 10; C-section-compare 39; D-enum-global 15; total 70 |
| Batch distribution in sites.json | **ABSENT — every record lacks `batch` (70/70 missing)** |
| Source ID in sites.json | **ABSENT — no source_id/id field; S-numbers exist only in the report table (positions 1..70 in scan order)** |
| dup_report sites in sites.json | **NOT separately identified**: 6 `diffs+=dup_report(...)` calls exist in source; their sites.json `rule` fields are captured as §51.2/§43/§39 (same values as comparison rules), so they cannot be filtered as dup_report from JSON alone |
| make_findings( references | 2 (def + call), matches Phase 2A.1 report |
| mk_finding( references | 7, matches report |
| UNKNOWN markers in report | 3 occurrences retained, none converted to confirmed |
| Manifest completeness | MANIFEST.json lists 2 files (plan, sites.json); does not list itself |
| Consistency conclusion | **PARTIAL**: counts, rows and 70 sites match; `batch` and `source_id` fields claimed in the plan table are not present in sites.json; dup_report cannot be isolated from JSON; manifest lacks self-entry. Reported as inconsistency; files were NOT edited (read-only packaging rule). |

## Finding severity (for reviewer)

- F-01: sites.json lacks `batch` (all 70 items). Plan document describes batches per row. Migration work must re-derive batch from line ranges or report table.
- F-02: sites.json lacks `source_id` (S001–S070 only in report table).
- F-03: 6 dup_report write sites mixed with comparison rule prefixes in JSON `rule`; no dedicated rule identifier.
- F-04: MANIFEST.json has 2 entries (no self-entry); this EVIDENCE_INDEX and copy hashes are recorded here instead.
No other inconsistency found; counts (70 sites, 2 make_findings refs, 7 mk_finding refs) are consistent with the Phase 2A.1 report.

## Publication verification

See GitHub commit for immutable links. Byte-level verification (Contents API raw download + `cmp` + SHA-256) and raw.githubusercontent cache-busted readback were executed on publication; their results are appended in the delivery report. Local files were not modified by this round.

## Governance (unchanged)

ADR DRAFT / NOT ACCEPTED; Implementation Authorization NOT GRANTED; B-1/B-2 BLOCKING; C2-F NOT APPROVED; PoC-1B NOT AUTHORIZED; SQLite runtime SPECIFICATION_REVIEW_ONLY; Phase 2A.2 NOT AUTHORIZED; Phase 3 NOT AUTHORIZED. No PoC, SQLite writes, migrations, recovery/WAL, multi-process, fencing, old-FD experiments performed.
