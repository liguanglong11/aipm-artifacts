# A1 Implementation Plan v0.4.5 — Doctor-Lock Alignment Candidate

> **REVIEW CANDIDATE — NOT LANDED — NOT EFFECTIVE**

| Field | Value |
| --- | --- |
| Candidate ID | `A1.2-NA-A1PLAN-01` |
| Proposed successor | `0.4.6-review-candidate` (not assigned) |
| Status | **REVIEW CANDIDATE / NOT ACCEPTED / NOT EFFECTIVE** |
| Date | 2026-12-16 (Asia/Shanghai) |
| Base | `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` v0.4.5, SHA-256 `319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500` |
| Aligned authority | ADR-064 D16; ADR-065 v0.3.0 accepted design decision 2026-12-16; `ISO-1.0.2-DOCTOR-LOCK-ERRATA-01` accepted design decision 2026-12-16 |

This is a formal erratum proposal for Plan v0.4.5, not a replacement copy of the
full 1,148-line plan. Applying the two exact substitutions below produces the
proposed 0.4.6 review candidate. No part of the accepted 0.4.5 baseline is
edited by this task, and no 0.4.6 document is effective.

The exact unified diff is
`docs/reviews/A1_PLAN_0_4_5_DOCTOR_LOCK_ALIGNMENT_CANDIDATE_20261216.diff`.

## 1. P-01 — §4.3 behavior (line 320)

Before:

> - `doctor` 只读、不取锁、不修复、不服务。

After:

> - `doctor` 不修复、不服务。`doctor --env`（纯环境/配置检查，不访问数据库）不取数据库锁；`doctor --db`（任何实际读取数据库的 doctor 检查，包括 `doctor --read-only`）必须在打开 SQLite 连接前取得适用的 AIPM 数据库应用层锁，只读不豁免。未取得锁时不得访问数据库；其输出不得作为 Gate、备份、Migration 或恢复依据，并必须标注为非权威诊断。

This uses the accepted D16 distinction and the same `doctor --env` /
`doctor --db` boundary as ADR-065 v0.3.0 and ISOLATION 1.0.3 candidate. It
does not create a new doctor command or lock type.

## 2. P-02 — §6.1 current ISOLATION reference (line 462)

Before:

> 4. 句柄 Gate 的候选算法、工具与 H-1…H-7 要求见 `ISOLATION_AND_LOCK_SPEC` 1.0.2 §4；

After:

> 4. 句柄 Gate 的候选算法、工具与 H-1…H-7 要求见 `ISOLATION_AND_LOCK_SPEC` 1.0.3-review-candidate §4；

This is a cross-reference update only, to point at the proposed successor
whose §4 text is unchanged from 1.0.2. Historical change-log mentions of
1.0.2 remain historical and are not edited.

## 3. Explicit no-change boundary

No other Plan clause changes. In particular, this candidate preserves:

- all A1 stage order, goals, scopes, dependencies, and approval rows;
- the A1.2 admission requirements in §10, including `BK-01..BK-06`,
  `LL-01..LL-08` basics, and the §6.1 evidence fields;
- all Gate conditions, authorization boundaries, STOP conditions, rollback
  rules, and the H-1..H-7 OPEN status;
- the A1.1 accepted baseline and its records;
- all test IDs and counts;
- Appendix A's non-binding status — no S/HJ suggestion becomes mandatory.

## 4. Decision requested

Human and independent review should accept, reject, or amend this Plan erratum
candidate separately from the ISOLATION/STARTUP candidates. Until then the
base remains v0.4.5, and the proposed 0.4.6-review-candidate is not effective.
This candidate grants no A1.2 authorization and changes no Gate result.
