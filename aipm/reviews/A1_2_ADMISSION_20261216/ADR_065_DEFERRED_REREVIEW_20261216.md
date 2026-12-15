# ADR-M2-065 v0.2.1 — Deferred ADR Re-review

Date: 2026-12-16 (Asia/Shanghai)

**Review status: CANDIDATE FOR HUMAN DECISION — the ADR is not accepted and
is not modified by this document.**

## 1. Exact object and historical deferral

| Field | Value |
| --- | --- |
| Title | ADR-M2-065 — 旧锁过渡与离线迁移协议 |
| Exact deferred version | **0.2.1** |
| File | `docs/adr/ADR-M2-065.md` |
| SHA-256 (recomputed) | `2d6de66e62d45c449ae71cb745290ad66b786210ee1ca891d95a2fb80a243b6e` |
| Decision status / acceptance | **Reconstructed Draft / Candidate / NOT ACCEPTED** |
| Historical original | MISSING (the deferred object is the reconstructed draft) |
| Deferral authority | Human, 2026-12-15, `docs/A1_G3_REMAINING_ADR_DEFERRED_HUMAN_DECISION_RECORD_20261215.md` (SHA-256 `e5c3c71685cd02fae47d27d405f8fa0300ee6e999b13544449265767d886c3f5`), lines 118–127 |

The deferral record's exact terms for this ADR:

- Stage: **A1.2 准入前**.
- Re-review condition: **before A1.2, after the handle-gate prerequisites
  and old-CLI residual risk are explicitly accepted**.
- Dependencies: ADR-M2-064, 059, 057, 061.
- Unresolved risks: **H-1…H-7 are all OPEN**; old CLI ignores advisory
  locks; release-then-acquire handoff is intentionally non-atomic;
  stop/scan tools and recovery paths remain unverified.

The deferral record states **DEFERRED ≠ ACCEPTED** and that all source
files remain Candidate / NOT ACCEPTED (lines 140–152).

## 2. What the accepted A1.1 baseline covers

A1.1 accepted candidate `60b8af773db9bb219df82494e69d45b68912a092` (record
head `a88c582f5b48f7e21623cc2923d13bc30811a4aa`) supplies the Resolver,
including `lock_path` derived from the same `ResolvedDatabase` as the DB
path. It does **not** implement:

- legacy→db dual-lock acquisition or release;
- the LL-01..08 tests or any operational double-lock evidence;
- OP-0..OP-7, ISO-1..ISO-8, maintenance-window/handle-Gate implementation;
- migration-runner lock holding or handoff.

The A1.1 report explicitly places LL-01..LL-08 / the double-lock protocol
in A1.2. No A1.2 authorization exists in this task. The conditional
“ADR-065 may be reviewed with 064” earlier proposal is not an ADR acceptance
and does not turn any of these into completed evidence.

## 3. New blocking finding: doctor-lock contradiction remains

ADR-064's approved boundary D16 says:

> AIPM 数据库访问必须先遵守应用层锁协议，再建立 SQLite 连接。
> …不访问 DB 的纯环境 doctor 不取 DB 锁。
> 任何实际读取 DB 的 doctor 必须取 DB 应用层锁；只读不豁免。
> ADR-064 不定义锁顺序；ADR-065 的 doctor 条款必须修订以消除冲突。

Source: `docs/reviews/ADR_064_FINAL_REVISED_CANDIDATE.md`, lines 252–257
(SHA-256 `22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f`).

ADR-M2-065 v0.2.1 line 32 still says:

> `doctor` 不取锁；旧 CLI（M1.1）不取锁……

ISOLATION_AND_LOCK_SPEC 1.0.2 §2 line 43 says the same. This is a substantive
conflict, not a wording preference. A1.1 did not modify either accepted
normative text, and no errata is present in the repository.

The reconciliation proposal
`docs/reviews/ADR_065_DOCTOR_LOCK_RECONCILIATION_PROPOSAL.md` (SHA-256
`9e096b0f6cfb5ddc2773c6e9f18daca91e0040e5c1497ce1dd44ce64d41f089f`)
identifies the conflict and proposes the minimal doctor-classification text
used in the attached v0.3.0 review candidate. The proposal is not accepted
and does not change the frozen ISOLATION text.

## 4. Other unresolved dependencies and evidence

- **H-1..H-7** are all OPEN; the handle capability is BLOCKED. H-1 (handle
  and expected-process rule approval) and H-7 (self-handle rule) require
  formal Human approval; H-2..H-6 require actual capability/coverage
  verification. No evidence exists.
- **H1 vs H-1:** “H1” without hyphen is the previously confirmed
  release-then-acquire governance direction; it is not approval of the
  handle Gate (H-1) or of the ADR text. This naming ambiguity should be
  clarified.
- **Old CLI residual:** advisory locks cannot stop the old CLI; the plan
  requires package removal + maintenance window + operator confirmation.
  This residual has not been explicitly accepted for A1.2.
- **Handoff:** release-then-acquire is intentionally non-atomic; the
  compensating operational controls remain requirements.
- **Recovery and evidence:** Migration/ISO-8/handoff failure recovery and
  the A1.2 evidence format remain OPEN in ISOLATION §9.
- **Dependencies:** ADR-059 is also still DEFERRED; ADR-057/061/064 belong to
  the accepted A1.1 preconditions.

## 5. Proposed disposition

**NEEDS A RECONSTRUCTED REVISION CANDIDATE — ADR-065 v0.2.1 must not be
accepted unchanged. It remains DEFERRED.**

The candidate in
`docs/reviews/ADR_065_REVISION_CANDIDATE_20261216.md` proposes only the
doctor-lock correction, the H1/H-1 clarification and source-version sync.
It is explicitly a review candidate only. Even if Human accepts a revised
ADR, H-1..H-7 and the other evidence obligations remain required and are
not satisfied by this review.
