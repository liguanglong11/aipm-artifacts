# HD-02-O5 — Crash-Point Matrix by Option

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

All rows are conceptual/unexecuted design cases. They are not test evidence.
Classification uses the accepted M3 rule: missing/corrupt/partial/non-contiguous
record or fingerprint mismatch = **UNRESOLVED → block service**; only a
positively verified `CLEAN_NEVER_RESTORED` or `CLEAN_AFTER_RESTORE` allows
normal startup.

## 0. Common rule

If the state record says active/non-clean, or is lost/corrupt/partial, or the
current composite fingerprint (main SHA-256 + actual WAL/SHM state) does not
match the sealed clean baseline, **block**. Do not infer clean from absence
or from "no crash happened".

## 1. Option A — per-commit external reseal

Assumed order for each ordinary write (or coalesced write interval): durable
`NORMAL_SESSION_ACTIVE` → SQLite commit → quiescence → full composite
fingerprint → durable new `CLEAN_*` baseline. The active record must be durable
before any DB write and a new clean record must not precede its commit.

| ID | Crash point | Durable state at crash | Observation after restart | Classification/action |
| --- | --- | --- | --- | --- |
| A-01 | Before writing active record; no DB change | old sealed clean | Old fingerprint still matches | Normal Gate may run after re-verification |
| A-02 | During atomic record replacement to active | Either old sealed clean or new active | If old and DB unchanged → match; if new active → not clean | Old case may start normally; active case blocks; partial record → UNRESOLVED |
| A-03 | Active record durable, before write begins | `NORMAL_SESSION_ACTIVE` | DB may be unchanged | **Block** (false negative) |
| A-04 | During SQLite transaction, before commit | active | SQLite either old or rollback; fingerprint not clean | **Block** |
| A-05 | Commit returns, before fingerprint computation | active | DB/WAL contain committed write; old fingerprint no longer matches | **Block**; never classify with old clean |
| A-06 | During fingerprint computation or record write | active | Record still non-clean/partial | **Block**; partial new record corrupt → UNRESOLVED |
| A-07 | New clean baseline written but not durably synced | active (old) or incomplete new | After reboot old active or missing/partial | **Block**; a fully durable new record may be used only after re-verification |
| A-08 | After new clean record + file/dir sync successful | new clean | Fingerprint matches new committed state | Normal startup may be attempted after verification |
| A-09 | During or after automatic checkpoint, schema operation, vacuum or any non-commit byte change | active (if operation was bracketed) | main/WAL changed without logical commit | **Block** until a new verified clean record exists; checkpoint must be included in the protocol |
| A-10 | A writer bypasses the active barrier and commits | old clean record preserved | fingerprint mismatch | **UNRESOLVED → block** (safe, but barrier enforcement failed; fix protocol) |

**Record ahead/behind:** a clean record ahead of a commit is prohibited; a clean
record may lag (crash) and then M3.4 blocks. Active state is conservative and
may block even if no write occurred.

## 2. Option B — clean-shutdown reseal

Assumed order: clean verified → durable `NORMAL_SESSION_ACTIVE` → open normal
DB/write freely → graceful shutdown → stop writers → close all connections →
observe actual files → full composite fingerprint → new clean baseline record
with next generation → file+directory sync → shutdown complete.

| ID | Crash point | Durable state at crash | Observation after restart | Classification/action |
| --- | --- | --- | --- | --- |
| B-01 | Before active record is durable; no connection opened | old sealed clean | old fingerprint matches unchanged DB | Normal startup may retry after re-verification |
| B-02 | During active record update | old sealed clean or new active (or partial record) | DB unchanged | old clean may start normally; active/partial blocks |
| B-03 | After active record durable, before opening DB | `NORMAL_SESSION_ACTIVE` | No writes yet | **Block** (false negative) |
| B-04 | During any ordinary commit or WAL write | active | DB/WAL may contain new committed data | **Block**; old clean baseline is not valid |
| B-05 | During automatic checkpoint or WAL/SHM lifecycle transition inside the normal session | active | Main/WAL bytes may have changed without a new logical commit | **Block**; never compare to old sealed fingerprint |
| B-06 | During graceful drain (service stopping/unclosed transactions) | active | Some connections may still have committed; others not | **Block**; do not clean-seal until all connections are closed |
| B-07 | After all connections closed, during fingerprint computation | active | DB quiescent but record still active | **Block**; recomputation may continue only within authorized shutdown flow |
| B-08 | During new clean record write/atomic replacement | active (old) or partial new record | Clean fingerprint may not be durable | **Block**; partial → UNRESOLVED |
| B-09 | After new clean record is fully durable but before process exit | new clean | DB quiescent; fingerprint is of closed state | Next startup may re-verify and proceed |
| B-10 | Power loss after a successful clean-shutdown seal | new clean | If record and DB persisted, matches; otherwise old active/partial | Match verified → allowed; mismatch → UNRESOLVED |
| B-11 | A new connection opens between final close and fingerprint capture | active | Fingerprint may be of changing file | Invalid shutdown; classify UNRESOLVED; do not seal clean |
| B-12 | Process kill, power loss, abnormal termination without a complete clean shutdown | active | Current state not proven clean | **Block**; no automatic reseal |
| B-13 | State record missing/corrupt at any time | unknown | Bootstrap/record invalid | **UNRESOLVED → block**; no absence-based clean |
| B-14 | Clean record says old fingerprint but DB changed without active record (protocol violation/manual write) | sealed clean | fingerprint mismatch | **UNRESOLVED → block** |

**Record ahead/behind:** active is written before opening normal service and is
intentionally non-clean. The new clean baseline is written only after quiescent
observation; before then the active record blocks. There is no clean record
ahead of actual state.

## 3. Option C — transactional generation/epoch (conditional)

Assumed: the generation marker and data are changed in the same SQLite
transaction. This option is **not currently a compliant replacement for M3**
because a generation/epoch is not a content fingerprint unless Human accepts
a new proof definition.

| ID | Crash point | Durable state at crash | Observation after restart | Classification/action |
| --- | --- | --- | --- | --- |
| C-01 | Before transaction commit (generation/data uncommitted) | previous committed generation | SQLite rolls back both marker and data | Previous valid state remains; current M3 content-fingerprint check still applies |
| C-02 | After commit before any external/bootstrap update | committed generation + committed data | No split marker/data window if same SQLite transaction | Would still need an accepted predicate proving content identity; current fingerprint comparison would mismatch → UNRESOLVED |
| C-03 | During checkpoint/WAL lifecycle | committed generation follows WAL | Marker in WAL is atomic with data | Same: generation survival does not prove content match without new definition |
| C-04 | A write path increments data without generation, or resets/drops marker | marker may look valid | Change not represented by proof | Possible false accept; requires universal write-path enforcement; unknown → UNRESOLVED |
| C-05 | Power loss before/after commit | SQLite atomic result (old or new pair) | Generation matches data by construction | Safety requires accepted chain/proof definition; not established |

**Record ahead/behind:** the marker is inside the same database transaction,
so there is no external record timeliness window. The unresolved question is
proof sufficiency, not atomicity.

## 4. Option D — manual baseline reseal after clean shutdown

Assumed same shutdown protocol as B, but after a clean shutdown the system
does **not** automatically write a new clean baseline. The state remains
active/unresolved until a separately authorized Human procedure re-seals.

| ID | Crash point | Durable state at crash | Observation after restart | Classification/action |
| --- | --- | --- | --- | --- |
| D-01 | Any crash before/during normal session | active | DB/WAL may be changed | **Block**; same as B-03..B-06 |
| D-02 | Clean shutdown completes; no auto reseal | active | Quiescent state but no positive clean record | **Block** until an authorized human reseal procedure is recorded |
| D-03 | During manual verification/reseal | active | Partial/manual record may exist | **Block**; only complete validated new clean record allows next start |
| D-04 | Manual new clean record after verifying closed state and saving old issues | new clean | Fingerprint matches | Normal startup may proceed after standard verification |
| D-05 | Crash after manual clean record | new clean | match only if record is durable and actual state unchanged | Verify; mismatch → UNRESOLVED |
| D-06 | Human authorization absent | active | — | **Prohibited** to reseal; block |

## 5. Cross-option summary

- A and B both require a durable active barrier before ordinary writes. A pays
  full-hash cost per committed write; B only at clean shutdown and next startup.
- B preserves M3 exactly: every unclean window is non-clean and blocks; no
  automatic recovery or rollback. A new Human decision is still needed to adopt
  the baseline advancement rule and add the non-clean active state.
- C is atomic but relies on a different proof (generation/epoch) and requires a
  new Human definition; it cannot be called M3-compliant as written.
- D is safe but has a Human-operating-cost barrier.

None of these matrices is an executed test. The exact proposal text is in
`HD_02_O5_ADR_WAL_CHANGE_PROPOSAL_20261216.md`.

## 6. R2 required cases — HD-03 exclusive reseal window and N5 generation

**R2 minimal clarification:** this section adds the independently reviewed
HD-03 and O5-N5 cases. Where it is more specific than §§1–4, this section
controls; Options A/C/D are not re-analysed and no earlier result is reopened.
The precondition is the property in
`HD_02_O5_R2_HD03_EXCLUSIVITY_DEPENDENCY_20261216.md`: no other process/code
path can open a DB connection or change DB/WAL/SHM, with the exclusion held
continuously from before final state observation through durable clean-record
verification, and released only afterwards.

| ID | Scenario | Durable state before crash | What can be known after restart | Startup allowed? | Reseal permitted? | Human intervention required? |
| --- | --- | --- | --- | --- | --- | --- |
| R2-B01 | Crash after writers stopped, before all connections close | `NORMAL_SESSION_ACTIVE` | At least active state persists; active connections/rollback state not proven closed | **No** | **No** | **Yes** — cannot infer clean shutdown |
| R2-B02 | Crash after all connections closed but before HD-03 exclusion established | `NORMAL_SESSION_ACTIVE` | Connections were closed at one point, but no exclusion/proof covers the gap; a new connection may have opened | **No** | **No** | **Yes** |
| R2-B03 | Another process attempts to open the DB during resealing | `NORMAL_SESSION_ACTIVE` + HD-03 exclusion | If exclusion actually denied it and continuity/no-effect is proved: attempt had no effect. If it opened or cannot be proven: safety property failed → `UNRESOLVED` | **No**; for a proved-denied attempt, the shutdown flow may continue, not startup | Only if exclusion stayed continuous and denied access; otherwise **No** | **Yes** on any actual open or uncertainty |
| R2-B04 | Crash during fingerprint calculation | `NORMAL_SESSION_ACTIVE`, exclusion held | Active record remains; no verified clean publication | **No** | **No** | **Yes** |
| R2-B05 | Crash after fingerprint calculation, before generation publication | `NORMAL_SESSION_ACTIVE`, exclusion held | A fingerprint may have existed in volatile state only; no durable clean baseline | **No** | **No** | **Yes** |
| R2-B06 | Crash during state-record publication | active or partial/unverified new clean record | Record is partial, corrupt, or its verification is not established → `UNRESOLVED`; old active may remain | **No** | **No** | **Yes** |
| R2-B07 | Crash after publication, before durability verification | `NORMAL_SESSION_ACTIVE`; a candidate new clean record may exist | Verification did not complete; an unverified record is not a valid clean baseline | **No** | **No** | **Yes** |
| R2-B08 | Crash after successful publication and durability verification, before exclusion release | verified new `CLEAN_*` record | Clean record and observed fingerprint can be rechecked after restart | **Yes only after normal startup re-verification and Gates** | **No new reseal** until a new clean session is started and properly stopped | **No** for standard recovery/startup; escalate on mismatch |
| R2-B09 | Restore followed by clean reseal | after restore: `CLEAN_AFTER_RESTORE`, generation *n*; then `NORMAL_SESSION_ACTIVE` → shutdown | Gen *n+1* clean baseline with linked restore lineage; verify record/fingerprint | **Yes** only as normal clean startup after verification | **Permitted** through the same HD-03-constrained clean-shutdown flow | **No** if policy accepted and all checks pass |
| R2-B10 | Duplicate or stale generation record | conflicting/stale record(s); actual state may be clean or unknown | Cannot identify a unique valid latest baseline → `UNRESOLVED`; no "highest wins" inference | **No** | **No** | **Yes** |
| R2-B11 | HD-03 capability unavailable or lost (before/during reseal) | `NORMAL_SESSION_ACTIVE`, or `UNRESOLVED` after loss | No continuous exclusion proof; no clean baseline may be produced | **No** (state stays ACTIVE/UNRESOLVED) | **No** | **Yes** |
| R2-B12 | Crash after exclusion established, before final state observation/fingerprint starts | `NORMAL_SESSION_ACTIVE`, exclusion held | Active record persists; no clean baseline | **No** | **No** | **Yes** |
| R2-B13 | Crash during HD-03 exclusion acquisition | `NORMAL_SESSION_ACTIVE` | Whether exclusion was acquired/continuous is unknown; no clean publication | **No** | **No** | **Yes** |

R2-B08 follows the accepted M3 rule: only a positively verified clean record
and matching composite fingerprint permits normal startup. "No new reseal" is
not a block on normal startup itself. All other rows leave active/UNRESOLVED
or unverified state and block startup. No automatic action clears those rows.
