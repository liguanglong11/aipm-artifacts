# HD-02-O5 — Accepted Constraints vs New Decisions Required

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

**R2 minimal clarification:** O5-N3 now explicitly requires the HD-03
Exclusive Reseal Window, and O5-N5 has the precise generation definition in
`HD_02_O5_R2_N5_GENERATION_SEMANTICS_20261216.md`. These remain **unaccepted
proposals**. No new top-level O5 decision ID was added.

This sheet separates already-accepted constraints from new decisions that only
Human can approve. Recommended Option B is **not accepted**.

## 1. Already accepted by Human — cannot be weakened

From 2026-12-16 HD-02-M3 (and unchanged M1–M6):

| Accepted constraint | Current clause anchor | O5 report treatment |
| --- | --- | --- |
| Durable positive Bootstrap record before first restore-capable startup | ADR v0.4.0 M3.1; WAL §2.2.1 | Unchanged |
| Persist state before every destructive operation | M3.2 | Unchanged; Option B adds active state before normal DB open |
| Every phase has explicit success/failure/interruption classification | M3.3 | Unchanged; new clean-session phase added only as proposal |
| Missing/corrupt/partial/non-contiguous state or fingerprint mismatch → UNRESOLVED, block | M3.4 | Unchanged; no waiver for ordinary writes |
| Main DB hash alone insufficient while sidecars may exist | M3.4; WAL §2.1 | Unchanged; composite main+sidecar definition |
| Only positively verified CLEAN_NEVER_RESTORED / CLEAN_AFTER_RESTORE permits normal startup | M3.5 | Unchanged |
| Failed/interrupted restore: no service, no overwrite of original preservation copy | M3.6 | Unchanged |
| Process crash, power loss, reboot recovery | M3.7 | B blocks when active; no automatic recovery |
| State storage medium/implementation still OPEN | M3.8; O1/O4 | Unchanged; unresolved |
| No automatic recovery or rollback may bypass Human authority | M4 | Unchanged; B never auto-reseals UNRESOLVED |

## 2. New decisions needed for the recommended O5 resolution

| Proposal | New decision requested | If accepted |
| --- | --- | --- |
| **HD-02-O5-N1** | Adopt **Option B — clean-shutdown baseline reseal** as the O5 mechanism. | Adds M3.9 and WAL 1.1.1 §2.2/§2.9 language; closes O5 via accepted amendment. |
| **HD-02-O5-N2** | Add and require non-clean state `NORMAL_SESSION_ACTIVE` persisted before opening a normal DB connection; never allowed for normal startup. | Enables normal writes without claiming the old clean fingerprint matches. |
| **HD-02-O5-N3** | Permit automatic *policy-level* baseline advancement only on a certified quiescent clean shutdown, **and only while the HD-03 Exclusive Reseal Window is held continuously** from before final state observation through fingerprint calculation, durable record publication and durability verification: writers stopped, all connections closed, no new connection/open by another process or code path, actual main+sidecar state observed, same clean class with generation +1, durable verified record. Release only after that verification. If HD-03 cannot guarantee the property, resealing is unavailable. | Does not give per-event Human approval; it is a mechanism policy decision. Not recovery/rollback. Still blocked on HD-03. |
| **HD-02-O5-N4** | On any crash, power loss, failed/ambiguous shutdown or mismatch: stay `NORMAL_SESSION_ACTIVE`/UNRESOLVED; no automatic reseal; separate explicit Human decision required. | Preserves fail-closed behavior after abnormal exit. |
| **HD-02-O5-N5** | Define `baseline_generation` as the positive ordinal of a successfully sealed clean baseline within immutable `database_lineage_id`: Bootstrap creates generation 1; +1 exactly per successful clean-shutdown reseal or successful restore clean completion; strictly monotonic and contiguous; never reset/reused/decremented within the lineage; separate from `bootstrap_id`, `restore_lineage_id` and `state_record_sequence`; not content proof. | Baseline generation can advance only through N3; invalid generation records are UNRESOLVED; evidence schema remains HD-04. |
| **HD-02-O5-N6** | If any non-B option is chosen, require its own Human approval; do not treat generation/epoch as a substitute for the content-fingerprint match without a new definition. | Prevents silent weakening of accepted M3.4/M3.5. |

## 3. Options that do not require changing accepted wording

If implemented with their barriers, **A** (per-commit external reseal), **B**
(clean-shutdown reseal), and **D** (manual post-shutdown reseal) can preserve the
accepted M3 invariant. A and D remain viable but not recommended (cost and
operator burden). **C** (transactional generation) is conditional only: it
requires a new Human-approved meaning of matching/composite proof and is not
represented as compliant today.

## 4. Still OPEN after this research

- HD-03 lock set, acquisition order, lifecycle, ownership and release, and the
  **Exclusive Reseal Window capability** required by O5-N3 (see the R2 HD-03
  dependency clarification). Until HD-03 guarantees it, clean resealing is
  unavailable and active/unresolved startup stays blocked.
- HD-04 reporting/evidence schema.
- HD-02-O1 bootstrap storage/trust mechanism.
- HD-02-O2 exact sidecar quarantine/recovery mechanics.
- HD-02-O3 platform durability capability/failure behavior.
- HD-02-O4 remaining implementation-specific state questions.
- HD-02-O6 retention parameters (no fixed duration/capacity limit).
- All E-10, HD-02 acceptance points, BK-01..06, LL and any operational tests
  remain unexecuted.

## 5. Consequence if no new O5 decision is accepted

The accepted M3 rule remains as written: after a legitimate ordinary write,
the previously recorded clean fingerprint no longer matches; the next startup
must be **UNRESOLVED and block**. Waiving the mismatch would violate M3.4 and
is not permitted. This report recommends approval of Option B but does not
take that decision.
