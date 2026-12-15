# AIPM M2.1 — A1 Implementation Plan Revision Candidate
## A1.0a / A1.0b two-stage baseline and acceptance

> **DRAFT / HUMAN REVIEW REQUIRED — NOT APPROVED — NOT EFFECTIVE**
>
> This is a standalone revision candidate. It does not modify
> `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md`, the M2.1 frozen design record,
> the Manifest, any ADR, any Gate status, or any authorisation. It is not an
> A1 or A1.1 implementation authorisation. Nothing below is effective until
> the Human approves it through the applicable plan-version process.

## 0. Candidate identity and baseline

| Field | Value |
| --- | --- |
| Candidate status | **DRAFT / HUMAN REVIEW REQUIRED / NOT APPROVED / NOT EFFECTIVE** |
| Candidate revision | **R4** — minimal E-10 cross-reference correction after R3 |
| Date | 2026-12-15 (Asia/Shanghai) |
| Base document | `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` version 0.4.4 |
| Base SHA-256 | `e0909c90a2c04067bd4de90f81960e1a373c37778775b91bf1b6083b354b6943` |
| R1 SHA-256 | `f547d6d97835eb425c7455ed7d210345ba03edec0d122d5cd6c9ed9522c235d1` |
| R2 SHA-256 | `b3cd006e66197e6cd6bce13c529717bbb4037897be320c9957edc5146524edd2` |
| R3 SHA-256 | `7453909d075423622bb6c5acf251a1ba719157dbb05758735fec227e29a03874` |
| Official version after approval | To be assigned by the authorised plan-version process; no version is assigned by this candidate |
| Purpose | Replace the unattainable single A1.0 gate with A1.0a baseline verification and A1.0b full-test acceptance |

Authority and source references:

- Human 2026-12-14 direction: A1.0a precedes A1.1; A1.0b follows A1.6 and precedes A1.7; formal plan text was not yet changed.
  Source: `docs/reviews/A1_WP1_HUMAN_DECISION_AND_ADR_RECONCILIATION_REPORT.md`, §2.2.
- A1.0a current known-failure baseline was accepted as **BASELINE COMPLETE**, not as `TEST PASS` or `A1.0 Gate PASS`.
  Source: `docs/A1_0A_FORMAL_BASELINE_RECORD.md`.
- A1-G2 remains **NOT SATISFIED**, A1/A1.1 remain **NOT AUTHORIZED**, and A1.0 Gate remains **NOT PASSED**.
  Source: `docs/A1_G2_HUMAN_GOVERNANCE_DECISION_RECORD.md`.
- The frozen design record's A1 admission gates A1-G1..A1-G7 remain unchanged and independent of this candidate.
  Source: `docs/M2_1_FORMAL_DESIGN_FREEZE_RECORD.md` §6.

## 1. Problem being corrected

The current A1 plan puts A1.0 before any code change, and its A1.0 phase says
to run only existing tests and to record A0.4.11/A0.4.12 as NOT PRESENT if
they have no executable assets. At the same time, §8.2 gives A0.4.11/A0.4.12
tests an "all green" pass standard, and §11 lists those not-yet-executed
tests as blocking acceptance. The 80 core tests depend on capabilities delivered
in A1.1–A1.6, so this combination cannot be satisfied in the original order.

This candidate preserves the original acceptance goal (a real full 80-core
baseline) but moves it to the phase where its capabilities and test assets
exist: A1.0b after A1.6. A1.0a validates only the existing starting baseline.
It does not rewrite prior evidence or change the meaning of any historical
record.

## 2. Proposed dependency text

The following replaces the single-stage A1.0 chain in §0 and §2 of the plan:

`A1.0a → A1.1 → A1.2 → A1.3 → A1.4 → A1.5 → A1.6 → A1.0b → A1.7 → A1.8 → 最终 A1 Gate`

```text
A1.0a 当前基线验证
  → A1.1 → A1.2 → A1.3 → A1.4 → A1.5 → A1.6
  → A1.0b 完整测试基线验收
  → A1.7 → A1.8 → 最终 A1 Gate
```

Hard dependencies for the replacement text:

- A1.0a precedes any A1.1 code change.
- A1.1 depends on A1.0a, the applicable ADR-052/057/061/062/064 decisions, and A1 authorisation.
- A1.2–A1.6 retain their existing inter-stage dependencies and ADR gates.
- A1.0b depends on a completed A1.6 and the full preceding stage chain.
- A1.7 depends on A1.6 **and** A1.0b.
- A1.8 remains after A1.7, and the final A1 Gate remains after all A1 stages.

All **A1-G1..A1-G7**, and applicable ADR decisions, remain separate A1
admission conditions. A1-G1 is the independent implementation review;
A1-G2 is explicit Human authorisation; A1-G3 covers ADR governance; A1-G4
requires the A0.4.11/A0.4.12 execution plan and pass criteria to be
approved; A1-G5 covers the E-10 plan; A1-G6 covers the implementation plan;
A1-G7 prohibits completion claims before the A1 Gate. A1.0a stage acceptance
is not a substitute for any of them and does not merge them into a
test-pass condition.

## 3. Proposed replacement: §8.2 test pass standards

Replace §8.2 with the complete R4 §8.2 below. It retains **all nine**
original §8.2 standards (five unchanged, four clarified, none deleted) and
states when each newly staged set applies.

### 8.2 各类测试（修订候选）

Test sets are judged only at their assigned stage. A test set that belongs to
a later stage is not a precondition of A1.0a.

#### 8.2.1 A1.0a — current-baseline evidence (before any A1 code change)

| Set | Execution/record | A1.0a treatment |
| --- | --- | --- |
| Current M1.1 regression: `tests/unit` + `tests/integration` | Run with the single command in §8.3; record Node IDs, pass/fail/skip counts and log hash | Actual result is the baseline; record every failure, do not reinterpret it as PASS |
| Contract: `tests/contract` | Separate command and count; record expected-red Node IDs/counts | Expected-red is recorded separately, not reported as a passing test set |
| A0.4.11 / A0.4.12 core tests | Check whether executable assets exist | If no executable assets: **NOT PRESENT**. It is neither `PASS` nor `TEST FAIL`, is not in the test denominator, and is not a failure condition of A1.0a |
| Future M2.1 tests | Do not create them in A1.0a | Not an A1.0a deliverable; do not fabricate tests or count placeholders |

**Terms are deliberately distinct**

| Term | Meaning |
| --- | --- |
| **M1.1 TEST PASS** | Result for the current M1.1 regression set (`tests/unit` + `tests/integration`) only: YES only if every collected test in that set passes. It does not include the contract set. |
| **Contract expected-red status** | Separate `tests/contract` baseline status. It is recorded separately and is not an M1.1 failure count or an M1.1 pass criterion. |
| **BASELINE ACCEPTANCE** | The review result for a recorded baseline: accepted or not accepted. It may coexist with `TEST PASS=NO` only for failures within the accepted known-failure boundary below. It is not a test result. |
| **A1.0a stage acceptance** | The stage-level approval of the A1.0a baseline work. It does not satisfy or waive A1-G1..A1-G7 or applicable ADR conditions, is not `A1.0 Gate PASS`, and is not A1 implementation authorisation. |
| **A1.0 Gate PASS** | The historical single-stage status label. The current formal record remains **NOT PASSED**; this candidate does not grant it or change that record. |
| **A1 implementation authorisation** | The separate A1-G2 decision and other applicable admission conditions. It remains **NOT AUTHORIZED**; A1.0a stage acceptance does not grant it. |

**A1.0a stage acceptance criteria**

1. The current baseline can be reproduced in the recorded environment with
   the recorded commands.
2. The evidence records the environment, HEAD/branch, command, start/end
   time, collected Node IDs, pass/fail/skip counts, and logs with SHA-256.
3. Every failure is reported with its exact Node ID. **Classification is not
   acceptance.** A failure may be included in a BASELINE ACCEPTANCE only
   when it is individually identified, has recorded evidence, and has either
   an authorised disposition or an explicit acceptance. For a failure outside
   the existing accepted baseline, that disposition or acceptance must be
   made by Human or a governance body explicitly authorised by Human. The
   written record must include at least the failure/test ID, evidence,
   impact scope, disposition or acceptance reason, deciding body, and
   decision date. Agent classification, ordinary stage approval, or a test
   report label cannot replace that decision. No label or category by itself
   confers acceptance.
4. The existing known-failure baseline accepted by Human on 2026-12-14 is
   already decided; it is recorded as `BASELINE COMPLETE` with
   `TEST PASS=NO` and is not reopened here. Its acceptance applies to the
   facts and state then recorded, does not turn those failures into PASS,
   and does not expand to any other failure.
5. Outside that existing accepted baseline, unresolved `new regression`,
   unclassified failures, and environment inconsistencies block A1.0a stage
   acceptance and A1.1 until resolved. They are not eligible for acceptance
   merely by being classified. Contract expected-red items remain in their
   separate status and are not included in M1.1 `TEST PASS`.
6. `A0.4.11/A0.4.12` assets that do not exist are recorded **NOT PRESENT**,
   separately from any `TEST FAIL`; they are not counted as coverage.
7. The baseline is reviewed and accepted by the appropriate stage approval.

**Effectiveness note:** the general rule for future new failures in this
§8.2.1 is a proposal awaiting Human decision (see §8.2 item 2). R4 does not
represent it as approved. The existing Human acceptance of the recorded
known-failure baseline is already decided and is not reopened.

**A1.0a failure criteria**

- The baseline cannot be reproduced, the environment differs from the
  recorded one, or required logs/Node IDs/hashes are missing.
- A failure is not recorded or classified; an unaccepted `new regression`,
  unclassified failure, or environment inconsistency remains unresolved; or
  a failure is accepted without individual identification, evidence, and
  either an authorised disposition or an explicit acceptance by Human or a
  governance body explicitly authorised by Human. Agent classification,
  ordinary stage approval, or a test-report label cannot substitute.
- A `NOT PRESENT` asset is misreported as PASS or as a test failure, or
  contract expected-red is merged into the M1.1 TEST PASS result.
- The evidence is edited to hide failures, or new A1.1–A1.6 assets are
  fabricated to make the baseline look green.

**Review/repeat rule**

If code, tests, environment assumptions, or test selection change, the
baseline is re-run and a new record identifies the delta from the prior
baseline. The old baseline is historical evidence, not overwritten. A1.0a
acceptance does not carry over automatically to a changed baseline. The
2026-12-14 accepted baseline covers the state it recorded; a later state
needs its own recorded run and disposition.

#### 8.2.2 A1.1–A1.6 — stage tests

Each stage implements only its own product capabilities and the tests belonging
to those capabilities. Its acceptance requires the tests assigned to that
stage to be present, executable, and pass under the applicable standards.

- A1.1: `CI-1..7`, `TK-01..TK-12`, `R-01..R-10`, Manifest 18/18.
- A1.2: `BK-01..BK-06`, `LL-01..LL-08` basics, and the §6.1 evidence fields.
- A1.3: `B1`, `LA-01..LA-10`, and the tests assigned to A1.3 by the formally
  approved stage scope in the original plan. The non-binding §7 suggestion
  matrix does not become a stage requirement. “59/80” is only a historical
  comparison label; old 59 items are not an implicit A1.3 or A1.0b gate.
- A1.4: backfill/uniqueness tests, `G7`, and Owner fail-closed evidence.
- A1.5: table-set 20, state/attempt, and chain-head evidence.
- A1.6: table-set 24 and the token state machine.

The 80 core test targets are implemented along these capability stages; they
are **not** an A1.0a prerequisite. Section 7 supplies a complete
ID-to-stage **suggestion matrix** for Human review. It is not an approved
plan, does not amend the existing §10 stage assignments, and does not create
a new A1.1 precondition. The existing
`A1_0_TEST_ASSET_RECONSTRUCTION_PLAN.md` allocation remains a planning
proposal, not an approved decision.

#### 8.2.3 A1.0b — full test baseline acceptance (after A1.6, before A1.7)

**Scope:** all 80 core IDs
`S-01..06, R-01..10, LL-01..08, G7-01..25, TK-01..12, C-01..14, HJ-01..05`
plus only test IDs formally added to the approved A1 plan.

**Pass criteria**

1. Every required ordinary-behavioural test asset exists as executable tests,
   is traceable to its ID, and is exercised against the real A1.6
   implementation (no mock-as-product). A target explicitly classified by
   Human as DESIGN-CHECK is handled under the HJ-05 rule below and is not
   treated as an ordinary behavioural test.
2. The actual run records all collected Node IDs, counts, environment,
   commands, results, and log SHA-256 values; every required ordinary
   behavioural ID maps to executed tests. A DESIGN-CHECK target maps instead
   to the independent evidence record specified below; no test Node ID is
   fabricated for it.
3. All required ordinary behavioural tests pass under the approved standards.
   A missing test, `NOT PRESENT`, `xfail`, `skip`, or any non-approved
   failure is not a pass. A Human-approved design-check classification is
   accepted only through the HJ-05 rule below; any explicit waiver must
   name the test ID, scope, and rationale and is recorded separately. Neither
   is silently counted as an ordinary behavioural PASS. This candidate
   creates no blanket waiver.
4. A1.0b acceptance is limited to the formal 80-core set above plus
   test IDs later formally added to the approved A1 plan. Old `G7-12`
   full-scan/`assigned_by`, tokenizer T5, and tokenizer T7 are
   old-59 mapping gaps or potential supplement targets, not A1.0b hard pass
   conditions in R4. They remain separate Human decisions and may become
   requirements only if separately approved and formally added to the plan.
5. `HJ-05` classification remains pending. Until Human decides whether it is
   a design check or another approved category, it must not be counted as
   an ordinary behavioural PASS; its presence in the 80-ID list does not
   decide its test type.

**HJ-05 classification paths (classification remains pending)**

HJ-05 stays in the formal 80 Core in every case; it must not be removed from
the 80 because its classification is unresolved.

| Human classification | Acceptance rule |
| --- | --- |
| Ordinary behavioural test | Must have an executable test, be traceable to HJ-05, and pass under the ordinary behavioural test standard. |
| DESIGN-CHECK | Must provide independent, reviewable design-check evidence that identifies the object checked, the criterion/standard, the result, and the evidence location. It is recorded separately as DESIGN-CHECK and must not be presented as an ordinary behavioural test PASS. |
| Undecided (current state) | No default classification; it is not counted as an ordinary behavioural PASS, and A1.0b must not declare complete passage while this remains undecided. HJ-05 remains one of the formal 80 IDs. |

**Failure criteria**

- any required ordinary behavioural test asset or ID is missing, or a test
  ID cannot be mapped to executed tests;
- any unapproved failure/skip/xfail, or any unresolved coverage gap within
  the formal 80-core or formally approved plan scope;
- HJ-05 has no Human classification, or a DESIGN-CHECK lacks the required
  object/criterion/result/evidence record;
- a required ID lacks its applicable execution evidence or approved
  DESIGN-CHECK evidence;
- evidence counts, Node IDs, or log hashes are missing or inconsistent.

**Evidence required**

- commit/environment and implementation stage evidence;
- per-ID ordinary test asset → Node ID → command → result → log-hash
  traceability; for an approved DESIGN-CHECK, per-ID evidence identifying the
  object, criterion/standard, result, and evidence location;
- full pass/fail/skip inventory for ordinary tests and explicit list of any
  incomplete items;
- mapping/waiver decisions that are actually approved.

A1.0b failure blocks A1.7. It does not retroactively change A1.0a's baseline
evidence, and A1.0b pass does not by itself grant A1 implementation authority.

#### 8.2.4 Original §8.2 standards — complete R4 coverage

All nine rows of the original §8.2 are preserved below. There are **no
deletions**. The A0.4.11 and A0.4.12 rows are re-pointed at the formal 80
Core under A1.0b; the M1.1 row is changed from the old fixed historical
count to the re-enumerated current A1.0a baseline. The other five standards
are retained verbatim; E-10 changes only its cross-reference. The R4
pass/fail/evidence standard for each row is:

| Original category | R4 category / stage | Pass standard | Fail standard | Evidence | Disposition |
| --- | --- | --- | --- | --- | --- |
| A0.4.11（去重后保留组） | A1.0b — A0.4.11 retained groups inside formal 80 Core | 断言具体行为，全绿 | 任一失败/跳过 | pytest 日志 | **修改，不删除**：改用正式 80 Core / A1.0b 范围；旧 59 总数不再作为门槛 |
| A0.4.12 HJ/TK/G7 | A1.0b — A0.4.12-derived HJ/TK/G7 inside formal 80 Core | 热日志拒绝、规范失败关闭、25 字段（HJ-05 按 §8.2.3 单独类别） | 任一失败 | 日志/夹具 | **修改，不删除**：改用正式 80 Core / A1.0b 范围；HJ-05 分类待决 |
| Migration | 原类别 | 版本/表集/数据哈希正确 | 部分迁移/残留 | 前后哈希 | **原文保留** |
| G0–G9 | 原类别 | 坏库拒绝、好库启动、端口 | 漏检 | 子进程/端口 | **原文保留** |
| Legacy Adapter | 原类别 | 四列隔离、T6/T7 排除 | 误读/误写 | 行数/响应 | **原文保留** |
| 并发/幂等 | 原类别 | 单写者、版本单调 | 双写/重复 | 日志/行数 | **原文保留** |
| 崩溃恢复 | 原类别 | 回滚/续跑/快照 | 半完成 | 版本/表集 | **原文保留** |
| E-10 | 原类别（A1.8；A1.2 最低备份另行） | 正式 A1 计划 0.4.4 §7.2「完整 E-10（A1.8，未执行）」E10-01..E10-10 逐项通过 | 任一失败 | 快照/哈希 | **修改（仅交叉引用）**：明确指向正式计划 §7.2，不改 E-10 标准 |
| M1.1 回归 | A1.0a current baseline | 使用 §8.2.1 定义的 M1.1 TEST PASS（按实际重枚举的集合）；不以 110/73 作为固定当前门槛 | 新失败、未分类失败或未按 §8.2.1 接受的失败 | pytest 日志、Node IDs、日志 hash | **修改，不删除**：历史 110/73 仅作历史保留，见 §4.1/§4.2 |

The five “原文保留” rows are reproduced with their original
pass/fail/evidence wording. The original A0.4.11/A0.4.12 rows and the M1.1
row are modified only as described; all other rows are not changed by the
A1.0a/A1.0b split. E-10 is changed only to replace its ambiguous
cross-reference. Nothing in the original §8.2 is silently dropped.

> **R4 E-10 cross-reference correction (only):** In formal A1 plan 0.4.4,
> the §8.2 E-10 row's `见 §7.2` refers to that plan's §7.2
> 「完整 E-10（A1.8，未执行）」 and its E10-01..E10-10 standards. In this
> standalone candidate, §7.2 is the stage-suggestion matrix, so the bare
> reference was misleading/invalid here. R4 now cites formal plan 0.4.4
> §7.2 explicitly. E-10 remains an A1.8 item and unexecuted; no E-10
> pass, failure, or evidence criterion is altered or added.

## 4. Proposed replacement: §10 stage definitions

Replace the original `### A1.0 Baseline Verification` section with the
following A1.0a, and add A1.0b after A1.6. The A1.0a stage is explicitly
about current-baseline evidence, not future test completion.

### A1.0a — Baseline Verification (current tests; no code change)

| Field | Content |
| --- | --- |
| Goal | Execute and freeze the current M1.1/C8 starting baseline before any code change |
| Preconditions | Frozen design record and test environment. All A1-G1..A1-G7 and applicable ADR admission conditions keep their independent status; this candidate neither evaluates nor waives them. |
| Scope | Re-run existing tests only; no A1.1–A1.6 product capabilities, new tests, code or DB changes |
| Tests/evidence | M1.1: `pytest tests/unit tests/integration -q` (M1.1 TEST PASS); contract separately: `pytest tests/contract -q` (expected-red status); A0.4.11/12 if no assets: **NOT PRESENT**; record Node IDs, counts, failures, skip/xfail and log SHA-256 |
| Rollback | None (read-only) |
| Stop | Baseline is not reproducible or environment is inconsistent |
| Approval | A1.0a stage acceptance after review; not `A1.0 Gate PASS`, not A1 implementation authorisation |

Optional applied-plan status clarification (not a grant): A1.0a recorded
`BASELINE COMPLETE` does not assert `TEST PASS=YES` or A1.0b PASS.

#### 4.1 Current baseline inventory and §8.3 correction

The following is the **read-only file inventory at R4 drafting time**; it is
not a test result or a claim that the old accepted baseline still describes
the current tree:

| Set | Test files currently present |
| --- | ---: |
| `tests/unit` | 7 |
| `tests/integration` | 15 |
| `tests/contract` | 3 |

The 0.4.4 §8.3 statements of `tests/unit` 5 files, `tests/integration` 14
files, and the historical 110 passed / 73 subtests are **older A0.4 records**,
not the current actual baseline. When A1.0a is officially executed after plan
approval, it must re-enumerate the actual test-file set, commands, results,
and environment at that time; record the actual counts and any delta from
the historical numbers. The old numbers remain preserved as history, not
overwritten.

#### 4.2 22F/5P provenance and date/HEAD evidence

22F/5P is **not merely an old historical number**:

- The most recent recorded contract run found is in
  `docs/reviews/A1_HISTORICAL_EVIDENCE_BOUNDARY_REPORT.md`, dated
  **2026-12-15**. It records `22 failed, 5 passed` for
  `pytest tests/contract -q`, together with unit+integration
  `141 passed, 79 subtests passed` and `168 tests collected`. That report
  **does not record a Git HEAD**, so R4 does not attribute a HEAD to that
  latest recorded run.
- The formal A1.0a baseline evidence,
  `docs/reviews/A1_0_BASELINE_EVIDENCE_REPORT.md` dated **2026-12-13**,
  records 27 contract tests: **5 passed, 22 failed, 0 skipped, 0 errors**,
  exit 1. It also records unit+integration 110 collected, 108 passed,
  2 failed, 73 subtests passed, and explicitly records Git HEAD
  `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182`. That is the accepted A1.0a
  known-failure baseline’s contract result, not a new M1.1 regression.
- The current R4 verification HEAD is also
  `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182`, but this current-state
  observation does not supply a missing HEAD field to the 2026-12-15 report.

110 passed / 73 subtests remains older A0.4 history, not a current measurement.
R4 did not rerun tests. Contract 22F/5P remains the recorded expected-red
baseline and is not a passing test result.

### A1.0b — Complete Test Baseline Acceptance (after A1.6, before A1.7)

| Field | Content |
| --- | --- |
| Goal | Verify the actual 80-core and formally required test baseline after the A1.6 implementation is complete |
| Preconditions | A1.6 accepted; all preceding stage acceptances; the formal 80 Core scope in the approved plan and any test IDs formally approved and added to the plan. The §7 suggestion matrix and old-59 mapping gaps are not preconditions. All A1-G1..A1-G7 and applicable ADR conditions remain independent and unchanged. |
| Scope | 80 core (`S-01..06, R-01..10, LL-01..08, G7-01..25, TK-01..12, C-01..14, HJ-01..05`) plus formally approved additional tests only |
| Tests/evidence | Ordinary behavioural targets: executed Node IDs, counts, outcomes, environment, commands, log SHA-256. A DESIGN-CHECK target: independent reviewable evidence (object, criterion/standard, result, evidence location). Per-ID traceability; record every missing/incomplete item explicitly. |
| Approval | Stage acceptance after verified full baseline; never automatic |
| Blocking | A1.7 must not start until A1.0b passes |

**A1.0b scope boundaries:** The formal 80-Core list above is required. A
supplemental test is included only if it is formally approved through the
governance process and added to the plan. The old-59 mapping gaps
(including G7-12, tokenizer T5/T7), the §7 non-binding stage-allocation
suggestion matrix, and unapproved supplemental proposals are **not**
automatic A1.0b preconditions or scope. A1.0b must map every formal 80-ID to
actual execution evidence (or, for a Human-classified DESIGN-CHECK, to the
approved design-check evidence record); that per-ID traceability requirement
does not require prior approval of the §7 suggestion matrix.

### Dependency string replacements

- A1.1 `前置`: replace `A1.0` with `A1.0a`; dependencies on ADRs and A1
  authorisation remain.
- A1.7 `前置`: add `A1.0b`; it becomes A1.6 + A1.0b (+ ADR-056).
- All other A1.2–A1.6 inter-stage dependencies and acceptance conditions
  remain as written.

## 5. Proposed replacement: §11 blockers

Replace this row:

```text
| **阻断（验收）** | A0.4.11/12 测试未执行 | A1.0 必须先冻结基线 |
```

with:

```text
| **阻断（验收，A1.0b）** | 正式 80 core 测试资产尚未实施或执行；正式计划新增的测试同样只有经批准才计入 | 阻断 A1.0b 和 A1.7；不是 A1.0a 的失败条件，也不进入 A1.0a 的测试分母 |
| **阻断（验收，A1.0a）** | 当前 M1.1 基线不可复现、未记录，或存在未分类失败、未处置 new regression、环境不一致、未依规接受的 known-failure | 阻断 A1.0a 阶段验收和 A1.1；按 §8.2.1 处理 |
```

The rest of §11 (ADR gates, E-10 for A1.2/A1.8, Owner data, handles, etc.)
keeps its existing text and stage assignment.
Old-59 gaps (`G7-12`, tokenizer T5/T7) and possible supplements are not
A1.0b hard blockers under R4; they remain separate Human decisions in §8.

## 6. Other cross-references to update if approved

| Original clause | Change proposed in this candidate |
| --- | --- |
| §0 summary and §2 dependency diagram: single `A1.0 → … → A1.7` | Insert A1.0a at the start; insert A1.0b between A1.6 and A1.7; remove the implication that A0.4.11/12 block A1.0a |
| §8.2 A0.4.11/A0.4.12 "全绿" rows | Scope them to A1.0b; A1.0a uses §8.2.1 and records missing assets as NOT PRESENT |
| §8.2 all nine standards | Preserve every row: six retained verbatim and three modified without deletion in §8.2.4; the full pass/fail evidence table is retained |
| §8.3 heading, old 5/14 file counts, and "A1.0 record requirements" | Rename to A1.0a; use the current 7/15/3 inventory in §4.1; retain 110/73 only as older A0.4 history; state 22F/5P with its 2026-12-15 latest-record and 2026-12-13 HEAD-bearing baseline provenance in §4.2; add separate A1.0b evidence requirements in §8.2.3 |
| §10 A1.1 "前置" and "依赖" fields mentioning A1.0 | Change to A1.0a; leave ADR/authorisation conditions unchanged |
| §10 A1.7 only depends on A1.6 | Add A1.0b and restate the exact dependency chain |
| §11 A0.4.11/12 blocking row | Replace with the A1.0b-only blocking row shown above |
| §0 line about remaining blockers listing A0.4.11/12 generally | Keep as a later-stage blocker; state explicitly that it does not block A1.0a |
| Historical revision logs, §1.6 decision history, and references to prior A1.0 reports | Preserve verbatim; they are historical evidence, not operative gate text |

The following remain unchanged: §8.1 ID counts (80 unique core; 134 unique
total), §9 ADR stage gates, all A1.1–A1.6 capability scopes, all A1-G1..G7
definitions, the 18 frozen design files, any ADR status, and any Gate state.

## 7. 80 Core ID-to-stage suggestion matrix — review only

This matrix is supplied for Human review. It is **not** an approved stage
allocation, **not** part of the effective dependency text, and creates no new
A1.1 entry condition. It does not replace the existing §10 stage rows.

### 7.1 Basis labels

- **正式依据** — the original plan's §10 stage text directly names the IDs
  (or, where stated, the group as a group-level assignment). A group-level
  assignment does not approve a field-level assignment.
- **建议** — a design inference from the stage capability and the stage where
  the relevant table is created; it is not an approved per-ID assignment.
- **待 Human 决策** — the stage or classification cannot be settled by the
  existing plan text.

### 7.2 Suggested allocation covering all 80 IDs

| IDs | Count | Suggested stage | Grade and basis |
| --- | ---: | --- | --- |
| `S-01..S-06` | 6 | A1.2 | **建议**：MSP/source precheck and backup admission design; §10 does not name S IDs in a stage test row. |
| `R-01..R-10` | 10 | A1.1 | **正式依据**：§10 A1.1 test row names `R-01..R-10`. |
| `LL-01..LL-08` | 8 | A1.2 (basic) | **正式依据**：§10 A1.2 test row names `LL-01..LL-08` basics. WP1 separately records the LL8/065 timing as unresolved; moving any LL item to A1.1 remains a Human decision, not part of this proposal. |
| `G7-01..G7-09` | 9 | A1.4 | **正式依据（组级）**：§10 A1.4 test row says `G7`; these fields belong to the 0002b tables. The field-level split below is R4's suggestion. |
| `G7-18..G7-20` | 3 | A1.3 | **建议**：these fields are on approvals/idempotency tables rebuilt by 0002a/A1.3. This differs from the coarse group-level “G7 at A1.4” row and needs Human confirmation. |
| `G7-21..G7-25` | 5 | A1.5 | **建议**：these fields belong to 0002c system tables. |
| `G7-10..G7-17` | 8 | A1.6 | **建议**：these fields belong to the 0002d capability tables. |
| `TK-01..TK-12` | 12 | A1.1 | **正式依据**：§10 A1.1 test row names `TK-01..TK-12`. |
| `C-01..C-14` | 14 | A1.6 | **建议**：A1.6's objective includes the token state machine and 0002d creates `capability_confirm_tokens`; §10 does not name the C IDs directly. |
| `HJ-01..HJ-04` | 4 | A1.2 | **建议**：hot-journal checks align with MSP/side-file work; §10 does not name HJ IDs in a stage test row. |
| `HJ-05` | 1 | A1.2 candidate | **待 Human 决策**：design-check versus ordinary behavioural test remains unresolved; it must not be treated as an ordinary test by default. |
| **Total** | **80** |  | **All IDs covered; no unassigned ID.** |

The G7 split above is a **suggestion** based on table creation stages
(`0002a` approvals/idempotency, `0002b` core, `0002c` system, `0002d`
capability). The existing §10 only names the group-level `G7` test row under
A1.4; it does not provide a per-field schedule. The proposed split is not
therefore an approved requirement, and the apparent mismatch between the
coarse A1.4 row and later-table fields is left for Human confirmation.
The `正式依据（组级）` label only records the original group-level `G7` row;
it is not a field-level approval of G7-01..G7-09 or any other G7 field.

The previously prepared `A1_0_TEST_ASSET_RECONSTRUCTION_PLAN.md` stage map
is not approved. It contributed design input only; no proposal in that file
is adopted as a formal requirement by this matrix.

## 8. Human decisions still required

### 8.1 Already decided — not reopened

Human already decided on 2026-12-14 to **ACCEPT** the existing A1.0a
known-failure baseline and define it as `BASELINE COMPLETE`, with
`TEST PASS = NO`, `A1.0 Gate PASS = NO`, A0.4.11/A0.4.12 = NOT PRESENT,
80 core = 0/80, and A1/A1.1 NOT AUTHORIZED. R4 restates that record; it
does not ask Human to decide the existing baseline again, does not rewrite
the record, and does not extend that acceptance to other failures.

### 8.2 Still requiring Human decision

1. **Approve or reject R4** as the basis for a formal A1 plan revision.
   Approval must determine the official plan version and any Manifest or
   process handling through the authorised version-governance route. This
   candidate is not effective by itself.
2. **Whether to adopt the general acceptance boundary in §8.2.1 for future
   known-failure baselines.** This is distinct from the already accepted
   existing baseline.
3. **Old-59 gaps and possible supplements:** decide whether `G7-12`
   full-scan/`assigned_by`, tokenizer T5, tokenizer T7, and any supplemental
   IDs become formal targets; decide `HJ-05`'s classification. None is an
   A1.0b hard condition in R4.
4. **The 80-ID stage suggestion matrix in §7:** approve, amend, or reject it.
   Whether the matrix must be approved as a new A1.1 entry requirement is a
   separate new governance proposal; R4 does not add that blockade.
5. **A1-G1..A1-G7 and applicable ADR conditions remain independent and
   unchanged.** Their satisfaction remains their own decision/evidence
   matter; this candidate neither satisfies nor waives them.

## 9. Revision record

| Revision | Date | Basis | Summary |
| --- | --- | --- | --- |
| R1 | 2026-12-15 | Draft based on A1 plan 0.4.4 | Initial candidate; SHA-256 `f547d6d97835eb425c7455ed7d210345ba03edec0d122d5cd6c9ed9522c235d1` |
| R2 | 2026-12-15 | R1 Human consistency review | Bounded accepted-known-failure conditions and kept the existing Human decision; removed re-decision; restricted A1.0b to formal 80 core and left old gaps pending; added a complete non-binding ID-to-stage suggestion matrix and removed the ungrounded A1.1 prerequisite; corrected the current test inventory; separated TEST PASS, contract, baseline, stage, Gate and authorisation terms; referenced all A1-G1..A1-G7 |
| R3 | 2026-12-15 | Final R2 read-only verification | Restored the complete original §8.2 with a nine-row disposition (six verbatim, three clarified, none deleted); defined HJ-05 ordinary-test and DESIGN-CHECK acceptance paths; clarified A1.0b formal scope and non-preconditions; removed the old “59/80” wording; specified Human/authorized-governance acceptance authority and record fields for new failures; corrected 22F/5P date/HEAD provenance; unified the matrix’s “正式依据” label and kept group-level G7 basis distinct from field-level approval |
| R4 | 2026-12-15 | R3 E-10 cross-reference review | Replaced the standalone-candidate E-10 bare `§7.2` reference with an explicit citation to formal A1 plan 0.4.4 §7.2「完整 E-10（A1.8，未执行）」E10-01..E10-10; no E-10 criterion or other acceptance standard changed |

## 10. Review boundary

- R4 modifies only this candidate file from R3 (the E-10 cross-reference and
  version/revision metadata); no original plan, Gate, ADR, Manifest, source,
  test, DB, Migration, or authorisation state was changed by this revision.
- This file is a candidate and **not an approved plan**.
- No A1.0a PASS, A1.0b PASS, A1.1 authorisation, or A1 implementation
  authorisation is asserted.
