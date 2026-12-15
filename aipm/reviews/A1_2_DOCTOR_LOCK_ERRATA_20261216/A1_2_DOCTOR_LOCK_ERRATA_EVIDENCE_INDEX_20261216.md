# Doctor-Lock Errata Candidate — Evidence Index

Date: 2026-12-16 (Asia/Shanghai)

Candidate: `ISO-1.0.2-DOCTOR-LOCK-ERRATA-01` — review candidate only.

| Document | Purpose |
| --- | --- |
| `A1_2_DOCTOR_LOCK_ERRATA_CANDIDATE_20261216.md` | Errata candidate, exact before/after, version/effect determination |
| `A1_2_DOCTOR_LOCK_ERRATA_BEFORE_AFTER_20261216.diff` | exact unified diff against ISOLATION 1.0.2 |
| `A1_2_DOCTOR_LOCK_ERRATA_TRACEABILITY_20261216.md` | clause-by-clause map to ADR-064 D16 / ADR-065 v0.3.0 |
| `A1_2_DOCTOR_LOCK_ERRATA_IMPACT_20261216.md` | command, doctor mode, lock acquisition and compatibility impact |
| `ADR_065_V0_3_0_CONSISTENCY_20261216.md` | updated candidate-to-candidate consistency assessment |
| `A1_2_DOCTOR_LOCK_ERRATA_SOURCE_MANIFEST_20261216.md` | source versions, hashes, and other stale doctor statements |

## Evidence

- `A1_2_DOCTOR_LOCK_ERRATA_20261216_EVIDENCE/a1_2_doctor_errata_source_hash_verification.tsv`
  — 16 source files, expected vs recomputed SHA-256 (16/16 match).
- `A1_2_DOCTOR_LOCK_ERRATA_20261216_EVIDENCE/a1_2_doctor_errata_diff_scope_check.txt`
  — confirms one occurrence of the old doctor sentence, one removed line, and
  no other source text changed.
- `A1_2_DOCTOR_LOCK_ERRATA_20261216_EVIDENCE/a1_2_doctor_errata_validation_commands.txt`
  — validation command/result record.
- `A1_2_DOCTOR_LOCK_ERRATA_20261216_EVIDENCE/a1_2_doctor_errata_candidate_hashes.tsv`
  — SHA-256 of all candidate output files.
- `A1_2_DOCTOR_LOCK_ERRATA_20261216_EVIDENCE/a1_2_doctor_errata_existing_suite.log`
  — suite after adding docs: 273 passed, 22 pre-existing expected-red, 79 subtests.
- `A1_2_DOCTOR_LOCK_ERRATA_20261216_EVIDENCE/a1_2_doctor_errata_failure_ids.txt`
  and `a1_1_v2_original_baseline_failure_ids.txt` — same 22 failed node IDs.
- `A1_2_DOCTOR_LOCK_ERRATA_20261216_EVIDENCE/a1_2_doctor_errata_failure_comparison.txt`
  — `cmp` exit 0 and zero non-contract failures.

## Outcome

- The errata candidate replaces the single ISOLATION 1.0.2 §2 doctor sentence
  with ADR-064 D16 / ADR-065 v0.3.0 C-1-aligned wording.
- The candidate is not accepted and not effective; ISOLATION 1.0.2 unchanged.
- A new ISOLATION version (proposed 1.0.3) is required for normative effect.
- Further doctor-lock contradictions in STARTUP_GATE_SPEC and A1 Plan
  v0.4.5 remain outside this errata and require separate Human decisions.
- No code, database, migration, or A1.2 work was performed.
