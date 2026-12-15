# ISOLATION_AND_LOCK_SPEC 1.0.2 — Doctor-Lock Companion Errata Candidate

Date: 2026-12-16 (Asia/Shanghai)

Status: **REVIEW CANDIDATE / NOT ACCEPTED — not effective**
Candidate: `ISO-1.0.2-DOCTOR-LOCK-ERRATA-01`
Proposed successor spec version: `1.0.3-review-candidate` (not assigned)

- Based on ISOLATION_AND_LOCK_SPEC 1.0.2
  (`8fa2f36d1426ce2032a377a1ea124eb317eff61a772c0c59aa35bd548f9850da`)
- Aligned with ADR-M2-065 v0.3.0 review candidate
  (`59a6128e19b19d45592309c01edfaebd5f189e786830e5e115f8381ef75afde3`)
  and ADR-064 D16 (`22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f`)
- Local candidate commit: `1eb28cc8a701a81818d9c020149df5de15a13330`
- Parent admission-review head: `060d7e4fbdfe399ba6bf7481ba84ca4a4614af80`

## Contents

- `A1_2_DOCTOR_LOCK_ERRATA_CANDIDATE_20261216.md` — candidate, exact before/
  after wording, effect/version determination.
- `A1_2_DOCTOR_LOCK_ERRATA_BEFORE_AFTER_20261216.diff` — exact unified diff.
- `A1_2_DOCTOR_LOCK_ERRATA_TRACEABILITY_20261216.md` — clause-by-clause map
  to ADR-064 D16 and ADR-065 v0.3.0.
- `A1_2_DOCTOR_LOCK_ERRATA_IMPACT_20261216.md` — commands, doctor modes,
  lock-acquisition compatibility and remaining contradictions.
- `ADR_065_V0_3_0_CONSISTENCY_20261216.md` — updated consistency assessment.
- `A1_2_DOCTOR_LOCK_ERRATA_SOURCE_MANIFEST_20261216.md` — source versions/hashes.
- `A1_2_DOCTOR_LOCK_ERRATA_EVIDENCE_INDEX_20261216.md` — evidence index.
- `A1_2_DOCTOR_LOCK_ERRATA_EVIDENCE.zip` — evidence files.
- `SHA256SUMS` — SHA-256 for every other file in this packet.

The errata is one-clause substantive correction; a new ISOLATION version is
required for normative effect. The accepted ISOLATION 1.0.2 file was not
changed. No ADR or Gate was accepted, no A1.2 implementation was started, and
no database/migration was touched.
