# B9 G1 Phase 2E — Closure Audit

- Date: 2026-12-14
- Audit window: 20:40–20:47 CST (post-test closure audit; initial checks 20:40–20:43, independent fact review 20:44–20:47)
- Nature: **READ-ONLY CLOSURE AUDIT / RESEARCH RECORD** — no new implementation
- Phase 2E prior evidence package: commit `50e895d9e9fd607c9089e2176631ff50ea655212`
- B+ : **EXPERIMENTAL / RESEARCH ONLY**
- G1: **CLOSURE NOT ACHIEVED**
- B9: **NOT READY / NOT AUTHORIZED**
- A1.1: **NOT AUTHORIZED**
- R-24: **PROPOSED / NOT ACCEPTED**
- M2.1 baseline: **UNCHANGED**

> This audit does not modify VM images, snapshots, test result rows, red-team findings, or source/test evidence. It records post-test final state and host inventory facts. The only report edits are clearly marked closure annotations; historical test-time statements remain intact.

## 1. Scope and method

Allowed: read-only checks of Phase 2E deliverables, VM final-state evidence, host assets, Git state, and artifact report corrections. No host permission/account/ACL change, no production service, no AIPM source/doc change, no VM restart/reboot, no snapshot deletion, no R-24 acceptance, and no B9/A1.1 authorization occurred in this audit.

Checks used: `date`, `stat`, `du`, `ls`, `pgrep`, `lsof`, `launchctl print`, `git status/ls-files/diff`, file hashing, and inspection of the already-published Phase 2E reports. No guest command was run after shutdown.

## 2. C1 — VM final-state evidence

### 2.1 Timeline

| Time (CST, 2026-12-14) | Evidence / event |
| --- | --- |
| ~20:25 | Independent red-team recheck ends; its report says VM left running with broker PID 8854, store reset clean. This is review-time state, not final state. |
| ~20:30 | Lead makes last guest status check before shutdown: broker UID 502, target_hash `ABSENT`, epoch 1, audit_seq 1, blocked null. |
| then | Guest `sudo shutdown -h now` was issued; guest printed `System shutdown time has arrived`. |
| ~20:33 | Host VM runner (`vm_tool` inside background job) had not self-exited; it was cancelled via job kill (SIGTERM) after waiting. |
| 20:42:06 | Closure check: `pgrep -fl 'vm_tool|b9brokerd'` found no process; `lsof` found no open handle on VM disk/AuxiliaryStorage; `launchctl print system/com.aipm.b9.testbroker` found no host service. |
| 20:40–20:43 | Source/report inventory and Git baseline checks completed. |

Filesystem timestamps support the shutdown boundary: `vm/B9TestDisk.img` and `vm/AuxiliaryStorage` last modified **20:30:31**; installed snapshot was last modified **19:50:51**. `run.log` is **0 bytes** (the host runner did not flush an exit record). These are post-test facts and do not change the earlier test records.

### 2.2 Questions and answers

| Question | Finding | Evidence / status |
| --- | --- | --- |
| Is the VM normally shut down? | Guest shutdown was requested and accepted; no VM runner or open disk handle remains. The host wrapper did not self-exit and had to be terminated, so a clean hypervisor `stopped` event/exit status was **not captured**. | `shutdown -h now` output, file mtimes, job cancellation, closure checks. **SAFE TO STATE: VM is off/no active VM; exact hypervisor clean-stop record UNVERIFIED.** |
| Is guest Broker still running? | No VM is running now, so guest broker cannot be running. Last pre-shutdown check showed broker UID 502 running; that is a historical test-time state only. | Last status JSON + post-shutdown process/disk checks. |
| Is any paused/suspended/residual VM state present? | None detected: no `vm_tool`, no `b9brokerd` host process, no open VM disk handle; no host launchd test service. | `pgrep`, `lsof`, `launchctl print`; closure window. |
| Final runtime state evidence | VM files retained; no active VM; snapshot retained untouched; guest final store state recorded before shutdown (`target_hash=ABSENT`, epoch 1, audit_seq 1, blocked null). | Read-only hash/size/timestamp checks; `B9_G1_PHASE_2E_CLOSURE_EVIDENCE.json`. |

**C1 conclusion: VM_OFF / no active or paused VM detected. Clean-shutdown record: PARTIAL/UNVERIFIED because host runner did not self-exit.** This is not a test failure and does not change earlier functional findings.

## 3. C2 — Host-side artifact inventory

Root: `/Users/wang/Downloads/AIPM-Workspace/.b9_phase2e_work/` (outside the AIPM Git worktree; parent workspace is not a Git repository).

### 3.1 Actual disk usage (du, 1024-byte blocks)

| Path/group | Actual disk usage | Notes |
| --- | ---: | --- |
| `.b9_phase2e_work` total | 82,670,848 KiB ≈ 78.85 GiB (`du -sh` 79G) | 41 top-level entries |
| `vm/` | 31,281,820 KiB ≈ 29.83 GiB | `B9TestDisk.img` 64 GiB sparse, 33,579,164-byte AuxiliaryStorage, hardware/machine data, INSTALLED marker |
| `vm_install_snapshot/` | 26,391,800 KiB ≈ 25.17 GiB | installed-state APFS clone snapshot; retained untouched |
| Restore image `UniversalMac_27.2.1_26B131_Restore.ipsw` | 24,996,052 KiB ≈ 23.84 GiB | 25,595,954,706 bytes; SHA-256 `233e85a09887579d47d0b195e7db72be7f204261059c6946f719acf6b300814f` |
| `prototype/` | 44 KiB | README + 4 Swift sources + quiesce script |
| `tests/` | 100 KiB | group result JSONs + audit snapshots |
| `redteam_artifacts/` | 532 KiB | initial + recheck structured results/evidence |
| `swift/` | 296 KiB | VM build/probe tool sources/binaries (temporary; includes test VM password in source) |
| Other top-level files (logs, credentials, scripts, manifests) | remaining small files | top-level entries include restore/install/run logs, guest bootstrap helpers, `guest_key*`, `.exp` files, `vz.entitlements`, `publish_phase2e_final.py`, etc. |

Also: `vm/` and snapshot each have sparse 64GiB B9TestDisk.img; logical file size does not equal actual blocks. No asset was deleted.

### 3.2 Git status of these assets

- The audit root is **outside** `/Users/wang/Downloads/AIPM-Workspace/AIPM` (the only Git worktree); the parent workspace has no Git repository.
- Therefore `.b9_phase2e_work` has **no tracked/untracked/ignored status in AIPM**. `git -C AIPM ls-files '.b9_phase2e_work/*'` returned no files; `git -C AIPM ls-files --others --exclude-standard` does not list it because it is outside the repo.
- No Phase 2E asset was copied into AIPM source/docs; no `.b9_phase2e_work` entry is in AIPM tracked or untracked lists.

### 3.3 Sensitive credentials / privacy-relevant host artifacts

| File(s) | Sensitivity | Location/evidence |
| --- | --- | --- |
| `guest_key` (419 bytes, mode 0600) | OpenSSH test private key; unencrypted test-only key | host workdir; **not in published artifact commit** |
| `guest_key.pub` | public key | host workdir |
| `askpass.sh` (32 bytes, 0755), `guest_install_key.exp`, `guest_authorize_key.exp` | contain the disposable guest password in plaintext | host workdir; do not publish/copy to artifacts |
| `swift/vm_tool.swift` (source) and `swift/vm_tool` (compiled binary) | include/embed the same disposable guest provisioning password | host workdir; not in published artifact commit |
| `redteam_artifacts/round1_console.log` | contains ephemeral test grant-token data from the shut-down VM | host workdir; not in published artifact commit |
| VM disk/snapshot | contains guest accounts, authorized SSH key, password material, test store/audit | treat as sensitive test-only artifacts; do not redistribute |

No production credentials were used. The published Phase 2E report/source JSON files were checked: they contain no `BEGIN OPENSSH PRIVATE KEY` and no guest password strings. The VM test accounts are guest-only and the VM is off. **No credential removal was performed** (prohibited).

## 4. C3 — AIPM Git baseline verification

Audited repository: `/Users/wang/Downloads/AIPM-Workspace/AIPM`.

| Check | Result |
| --- | --- |
| HEAD | `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182` (unchanged) |
| branch | `main` |
| staged diff | **empty / 0 files** |
| tracked diff | **6 files / +127 / −64** |
| tracked diff names | `docs/AGENT_AUTHORIZATION_API.md`, `docs/AGENT_AUTHORIZATION_FLOW.md`, `docs/AGENT_CAPABILITY_CATALOG.md`, `docs/AGENT_CAPABILITY_MODEL.md`, `docs/CORE_DATA_MODEL.md`, `docs/GOVERNANCE_SPEC.md` |
| untracked files | **179** — docs 109 (`docs/reviews` 60, `docs/adr` 15, other docs 34), audit 70; 176 `.md` + 3 `.zip`; **none with mtime during Phase 2E** (latest 17:34:46, before 19:10), no untracked under `src/`, 0 symlinks. Full path list: `B9_G1_PHASE_2E_AIPM_UNTRACKED_FILES.txt`. |
| ignored files | **20,416** (`git ls-files --others --ignored --exclude-standard`): `.toolchain` 15,881, `.venv` 4,461, and small project caches (`.pytest_cache`, `aipm_engine` 26, `tests` 22, `backend` 11, `audit` 4, etc.). Not authored by Phase 2E; no Phase 2E path. |
| 18 frozen hashes | **18/18 match**; manifest SHA-256 `b62c6c1ce7ff720e969e572244b633c1f45ddf7d622be8a00ac49bd8abe3fc4a` |
| L2 target | `docs/adr/ADR-M2-064.md` `71c6199e394f8ccc3bcfcc0c11a13aad6da4aab41c414ca9ce2bb5766ef537b3` (matches approved pre-state) |
| L3 target | `docs/M2_1_DESIGN_FREEZE_MANIFEST.md` `b62c6c1ce7ff720e969e572244b633c1f45ddf7d622be8a00ac49bd8abe3fc4a` (matches approved pre-state) |
| L0/L1/L4 | `docs/ADR_M2_064_ACCEPTANCE_RECORD.md`: **ABSENT**; `docs/ADR_M2_064_CHANGE_RECORD_CORE.md`: **ABSENT**; `docs/ADR_M2_064_LANDING_RECEIPT.md`: **ABSENT** |
| AIPM formal path | `$HOME/Library/Application Support/AIPM` still **ABSENT** |
| Phase2E source/docs ingress | **None**; `.b9_phase2e_work` outside repo; no untracked file in Phase2E window |

**Important:** tracked diff being unchanged does not mean the tree is clean. The **179 pre-existing untracked files and 20,416 ignored paths are real and are now explicitly reported**. No file was removed or staged by this audit.

## 5. C4 — Evidence consistency and required annotations

### 5.1 Findings

1. `B9_G1_PHASE_2E_TEST_RESULTS.md` said: “Test VM was left with broker running, store reset clean after review…” — true at the independent-review handoff (~20:25), not the post-test final state (VM off after ~20:30). It remains in the report as historical context with a new **post-test closure annotation**.
2. `B9_G1_PHASE_2E_FINAL_ASSESSMENT.md` and `B9_G1_PHASE_2E_ISOLATED_ENVIRONMENT_REPORT.md` required explicit post-test final-state notes; they now have them.
3. `B9_G1_PHASE_2E_REDTEAM_REVIEW.md` records the reviewer's **review-time** final state (broker running PID 8854). It is independent evidence and was **not rewritten**. This closure audit records the later state.
4. The earlier `B9_G1_PHASE_2E_REDTEAM_STOP_REVIEW.md` was a Round-1 precheck STOP decision before the Virtualization.framework VM was created; it is a historical record superseded by the completed environment/prototype evidence and is not current final state.
5. Lead-test counts are consistent: 56 rows / 52 PASS / 4 UNVERIFIED-or-known-limitation; independent: 54 initial structured rows + 20 recheck rows; final independent verdict NO_BLOCKING_FINDINGS after F-01 fix.
6. No test-result row, red-team finding, source/test file, VM, snapshot, or audit chain file was edited by this closure audit. Only this report and the three annotated narrative reports are new evidence-layer additions.

### 5.2 Final-state statement (authoritative closure view)

- **VM state:** no active VM; shutdown requested and accepted; no runner/disk handle; no paused/suspended state found.
- **Guest broker:** not running now; last observed running before shutdown with target absent/epoch 1/audit_seq 1/blocked null.
- **Host system:** no host test service; no host permission/account/ACL change.
- **Evidence:** retained; no deletion/modification.

## 6. Closure status

```text
PHASE 2E CLOSURE AUDIT: COMPLETE (READ-ONLY)
C1 VM FINAL STATE: OFF / NO ACTIVE OR PAUSED VM; CLEAN-HYPERVISOR-STOP RECORD UNVERIFIED
C2 HOST ASSET INVENTORY: COMPLETE; 79 GiB RETAINED; SENSITIVE TEST CREDENTIALS IDENTIFIED
C3 GIT BASELINE: HEAD ebf898a4...; 6 TRACKED MODIFIED; 179 UNTRACKED; 20,416 IGNORED; 18/18 FROZEN; L0/L1/L4 ABSENT
C4 EVIDENCE CONSISTENCY: ANNOTATED, HISTORICAL TEST RECORDS PRESERVED
B+ : EXPERIMENTAL / RESEARCH ONLY
R-24: PROPOSED / NOT ACCEPTED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
M2.1 BASELINE: UNCHANGED
```

This closure audit is research evidence only. It grants no production approval, implementation authorization, risk acceptance, B9 Formal Landing, or A1.1 approval.
