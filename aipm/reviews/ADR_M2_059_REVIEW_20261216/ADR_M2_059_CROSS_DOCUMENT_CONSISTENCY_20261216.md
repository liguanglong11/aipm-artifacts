# ADR-M2-059 — Cross-Document Consistency Review

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

## 1. Documents compared

| Document | Exact state used | SHA-256 |
| --- | --- | --- |
| ADR-M2-059 | v0.2.1, Candidate / NOT ACCEPTED / DEFERRED | `d521ca0c3dfb0f0763a2bc794aa84ac371d1cf7b268e3bfbe775518f0c816268` |
| ADR-064 D16 policy text | final revised candidate, HUMAN APPROVED D16 | `22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f` |
| ADR-M2-065 | accepted design content v0.3.0 (review candidate; not landed); base file still v0.2.1 | `59a6128e19b19d45592309c01edfaebd5f189e786830e5e115f8381ef75afde3`; base `2d6de66e…43b6e` |
| ISOLATION | formal 1.0.2 plus accepted doctor-lock errata design (not landed) | `8fa2f36d…850da` |
| ISOLATION 1.0.3 candidate | review candidate only, not effective | `93e48e16…5022` |
| STARTUP_GATE_SPEC | 1.0.0; its reviewed 1.0.1 candidate is not effective | `46f139b4…01958` |
| A1 Plan | v0.4.5 effective text; reviewed alignment candidate is not landed | `319de008…190500` |
| WAL_BACKUP_SPEC | 1.0.0 | `0dbf67a1a63d94b2f47ef769e33666316bd4060b6e7667e2191a1020137fc38d` |
| MIGRATION_ARCHITECTURE_SPEC | 1.0.1 (the S2–S5 boundary used by ADR-059) | `924ba0fa2f69e76f2eb9ba53c3f697cf9bd246022de37d7b5feb61bcf2907fee` |

The 2026-12-16 design decisions are **accepted design content**, not a
change to the effective baseline files. The still-unlanded review
candidates (ISOLATION 1.0.3, STARTUP_GATE 1.0.1, Plan alignment, Manifest
1.2.8) are not cited as effective.

## 2. Consistency matrix

| Relationship | Finding | Severity / consequence |
| --- | --- | --- |
| ADR-059 ↔ ADR-064 D16 | ADR-059 §13 line66 requires backup/restore tools to use the same `ResolvedDatabase` path/lock object. D16 requires application-layer lock before DB access and says ADR-064 does not define order. No direct conflict. D04/D05/D08/D12/D19 supply path-identity and fail-closed protection. | **Consistent**. No new path or lock type is needed. |
| ADR-059 ↔ ADR-065 v0.3.0 accepted design | ADR-059 §14 names ADR-065 for lock/stop. The v0.3.0 accepted design fixes the doctor clause and preserves the legacy→db lock protocol. ADR-059 does not depend on or conflict with the doctor clause. | **No contradiction.** ADR-065 does not define a restore-specific lock sequence (gap remains). |
| ADR-059 ↔ ISOLATION 1.0.2 + accepted errata design | ADR-059's backup placement matches §1 OP-5B and §5; its `A1.3-PROD-BACKUP` / ISO-6 separation matches §5. The errata touches §2 doctor only and does not affect ADR-059's cited §1/§3/§5. | **Consistent for cited clauses.** ISOLATION §9 lists recovery as OPEN, which corroborates the unresolved restore issues. |
| ADR-059 ↔ reviewed ISOLATION 1.0.3 candidate | 1.0.3 candidate changes only candidate metadata + the §2 doctor block, preserving §1/§3/§5. | **No conflict, but the candidate is not effective and cannot be used as current law.** It does not resolve ADR-059's gaps. |
| ADR-059 ↔ A1 Plan v0.4.5 | §10 line918 includes ADR-059 acceptance in A1.2 precondition; §7.1 defines BK-01..06 and A1.3-PROD-BACKUP boundaries; §3.5 gives allowed failure actions by state. **But ADR-059 lines 15, 74, 91 still cite A1 v0.4.3.** | **Stale source references — textual correction needed.** The relevant v0.4.5 clauses support ADR-059; Plan §3.5 does not define a restore failure mechanism and does not close the OPEN issue. |
| ADR-059 ↔ Plan alignment candidate (0.4.6) | Candidate alters only doctor sentence and its §6.1 ISOLATION reference; it is not landed. | **No conflict, no effect.** It neither blocks nor fixes ADR-059. |
| ADR-059 ↔ ADR-059 source basis (`WAL_BACKUP_SPEC` 1.0.0) | ADR-059 §8 repeats WAL §2 restore: `os.replace(snapshot, db)`, then verification; §13 line67 claims failure keeps original DB unchanged. WAL has no pre-restore checkpoint or rollback path. | **Direct unresolved contradiction between claimed guarantee and described procedure.** This is the substantive reason for Option B. |
| ADR-059 ↔ ADR-064 D16 lock boundary | D16 says backup/Migration/recovery follow ADR-065 and formal lock rules. ADR-059 uses “EX lock” for restore and says same Resolver. No source defines restore's exact lock set/order/hold/release. | **Gap, not contradiction:** record as OPEN, do not fill by inference. |
| ADR-059 ↔ A1.2 admission requirements | Plan v0.4.5 requires A1.1 + ADR-059/065 acceptance before A1.2. A1.1 is accepted; ADR-059 is not accepted; the alignment has not landed; H-1..H-7 remain OPEN. | **A1.2 is NOT READY / NOT AUTHORIZED.** |
| ADR-059 ↔ A1.1 accepted code | A1.1 provides Resolver/lock identity and transaction baseline. The local `migration_recovery.py` helper explicitly says it is not the A1.3-PROD-BACKUP/production protocol. | **No substitute evidence.** A1.1 acceptance does not resolve D-08. |

## 3. Can ADR-059 be accepted independently while the normative alignment candidates remain unlanded?

**Yes — design acceptance of ADR-059 can proceed independently**, because:

1. ADR-059 does not contain the doctor-lock clause and its cited ISOLATION
   §1/§3/§5 are unaffected by the accepted errata / 1.0.3 review candidate.
2. ADR-065 v0.3.0 content and the errata are already accepted design
   decisions; formal baseline landing is a separate governance step.
3. No ADR-059 requirement depends on STARTUP_GATE 1.0.1 or the Plan
   alignment candidate.

This independence does **not** mean v0.2.1 is acceptable. It still requires
the restoration-failure/lock/reporting corrections and source-reference
sync in this review's candidate. Nor does independent acceptance make
unlanded candidates effective: its source citations must remain to the
accepted current baseline (including corrected v0.4.5), not to hypothetical
successors.

## 4. Contradictions and unresolved dependencies

1. **Unsupported no-change guarantee:** ADR-059 §13 line67 vs its own
   `os.replace`-then-verify sequence and WAL §2 lines26–29. No pre-restore
   preservation or failure path exists.
2. **Restore lock lifecycle undefined:** ADR-059 §8 line29 uses only
   “EX 锁”; no exact lock set/order/hold/release is established in accepted
   sources for a restore operation.
3. **Restore reporting/evidence format OPEN:** ISOLATION §9 “A1.2 evidence
   format”; §6.1 fields are only for handle-Gate records; ADR-059 does not
   specify a restore report schema.
4. **Stale source references:** A1 v0.4.3 appears at ADR-059 lines 15, 74,
   91; current is v0.4.5.
5. **Separate blockers still open:** ADR-059 acceptance itself, H-1..H-7 and
   handle capability, ADR-065/errata alignment landings, the remaining A1.2
   prerequisites/tests, E-10 and A1.3-PROD-BACKUP. None is closed by this
   review.
