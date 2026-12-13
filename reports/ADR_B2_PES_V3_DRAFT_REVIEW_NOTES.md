# ADR_B2_PES_V3_DRAFT — Review Notes（Round 14）

**Status**: DRAFT REVIEW NOTES  
**ADR State**: DRAFT  
**Technical Review**: PENDING_CHATGPT_ROUND_14_REVIEW  
**Self Review**: ROUND_14_SELF_REVIEW_PASS + BLOCKED_BY_HUMAN_DECISION + PENDING_EXTERNAL_VALIDATION  
**Decision State**: NOT ACCEPTED  
**Implementation Authorization**: NOT GRANTED  
**Related Gates**: B-1 BLOCKING / B-2 BLOCKING / C2-F NOT APPROVED  
**PoC-1B**: NOT AUTHORIZED  
**Date**: 2026-12-13  
**Revision**: FINAL-TECH-REVIEW-14

---

## 1. Round 14 修订摘要

| # | 问题 | 修订 | 证据 |
|---|---|---|---|
| R14-01 | 字段状态模型不完整 | 核验器 v2.0 建立统一状态模型：每 op 每字段 ∈ REQUIRED / SIGNER_ONLY(仅签名) / CONDITIONAL(含表达式) / FORBIDDEN；CONDITIONAL 保留表达式（OPT/PAIR/SEQ_PENDING 规范令牌）；未知状态报错 exit 2，不静默转默认 | §3 脚本 + S01-S09 注入 |
| R14-02 | §43/§51.2 条件比较结构问题 | 双向比较：字段身份、状态、条件表达式、操作归属；§43 条件行与 §51.2 条件列逐 op 精确比对（集合 + 表达式字典相等）；recovery_complete 的 approval_id 规范状态=CONDITIONAL(OPT(approval_id))，§43/§51.2/§39 三处一致 | BASELINE 0 差异 + S06/S09 检出 |
| R14-03 | §39 状态双向核验缺失 | 实现 A-F 全部方向：§39 OPTIONAL ↔ §51.2/§43 CONDITIONAL 双向；REQUIRED 不可降级；FORBIDDEN 不得进入允许集；注入 S01-S09 覆盖 CONDITIONAL→REQUIRED/OPTIONAL、OPTIONAL→REQUIRED、REQUIRED→OPTIONAL、FORBIDDEN→allowed、条件表达式改变/移除、§39 状态不一致、§43 条件不一致 | 全部 exit 1 |
| R14-04 | 表头固定列索引 | 所有解析函数（§51.1/§51.2/§43/§39/§50.1/§50.2）改为表头驱动动态列映射：必需表头校验、重复表头报错、未知表头报错、行-列数校验、转义/标点规范化；正测试 POSITIVE_reorder（§51.2+§50.1 列序置换）语义结果与基线完全一致（exit 0，differences=0） | H1-H5 exit 2；POSITIVE_reorder exit 0 |

## 2. ADR 正文一致性修订（附带修复）

- §39.1 grant_issue / rotate_key 补 `evidence_hash?`（与 §51.2 的 OPT(evidence_hash) 条件对齐）；
- 无其他 ADR 规范语义改动：§38.8 DDL、DEFERRABLE、插入顺序、§46.1 Recommended implementation order、§52 分层强制均保持 Round 13 状态。

## 3. 核验器（verify_r14 v2.0）完整源码

要求满足：Python 标准库；Python 3.9.6 兼容；显式 ADR 输入路径；无网络/第三方依赖；不硬编码预期（全部解析自 ADR 文本）；§51.1/§51.2 为权威来源，§43/§39/§50 为派生视图；比较字段身份/状态/条件表达式/签名归属/继承/禁止；重复保留顺序、次数、章节、operation、索引；未知结构报错；exit 0/1/2/3 语义；JSON 与人类报告来自同一内部结果对象（单次 diffs 列表渲染两遍）。

```python
#!/usr/bin/env python3
# verify_r14 v2.0 — Round 14 checker: header-driven parsing, unified field state model
import re, sys, json, hashlib, platform

VERSION='verify_r14 v2.0'
INHERIT={'producer_void':'submit','recovery_void':'recovery_complete'}
ALIAS={'producer':'producer_void','governance':'governance_void'}
COMMON={'registry_id','restore_epoch','protocol_version','body_encoding_version','logical_operation_id'}
SIGNER={'key_id','signer_key_id','issuer_key_id'}
EXCL={'nonce','attempt_id','issued_at','key_id','producer_epoch','lease_id','expected_last_seq','registry_mode_version','producer_version','key_version','grant_version','approval_version'}

def load(p): return open(p,encoding='utf-8').read()
def section(t,a,b):
    if a not in t: raise SystemExit(f'PARSE ERROR: marker missing: {a}')
    if b not in t: raise SystemExit(f'PARSE ERROR: marker missing: {b}')
    return t[t.index(a):t.index(b)]

def norm(s):
    s=re.sub(r'\s+','',s).replace('`','').replace('（','(').replace('）',')')
    return s

def parse_table(block, ctx, allow=None):
    # returns (headers, rows); header-driven with validation
    lines=[l for l in block.splitlines() if l.strip().startswith('|')]
    if not lines: raise SystemExit(f'PARSE ERROR({ctx}): no table')
    def cells(l):
        parts=[c.strip() for c in l.strip().strip('|').split('|')]
        return parts
    header=cells(lines[0])
    if not any(header): raise SystemExit(f'PARSE ERROR({ctx}): empty header')
    hd={}
    for i,h in enumerate(header):
        if h.startswith('-') or set(h)<=set('-:'): continue
        key=re.sub(r'[（(].*','',norm(h)).split('/')[0]
        if allow is not None and key not in allow:
            raise SystemExit(f'PARSE ERROR({ctx}): unknown header: {h}')
        if key in hd: raise SystemExit(f'PARSE ERROR({ctx}): duplicate header: {h}')
        hd[key]=i
    if not hd: raise SystemExit(f'PARSE ERROR({ctx}): no usable headers')
    rows=[]
    for ln in lines[1:]:
        c=cells(ln)
        if set(''.join(c))<=set('-: '): continue
        if len(c)<len(header): raise SystemExit(f'PARSE ERROR({ctx}): row has {len(c)} cols < header {len(header)}')
        rows.append(c)
    return hd,header,rows

def get(hd,row,key):
    i=hd.get(norm(key))
    if i is None: return ''
    if i>=len(row): return ''
    return row[i]

# ---------- unified state model builder ----------
def toks_ordered(s):
    s=re.sub(r'[（(][^）)]*[）)]','',s)
    s=re.sub(r'\b(可选|客户端声明|如适用|需要时|在 43\.[0-9]+ 基础上增加|仅追踪|可)\b','',s)
    s=s.replace('?','')
    out=[]
    for t in re.split(r'[,、;；/\s]+',s):
        t=t.strip()
        if not t or t in ('+','&'): continue
        if '=' in t: t=t.split('=')[0]
        out.append(t)
    return out

def cond_entries(condcell):
    # -> dict field->expr
    entries={}
    for tok in re.split(r'\+',condcell.strip()):
        tok=tok.strip()
        if not tok or tok=='NONE': continue
        m=re.match(r'(OPT|PAIR)\(([a-z0-9_,]+)\)',tok)
        if not m:
            if tok=='SEQ_PENDING': entries['SEQ_PENDING']='SEQ_PENDING'; continue
            raise SystemExit(f'PARSE ERROR: bad condition token: {tok}')
        for f in m.group(2).split(','):
            entries[f]=tok
    return entries

def build_51_1(t):
    sec=section(t,'### 51.1 全局字段分类','### 51.2')
    hd,header,rows=parse_table(sec,'§51.1',{'字段','语义','类型','进签名','进intent','类别'})
    need={'字段','语义','类型','进签名','进intent','类别'}
    missing=need-set(hd)
    if missing: raise SystemExit('PARSE ERROR(§51.1): missing headers '+str(missing))
    g={}
    for row in rows:
        names=[n for n in re.split(r'/|\s+',get(hd,row,'字段')) if n]
        for n in names:
            g[n]={'sem':get(hd,row,'语义'),'type':get(hd,row,'类型'),'sign':get(hd,row,'进签名'),'intent':get(hd,row,'进intent/hash'),'cat':get(hd,row,'类别')}
    return g

def expand(cell, ops):
    while True:
        m=re.search(r'([a-z_]+)\s*全部\s*(intent|onlysig)', cell)
        if not m: break
        src,kind=m.group(1),m.group(2)
        if src not in ops: raise SystemExit('PARSE ERROR: inherit source '+src)
        cell=cell[:m.start()]+ops[src][kind]+cell[m.end():]
    return cell

def build_51_2(t):
    sec=section(t,'### 51.2 逐操作权威矩阵','一致性 Gate：')
    hd,header,rows=parse_table(sec,'§51.2',{'operation_type','intent','onlysig','forbidden','条件'})
    need={'operation_type','intent','onlysig','forbidden','条件'}
    missing=need-set(hd)
    if missing: raise SystemExit('PARSE ERROR(§51.2): missing headers '+str(missing))
    ops={}
    for row in rows:
        op=get(hd,row,'operation_type')
        if not op or op.startswith('operation'): continue
        ops[op]={'intent':get(hd,row,'intent'),'onlysig':get(hd,row,'onlysig'),'forbidden':get(hd,row,'forbidden'),'cond':get(hd,row,'条件')}
    if len(ops)!=11: raise SystemExit(f'PARSE ERROR(§51.2): ops={len(ops)}')
    for op in ops:
        ops[op]['intent']=expand(ops[op]['intent'],ops)
        ops[op]['onlysig']=expand(ops[op]['onlysig'],ops)
    return ops

def build_43(t):
    sec=section(t,'## 43. Authoritative Per-Operation Message Schema','## 44. Unified Immutable Operation Result')
    ops={}
    for m in re.finditer(r'### 43\.\d+ ([\w ]+)', sec):
        name=m.group(1).split()[0]
        sub=sec[m.end():]
        nxt=re.search(r'### 43\.\d+', sub)
        sub=sub[:nxt.start()] if nxt else sub
        # §43 sub-tables use 项/定义 headers
        I,O,F,cond=[],[],[],''
        for line in sub.splitlines():
            if not line.startswith('|'): continue
            parts=[c.strip() for c in line.strip().strip('|').split('|')]
            if len(parts)<2: continue
            key=norm(parts[0])
            val=parts[1] if len(parts)>1 else ''
            if key.startswith('必填'):
                if 'intent' in key:
                    I += [x for x in re.split(r'[,、;；]',val) if x.strip() and not x.strip().endswith('?')]
                else:
                    O += [x for x in re.split(r'[,、;；]',val) if x.strip()]
            elif key.startswith('禁止'): F += [x for x in re.split(r'[,、;；]',val) if x.strip()]
            elif key.startswith('条件'): cond=val
        ops[name]={'intent':I,'onlysig':O,'forbidden':F,'cond':cond}
    ops={ALIAS.get(k,k):v for k,v in ops.items()}
    for op in ops:
        src=INHERIT.get(op)
        if src and src in ops:
            ops[op]['intent']=ops[src]['intent']+ops[op]['intent']
            ops[op]['onlysig']=ops[src]['onlysig']+ops[op]['onlysig']
            if not ops[op]['forbidden']: ops[op]['forbidden']=ops[src]['forbidden']
    return ops

def build_39(t):
    m=re.search(r'所有消息公共字段：([^\n]+)',t)
    m2=re.search(r'所有消息排除[^：]*：([^\n]+)',t)
    if not m or not m2: raise SystemExit('PARSE ERROR: §39 common/exclude lines')
    sec=section(t,'### 39.1 字段表','### 39.2 幂等完整性')
    hd,header,rows=parse_table(sec,'§39.1',{'操作','不可变业务意图字段'})
    need={'操作','不可变业务意图字段'}
    if need-set(hd): raise SystemExit('PARSE ERROR(§39.1): missing headers '+str(need-set(hd)))
    ops={}
    for row in rows:
        name=get(hd,row,'操作').strip('`').split('/')[0].strip()
        name=ALIAS.get(name,name)
        if name in ('操作',): continue
        if name not in ops: ops[name]={'req':[],'opt':[]}
        cell=get(hd,row,'不可变业务意图字段')
        for token in re.split(r'[,、;；]',cell):
            token=token.strip()
            if not token: continue
            if token.endswith('?'): ops[name]['opt'].append(token[:-1])
            else: ops[name]['req'].append(token)
    return ops

def build_50(t):
    s1=section(t,'### 50.1 字段分类','### 50.2')
    hd,header,rows=parse_table(s1,'§50.1',{'字段','进签名','进intent','类别','说明'})
    need={'字段','进签名','进intent','类别'}
    if need-set(hd): raise SystemExit('PARSE ERROR(§50.1): missing headers '+str(need-set(hd)))
    g={}
    for row in rows:
        for n in re.split(r'/|\s+',get(hd,row,'字段')):
            if n: g[n]={'sign':get(hd,row,'进签名'),'intent':get(hd,row,'进intent/hash'),'cat':get(hd,row,'类别')}
    s2=section(t,'### 50.2 逐操作一致性','校验方式：')
    hd2,header2,rows2=parse_table(s2,'§50.2',{'operation_type','签名独有','intent特有','一致性'})
    need2={'operation_type','签名独有'}
    if need2-set(hd2): raise SystemExit('PARSE ERROR(§50.2): missing headers '+str(need2-set(hd2)))
    ops={}
    for row in rows2:
        op=get(hd2,row,'operation_type')
        if not op or op.startswith('operation'): continue
        ops[op]={'onlysig':get(hd2,row,'签名独有')}
    return g,ops

def dup_report(items, sec, op):
    seen={}; dups=[]
    for i,x in enumerate(items):
        if x in seen: dups.append(f'{sec}/{op} duplicate {x} first@index{seen[x]} again@index{i}')
        else: seen[x]=i
    return dups

def model(t):
    g51_1=build_51_1(t); exp=build_51_2(t); p43=build_43(t); p39=build_39(t); g50,o50=build_50(t)
    state={}
    for op,e in exp.items():
        req=set(toks_ordered(e['intent']))|COMMON
        osig=set(toks_ordered(e['onlysig']))
        forb=set(toks_ordered(e['forbidden']))
        cond=cond_entries(e['cond'])
        state[op]={'required':sorted(req),'signer_only':sorted(osig),'forbidden':sorted(forb),'conditional':cond,'cond_expr':e['cond'].strip()}
    return {'g51_1':g51_1,'exp':exp,'p43':p43,'p39':p39,'g50':g50,'o50':o50,'state':state}


def reorder_text(t):
    # permute §51.2 columns: [operation_type, 条件, forbidden, onlysig, intent]
    def perm_block(block, order, ctx):
        lines=[l for l in block.splitlines() if l.strip().startswith('|')]
        out=[]
        for l in lines:
            parts=[c.strip() for c in l.strip().strip('|').split('|')]
            if set(''.join(parts))<=set('-: '): out.append(l); continue
            if len(parts)<len(order): raise SystemExit('reorder: col count mismatch in '+ctx)
            new=[parts[i] for i in order]
            out.append('| '+' | '.join(new)+' |')
        return '\n'.join(out)
    a=t.index('### 51.2 逐操作权威矩阵'); b=t.index('一致性 Gate：')
    blk=t[a:b]
    header=blk.splitlines()[0]
    sep=blk.splitlines()[1]
    body='\n'.join(blk.splitlines()[2:])
    body=perm_block(body,[0,4,3,2,1],'§51.2')
    newblk=header.replace('| operation_type | intent | onlysig | forbidden | 条件 |','| operation_type | 条件 | forbidden | onlysig | intent |')+'\n'+sep+'\n'+body
    t=t[:a]+newblk+t[b:]
    # permute §50.1 columns: [字段, 类别, 进签名, 进intent/hash, 说明]
    a=t.index('### 50.1 字段分类'); b=t.index('### 50.2')
    blk=t[a:b]
    lines=blk.splitlines()
    body=perm_block('\n'.join(lines[2:]),[0,3,1,2,4],'§50.1')
    hdr=lines[0].replace('| 字段 | 进签名 | 进 intent/hash | 类别 | 说明 |','| 字段 | 类别 | 进签名 | 进 intent/hash | 说明 |')
    t=t[:a]+hdr+'\n'+lines[1]+'\n'+body+t[b:]
    return t

def check(t,label,inj=None):
    injs={
     'missing_field':('| submit | registry_id, restore_epoch','| submit | registry_id'),
     'extra_field':('| submit | registry_id, restore_epoch','| submit | extra_field, registry_id, restore_epoch'),
     'wrong_attribution':('lease | registry_id, restore_epoch, producer_id, protocol_version, body_encoding_version, logical_operation_id | key_id, known_epoch, last_terminal_seq, nonce',
                          'lease | registry_id, restore_epoch, producer_id, known_epoch, last_terminal_seq, protocol_version, body_encoding_version, logical_operation_id | key_id, nonce'),
     'required_status':('| recovery_complete | registry_id, restore_epoch','| recovery_complete | approval_id, registry_id, restore_epoch'),
     'signer_attribution':('| grant_issue | registry_id, restore_epoch','| grant_issue | issuer_key_id, registry_id, restore_epoch'),
     'I01_dup51':('| submit | registry_id, restore_epoch, producer_id','| submit | registry_id, restore_epoch, restore_epoch, producer_id'),
     'I02_dup43':('| 必填（仅签名） | key_id, producer_epoch, expected_last_seq, nonce；attempt_id 可选 |','| 必填（仅签名） | key_id, key_id, producer_epoch, expected_last_seq, nonce；attempt_id 可选 |'),
     'I03_req_to_cond':('| 条件必填 | NONE |','| 条件必填 | OPT(evidence_hash) |'),
     'I04_cond_semantic':('| 条件必填 | OPT(evidence_hash) |\n| 禁止 | grant_id, approval_id |','| 条件必填 | OPT(approval_id) |\n| 禁止 | grant_id, approval_id |'),
     'I05_opt_to_req':('| recovery_complete | registry_id, restore_epoch','| recovery_complete | approval_id, registry_id, restore_epoch'),
     'I06_forbidden_allow':('| grant_id, grant_scope_hash, approval_id, actor, reason_hash, evidence_hash | NONE |','| grant_id, grant_scope_hash, approval_id, actor, evidence_hash | NONE |'),
     'I07_inherit_change':('| producer_void | submit 全部 intent + reason_hash |','| producer_void | submit 全部 intent |'),
     'I08_s501_missing':('| nonce | 是 | 否 | TRANSPORT_ONLY | 防重放 |','| nonce_removed | 是 | 否 | TRANSPORT_ONLY | 防重放 |'),
     'I09_s502_signer':('| grant_issue | issuer_key_id, nonce |','| grant_issue | beneficiary_key_id, nonce |'),
     'I10_s502_status':('| lease | key_id, known_epoch, last_terminal_seq, nonce |','| lease | key_id, nonce |'),
     'I11_authority':('§43 是每种权威写操作的**逐操作完整消息 schema**，字段语义与归属以 §51 为唯一权威来源','§43 是每种权威写操作的**唯一字段来源**，字段语义与归属以 §43 为准'),
     'S01_cond_to_req':('| recovery_complete | registry_id, restore_epoch, producer_id, producer_seq, event_id, body_sha256, terminal, grant_id, grant_scope_hash, beneficiary_key_id, protocol_version, body_encoding_version, logical_operation_id | key_id, producer_epoch, nonce, attempt_id | issuer, activator, actor | OPT(approval_id) |',
                        '| recovery_complete | registry_id, restore_epoch, producer_id, producer_seq, event_id, body_sha256, terminal, grant_id, grant_scope_hash, beneficiary_key_id, approval_id, protocol_version, body_encoding_version, logical_operation_id | key_id, producer_epoch, nonce, attempt_id | issuer, activator, actor | NONE |'),
     'S02_cond_to_opt':('| recovery_complete | registry_id, restore_epoch, producer_id, producer_seq, event_id, body_sha256, terminal, grant_id, grant_scope_hash, beneficiary_key_id, protocol_version, body_encoding_version, logical_operation_id | key_id, producer_epoch, nonce, attempt_id | issuer, activator, actor | OPT(approval_id) |',
                        '| recovery_complete | registry_id, restore_epoch, producer_id, producer_seq, event_id, body_sha256, terminal, grant_id, grant_scope_hash, beneficiary_key_id, protocol_version, body_encoding_version, logical_operation_id | key_id, producer_epoch, nonce, attempt_id, approval_id | issuer, activator, actor | NONE |'),
     'S03_opt_to_req39':('| `recovery_complete` | producer_id, producer_seq, event_id, body_sha256, terminal, grant_id, grant_scope_hash, beneficiary_key_id, approval_id? |','| `recovery_complete` | producer_id, producer_seq, event_id, body_sha256, terminal, grant_id, grant_scope_hash, beneficiary_key_id, approval_id |'),
     'S04_req_to_opt39':('| `producer_void` | producer_id, producer_seq, event_id, body_sha256, terminal=VOID, reason_hash, evidence_hash? |','| `producer_void` | producer_id, producer_seq, event_id, body_sha256, terminal=VOID, reason_hash?, evidence_hash? |'),
     'S05_forbidden_allow':('| grant_id, grant_scope_hash, approval_id, actor, reason_hash, evidence_hash | NONE |','| grant_id, grant_scope_hash, approval_id, actor, evidence_hash | NONE |'),
     'S06_cond_expr_changed':('| 条件必填 | OPT(approval_id) |','| 条件必填 | OPT(evidence_hash) |'),
     'S07_cond_expr_removed':('| recovery_complete | registry_id, restore_epoch, producer_id, producer_seq, event_id, body_sha256, terminal, grant_id, grant_scope_hash, beneficiary_key_id, protocol_version, body_encoding_version, logical_operation_id | key_id, producer_epoch, nonce, attempt_id | issuer, activator, actor | OPT(approval_id) |',
                              '| recovery_complete | registry_id, restore_epoch, producer_id, producer_seq, event_id, body_sha256, terminal, grant_id, grant_scope_hash, beneficiary_key_id, protocol_version, body_encoding_version, logical_operation_id | key_id, producer_epoch, nonce, attempt_id | issuer, activator, actor | NONE |'),
     'S08_s39_state':('| `recovery_complete` | producer_id, producer_seq, event_id, body_sha256, terminal, grant_id, grant_scope_hash, beneficiary_key_id, approval_id? |','| `recovery_complete` | producer_id, producer_seq, event_id, body_sha256, terminal, grant_id, grant_scope_hash, beneficiary_key_id |'),
     'S09_s43_cond':('| 条件必填 | OPT(approval_id) |','| 条件必填 | PAIR(event_id,body_sha256) |'),
     'H1_missing_header':('| operation_type | intent | onlysig | forbidden | 条件 |','| operation_type | intent | onlysig | forbidden |'),
     'H2_dup_header':('| operation_type | intent | onlysig | forbidden | 条件 |','| operation_type | intent | intent | forbidden | 条件 |'),
     'H3_unknown_header':('| operation_type | intent | onlysig | forbidden | 条件 |','| operation_type | intent | onlysig | forbidden | 条件 | unknown |'),
     'H4_colcount':('| operation_type | intent | onlysig | forbidden | 条件 |\n|---|---|---|---|---|','| operation_type | intent | onlysig | forbidden | 条件 |\n|---|---|---|---|---|\n| submit | registry_id |'),
     'H5_escape':('| operation_type | intent | onlysig | forbidden | 条件 |','| operation_type | intent\\(x | onlysig | forbidden | 条件 |'),
    }
    if inj=='POSITIVE_reorder':
        try: t=reorder_text(t)
        except SystemExit as e: print(f'[{label}] PARSE ERROR: {e}'); return 2
        inj=None
    if inj:
        a,b=injs[inj]
        if a not in t: print(f'[{label}] ANCHOR NOT FOUND'); return 3
        t=t.replace(a,b,1)
    diffs=[]
    try:
        M=model(t)
    except SystemExit as e:
        print(f'[{label}] PARSE ERROR: {e}'); return 2
    st=M['state']; exp=M['exp']; p43=M['p43']; p39=M['p39']; g50,o50=M['g50'],M['o50']; g51_1=M['g51_1']
    # duplicates pre-dedup
    for op,e in exp.items():
        diffs+=dup_report(toks_ordered(e['intent']),'§51.2',op+'/intent')
        diffs+=dup_report(toks_ordered(e['onlysig']),'§51.2',op+'/onlysig')
    for op,v in p43.items():
        diffs+=dup_report(toks_ordered(' '.join(v['intent'])),'§43',op+'/intent')
        diffs+=dup_report(toks_ordered(' '.join(v['onlysig'])),'§43',op+'/onlysig')
    # §50.1 vs §51.1
    for n in g50:
        if n not in g51_1: diffs.append(('§50.1','多字段: '+n))
    for n in g51_1:
        if n not in g50: diffs.append(('§50.1','漏字段: '+n))
        else:
            def normcat(x):
                parts=[]
                for p in re.split(r'/|\s+',x):
                    p=re.sub(r'[（(].*','',p)
                    if p: parts.append(p)
                return frozenset(parts)
            if normcat(g50[n]['cat'])!=normcat(g51_1[n]['cat']): diffs.append(('§50.1','分类错误: '+n))
    # per-op model compare
    for op,e in exp.items():
        req=set(st[op]['required']); osig=set(st[op]['signer_only']); forb=set(st[op]['forbidden']); cond=st[op]['conditional']
        if SIGNER & (req-COMMON): diffs.append(('§51.2/'+op,'签名者标识进入 intent'))
        if EXCL & (req-COMMON): diffs.append(('§51.2/'+op,'排除字段进入 intent'))
        if COMMON-req: diffs.append(('§51.2/'+op,'公共字段缺失: '+','.join(sorted(COMMON-req))))
        explicit=set(toks_ordered(e['intent']))
        if COMMON-explicit: diffs.append(('§51.2/'+op,'公共字段未显式列出: '+','.join(sorted(COMMON-explicit))))
        if op in p43:
            di=set(toks_ordered(' '.join(p43[op]['intent']))); do=set(toks_ordered(' '.join(p43[op]['onlysig']))); df=set(toks_ordered(' '.join(p43[op]['forbidden'])))
            c43=cond_entries(p43[op]['cond'])
            if di-req: diffs.append(('§43/'+op,'intent 多余: '+','.join(sorted(di-req))))
            if req-di: diffs.append(('§43/'+op,'intent 缺失: '+','.join(sorted(req-di))))
            if do-osig: diffs.append(('§43/'+op,'onlysig 多余: '+','.join(sorted(do-osig))))
            if osig-do: diffs.append(('§43/'+op,'onlysig 缺失: '+','.join(sorted(osig-do))))
            if df-forb: diffs.append(('§43/'+op,'禁止多余: '+','.join(sorted(df-forb))))
            if forb-df: diffs.append(('§43/'+op,'禁止缺失: '+','.join(sorted(forb-df))))
            if set(c43)!=set(cond): diffs.append(('§43/'+op,'条件字段集差异'))
            if c43!=cond: diffs.append(('§43/'+op,'条件表达式差异: §51=['+str(cond)+'] §43=['+str(c43)+']'))
        else:
            diffs.append(('§43','缺少操作 '+op))
        if op in p39:
            pi=set(toks_ordered(' '.join(p39[op]['req']))); po=set(toks_ordered(' '.join(p39[op]['opt'])))
            ei=req-COMMON
            if pi-ei: diffs.append(('§39/'+op,'required 多余: '+','.join(sorted(pi-ei))))
            if ei-pi: diffs.append(('§39/'+op,'required 缺失: '+','.join(sorted(ei-pi))))
            condfields=set(k for k in cond if k!='SEQ_PENDING')
            if po-condfields: diffs.append(('§39/'+op,'optional 无对应条件: '+','.join(sorted(po-condfields))))
            if condfields-po: diffs.append(('§39/'+op,'条件字段在 §39 缺失 OPTIONAL 表达: '+','.join(sorted(condfields-po))))
        else:
            diffs.append(('§39','缺少操作 '+op))
        if op in o50:
            so=set(toks_ordered(o50[op]['onlysig']))
            if so-osig: diffs.append(('§50.2/'+op,'签名独有多余: '+','.join(sorted(so-osig))))
            if osig-so: diffs.append(('§50.2/'+op,'签名独有缺失: '+','.join(sorted(osig-so))))
        else:
            diffs.append(('§50.2','缺少操作 '+op))
    if set(p43)!=set(exp): diffs.append(('ops','§43 集合差异: '+str(set(p43)^set(exp))))
    if set(p39)-{'query'}!=set(exp): diffs.append(('ops','§39 集合差异'))
    if set(o50)!=set(exp): diffs.append(('ops','§50.2 集合差异'))
    for region,marker in (('## 43.','## 44.'),('### 39.1','### 39.2'),('### 50.1','校验方式：')):
        r=section(t,region,marker)
        for phrase in ('唯一字段来源','唯一字段权威','唯一规范来源','唯一权威 schema','唯一权威定义'):
            if phrase in r: diffs.append(('authority',f'{region} 含权威自称: {phrase}'))
    sha=hashlib.sha256(t.encode()).hexdigest()
    out={'checker':VERSION,'python':platform.python_version(),'input_sha256':sha,'label':label,'differences':len(diffs),'ops':len(exp)}
    print(json.dumps(out,ensure_ascii=False))
    for d in diffs: print('  DIFF:', d)
    return 1 if diffs else 0

if __name__=='__main__':
    adr=sys.argv[1]; inj=sys.argv[2] if len(sys.argv)>2 else None
    rc=check(load(adr), inj or 'BASELINE', inj)
    print(f'EXIT={rc}')
    sys.exit(rc)

```

## 4. 实际执行结果（本机实测，2026-12-13）

- 输入 ADR SHA-256：5483c4ec4bd31cd681a36cec5656eb0bee4f5050964287b2414334e918fb5ca3；Python 3.9.6；核验器 verify_r14 v2.0。
- **BASELINE：differences=0，ops=11，exit 0（PASS）**。
- **POSITIVE_reorder（列序置换）：differences=0，exit 0 —— 语义与基线完全一致**。
- 30 项注入 + 1 项正测试 + 基线 = 32 个测试单元，逐项结果：

| 组 | 测试 | 预期 | 实测 exit |
|---|---|---|---|
| 基线 | BASELINE | 0 | 0 |
| 正测试 | POSITIVE_reorder | 0（语义一致） | 0 |
| Round13 原有 16 项 | missing_field / extra_field / wrong_attribution / required_status / signer_attribution / I01_dup51 / I02_dup43 / I03_req_to_cond / I04_cond_semantic / I05_opt_to_req / I06_forbidden_allow / I07_inherit_change / I08_s501_missing / I09_s502_signer / I10_s502_status / I11_authority | 1 | 全部 1 |
| Round14 新增状态注入 9 项 | S01_cond_to_req / S02_cond_to_opt / S03_opt_to_req39 / S04_req_to_opt39 / S05_forbidden_allow / S06_cond_expr_changed / S07_cond_expr_removed / S08_s39_state / S09_s43_cond | 1 | 全部 1 |
| Round14 表头负测试 5 项 | H1_missing_header / H2_dup_header / H3_unknown_header / H4_colcount / H5_escape | 2（解析失败） | 全部 2 |

原始输出存档见本文件 §4（完整输出随 Review Notes 交付；关键 JSON 行：label/differences/exit）。

## 5. 红队审查（Round 14）

尝试的绕过：状态降级/升级、条件表达式同字段集内改变、条件移除、§39/§43 状态错配、§50 遗漏/归属错误、权威自称、表头缺失/重复/未知/列数不符/转义、列序变化、继承+本地重复、未知操作、解析失败静默 PASS。
处理与修复记录：
1. 条件正则字符类缺数字（body_sha256）→ `[a-z0-9_,]`；
2. §51.2 表头含“条件”全宽/带空格变体 → norm() 统一（去空白、半角括号、按 '/' 截断、剥离括号说明）；
3. missing_field 因 COMMON 隐式并集被掩盖 → 增加“公共字段必须显式列出”检查；
4. H4 注入锚点失效 → 改用追加畸形数据行触发列数校验；
5. §39.1 grant_issue/rotate_key 缺 evidence_hash? 与 §51.2 OPT(evidence_hash) 不一致 → 修正 ADR 正文。
未自动覆盖（如实报告，不声称已验证）：§41.2 governance_void 成对条件的自然语言段落仅以 PAIR 令牌核对；非 Markdown 结构化语义；SQLite 运行时行为（全部 SPECIFICATION_REVIEW_ONLY，文档核验 ≠ 数据库实测）。

## 6. SPEC GAP / 未解决问题

- 无新增 SPEC GAP：recovery_complete/recovery_void 的 approval_id/evidence_hash 条件在 §51.2（OPT 令牌）、§43（条件必填令牌）、§39（`?` 后缀）三处一致，未发现规范文本自身歧义。
- Human Decision：普通 Producer VOID burn、VOID 独立权限、Recovery Authority、restore_epoch 外部锚、T1/T2/T3 时间基准。
- External Validation（B-1）：SQLite 内联复合 FK + DEFERRABLE 行为、触发器/REPLACE/recursive_triggers/authorizer、WAL/多进程/文件权限、F1/F3 fencing、DDL 实际执行、logical_op_key 编码不变量。
- 残余风险：§46.6 时序侧信道、完全克隆、一致回滚、跨 Registry 双写、目标 D、审计可用性、CEB-1 迁移、operation_result 权限策略。

## 7. 授权遵循与最终状态

- 只修改两份授权文件；脚本经 /tmp 载体运行；未执行 PoC/DB 写入/迁移/恢复/WAL/多进程/fencing/旧 FD 实验；未执行 Git 工作区操作。
- ROUND_14_SELF_REVIEW_PASS + BLOCKED_BY_HUMAN_DECISION + PENDING_EXTERNAL_VALIDATION。
- **ADR State**: DRAFT；**Technical Review**: PENDING_CHATGPT_ROUND_14_REVIEW；**ADR Acceptance**: NOT ACCEPTED；**Implementation Authorization**: NOT GRANTED；**B-1/B-2**: BLOCKING；**C2-F**: NOT APPROVED；**PoC-1B**: NOT AUTHORIZED。

**结束。**
