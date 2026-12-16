# ADR-M2-059 v0.3.1 — HD-02 Revision Review Packet

Date: 2026-12-16 (Asia/Shanghai)

**Status: REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**
**A1.2: NOT READY / NOT AUTHORIZED**

- Local review commit: `5fed71d7e2a1a088ad86172e7a39c8186069390f`
- Parent / v0.3.0 review head: `ef130bb8601f5fd621751b95ef4314cdf90e6287`
- v0.3.0 candidate SHA-256: `87d43bef1057c950417f79e29d5af2bbd2e635a02d98fb8cbba2b9b43027a724`
- v0.3.1 candidate SHA-256: `323c320a28fc9becbc435844094a28ce89aa66290567326946079e1808754f62`
- v0.3.0 -> v0.3.1 diff SHA-256: `a9ebd590f2add931d30c7e7be48a1f7b3bb493ae4c2cbb07019daec4d92ceaad`

HD-02 requirement is now incorporated as binding text: the pre-restore original
database must be preserved and must not be permanently lost, even if
post-replacement validation fails or the restore process crashes or is
interrupted. Pre-replacement snapshot validation is explicitly before any
destructive replacement. The post-replacement failure boundary is stop; no
service; preserve all available recovery evidence; original must remain
recoverable and not permanently lost. `os.replace(snapshot, db)` alone is not
sufficient.

The specific preservation/rollback/staging/recovery mechanism is NOT decided:
HD-02-M1..M6 remain OPEN. HD-03 (restore lock set/order/lifecycle) and HD-04
(backup/restore reporting schema) also remain OPEN. This packet does not
accept or land ADR-059, change official baselines, or authorize A1.2.

Contents: v0.3.1 candidate and exact diff, HD-02 decision record, updated
Human decisions, design completeness, cross-document consistency, admission
impact, final report, source manifest, evidence index, evidence ZIP and
SHA256SUMS.
