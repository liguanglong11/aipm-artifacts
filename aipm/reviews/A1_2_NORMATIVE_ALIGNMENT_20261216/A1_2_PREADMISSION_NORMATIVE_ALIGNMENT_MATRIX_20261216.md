# A1.2 Pre-Admission — Cross-Document Consistency Matrix

> **REVIEW CANDIDATE — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

Scope: clause-level alignment of **ADR-064 D16**, **ADR-M2-065 v0.3.0**,
**ISOLATION 1.0.3 candidate**, **STARTUP_GATE_SPEC 1.0.1 candidate**, and the
**A1 Plan v0.4.5 alignment candidate**. This matrix is review evidence only;
it does not make any candidate effective.

## 1. Shared doctor-lock boundary (explicit distinction)

| Requirement | Shared candidate wording |
| --- | --- |
| `doctor --env` | Pure environment/config check; **does not access DB** and **does not get a DB lock**. |
| `doctor --db` | **Actual DB access**; must acquire the required AIPM **database application-layer lock before opening SQLite**. |
| Read-only DB access | **Lock is still required; read-only is not an exemption.** |
| Lockless doctor | Must **not access DB**; its output is non-authoritative and must not be used as Gate, backup, Migration, or recovery evidence. |

## 2. Clause-level source matrix

| Clause / question | ADR-064 D16 (policy source) | ADR-M2-065 v0.3.0 review candidate | ISOLATION 1.0.3-review-candidate | STARTUP_GATE_SPEC 1.0.1-review-candidate | A1 Plan v0.4.5 alignment candidate |
| --- | --- | --- | --- | --- | --- |
| App-layer lock vs SQLite-lock authority | D16 lines 244–250: neither substitutes for the other; **application-layer lock precedes SQLite connection**; no bypass; ADR-064 supplies identity only, not order. | C-1 lines 32–46: doctor clauses state same boundary; no new lock definition. | §2 lines 41–45 preserve two-lock table and fixed legacy→db order; candidate lines 46–53 add doctor boundary plus D16 restatement. | §1 line 28 retains instance lock then lifespan order; candidate §5 lines 70–72 only qualifies doctor reads; G0–G9 unchanged. | P-01 changes only §4.3 line 320; §6.1 line 462 reference becomes 1.0.3. No lock-order or Gate edit. |
| `doctor --env`: no DB read/no DB lock | D16 line 254. | C-1 line 33. | candidate line 47. | candidate line 70. | candidate §1 P-01 includes same mode. |
| `doctor --db`: actual DB read → app-layer DB lock before SQLite | D16 lines 246, 255. | C-1 lines 34–35. | candidate line 49 (contract continues from line 48). | candidate line 71. | candidate P-01. |
| Read-only is not exempt | D16 line 255. | C-1 line 35. | candidate line 49. | candidate line 71. | candidate P-01. |
| No lock → no DB access; output non-authoritative | D16 lines 246–248. | C-1 lines 36–37. | candidate lines 50–51. | candidate line 71. | candidate P-01. |
| Other operations remain under ADR/formal lock rules; ADR-064 does not define order | D16 lines 249–250, 256–257. | C-1 lines 40–41. | candidate lines 52–53 and unchanged §2–§9. | G0–G9, §1–§6 rules otherwise unchanged (candidate diff). | candidate explicitly preserves all stage/scope/Gate/dependency text. |
| Path/lock identity and ownership | D16 lines 244–250 plus D01–D20; path/lock from same ResolvedDatabase. | v0.3 candidate adds no path/lock redesign. | §7 Resolver (unchanged). | no path rule change. | no path rule change. |
| A1.2 admission / Gate status | Not a Gate-status source. | Design acceptance only, no authorization. | §1/§9 current status text unchanged; no Gate declared PASS. | G0–G9 design unchanged; no Gate test executed. | A1.2 admission row unchanged except cross-reference; no Gate/authorization change. |

Source anchors used above:

- ADR-064 D16: `docs/reviews/ADR_064_FINAL_REVISED_CANDIDATE.md` lines 242–257;
  SHA-256 `22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f`.
- ADR-065 v0.3.0: `docs/reviews/ADR_065_REVISION_CANDIDATE_20261216.md`
  C-1 lines 24–46; SHA-256
  `59a6128e19b19d45592309c01edfaebd5f189e786830e5e115f8381ef75afde3`.
- ISOLATION 1.0.3 candidate: SHA-256
  `93e48e16fd8af45bac5eef78fa7db200e946fb021cf12b992cb5bc640f565022`.
- STARTUP_GATE_SPEC 1.0.1 candidate: SHA-256
  `fa78cacd6782ffa2157479ccacee037d6a6c3b650238a4176ead4f7f16cef662`.
- A1 Plan alignment candidate: SHA-256
  `6256cb5bf066dbb55dbdb1be160fa41c03a34104f1c54a3274bc6912d2a91ad0`.

## 3. Exact required lock set and acquisition order — established vs OPEN

**Established by accepted sources / carried unchanged into candidates:**

1. The required lock is an **AIPM application-layer database lock**, not a
   substitute SQLite file lock. It must be acquired **before the SQLite
   connection is opened** for any doctor check that actually reads DB. A
   read-only connection does not waive the requirement (D16 lines 246–255;
   v0.3.0 C-1; errata wording).
2. With no lock, doctor must not access the database; its output is
   non-authoritative and may not be Gate/backup/Migration/recovery evidence.
3. The general two-lock protocol still names `legacy_lock = home/aipm.lock`
   and `db_lock = <db>.lock`, and says the fixed order is **legacy → db**,
   with release of the first if the second acquisition fails (ISOLATION
   candidate §2 lines 41–45, unchanged from 1.0.2).
4. The lock path must come from the same `ResolvedDatabase` (`lock_path`);
   ADR-064 only supplies identity, not ordering or timing (D16).

**OPEN — not established, must not be guessed:**

- The accepted clauses say “the required application-layer DB lock” /
  `doctor --db` must get “applicable” application-layer DB lock. They do **not**
  explicitly resolve whether a DB-reading doctor's required set is **only**
  `db_lock`, or **both** legacy and db locks. The `db_lock` user list in
  ISOLATION §2 does not currently name `doctor`.
- If both locks are required, the existing fixed order legacy→db and
  second-failure release rule continue; this matrix does not extend the
  doctor-specific set by inference.
- The acquisition wait/timeout and failure semantics beyond “must obtain
  before SQLite; read-only not exempt” are not specified here and remain
  OPEN for the implementation decision.
- Whether specific planned CLI spellings such as `doctor --read-only` map to
  `doctor --db` is a candidate-interface note; no executable doctor command
  exists in A1.1 and no CLI contract is being landed by these documents.

## 4. Overall consistency result

- D16 is the policy authority; ADR-065 v0.3.0 doctor classification aligns
  with it; ISOLATION 1.0.3 candidate and STARTUP_GATE 1.0.1 candidate both
  reproduce its boundary; Plan candidate aligns its single doctor sentence
  and current ISOLATION reference only.
- The old ISOLATION 1.0.2 §2 `doctor 不取锁` clause, old STARTUP_GATE 1.0.0
  §5 doctor clause and old Plan 0.4.5 §4.3 sentence remain in their frozen
  baselines until an authorized landing; all are explicitly altered only in
  the review candidates above.
- The alignment is at **design/candidate level only**. It does not establish
  the doctor lock set/order details marked OPEN, and does not close any A1.2
  Gate, ADR-059, handle, backup, or authorization blocker.
