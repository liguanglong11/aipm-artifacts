# A1.2 Pre-Admission Normative Alignment — Review Packet

Date: 2026-12-16 (Asia/Shanghai)

**Status: REVIEW CANDIDATE — NOT LANDED — NOT EFFECTIVE**
**Recommendation: NOT READY — A1.2 is not admitted or authorized.**

- Task: `A1.2-PREADMISSION-NORMATIVE-ALIGNMENT-01`
- Local alignment commit: `0cea80f8e29c5bcd520d5edbf02b7902b5df9e6a`
- Parent admission/errata review head: `1eb28cc8a701a81818d9c020149df5de15a13330`
- Accepted A1.1 candidate: `60b8af773db9bb219df82494e69d45b68912a092`
- Local main: `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182`

The 2026-12-16 Human accepted design decisions for ADR-M2-065 v0.3.0 and
`ISO-1.0.2-DOCTOR-LOCK-ERRATA-01` are design decisions only. No official
baseline file, Manifest, acceptance record, or change record was modified.
ISOLATION 1.0.2, STARTUP_GATE_SPEC 1.0.0, A1 Plan 0.4.5 and Manifest 1.2.7
remain the effective baseline.

## Contents

- FINAL_REPORT — concise report and NOT READY recommendation.
- Complete ISOLATION 1.0.3 candidate and diff.
- STARTUP_GATE_SPEC 1.0.1 candidate and diff.
- A1 Plan 0.4.5 doctor-lock alignment candidate and diff.
- Manifest 1.2.8 candidate and diff.
- Formal change record candidate.
- Clause-level cross-document consistency matrix.
- Updated A1.2 admission assessment.
- Impact analysis and open issues.
- Source manifest and evidence index.
- `A1_2_NORMATIVE_ALIGNMENT_EVIDENCE.zip` — all candidate docs plus evidence files.
- `SHA256SUMS` — SHA-256 for every other file in this packet.

Across the candidates: `doctor --env` is a pure environment/config check (no
DB access, no DB lock); `doctor --db` is any actual DB read and must acquire
the required AIPM application-layer DB lock before SQLite is opened, with
read-only not exempt; lockless doctor must not access DB and its output is
non-authoritative. Whether the doctor lock set is only db_lock or both locks
remains OPEN, as do the independent A1.2 blockers.
