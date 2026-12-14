# UPDATED_EVIDENCE_REFERENCE_SPEC — Round 21 Phase 2A.2F

## Resolver (R13)
Inputs: full 40-hex commit + repository-relative path. Use Git object database only:
1. `git rev-parse --verify <40hex>^{commit}` must succeed and return exactly that commit.
2. Reject path if absolute, empty, contains backslash/colon, or has empty/./.. components.
3. `git cat-file -t <commit>:<path>` must be `blob` (reject missing, tree/directory).
4. Read bytes with `git cat-file -p <commit>:<path>`; never read the worktree copy.
5. SHA-256 is computed over those resolved blob bytes.

A resolver fixture dictionary is no longer used. The local Git clone is `/tmp/aipm-evidence-repo`; the two historical ADR commits tested are 3642d684979c64347f79a57fde78fba1c9a47212 and ba0dea350281ecf945fbadda609cd0441ab1cba6.

## Evidence record for PASSED (R10 + R14 + R15)
Required artifact fields: evidence_ref, evidence_commit, evidence_path, evidence_sha256, evidence_subject_source_id, evidence_validation_id, evidence_result.
The verifier must additionally resolve (commit,path) bytes, recompute SHA-256, check subject/validation binding, parse the semantic protocol, and compare internal validation_result/records. External evidence_result alone cannot establish PASSED.

## Failure behavior
Any missing/invalid commit, path, blob type, SHA mismatch, binding mismatch, missing semantic field, wrong internal validation_result or any FAILED record ⇒ NOT_READY/BLOCKED (never PASSED).
