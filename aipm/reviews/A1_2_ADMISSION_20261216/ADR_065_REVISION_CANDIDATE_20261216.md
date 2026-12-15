# ADR-M2-065 — Reconstruction Revision Candidate (v0.3.0-review-candidate)

> **REVIEW CANDIDATE ONLY — NOT ACCEPTED, NOT LANDED, NOT EFFECTIVE.**
> The accepted deferred source remains
> `docs/adr/ADR-M2-065.md` v0.2.1, SHA-256
> `2d6de66e62d45c449ae71cb745290ad66b786210ee1ca891d95a2fb80a243b6e`,
> Candidate / NOT ACCEPTED / DEFERRED.
> This file is a proposed change for Human decision. It is not an ADR
> acceptance, is not an implementation authorization, and changes no
> frozen specification.

Date: 2026-12-16 (Asia/Shanghai)

| Field | Value |
| --- | --- |
| Candidate | ADR-M2-065 v0.3.0-review-candidate |
| Base object | ADR-M2-065 v0.2.1, `2d6de66e…b6e` |
| Proposed status | Candidate / NOT ACCEPTED; DEFERRED continues |
| Reconciliation source | `docs/reviews/ADR_065_DOCTOR_LOCK_RECONCILIATION_PROPOSAL.md`, SHA-256 `9e096b0f…089f` |
| Accepted policy source | ADR-064 final revised candidate D16, SHA-256 `22d680e9…456f` |

## Proposed changes

### C-1 — Replace the blanket doctor-lock statement

In ADR-M2-065 v0.2.1 §8 (`Decision`), replace:

> `doctor` 不取锁；旧 CLI（M1.1）不取锁，**锁不能阻止它**；只能包移除+维护窗口。

with:

> **doctor 分类**：
> - `doctor --env`（纯环境/配置检查，不访问数据库）：不获取数据库锁。
> - `doctor --db`（任何实际读取数据库的检查）：必须在打开 SQLite 连接前
>   获取适用的 AIPM 数据库应用层锁；只读连接不构成豁免。
> - 若 doctor 不获取锁，则不得访问数据库；其输出不得作为 Gate、备份、
>   Migration 或恢复的依据，并必须标注为非权威诊断。
>
> 旧 CLI（M1.1）不取锁，**锁不能阻止它**；只能包移除+维护窗口。
> 备份、Migration、恢复和普通 DB 操作仍按本 ADR 及正式锁规范执行。
> ADR-064 只提供 `lock_path`，不定义锁顺序。

This is the recommendation in the doctor-lock reconciliation proposal. It
removes the conflict with accepted ADR-064 D16 (pure-environment doctor
does not lock; any doctor that actually reads DB must lock; read-only is
not exempt). It adds no exemption and does not change the legacy→db order.

### C-2 — Disambiguate H1 from the handle-gate item H-1

Where v0.2.1 §8 says “H1 已接受”, clarify:

> “H1”（无连字符）是此前有来源确认的 release-then-acquire 治理方向，
> 不是 ADR-065 文本接受，也不是 H-1 句柄 Gate 已获批准。H-1…H-7 仍全部
> OPEN，未获正式批准前句柄 Gate 保持条件性 BLOCKED。

This is a clarification of the existing H-1..H-7 OPEN state in v0.2.1,
not approval of any item.

### C-3 — Scope-handoff wording

No policy change. The existing statements that the release-then-acquire
handoff is non-atomic and that old CLI cannot be blocked by an advisory lock
stay unchanged.

### C-4 — Version reference sync

Change the source-traceability row for A1 Plan from `0.4.3` to the current
`0.4.5` (SHA-256
`319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500`).
This is a version citation update only; no technical requirement changes.

Add to the revision history:

> `0.3.0-review-candidate | 2026-12-16 | Doctor-lock D16 reconciliation,
> H1/H-1 clarification, source-version sync; review candidate only.`

## Required companion change (not made here)

`ISOLATION_AND_LOCK_SPEC` 1.0.2 §2 line 43 also says `doctor 不取锁`.
Any adoption of this candidate requires a separate formal specification
errata matching C-1, with its own Human decision. This candidate neither
modifies nor silently overrides that frozen specification.

## What this candidate does not change

- H-1..H-7 remain OPEN; no handle exemption is created.
- The legacy→db lock order, ISO-1..ISO-8, OP-0..OP-7, H-1..H-7, failure
  branches F1–F9, old-CLI residual, non-atomic handoff, WAL backup
  boundary, and all other v0.2.1 decisions remain otherwise unchanged.
- A1.2 is **not** admitted or authorized by this candidate.
- No ADR status changes on filing this candidate.

## Decision requested from Human

Accept this candidate as the basis for a revised ADR-065, reject it, or
direct a further candidate. Until a separate recorded decision:
**ADR-M2-065 remains v0.2.1, Candidate / NOT ACCEPTED / DEFERRED.**
