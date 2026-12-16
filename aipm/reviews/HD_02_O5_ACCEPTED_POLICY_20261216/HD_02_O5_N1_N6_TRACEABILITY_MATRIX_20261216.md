# HD-02-O5-N1–N6 — Decision-to-Clause Traceability Matrix

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

This matrix traces the **Human-accepted** HD-02-O5 decisions of 2026-12-16
(Option B) into the successor candidate text. Acceptance of the O5 design
policy is an input; it does not accept ADR-059 v0.5.0 or
WAL_BACKUP_SPEC 1.2.0 and does not close any other OPEN item.

| Accepted decision | Binding meaning | ADR-059 v0.5.0 anchor | WAL_BACKUP_SPEC 1.2.0 anchor | Boundary carried into text |
| --- | --- | --- | --- | --- |
| **HD-02-O5-N1** | Adopt **Option B — clean-shutdown baseline reseal** as the accepted O5 mechanism. | §8.2 **O5-N1** | §2.9; §2.12 | Any alternative mechanism requires its own Human approval (O5-N6). |
| **HD-02-O5-N2** | Require durable `NORMAL_SESSION_ACTIVE` before opening a normal DB connection; it is never a normal-startup state. | §8.2 **O5-N2** | §2.2.7; §2.9; §2.12 | Ordinary writes/checkpoints do not create a clean reseal or claim a clean match. |
| **HD-02-O5-N3** | Permit automatic policy-level baseline advancement only at a certified quiescent clean shutdown while the **HD-03 Exclusive Reseal Window** is held continuously through final observation, fingerprint calculation, durable publication and durability verification; release only after verification. | §8.2 **O5-N3**; §13 | §2.2.8–2.2.9; §2.12; §2.10.1 | If HD-03 cannot guarantee the window, reseal is unavailable and startup stays blocked. HD-03 lock design remains OPEN. |
| **HD-02-O5-N4** | Crash, power loss, failed/ambiguous shutdown, missing/corrupt/non-contiguous record, or mismatch → **UNRESOLVED**, startup blocked; no automatic recovery, reseal or rollback. | §8.2 **O5-N4** | §2.2.10; §2.9; §2.12.6 | A separate explicit Human decision is required to leave UNRESOLVED. |
| **HD-02-O5-N5** | `baseline_generation`: positive ordinal within immutable `database_lineage_id`; Bootstrap → 1; +1 exactly per successful clean-shutdown reseal and successful restore clean completion; strict contiguous increasing; never reset/reused/decremented; not content proof; full fingerprint still required. | §8.2 **O5-N5** | §2.11; §2.2.2; §2.2.7; §2.9; §4.2 E17/E28 | `bootstrap_id`, `restore_lineage_id` and `state_record_sequence` are separate; duplicate/stale/gap → UNRESOLVED. |
| **HD-02-O5-N6** | Any alternative mechanism requires its own explicit Human approval; a generation/epoch is not a substitute for content-fingerprint matching absent a new approved definition. | §8.2 **O5-N6** | §2.11; §2.12 | No silent waiver of M3.4/M3.5 or alternative unapproved mechanism. |

## Human acceptance boundary statements

| Acceptance boundary | Clause where preserved |
| --- | --- |
| N3 automatic reseal requires reliable HD-03 Exclusive Reseal Window | ADR §8.2 O5-N3; §13; WAL §2.2.9, §2.12.7 |
| Until HD-03 is implemented and verified, automatic reseal is unavailable | ADR §13; §15; WAL §2.10.1, §2.12.7 |
| Abnormal exit/power loss/ambiguous state/mismatch remain fail-closed; no auto recovery or rollback | ADR §8.2 O5-N4; WAL §2.2.10, §2.12.6 |
| `baseline_generation` obeys N5 strict contiguous definition | ADR §8.2 O5-N5; WAL §2.11 |
| Other alternative mechanisms require new Human approval | ADR §8.2 O5-N6 |
| O5 acceptance is design policy only — not ADR/WAL acceptance, landing, implementation, SQLite, BK/LL/E-10 or A1.2 | ADR front matter, §17; WAL front matter, §5; decision record §3 |

## Non-closure statement

The following remain OPEN and are not decided by this traceability: HD-03
lock set, acquisition order, ownership, lifecycle, timeout and legacy-CLI
compatibility; HD-04 reporting/evidence schema; HD-02-O1/O2/O3/O4/O6. The
Human decision accepted O5-N1..N6; it did not accept ADR-059, WAL_BACKUP_SPEC
or any implementation stage.
