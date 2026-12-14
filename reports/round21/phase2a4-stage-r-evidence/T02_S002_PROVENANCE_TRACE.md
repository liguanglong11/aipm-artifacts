# T02-01 — S002 bad_provenance provenance trace (read-only)

**Task**: T02-01. **Baseline**: 3505ba5decc162772c4c05d6187683b39de81144; C4 candidate sha256 940d567394b91702dece35ec1b3834a6819afcea2ac4334a746b40d707181854 (71413 bytes). **Execution**: read-only source inspection; no source change.

## 1. Data inputs and call path (VERIFIED against source lines)

- `build_ir(t)` at C4 line 274 builds a flat `recs` list.
- Record origin: every append sets `'source_row':i` where `i` is the `enumerate(...,2)` row index for that source table (e.g. §51.1 line 281→287; §51.2 lines 293-309→304/309; §43 lines 336-374→343/354/365/373; §39 line 387; §50.1 line 397; §50.2 lines 406/409/412). 11 literal `'source_row':i` append sites exist (grep).
- The unified IR check at C4 line 440:
  `bad_prov=[r for r in recs if not isinstance(r['source_row'],int) or r['source_row']<2]`
- Returned at line 463 as `'bad_provenance': bad_prov` in the IR dict (also lines 462-465).
- Consumer: `check()` line 733 `if IR['bad_provenance']: diffs.append(('IR','来源行号缺失/非法: '+str(len(IR['bad_provenance']))))` — one aggregate legacy tuple, count only; no section/role/op/field/source token/rows.
- `check()` builds IR inside a try whose only handler is `except SystemExit as ex: ... return 2` (C4 lines 718-722, call line 719). A failed dict lookup raising **KeyError is not caught** by this handler; it propagates as an uncaught traceback (process exits non-zero via Python exception).

## 2. Boundary behaviour (VERIFIED static reading; no mutation was executed)

| source_row input | `isinstance(...,int)` | `<2` result | in `bad_provenance`? | behaviour |
|---|---|---|---|---|
| missing key | evaluation of r['source_row'] raises **KeyError** | N/A | N/A | build_ir aborts before the list is built; not surfaced as PF/structured finding (uncaught exception) |
| None | False | not reached | YES | not isinstance int → included |
| 0 | True | True | YES | included |
| 1 | True | True | YES | included (boundary) |
| 2 | True | False | no | valid lower boundary |
| non-integer (`"2"`, 2.0, list...) | False | not reached | YES | included |
| bool `True`/`False` | isinstance(True,int)==True | `True<2` → True; `False<2` → True | YES | both included |

- No other source_row validation exists in C4; `grep bad_provenance` shows only lines 440, 463, 733; no `mk_finding` consumes it → **no structured canonical finding currently**.
- Consequence: PLANNED structured gap; missing key exception path is NOT fail-closed.

## 3. Proposed structured finding mapping (PROPOSED; not implemented)

Per offending IR record emit one canonical finding:
- rule `IR/provenance`, category `INTEGRITY`, severity ERROR;
- operation, field, source_section, source_role from record;
- expected: `'int source_row >= 2'`; actual: `repr(rec['source_row'])` (or explicit MISSING sentinel when key absent);
- source_token from rec['source_token'] (or UNKNOWN if absent); inheritance_origin from rec.get('inheritance_origin'); condition_expression if present;
- row pointer from source_row/source section; explanation text includes original source row.
- Need guard missing key before list comprehension (e.g. sentinel/MISSING) so missing does not raise KeyError; the proposed design must be implemented and tested before S002 legacy deletion (T02-02/T02-03/T02-04/T02-05).

## 4. Evidence and task acceptance

- Evidence type: source-line trace (VERIFIED); boundary truth table (statically derived → VERIFIED for code semantics; no runtime injection).
- UNKNOWN: whether any existing test exercises missing-key path; whether actual edge rows occur in real baseline (baseline has no bad_provenance findings, exit 0).
- Acceptance for T02-01: exact lines/call path/boundary table produced → **COMPLETED_READONLY_PASS**.
- Not done: T02-02 implementation, T02-03 tests, T02-04 equivalence, T02-05 legacy removal. S002 remains blocked; legacy retainer.
