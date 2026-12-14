# B9 G1 Phase 2F — R0 → R1 Changelog

- Date: 2026-12-14
- Revision type: **STRICT DOCUMENT-ONLY REVISION / RESEARCH CANDIDATE**
- R0 baseline commit: `723d7f993f3c4db11908530dd94029fcb5feb7bf`
- R0 review commit: `61b8867fcbf46193f998071593f074812278b96c`
- R1 candidate file: `B9_G1_PHASE_2F_RESEARCH_PLAN_R1_CANDIDATE.md`
- Status: **CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH**
- B+ : **EXPERIMENTAL / RESEARCH ONLY**; R-24: **PROPOSED / NOT ACCEPTED**; G1: **CLOSURE NOT ACHIEVED**; B9: **NOT READY / NOT AUTHORIZED**; A1.1: **NOT AUTHORIZED**; M2.1 baseline: **UNCHANGED**

> This changelog compares the reviewed R0 plan to the R1 candidate only. It does not overwrite R0, its review, findings register or revision proposal, and does not authorize research start or any implementation. Only plan language/requirements were changed; no experiments were run.

## 1. Structure and status changes

| R0 locus | R1 locus | Change | Findings addressed |
| --- | --- | --- | --- |
| Header: `PHASE 2F plan status: RESEARCH_PLAN_READY` | Header: `CANDIDATE — NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH` | Removes any implication that the reviewed R0 is ready to start; marks R1 as an unadopted candidate requiring separate approval. | G-01, G-02 governance context |
| R0 header / §1 scope statement | R1 §1.1–1.3 | Retains research objectives and non-goals; explicitly restates non-goals and adds no new research scope; references R0 evidence and review. | All; no scope expansion |
| R0 (no formal definitions section) | R1 §2 | Adds evidence labels and review-result vocabulary; prohibits treating API existence as a security proof or a partial PASS as another label. | G-01; F1–F4 evidence discipline |
| R0 §2.1 (core finding) | R1 §3.1 | Retains UID-permission core and adds explicit dependency on F1-T1/T2/T3 below. | F1-01 |
| R0 §2.2 candidate table | R1 §3.3 candidate table | Rewrites per-generation principal and MAC descriptions to remove “old FD cannot access new path” ambiguity; labels candidates UNVERIFIED; adds explicit old FD/inode limits. | F1-01, F1-03 |
| R0 §2.3 (mechanism classes) | R1 §3.4 | Makes attribution mandatory for every control (OS-enforced / lifecycle-managed / protocol-only / manual) and requires scope/failure list. | F1-02, F1-03 |
| R0 §2.4 only asks for exact trusted authority/lsof | R1 §3.5 | Expands into mandatory Q1–Q6 quiescence proof: process scope, detached/out-of-job children, FD/inode checks, repeated stable scans, evidence and STOP; explicit Human acceptance if only manual/root. | F1-02 |
| R0 §2.4 research questions | R1 §3.6–3.7 | Adds explicit F1 research tests, negative controls and no-go criteria. | F1-01, F1-02, F1-03, G-01 |
| R0 §3.1–3.4 | R1 §4.1–4.6 | Adds the mandatory Human Authority Failure Matrix, 8-point trust chain, full display criteria, attack list and F2 acceptance/no-go. Retains candidate comparisons and LA limits. | F2-01, F2-02, F2-03, G-01 |
| R0 §4.1 | R1 §5.1 | Repeats that process-exit testing is not durability; fsync return values/directory fsync requirements explicit. | F3-01, F3-03 |
| R0 §4.2 | R1 §5.2 | Replaces undifferentiated “power-loss” with the seven failure classes FC-1..FC-7, each with simulation, proofs, limits and storage assumptions. | F3-02 |
| R0 §4.2 boundary list + §4.3 limits | R1 §5.3 | Adds a 14-boundary (B01–B14) decision table with observed state, auto-recovery/continue rule, required evidence, BLOCKED/Human rule; adds file-vs-directory fsync and audit/head entries. | F3-01, F3-03 |
| R0 §5.1–5.3 | R1 §6.1–6.6 | Retains root/hash-chain limits; adds explicit trust-boundary table (same-host different UID/root/remote/device/Human), fork/split-view/replay tests, fail-closed audit policy, rotation tests. | F4-01, F4-02, F4-03 |
| R0 §6 decision gates | R1 §7.1–7.3 | Replaces subjective decision terms with pre-registered gate template for each F1–F4 and explicit G-02 no-go/fallback rules; no post-hoc criteria. | G-01, G-02 |
| R0 §7 independent review | R1 §9 | Retains independent-review requirement and explicitly requires attacks against old FD/inode, quiescence, fallback/UI trust, 14 boundaries, 7 failure classes, fork/replay and audit fail-closed. | F1–F4; G-01 |
| R0 §8 refs | R1 §10 | Retains references, adds R0 review/evidence links; documents access date and macOS 27.x applicability; no new claims of tested behavior. | Evidence discipline |
| R0 final status block | R1 final status block | Changes plan status to candidate/unadopted; keeps all governance boundary statuses. | G-01/G-02 |

## 2. Finding-by-finding change summary

- **F1-01:** Added R1 §3.2 F1-T1 (new-path access), F1-T2 (existing-FD write), F1-T3 (old-inode re-entry), each with test, negative control, evidence, failure criterion. Explicitly states chown/chmod does not revoke open FDs; old path denial is not old-FD revocation; old inode without path may re-enter. Requires UID/generation/ownership changes separately verified. [R1 §3.2, §3.3, §3.6]
- **F1-02:** Added R1 §3.5 Q1–Q6 and detailed gate (process scope, FD/inode checks, repeated stable scans, evidence, STOP/BLOCKED, manual vs OS-enforced classification, Human acceptance if manual). [R1 §3.5]
- **F1-03:** Corrected candidate limitations; MAC/per-generation and broker-exclusive FD candidates are explicitly conditional/UNVERIFIED; no claim that MAC revokes pre-existing FDs; no OS-enforced label for unproven per-gen UID. [R1 §3.3–3.4]
- **F2-01:** Added R1 §4.3 Human Authority Failure Matrix; default STOP/NO-GO for absent/impaired Touch ID, no Secure Enclave, passcode, remote/headless, key/recovery, unavailable components; admin UID/password never equivalent. [R1 §4.3]
- **F2-02:** Added R1 §4.4 8-part trust chain (broker canonical challenge; field binding; UI verifies broker; UI code/update identity; key ACL; full-digest SE signature; broker verification; spoof/replay/downgrade attacks). [R1 §4.4]
- **F2-03:** Added R1 §4.5 exhaustive display list (full pre/post hashes, canonical path, etc.), no truncation/folding, exact challenge match, screenshot/machine-comparison evidence. [R1 §4.5]
- **F3-01:** Added R1 §5.3 B01–B14 decision table, including observed states, no auto recovery, allowed continuation, required evidence, ambiguity→BLOCKED and Human rule; no recovery run treated as proof. [R1 §5.3]
- **F3-02:** Added R1 §5.2 FC-1..FC-7 failure-class table (process, broker SIGKILL, guest OS, host runner SIGKILL, hypervisor forced stop, host OS crash, physical power/cache loss) with simulation, proof limits and storage assumptions. [R1 §5.2]
- **F3-03:** Added explicit directory-entry boundaries B03/B05/B11/B12/B14; file-content fsync vs parent-directory fsync separation; all fsync/return checks; backup/evidence/audit-head durability. [R1 §5.2–5.3]
- **F4-01:** Added R1 §6.3 fork/split-view/same-seq-different-hash/old-head-replay/segment substitution/reorder/rotation replay/concurrent writers; requires independent observer not current broker-reported head. [R1 §6.3]
- **F4-02:** Added R1 §6.4 fail-closed list (anchor unavailable/timeout/corruption/rollback/head mismatch/seq gap/fork/signature invalid/duplicate/ambiguous), commit-precedence rule, retry/idempotency, post-recovery revalidation and no audit bypass. [R1 §6.4]
- **F4-03:** Added R1 §6.2 trust-boundary table: same-host different UID/principal/snapshot is root/admin-controlled and not root-independent; only separate trust domain with assumptions may qualify. [R1 §6.2]
- **G-01:** Added R1 §7.1 mandatory pre-registration template and §7.2 F1-G1/F2-G1/F3-G1/F4-G1 gates with positive/negative controls, expected evidence, PASS/FAIL/UNVERIFIED/STOP; no post-hoc standard changes. [R1 §7.1–7.2]
- **G-02:** Added R1 §7.3 explicit strict-F1/F2 failure disposition; no automatic B+ Lite/Hardened flock/password/admin fallback; any weakened design requires new Human decision. [R1 §7.3]

## 3. What was intentionally not changed

- No new F1–F4 research objective was added beyond the requirements already raised by the 14 findings.
- R0's candidate list, caution about UID vs protocol, local-first limitations and root/admin trust boundary remain; R1 increases specificity, does not adopt a solution.
- R0 file, review files, findings register, revision proposal, Phase 2E evidence, VM/snapshot/test data, AIPM source/docs and frozen files were not modified.
- No new experimental claims, no new tests, no implementation, no VM action. R1 is a candidate; a separate Human decision and re-review are still needed before research start.

```text
R0→R1 CHANGELOG: COMPLETE FOR PLAN REVISION
R1 CANDIDATE: NOT ADOPTED — NOT AUTHORIZED TO START RESEARCH
ALL 14 FINDINGS ADDRESSED IN PLAN TEXT
NO EXPERIMENTS / NO IMPLEMENTATION / NO VM ACTION
B+ : EXPERIMENTAL / RESEARCH ONLY
R-24: PROPOSED / NOT ACCEPTED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
M2.1 BASELINE: UNCHANGED
```

## 4. Additional coverage-review refinements applied to the R1 candidate

After the main R1 draft, a documentation coverage review found seven required details still missing or ambiguous. These were added to the same R1 candidate before publication; no finding was removed and no new evidence was claimed.

| Refinement | R1 locus | Finding |
| --- | --- | --- |
| Added Q6 inode-number reuse/ABA proof; inode number cannot be sole identity; target inode reuse test added to F1-G1 negative controls | R1 §3.5, §7.2 F1-G1 | F1-02 |
| MAC/Endpoint Security must drain/close or separately deny pre-existing FDs before relying on policy | R1 §3.4 | F1-03 |
| Added predefined field labels/formats and independent-reviewer sign-off that no field is concealed | R1 §4.5 | F2-03 |
| Added atomic journal/head update method and fsync-order requirement; B06/B07 now include target/temp parent-directory fsync/return-value checks | R1 §5.3 | F3-03 |
| Added writer/sequence uniqueness and single-writer ownership requirement | R1 §6.3, §7.2 F4-G1 | F4-01 |
| Required Human-visible offline/BLOCKED audit state and last-known head/sequence/cause | R1 §6.4 | F4-02 |
| Added GO / CONDITIONAL GO / NO-GO mapping for recorded gate outcomes (research decisions only) | R1 §7.2.1 | G-01 |
| Fixed cross-references (§7, §7.3); clarified “zero matches are required in every scan”; aligned F3-G1 with RECOVERY_REQUIRED | R1 §2, §3.5, §3.7, §7.2 | editorial / consistency |

The candidate still has no adopted status; all substantive technical questions remain UNVERIFIED until separately authorized research results exist.
