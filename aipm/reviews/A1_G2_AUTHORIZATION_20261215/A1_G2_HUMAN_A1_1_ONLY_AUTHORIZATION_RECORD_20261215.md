# AIPM A1-G2 — Human A1.1-Only Implementation Authorization Record

| 字段 | 值 |
| --- | --- |
| Record type | Human Governance Decision Record — A1-G2 implementation authorization |
| Deciding authority | Human |
| Decision date | 2026-12-15（Asia/Shanghai） |
| Formal record date | 2026-12-15（Asia/Shanghai） |
| Decision status | **HUMAN AUTHORIZATION — FORMALLY RECORDED** |
| Authorization status | **APPROVED** |
| Authorized scope | **A1.1 ONLY** |
| Governing plan | A1 Implementation Plan v0.4.5 |
| Plan SHA-256 | `319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500` |
| A1-G2 determination | **PASS — SATISFIED** |
| Evidence | Human's explicit reply **“授权”** in the 2026-12-15 ChatGPT conversation, read in the supplied A1.1-only context below |

## 1. Human decision and original evidence

The Human made an explicit authorization decision on 2026-12-15 in a ChatGPT
conversation. The decision is recorded here as **APPROVED**, with
**A1.1 ONLY** scope.

The original evidence is the Human's explicit reply **“授权”** together with
the context reproduced in §2. No additional signature, personal identity,
condition, fingerprint, or attestation has been invented for this record.
The original conversation is not rewritten here.

This record is the formal registration of the decision, prepared after the
decision. It does not make the decision; it records it.

## 2. Human decision as supplied

> 授权状态：APPROVED
>
> 授权范围：A1.1 ONLY
>
> 依据：A1 Plan v0.4.5
>
> 仅授权 A1.1。
>
> 不允许真实数据库变更或迁移。
>
> 不允许创建或修改 0002 系列表结构。
>
> 不自动授权 A1.2–A1.8。
>
> 后续阶段必须分别满足各自前置条件并取得相应授权。

The context of the reply **“授权”** is the Human authorization scope stated
above. The record preserves that scope and does not enlarge it.

## 3. A1-G2 Gate determination

`docs/M2_1_FORMAL_DESIGN_FREEZE_RECORD.md` §6 (line 106) defines A1-G2 as:

> **明确授权**：用户/治理方对 A1 的书面或显式授权；
> 本冻结记录**不构成**该授权。

Before this record, A1-G2 was **FAIL — NOT SATISFIED** because no explicit
Human/governance authorization was recorded. The prior
`docs/A1_G2_HUMAN_GOVERNANCE_DECISION_RECORD.md` confirmed the Gate definition
and expressly did not itself grant authorization.

This record supplies the missing explicit authorization for **A1.1 only**.
A1-G2 is therefore:

```text
A1-G2 = PASS — SATISFIED
Basis: explicit Human authorization dated 2026-12-15, scope A1.1 ONLY.
```

This is not a retroactive validation of the historical, unsupported
`A1-G2 PASS` statements. It is a new and separate Human authorization
decision. No other Gate is satisfied by this record.

## 4. Scope and status boundaries

```text
A1-G2 = PASS
A1.1 implementation authorization = GRANTED — A1.1 ONLY
A1.2 through A1.8 = NOT AUTHORIZED
A1-G5 = NOT VERIFIED (remains a separate Gate condition)
A1 Gate = NOT PASSED
A1.1 execution = NOT STARTED; subject to the remaining applicable Gates,
                   including A1-G5, and all A1.1 preconditions
```

The authorization covers **A1.1 Foundation only**, under A1 Plan v0.4.5.
A1.1 is a no-database-change stage:

| Field | Boundary |
| --- | --- |
| Objective | Resolver, Manifest/fingerprint, Tokenizer, migration-runner skeleton, test fixtures |
| Preconditions | A1.0a; ADR-052/057/061/062/064 accepted; A1 authorization; all applicable A1 Gate conditions |
| Scope | `schema/**`, `aipm_engine/db/**`, tests |
| Explicit exclusion | **No 0002 database schema is created; no DB change** |
| Tests | CI-1..7; TK-01..12; R-01..10; Manifest 18/18 |
| Rollback | Code revert; no DB |
| Approval | Stage acceptance |

The following remain prohibited without separate authorization:

- starting or implementing A1.2–A1.8;
- any real database change or migration;
- creating or modifying 0002-series tables;
- treating this A1-G2 authorization as authorizing later stages;
- executing A1.1 before its remaining preconditions and Gates are satisfied.

No implementation, database migration, Landing, or A1.1 start was performed
while preparing this record.

## 5. Relationship to prior records and frozen documents

- `docs/A1_G2_HUMAN_GOVERNANCE_DECISION_RECORD.md` remains unchanged and
  continues to preserve the prior gate-definition decision and the rejection
  of the historical unsupported PASS. It did not grant authorization.
- `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` v0.4.5 is not edited. Its status
  block reflects the state before this later authorization decision.
- No M2.1 Freeze Record, Manifest, ADR, or other frozen governance file is
  modified.
- No ADR-059 or ADR-065 disposition is changed.
- This record is an addition to the governance record, limited to the
  A1-G2/A1.1-only authorization stated above.

## 6. Record references

| Reference | SHA-256 / identification |
| --- | --- |
| A1 Implementation Plan v0.4.5 | `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` / `319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500` |
| Formal Freeze Record | `docs/M2_1_FORMAL_DESIGN_FREEZE_RECORD.md` / `13a4b19ec17d9785731966418e7d0a21fea137a75870f0f16101c97b7985b076` |
| Prior G2 gate-definition decision | `docs/A1_G2_HUMAN_GOVERNANCE_DECISION_RECORD.md` / `81842dcbfd0e80aadba09973254935c90760e315443747cc4d69edc56741000b` |

**Decision recorded:** A1-G2 PASS — A1.1 ONLY, 2026-12-15.

**A1.2–A1.8 remain NOT AUTHORIZED. A1-G5 remains NOT VERIFIED. A1.1 is not
started.**
