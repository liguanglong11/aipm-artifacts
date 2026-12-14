# B9 Single-Writer Lock Technical Validation

- Phase: **2A — isolated technical validation**
- Date: 2026-12-14
- Status: **G1_TECHNICAL_VALIDATION_PASS**
- **G1 CLOSURE: NOT ACHIEVED**
- **Proposed final-spec mitigations: NOT YET TESTED**
- Scope: **cooperative single-writer lock primitive and proposed path policy**
- Approval state: **PROPOSAL ONLY — NOT HUMAN APPROVED**
- B9 formal landing: **NOT AUTHORIZED**

> A PASS means the technical evidence is ready for Human review. It does not approve the lock path, authorize a lock implementation for B9, make B9 READY, or grant any formal landing/A1.1 authorization.

## 1. Inputs and baseline

- Gap-closure plan: `aipm/b9/B9_READINESS_GAP_CLOSURE_PLAN.md`, commit `397b114d724b75d2fa4043bf3eaa0a689b7b9b6b`, 27,203 bytes, SHA-256 `c1763ea8e8e2ca2630f8835516fabab73704460c3ac88b559fbcacb05d8af1bb`.
- Current precheck report: `aipm/b9/B9_FINAL_AUTHORIZATION_PRECHECK_REPORT.md`, commit `b3b39c7d1e131c7831fd076044abadb80e9d65a5`, 11,459 bytes, SHA-256 `14bc9d26fd855b9c4863505dd5033e78d503e3d91a00684937e91f689cf39631`.
- Proposal under test:
  - primitive: `flock(LOCK_EX | LOCK_NB)`;
  - proposed path: `$HOME/Library/Application Support/AIPM/locks/B9_FORMAL_LANDING.lock`;
  - parent mode `0700`, lock file mode `0600`, local filesystem only;
  - no waiting, no automatic retry, no automatic stale-lock deletion.
- No formal B9 lock path was created. The harness never used the proposed formal path; it was verified **ABSENT after testing** (no before-test file check was recorded).

## 2. Test environment

Actual environment observed:

```text
macOS: 27.0.1
Kernel: Darwin 27.0.0 arm64
Python: 3.9.6
UID/GID: 501/20
Filesystem: APFS, local data volume (/System/Volumes/Data)
Test base: /var/folders/vk/60drg9ys34sgqkzmkpnxl4k80000gn/T/b9_lock_validation_h98t55t8
Formal proposed lock path: ABSENT
```

The test used a disposable `mkdtemp` directory under `/var/folders/...`; it did not use the proposed formal path, AIPM repo files, or any protected path.

## 3. Harness

- Harness: `/tmp/b9_lock_test.py`
- Command: `python3 /tmp/b9_lock_test.py`
- Captured output: `/tmp/b9_lock_validation_output.txt`
- Child holder: separate Python process; opens the lock with `os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW`, mode `0600`; calls `fcntl.flock(fd, LOCK_EX|LOCK_NB)`; then blocks on stdin.
- Normal close: parent sends `CLOSE\n`; child closes its FD and exits.
- SIGKILL: parent sends `SIGKILL`; child return code observed as `-9`.
- Contender: separate process or parent; opens the same canonical path and calls `flock` with `LOCK_NB`.
- Failure mapping: `EAGAIN` (macOS observed errno for lock contention) → harness `ABORTED`; no wait/retry.
- Permissions: test policy inspected directory/file modes and ownership; invalid-mode fixtures were used to test the policy function. This was not a multi-UID authorization test.
- **No actual B9 implementation exists yet**; the harness tests the OS primitive and proposed validation rules, not a production B9 launcher.

## 4. Test matrix and actual results

| # | Test | Expected under cooperative model | Actual |
| ---: | --- | --- | --- |
| 1 | Two independent processes, same canonical lock path | second immediately fails | `T1_SECOND_ACQUIRED=False`; `EAGAIN`; elapsed `0.516 ms`; `T1_ABORTED=True` |
| 2 | Holder closes FD normally | second acquires after close | child exit `0`; `T1_AFTER_CLOSE_ACQUIRED=True` |
| 3 | Holder is SIGKILLed | kernel releases; second acquires | child return `-9`; `T2_AFTER_SIGKILL_ACQUIRED=True` |
| 4 | Same file via symlink, hardlink, `..` path | canonical same-inode alias must not bypass; final symlink should be rejected by `O_NOFOLLOW` | final symlink with `O_NOFOLLOW`: `ELOOP`; hardlink: `EAGAIN`; symlink followed without `O_NOFOLLOW`: `EAGAIN`; `sub/../lock`: `EAGAIN` |
| 5 | Lock file replacement by same-UID harness parent | disclosed residual; new inode may be lockable | `T4_REPLACEMENT_NEW_INODE_ACQUIRED=True`; `T4_LOCK_SPLIT_DEMONSTRATED=True`; old holder alive `True` (child FD held until close) |
| 6 | Parent directory replacement by same-UID harness parent | disclosed residual; canonical path may point to a new directory | `T4_PARENT_REPLACEMENT_NEW_LOCK_ACQUIRED=True`; `T4_PARENT_LOCK_SPLIT_DEMONSTRATED=True`; old holder alive `True` |
| 7 | Permissions | valid dir `0700`/file `0600` accepted by policy; invalid modes rejected | policy `pass=True` uses pre-open `os.stat`; separate `fstat` read: `mode=0o600 uid=501 nlink=1`; dir `0755` pass=False; file `0644` pass=False; hardlink nlink=2 |
| 8 | Lock-file content / external lock-file write | content is not authority; same-UID external writes may succeed | parent wrote `UNLOCKED pid=999` (harness code); separate process wrote lock file exit `0`; observed content `EXTERNAL_LOCK_WRITE`; second lock `False`, `EAGAIN` |
| 9 | Conflict handling | no wait/no retry; ABORTED | `T1_ELAPSED_MS=0.516`; `ABORTED=True`; no retry loop |
| 10 | Non-cooperative external target write | flock does not block writer that ignores it | external target write exit `0`; target bytes `EXTERNAL_WRITE` |
| 11 | FD lifetime / dup | lock remains while duplicate FD open; released after all close | dup-FD contender while open exit `2` (`BLOCKED EAGAIN`); after dup close exit `0` (`ACQUIRED`) |

### Actual captured output

```text
macos=27.0.1
python=3.9.6
uname=Darwin MacBook-Pro.local 27.0.0 Darwin Kernel Version 27.0.0: Tue Aug 11 21:05:27 PDT 2026; root:xnu-13432.1.9~1/RELEASE_ARM64_T8103 arm64
base=/var/folders/vk/60drg9ys34sgqkzmkpnxl4k80000gn/T/b9_lock_validation_h98t55t8
fs_type=APFS
fsid=16777232
uid=501
gid=20
T1_SECOND_ACQUIRED=False
T1_SECOND_ERRNO=EAGAIN
T1_ELAPSED_MS=0.516
T1_ABORTED=True
CHILD_NORMAL_EXIT=0
T1_AFTER_CLOSE_ACQUIRED=True
T1_AFTER_CLOSE_ERRNO=None
TEST_STATUS=test_competition_close:DONE
CHILD_SIGKILL_RETURN=-9
T2_AFTER_SIGKILL_ACQUIRED=True
T2_ERRNO=None
TEST_STATUS=test_sigkill:DONE
T3_SYMLINK_NOFOLLOW_ACQUIRED=False
T3_SYMLINK_NOFOLLOW_ERRNO=ELOOP
T3_HARDLINK_ACQUIRED=False
T3_HARDLINK_ERRNO=EAGAIN
T3_SYMLINK_FOLLOW_ACQUIRED=False
T3_SYMLINK_FOLLOW_ERRNO=EAGAIN
T3_DOTDOT_ACQUIRED=False
T3_DOTDOT_ERRNO=EAGAIN
CHILD_NORMAL_EXIT=0
TEST_STATUS=test_aliases:DONE
T4_REPLACEMENT_NEW_INODE_ACQUIRED=True
T4_REPLACEMENT_ERRNO=None
T4_LOCK_SPLIT_DEMONSTRATED=True
T4_OLD_HOLDER_ALIVE_DURING_SPLIT=True
T4_PARENT_REPLACEMENT_NEW_LOCK_ACQUIRED=True
T4_PARENT_REPLACEMENT_ERRNO=None
T4_PARENT_LOCK_SPLIT_DEMONSTRATED=True
T4_PARENT_OLD_HOLDER_ALIVE=True
CHILD_NORMAL_EXIT=0
CHILD_NORMAL_EXIT=0
TEST_STATUS=test_replacement:DONE
T5_VALID_MODE={'dir_mode': '0o700', 'file_mode': '0o600', 'dir_uid': 501, 'file_uid': 501, 'pass': True}
T5_VALID_FSTAT={'mode': '0o600', 'uid': 501, 'nlink': 1}
T5_BAD_DIR_MODE={'dir_mode': '0o755', 'file_mode': '0o600', 'dir_uid': 501, 'file_uid': 501, 'pass': False}
T5_BAD_FILE_MODE={'dir_mode': '0o700', 'file_mode': '0o644', 'dir_uid': 501, 'file_uid': 501, 'pass': False}
T5_HARDLINK_NLINK=2
TEST_STATUS=test_permissions:DONE
T6_EXTERNAL_LOCKFILE_WRITE_EXIT=0
T6_EXTERNAL_LOCKFILE_WRITE_STDERR=
T6_LOCKFILE_CONTENT=EXTERNAL_LOCK_WRITE
T6_SECOND_ACQUIRED_WITH_FAKE_CONTENT=False
T6_ERRNO=EAGAIN
T6_EXTERNAL_TARGET_WRITE_EXIT=0
T6_EXTERNAL_TARGET_BYTES=EXTERNAL_WRITE
CHILD_NORMAL_EXIT=0
TEST_STATUS=test_content_and_noncooperative:DONE
T7_DUP_FD_WHILE_OPEN_EXIT=2
T7_DUP_FD_WHILE_OPEN_OUT=BLOCKED EAGAIN
T7_DUP_FD_AFTER_CLOSE_EXIT=0
T7_DUP_FD_AFTER_CLOSE_OUT=ACQUIRED
TEST_STATUS=test_dup_fd:DONE
BASE_END=/var/folders/vk/60drg9ys34sgqkzmkpnxl4k80000gn/T/b9_lock_validation_h98t55t8
```

## 5. Security findings

### S1 — Cooperative exclusion works when the path is stable (PASS)

- Two separate processes using the same canonical path: only the first acquires.
- Normal close and SIGKILL both release the kernel lock.
- The FD remains the lock authority; duplicate FD keeps the lock until all descriptors close.
- `O_NOFOLLOW` rejects a final-component symlink; hardlink and `..` alias share the same inode and do not bypass the lock.
- `EAGAIN` is returned immediately; no waiting/retry.

### S2 — Lock-file and parent-directory replacement can split the lock (HIGH residual; not prevented by flock)

- While the first process held the original lock inode, the same-UID harness parent replaced the lock path with a new file, then the same harness parent locked the new inode (`T4_LOCK_SPLIT_DEMONSTRATED=True`). The old holder was still alive when the new lock was acquired.
- The harness parent also replaced the **parent directory**; the canonical path then pointed to a new directory/lock and the same harness parent acquired it (`T4_PARENT_LOCK_SPLIT_DEMONSTRATED=True`). The old holder remained alive.
- These are same-UID/root or accidental-cleanup path-replacement risks. `flock` cannot prevent them, just as it cannot prevent a non-cooperative writer.
- Final specification must add:
  - `O_NOFOLLOW` at open;
  - `fstat` regular-file, owner, mode `0600`, and `st_nlink == 1` checks;
  - canonical parent/path and no lock-file rotation/deletion;
  - parent-directory FD plus `fstatat`/identity comparison before each B9 phase and before final writes;
  - any dev/ino/identity mismatch → **STOP/ABORTED**, not continue.
- The proposed `fstatat(parent_fd, basename)` check alone does not protect against replacement of the parent directory itself; a parent-path/inode identity check and a test for that case are required.
- Even with those checks, a same-UID/root process can replace the path; this remains a disclosed residual requiring Human decision. Do not claim absolute prevention. This new residual needs its own risk register entry (ID to be assigned) or an explicit, reviewed extension of R-19; it is not accepted here.

### S3 — Permissions

- Valid `0700` directory / `0600` file is the required configuration; actual `fstat` on the valid lock reported `mode=0o600`, `uid=501`, `nlink=1`.
- Invalid directory/file modes are rejected by the harness policy check. This test did not prove OS denial for other UIDs; no root/alternate-user test was performed.
- The harness did not test owner mismatch; it also did not enforce `st_nlink == 1` on an already-created hardlink (hardlink test observed `nlink=2`). Those must be implemented and tested in the final helper.
- Check mode/owner **after** opening via `fstat`; a pre-open stat alone is subject to a TOCTOU race and is not sufficient.

### S4 — Content is not authority; external writers are not constrained

- The same-UID parent wrote `UNLOCKED pid=999` into the held lock file, and a separate process wrote `EXTERNAL_LOCK_WRITE` to the lock file; both succeeded. The content change did not allow a second lock; `T6_SECOND_ACQUIRED_WITH_FAKE_CONTENT=False`, `EAGAIN`.
- A separate non-cooperative process wrote the target file successfully while the lock was held; `flock` is advisory.
- Root and non-cooperative writers cannot be constrained by this lock. Do not claim otherwise.

### S5 — FD lifecycle

- Normal close releases; SIGKILL releases at process exit; duplicate FD keeps the lock until closed.
- Crash release is not authorization to resume: journal/evidence and no-auto-retry still control recovery.

### S6 — Not tested

- No alternate-UID/root access-control test and no owner-mismatch fixture.
- No parent-directory symlink test; canonical parent resolution is a design requirement.
- No NFS/SMB; only local APFS was tested.
- No production B9 lock helper exists; this is harness-level evidence.
- No actual formal B9 path was used.
- The final spec's parent-path identity check and hardlink (`st_nlink == 1`) enforcement are recommendations, not yet implemented or tested.

## 6. R-19 and R-23

- **R-19 remains ACCEPTED (2026-12-14; risk not eliminated).** The lock is cooperative; non-cooperative external writers and hash/replace TOCTOU remain.
- **R-23 remains ACCEPTED BY HUMAN — 2026-12-14; CHATGPT INDEPENDENT CONTENT VERIFICATION PASS — 2026-12-14.** The lock does not mitigate temp-content modification; same-FD reread/final hash remain detection measures, not elimination.
- Passing this validation does not re-accept, expand, or retire R-19/R-23.

## 7. Recommended final lock specification (for Human review, not approved)

- **Path:** `$HOME/Library/Application Support/AIPM/locks/B9_FORMAL_LANDING.lock` (proposal; Human approval required).
- **Directory:** owner current user, mode `0700`, regular local directory, canonical path, no symlink parent.
- **File:** regular file, owner current user, mode `0600`, `st_nlink == 1` required; `nlink != 1` → ABORTED; no symlink; local APFS only.
- **Acquire:** `open` with `O_RDWR|O_CREAT|O_NOFOLLOW`, then `fstat` checks, then `flock(LOCK_EX|LOCK_NB)`. Fail → `ABORTED`; no wait, no retry.
- **Hold:** same FD for entire authorized B9 landing; do not release/reacquire per layer.
- **Identity revalidation:** hold the canonical parent-directory FD. Before each B9 phase and before final writes:
  - compare `fstat(parent_fd)` dev/ino with the parent path’s current canonical `stat`;
  - compare `fstatat(parent_fd, basename)` dev/ino with the locked FD;
  - mismatch or path redirection → STOP/ABORTED.
  - `fstatat(parent_fd, basename)` alone cannot detect replacement of the parent directory; the parent-path check is also required.
- **Content:** PID/process/change_id/time is diagnostic only.
- **Release:** normal close after completion/recorded STOP; no automatic stale-lock deletion; kernel release on crash, but recovery not automatic.
- **Limits:** advisory only; same-UID/root replacement or external writes are not prevented; R-19/R-23 remain.

## 8. Human decisions still required

1. Approve the exact canonical lock path.
2. Approve `flock` + `LOCK_NB` + no-wait/no-retry/no-stale-deletion policy.
3. Accept the residual path-replacement/same-UID/root risk, or require an OS-protected control directory/stronger mechanism.
4. Approve the FD lifetime and parent-directory identity revalidation requirements.
5. Authorize actual implementation/testing in a subsequent phase; this validation alone does not.

## 9. Review and publication record

- Independent read-only review was performed by DSH subagent `b9-lock-validation-redteam` against the draft and captured output; its scoped conclusion was **NO_BLOCKING_FINDINGS for the technical-evidence PASS**, while requiring that G1 closure, implementation approval, and final-spec validation not be claimed.
- A second read-only review covered the revised report and the new T4 parent-directory/external lock-file tests; it found no blocking technical-evidence finding, but required publication/specification corrections, which are reflected in this version. It did not certify the proposed final-spec mitigations as implemented.
- Self-review by the DSH lead checked the test output, matrix, environment, formal-path absence, and protection boundaries. No Human approval or independent Human review is claimed.
- This file is published at a fixed commit in `liguanglong11/aipm-artifacts`. The authoritative publication receipt (GitHub page/raw URL, commit, bytes, SHA-256, HTTP status/type/length, and byte-for-byte verification) is the final delivery record accompanying this report. The file cannot self-contain its own final SHA-256 because any insertion changes it.
- No Human has approved the lock path or authorized implementation; this report is input to Human review only.

## 10. Final judgment

**G1_TECHNICAL_VALIDATION_PASS**

Scope of PASS:

- cooperative single-writer behavior with a stable canonical path;
- same-host local APFS processes;
- harness-level validation of `flock`;
- known lock-file/parent-directory replacement and non-cooperative-writer limitations are disclosed and remain for Human decision;
- **G1 CLOSURE is NOT achieved**; the final lock spec's identity checks and implementation are not tested/approved.

This PASS is **not**:
- lock path approval;
- lock implementation authorization;
- G1 gate closure;
- validation of the proposed final spec's unexecuted mitigations;
- B9 READY;
- B9 Formal Landing AUTHORIZED;
- A1.1 authorized.

```text
G1_TECHNICAL_VALIDATION_PASS
LOCK PATH: PROPOSAL ONLY — NOT HUMAN APPROVED
LOCK IMPLEMENTATION: NOT AUTHORIZED
B9 FORMAL LANDING: NOT AUTHORIZED
A1.1: NOT AUTHORIZED
R-19: ACCEPTED（2026-12-14；风险未消除）
R-23: ACCEPTED BY HUMAN — 2026-12-14
M2.1 BASELINE: UNCHANGED
```
