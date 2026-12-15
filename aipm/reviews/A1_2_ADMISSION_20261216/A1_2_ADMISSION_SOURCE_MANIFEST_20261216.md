# A1.2 Admission — Source Manifest and Hash Verification

Date: 2026-12-16 (Asia/Shanghai)

Method: SHA-256 was recomputed from the repository working tree at accepted
A1.1 review-record head
`a88c582f5b48f7e21623cc2923d13bc30811a4aa`. Every expected hash below
matched its source. No source file was modified by this review.

## 1. Authority and decision records

| Role | Path | Exact version | SHA-256 |
| --- | --- | --- | --- |
| Governing plan | `docs/A1_IMPLEMENTATION_PLAN_DRAFT.md` | v0.4.5 | `319de008f9a048e69e68273b52d24249f018a57d6ec95a80c8b048cc42190500` |
| Deferred-ADR Human decision | `docs/A1_G3_REMAINING_ADR_DEFERRED_HUMAN_DECISION_RECORD_20261215.md` | record dated 2026-12-15 | `e5c3c71685cd02fae47d27d405f8fa0300ee6e999b13544449265767d886c3f5` |
| ADR-059 | `docs/adr/ADR-M2-059.md` | v0.2.1 | `d521ca0c3dfb0f0763a2bc794aa84ac371d1cf7b268e3bfbe775518f0c816268` |
| ADR-065 | `docs/adr/ADR-M2-065.md` | v0.2.1 | `2d6de66e62d45c449ae71cb745290ad66b786210ee1ca891d95a2fb80a243b6e` |

## 2. Normative references used by the re-review

| Source | Version | SHA-256 |
| --- | --- | --- |
| `docs/WAL_BACKUP_SPEC.md` | 1.0.0 | `0dbf67a1a63d94b2f47ef769e33666316bd4060b6e7667e2191a1020137fc38d` |
| `docs/ISOLATION_AND_LOCK_SPEC.md` | 1.0.2 | `8fa2f36d1426ce2032a377a1ea124eb317eff61a772c0c59aa35bd548f9850da` |
| `docs/reviews/ADR_064_FINAL_REVISED_CANDIDATE.md` | D16 accepted policy | `22d680e95aade5145460718f8ac5db0ea60e2de7875c67e96017a1134706456f` |
| `docs/reviews/ADR_065_DOCTOR_LOCK_RECONCILIATION_PROPOSAL.md` | proposal, not accepted | `9e096b0f6cfb5ddc2773c6e9f18daca91e0040e5c1497ce1dd44ce64d41f089f` |
| `docs/reviews/A1_WP2_R1_H1_DECISION_SOURCE_TABLE.md` | source verification | `c46295c9a7fe22b50ffda82a6dc0fd7a066fea2987c8a2b38ec8f86041a3dfcd` |
| `docs/reviews/A1_WP2_R1_LL8_TWO_STAGE_EVIDENCE_MATRIX.md` | review proposal | `3a4a38fc825a317e201803454c83818a5c262b1ecee9b152f241c5f401833ad9` |
| `docs/reviews/A1_PRE_IMPLEMENTATION_READINESS_AUDIT.md` | readiness audit | `17725f7c75dce15ffa94a77b69cd1b32b6478e05b3d757281d58601e85b9c961` |

## 3. Accepted A1.1 evidence

| Object | Value |
| --- | --- |
| Accepted A1.1 code candidate | `60b8af773db9bb219df82494e69d45b68912a092` |
| Accepted A1.1 review-record head | `a88c582f5b48f7e21623cc2923d13bc30811a4aa` |
| A1.1 implementation report | `57df93b5fe92b36ea58273054b719d5594e71fafc58adae2e0e2dbeae5412c0a` |
| A1.1 requirement traceability | `34af761ba9e80107d17fc9e999afca83df589048f10a44bfa5fac14bc669341c` |
| A1.1 acceptance evidence index | `9c32cd49aab9f1d7628e534e628396081a1817b3d3f898b9d7112beabde5acff` |
| A1.1 review corrections | `0b5bd3dffee1fe2282d1dbc145a1c82e3c889c9c8112a0aa1cd3f5b51e8fb87c` |
| A1.1 lineage evidence | `8fa0de2854c0956fa0729e933b8b07c6de143e92ca419ebed854c09aea8c0ed1` |

Lineage check: `git merge-base --is-ancestor 60b8af7… a88c582…` exits 0;
the code candidate is contained in the accepted review-record head.

## 4. Record-location gap

No standalone file named as an A1.1 Human acceptance record was found in
the AIPM repository or the `aipm-artifacts` branches inspected on
2026-12-16. The authority for **A1.1 = Human ACCEPTED (2026-12-16)** in this
package is therefore the direct Human acceptance statement supplied for this
review. This is a record-location/traceability observation, not a new Gate
condition, and it does not change the accepted A1.1 status.

## 5. Existing pre-acceptance status text

Plan v0.4.5 retains static snapshot wording such as “A1.1 NOT AUTHORIZED”
and “ADR-059/065 CANDIDATE / NOT ACCEPTED”; those lines predate the later
A1.1 acceptance. The authoritative acceptance for this review is the
2026-12-16 Human statement, while ADR-059/065 remain explicitly DEFERRED
per the 2026-12-15 decision record. This package does not edit the plan or
any ADR to rewrite historical status text.
