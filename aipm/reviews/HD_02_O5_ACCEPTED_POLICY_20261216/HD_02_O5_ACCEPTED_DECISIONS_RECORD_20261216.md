# HD-02-O5 — Human Decision Record (Accepted 2026-12-16)

> **DECISION RECORD — design policy accepted by Human; successor candidates are still review candidates and NOT ACCEPTED / NOT LANDED / NOT EFFECTIVE.**

Date: 2026-12-16 (Asia/Shanghai)

## 1. Decision

On 2026-12-16, Human formally accepted **HD-02-O5-N1 through HD-02-O5-N6**
and adopted **Option B — clean-shutdown baseline reseal**. This record
transcribes that decision and its stated boundaries. It is an input to the
ADR-059 v0.5.0 and WAL_BACKUP_SPEC 1.2.0 review candidates, not acceptance of
either candidate.

The accepted O5 policy is limited to the O5 design policy. It does **not**
accept ADR-059 or WAL_BACKUP_SPEC, is **not Landing**, and does not authorize
code implementation, database operations, BK/LL/E-10 tests or A1.2.

## 2. Accepted premises and boundaries (verbatim intent)

1. O5-N3 automatic reseal is permitted only if the HD-03 Exclusive Reseal
   Window can be reliably guaranteed.
2. Until HD-03 capability is implemented and verified, automatic reseal is
   unavailable.
3. Abnormal exit, power loss, ambiguous state or fingerprint mismatch must
   remain fail-closed: no automatic recovery or rollback.
4. `baseline_generation` must follow O5-N5's strict contiguous-increment
   definition.
5. Any other alternative mechanism must obtain a new explicit Human approval.

## 3. What the decision accepts and does not accept

**Accepted:** HD-02-O5-N1..N6 as the O5 design policy, including Option B,
`NORMAL_SESSION_ACTIVE`, HD-03-conditioned clean-shutdown reseal, fail-closed
behavior, the O5-N5 generation semantics and the rule that other mechanisms
need Human approval.

**Not accepted / not authorized:** ADR-059 v0.5.0 or WAL_BACKUP_SPEC 1.2.0 as
documents; Landing; code, SQLite, migration, schema, BK/LL/E-10 tests, A1.2;
HD-03/HD-04 or any other still-OPEN design question.

## 4. Predecessor material

- O5 R2 research candidate: branch `review-aipm-hd02-o5-r2-20261216`, head
  `25ab63bd638617b494d735e866621312aab36017`.
- O5 R2 crash-matrix completion: branch
  `review-aipm-hd02-o5-r2-crash-matrix-20261216`, head
  `085416c9e1f4d06d8c5d2a62d1a11ebc160cb512`.
- R2-B03A row repair (historical): branch
  `review-aipm-hd02-o5-r2-b03a-row-repair-20261216`, head
  `0a15a67d2b50efbbaf5ffaf0e21988768549b3c8`.

All historical branches and their files remain unchanged. The formal
acceptance recorded here is the input used by the successor package; it does
not retroactively mark the old review candidate documents as accepted.

## 5. Direct clause destinations

| Decision | ADR-059 v0.5.0 | WAL_BACKUP_SPEC 1.2.0 |
| --- | --- | --- |
| O5-N1 | §8.2 O5-N1 | §2.9, §2.12 |
| O5-N2 | §8.2 O5-N2 | §2.2.7, §2.9 |
| O5-N3 | §8.2 O5-N3 | §2.2.8–9, §2.12 |
| O5-N4 | §8.2 O5-N4 | §2.2.10, §2.9, §2.12 |
| O5-N5 | §8.2 O5-N5 | §2.11 |
| O5-N6 | §8.2 O5-N6 | §2.11 (alternative-mechanism boundary), §2.12 |
