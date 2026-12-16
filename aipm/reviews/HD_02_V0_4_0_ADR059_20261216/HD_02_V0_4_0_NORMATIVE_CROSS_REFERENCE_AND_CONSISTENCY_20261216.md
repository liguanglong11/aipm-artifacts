# HD-02 v0.4.0 — Normative Cross-Reference and Consistency Report

> **REVIEW CANDIDATE — NOT ACCEPTED — NOT LANDED — NOT EFFECTIVE**

Date: 2026-12-16 (Asia/Shanghai)

This report checks the integrated review candidates against the effective
specifications and accepted boundary decisions. It records exact
cross-references; it does not make either candidate effective.

## 1. Candidate relationship

| Artifact | Status | Relationship |
| --- | --- | --- |
| ADR-M2-059 v0.4.0 review candidate | **NOT ACCEPTED / NOT EFFECTIVE** | Complete successor to v0.3.1 candidate; integrates accepted HD-02-M1..M6 as M1.1–M6.4 |
| WAL_BACKUP_SPEC 1.1.0 review candidate | **NOT ACCEPTED / NOT EFFECTIVE** | Complete successor to official 1.0.0; companion implementing procedure |
| ADR-M2-059 v0.3.1 candidate | prior review candidate | Superseded as candidate by v0.4.0 after acceptance of M1–M6; not accepted, not effective |
| WAL_BACKUP_SPEC 1.0.0 | **official effective baseline** | Remains effective until successor is accepted and landed; its §2 is known insufficient for HD-02 |
| HD-02-M1..M6 accepted decisions (2026-12-16) | **Human accepted** | Binding decision input for this integration; not acceptance of the candidates |
| Manifest 1.2.7 | **effective** | Not changed; must not be represented as listing these candidates |

## 2. Consistency matrix

| Normative source / boundary | Relevant clause | Candidate reference | Finding |
| --- | --- | --- | --- |
| ADR-M2-059 v0.3.1 → v0.4.0 | §8 restore/pre-replacement; §13 boundary; §15 open questions | ADR v0.4.0 §8.1, §13, §15 | **Intentional supersession.** Accepted M1–M6 replace the old `mechanism OPEN` wording; old "direct os.replace" order is superseded by the §8.1/WAL 1.1.0 sequence. Old unresolved M1..M6 list is removed; only genuinely unresolved items remain. |
| WAL_BACKUP_SPEC 1.0.0 → 1.1.0 | §2 old restore six steps; §4 E-10; §5 unverified | WAL 1.1.0 §1–§5 | **Intentional supersession.** v1.1.0 §2 is complete replacement for v1.0.0 §2; §1 backup retained with new-copy/no-overwrite/durability alignment; §3 boundary retained; §4.1 E-10 retained and §4.2 HD-02 acceptance added; unverified status preserved. |
| ADR-M2-064 D16 / D13–D15 | app-layer lock before DB; permissions/sidecar security; no lock order in ADR-064 | ADR v0.4.0 §13; WAL 1.1.0 §2.4.3, §2.8, §2.10 | **Consistent.** No lock order is invented by this candidate; HD-03 remains OPEN and owns restore lock lifecycle. Permission/retention semantics consistent; no chmod/chown or weakened sidecar boundary invented. |
| ISOLATION 1.0.2 general protocol | §1/§2: legacy→db lock order and OP/ISO-6 boundary | ADR v0.4.0 §13; WAL 1.1.0 §2.10.2–2.10.4 | **Consistent / not modified.** No new lock type, no change to OP-5B/ISO-6 or success-path lock release. Restore-specific sequence remains HD-03 OPEN. |
| Accepted 2026-12-16 doctor-lock errata (1.0.3 review candidate) | §2 doctor boundary: `--env` no lock; any actual DB read must take applicable app-level lock; otherwise no DB access and non-authoritative output | ADR v0.4.0 §13; WAL 1.1.0 §2.10.3 | **Consistent with accepted direction.** It follows accepted ADR-064 D16/ADR-065 revision: doctor output cannot be Gate/backup/migration/restore evidence. Official ISOLATION 1.0.2 line 43's blanket `doctor 不取锁` is the old conflicting statement; 1.0.3 candidate is the accepted-text carrier but remains review candidate **not landed**. This is an explicit external OPEN item, not claimed as effective. |
| ADR-M2-065 / ISOLATION handoff | dual-lock, handoff non-atomic; no zero-window claim | ADR v0.4.0 §13; WAL 1.1.0 §2.10.2–2.10.4 | **No conflict.** Candidate neither claims atomic handoff nor adds lock behavior. |
| A1 Plan 0.4.5 §6.2 / §7.1 | OP-5B ISO-6 / A1.3-PROD-BACKUP pre-migration; OP-5C; S2–S4/S5 §3.5 | ADR v0.4.0 §8.2, §13; WAL 1.1.0 §1.7, §2.10.4, §3 | **Consistent.** Migration backup is not a substitute for the new pre-restore original preservation copy; stage order and A1.2 gate unchanged. No new authorization. |
| A1 Plan §7.2 E-10 | E10-01..10 existing baseline list | WAL 1.1.0 §4.1 | **Retained unchanged**; new HD-02 acceptance points (§4.2) are candidate additions and have no claimed official IDs. A future A1 Plan update should cite them after acceptance; Plan not edited here. |
| A1 Plan §3.5 failure actions ("snapshot restore") | allowed actions after failure | ADR v0.4.0 M4.1–M4.6; WAL 1.1.0 §2.7 | **No conflict, but conditioned.** "Allowed" does not mean automatic; M4 requires separate explicit Human authority and a new safety copy; no automatic rollback. This add-on must be reflected in a future Plan candidate. |
| A1.2 admission boundary | ADR 059/065 acceptance and H-1..H-7 prerequisite | ADR v0.4.0 §17; WAL 1.1.0 §5; open register | **Still blocked.** These candidates are not accepted; A1.2 remains NOT READY / NOT AUTHORIZED. No stage jump by this package. |
| Manifest 1.2.7 | effective hashes/references | no Manifest edit | **Expected not updated** because candidates are unaccepted; official source files unchanged. A future accepted landing must update Manifest through its governance path. |
| HD-02-Human acceptance record | accepted M1–M6 | ADR §8.1; WAL §2.1–2.10 | **37/37 accepted bullets mapped** — see traceability matrix. No omission/weakening found. |

## 3. Normative consistency details

### 3.1 Intended supersessions (not conflicts)

- **Old v0.3.1 §8 restore wording**: it says (among other things) to stop
  connections, handle `-wal/-shm`, then `os.replace` and validate. v0.4.0
  §8.1 replaces that as ordering authority with the accepted M2 ordering:
  preservation copy durable → checkpoint → WAL/SHM quarantine → replace →
  validate. v0.4.0 §8.2 explicitly says old v1.0.0 §2 order is superseded by
  the candidate.
- **Old v0.3.1 §15 `HD-02-M1..M6 OPEN`**: removed because those decisions
  were accepted; §15 now lists HD-03, HD-04, HD-02-O1..O6. This is not
  reopening them.
- **Old WAL §2 line 25 "checkpoint/delete"**: cannot be read as permission to
  blindly delete. New WAL §2.5 requires actual sidecar verification and
  quarantine. Old §2 line 26 direct replace is replaced. Old §2 line 29
  cleanup is constrained by M5. §3 boundary retained, not superseded.
- **ADR-059 old "`os.replace(snapshot, db)` alone is not sufficient"**:
  retained as principle; now stated as the positive M1–M6 obligations.

### 3.2 Must remain open — no conflict is concealed

- **HD-03** is not decided by this integration. All candidate references
  saying "lock decision must be obtained" leave that dependency OPEN; the
  candidate does not claim a complete locked execution protocol.
- **HD-04** is not decided; the states/fingerprint concepts are semantic,
  not a reporting field schema.
- **HD-02-O1** bootstrap storage/trust, **O2** exact sidecar quarantine
  mechanics, **O3** platform durability capability, **O4** implementation
  state details, **O5** post-normal-write clean baseline advancement, and
  **O6** retention parameters remain OPEN (see open register).
- The effective ISOLATION 1.0.2 contains the pre-errata doctor statement;
  the accepted doctor-lock correction is carried only in the 1.0.3 review
  candidate. The mismatch is known and left to the proper landing path.
- Effective A1 Plan and Manifest have not been updated to name new candidate
  states/test points; no claim is made that they list them. This is a
  landing dependency, not authority to edit them here.
- E-10 and HD-02 acceptance points are **unexecuted**. No claim of backup/
  restore verification is made by this report.

### 3.3 External technical-source grounding

The normative clauses do not introduce new claims beyond the already
published HD-02 technical research (SQLite Backup API snapshot semantics,
WAL persistent-state/last-close caveats, `wal_checkpoint` result behavior,
`os.replace` atomicity, file/directory sync and macOS F_FULLFSYNC caveats).
The R2 correction supplies the direct-vs-engineering classification:
`HD_02_RESEARCH_SOURCE_REFERENCES_20261216.md` and
`HD_02_R2_CORRECTION_SUMMARY_20261216.md` remain the source record. The
normative integration itself is a documentation decision integration, not
new empirical evidence.

## 4. Verdict

**Documentation consistency: PASS, with explicit OPEN dependencies.**
No hard conflict was found between the integrated candidates and the
effective general lock/stage/security boundaries; conflicts in older text
are identified as intentional candidate-supersession. The unresolved items
are not hidden: HD-03, HD-04, bootstrap/trust, sidecar mechanics, platform
durability and implementation-state questions remain OPEN. The package is
**READY FOR INDEPENDENT REVIEW**, not accepted or implementation-ready.
