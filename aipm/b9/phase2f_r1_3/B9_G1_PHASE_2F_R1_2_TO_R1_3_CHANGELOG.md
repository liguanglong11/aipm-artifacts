# B9 G1 Phase 2F — R1.2 → R1.3 Changelog

- Date: 2026-12-14
- Revision type: **STRICT DOCUMENT-ONLY REVISION / RESEARCH CANDIDATE**
- R1.2 baseline: `d6810f905a3c22f43f7d8e7344b4c9956bd6d6dd`
- R1.1 baseline: `b6f0ed085bc409eea3a544847f2c8154a7db8cf2`
- R1 baseline: `f8cdc7273c0113ebb6232a7bdd91b9ec4a5d3509`
- R0 baseline: `723d7f993f3c4db11908530dd94029fcb5feb7bf`
- R1.3 candidate file: `B9_G1_PHASE_2F_RESEARCH_PLAN_R1_3_CANDIDATE.md`
- Status: **COMPLETE CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH**
- B+ : **EXPERIMENTAL / RESEARCH ONLY**; R-24: **PROPOSED / NOT ACCEPTED**; G1: **CLOSURE NOT ACHIEVED**; B9: **NOT READY / NOT AUTHORIZED**; A1.1: **NOT AUTHORIZED**; M2.1 baseline: **UNCHANGED**

> R1.3 is a complete standalone candidate revision of R1.2. It is not adopted, not approved for research start and not an implementation authorization. Only plan text/requirements changed. R1, R1.1 and R1.2 remain preserved historical versions.

## 1. Input integrity (full read-only verification)

R1.2 at fixed commit `d6810f905a3c22f43f7d8e7344b4c9956bd6d6dd` was read in full and verified byte-for-byte before revision:

| R1.2 file | Bytes | SHA-256 |
| --- | ---: | --- |
| `B9_G1_PHASE_2F_RESEARCH_PLAN_R1_2_CANDIDATE.md` | 116,295 | `a873df7b228702ac59ac3ec0bb34af09f11068772d4e507589f9db33f9512130` |
| `B9_G1_PHASE_2F_R1_1_TO_R1_2_CHANGELOG.md` | 11,982 | `02ed93088d1ce8bb524bcae9e06c46d285d8447c55ebc66d04c6fb32b460c5cc` |
| `B9_G1_PHASE_2F_R1_2_FINDINGS_CLOSURE_MATRIX.md` | 16,601 | `b56da6205e1f0dea0844a42ea9e6ea2c977b19754ef51fceb40cbd69ff0e3b09` |

R1/R1.1/R1.2 files are not overwritten, modified, deleted or restaged by this task.

## 2. Section-level R1.2 → R1.3 changes

| R1.2 locus | R1.3 locus | Change | R1.3 issue IDs |
| --- | --- | --- | --- |
| Header: R1.2 candidate metadata | Header: R1.3 candidate metadata | Adds R1.2 baseline and R1.3 document identity; retains COMPLETE CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH and all governance statuses. | R13-GOV-01 |
| §1 scope/relationship | §1 updated | Preserves all F1–F4 objectives/non-goals; adds target observation/attribution and Recovery Registry scope without expanding research goals. | R13-GOV-01 |
| §5.3.1 single `target_effect` boundary | §5.3.1 rebuilt | Replaces one field by separate `transaction_effect`, `target_observation`, `durability_evidence`; adds definitions, evidence, formal-state mapping, S09/S10–S14/S16 alignment, external-change vs transaction-write distinction, hash-is-not-attribution rule. | R13-TARGET-01, F-R12-02 |
| §5.3 state entries | §5.3 state table updated | BLOCKED/RECOVERY rows now use three dimensions; TARGET_COMMITTED/COMMITTED explicitly require WRITE_EFFECT_CONFIRMED + EXPECTED_POST + DURABLE_CONFIRMED; PREPARED remains intent only. | R13-TARGET-01 |
| §5.3.2 pre-PREPARED classification | §5.3.2 updated | Adds durable Registry pre-entry effects; RECOVERY_REQUIRED may apply from S06R uncertainty while PREPARED is still not established; Registry record is only a pointer. | R13-RECOVERY-01, R13-TARGET-01 |
| New §5.3.3 | Recovery Registry model comparison | Compares Registry Models A/B/C across persistence dependency, single-point failure, directory-entry loss, file-without-entry, Registry/Journal conflict, corruption, broker/system crash, discovery completeness, concurrency, verifiability, complexity, security boundary; recommends Registry Model B + mandatory Model C-style scan as candidate only. | R13-RECOVERY-01, F-R12-01 |
| New §5.3.4 | Recovery object/durability table | Defines Transaction Journal, Recovery Marker, Recovery Registry, Registry Head/Sequence, Recovery Evidence, Original Transaction ID, Anchor Identity, Target Identity — create/update timing, write order, file fsync, parent fsync, atomic/append semantics, relations, boot discovery, missing/corrupt handling, no auto-repair. Adds mandatory Registry pre-entry/checkpoints and S06R/S07R/S14R/S16R. | R13-RECOVERY-01, R13-GATE-01 |
| New §5.3.5 | Registry fault matrix A–L | Adds required classification/action for A–L: journal file fsync, journal dir fsync, marker file fsync, marker dir fsync, registry file fsync, registry dir fsync, Registry/Journal conflict, Registry lost/Journal exists, Journal lost/Registry exists, non-unique scan, crash between updates, system crash at any boundary. | R13-RECOVERY-01, R13-GATE-01 |
| New §5.3.6 | Boot discovery gate | Adds startup sequence: no formal writes before scan; exclusive gate; fixed locator/Head; full Registry/Journal/Marker/Evidence scan; cross-match; separate three-dimension evidence; no service until complete/clean; no auto repair/rollback/delete/new ID. Defines separate non-formal recovery discovery and Registry persistence state vocabularies. | R13-RECOVERY-01, R13-GATE-01 |
| §5.4 S01–S17 | §5.4 updated | S09 distinguishes external target change (NO_WRITE_EFFECT_PROVEN + OTHER/MISSING → BLOCKED) from transaction write; S10/S11/S12/S14/S16 updated for three dimensions; adds S06R, S07R, S14R, S16R; §5.7 crosswalk and §6.4 bind Registry scan. | R13-TARGET-01, R13-RECOVERY-01 |
| §5.5 anchor failure handling | §5.5 updated | Anchor PREPARED acceptance followed by target failure: BLOCKED only with fully determined three dimensions and NO_WRITE_EFFECT_PROVEN; external OTHER/MISSING is not transaction write; conflicts/loss map to RECOVERY_REQUIRED. | R13-TARGET-01 |
| §5.8 TX-G1 | §5.8 expanded | Retains R1.2 cases 1–15; updates case 6 to external target modification with no transaction write; adds R1.3 T01–T10 (10 required target/observation cases) and G01–G12 (12 Registry fault cases). Gate fields require the three dimensions, Registry evidence, new PASS/FAIL/UNVERIFIED/STOP. | R13-GATE-01, R13-TARGET-01, R13-RECOVERY-01 |
| §5.9 decisions | §5.9 updated | Adds choice of Registry model/fixed boot locator, Registry rebuild/cleanup authorization; retains Human-only recovery state transitions. | R13-RECOVERY-01, R13-GOV-01 |
| §6.4 fail-closed | §6.4 updated | Adds §5.3.6 full boot discovery gate before any new formal write; registers Registry loss/conflict/unconfirmed as global STOP/no formal-write service; a formal state independently established from intact Journal + target/evidence + Anchor is retained, not downgraded, while an unresolved or contradicted transaction state → RECOVERY_REQUIRED. | R13-RECOVERY-01, F-R12-01 |
| §7.2 F3-G1 | §7.2 updated | Gate includes three dimensions, Registry substeps, Registry fault cases, all cases 1–15/T01–T10/G01–G12, hash-is-not-attribution and no-service-before-scan. | R13-GATE-01 |
| §9 review requirements | §9 updated | Requires attacking three dimensions, external modification before S09, hash-only attribution, inode/dir mismatch, Registry models/objects/boot scan and faults A–L. | R13-GATE-01, R13-GOV-01 |
| Footer/references | R1.3 footer/references | Adds F-R12-01/F-R12-02 and R13-RECOVERY-01/R13-TARGET-01/R13-GATE-01/R13-GOV-01; adds R1.2 baseline link; preserves all prior IDs/references. | R13-GOV-01 |

## 3. F-R12-01 — RECOVERY_REQUIRED durability and restart discovery

R1.3 adds §5.3.3–§5.3.6 and Registry substeps to address the gap where a Recovery Marker behind an uncertain journal directory entry may not be discoverable after restart.

- Compares Registry Models A (same-store), B (separate protected registry) and C (reconstructive journal scan) across the required durability, discovery, conflict, complexity and trust criteria. **Recommended research candidate: Registry Model B plus mandatory Model C-style full scan**; not adopted, not a guarantee.
- Defines eight objects and their timing, fsync/parent-dir order, atomic replace/append semantics, related IDs, startup discovery, corruption/missing handling and no-auto-repair rule. Includes Original Transaction ID, Anchor Identity and Target Identity.
- Adds the required Registry pre-entry before S07a and Registry checkpoints after S07b/S07c, S14, S16. A Registry record is a discovery pointer/hint, never proof of PREPARED/TARGET_COMMITTED/COMMITTED. Missing/unconfirmed Registry checkpoints, Head, index or Registry itself cause global discovery STOP; they do not silently downgrade an independently evidenced formal state (notably COMMITTED at S16/S16R), but block progression and success response.
- Adds fault matrix A–L covering journal/marker/Registry file and parent fsync uncertainty, Registry/Journal conflict, loss of either, non-unique scans, cross-update crashes and system crash.
- Adds the boot gate: formal-write isolation first; fixed locator/Head; full Registry and mandatory independent scan; cross-match; three-dimension evidence reconstruction; no service until complete and clean; repeated gate after every restart; no auto repair, deletion, promotion, rollback, retry or new identity.
- Keeps five formal states unchanged and adds only non-formal recovery discovery/Registry persistence vocabularies; a Registry record by itself never establishes a formal state.

## 4. F-R12-02 — transaction_effect vs target_observation

R1.3 removes the R1.2 single `target_effect` field as the classification basis and defines:

- `transaction_effect`: `NO_WRITE_EFFECT_PROVEN`, `WRITE_EFFECT_CONFIRMED`, `WRITE_EFFECT_UNCERTAIN`.
- `target_observation`: `EXPECTED_PRE`, `EXPECTED_POST`, `OTHER`, `MISSING`, `AMBIGUOUS`.
- `durability_evidence`: `DURABLE_CONFIRMED`, `DURABILITY_UNPROVEN`, `NOT_APPLICABLE_NO_WRITE`.

Key corrections: target content hash alone never proves attribution; external modification/deletion before S09 gives NO_WRITE_EFFECT_PROVEN with target_observation OTHER/MISSING and BLOCKED—not a claim of unchanged target; a write-result uncertainty can give WRITE_EFFECT_UNCERTAIN with target_observation EXPECTED_PRE and RECOVERY_REQUIRED—not a claim target changed; expected_post with no causal evidence remains RECOVERY_REQUIRED; inode/directory-entry mismatch prevents EXPECTED_POST. S09, the state table/§5.3.1, §5.5, §6.4, F3-G1 and TX-G1 case 6 are corrected. T01–T10 add the 10 required target/observation cases.

## 5. TX-G1 additions and cross-consistency

- **R1.2 cases 1–15 retained** (with case 6 rewritten for external modification/no transaction write; all relevant fields now use the three dimensions).
- **10 new required target/observation cases T01–T10** and **12 new Registry fault cases G01–G12** are added; each has preconditions, fault point, observable evidence, required classification/action, forbidden actions and PASS/FAIL/UNVERIFIED/STOP. The target cases additionally carry transaction_effect, target_observation, durability_evidence and formal state.
- Total TX-G1 cases: **15 retained + 22 new = 37**. If no unique classification/action exists, UNVERIFIED/STOP is required; PASS is not widened.
- `F3-G1` and §9 include the new dimensions, registry substeps and cases. §5.3.6 provides the boot gate; §6.4 applies fail-closed when Registry/Journal/Marker/Head is missing/conflicting/unconfirmed.

## 6. Preserved and not changed

- F1–F4 research goals, G-01/G-02 governance, S01–S17/SD-01–SD-09/B01–B14/FC-1–FC-7 coverage, anchor identity model comparison, original 14 findings, R1.1 9 issue IDs and R1.2 5 issue IDs are retained.
- R1.3 adds F-R12-01/F-R12-02 records and R13-RECOVERY-01, R13-TARGET-01, R13-GATE-01, R13-GOV-01. No prior ID is removed, renamed, merged or marked SUPERSEDED.
- **All technical risk remains TECHNICAL_RISK_CLOSED=NO.** No test, experiment, prototype, code, VM, host/system modification, AIPM change, risk acceptance, R-24 acceptance, B9 landing, A1.1, R1.3 adoption or Phase 2F start occurred.

```text
R1.2 → R1.3 CHANGELOG: COMPLETE FOR PLAN REVISION
R1.3: COMPLETE CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH
R1/R1.1/R1.2 FILES: PRESERVED UNCHANGED
NO EXPERIMENTS / NO IMPLEMENTATION / NO VM ACTION
TECHNICAL_RISK_CLOSED = NO
B+ : EXPERIMENTAL / RESEARCH ONLY
R-24: PROPOSED / NOT ACCEPTED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
M2.1 BASELINE: UNCHANGED
```
