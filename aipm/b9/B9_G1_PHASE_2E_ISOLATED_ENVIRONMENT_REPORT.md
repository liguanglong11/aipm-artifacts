# B9 G1 Phase 2E — Isolated Environment Report

- Phase: **2E — B+ Split Store isolated prototype validation, Stage 1 precheck**
- Date: 2026-12-14
- Status: **STOPPED AT ENVIRONMENT PRECHECK — NO PROTOTYPE**
- Isolated environment validation: **FAIL / NOT AVAILABLE**
- B+ prototype: **NOT BUILT / NOT AUTHORIZED**
- B+ : **EXPERIMENTAL / RESEARCH ONLY**
- R-24: **PROPOSED / NOT ACCEPTED**
- G1: **CLOSURE NOT ACHIEVED**
- B9: **NOT READY / NOT AUTHORIZED**
- A1.1: **NOT AUTHORIZED**
- M2.1 baseline: **UNCHANGED**

> This report is a stop notice under Phase 2E's environment precheck. No prototype, accounts, permissions, ACLs, launchd service, XPC broker, formal lock or formal write was created. Human must approve a disposable isolated environment separately before any prototype may begin.

## 1. Precheck results

| # | Required precheck | Observed | Result |
| ---: | --- | --- | --- |
| 1 | macOS version/architecture | macOS 27.0.1 (build 26A434), Darwin 27.0.0 arm64, Apple M1, 8 GB | PASS (host recorded) |
| 2 | Isolation technology available | `kern.hv_support=1`, `kern.hv_vmm_present=0`; no VM/container CLI/app available: no docker, podman, qemu, lima, multipass, vagrant, VBoxManage, vmrun, tart, utm; no UTM/VMware/Parallels/VirtualBox/Docker Desktop app | **FAIL — no usable isolation stack found** |
| 3 | Existing disposable VM / snapshot / other isolated env | Standard VM dirs absent; no UTM/VMware/VirtualBox/Parallels dirs; home search found no `.utm/.vmwarevm/.pvm/.qcow2/.vmdk/.tvm/.vbox` candidate; process inventory unavailable (`ps` denied), so no process claim is made | **FAIL — none found** |
| 4 | Simulate different UID / dedicated principal | Current UID 501 in admin group, but `sudo` command returns **Operation not permitted** in this execution environment; creating a test/system account would modify host accounts (not allowed); no dedicated test principal exists | **FAIL / NOT AVAILABLE** |
| 5 | Safely test launchd, XPC and filesystem permissions | `launchctl` exists; however installing/registering a test LaunchDaemon and creating a protected ownership/ACL layout requires host admin/ownership changes; no disposable guest; `sandbox-exec` returns **Operation not permitted** and is not a substitute for a VM anyway | **FAIL / NOT ATTEMPTED** |
| 6 | Need administrator permission | Creating a disposable guest VM, guest accounts, test LaunchDaemon, ownership-permission setup requires admin/root in an isolated guest; current host admin use is not authorized or safely available | **YES — separate approval required** |
| 7 | Isolation from real AIPM workspace | No VM; tests would run on the same host/UID/kernel as the real workspace; no approved isolated environment; `/bin/ps` is also blocked by the execution environment, so process inventory is unavailable | **FAIL / NOT ISOLATED** |

**Precheck conclusion: FAIL. STOP.** Per the task's stop condition, no prototype may be built or tested on this host.

## 2. Actual environment evidence (read-only)

Actual output (2026-12-14):

```text
ProductName:    macOS
ProductVersion: 27.0.1
BuildVersion:   26A434
Darwin MacBook-Pro.local 27.0.0 ... arm64
kern.hv_support: 1
kern.hv_vmm_present: 0
Apple M1, 8 GB

MISSING docker, podman, qemu-system-aarch64, qemu-system-x86_64,
        limactl, multipass, vagrant, VBoxManage, vmrun, tart, utm
FOUND sandbox-exec /usr/bin/sandbox-exec
FOUND launchctl /bin/launchctl
No VM app found in /Applications (no UTM/VMware/Parallels/VirtualBox/Docker/Podman)

sandbox-exec -p '(version 1)(allow default)' /bin/echo sandbox_probe_ok
sandbox-exec: sandbox_apply: Operation not permitted
sudo -n true
bash: /usr/bin/sudo: Operation not permitted (exit 126)
SIP status: enabled
launchctl gui/501 is readable
```

The host hardware advertises hypervisor support (`kern.hv_support=1`) but there is no installed VM manager, no guest OS image, no snapshot, and no approved admin path. Hypervisor capability alone is not an isolated environment.

## 3. Why STOP is mandatory

Phase 2E allows prototype work only after the isolated environment precheck passes. Required test properties cannot be validly tested on the current host:

- Only **real different-UID/dedicated-principal ownership** can validate same-UID direct-write exclusion. A same-UID temp directory cannot.
- Installing/registering a test launchd/XPC broker and creating protected store ownership/ACL requires admin/ownership changes. Current `sudo` is blocked; creating accounts/permissions is both prohibited and would touch the real host.
- `sandbox-exec` is denied here and would not establish UID/ownership separation or a disposable trust boundary.
- No VM/snapshot exists; any tests run on the host share the real AIPM workspace, kernel, user, and filesystem. The required separation from real AIPM cannot be proven.
- `ps` is blocked, so old-process/old-FD verification would be impossible even if a prototype were started.
- The task explicitly says: if host permission/account/service changes are required, or if test isolation cannot be confirmed, **STOP and wait for separate Human approval**.

Therefore this Phase 2E ends before prototype design implementation/testing. No T1–T6 test is claimed.

## 4. Minimum environment required for a future prototype

Human must separately approve and provide a disposable isolated environment. Preferred:

- A **throw-away macOS VM** (e.g. via Apple Virtualization framework or an approved VM product) on a snapshotable local disk, matching the target macOS/arm64 environment; **no shared folders** with the host; preferably network-disabled; no host keychain/Apple ID/credentials.
- Guest admin/root explicitly authorized **only inside the guest** for test setup; at least:
  - a dedicated broker system account/UID (e.g. `_b9_test_broker`),
  - a normal client UID (e.g. `b9client`),
  - a same-UID adversarial client UID (same as client; separate process),
  - root/admin for launchd/test service setup **in the VM**.
- Guest store on a local APFS volume under a system-owned path, with **all ancestors** owned by root/broker and not writable by the client UID.
- Test LaunchDaemon/XPC endpoint owned by the broker principal; a test code-signing identity (ideally Developer ID test or a controlled ad-hoc identity) and test certificate; no production/real service.
- Snapshot/revert and a clean-image hash; offline repository copy or fixtures only; no access to the real `/Users/wang/.../AIPM` workspace.
- Ability to list and kill guest processes (to verify old process/FD quiescence); no host-wide process/permission changes.
- Clear retention/destroy policy and no use of real B9 formal paths.

If Human supplies an existing disposable VM, record its image/snapshot identifiers; do not use a shared folder that maps to the real AIPM tree. If the VM requires host admin/VM installation, that installation must be separately authorized in a future phase.

## 5. Risk analysis of proceeding on the host

| Proceeding on current host | Consequence |
| --- | --- |
| Create test system account/UID | Real host account change; forbidden without separate approval |
| chown/ACL test directories in real user tree | Host permission change; may break real workflows/security; forbidden |
| Install test LaunchDaemon/XPC as root | Production/host service registration; requires root; forbidden |
| Use same UID temp dirs | Cannot establish real UID separation; would produce a misleading PASS |
| Use `sandbox-exec` | Operation not permitted; not a VM/UID boundary |
| Share real AIPM workspace paths | Could modify real files/Git baseline; no isolation |
| Use `sudo` to simulate root/broker | `sudo` blocked; any workaround would violate restrictions |
| No `ps` | Cannot verify no old process/FD and quiescence; safety gate unavailable |

No permission/ACL change, account, service, or file was attempted.

## 6. Required Human decision

Before a future Phase 2E prototype attempt, Human must separately decide/authorize:

1. **Provide or authorize a disposable isolated macOS VM** (image/snapshot and scope), or explicitly stop B+.
2. Authorize **guest-only** admin/root setup of test accounts, ownership/ACL, test LaunchDaemon/XPC broker and code-signing/cert material.
3. Authorize the test-only broker principal/UID and client/attacker UIDs; no production account.
4. Confirm no real AIPM workspace/shared folder is mounted and agree snapshot/destroy policy.
5. Authorize the test scope T1–T6 and deletion/retention of test artifacts.
6. Keep R-24 unaccepted, B9/A1.1 unauthorized, and M2.1 baseline unchanged.

This report does not request or grant those approvals. If Human does not provide an isolated environment, the correct outcome remains **STOP / NO-GO for prototype**.

## 7. Status

```text
STOPPED AT PHASE 2E ISOLATED ENVIRONMENT PRECHECK
ISOLATED ENVIRONMENT VALIDATION: NOT AVAILABLE / FAIL
B+ PROTOTYPE: NOT BUILT
T1–T6 TESTS: NOT RUN
INDEPENDENT PROTOTYPE RED-TEAM: NOT POSSIBLE (NO PROTOTYPE)

B+ : EXPERIMENTAL / RESEARCH ONLY
R-24: PROPOSED / NOT ACCEPTED
G1: CLOSURE NOT ACHIEVED
B9: NOT READY / NOT AUTHORIZED
A1.1: NOT AUTHORIZED
M2.1 BASELINE: UNCHANGED
```
