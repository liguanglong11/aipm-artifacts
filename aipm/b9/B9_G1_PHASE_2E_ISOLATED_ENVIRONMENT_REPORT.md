# B9 G1 Phase 2E — Isolated Environment Report (Revision 2 — Completed)

- Date: 2026-12-14
- Phase: **2E — B+ Split Store isolated prototype validation**
- Status: **ISOLATED ENVIRONMENT VALIDATED — DISPOSABLE VM USED**
- Isolation disposition: **PASS for this isolated experiment**
- B+ : **EXPERIMENTAL / RESEARCH ONLY**
- G1: **CLOSURE NOT ACHIEVED**
- B9: **NOT READY / NOT AUTHORIZED**
- A1.1: **NOT AUTHORIZED**
- R-24: **PROPOSED / NOT ACCEPTED**
- M2.1 baseline: **UNCHANGED**

> Revision 2 supersedes the initial precheck STOP (Revision 1). Revision 1 had found no VM manager/tool installed; it did not yet evaluate Apple's built-in Virtualization.framework. A user-space, disposable macOS VM was then created with Virtualization.framework using no host admin, no host account/permission change, no host launchd service, and no real AIPM integration. This report records the actual isolated environment used.

## 1. Host precheck facts (read-only)

- Host: macOS 27.0.1 (build 26A434), Darwin 27.0.0 arm64, Apple M1, 8 GB, SIP enabled.
- `kern.hv_support=1`, `kern.hv_vmm_present=0`: Apple silicon hypervisor support is present; host is not itself a disposable VM.
- No Docker/Podman/QEMU/UTM/VirtualBox/Parallels/tart etc. was installed.
- `swiftc`/Command Line Tools and `/System/Library/Frameworks/Virtualization.framework` were available.
- `VZVirtualMachine.isSupported == true` and `VZMacOSRestoreImage.latestSupported` worked when the user-space helper was signed ad hoc with the `com.apple.security.virtualization` entitlement.
- Current host session did not use sudo (host `sudo` was not permitted); **no host admin was needed or used**.

## 2. Disposable VM created

- Guest OS: **macOS 27.2.1 (26B131), arm64** — installed from restore image `UniversalMac_27.2.1_26B131_Restore.ipsw`.
- Restore image URL: `https://updates.cdn-apple.com/2026FallFCS/c202a724-db7e-4d56-917b-110aa0226507/UniversalMac_27.2.1_26B131_Restore.ipsw`.
- Restore image bytes: **25,595,954,706**; SHA-256: `233e85a09887579d47d0b195e7db72be7f204261059c6946f719acf6b300814f`.
- VM configuration: 2 vCPU, 4 GiB RAM, 64 GiB sparse disk, 32 MiB auxiliary storage; Apple Virtualization.framework; VZMacOSBootLoader; VZMacPlatformConfiguration; VZMacOSInstaller.
- VM location (host user-space): `/Users/wang/Downloads/AIPM-Workspace/.b9_phase2e_work/vm`.
- Installed-state APFS clone snapshot: `/Users/wang/Downloads/AIPM-Workspace/.b9_phase2e_work/vm_install_snapshot` (25 GiB directory; APFS clone).
- First boot: `VZMacGuestProvisioningOptions` created `b9admin` (UID 501) and enabled Remote Login; host SSH key installed; subsequent tests used SSH key only. Guest admin's sudo is guest-only.
- Guest address: `192.168.64.2` (VZNATNetworkDeviceAttachment; no host-shared workspace).

## 3. Guest test principals (all VM-only)

| Principal | UID | Purpose |
| --- | ---: | --- |
| b9admin | 501 | Test administrator/authorizer; guest-only NOPASSWD sudo; simulates Human approval (NOT a human proof) |
| b9broker | 502 | Test broker owner/daemon run identity; owns protected store |
| b9client | 503 | Normal test client and same-UID adversarial client; cannot sudo or invoke launchctl |

No host account, group, ACL, ownership, launchd job, or host security setting was changed. These accounts exist only inside the disposable VM.

## 4. Protected test store and broker

- Guest store: `/Library/Application Support/AIPM-B9Test/store` — owner `b9broker`, group `staff`, mode 700.
- All store ancestors through `/`: root/admin/wheel-owned, not writable by `b9client` (e.g. `/` root wheel 755; `/Library` root wheel 755; `/Library/Application Support` root admin 755; `/Library/Application Support/AIPM-B9Test` root wheel 755; store `drwx------`).
- Target: `store/current/B9_TEST_TARGET.txt` (mode 600, owner b9broker).
- Broker LaunchDaemon label: `system/com.aipm.b9.testbroker`; Mach service `com.aipm.b9.testbroker`; binary `/Library/Application Support/AIPM-B9Test/bin/b9brokerd`; UserName `b9broker`; KeepAlive true.
- Test code is marked **EXPERIMENTAL / DISPOSABLE / NOT FOR PRODUCTION** and is not a production service/path proposal.
- Code signature: ad-hoc test signatures; caller NSXPC code-signing requirement pins two cdhashes (`b9client` a331fdb9… and `b9authorizer` 14b8f2a0…); brokered role is additionally gated by effective UID. No Developer ID/notarization or production credential is claimed.
- Host real `AIPM/` source/protected files were never mounted in the VM and were not modified.

## 5. Isolation from the real AIPM workspace

- The VM has its own guest filesystem, kernel, launchd domain and UID namespace; no host directory sharing was configured.
- Tests used only guest `/Library/Application Support/AIPM-B9Test` and guest `/tmp` fixture files.
- Host AIPM git baseline was checked independently before/after: HEAD unchanged, tracked diff unchanged, 18/18 frozen hashes match, L0/L1/L4 absent.
- The lab is disposable but not claimed to be a production sandbox; host/root compromise remains outside the B+ threat boundary.

## 6. Post-test final-state annotation

After the independent recheck and clean-store verification, guest `shutdown -h now` was issued and the host VM runner was terminated after it did not self-exit. The VM is not running and its guest broker is not running now. No paused/suspended VM process or open disk-image handle was found during the closure audit (`B9_G1_PHASE_2E_CLOSURE_AUDIT.md`). The evidence/VM files remain on disk; no evidence is deleted.

## 6. Precheck conclusion

**ISOLATED ENVIRONMENT VALIDATION: PASS** — a genuinely separate, disposable macOS VM was used for the prototype and all tests. No real-system permission, account, service or user-workspace changes were required.

Limits carried forward: ad-hoc signing, no full XPC audit token, no power-cut testing, no production deployment, and no Human approval. See `B9_G1_PHASE_2E_TEST_RESULTS.md`, `B9_G1_PHASE_2E_FINAL_ASSESSMENT.md`, and the independent `B9_G1_PHASE_2E_REDTEAM_REVIEW.md`.

```text
ISOLATED ENVIRONMENT VALIDATION: PASS (DISPOSABLE VM)
HOST PERMISSIONS/ACCOUNTS/SERVICES CHANGED: NO
B+ : EXPERIMENTAL / RESEARCH ONLY
R-24: PROPOSED / NOT ACCEPTED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
M2.1 BASELINE: UNCHANGED
```
