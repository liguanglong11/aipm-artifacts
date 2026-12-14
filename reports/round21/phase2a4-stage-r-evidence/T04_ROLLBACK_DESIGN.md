# T04-10 — Batch rollback design (design only; no experiment executed)

**Task T04-10**; baseline 3505ba5…. All rollback activity is future Stage I; no checkpoint was created or restored in this round.

- Checkpoints: before each sub-batch A1(S003–S006), A1b(S001), A2(S002), B(10), C1(33), C2(S007–S012), D(15) take a copy of C4 artifact source and save sha256 + test logs under `/tmp/r21_phase4/batch_<step>/`. (Names placeholder; actual path chosen at execution.)
- Stop/failure: any test diff, missing/duplicate finding, exit code mismatch, provenance mismatch, or gate failure → stop batch immediately; do not delete legacy; restore exact C4 checkpoint and gate matrix snapshot.
- Restore scope: only files modified in the current sub-batch; never revert earlier accepted batches; revert to last accepted checkpoint, re-run affected tests; no partial legacy deletion allowed.
- Evidence retention: failed diff log, test command/output, expected vs observed, gate JSON, incident note; do not delete evidence; record commit before/after.
- Human gate: H-01+H-02 are required before any Stage I; H-03 per-batch approval before legacy deletion. No bypass via local tests.
- Acceptance of rollback design: procedure covers checkpoint, stop conditions, restore scope, evidence retention; no runtime experiment was executed (per mandate).
