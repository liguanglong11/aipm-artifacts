# HD-02 Technical Decision R2 — Focused Correction Packet

Date: 2026-12-16 (Asia/Shanghai)

**RESEARCH CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**
**A1.2: NOT READY / NOT AUTHORIZED**

This R2 packet corrects the two independent-review findings on the predecessor:
1. Candidate A original WAL/SHM lifecycle: anchor → complete original
   wal_checkpoint → close → verify actual sidecars → quarantine/retire old
   sidecars → only then install; composite main+sidecar fingerprint.
2. Startup state-record ambiguity: positive bootstrap clean record; absence
   after capability initialization is UNRESOLVED and blocks. Normal startup
   is impossible where a prior restore may have occurred but state cannot be
   established.

Predecessor: local commit 357a180935c8b033e39dda7162a4541026961db0,
artifact branch review-aipm-hd02-technical-decision-20261216 at head
09789128499447bf3e50e6a225c9f2f3484e1e0a.

R2 local commit: 0597a2558980c51394d8f75c798dccf87ff84e39.
R2 artifact branch: review-aipm-hd02-technical-decision-r2-20261216.
Start here: HD_02_R2_CORRECTION_SUMMARY_20261216.md and
HD_02_R2_CORRECTIONS.diff. Full corrected docs and evidence are included.

HD-02-M1..M6 remain Human decisions. HD-03 and HD-04 remain OPEN.
No official ADR/spec/Manifest was edited; no SQLite or operational tests ran.
