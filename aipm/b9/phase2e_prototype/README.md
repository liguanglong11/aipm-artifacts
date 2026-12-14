# B9 Phase 2E — B+ Split Store isolated test prototype

**EXPERIMENTAL / DISPOSABLE / NOT FOR PRODUCTION**

This is a test-only macOS VM prototype. It is not a production design and does not approve paths, services, risk, formal landing, or A1.1.

## Host/VM layout

- VM: `.b9_phase2e_work/vm` (macOS 27.2.1, installer 27.2.1 26B131; created with Apple Virtualization.framework).
- Guest admin: `b9admin` UID 501; test broker: `b9broker` UID 502; test client/attacker UID: `b9client` UID 503.
- Guest broker Mach service: `com.aipm.b9.testbroker`; LaunchDaemon label `system/com.aipm.b9.testbroker`.
- Guest store: `/Library/Application Support/AIPM-B9Test/store` (owner `b9broker:staff`, mode 700); ancestors root-owned 755. Target: `store/current/B9_TEST_TARGET.txt`.
- SSH host key: `.b9_phase2e_work/guest_key`, host `b9admin@192.168.64.2`.
- Signed test roles: `b9client` (com.aipm.b9.client), `b9authorizer` (com.aipm.b9.authorizer), `b9brokerd` (com.aipm.b9.broker). The NSXPC requirement pins both permitted caller cdhashes.

## Source

- `source/B9XPC.swift` — NSXPC protocol.
- `source/b9brokerd.swift` — test write broker; role UID checks, code-signature requirement, grants/one-shot, staged same-FD hashes, backup, journal, evidence, audit, recovery blocking, test faults.
- `source/b9xpcctl.swift` — generic test client (reads JSON from a file or stdin `-`).
- `source/b9auditverify.swift` — host-side hash-chain verifier.
- `tests/b9quiesce.sh` — guest-only root/admin Broker-UID quiescence gate (bootout, kill broker UID processes, lsof store check, bootstrap).
- `phase2e_harness.py` — host Python harness to talk to guest via SSH, validate XPC replies, reset the test store.
- `run_group_*.py` — test scripts producing `tests/group_*_results.json`.

## Build and sign (on host; test only)

```
swiftc -module-cache-path /tmp/vzmodcache -framework Foundation -framework Security -framework CryptoKit \
  -o b9brokerd b9brokerd.swift B9XPC.swift   # compile with broker source copied to main.swift
swiftc ... -framework Foundation -o b9xpcctl b9xpcctl.swift B9XPC.swift # copy to main.swift
codesign --force --sign - --identifier com.aipm.b9.broker b9brokerd
# b9client/b9authorizer are copies of b9xpcctl re-signed with their identifiers
codesign --force --sign - --identifier com.aipm.b9.client /path/b9client
codesign --force --sign - --identifier com.aipm.b9.authorizer /path/b9authorizer
```

Compiler requires a file literally named `main.swift` for top-level code; the delivered source names remain semantic names.

## Broker role and authorization

- `b9authorizer` (UID 501) can `authorize` and `revoke`; `b9client` (UID 503) can `execute`; no UID can do the other role's actions.
- Authorize request includes Change ID, request ID, caller, target path, operation, expected pre/post hashes, expiration, nonce, idempotency key, authorization state, audit reference, content hash.
- `execute` consumes a grant durably before any target write; grant token is compared to a stored SHA-256 hash. Replays return a stored idempotent result only; no rewrite. After broker restart, old unexecuted grants become `STALE_EPOCH`; a post-crash retry fails.
- Human authorization is simulated in this experiment by a distinct admin principal (`b9admin`). This is **not** a production proof of Human intent/presence.
- Only the VM test store is touched; AIPM workspace is not mounted in the VM.

## Test-only limitations

- Uses ad-hoc code signatures, not Developer ID/notarized production signatures. cdhash pinning is the designated-requirement mechanism in this experiment.
- No production XPC audit-token access; `peer_asid`/`peer_pid`/`peer_uid` recorded; full audit_token_t is UNVERIFIED.
- `fsync` is called but power-loss durability is not tested. Crash simulation is abrupt process exit (137) via a test fault, not a kernel power cut.
- No audit rotation implementation. Single append file is hash-chained and verified; root/admin can rewrite chain.
- The quiescence gate is root/admin procedural, not enforced by the broker itself.
- Root/admin can bypass all protections; explicitly outside B+ guarantee.
