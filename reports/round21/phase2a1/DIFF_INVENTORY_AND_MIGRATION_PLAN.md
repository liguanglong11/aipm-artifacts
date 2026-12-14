# Round 21 / Phase 2A.1 — Legacy Diff Inventory & Migration Architecture

**Status**: INVENTORY_PASS (plan only; no source modified)
**Date**: 2026-12-14 16:55:12
**Formal baseline**: FINAL-TECH-REVIEW-20 (unchanged, unpublished Round 21)
**Working candidate**: `/tmp/verify_r21_c4.py`
**Report file**: `/tmp/r21_phase2a1/DIFF_INVENTORY_AND_MIGRATION_PLAN.md`
**Sites machine-readable**: `/tmp/r21_phase2a1/sites.json`

## 1. 基线核验（实测）

| File | Bytes | SHA-256 |
|---|---|---|
| /tmp/r21_checkpoint/verify_r21_c3.py (C3 PASS) | 68875 | 0d540860cd95136f5eb7465e20ce0f643c35380690ae2da85ba2087ecc47a023 |
| /tmp/verify_r21_c4.py (C4 candidate) | 71413 | 940d567394b91702dece35ec1b3834a6819afcea2ac4334a746b40d707181854 |
| /tmp/r21_phase2a/verify_r21_c4.py (Phase 2A copy) | 71413 | identical (same hash) |

Hash check passed; nothing overwritten or rebuilt. Inventory is a read-only scan of the C4 candidate.

## 2. 盘点结果（源码扫描）

- `diffs` 初始化：1 处（check 内）。
- tuple 差异写入点：**70 处**，全部位于 `check()`。
- `make_findings(` 引用 2 处（def + check 调用）；`mk_finding(` 7 处。
- 规则前缀计数：global/ 12, §43/ 11, §51.2/ 6, state/ 6, §50.1 5, §43 4, §39/ 4, §50.2/ 4, §51.2 3, enum/§51.1 3, ops 3, IR/ 1, IR 1, IR/dup 1, IR/conflict 1, IR/condconf 1, IR/inherit 1, §39 1, §50.2 1, authority 1；`dup_report` 未匹配到 rule 前缀（以 `diffs+=` 写入，需逐点迁移）。
- 未发现 check() 之外的正式差异产生点；`mk_finding` 结构化结果当前仅 7 条 IR 检查（conflict/dup/ir_dups/ir_conf/ir_condconf/ir_inherit/duplicates）。

## 3. 差异产生点清单（70 项，逐行）

| Site | line | func | rule prefix | code (truncated) | batch |
|---|---|---|---|---|---|
| S001 | 732 | check | `IR/` | `for op,f,st,row in IR['duplicates']: diffs.append(('IR/'+op,f+' 同状态重复证据: '+st+' @row'+str(row)))` | A-IR-dup-remove |
| S002 | 733 | check | `IR` | `if IR['bad_provenance']: diffs.append(('IR','来源行号缺失/非法: '+str(len(IR['bad_provenance']))))` | A-IR-dup-remove |
| S003 | 734 | check | `IR/dup` | `for sec,op,f,st,r1,r2 in IR['ir_dups']: diffs.append(('IR/dup',f'{sec}/{op}/{f} 重复{st} 行{r1}与{r2}'))` | A-IR-dup-remove |
| S004 | 735 | check | `IR/conflict` | `for sec,op,f,s1,s2 in IR['ir_conf']: diffs.append(('IR/conflict',f'{sec}/{op}/{f} 状态冲突 {s1} vs {s2}'))` | A-IR-dup-remove |
| S005 | 737 | check | `IR/condconf` | `diffs.append(('IR/condconf',f'{op}/{f} 同字段多条件表达式冲突: {exprs} (src {sec}/{role})'))` | A-IR-dup-remove |
| S006 | 739 | check | `IR/inherit` | `diffs.append(('IR/inherit',f'{op}/{f} 继承状态 {st} 与权威 {expst} 不一致 (row {row}, origin {origin})'))` | A-IR-dup-remove |
| S007 | 742 | check | `§51.2` | `diffs+=dup_report(toks_ordered(e['intent']),'§51.2',op+'/intent')` | C-section-compare |
| S008 | 743 | check | `§51.2` | `diffs+=dup_report(toks_ordered(e['onlysig']),'§51.2',op+'/onlysig')` | C-section-compare |
| S009 | 745 | check | `§43` | `diffs+=dup_report(toks_ordered(' '.join(v['intent'])),'§43',op+'/intent')` | C-section-compare |
| S010 | 746 | check | `§43` | `diffs+=dup_report(toks_ordered(' '.join(v['onlysig'])),'§43',op+'/onlysig')` | C-section-compare |
| S011 | 747 | check | `§43` | `diffs+=dup_report(toks_ordered(' '.join(v['forbidden'])),'§43',op+'/forbidden')` | C-section-compare |
| S012 | 749 | check | `§51.2` | `diffs+=dup_report(toks_ordered(e['forbidden']),'§51.2',op+'/forbidden')` | C-section-compare |
| S013 | 752 | check | `§51.2/` | `if f in seen: diffs.append(('§51.2/'+op,'条件字段重复: '+f+' tokens '+seen[f]+' / '+tok))` | C-section-compare |
| S014 | 759 | check | `enum/§51.1` | `if fmt_enum(g['sign']) not in SIGN_VALS: diffs.append(('enum/§51.1',f+' 非法进签名值: '+repr(g['sign'])))` | D-enum-global |
| S015 | 760 | check | `enum/§51.1` | `if fmt_enum(g['intent']) not in INTENT_VALS: diffs.append(('enum/§51.1',f+' 非法进intent值: '+repr(g['intent'])))` | D-enum-global |
| S016 | 761 | check | `enum/§51.1` | `if fmt_enum(g['cat']) not in CAT_VALS: diffs.append(('enum/§51.1',f+' 非法类别: '+repr(g['cat'])))` | D-enum-global |
| S017 | 764 | check | `§50.1` | `if n not in g51_1: diffs.append(('§50.1','多字段: '+n))` | C-section-compare |
| S018 | 766 | check | `§50.1` | `if n not in g50: diffs.append(('§50.1','漏字段: '+n))` | C-section-compare |
| S019 | 769 | check | `§50.1` | `if fmt_enum(a['cat'])!=fmt_enum(b['cat']): diffs.append(('§50.1','类别错误: '+n))` | C-section-compare |
| S020 | 770 | check | `§50.1` | `if fmt_enum(a['sign'])!=fmt_enum(b['sign']): diffs.append(('§50.1','签名属性错误: '+n+' §51='+a['sign']+' §50='+b['s` | C-section-compare |
| S021 | 771 | check | `§50.1` | `if fmt_enum(a['intent'])!=fmt_enum(b['intent']): diffs.append(('§50.1','intent属性错误: '+n+' §51='+a['intent']+' ` | C-section-compare |
| S022 | 782 | check | `§51.2/` | `if COMMON-explicit: diffs.append(('§51.2/'+op,'公共字段未显式列出: '+','.join(sorted(COMMON-explicit))))` | C-section-compare |
| S023 | 783 | check | `§51.2/` | `if SIGNER & (req-COMMON): diffs.append(('§51.2/'+op,'签名者标识进入 intent'))` | C-section-compare |
| S024 | 784 | check | `§51.2/` | `if EXCL & (req-COMMON): diffs.append(('§51.2/'+op,'排除字段进入 intent'))` | C-section-compare |
| S025 | 785 | check | `§51.2/` | `if req & forb: diffs.append(('§51.2/'+op,'字段同时在 intent 与 forbidden: '+','.join(sorted(req&forb))))` | C-section-compare |
| S026 | 786 | check | `§51.2/` | `if osig & req: diffs.append(('§51.2/'+op,'字段同时在 intent 与 onlysig'))` | C-section-compare |
| S027 | 791 | check | `global/` | `if fmt_enum(g['sign'])!='是': diffs.append(('global/'+op,f+' 进intent 但 §51.1 进签名='+g['sign']))` | D-enum-global |
| S028 | 793 | check | `global/` | `if ic=='否': diffs.append(('global/'+op,f+' 进intent 但 §51.1 intent=否'))` | D-enum-global |
| S029 | 794 | check | `global/` | `if normcat_cat(g['cat']) & NO_INTENT_CATS: diffs.append(('global/'+op,f+' intent 但类别不允许 intent: '+g['cat']))` | D-enum-global |
| S030 | 796 | check | `global/` | `diffs.append(('global/'+op,'字段不在 §51.1: '+f))` | D-enum-global |
| S031 | 799 | check | `global/` | `if fmt_enum(g51_1[f]['sign']) not in ('是','是(可选)'): diffs.append(('global/'+op,f+' 仅签名但 §51.1 进签名='+g51_1[f]['` | D-enum-global |
| S032 | 800 | check | `global/` | `if fmt_enum(g51_1[f]['intent'])!='否': diffs.append(('global/'+op,f+' SIGNER_ONLY 但 §51.1 intent='+g51_1[f]['in` | D-enum-global |
| S033 | 802 | check | `global/` | `diffs.append(('global/'+op,f+' SIGNER_ONLY 但类别不允许: '+g51_1[f]['cat']))` | D-enum-global |
| S034 | 804 | check | `global/` | `diffs.append(('global/'+op,'onlysig 字段不在 §51.1: '+f))` | D-enum-global |
| S035 | 810 | check | `global/` | `diffs.append(('global/'+op,'CONDITIONAL 字段不在 §51.1: '+f)); continue` | D-enum-global |
| S036 | 812 | check | `global/` | `if fmt_enum(g['sign']) not in ('是','是(可选)'): diffs.append(('global/'+op,f+' CONDITIONAL 但 §51.1 进签名='+g['sign'` | D-enum-global |
| S037 | 813 | check | `global/` | `if fmt_enum(g['intent'])=='否': diffs.append(('global/'+op,f+' CONDITIONAL 但 §51.1 intent=否'))` | D-enum-global |
| S038 | 814 | check | `global/` | `if normcat_cat(g['cat']) & NO_INTENT_CATS: diffs.append(('global/'+op,f+' CONDITIONAL 但类别不允许 intent: '+g['cat'` | D-enum-global |
| S039 | 816 | check | `state/` | `if req & forb: diffs.append(('state/'+op,'REQUIRED∩FORBIDDEN: '+','.join(sorted(req&forb))))` | B-structural |
| S040 | 817 | check | `state/` | `if req & osig: diffs.append(('state/'+op,'REQUIRED∩SIGNER_ONLY: '+','.join(sorted(req&osig))))` | B-structural |
| S041 | 818 | check | `state/` | `if req & condfields: diffs.append(('state/'+op,'REQUIRED∩CONDITIONAL: '+','.join(sorted(req&condfields))))` | B-structural |
| S042 | 819 | check | `state/` | `if osig & forb: diffs.append(('state/'+op,'SIGNER_ONLY∩FORBIDDEN: '+','.join(sorted(osig&forb))))` | B-structural |
| S043 | 820 | check | `state/` | `if osig & condfields: diffs.append(('state/'+op,'SIGNER_ONLY∩CONDITIONAL: '+','.join(sorted(osig&condfields)))` | B-structural |
| S044 | 821 | check | `state/` | `if condfields & forb: diffs.append(('state/'+op,'CONDITIONAL∩FORBIDDEN: '+','.join(sorted(condfields&forb))))` | B-structural |
| S045 | 828 | check | `§43/` | `if di-req: diffs.append(('§43/'+op,'intent 多余: '+','.join(sorted(di-req))))` | C-section-compare |
| S046 | 829 | check | `§43/` | `if req-di: diffs.append(('§43/'+op,'intent 缺失: '+','.join(sorted(req-di))))` | C-section-compare |
| S047 | 830 | check | `§43/` | `if do-osig: diffs.append(('§43/'+op,'onlysig 多余: '+','.join(sorted(do-osig))))` | C-section-compare |
| S048 | 831 | check | `§43/` | `if osig-do: diffs.append(('§43/'+op,'onlysig 缺失: '+','.join(sorted(osig-do))))` | C-section-compare |
| S049 | 832 | check | `§43/` | `if df-forb: diffs.append(('§43/'+op,'禁止多余: '+','.join(sorted(df-forb))))` | C-section-compare |
| S050 | 833 | check | `§43/` | `if forb-df: diffs.append(('§43/'+op,'禁止缺失: '+','.join(sorted(forb-df))))` | C-section-compare |
| S051 | 834 | check | `§43/` | `if set(c43)!=set(cond): diffs.append(('§43/'+op,'条件字段集差异'))` | C-section-compare |
| S052 | 835 | check | `§43/` | `if c43!=cond: diffs.append(('§43/'+op,'条件表达式差异'))` | C-section-compare |
| S053 | 836 | check | `§43/` | `if di&df: diffs.append(('§43/'+op,'intent∩禁止: '+','.join(sorted(di&df))))` | C-section-compare |
| S054 | 837 | check | `§43/` | `if di&do: diffs.append(('§43/'+op,'intent∩仅签名: '+','.join(sorted(di&do))))` | C-section-compare |
| S055 | 838 | check | `§43/` | `if do&df: diffs.append(('§43/'+op,'仅签名∩禁止: '+','.join(sorted(do&df))))` | C-section-compare |
| S056 | 840 | check | `§43` | `diffs.append(('§43','缺少操作 '+op))` | C-section-compare |
| S057 | 844 | check | `§39/` | `if pi-ei: diffs.append(('§39/'+op,'required 多余: '+','.join(sorted(pi-ei))))` | C-section-compare |
| S058 | 845 | check | `§39/` | `if ei-pi: diffs.append(('§39/'+op,'required 缺失: '+','.join(sorted(ei-pi))))` | C-section-compare |
| S059 | 847 | check | `§39/` | `if po-condfields: diffs.append(('§39/'+op,'optional 无对应条件: '+','.join(sorted(po-condfields))))` | C-section-compare |
| S060 | 848 | check | `§39/` | `if condfields-po: diffs.append(('§39/'+op,'条件字段在 §39 缺失 OPTIONAL: '+','.join(sorted(condfields-po))))` | C-section-compare |
| S061 | 850 | check | `§39` | `diffs.append(('§39','缺少操作 '+op))` | C-section-compare |
| S062 | 853 | check | `§50.2/` | `if so-osig: diffs.append(('§50.2/'+op,'签名独有多余: '+','.join(sorted(so-osig))))` | C-section-compare |
| S063 | 854 | check | `§50.2/` | `if osig-so: diffs.append(('§50.2/'+op,'签名独有缺失: '+','.join(sorted(osig-so))))` | C-section-compare |
| S064 | 855 | check | `§50.2/` | `if o50[op]['intent_extra']!='无': diffs.append(('§50.2/'+op,'intent特有应为"无", 实际: '+o50[op]['intent_extra']))` | C-section-compare |
| S065 | 856 | check | `§50.2/` | `if o50[op]['consistency']!='✅': diffs.append(('§50.2/'+op,'一致性应为✅, 实际: '+o50[op]['consistency']))` | C-section-compare |
| S066 | 858 | check | `§50.2` | `diffs.append(('§50.2','缺少操作 '+op))` | C-section-compare |
| S067 | 859 | check | `ops` | `if set(p43)!=set(exp): diffs.append(('ops','§43 集合差异'))` | B-structural |
| S068 | 860 | check | `ops` | `if set(p39)-{'query'}!=set(exp): diffs.append(('ops','§39 集合差异'))` | B-structural |
| S069 | 861 | check | `ops` | `if set(o50)!=set(exp): diffs.append(('ops','§50.2 集合差异'))` | B-structural |
| S070 | 865 | check | `authority` | `if phrase in r: diffs.append(('authority',f'{region} 含权威自称: {phrase}'))` | B-structural |

> 说明：上表 code 列为源码截断展示；完整未截断行见 `/tmp/r21_phase2a1/sites.json`。每个 site 的后续迁移需逐点补 expected/actual 证据字段。

## 4. Legacy 调用链

`check()` → `diffs.append((rule,msg))` / `diffs+=dup_report(...)` (70 sites) → `diffs` list → `make_findings(diffs)` → legacy dict (`difference_id`, category LEGACY, expected/actual/condition/inheritance null) → merged with structured `cf` → `sorted` → dedup by `finding_id` → JSON `findings` + human `DIFF:` lines.
- 重复根因：IR 完整性检查既发结构化 cf（lines 723-730），又保留 legacy tuple（lines 732-739）→ 同一逻辑问题双份；merge 时 `finding_id` 不同故去重无效（G01 实测 6 findings，含 legacy `IR/condconf` 80d0… 与 structured `IR/condconf` 5a0a…）。

## 5. 规则责任矩阵（目标）

| Category | 责任主体 | 说明 |
|---|---|---|
| IR 完整性（ir_condconf, ir_inherit, ir_dups, ir_conf, duplicates, conflicts） | IR 检查（直接 mk_finding） | tuple 路径 lines 732-739 删除，不再发 |
| 语义比较（§43/§39/§51.2/§50.1/§50.2） | compare 段 | 从比较对象取 expected/actual/op/field/cond/origin |
| 结构（ops/state/authority） | structural 段 | expected/actual 多为不适用→null（有明确定义） |
| 输入解析（enum/global） | parser 段 | expected=允许集合，actual=原值/归一值 |
| dup_report（§51.2/§43/§39/§51.1） | IR dup 检查 | 迁移时需与 ir_dups/duplicates 统一责任归属，避免双发 |

## 6. Canonical finding schema（沿用 mk_finding）

finding_id, category, severity, rule, section, role, operation, field, expected, actual, condition_expression, inheritance_origin, source_token, source_evidence, comparison_result, explanation。
null 语义：N/A（结构类无此字段）；MISSING（source 不存在）；PARSE_ERROR（解析失败，exit 2 不发 finding）；INSUFFICIENT（证据不足）需新增 `value_state` 说明——当前 schema 尚未实现该区分（UNKNOWN / 待办）。
ID：SHA-256(canonical JSON sort_keys of rule, section, role, operation, field, expected, actual, condition_expression, inheritance_origin, source_token, explanation) 前 16 hex；未含展示字段 severity/comparison_result。截断 64 bit 碰撞策略未定义（UNKNOWN，需在迁移中加碰撞检测：相同 ID 不同 payload → 报错并扩展长度）。

## 7. 分批迁移计划

| Batch | 源码范围 | 规则集合 | 测试 | 回滚/通过条件 |
|---|---|---|---|---|
| A | lines 732-739 tuple 副本 | IR/dup, IR/conflict, IR/condconf, IR/inherit, IR, IR/duplicate | baseline, G01, G04；断言 findings 中无 legacy `IR/condconf`/`IR/inherit` | 备份 `/tmp/r21_phase2a/verify_r21_c4.py`；G01 findings 仅 1 条 condconf |
| B | state/, ops, authority, global/ 检查 | 结构规则 | 相应历史注入（S 系列、C 系列、state） | 同上；exit 码与历史预期一致 |
| C | §43/§39/§51.2/§50.1/§50.2 compare | 语义比较与 dup_report | 相应历史注入（I/S/C/D 系列）+ expected/actual 字段断言 | exit 码一致，字段非 null 当且仅当有源证据 |
| D | enum/§51.1 与 global | enum 验证 | E01-E10、G05、G06 | exit 码一致 |
| E | 删除 make_findings() 与 diffs | 输出统一 | 87 历史注入 + C3 13 矩阵 + POSITIVE_reorder + baseline + G01/G04 | 源码 grep `make_findings(` 0、`diffs.append(` 0；JSON/人类同源 |

每批独立备份到 `/tmp/r21_phase2a1/batch_X/`，失败即回滚备份。

## 8. 测试设计（按批）

- A：G01、G04、IR 冲突重复性。
- B：state/ops/authority 注入回归。
- C：§43/§39/§50 比较注入，expected/actual 断言。
- D：E01-E10、G05、G06。
- E：C4 20 项（expected/actual、condition、inheritance、source_token、ID、排序、JSON/人类同源、G01/G04 唯一性、enum/authority/dup_report、null vs 空串、相似 finding 独立）。
- C3 回归安排：Batch A 前跑 baseline；Batch E 前跑 13 项 C3 矩阵 + 87 历史注入 + POSITIVE_reorder_std/reorder43；全部通过后才允许删 make_findings。

## 9. 红队发现（只读分析）

1. `diffs` 有 70 个写入点，不是 60；全部需迁移。
2. `make_findings` 仍是唯一 legacy→finding 转换入口（2 处引用）。
3. 重复根因已定位（IR tuple 与 structured 双发）；不应用输出层过滤解决。
4. `dup_report` 的 rule 前缀在扫描中未匹配（`diffs+=` 形式），必须单独登记，否则漏项。
5. ID 截断碰撞策略未定义；schema 未区分 null 的四种语义。
6. 未发现 check() 之外的差异产生点（grep 全文件）；无隐藏入口。

## 10. 未知项与剩余风险

- 每个 site 的 expected/actual “能否从实际对象获取”尚未逐点确认（UNKNOWN，需迁移时读上下文）。
- `source_evidence` 字段当前恒为 null（未填充）。
- C4 20 项对抗测试未建立。
- 本轮未修改任何源码；c4 候选保持 940d… 原状。

## 11. 复现命令

```bash
sha256sum /tmp/r21_checkpoint/verify_r21_c3.py /tmp/verify_r21_c4.py /tmp/r21_phase2a/verify_r21_c4.py
grep -n 'diffs.append\|diffs+=\|make_findings(\|mk_finding(' /tmp/verify_r21_c4.py
cat /tmp/r21_phase2a1/sites.json
```

## 12. 治理

未发布、未修改任何源码；Round 20 ADR/Notes 未改动；无 commit。ADR DRAFT / NOT ACCEPTED / NOT GRANTED；B-1、B-2 BLOCKING；C2-F NOT APPROVED；PoC-1B NOT AUTHORIZED；SQLite runtime SPECIFICATION_REVIEW_ONLY。未执行 PoC、DB 写入、迁移、恢复、WAL、多进程、fencing、旧 FD 实验。

**INVENTORY_PASS** — 等待 ChatGPT 审查，不开始 Phase 2A.2。
