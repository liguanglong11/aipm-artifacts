# B9 G1 Phase 2F — R1.3 → R1.4 Changelog

- Date: 2026-12-14
- Revision type: **STRICT DOCUMENT-ONLY REVISION / RESEARCH CANDIDATE**
- R1.3 baseline: `879b1fe339e128f5bb983113ad444ad7ecc663df`
- R1.2 baseline: `d6810f905a3c22f43f7d8e7344b4c9956bd6d6dd`
- R1.1 baseline: `b6f0ed085bc409eea3a544847f2c8154a7db8cf2`
- R1 baseline: `f8cdc7273c0113ebb6232a7bdd91b9ec4a5d3509`
- R0 baseline: `723d7f993f3c4db11908530dd94029fcb5feb7bf`
- R1.4 candidate file: `B9_G1_PHASE_2F_RESEARCH_PLAN_R1_4_CANDIDATE.md`
- Status: **COMPLETE CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH**
- B+ : **EXPERIMENTAL / RESEARCH ONLY**; R-24: **PROPOSED / NOT ACCEPTED**; G1: **CLOSURE NOT ACHIEVED**; B9: **NOT READY / NOT AUTHORIZED**; A1.1: **NOT AUTHORIZED**; M2.1 baseline: **UNCHANGED**

> R1.4 is a complete standalone candidate revision of R1.3. It is not adopted, not approved for research start and not an implementation authorization. Only plan text/requirements changed. R1, R1.1, R1.2 and R1.3 remain preserved historical versions. No technical risk is closed.

## 1. Input integrity (read-only verification)

R1.3 at the sole fixed baseline `879b1fe339e128f5bb983113ad444ad7ecc663df` was read and verified byte-for-byte before revision:

| R1.3 file | Bytes | SHA-256 |
| --- | ---: | --- |
| `B9_G1_PHASE_2F_RESEARCH_PLAN_R1_3_CANDIDATE.md` | 171,107 | `e2b8b102687dabbcaf1d29f0a11182c22f1820530ed3903d358f20dfa1c0c040` |
| `B9_G1_PHASE_2F_R1_2_TO_R1_3_CHANGELOG.md` | 12,099 | `55cd3f8857dd12946c30a1eb007854b2c6be17d6db7052541fa03e2546c2994d` |
| `B9_G1_PHASE_2F_R1_3_FINDINGS_CLOSURE_MATRIX.md` | 15,097 | `2cc8291522bda5222123588b56456af426021227799d16017df9532698514007` |

R1/R1.1/R1.2/R1.3 files are not overwritten, modified, deleted or restaged by this task. The new files live in a new `aipm/b9/phase2f_r1_4/` directory.

## 2. The three new findings

### F-R13-01 — Recovery Marker/Journal ordering and the Journal-unavailable branch

**Gap in R1.3.** The Recovery Marker object row required marker → Journal append → Registry pointer, while the later write-order bullets said marker → Registry; when the Journal was missing, corrupt, unable to append, or an fsync was unconfirmed, there was no complete branch to persist and discover a recovery record.

**R1.4 response.** §5.3.4 is rebuilt around the selected **Recovery Event first (RE-first)** research candidate:

1. Write a new immutable **Recovery Event (RE)** file in a dedicated Recovery Event namespace, independent of the Journal path. The RE contains the Original Transaction ID, event ID/hash, per-transaction event_seq and previous-event hash, `journal_cut` (last confirmed Journal hash/seq or explicit UNKNOWN with reason), evidence-cut ID, reason, the three dimension values and their time scopes, evidence and Anchor references.
2. **RE file fsync → RE parent-directory fsync → hash verify.** Only then is the durable event established. The RE is non-formal evidence and cannot prove PREPARED/TARGET_COMMITTED/COMMITTED.
3. A separate lightweight **Recovery Marker** immutable pointer (Original Transaction ID → RE ID/hash/seq) is written next; it is a discovery hint only. Marker file fsync and Marker parent fsync failures leave the already durable RE intact and do not block a Registry pointer to that RE.
4. Append the Registry **`RECOVERY_EVENT_POINTER`**: Registry segment file fsync → Registry parent fsync → write Head temp → file fsync → atomic rename → Registry parent fsync. The assigned `registry_seq` lives in the pointer record; the join back to the RE is `(Original Transaction ID, RE hash)` and does not require mutating the immutable RE.
5. **Only in Journal case A** (Journal complete, hash-valid and safe to append) append a distinct `RECOVERY_EVENT_MIRROR` Journal record after the last verified Journal hash/seq: Journal file fsync → Journal parent fsync → verify → optional Registry mirror pointer (same Registry fsync/Head order). The Journal mirror is optional and never a prerequisite for the recovery event. It never overwrites a Journal record and never substitutes for formal evidence.
6. The mandatory boot scan reads the fixed Boot Locator, Registry, **Recovery Event namespace**, Marker namespace, Journal and evidence; a RE-only or RE+pointer state survives loss/unavailability of the Journal.

§5.3.4.4 defines the A–H required cases: A complete appendable Journal; B torn/incomplete Journal tail; C Journal file fsync unconfirmed; D Journal parent-directory fsync unconfirmed; E Journal file or directory entry lost; F Journal hash/sequence/predecessor corrupt; G Recovery Marker file fsync unconfirmed; H Recovery Marker parent fsync unconfirmed. A is the **only** case permitting a Journal mirror; B–F never append, overwrite or repair the Journal; G–H never erase a durable RE. The case matrix records where RE, Marker, Registry pointer and formal-state evidence are separate.

§5.3.4.5 defines restart reconciliation for RE-only, Marker-only, Journal-only, Registry-only, RE+pointer without Journal, duplicates and contradictory records: no source wins by priority; unresolved conflicts are RECOVERY_REQUIRED/STOP; a formal state independently established from intact Journal + target/evidence + Anchor may remain but service stays STOP. The Recovery Event or Registry is never a formal transaction-state proof.

### F-R13-02 — Historical write effect vs current target observation, and the complete mapping

**Gap in R1.3.** T10 set `WRITE_EFFECT_UNCERTAIN` when a Journal/TARGET_COMMITTED record said success but the target was observed OTHER after restart. That let a later external change erase a previously provable historical write effect; `durability_evidence` had no time boundary. The terminal BLOCKED/RECOVERY mapping remained open-ended ("another fully determined unsafe state") and did not cover every combination.

**R1.4 response.** §5.3.1 now defines:

- **`transaction_effect`** is the historical answer to "did this transaction ever write?" using operation-specific causal evidence (operation result, inode/file identity transition, same-FD readback, path/directory relation, staging/backup linkage, order/time). A Journal claim or a content hash alone is not enough. A later external modification/deletion changes `target_observation`, not a previously confirmed historical effect. New conflicting evidence is preserved; it is not used to silently rewrite the prior classification.
- **`target_observation`** is the current observation at the named evidence cut; EXPECTED_PRE / EXPECTED_POST / OTHER / MISSING / AMBIGUOUS remain disjoint.
- **`durability_evidence`** has two distinct time questions: `D-WRITE` (were all required fsyncs/evidence at the original write boundary confirmed?) and `D-HISTORY` (at this recovery read, is that historical evidence still present, readable, hash-intact and chain-consistent?). Current target preservation is `target_observation`, never durability. `DURABLE_CONFIRMED` requires both D-WRITE and D-HISTORY for the named scope; external change alone does not erase it, but lost/unconfirmed evidence fails it. `NOT_APPLICABLE_NO_WRITE` is valid only with `NO_WRITE_EFFECT_PROVEN`.

§5.3.1.D is now an explicit **45-combination map** (3 transaction_effect × 5 target_observation × 3 durability_evidence). Any `WRITE_EFFECT_UNCERTAIN` row and all AMBIGUOUS rows are RECOVERY_REQUIRED/STOP. Any invalid `NOT_APPLICABLE_NO_WRITE` paired with a write/uncertain effect is invalid → RECOVERY_REQUIRED/UNVERIFIED. **BLOCKED is legal only for the finite B1/B2 whitelist:**

- **B1** — `NO_WRITE_EFFECT_PROVEN`, fully determined non-AMBIGUOUS target observation (EXPECTED_PRE/EXPECTED_POST/OTHER/MISSING), `NOT_APPLICABLE_NO_WRITE`, an explicit recorded terminal no-write stop reason (rejection/precondition failure/anchor conflict or other definite no-write stop), no unresolved write/durability, and a durable Recovery Event. No normal in-progress PREPARED state is BLOCKED.
- **B2** — `WRITE_EFFECT_CONFIRMED`, fully determined target observation EXPECTED_PRE/OTHER/MISSING, `DURABLE_CONFIRMED` with both D-WRITE and D-HISTORY verified, no unresolved write/identity/durability/anchor contradiction, durable Recovery Event, and no prior COMMITTED outcome.

All other tuples (including `WRITE_EFFECT_CONFIRMED + EXPECTED_POST + DURABILITY_UNPROVEN`, `WRITE_EFFECT_CONFIRMED + OTHER + DURABILITY_UNPROVEN`, and every `WRITE_EFFECT_CONFIRMED + MISSING` without B2 durability) are RECOVERY_REQUIRED. There is no "another fully determined unsafe state" clause left. §5.3.1.E gives historical precedence: a valid COMMITTED outcome remains historical/terminal after later target drift; a later OTHER/MISSING is a new post-completion integrity incident that sets STOP/RECOVERY_REQUIRED and does not reclassify the original transaction to BLOCKED or RETROACTIVELY undo `WRITE_EFFECT_CONFIRMED`.

§5.4 S09–S16, §5.5.1, §6.4, §7.2 F3-G1 and §9 are aligned with B1/B2 (no old open-ended "fully determined" BLOCKED language). T10 is rewritten; T11 (later modification), T12 (later deletion), T13 (Journal success claim without causal evidence), T14/T14b/T14c (confirmed + OTHER across durability states) and T15 (post-COMMITTED drift) are added.

### F-R13-03 — Boot Locator independent object

**R1.4 response.** §5.3.4.2 adds the Boot Locator to the recovery-object table and §5.3.4.3 defines BL-1–BL-10:

- **BL-1 identity:** locator_id, `(registry_id, generation)`, content hash, previous-locator binding, format version; exactly one active slot.
- **BL-2 first creation:** separately Human-authorized bootstrap; empty-slot precondition; fresh Registry generation 1/Head first; then temp locator → file fsync → fixed-path no-replace install → parent fsync. Failure = STOP, no overwrite/retry.
- **BL-3 fixed location/protection:** fixed absolute boot-configured path outside the Journal path and not derived from cwd/env/args/Registry/Journal; system owner/permission boundary candidate; no-follow regular file; exact canonical path; root/admin is outside the guarantee.
- **BL-4 durability/order:** locator is immutable per generation; temp file → file fsync → fsync-replace at fixed slot (first creation no-replace) → fsync locator parent; normal Registry appends do not rewrite it. A visible but parent-unconfirmed locator is UNCONFIRMED/STOP.
- **BL-5 binding:** exact Registry ID, generation, fixed root, locator hash, head-baseline seq/hash ancestor of the current valid Head chain, previous-locator lineage, no duplicate/conflicting candidate; mismatch → global STOP and no alternative Registry search.
- **BL-6 detection:** missing/unreadable/invalid/replacement/wrong Registry/generation-history conflict are all STOP. Coherent local rollback of Locator+Registry+history cannot be detected from local objects alone; it requires an external monotonic witness (not provided) and must not be claimed.
- **BL-7 migration/upgrade:** only recorded Human-authorized; old generation/locator/history preserved; fresh generation written and fsynced; history locator then fixed-slot active locator installed with strict temp/file fsync/no-replace-or-rename/parent fsync order; orphan/incomplete generation → STOP; no auto fallback/promotion; unsupported version → STOP.
- **BL-8 missing/corrupt/unreadable:** `LOCATOR_*` non-formal failure → global STOP; never rebuild/guess or search an arbitrary root.
- **BL-9 Human-authorized recovery:** rebuilding/moving/deleting the locator or changing Registry ID/generation/storage/format requires a recorded Human decision and an evidence-preserving plan.
- **BL-10 independence:** the locator is anchored only by fixed boot configuration/code and its own immutable record, never by a possibly lost Journal directory entry; it binds the Registry root and fixed Recovery Event/Marker roots.

§5.3.6 adds normal and failure Boot Locator validation before Registry use, a `Boot Locator validation state` vocabulary, and `RE_/MARKER_` state vocabulary. §5.9 adds Human decisions for locator path/protection, generation/migration, same-device risk and separate-device consistency. §6.4 adds locator/recovery event failure to fail-closed STOP. L01–L10 in §5.8 provide the required locator tests. Threat-boundary text is explicit: root/admin can control the locator; a separate directory is not an independent storage failure domain; same-device loss is shared; a separate device adds cross-store consistency/availability requirements and no guarantee is assumed.

## 3. Section-level R1.3 → R1.4 changes

| R1.3 locus | R1.4 locus | Change | R1.4 issue ID(s) |
| --- | --- | --- | --- |
| Header / §1 | Header / new §1.4 | R1.3 baseline, R1.4 revision scope and the three findings; all governance statuses preserved; R1.4 remains a complete standalone plan. | R14-MARKER-01, R14-HISTORY-01, R14-LOCATOR-01, R14-MAP-01 |
| §5.3, 5.3.1 | §5.3, 5.3.1 rebuilt | Historical `transaction_effect` vs current observation; two-time durability (D-WRITE/D-HISTORY); full 45-combination map; B1/B2-only BLOCKED; post-COMMITTED drift; all old open BLOCKED wording removed. | F-R13-02, R14-HISTORY-01, R14-MAP-01 |
| §5.3.2 pre-PREPARED | §5.3.2 updated | Explicit note that an independent RE can preserve recovery evidence without converting any pre-PREPARED classification into a formal state. | F-R13-01 |
| §5.3.3 Registry comparison | §5.3.3 updated | Retains A/B/C comparison; adds the formal Boot Locator object reference and model/locator limits. | F-R13-03, R14-LOCATOR-01 |
| §5.3.4 Recovery object/write order | §5.3.4.1–5.3.4.5 rebuilt | Rejects J-first; selects independent immutable RE-first; adds RE/RE-Log/Marker pointer; full Boot Locator; strict fsync/Head order; A–H cases; RE-only/Journal-only/Registry-only/conflict reconciliation. | F-R13-01, F-R13-03, R14-MARKER-01, R14-LOCATOR-01 |
| §5.3.5 fault matrix A–L | §5.3.5 updated | A–L wording aligned; G03/G04 now marker-pointer cases after durable RE; no-Journal path and independent scan references added. | F-R13-01 |
| §5.3.6 boot gate | §5.3.6 updated | Boot Locator validated first; recovery-event/marker mandatory scans; separate event/marker/locator state vocabularies; RE/Marker/Locator never formal-state evidence; B1/B2 only in invariants. | F-R13-01, F-R13-03 |
| §5.4 S01–S17 | §5.4 updated | S09–S16 and crash cells use B1/B2; historical COMMITTED precedence; crash semantics aligned; S order itself unchanged. | F-R13-02, R14-MAP-01 |
| §5.4.1 EF | §5.4.1 updated | Retains comparison only; R1.4 terminology. | — |
| §5.5/5.5.1 anchor handling | §5.5 updated | Anchor-failure BLOCKED cases require B1/B2; conflict mapping follows the 45-row map; no-open-ended phrase. | F-R13-02 |
| §5.7 crosswalk | §5.7 updated | R1.4 coverage plus RE/Locator paths; B01–B14 retained. | F-R13-01, F-R13-03 |
| §5.8 TX-G1 | §5.8 expanded | R1.3 rows retained; A–H mapped to M01–M08; adds T11–T15, M01–M16, L01–L10, exact counts and cross-checks. | R14-MARKER-01, R14-HISTORY-01, R14-LOCATOR-01, R14-MAP-01 |
| §5.9 Human decisions | §5.9 updated | Adds RE-first confirmation, Boot Locator path/protection/generation/migration/same-device decisions, B1/B2-only decision. | R14-LOCATOR-01, R14-MARKER-01, R14-MAP-01 |
| §6.4 fail-closed | §6.4 updated | Locator/RE unconfirmed/loss is global STOP; B1/B2-only BLOCKED; full locator/RE/registry/journal gate. | F-R13-01, F-R13-03 |
| §7.2 F3-G1 | §7.2 updated | Gate now includes historical effect, full map, RE-first, Boot Locator, 70 cases. | R14-MAP-01 |
| §8/§9 | §8/§9 updated | Current candidate R1.4 sequencing and review obligations: historical effect, B1/B2, RE-first A–H, Boot Locator BL/L cases and same-device/root boundaries. | all R14 issue IDs |
| Footer/references | R1.4 footer/references | Adds R1.4 status, all former IDs plus F-R13-01–03 and R14-MARKER-01/HISTORY-01/LOCATOR-01/MAP-01; R1.3 baseline link added. | R14-MARKER-01, R14-HISTORY-01, R14-LOCATOR-01, R14-MAP-01 |

## 4. TX-G1 additions and counts

R1.3 retained: **15 counterexamples (1–15) + T01–T10 + G01–G12 = 37 rows**.

R1.4 additions and changes:

- **T01–T09 retained.** **T10 revised** to confirmed historical write + durable history + current OTHER → `WRITE_EFFECT_CONFIRMED` + OTHER + DURABLE_CONFIRMED + **BLOCKED B2** (not UNCERTAIN, not RECOVERY).
- **T11–T15 added** (T14 has durability variants T14/T14b/T14c): T11 later external modification; T12 later external deletion; T13 Journal success claim without causal evidence; T14/T14b/T14c confirmed+OTHER across DURABLE_CONFIRMED / DURABILITY_UNPROVEN / invalid NOT_APPLICABLE_NO_WRITE; T15 post-COMMITTED drift retains historical COMMITTED and opens a new STOP/incident. This adds **7 T rows**, total **17 target rows**.
- **M01–M16 added**: M01–M08 directly correspond to A–H; M09–M11 primary RE file/parent fsync/hash failures; M12–M16 RE-only, pointer-only, Journal-only, Marker-only and contradictory records. **16 M rows**.
- **L01–L10 added**: missing locator, unreadable/invalid, wrong type/identity, wrong registry, generation/history rollback, head-baseline mismatch, interrupted migration, unsupported version, same-device common failure, valid locator with missing Registry. **10 L rows**.
- **Total mandatory TX-G1 row count: 70** = 15 retained + 17 T rows (T01–T15 with T14/T14b/T14c) + 12 G + 16 M + 10 L. The 45-combination map is in §5.3.1.D; B1/B2 are the only BLOCKED rules.

## 5. Preserved and not changed

- Original 14 finding IDs, R1.1 9 issue IDs, R1.2 5 issue IDs, R1.3 F-R12-01/F-R12-02 and R13-RECOVERY-01/R13-TARGET-01/R13-GATE-01/R13-GOV-01 are all preserved in the R1.4 matrix. No prior ID is removed, renamed or merged. R1.4 adds F-R13-01/F-R13-02/F-R13-03 and R14-MARKER-01/R14-HISTORY-01/R14-LOCATOR-01/R14-MAP-01.
- F1/F2 scope, F4 model, anchor identity comparison, S01–S17 order, SD-01–SD-09, B01–B14, FC-1–FC-7, Registry Models A/B/C comparison and all prior mandatory cases are preserved.
- **All technical risk remains TECHNICAL_RISK_CLOSED = NO.** No test, experiment, prototype, code, VM, host/system change, AIPM change, M2.1/ADR/Manifest change, risk acceptance, R-24 acceptance, B9 landing, A1.1, R1.4 adoption or Phase 2F start occurred.

```text
R1.3 → R1.4 CHANGELOG: COMPLETE FOR PLAN REVISION
R1.4: COMPLETE CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH
R1/R1.1/R1.2/R1.3 FILES: PRESERVED UNCHANGED
NO EXPERIMENTS / NO IMPLEMENTATION / NO VM ACTION
TECHNICAL_RISK_CLOSED = NO
B+ : EXPERIMENTAL / RESEARCH ONLY
R-24: PROPOSED / NOT ACCEPTED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
M2.1 BASELINE: UNCHANGED
```
