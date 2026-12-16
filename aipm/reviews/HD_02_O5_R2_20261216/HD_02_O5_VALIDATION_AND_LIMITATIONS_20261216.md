# HD-02-O5 Focused Research — Validation and Limitations (R2)

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

## 1. Verdict

**READY FOR INDEPENDENT REVIEW** at documentation level only. This is a
focused research proposal; no new decision is accepted and no implementation
is authorized.

**R2 minimal clarification:** only O5-N5 generation semantics, the HD-03
Exclusive Reseal Window dependency and the WAL/sidecar recheck were added.
The previous package, accepted constraints, options and recommendation remain
as predecessor.

## 2. What was actually checked

- Source inputs: 8/8 listed file SHA-256 values matched (unchanged from the
  predecessor); see `HD_02_O5_20261216_EVIDENCE/hd02_o5_source_hashes.tsv`.
- Predecessor O5 manifest: 13/13 candidate/evidence file hashes matched the
  values recomputed from commit `82e72d7eb232ebfdc35bff7a3031f0f8035d675f`;
  see `hd02_o5_r2_predecessor_hashes.tsv`.
- Document set: 13 HD-02-O5 markdown files carry the research-candidate
  banner; all local documentation references resolve.
- Options: A, B, C, D are each defined in the report with distinct scope;
  A, B, D are identified as viable if implemented under their barriers; C is
  marked conditional because it requires a new meaning of the fingerprint.
- Rejected options table exists with explicit reasons.
- Crash matrix has separate sections for A, B, C (conditional), D and the
  required R2 cases: 13 HD-03-exclusive-window/generation cases with
  durable state, restart knowledge, startup permission, reseal permission and
  Human-intervention columns.
- R2 content checks passed for: the five N5 concepts; all nine N5 answers;
  generation-is-not-content; no reset/reuse; alternative definition; the five
  HD-03 Exclusive Reseal Window conditions; HD-03 not chosen as a lock design;
  blocking when capability unavailable; official checkpoint API citation;
  no assumption of last-close cleanup; checkpoint call not proof; accepted M2
  quarantine; the required crash rows; updated O5-N3/N5 rows; open register;
  and absence of the superseded Option B controlled-shutdown sentence.

Detailed assertion output:
`HD_02_O5_20261216_EVIDENCE/hd02_o5_r2_document_checks.txt`.
`hd02_o5_document_checks.txt` remains the predecessor (R1) checks record.

## 3. Existing non-operational suite

Command:
`.venv/bin/python -m pytest -q -p no:cacheprovider --tb=short`

Result: **273 passed, 22 failed, 79 subtests passed in 34.87s**; exit 1.
The 22 failed node IDs equal the accepted pre-existing expected-red contract
baseline (same IDs as predecessor); 0 non-contract failures. Log and failure
IDs are in `HD_02_O5_20261216_EVIDENCE/hd02_o5_r2_*`.

This checks only baseline non-operational behavior and has no bearing on
HD-02-O5 or SQLite.

## 4. Not executed / not validated

- No SQLite database was opened, read, written or copied. No SQLite operation,
  hash calculation on any real database, backup, restore, checkpoint,
  sidecar handling or migration was run.
- No BK-01..06, LL-01..08, E-10 or HD-02 acceptance-point test was executed.
- No code was written; no implementation exists.
- No empirical benchmark of hashing, startup/shutdown latency, disk storage,
  power-loss behavior, crash injection, or macOS F_FULLFSYNC was performed.
- Option safety and performance claims are engineering analysis based on
  official documentation, not measured facts.
- No independent ChatGPT review has occurred yet.
- No official ADR, WAL spec, Manifest or effective baseline was edited.

## 5. Key limitations

- Option A/B/D rely on a correct, durable state record and a strict
  quiescence boundary; the implementation medium/format is still HD-02-O1/O4.
- Option B cannot be used until Human accepts O5-N1..N5 **and** HD-03 supplies
  the Exclusive Reseal Window capability. It is not a current entitlement to
  advance a clean fingerprint. If HD-03 cannot guarantee the property,
  resealing is unavailable and startup remains blocked in active/unresolved
  state.
- O5-N5 generation semantics is a newly proposed definition, not acceptance;
  generation is not content proof.
- Option C cannot be used as an O5 answer without a new accepted definition
  of the proof; a generation/epoch number alone is not a content match.
- HD-03 (locks), HD-04 (report/schema), O1 (bootstrap storage/trust), O2
  (sidecar mechanics), O3 (platform durability), O4 (state implementation),
  O6 (retention parameters) remain OPEN.
- If no new O5 decision is accepted, the existing accepted M3 rule means a
  legitimate write followed by startup is blocked by a fingerprint mismatch.
  That is intentionally fail-closed, not a resolved O5.
