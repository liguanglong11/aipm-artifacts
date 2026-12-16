# ADR-M2-059 — Cross-Document Consistency Review (v0.3.1)

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

## 1. Documents compared

| Document | Exact state used | SHA-256 |
| --- | --- | --- |
| ADR-M2-059 v0.3.0 candidate | previous review candidate (immutable baseline for this revision) | `87d43bef1057c950417f79e29d5af2bbd2e635a02d98fb8cbba2b9b43027a724` |
| **ADR-M2-059 v0.3.1 candidate** | current review candidate | `323c320a28fc9becbc435844094a28ce89aa66290567326946079e1808754f62` |
| ADR-064 D16 policy text | final revised candidate, HUMAN APPROVED D16 | `22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f` |
| ADR-M2-065 | accepted design content v0.3.0; official base remains v0.2.1 | `59a6128e19b19d45592309c01edfaebd5f189e786830e5e115f8381ef75afde3` |
| ISOLATION | formal 1.0.2 plus accepted doctor-lock correction (not landed) | `8fa2f36d1426ce2032a377a1ea124eb317eff61a772c0c59aa35bd548f9850da` |
| ISOLATION 1.0.3 review candidate | review candidate only | `93e48e16fd8af45bac5eef78fa7db200e946fb021cf12b992cb5bc640f565022` |
| A1 Plan | effective v0.4.5 | `319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500` |
| PLAN 0.4.6 alignment candidate | review candidate only | `6256cb5bf066dbb55dbdb1be160fa41c03a34104f1c54a3274bc6912d2a91ad0` |
| WAL_BACKUP_SPEC | 1.0.0 | `0dbf67a1a63d94b2f47ef769e33666316bd4060b6e7667e2191a1020137fc38d` |
| MIGRATION_ARCHITECTURE_SPEC | 1.0.1 (S2–S5 boundary) | `924ba0fa2f69e76f2eb9ba53c3f697cf9bd246022de37d7b5feb61bcf2907fee` |
| Effective Manifest | 1.2.7 | `521eb175c489577940a1e228c12e9ca54c1cd259a5b451bf04e8403ae4c17590` |

The 2026-12-16 HD-02 decision is a direct Human requirement input recorded in
the review request. It is accepted design content for this candidate, not a
change to the effective baseline files. The alignment candidates are still
not landed.

## 2. Consistency matrix — v0.3.1

| Relationship | Finding | Consequence |
| --- | --- | --- |
| ADR-059 v0.3.1 ↔ confirmed HD-02 requirement | §8 and §13 now state the binding requirement: pre-restore original DB must be preserved and must not be permanently lost even after post-replacement validation failure or crash/interruption. The mechanism is explicitly OPEN (HD-02-M1..M6). Pre-replacement validation is before any destructive replacement. | **Requirement consistent; implementation design still open.** |
| v0.3.1 ↔ v0.3.0 | Only v0.3.0 references retained, new HD-02 requirement/boundary, version/revision fields and OPEN mechanism decisions. No new mechanism selected. | **Controlled candidate-to-candidate revision.** |
| v0.3.1 ↔ WAL_BACKUP_SPEC 1.0.0 | WAL §2 lines24–29 prescribes `os.replace(snapshot, db)` then validation and does not define pre-replacement validation or preservation of the old DB. v0.3.1 adds both as binding requirements and says current `os.replace` alone is not sufficient. | **Not a contradiction, but WAL is insufficient/requires companion correction (HD-02-M6).** Cannot claim current WAL satisfies HD-02. |
| v0.3.1 ↔ ADR-064 D16 | D16 requires application-layer locking before DB access, uses same identity/lock path, and defers lock order/timing to ADR-065/formal spec. v0.3.1 retains same-ResolvedDatabase rule and leaves HD-03 OPEN. | **Consistent; no path/identity conflict.** |
| v0.3.1 ↔ ADR-065 v0.3.0 accepted design | ADR-065 accepted design fixes doctor handling and preserves legacy→db protocol; it does not define restore lock sequence. v0.3.1 keeps HD-03 OPEN rather than inferring. | **No contradiction; gap remains explicitly OPEN.** |
| v0.3.1 ↔ ISOLATION 1.0.2 + errata | ADR-059's backup references §1/§3/§5 still match the official 1.0.2 text. The accepted errata design touches only §2 doctor. ISOLATION §9 still says recovery details OPEN. | **Consistent for cited clauses; current 1.0.2 does not supply the HD-02 mechanism.** |
| v0.3.1 ↔ ISOLATION 1.0.3 candidate | 1.0.3 changes only candidate metadata and §2 doctor; does not change §1/§3/§5; not effective. | **No conflict; not a source of authority.** |
| v0.3.1 ↔ A1 Plan v0.4.5 | Plan still contains §10 A1.2 precondition `ADR 059/065 接受`, the A1.2 BK/LL/§6.1 test list and §3.5 failure-action table. v0.3.1 retains those without changing stage/Gate/policy. | **No conflict found.** v0.3.1 is stricter about restore safety than the plan text's general allowed-action table; it adds a safety boundary, not a new Gate. |
| v0.3.1 ↔ Plan 0.4.6/alignment candidate | Plan alignment candidate and other doctor candidates are not landed; they do not amend ADR-059 or resolve HD-02/03/04. | **No conflict; not effective.** |
| v0.3.1 ↔ A1.2 admission requirements | A1.1 is accepted; ADR-059 is still unaccepted; ADR-065 design content accepted but not landed; alignment candidate not landed; H-1..H-7 OPEN. | **A1.2 remains NOT READY / NOT AUTHORIZED.** |

## 3. Can ADR-059 be accepted independently while alignment candidates remain unlanded?

**Yes, the ADR-059 decision can proceed independently**, because it does not
contain the doctor clause and its cited ISOLATION §1/§3/§5 are unaffected by
the errata/1.0.3 candidate; ADR-065 v0.3.0 content is already accepted as a
design decision. This does not make v0.3.1 accepted, and it does not make
unlanded candidates effective.

The HD-02 requirement and the remaining OPEN decisions are independent of
that landing question. In particular, WAL_BACKUP_SPEC and other official
baselines have not been changed; a future authorized companion change is
required by HD-02-M6 before claiming implementation compliance.

## 4. Remaining contradictions / unresolved dependencies

1. **HD-02 mechanism choices** remain OPEN: artifact coverage, durable
   preservation before replacement, crash/interruption state machine,
   rollback/recovery path and authority, retention, and companion WAL spec
   ordering (HD-02-M1..M6).
2. **HD-03** restore lock set/order/hold/release remains OPEN.
3. **HD-04** backup/restore reporting/evidence schema remains OPEN.
4. **Current WAL_BACKUP_SPEC 1.0.0 is not sufficient by itself** to provide
   pre-replacement validation or original-DB preservation; its §2 begins
   from `os.replace` and validates afterward. HD-02-M6 requires an
   authorized companion update; this review does not modify WAL.
5. **Separate existing blockers remain**: ADR-059 acceptance, A1.2
   authorization, H-1..H-7/handle capability, old-CLI residual, non-atomic
   handoff, BK-01..06, LL-01..08 basics, §6.1 evidence, E-10 and
   A1.3-PROD-BACKUP.
