# HD-02-O5 — Clean-Baseline Composite Fingerprint Advancement

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

Scope: focused technical research on HD-02-O5 only.

**R2 minimal clarification (2026-12-16):** this revision does not reopen the
option analysis. It adds precise O5-N5 generation semantics and makes the
clean-shutdown reseal conditional on the HD-03 Exclusive Reseal Window.
See `HD_02_O5_R2_N5_GENERATION_SEMANTICS_20261216.md`,
`HD_02_O5_R2_HD03_EXCLUSIVITY_DEPENDENCY_20261216.md` and
`HD_02_O5_R2_WAL_SIDECAR_CONSISTENCY_20261216.md`. No new policy is accepted.

## 0. Recommendation

**Recommended: Option B — clean-shutdown baseline reseal with a pre-write
active-session barrier.** It preserves the accepted HD-02-M3 fail-closed
invariant at the cost of availability: after any abnormal exit the service
blocks in UNRESOLVED. It does not attempt to atomically update an external
fingerprint on every SQLite commit.

**R2 precondition:** Option B is technically sound for continued
consideration but **cannot be used until HD-03 supplies the required
exclusive-lifecycle property — the **HD-03 Exclusive Reseal Window** defined in
the R2 HD-03 clarification**. All normal-service writers stopped and all
connections closed are necessary observations, not proof that no other
process/code path can reconnect. The HD-03-required exclusion must be held
continuously through final state observation, fingerprint calculation,
durable record publication and durability verification; only then may it be
released. If HD-03 cannot guarantee this, clean resealing is unavailable and
the state remains ACTIVE/UNRESOLVED with startup blocked. No lock design is
chosen there.

This is a **new design recommendation requiring Human approval**, not an
accepted requirement. If Human does not approve a new baseline-advance mechanism,
O5 remains OPEN and the safe existing behavior is: after an ordinary write,
the old clean fingerprint no longer matches, so startup must be UNRESOLVED.
The accepted M3 requirement is not waived by this report.

Three designs can preserve M3 when implemented under their stated boundary:
**A** (per-commit reseal), **B** (clean-shutdown reseal), **D** (manual
reseal). A is operationally impractical; B is recommended; D is the safe
fallback. Option C (transactional generation/epoch) is technically interesting
but cannot replace the accepted content-fingerprint match without a new Human
definition; it is conditional, not a currently compliant answer.

## 1. What is fixed by Human acceptance

From 2026-12-16 accepted HD-02-M1..M6:

- Startup requires a positive valid Bootstrap/current state record and
  matching composite fingerprint.
- Missing, corrupt, partial, non-contiguous state or fingerprint mismatch
  means UNRESOLVED and blocks startup.
- Only positively verified `CLEAN_NEVER_RESTORED` or
  `CLEAN_AFTER_RESTORE` permits normal startup.
- A main-DB hash alone is insufficient while sidecars may exist.
- No automatic recovery or rollback may bypass Human authority.
- State storage medium and implementation mechanism remain OPEN.

The current candidate definitions implement those requirements as:

- **Composite fingerprint** = canonical main-DB SHA-256 **plus actual
  sidecar state**: `-wal` presence/size/digest where present, and `-shm`
  presence/identity metadata (WAL_BACKUP_SPEC 1.1.0 §2.1).
- `CLEAN_NEVER_RESTORED` and `CLEAN_AFTER_RESTORE` are the only terminal
  clean states that permit normal startup (ADR v0.4.0 M3.1–M3.5; WAL §2.2).
- HD-02-O5 is explicitly OPEN: after a normal committed write, a previously
  recorded clean fingerprint no longer matches the changed database state.
  No automated baseline movement was defined.

## 2. The O5 problem

Let `F(state) = SHA-256(main DB bytes) + sidecar state` be the candidate
composite fingerprint. After any ordinary committed write:

- the main file and/or `-wal` content changes; a checkpoint may move WAL
  content into the main file and change its SHA-256 even without a new logical
  transaction; and
- unchanged `-shm` is still transient metadata, not a logical anchor.

If the state record still says `CLEAN_*` with the old fingerprint, the accepted
M3 rule says the mismatch is UNRESOLVED. Accepting it "because this was just a
normal write" would silently waive M3.4. No such waiver is permitted.

The O5 design question is therefore:

> By what **authorized, durable transition** may a clean baseline fingerprint
> reach a new value after ordinary non-restore writes, so that the next
> startup has a positive record that matches the current state, while any
> crash, power loss or unproven transition still fails closed?

Two hard facts constrain every answer:

1. SQLite guarantees atomicity of **its own transaction**, not atomicity
   between that commit and a separate state-record file. `os.replace` is
   atomic for one file name, not a multi-file transaction.
2. The available SQLite counters are not a durable whole-state content proof:
   the file change counter might not increment on each WAL transaction,
   `PRAGMA data_version` is connection-local, `schema_version` tracks schema
   only, and WAL-index `iChange` lives in a SHM file that is not crash-durable
   content and is never fsynced. See O5-S2…S4 and O5-S7 in the source register.

## 3. Viable options

### Option A — Commit-coupled external reseal (write-through)

**Concept.** Every ordinary write is bracketed by the state record: mark a
non-clean active state durably before mutation; perform the SQLite commit;
after the writer is quiescent, recompute the full composite fingerprint and
write a new clean baseline with the next generation.

**Atomicity relative to SQLite commit.** None. The record update occurs after
the commit returns; it is a separate filesystem action. The design is safe
only because it never treats the window as clean: a crash before the new
fingerprint is durable leaves the active state and blocks startup.
Recording a new fingerprint before the commit is prohibited.

**Crash between DB commit and record update:** the record is active/old; the
startup classification is UNRESOLVED. This is a false negative (blocked
service) but not a false accept.

**Power loss / reboot:** durable record order (active → commit → new
fingerprint → fsync) yields the same fail-closed result; it requires the
record to be durable before any writer starts.

**WAL/sidecar lifecycle:** after every commit, the fingerprint must include
the actual `-wal` state. SQLite may auto-checkpoint at commit or when the
last connection closes, changing the main file and WAL bytes without a new
logical commit. Every permitted checkpoint must therefore also be covered by
the same bracket or disabled/controlled. Multiple writers or unpredictable
auto-checkpoint timing complicate this substantially.

**Record ahead/behind:** the record must never be ahead (a clean fingerprint
must not be written before the committed DB state exists); it is normally
behind until the post-commit fingerprint is durable. The intermediate active
record blocks service.

**Startup false-positive/false-negative:** if the pre-write active barrier and
post-commit full fingerprint are enforced, no false accept is possible other
than a SHA-256 collision; interruptions cause false negatives. If a writer
bypasses the barrier, a crash can leave an old clean record with a mismatched
DB (blocked by M3.4) — safe, but the design must then still block.

**Performance and complexity:** a full DB/file scan and sync per committed
write (unless multiple commits are batched into a quiescence interval) is
O(database size) per commit. It is unsafe to use a cheap non-content counter as
a substitute. High complexity: every write path, auto-checkpoint and possibly
schema change must be wrapped. Practical only for very small, rare writes.

**M3 compliance:** can satisfy M3 only with an enforced durable active barrier
and post-commit full verification. **Viable but rejected as the recommended
primary design on performance/complexity.**

### Option B — Clean-shutdown baseline reseal (recommended)

**Concept — sealed clean state.** `CLEAN_NEVER_RESTORED` /
`CLEAN_AFTER_RESTORE` are *sealed* states: a matching fingerprint and a
positive record exist, but no ordinary writer may open the DB. On a verified
clean startup, before opening any normal service connection, durably record a
new non-startup state **`NORMAL_SESSION_ACTIVE`**. Only then may ordinary
writes run. During this state no clean-baseline match is claimed.

On a controlled shutdown, and only when HD-03 provides the required
exclusive-lifecycle capability: stop accepting new work; wait for all SQLite
connections to finish and close them; then establish and hold the HD-03
application-layer exclusion continuously from before final state observation
through fingerprint calculation, state-record publication and durability
verification. No new database connection may be opened by another process or
code path during that span. Under that exclusion, verify actual main/WAL/SHM
state, compute the new full composite fingerprint, write a new clean baseline
record of the same state class (`CLEAN_NEVER_RESTORED`/
`CLEAN_AFTER_RESTORE`) with the next baseline generation, and durably verify
it. Only then may the exclusion be released and the DB be considered sealed
clean again. If the process crashes at any point before durable verification,
`NORMAL_SESSION_ACTIVE` remains and the next startup is UNRESOLVED.

**Atomicity relative to SQLite commit.** The baseline advance is not an
atomically coupled state-record write on every commit; it deliberately occurs
after all DB connections are closed and there is no writer. The active state
is recorded before the first connection is opened; that earlier record may be
"ahead" of any actual write and is conservative (it can only block).

**Crash between DB commit and state-record update.** Any crash after the
active record exists leaves `NORMAL_SESSION_ACTIVE`, regardless of whether a
particular commit occurred; startup classifies UNRESOLVED. No new clean
fingerprint is written during the active interval.

**Power loss / reboot.** All relevant state changes are durable records
(active state persisted before opening; new clean record written and synced
after quiescence). A power loss before a durable new clean record leaves the
active state and blocks. A power loss after it sees a state that was observed
at quiescence. The design must not rely on volatile memory.

**WAL and sidecars.** Fingerprinting happens after connections are closed and
the actual `-wal`/`-shm` files have been observed, not assumed. A normal
last-close may checkpoint and delete the WAL; if it remains, it is included in
the fingerprint exactly as present. No new connection may open between the
last close and fingerprint capture. If a checkpoint is to be forced for a
stable shutdown state, it must complete before the fingerprint is computed.

**R2 WAL clarification.** SQLite WAL commits can be in the WAL without yet
having updated the main file, and checkpointing can be blocked or incomplete
because of active readers; a checkpoint command or success return alone is
not proof that every sidecar-lifecycle condition is satisfied. If the
optional shutdown path invokes a checkpoint, its documented result (not the
call attempt) and actual post-checkpoint main/WAL/SHM state must be checked.
If it does not invoke one, actual WAL state is included in the fingerprint.
Residual sidecars after a checkpoint are handled under the accepted HD-02-M2
rules (verify and quarantine rather than blindly delete), not by assuming the
last close or a checkpoint call was sufficient. See the R2 WAL clarification.

**Record ahead/behind.** The clean record is written only after the closed
state is observed; it cannot be ahead. It describes the then-current actual
bytes. The active record precedes any write and may temporarily describe a
"no writes yet" phase — it is intentionally non-clean and never authorizes
startup.

**Startup false-positive/false-negative.**

- False positive would require a crash to leave a clean record that matches
  an out-of-date state. The active barrier and post-quiescence re-check
  prevent that; a stale clean record produces a mismatch → UNRESOLVED.
- False negatives are expected: crashes, unclean termination, errors during
  shutdown, or a failed fingerprint/sync all block startup. This is the
  accepted fail-closed cost.

**Performance and complexity.** One full main+sidecar hash is required at
startup against the recorded clean baseline, and one at a successful clean
shutdown to create the next baseline. No per-commit hash is required. Startup
latency and shutdown latency are O(database size); memory can be bounded with
streaming hashing. Complexity is moderate but requires a reliable orderly
shutdown, quiescence barrier and state record update (with fsync and directory
sync) — none of which may be mistaken for a recovery or rollback.

**M3 compliance.** Preserves all accepted M3 clauses if Human accepts this
extension: `CLEAN_*` remains the only state permitting normal startup; the
active state never permits it; a crash leaves UNRESOLVED and never auto-reseals.
The baseline advancement is not a recovery or rollback and does not clear any
UNRESOLVED state.

### Option C — Transactional generation/epoch certificate (conditional)

**Concept.** Put a small control record inside the SQLite database (for
example a generation/epoch row) and require every ordinary write transaction
to increment it in the *same* SQLite transaction (application write gateway
or database triggers). A separate Bootstrap record would name the lineage
(epoch) and anchor. Because the marker is part of the database, its update is
covered by the same WAL commit and recovery as the data; a crash cannot
expose "new data + old marker" or "new marker + old data". This is the only
option where the state marker can be exactly atomic with a SQLite commit.

**But it does not provide the accepted content fingerprint by itself.**
A generation number/counter is not a cryptographic digest of the database
content; a counter can advance for a no-op, be reset, or miss a write that
bypasses the mandated path. It cannot establish "matching composite
fingerprint" as currently defined. Adopting it would require Human to accept
a new certificate model (e.g. an authenticated, append-only commit chain) and
a new definition of what is matched. That is a new decision, not something
this research can assume.

**Atomicity relative to SQLite commit.** Yes for the marker alone if it is
inside the same SQLite transaction; no external transactional coupling is
needed. Ordinary SQL, DDL, `VACUUM`, alternate connections, trigger removal and
direct SQLite access still have to be constrained; the current threat model
does not make all writers benign.

**Crash between DB commit and state-record update.** No separate window for
the in-DB marker. But if the external Bootstrap/lineage record is expected to
record a new value, that update cannot be atomic; the model must not require
one.

**Power loss / reboot and WAL.** SQLite's atomic commit protects both marker
and data. The marker lives in WAL frames as well and obeys checkpoint/WAL
lifecycle. But a marker/generation surviving is not proof of content identity;
and `PRAGMA data_version`, file-change counter, `schema_version` and we didn't
use wal-index `iChange` are not durable substitutes (see §4).

**Record ahead/behind.** The marker is in the committed database, so there is
no cross-file ahead/behind window. The trust problem moves to whether the
marker truly and completely reflects all ordinary writes.

**False-positive/false-negative risk.** A non-updated or reset marker can
produce a false "clean" acceptance. A content-based fingerprint mismatch
would not be checked unless the whole DB is still scanned. This would weaken
the accepted M3 fingerprint-match rule.

**Performance and complexity.** Potentially O(1) state lookup at startup and
O(1) per transaction, but high semantic and implementation complexity:
instrument all writable SQLite paths, DDL, controls, unauthorized writers;
define authentication/chain proof; handle snapshot restore and restore itself
replacing the marker; likely schema changes. **Conditional only — not
recommended and not currently M3-compliant without a new accepted definition.**

### Option D — Manual baseline reseal after a clean shutdown (safe fallback)

**Concept.** Like Option B, but after a controlled shutdown the system **does
not** automatically write a new clean baseline. The state remains
`NORMAL_SESSION_ACTIVE` / unresolved; startup blocks. A separately authorized
Human procedure verifies the quiescent state and records the new clean baseline
generation. No automatic advance exists.

**Atomicity/crash/etc.** Same as B: before any writer starts the active state
is durable; after any crash the active state remains and startup is
UNRESOLVED; any manual reseal must itself use an atomic, durable state-record
update and must not overwrite the DB while another writer exists.

**WAL/sidecar and record order.** Same as B: the new clean record is allowed
only after writers have stopped, all connections are closed and the actual
main/WAL/SHM state has been observed and fingerprinted; WAL and checkpoint
activity during the normal session remains non-clean. The record is never
ahead of observed state: it stays active until the verified manual reseal.

**Performance and complexity.** Full composite fingerprint at a clean
startup boundary plus operator manual confirmation at shutdown; no per-commit
hashing. The main cost is procedural/availability, not compute.

**Trade-off.** Highest operator burden; safe fallback if Human does not
approve automatic clean-shutdown resealing. It remains viable and satisfies
M3, but is not recommended for routine production use.

## 4. Options rejected, and why

| Option | Why rejected / classification |
| --- | --- |
| Accept a clean record with old fingerprint after ordinary writes (waive mismatch) | Directly violates accepted M3.4. **Invalid.** |
| Treat "no record" or absent fingerprint after a normal write as clean | Directly violates M3.4/M3.5 positive-evidence rule. **Invalid.** |
| Update the fingerprint record **before** SQLite commit so it is "ahead" | The state record must not describe a committed state that does not yet exist; no atomic cross-file commit. Safer only as non-clean active intent, not as clean. **Rejected as a clean mechanism.** |
| Separate attached SQLite state database updated in the same transaction | SQLite documents multi-database WAL transactions as atomic per database, not across the set (O5-S7). **Not a valid atomic guarantee.** |
| `PRAGMA data_version` as cross-restart generation | Documented as connection-local and only meaningful comparing the same connection over time (O5-S4). **Not persistent evidence.** |
| File change counter as per-commit generation | Documented to be incremented when file is unlocked after modification, but "might not be incremented on each transaction in WAL mode" (O5-S2). **Insufficient.** |
| `PRAGMA schema_version` as ordinary-write generation | Only increments on schema changes (O5-S5). **Does not track DML.** |
| WAL-index `iChange` as durable generation | SHM is not database content, not required for crash recovery, never fsynced (O5-S3). **Transient index only.** |
| File mtime/size/inode/size-only "fingerprint" | Metadata can change independently of logical content and is not a content proof; false accepts. **Insufficient.** |
| Full hash at startup but never write a new matching baseline | All normal writes then block; it is a safety behavior, not a solution. **Not a resolution.** |
| Rewrite baseline automatically on a mismatched startup | Treats mismatch as approval; violates M3.4 and can bless corruption. **Invalid.** |
| Per-commit partial/dirty-page incremental hash without enumerated change proof | No supported SQLite API that enumerates all changed pages or effects (including checkpoints, DDL, VACUUM) for this purpose; would be a large unproven system. **Not selected for this review.** |

## 5. Comparison summary

| Criterion | A — per-commit external reseal | B — clean-shutdown reseal (recommended) | C — transactional generation | D — manual reseal |
| --- | --- | --- | --- | --- |
| Atomic with SQLite commit? | No; bracket/active state + post-commit hash | No; active barrier then post-quiescence hash | Yes for in-DB marker (but not content proof) | No; post-quiescence manual |
| Crash after commit before record | Active → UNRESOLVED | Active → UNRESOLVED | Marker committed; content-proof issue | Active → UNRESOLVED |
| Power-loss/reboot coverage | Must rely on durable active state; safe only then | Durable active/clean records required | Marker atomic with data, but lineage proof not established | Same as B, with Human gate |
| WAL/checkpoint impact | Must include every checkpoint, not only commits | Fingerprint actual closed state; includes/checkpointed WAL | Marker in WAL is atomic with data | Same as B |
| Record ahead/behind | Intentionally active before write; no clean ahead | Active before open; clean after observed quiescence | Marker in data committed atomically | Same as B |
| False-positive risk | None with enforced barrier/hash | None with enforced barrier/hash | Not established; counter bypass possible | None with proper manual verification |
| False-negative risk / cost | Crash blocks | Crash blocks | Could auto-continue without block if accepted model | Any interruption blocks; manual release required |
| Full DB hash each startup? | plus each commit | yes at each clean startup + clean shutdown | no (but requires new meaning) | yes at clean startup |
| Performance | O(DB) per commit → impractical | O(DB) per clean boundary only | O(1) if trust model accepted | O(DB) per clean boundary + operator time |
| Implementation complexity | Very high | Moderate | Very high; app-wide enforcement and new proof | Moderate + Human process |
| Satisfies accepted M3 as written? | Yes with barrier | Yes with new O5 rule | **Not without new Human definition** | Yes with new O5 rule |
| Verdict | Viable, not recommended | **Recommended for Human approval** | Conditional; needs new semantics | Safe fallback |

## 6. Recommendation rationale

Choose **Option B** because it anchors the fingerprint advance where SQLite
guarantees no transaction is in flight: after all connections are closed.
It does not pretend that a state file can participate atomically in every
SQLite commit. It keeps a clean baseline genuinely comparable to actual bytes,
with a positive record and generation.

The decision necessarily adds a new operational rule and state. The existing
accepted M3 clauses remain unchanged; the new rule adds an explicit
`NORMAL_SESSION_ACTIVE` interval and permits only a **verified clean-shutdown
reseal**. It is not automatic recovery and does not clear UNRESOLVED: an
unclean exit always blocks.

This recommendation depends on new Human approval. It is **not** a retroactive
interpretation of M3. If Human chooses not to adopt it, O5 remains OPEN and
the existing fail-closed behavior (blocked startup after ordinary writes) is
the only accepted rule; Option D is the safe manual alternative.

The exact clause-level change proposal is in
`HD_02_O5_ADR_WAL_CHANGE_PROPOSAL_20261216.md`. No official or candidate
spec is edited by this research. The per-option crash cases are in
`HD_02_O5_CRASH_POINT_MATRIX_20261216.md`.

## 7. Accepted requirements vs new decisions

| Topic | Status |
| --- | --- |
| Positive Bootstrap/current reference, UNRESOLVED on missing/corrupt/mismatch, only CLEAN_* permits normal startup, composite main+sidecar fingerprint, no auto recovery/rollback | **Accepted — unchanged** |
| Adoption of clean-shutdown reseal (Option B), `NORMAL_SESSION_ACTIVE` before any ordinary write, full fingerprint only at quiescent boundaries | **New decision required — not accepted** |
| Authorizing automatic decision-making that writes a new clean baseline after proven clean shutdown (policy-level, not per-event) | **New decision required** |
| Crash/abnormal-exit handling in B: active remains, UNRESOLVED; no auto reseal; separate Human path | **New decision required** |
| State-record generation/lineage semantics; what exact proof is called "matching" after an ordinary write; clean-baseline generation update rule | **New decision required** |
| HD-03 locks, HD-04 evidence schema, O1 bootstrap storage/trust, O2 sidecar mechanics, O3 platform durability, O4 state implementation, O6 retention parameters | **Still OPEN** |

### New decision list (proposed, not accepted)

- **O5-N1:** Adopt the clean-shutdown baseline reseal model as the O5 resolution.
- **O5-N2:** Add `NORMAL_SESSION_ACTIVE` as a durable non-clean state; persist it
  before opening a normal service DB connection; never allows normal startup.
- **O5-N3:** Permit a new clean baseline only after a verified quiescent
  shutdown, with the HD-03-required exclusive-lifecycle capability held
  continuously from before final state observation through durable
  verification (writers stopped, connections closed, no new connection,
  actual main+sidecar state observed); increment baseline generation and write
  the clean record under the same class (`CLEAN_NEVER_RESTORED` /
  `CLEAN_AFTER_RESTORE`). If HD-03 cannot guarantee the exclusion, this
  permission is unavailable. This policy authorization is not per-event
  Human consent; it is a design decision Human must make in advance.
- **O5-N4:** Any crash, power loss, failed shutdown, fingerprint mismatch or
  missing/corrupt record during `NORMAL_SESSION_ACTIVE` is UNRESOLVED; no
  automatic reseal, no automatic acceptance. A separate explicit Human
  recovery decision is required.
- **O5-N5:** Define `baseline_generation` as the positive ordinal of a
  successfully sealed clean baseline within an immutable
  `database_lineage_id`: generation 1 at Bootstrap; +1 exactly per successful
  clean-shutdown reseal or successful restore clean completion; strictly
  increasing, contiguous and never reset/reused/decremented within the
  lineage; not content proof, not a restore identity and not a record
  sequence. Record continuity uses `state_record_sequence` and fingerprint
  matching stays independent. Duplicate/stale/missing/corrupt/discontinuous
  generation records are UNRESOLVED. See the R2 N5 clarification for the full
  definition and exact proposed wording.
- **O5-N6:** If any option other than A/B/D is considered, require a new
  Human-approved definition of the fingerprint proof; do not treat a
  generation counter as equivalent implicitly.

## 8. Validation and limits

This is document/source analysis only. No SQLite database was opened, read,
modified or copied; no code or SQL operation was executed; no BK-01..06,
LL, E-10 or HD-02 acceptance points were run. Sources are listed in
`HD_02_O5_SOURCE_REFERENCES_20261216.md`; document checks and limitations
are in `HD_02_O5_VALIDATION_AND_LIMITATIONS_20261216.md`.

**Not validated empirically:** actual hashing cost, shutdown duration,
crash/power-loss behavior, filesystem durability, implementation correctness.
**Not accepted:** every new decision above. **No official spec was edited.**
