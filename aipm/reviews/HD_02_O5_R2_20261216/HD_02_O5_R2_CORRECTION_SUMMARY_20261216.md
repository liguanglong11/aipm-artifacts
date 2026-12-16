# HD-02-O5 R2 — Minimal Normative Clarification Summary

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**
>
> All new policy proposals below remain **UNACCEPTED / HUMAN DECISION REQUIRED**.

Date: 2026-12-16 (Asia/Shanghai)

## 0. Scope and predecessor

This is a narrowly scoped R2 clarification of the published O5 research
package. It makes no new full research pass and preserves the previous
deliverables and decisions.

- Predecessor local branch/commit: `review-aipm-hd02-o5-20261216` at
  `82e72d7eb232ebfdc35bff7a3031f0f8035d675f`.
- Predecessor artifact branch: `review-aipm-hd02-o5-20261216`; head:
  `8aa8a70ebfb86af7d95d1582ca241cae301dceda`.
- R2 review branch: `review-aipm-hd02-o5-r2-20261216`.
- All eight predecessor O5 document hashes were verified before editing;
  the 8 input source hashes were unchanged (see the O5 evidence TSV).
- Old published O5 package/path remains untouched; the R2 artifacts are
  published separately.

The R2 changes address only the independent review's two matters plus the
required WAL/sidecar recheck:

1. **O5-N5 generation semantics** — new precise definition and examples.
2. **HD-03 exclusive-lifecycle dependency** — clean-shutdown resealing is
   conditional on a continuously held HD-03 capability.
3. **WAL/sidecar consistency** — WAL-only commits, blocked checkpoints,
   last-close assumptions and M2-aligned observation/quarantine.

No accepted HD-02-M1..M6 requirement changed. Option B remains the
recommendation for continued consideration; its adoption is still new.

## 1. O5-N5 generation semantics added

New normative proposal:
`HD_02_O5_R2_N5_GENERATION_SEMANTICS_20261216.md`.

The previous O5-N5 wording (“define baseline generation/lineage relation and
how generation is represented”) left the actual meaning unspecified. R2 now
distinguishes four independent concepts:

| Concept | R2 semantic identity |
| --- | --- |
| Database identity / lineage | Immutable `database_lineage_id`; unchanged by normal writes, reseal or restore of that database; does not prove content |
| Bootstrap identity and restore lineage | `bootstrap_id` (one initial Bootstrap record per lineage) and unique per-restore `restore_lineage_id`; neither is a generation |
| Clean-baseline generation | Positive ordinal `baseline_generation` of a successfully sealed clean baseline in one lineage; 1 at Bootstrap; +1 exactly at a valid clean-shutdown reseal or successful restore clean completion; contiguous, strict monotonic, never reset/reused/decremented in a lineage |
| State-record transition sequence | Separate contiguous `state_record_sequence` for every durable state record; establishes M3 record continuity |

The proposal explicitly says generation is **not content proof** and does not
replace the accepted composite-fingerprint match. It defines duplicate,
stale, missing, corrupt and discontinuous generation handling as UNRESOLVED,
and prohibits publishing a clean baseline before the complete fingerprint and
durable record are verified. It also provides an alternative (restore-scoped
generation under a new restore epoch) with trade-offs and two rejected
alternatives.

## 2. HD-03 exclusivity precondition added

New clarification:
`HD_02_O5_R2_HD03_EXCLUSIVITY_DEPENDENCY_20261216.md`.

The predecessor explicitly said `no new connection` for Option B but did not
tie that condition to a capable HD-03 mechanism. R2 now states the required
**safety property**:

1. normal-service writers stopped;
2. all SQLite connections closed;
3. no new database connection can be opened by another process or code path;
4. the required database-lifecycle/application-layer exclusion is held
   continuously from before final state observation/fingerprint calculation
   through durable clean-record publication and durability verification; and
5. only after that verification may exclusion be released.

This is a property only. The lock mechanism, set, acquisition order, ownership,
hold/release lifecycle, timeout and legacy-CLI compatibility remain **HD-03
OPEN**; no dual-lock protocol is chosen and closing our own connections is
not proof of process-wide exclusivity. If HD-03 cannot yet guarantee the
property, clean resealing remains unavailable, state remains ACTIVE/
UNRESOLVED, and normal startup remains blocked.

## 3. WAL and sidecar recheck added

New clarification:
`HD_02_O5_R2_WAL_SIDECAR_CONSISTENCY_20261216.md`.

- WAL can hold committed state without the main file yet containing it; the
  closed-state composite fingerprint must cover actual main+WAL state.
- Checkpoints can be blocked/incomplete because of active readers; a
  checkpoint call or success return alone is not proof of completion or
  sidecar lifecycle.
- Last-connection checkpoint/WAL deletion is usual but not guaranteed after
  an unclean exit or read-only last client; actual canonical files must be
  observed under exclusion.
- Residual sidecars after a checkpoint are handled under accepted HD-02-M2
  verification/quarantine rules, not blind deletion; HD-02-O2 mechanics remain
  OPEN.
- No accepted M2/M1/M3 rule was weakened.

## 4. Superseded/clarified predecessor statements

| Prior O5 location | Prior wording (summary) | R2 disposition |
| --- | --- | --- |
| Technical report §0 / Option B | “On a controlled shutdown: stop accepting new work, wait for connections to close and ... verify actual state” | **Clarified/superseded:** now explicitly requires the HD-03 Exclusive Reseal Window held continuously; all connections closed alone not proof; unavailable HD-03 → no reseal |
| Technical report Option B WAL paragraph | “No new connection may open between the last close and fingerprint capture” | **Clarified:** implies and now depends on continuous HD-03 exclusion; last-close/checkpoint assumptions and M2 sidecar treatment clarified |
| Change proposal M3.9 / WAL §2.2 | “no new connection permitted ... writers stopped connections closed” (no HD-03 responsibility) | **Superseded by R2:** full property + explicit HD-03 dependency and blocked behavior |
| Change proposal WAL §2.2/§2.9 | “next baseline generation” with no definition | **Clarified/superseded:** exact baseline_generation/lineage/sequence meanings and update rules added in new §2.11 |
| Decision matrix O5-N5 | “Define baseline generation/lineage relation and ... how represented” | **Replaced:** precise O5-N5 definition and exact proposed wording |
| Decision matrix O5-N3 | “writers stopped, connections closed, no new connection” | **Clarified:** expressly conditioned on the continuous HD-03 Exclusive Reseal Window |
| Crash matrix Option B rows | “new connection opens ... invalid”/“all connections closed but no-seal” without HD03 property | **Extended:** §6 adds all R2 cases with durable state, restart knowledge, startup/reseal permission and Human requirement |
| Source references | O5-S1..S9 | **Added O5-S10** official checkpoint API contract; earlier citations remain |
| README | only predecessor links | **Updated:** R2 links and HD-03 conditional message added |
| Open items | no dedicated updated register | **Added** `HD_02_O5_OPEN_ITEM_REGISTER_20261216.md` |

No other O5 analysis (Option A/C/D comparisons, rejected alternatives,
performance discussion, accepted constraints) was rewritten.

## 5. Not changed

- Accepted HD-02-M1..M6 requirements: unchanged; no accepted decision is
  reopened or weakened.
- O5-N1..N6: still **unaccepted proposals requiring Human decision**.
- Recommended Option B: still recommended for continued consideration, now
  explicitly conditional on HD-03.
- HD-03, HD-04, O1–O4 and O6 remain OPEN.
- No official ADR/spec/Manifest/baseline was edited; no code/SQLite/operational
  test occurred.

## 6. Exact diff and evidence

`HD_02_O5_R2_CORRECTIONS.diff` contains the precise diff from the predecessor
O5 documents to the R2 documents. Evidence for validation is under
`HD_02_O5_20261216_EVIDENCE/` (updated doc checks and candidate hashes) and is
listed in the R2 source manifest.
