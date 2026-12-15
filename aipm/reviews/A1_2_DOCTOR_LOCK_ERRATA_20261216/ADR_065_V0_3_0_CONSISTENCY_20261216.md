# ADR-M2-065 v0.3.0 — Updated Consistency Assessment

Date: 2026-12-16 (Asia/Shanghai)

Status: review material only. Neither ADR-065 v0.3.0 nor the companion errata
is accepted or effective.

## 1. Exact compared objects

| Object | File | SHA-256 |
| --- | --- | --- |
| ADR-M2-065 deferred baseline v0.2.1 | `docs/adr/ADR-M2-065.md` | `2d6de66e62d45c449ae71cb745290ad66b786210ee1ca891d95a2fb80a243b6e` |
| ADR-M2-065 v0.3.0 review candidate | `docs/reviews/ADR_065_REVISION_CANDIDATE_20261216.md` | `59a6128e19b19d45592309c01edfaebd5f189e786830e5e115f8381ef75afde3` |
| Companion errata candidate | `docs/reviews/A1_2_DOCTOR_LOCK_ERRATA_CANDIDATE_20261216.md` | `6d3ec6d2ce4897011af029408ab4cfedbe281cbb0d88854f26002ac5f4e73a7c` |
| Base ISOLATION 1.0.2 | `docs/ISOLATION_AND_LOCK_SPEC.md` | `8fa2f36d1426ce2032a377a1ea124eb317eff61a772c0c59aa35bd548f9850da` |
| ADR-064 D16 policy source | `docs/reviews/ADR_064_FINAL_REVISED_CANDIDATE.md` | `22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f` |

## 2. Alignment after the errata candidate

| ADR-065 v0.3.0 review element | Errata response | Assessment |
| --- | --- | --- |
| C-1: `doctor --env` does not get a DB lock; `doctor --db` must take the required application-layer DB lock before opening SQLite; read-only is not exempt; no-lock doctor cannot read DB and is non-authoritative | The E-01..E-04 clauses replace the old line 43 in exactly this wording; the two C-1 restatement sentences are included. | **Aligned.** Both cite ADR-064 D16 lines 242–257. |
| C-1's untouched old-CLI statement and other lock rules | ISOLATION line 44 and all §1–§9 lock text remain unchanged; no duplication or alteration. | **Aligned; no drift.** |
| C-2: H1 (governance direction) versus H-1 (handle gate) clarification | Not an ISOLATION clause; no errata change. The v0.3.0 candidate's clarification remains as drafted. | **No conflict.** It is a naming clarification, not a new lock rule. |
| C-3: non-atomic release-then-acquire handoff and old CLI residual stay unchanged | The errata does not alter §2 line 47 or line 44. | **Aligned; preserved.** |
| C-4: source-traceability A1 Plan citation synced to 0.4.5 | No ISOLATION normative change; base ISOLATION still legitimately cites the version in its own frozen provenance. | **No conflict.** |

No difference was found between the doctor-classification wording in the
errata candidate and ADR-065 v0.3.0 review candidate C-1. The errata is a
standalone ISOLATION change instrument, not an acceptance or change of the
ADR file.

## 3. Remaining limits of this alignment

- This is **candidate-to-candidate** consistency, not accepted law: both
  ADR-065 v0.3.0 and the errata remain `REVIEW CANDIDATE / NOT ACCEPTED`.
- The original ADR-065 v0.2.1 still contains the old doctor sentence and
  remains the formal deferred file. It is not silently revised.
- `docs/STARTUP_GATE_SPEC.md` 1.0.0 line 66 and
  `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` v0.4.5 line 320 still contain
  “doctor ... 不取锁”; they need separate authorised change/interpretation.
- H-1..H-7 remain OPEN, the old manual handle-gate status is unchanged, and
  no lock implementation or LL-01..LL-08 evidence is created here.
- If the errata is accepted, a new ISOLATION version (proposed 1.0.3) and
  the corresponding Manifest/change-record update are needed; the current
  1.0.2 hash remains normative until then.

**Assessment: consistent for the doctor-lock clause with ADR-065 v0.3.0
and ADR-064 D16; still a review-only pair, not accepted, and not sufficient
to close the rest of A1.2 admission.**
