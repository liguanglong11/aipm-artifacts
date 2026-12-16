# A1.2 Pre-Admission Normative Alignment — Final Report

> **REVIEW CANDIDATE — NOT LANDED — NOT EFFECTIVE**

Task: `A1.2-PREADMISSION-NORMATIVE-ALIGNMENT-01`

Date: 2026-12-16 (Asia/Shanghai)

## Recommendation

**NOT READY — A1.2 is not admitted and not authorized.**

The 2026-12-16 accepted design decisions for ADR-M2-065 v0.3.0 and
`ISO-1.0.2-DOCTOR-LOCK-ERRATA-01` remove the identified doctor-lock text
contradiction at the design-decision level. They do not change an effective
baseline and do not close ADR-059, H-1..H-7, handle capability, the open A1.2
tests/evidence, or the separate A1.2 authorization requirement.

## Alignment result

The alignment candidates state, in all three normative documents and the
matrix, that:

- **`doctor --env`**: pure environment/config check, no DB access, no DB lock.
- **`doctor --db`**: any actual DB read must acquire the required AIPM
  application-layer DB lock **before opening SQLite**; **read-only is not
  exempt**.
- A doctor without the required lock must not access the database; its output
  is non-authoritative and cannot be Gate, backup, Migration, or recovery
  evidence.
- The general legacy→db two-lock order and all other ISOLATION lock semantics
  stay unchanged. Whether doctor's exact required set is `db_lock` alone or
  both locks is **OPEN**; it is not guessed here.

## Deliverables (all review candidates)

| Requested deliverable | File |
| --- | --- |
| Complete ISOLATION 1.0.3 candidate | `docs/reviews/ISOLATION_AND_LOCK_SPEC_1_0_3_CANDIDATE_20261216.md` |
| Manifest update candidate | `docs/reviews/M2_1_DESIGN_FREEZE_MANIFEST_1_2_8_CANDIDATE_20261216.md` |
| Formal change record | `docs/reviews/A1_2_NORMATIVE_ALIGNMENT_FORMAL_CHANGE_RECORD_CANDIDATE_20261216.md` |
| STARTUP_GATE_SPEC alignment candidate | `docs/reviews/STARTUP_GATE_SPEC_1_0_1_CANDIDATE_20261216.md` |
| A1 Plan alignment candidate | `docs/reviews/A1_PLAN_0_4_5_DOCTOR_LOCK_ALIGNMENT_CANDIDATE_20261216.md` |
| Exact before/after and unified diffs | the matching `.diff` files for ISOLATION, STARTUP_GATE_SPEC, A1 Plan and Manifest |
| Cross-document consistency matrix | `docs/reviews/A1_2_PREADMISSION_NORMATIVE_ALIGNMENT_MATRIX_20261216.md` |
| Updated A1.2 admission assessment | `docs/reviews/A1_2_ADMISSION_ASSESSMENT_UPDATE_20261216.md` |
| Source manifest | `docs/reviews/A1_2_NORMATIVE_ALIGNMENT_SOURCE_MANIFEST_20261216.md` |
| Impact analysis and open issues | `docs/reviews/A1_2_NORMATIVE_ALIGNMENT_IMPACT_AND_OPEN_ISSUES_20261216.md` |
| Evidence index | `docs/reviews/A1_2_NORMATIVE_ALIGNMENT_EVIDENCE_INDEX_20261216.md` |

## What changed and what must not be claimed

- **ISOLATION 1.0.3 candidate** is a complete successor text: only candidate
  metadata and the accepted doctor-lock clause differ from ISOLATION 1.0.2.
- **STARTUP_GATE_SPEC 1.0.1 candidate** changes only the §5 doctor/Gate
  evidence wording; G0–G9 and all other startup rules are unchanged.
- **A1 Plan alignment** is an erratum overlay: P-01 replaces only §4.3 doctor
  behavior; P-02 updates the §6.1 ISOLATION reference. No stage order, scope,
  dependency, Gate, authorization, test, or Appendix A status changes.
- **Manifest 1.2.8 candidate** updates only #10 and #12; the 18-file set and
  the other 16 hashes stay unchanged.
- Accepted design decisions are **not** baseline changes. ISOLATION 1.0.2,
  STARTUP_GATE_SPEC 1.0.0, Plan 0.4.5, Manifest 1.2.7 and ADR-065 v0.2.1
  remain the official baseline files; no landing or effective Manifest
  update occurred.
- No A1.2 implementation, lock implementation, DB operation, migration, Gate
  change, PR, merge, tag, or main change occurred.

## Still-open A1.2 matters (not resolved by this alignment)

- ADR-059 remains deferred / not accepted; its backup and recovery evidence is
  still pending.
- H-1..H-7 remain OPEN; handle capability is not certified. Old-CLI
  compatibility residual and the non-atomic handoff remain explicit.
- BK-01..BK-06, LL-01..LL-08 basics, and §6.1 evidence fields are in-stage
  tests/evidence to be produced only after A1.2 authorization — they are not
  already-produced prerequisites and must not be reported as passed or failed.
- E-10 is A1.8 and unexecuted; A1.3-PROD-BACKUP is absent and remains an
  A1.3 object; A1.2 fixtures cannot substitute for it.
- A1.2 implementation authorization has not been granted.

## Verification

- All 18 Manifest 1.2.7 frozen-file SHA-256 entries matched their baseline
  files; 18/18 source hash checks matched.
- The candidate diffs were generated from the exact base texts. No source
  baseline file was modified.
- Validation evidence and all candidate SHA-256 values are in
  `docs/reviews/A1_2_NORMATIVE_ALIGNMENT_20261216_EVIDENCE/`.
- The final publication record with immutable commit URLs, Raw URLs and
  byte-for-byte verification is the separate publication results record.

**Stop condition: this report returns the candidate package for ChatGPT's
independent review only. It does not claim Human acceptance, Landing, or A1.2
authorization.**
