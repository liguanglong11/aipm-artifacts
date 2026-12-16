# A1.2 Pre-Admission Normative Alignment — Formal Change Record Candidate

> **REVIEW CANDIDATE — NOT LANDED — NOT EFFECTIVE**

| Field | Value |
| --- | --- |
| Record ID | `A1.2-PREADMISSION-NORMATIVE-ALIGNMENT-01-FCR-CANDIDATE` |
| Proposed Change ID | `A1.2-PREADMISSION-NORMATIVE-ALIGNMENT-01` |
| Status | **REVIEW CANDIDATE / NOT ACCEPTED / NOT EFFECTIVE** |
| Date | 2026-12-16 (Asia/Shanghai) |
| Base Manifest | `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` **1.2.7**, SHA-256 `521eb175c489577940a1e228c12e9ca54c1cd259a5b451bf04e8403ae4c17590` |
| Proposed Manifest successor | `M2_1_DESIGN_FREEZE_MANIFEST_1_2_8_CANDIDATE_20261216.md` (review candidate path, not effective) |
| Candidate source baseline | accepted A1.1 review-record head `a88c582f5b48f7e21623cc2923d13bc30811a4aa`; main `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182` unchanged |

## 1. Accepted design inputs — not a landing authorization

The review request records two **Human accepted design decisions of
2026-12-16**:

1. **ADR-M2-065 v0.3.0** — accepted design direction and revised content.
2. **`ISO-1.0.2-DOCTOR-LOCK-ERRATA-01`** — accepted doctor-lock normative
   correction.

These are design decisions only. The request explicitly states they are not
authorization to modify or land official baseline files. No separately issued
acceptance-record file was found in the repository for these new decisions;
the direct Human statement in the review request is the recorded basis, and
this candidate does not create an acceptance record.

Accepted does **not** mean landed: `docs/ISOLATION_AND_LOCK_SPEC.md` remains
1.0.2, `docs/STARTUP_GATE_SPEC.md` remains 1.0.0,
`docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` remains 0.4.5, and the effective
Manifest remains 1.2.7. All successor files in this packet are review
candidates only.

## 2. Proposed object set

| Object | Before (still effective baseline) | Proposed successor candidate | Proposed SHA-256 |
| --- | --- | --- | --- |
| ISOLATION specification | `docs/ISOLATION_AND_LOCK_SPEC.md` 1.0.2 / `8fa2f36d1426ce2032a377a1ea124eb317eff61a772c0c59aa35bd548f9850da` | `docs/reviews/ISOLATION_AND_LOCK_SPEC_1_0_3_CANDIDATE_20261216.md` — 1.0.3-review-candidate | `93e48e16fd8af45bac5eef78fa7db200e946fb021cf12b992cb5bc640f565022` |
| Startup gate specification | `docs/STARTUP_GATE_SPEC.md` 1.0.0 / `46f139b4e604c48a277490ef12abb0a3be188a28420f5f194769d8e202501958` | `docs/reviews/STARTUP_GATE_SPEC_1_0_1_CANDIDATE_20261216.md` — 1.0.1-review-candidate | `fa78cacd6782ffa2157479ccacee037d6a6c3b650238a4176ead4f7f16cef662` |
| A1 Plan | `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` 0.4.5 / `319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500` | `docs/reviews/A1_PLAN_0_4_5_DOCTOR_LOCK_ALIGNMENT_CANDIDATE_20261216.md` — overlay for proposed 0.4.6-review-candidate | see Plan alignment diff; no full 0.4.6 file generated |
| Freeze Manifest | `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` 1.2.7 / `521eb175…c17590` | `docs/reviews/M2_1_DESIGN_FREEZE_MANIFEST_1_2_8_CANDIDATE_20261216.md` | recorded in the packet manifest |

## 3. Exact change scope

1. **ISOLATION 1.0.3-review-candidate** — replaces only the §2 line-43
   `doctor` bullet with the accepted doctor-lock errata text (including its
   `doctor --env` / `doctor --db` classification, pre-SQLite application-layer
   lock requirement, read-only non-exemption, and non-authoritative output
   boundary). Candidate metadata identifies the successor. All other clauses
   are identical to 1.0.2.
2. **STARTUP_GATE_SPEC 1.0.1-review-candidate** — replaces only the §5 old
   `doctor --read-only` no-lock statement with the same classification and
   Gate-evidence boundary; `mode=ro`, single-snapshot, incomplete-migration,
   no-repair and no-service rules remain. G0–G9, Gate order, version matrix
   and all other startup rules are unchanged.
3. **A1 Plan 0.4.6-review-candidate** — two exact substitutions: P-01 §4.3
   old `doctor` behavior sentence; P-02 §6.1 current ISOLATION reference
   1.0.2 → 1.0.3-review-candidate. No stage order, scope, dependency, Gate,
   authorization, test, approval, STOP or rollback condition changes.
   Appendix A remains non-binding.
4. **Manifest 1.2.8-review-candidate** — only #10 STARTUP_GATE_SPEC and
   #12 ISOLATION entries change version/SHA in the 18-file table. No
   membership change; the other 16 entries retain their 1.2.7 hashes.

## 4. Required later decisions and landing boundary

This candidate is not a landing instruction. Before any baseline change,
independent review and an explicit Human landing authorization are needed,
using the existing B9/formal-change process. That authorised action must:
write the three successor files at their official paths, update the effective
Manifest version/rows and formal change record, verify pre-write/post-write
hashes, and record the authorized Change ID. Until all of that happens:

**review candidate only; all original baselines remain effective and
unmodified.**

Separate unresolved matters not cured by this record: ADR-059 acceptance and
evidence; H-1..H-7; handle capability; old-CLI residual; non-atomic handoff;
BK-01..06; LL-01..08; §6.1 evidence; E-10 and A1.3-PROD-BACKUP; A1.2
authorization; and any required exact doctor lock-set/order details marked
OPEN in the consistency matrix.
