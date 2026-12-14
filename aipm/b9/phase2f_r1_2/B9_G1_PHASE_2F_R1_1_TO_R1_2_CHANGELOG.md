# B9 G1 Phase 2F — R1.1 → R1.2 Changelog

- Date: 2026-12-14
- Revision type: **STRICT DOCUMENT-ONLY REVISION / RESEARCH CANDIDATE**
- R1.1 baseline: `b6f0ed085bc409eea3a544847f2c8154a7db8cf2`
- R1 baseline: `f8cdc7273c0113ebb6232a7bdd91b9ec4a5d3509`
- R0 baseline: `723d7f993f3c4db11908530dd94029fcb5feb7bf`
- R0 review baseline: `61b8867fcbf46193f998071593f074812278b96c`
- R1.2 candidate file: `B9_G1_PHASE_2F_RESEARCH_PLAN_R1_2_CANDIDATE.md`
- Status: **COMPLETE CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH**
- B+ : **EXPERIMENTAL / RESEARCH ONLY**; R-24: **PROPOSED / NOT ACCEPTED**; G1: **CLOSURE NOT ACHIEVED**; B9: **NOT READY / NOT AUTHORIZED**; A1.1: **NOT AUTHORIZED**; M2.1 baseline: **UNCHANGED**

> This changelog compares R1.1 to the R1.2 candidate only. R1 and R1.1 are preserved unchanged. It does not authorize Phase 2F research, any experiment, prototype, VM action, implementation, risk acceptance or landing. Only plan text/requirements changed. R1.2 answers three independent adversarial review findings: F-01 (BLOCKED/RECOVERY_REQUIRED target-effect boundary), F-02 (anchor idempotency identity/conflict), F-03 (pre-PREPARED crash classification) and updates TX-G1/governance coverage accordingly.

## 1. Input integrity (read-only verification)

R1.1 at commit `b6f0ed085bc409eea3a544847f2c8154a7db8cf2` was read in full and verified byte-for-byte before revision:

| R1.1 file | Bytes | SHA-256 |
| --- | ---: | --- |
| `B9_G1_PHASE_2F_RESEARCH_PLAN_R1_1_CANDIDATE.md` | 89,712 | `e407607d29d70138ae1ac9f94090da88f9d45a1252f1526415f4a662b205bd02` |
| `B9_G1_PHASE_2F_R1_TO_R1_1_CHANGELOG.md` | 14,734 | `365aa119b1884a1dcb71277e83e328e0d4ccbccde3b45a34ea3e21f851c0fdcb` |
| `B9_G1_PHASE_2F_R1_1_FINDINGS_CLOSURE_MATRIX.md` | 16,380 | `1f9ba442d1c4d44d59f62011d55cf86aa58b2549108e4a41aed39914745033d6` |

R1 and R1.1 files are not overwritten, deleted, modified or restaged by this task.

## 2. Section-level R1.1 → R1.2 changes

| R1.1 locus | R1.2 locus | Change | R1.2 issue IDs |
| --- | --- | --- | --- |
| Header: R1.1 candidate metadata | Header: R1.2 candidate metadata | Adds R1.1 baseline commit; marks strict document-only revision of R1.1; keeps COMPLETE CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH. | R12-GOV-01 |
| §1 scope/relationship | §1 updated | R1.2 is a complete standalone candidate; preserves R0/R1/R1.1 objectives and non-goals; no expanded scope; R1.2 does not supersede any historical record. | R12-GOV-01 |
| §5.3 state machine and BLOCKED/RECOVERY_REQUIRED definitions | §5.3 updated; new §5.3.1 | Adds exact target-effect boundary and required `target_effect` field; BLOCKED only when target effect and durability are fully determined; fsync failure after target write cannot be inferred as unchanged; revises state rows, S10–S14, S16, anchor failure, F4 fail-closed and TX-G1. | R12-STATE-01 |
| §5.3 pre-PREPARED handling (only transient PREPARING) | New §5.3.2; §5.3 intro; S01–S07; SD-01–SD-09 | Adds non-formal recovery classifications NO_DURABLE_TRANSACTION and NO_DURABLE_TRANSACTION / ORPHAN_STAGING; seven required pre-PREPARED scenarios; PREPARED journal S07a–S07c split; no auto promotion/target write/reuse; cleanup only independent authorized safe procedure with audit evidence. | R12-PREPREP-01 |
| §5.5 item 2 record identity `(change_id, idempotency_key, record_kind)` and conflict wording | New §5.5.1; §5.5 item 2; §5.5 item 4/7; §6.4 retry; §5.9 | Compares Model A global-unique envelope key vs Model B Change-ID-scoped identity on security/operability/recovery; recommends Model A as candidate (NOT approved); defines primary/aux indexes, PREPARED/FINAL relation, concurrent dedupe, duplicate receipt, same-key/different-payload conflict, cross-Change reuse, crash/query, append-only conflict retention, no-new-key bypass. | R12-ANCHOR-01 |
| §5.8 TX-G1 eight cases and gate fields | §5.8 rebuilt | Adds all 12 required R1.2 counterexamples with precondition, fault point, expected evidence, unique classification, forbidden actions and PASS/FAIL/UNVERIFIED; retains old R1.1 cases 13–15 so prior coverage is not lost. Gate fields updated to target_effect, non-formal classifications, anchor identity conflicts and all-15 requirements. | R12-GATE-01 |
| §5.3.1/5.3.2/5.5.1 added | §5.7 crosswalk, §7.2 F3-G1, §9 | Updates B01 crosswalk for pre-PREPARED classification; F3-G1 includes 12+3 cases, target_effect and identity; independent-review attacks updated. | R12-GATE-01, R12-GOV-01 |
| §5.9 Human decisions | §5.9 | Adds anchor identity model/key scope to decisions requiring recorded Human choice, along with all existing recovery/governance decisions. | R12-ANCHOR-01, R12-GOV-01 |
| R1.1 final footer | R1.2 footer | Includes all prior finding IDs plus R12-STATE-01, R12-ANCHOR-01, R12-PREPREP-01, R12-GATE-01, R12-GOV-01; retains all governance boundaries. | R12-GOV-01 |
| R1.1 references | R1.2 §10 | Adds R1.1 baseline link and retains R1/R0 links; no new test claims. | R12-GOV-01 |

## 3. F-01 — BLOCKED vs RECOVERY_REQUIRED target-effect boundary

R1.2 §5.3.1 adds an explicit target_effect decision table. Before R1.2, R1.1 said e.g. “failed fsync/link/rename” in BLOCKED and allowed `RECOVERY_REQUIRED/BLOCKED` for target-write failures, which could let an uncertain post-rename state be called BLOCKED. R1.2 corrects this:

- `BLOCKED` requires a fully determined target effect and no unresolved write/durability. It may be `PROVEN_UNCHANGED` (deterministic failure with target/path/original object verified unchanged) or `CONFIRMED_CHANGED` (a known unsafe/integrity condition with every relevant object/hash/inode/dir-entry/journal/evidence fact determined). BLOCKED never means “no prior target change” and must never be an uncertainty bucket.
- `RECOVERY_REQUIRED` covers CREATE link may succeed then unlink/dir fsync fails; UPDATE rename returns success then target-parent fsync fails; unclear write syscall; target may have changed but durability unproven; crash between target change and TARGET_COMMITTED journal durability; target hash/inode/dir entry/journal/evidence not uniquely matched.
- `fsync` failure after a target write is not proof the target unchanged.
- Both states forbid automatic formal writes, retries, rollback/overwrites and success. RECOVERY_REQUIRED changes state only by a recorded Human/designated recovery decision; if no unique safe state can be proven, remain STOP.
- R1.2 updates state rows, S10–S14/S16, §5.5 anchor failure, §6.4 fail-closed handling and all affected TX-G1 expectations. S09 precondition failure before target write remains BLOCKED (target unchanged). S15 state transitions remain tied to anchor outcome mapping.

## 4. F-02 — Anchor identity model comparison and chosen candidate

R1.2 §5.5.1 states that R1.1's combination of identity `(change_id, idempotency_key, record_kind)` with “same key/kind with different Change ID is a conflict” was internally inconsistent. R1.2 compares, rather than assumes:

- **Model A — global unique `idempotency_key`** (recommended research candidate, NOT approved): one key is one immutable request envelope in the anchor's whole namespace; cannot bind another Change ID; primary key = key; unique `change_id` index; record key `(idempotency_key, record_kind)`; `request_id` is globally unique correlation only, not an alternate idempotency key; one PREPARED_INTENT plus at most one FINAL_COMMIT per envelope with matching digest/receipt; atomic concurrent dedupe; duplicates return original receipt; same-key different payload/Change ID is conflict; cross-Change reuse is prohibited; anchor crash/timeout query and no new key; append-only conflicts; no new-key bypass of old request.
- **Model B — Change-ID-scoped identity** retained as alternative candidate (not adopted): same key may be used by different Change IDs; the identity includes change_id; lookup/recovery needs Change ID+key; depends on globally unique authenticated Change ID; making `record_kind` a separate conflict rule requires an explicit envelope/child record model.
- The model comparison covers uniqueness scope, security aliasing risk, operability/key coordination and recovery complexity. Model A is explicitly recommended only as a candidate for future testing and Human review; Model B is not rejected and no model is approved.

R1.2 also fixes the conflict wording, updates §5.5 item 2 and retry/identity references in §6.4, adds Human decision on the model and updates TX-G1 cases 9–11. If Model B is selected later, cases 9–11 and conflict rules must be re-registered before testing.

## 5. F-03 — Pre-PREPARED crash classification

R1.2 §5.3.2 adds non-formal recovery classifications `NO_DURABLE_TRANSACTION` and `NO_DURABLE_TRANSACTION / ORPHAN_STAGING`. They are not a fifth/sixth formal transaction state and do not grant success, target write, automatic promotion, reuse or cleanup.

Required scenario map is now present: crash before S01; crash after staging creation before content complete; file fsync success but parent-dir fsync incomplete; staging complete but PREPARED missing; journal content written but file fsync unconfirmed (RECOVERY_REQUIRED unless proof of no valid durable record); file fsync success but journal parent-dir fsync unconfirmed (RECOVERY_REQUIRED, inspect record/dir entry); only both journal file and parent-dir fsync confirmed permits PREPARED.

S01–S06 crash rows are changed from orphan/BLOCKED/unknown wording to the non-formal classification; S07 is split into S07a/S07b/S07c with the required distinctions; SD-01–SD-09 and crosswalk are aligned. Staging file existence, correct hash, or successful file fsync never equals PREPARED. Cleanup requires independent authorized safe procedure preserving audit evidence.

## 6. TX-G1 and cross-consistency

R1.2 §5.8 requires all twelve cases: S01–S06 orphan staging; journal file fsync vs journal-parent fsync crash; CREATE link success then unlink failure; UPDATE rename success then target-parent fsync failure; target maybe changed before TARGET_COMMITTED journal durability; anchor PREPARED accepted but target deterministic failure; anchor FINAL_COMMIT accepted but response lost; final accepted but local COMMITTED journal not durable; same key/same payload concurrency; same-key/different-payload conflict; different Change ID reuses key (Model A); local journal vs anchor inconsistency. Retained R1.1 cases 13–15 are (13) anchor PREPARED accepted with target not written, (14) TARGET_COMMITTED durable and anchor unavailable before final request, (15) pre-PREPARED staging hash mismatch. Old R1.1 case 6 is included in case 1.

Every case has preconditions, fault point, expected evidence, unique allowed classification, forbidden actions and PASS/FAIL/UNVERIFIED. If no unique classification is possible, `UNVERIFIED`/STOP is required; PASS must not be widened. The F3-G1 gate and independent review list are updated.

## 7. Unchanged / preserved

- F1 and F2 requirements, R1 B01–B14 boundary mapping, FC-1–FC-7 failure classes, F4 fork/replay/root trust, G-01/G-02 and all safe-governance rules remain.
- No requirement is deleted. R1.1's 14 original finding IDs and 9 R1.1 issue IDs remain in the closure matrix; R1.2 adds only the five required R1.2 IDs.
- No test, experiment, prototype, code, VM, host permission/account/ACL/launchd operation, system change, AIPM change, risk acceptance, B9 landing, A1.1, R-24 acceptance, or R1.2 adoption is made. All technical risk remains UNVERIFIED.

```text
R1.1 → R1.2 CHANGELOG: COMPLETE FOR PLAN REVISION
R1.2 CANDIDATE: COMPLETE CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH
R1/R1.1 FILES: PRESERVED UNCHANGED
NO EXPERIMENTS / NO IMPLEMENTATION / NO VM ACTION
B+ : EXPERIMENTAL / RESEARCH ONLY
R-24: PROPOSED / NOT ACCEPTED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
M2.1 BASELINE: UNCHANGED
```
