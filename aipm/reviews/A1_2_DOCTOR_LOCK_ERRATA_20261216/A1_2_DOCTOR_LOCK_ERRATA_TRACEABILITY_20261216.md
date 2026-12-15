# Doctor-Lock Errata Candidate — Clause-by-Clause Traceability

Date: 2026-12-16 (Asia/Shanghai)

Candidate: `ISO-1.0.2-DOCTOR-LOCK-ERRATA-01` (review candidate only; not
accepted). Base: ISOLATION_AND_LOCK_SPEC 1.0.2, SHA-256
`8fa2f36d1426ce2032a377a1ea124eb317eff61a772c0c59aa35bd548f9850da`.

## 1. Authority anchors

| Source | Exact locally verified object | Anchor |
| --- | --- | --- |
| ADR-M2-064 D16 | `docs/reviews/ADR_064_FINAL_REVISED_CANDIDATE.md`, SHA-256 `22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f` | §D16 lines 242–257; Human-approved bullets lines 252–257 |
| ADR-M2-065 v0.2.1 | `docs/adr/ADR-M2-065.md`, SHA-256 `2d6de66e62d45c449ae71cb745290ad66b786210ee1ca891d95a2fb80a243b6e` | §8 line 32 (old blanket doctor statement) |
| ADR-M2-065 v0.3.0 review candidate | `docs/reviews/ADR_065_REVISION_CANDIDATE_20261216.md`, SHA-256 `59a6128e19b19d45592309c01edfaebd5f189e786830e5e115f8381ef75afde3` | C-1 lines 24–46 |
| ISOLATION 1.0.2 clause to replace | `docs/ISOLATION_AND_LOCK_SPEC.md`, SHA-256 `8fa2f36d…850da` | §2 line 43 |

Source-version note: the formal `docs/adr/ADR-M2-064.md` file still carries
the earlier `0.1.0` Candidate text (SHA-256
`71c6199e394f8ccc3bcfcc0c11a13aad6da4aab41c414ca9ce2bb5766ef537b3`) and
does not contain D16. The D16 text used here is the Human-approved final
revised candidate above; it is the text the A1.1 accepted baseline cites as
the ADR-064 boundary. Neither file is modified by this review.

## 2. Candidate-to-authority map

| Ref | Candidate wording (after) | ADR-064 D16 requirement | ADR-065 v0.3.0 C-1 alignment | Result |
| --- | --- | --- | --- | --- |
| E-01 | `doctor --env` is a pure environment/config check that does not access the database and acquires no database lock. | D16 line 254: “不访问 DB 的纯环境 doctor 不取 DB 锁。” | C-1 lines 33: exact `doctor --env` bullet. | **Aligned** — no new exemption for DB access. |
| E-02 | `doctor --db`, defined as any check that actually reads the database, must acquire the applicable AIPM database application-layer lock before opening a SQLite connection; read-only inspection is not exempt. | D16 lines 246 and 255: application-layer lock precedes the SQLite connection; “必须取 DB 应用层锁；只读不豁免。” | C-1 lines 34–35: same language (`doctor --db`). | **Aligned** — read-only does not bypass. |
| E-03 | Without that lock, doctor must not access the database; its output may not be used as Gate, backup, Migration, or recovery evidence and must be labeled non-authoritative. | D16 lines 246–248: database access must follow application-layer lock rules; no bypass. | C-1 lines 36–37: exact non-authoritative/no-access clause. | **Aligned** — fail-closed output boundary. |
| E-04 | Backup, Migration, recovery, and ordinary DB operations remain under the ADR and formal lock rules; ADR-064 supplies `lock_path` only, not the lock order. | D16 lines 249–250 and 256–257: ADR-064 does not define order; ADR-065 does; others follow ADR-065/formal rules. | C-1 lines 40–41: same two restatement sentences. | **Aligned** — no change to existing operation rules. |
| E-05 | No change to the legacy→db order, ISO-1..ISO-8, OP-0..OP-7, H-1..H-7, F1..F9, handle gate, handoff, or other lock requirements. | D16 lines 244–250 expressly leave lock order to ADR-065 and do not change the dual-lock boundary. | C-1 lines 43–46 and “What this candidate does not change” lines 84–91: no other policy change. | **Aligned & bounded** — no new lock architecture or Gate. |

## 3. Diff-scope proof

- `docs/reviews/A1_2_DOCTOR_LOCK_ERRATA_BEFORE_AFTER_20261216.diff` is a
  unified diff produced from a temporary transformed copy of ISOLATION
  1.0.2; it removes exactly one line (`- \`doctor\` 不取锁。`) and adds the
  E-01..E-04 wording at that same location.
- No other source line is removed or changed. The adjacent old-CLI bullet
  (original line 44) and every other section remain byte-identical.
- The unchanged accepted ISOLATION 1.0.2 file remains SHA-256 `8fa2f36d…`.

## 4. Compatibility cross-check

- ADR-065 v0.3.0 candidate's C-1 doctor-classification block is reproduced
  verbatim, including its two restatement sentences (E-04). The separate
  old-CLI sentence already exists in ISOLATION and is not duplicated.
- ADR-064 D16 remains the authority; this errata adds no rule beyond it.
- ADR-065 v0.3.0's other candidate changes (C-2 H1/H-1 wording, C-4 source
  version sync) are not normative ISOLATION clauses and are outside this
  errata's scope.
- No accepted ADR, plan, frozen-design text, or gate requirement is changed.
