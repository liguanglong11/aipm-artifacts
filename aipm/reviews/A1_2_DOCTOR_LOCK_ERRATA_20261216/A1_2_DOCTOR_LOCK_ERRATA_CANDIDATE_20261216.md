# ISOLATION_AND_LOCK_SPEC 1.0.2 — Doctor-Lock Companion Errata Candidate

| Field | Value |
| --- | --- |
| Errata candidate ID | `ISO-1.0.2-DOCTOR-LOCK-ERRATA-01` |
| Candidate revision | `1.0.3-review-candidate` (proposed successor; not assigned) |
| Status | **REVIEW CANDIDATE / NOT ACCEPTED — not effective** |
| Date | 2026-12-16 (Asia/Shanghai) |
| Base document | `docs/ISOLATION_AND_LOCK_SPEC.md`, version **1.0.2**, SHA-256 `8fa2f36d1426ce2032a377a1ea124eb317eff61a772c0c59aa35bd548f9850da` |
| Companion candidate | ADR-M2-065 v0.3.0 review candidate, SHA-256 `59a6128e19b19d45592309c01edfaebd5f189e786830e5e115f8381ef75afde3` |
| Accepted policy source | ADR-064 D16, `docs/reviews/ADR_064_FINAL_REVISED_CANDIDATE.md`, SHA-256 `22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f`, lines 252–257 |

This is a review-only errata candidate. It does **not** accept or land ADR-065
v0.3.0, does not accept or land this errata, does not modify the accepted
original ISOLATION 1.0.2 document, and does not authorize A1.2 or lock
implementation.

## 1. Single clause to correct

The conflict is in `docs/ISOLATION_AND_LOCK_SPEC.md` §2 line 43. That string
occurs exactly once in the document:

> `doctor` 不取锁。

It conflicts with the Human-approved ADR-064 D16 policy:

> 不访问 DB 的纯环境 doctor 不取 DB 锁。
> 任何实际读取 DB 的 doctor 必须取 DB 应用层锁；只读不豁免。
> ADR-064 不定义锁顺序；ADR-065 的 doctor 条款必须修订以消除冲突。

### Exact replacement wording

Replace the single line-43 bullet with:

```markdown
- **doctor 锁边界**：
  - `doctor --env`（纯环境/配置检查，不访问数据库）：不获取数据库锁。
  - `doctor --db`（任何实际读取数据库的检查）：必须在打开 SQLite 连接前
    获取适用的 AIPM 数据库应用层锁；只读连接不构成豁免。
  - 若 doctor 不获取锁，则不得访问数据库；其输出不得作为 Gate、备份、
    Migration 或恢复的依据，并必须标注为非权威诊断。
- 备份、Migration、恢复和普通 DB 操作仍按本 ADR 及正式锁规范执行。
  ADR-064 只提供 `lock_path`，不定义锁顺序。
```

The doctor-classification wording is identical to ADR-M2-065 v0.3.0 review
candidate C-1, with C-1's two non-doctor restatement sentences included.
The separate old-CLI sentence already at line 44 is retained rather than
duplicated. No other word in ISOLATION 1.0.2 is changed. In particular, the next bullet
“旧 CLI（M1.1）不取锁…” remains unchanged, as do the legacy→db order,
ISO-1..ISO-8, OP-0..OP-7, H-1..H-7, failure branches F1..F9, Resolver
provisions, and all other lock requirements.

The exact machine-readable before/after and unified diff is in
`docs/reviews/A1_2_DOCTOR_LOCK_ERRATA_BEFORE_AFTER_20261216.diff`.

## 2. Effect and version determination

**A standalone errata sheet is sufficient as the complete substantive
textual remedy, but it is not sufficient by itself to become normative.**

The frozen Manifest 1.2.7 records ISOLATION 1.0.2 at the exact SHA-256 above
(#12). Editing that file in place would invalidate its freeze hash and the
18/18 check. Therefore, after an authorized Human decision, the change must
be published as a new version of the underlying specification (proposed
label: **1.0.3**, with this single clause change) and the governing
Manifest/change record must be updated through the existing formal-change
process. That publication and Manifest update are **not** part of this
candidate and no new version has been assigned.

The substantive change is narrow and errata-like: it replaces one conflicting
doctor sentence with the already-approved D16 boundary. It is not an
architecture revision, does not add a new lock type, and does not change the
fixed legacy→db order.

## 3. Why this is the only ISOLATION clause changed

The errata corrects only the doctor statement. It does not:

- modify DB path resolution, symlink, URI, memory, or `lock_path` rules;
- alter ADR-064 D16's statement that SQLite locks and application locks are
  distinct and neither substitutes for the other;
- alter §1..§9 lock sequencing, hold/release timing, handoff, handle Gate,
  old-CLI residual, failure branches, or evidence boundaries;
- alter `Settings.db_path`, Resolver, or any accepted A1.1 implementation;
- authorize any implementation or change any Gate requirement.

## 4. Required Human decisions

1. Decide whether to accept ADR-M2-065 v0.3.0 review candidate (separate
   candidate; this errata does not accept it).
2. Decide whether to accept this errata wording and authorize production of
   the successor ISOLATION version and its Manifest/change-record updates.
3. Decide the remaining unresolved doctor-lock references in other governing
   documents (see the impact and traceability documents); this erratum does
   not silently amend them.

Until a recorded Human decision: **ADR-065 v0.2.1 remains the deferred
Candidate; ADR-065 v0.3.0 and this errata remain review candidates only;
ISOLATION 1.0.2 remains unchanged.**
