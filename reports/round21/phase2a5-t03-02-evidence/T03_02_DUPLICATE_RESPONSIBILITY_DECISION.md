# T03-02 — Sole duplicate responsibility decision (Stage R read-only completion)

**Task ID**: T03-02 (Stage R). **Baseline planning commit**: 3505ba5decc162772c4c05d6187683b39de81144. **Latest 2A.4 evidence commit**: 237c43c7abbb31ba1abf54cedcffdf839bdb970d.
**Result**: COMPLETED_READONLY_PASS (decision); **states unchanged**; BLK-03 remains OPEN_BLOCKED.

## 1. What was checked
- Frozen task definition/inputs/outputs/acceptance/dependency (see T03_02_TASK_DEFINITION_AUDIT.md): dependency T03-01 only; T03-01 completed in 2A.4 (STAGE_R_EXECUTION_REPORT).
- T03-01 trace read: T03_DUPLICATE_SITE_TRACE.json (5633 B, sha c6418b4a…); its six per-site entries were used.
- Code lines (C4: /tmp/verify_r21_c4.py, sha 940d5673…): duplicates pre-dedup lines 431–439; ir_dups lines 441–449; structured cf IR/dup line 725, IR/duplicate line 731; legacy lines 742/743/745/746/747/749; cond-conflict lines 423–430; expand lines 139–146 / §51.2 calls lines 300–301. Baseline read: duplicates=0, ir_dups=0, ir_conf=0, ir_condconf=0 (IR 633 records); baseline check exit 0.
- No new behavioral or synthetic tests executed; no source/site state changed. No new test evidence is claimed.

## 2. Decision — sole owner of duplicate evidence

**DECISION: the IR integrity detector `ir_dups` (group lines 441–449) is the single logical owner of duplicate evidence; its structured finding is `IR/dup` (C4 line 725).**
- `duplicates` pre-dedup list (lines 431–439) is §51.2-authoritative-only, keyed only by (operation, field), and does not include condition_expression. Its `IR/duplicate` structured finding (line 731) and legacy tuple (line 732) must be retired/not emit for duplicate evidence (implementation T05-05/T04-02…).
- The six legacy `dup_report` sites remain in place; they are retired per site only after T03-04..T03-09 equivalence tests and T03-10, gate READY and H-03.
- Different condition_expression is NOT duplicate: `ir_condconf` (line 423–430) covers condition-conflict; different status is `ir_conf`. These keep their existing owners.
- Reason: ir_dups spans all roles (authoritative §51.2 + derived §43 + inherited; lines 441–449), includes source_section, role, op, field, condition/origin in its grouping key; `duplicates` is §51.2-only and blind to condition expression, so it is not a safe independent owner and can duplicate/misclassify conditional evidence.

## 3. Six sites — current duplicate reporting (static trace, VERIFIED)

| Site | line | list | ir_dups | duplicates | current report paths | after decision |
|---|---:|---|---|---|---|---|
| S007 | 742 | §51.2 intent | yes | yes | IR/dup (725) + IR/duplicate (731) + legacy 742 | sole owner IR/dup; retire other two |
| S008 | 743 | §51.2 onlysig | yes | yes | IR/dup + IR/duplicate + legacy 743 | same |
| S009 | 745 | §43 intent | yes | no (51.2-only) | IR/dup + legacy 745 | retire legacy; owner IR/dup |
| S010 | 746 | §43 onlysig | yes | no | IR/dup + legacy 746 | same |
| S011 | 747 | §43 forbidden | yes | no | IR/dup + legacy 747 | same |
| S012 | 749 | §51.2 forbidden | yes | yes | IR/dup + IR/duplicate + legacy 749 | sole owner IR/dup; retire other two |

**Current double report paths**: S007/S008/S012 have structured double emission (`IR/duplicate` + `IR/dup`) plus legacy dup_report; S009–S011 have `IR/dup` plus legacy dup_report. This is verified static code-path reading, not a runtime test. Exactly one owner is a **PROPOSED design decision**; current implementation is unchanged and still has the double paths. Implementation T05-05, per-site tests T03-04…T03-09 and retirement T03-10 remain future Stage I tasks.
**UNKNOWN**: no per-site behavioral execution; whether a repeated token survives expand()/normalize paths was not tested; no actual duplicate exists in the baseline (all duplicate lists empty). `expand` at lines 139–146 is textual substitution only; no conclusion of runtime coverage is made. Synthetic fixtures were not run and would not count as 70-site evidence.

## 4. Acceptance
- T03-02 task definition satisfied at decision level: sole owner selected (ir_dups), double report paths identified by static trace, six sites individually listed. **COMPLETED_READONLY_PASS**.
- Not satisfied/changed now: current source still has double report paths; T05-05/T03-04..10 remain PLANNED. BLK-03 OPEN_BLOCKED.
