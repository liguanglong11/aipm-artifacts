# ADR_B2_PES_V3_DRAFT — Review Notes（Round 15）

**Status**: DRAFT REVIEW NOTES  
**ADR State**: DRAFT  
**Technical Review**: PENDING_CHATGPT_ROUND_15_REVIEW  
**Self Review**: ROUND_15_SELF_REVIEW_PASS + BLOCKED_BY_HUMAN_DECISION + PENDING_EXTERNAL_VALIDATION  
**Decision State**: NOT ACCEPTED  
**Implementation Authorization**: NOT GRANTED  
**Related Gates**: B-1 BLOCKING / B-2 BLOCKING / C2-F NOT APPROVED  
**PoC-1B**: NOT AUTHORIZED  
**Date**: 2026-12-13  
**Revision**: FINAL-TECH-REVIEW-15

---

## 1. Round 15 修复摘要（R15-01…R15-04）

| # | 问题 | 修复 | 证据 |
|---|---|---|---|
| R15-01 | build_43 固定列读取 | §43 每个子表经统一 parse_table 建立 项/定义 列映射；build_43 不再使用 parts[0]/parts[1]，标签按内容分类（必填+仅签名/禁止/条件） | POSITIVE_reorder43 exit 0、differences 0 |
| R15-02 | header 规范化与读取不一致 | 单一 canonical()（去空白、半角括号、剥离尾部括号说明、按 '/' 截断）；parse_table 与 getc 使用同一 canonical；必需列缺失/空单元格→PARSE ERROR exit 2；规范化冲突（如 intent 与 intent/hash）报错 | N11 exit 2；H5 exit 2 |
| R15-03 | 全局属性未进入比较 | §51.1/§50.1 双向比较扩展到 签名/intent/类别 三属性；全局属性与 §51.2 逐操作矩阵交叉核验（intent 字段必须 §51.1 进签名=是、intent≠否、类别允许；onlysig 字段必须进签名=是；intent∩forbidden、intent∩onlysig 冲突） | N01-N07 全部 exit 1 |
| R15-04 | 列数/重复定义宽松 | 数据行列数必须严格等于表头列数（少/多均 exit 2）；重复 operation（§51.2/§50.2/§43/§39）与重复 canonical field（§51.1/§50.1）在字典化前报错并带行号 | N08-N11 exit 2 |

## 2. 核验器 verify_r15 v3.0（完整源码）

Python 3.9.6 标准库；只读；无网络；表头驱动；单一 canonical；严格列数；重复拒绝；§51.1/§51.2 权威 + §43/§39/§50 派生；状态模型 REQUIRED/SIGNER_ONLY/CONDITIONAL(OPT/PAIR/SEQ_PENDING)/FORBIDDEN；全局属性交叉核验；exit 0/1/2/3；JSON 与人类报告同源。

```python
#!/usr/bin/env python3
# verify_r15 v3.0 — Round 15 checker: unified header mapping, strict cols, dup rejection, global cross-checks
import re, sys, json, hashlib, platform

VERSION='verify_r15 v3.0'
INHERIT={'producer_void':'submit','recovery_void':'recovery_complete'}
ALIAS={'producer':'producer_void','governance':'governance_void'}
COMMON={'registry_id','restore_epoch','protocol_version','body_encoding_version','logical_operation_id'}
SIGNER={'key_id','signer_key_id','issuer_key_id'}
EXCL={'nonce','attempt_id','issued_at','key_id','producer_epoch','lease_id','expected_last_seq','registry_mode_version','producer_version','key_version','grant_version','approval_version'}
NO_INTENT_CATS={'签名者标识','仅签名','TRANSACTION_CAS_INPUT','REGISTRY_AUTHORITATIVE_STATE','TRANSPORT_ONLY'}

def load(p): return open(p,encoding='utf-8').read()
def section(t,a,b):
    if a not in t: raise SystemExit(f'PARSE ERROR: marker missing: {a}')
    if b not in t: raise SystemExit(f'PARSE ERROR: marker missing: {b}')
    return t[t.index(a):t.index(b)]

def norm(s):
    return re.sub(r'\s+','',s).replace('`','').replace('（','(').replace('）',')')

def canonical(h):
    h=norm(h)
    h=re.sub(r'\(.*','',h)
    return h.split('/')[0]

def parse_table(block, ctx, allow=None):
    lines=[l for l in block.splitlines() if l.strip().startswith('|')]
    if not lines: raise SystemExit(f'PARSE ERROR({ctx}): no table')
    def cells(l): return [c.strip() for c in l.strip().strip('|').split('|')]
    header=cells(lines[0])
    if not any(header): raise SystemExit(f'PARSE ERROR({ctx}): empty header')
    hd={}
    for i,h in enumerate(header):
        if h.startswith('-') or set(h)<=set('-:'): continue
        key=canonical(h)
        if allow is not None and key not in allow:
            raise SystemExit(f'PARSE ERROR({ctx}): unknown header: {h}')
        if key in hd: raise SystemExit(f'PARSE ERROR({ctx}): duplicate/colliding header: {h}')
        hd[key]=i
    if not hd: raise SystemExit(f'PARSE ERROR({ctx}): no usable headers')
    rows=[]
    for ln in lines[1:]:
        c=cells(ln)
        if set(''.join(c))<=set('-: '): continue
        if len(c)!=len(header): raise SystemExit(f'PARSE ERROR({ctx}): row {len(c)} cols != header {len(header)}')
        rows.append(c)
    return hd,header,rows

def getc(hd,row,key,ctx,allow_empty=False):
    k=canonical(key)
    if k not in hd: raise SystemExit(f'PARSE ERROR({ctx}): required column missing: {key}')
    i=hd[k]
    if i>=len(row): raise SystemExit(f'PARSE ERROR({ctx}): column index out of range: {key}')
    v=row[i].strip()
    if not v and not allow_empty: raise SystemExit(f'PARSE ERROR({ctx}): empty cell for required column: {key}')
    return v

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

def dup_report(items, sec, op):
    seen={}; dups=[]
    for i,x in enumerate(items):
        if x in seen: dups.append(f'{sec}/{op} duplicate {x} first@index{seen[x]} again@index{i}')
        else: seen[x]=i
    return dups

def build_51_1(t):
    sec=section(t,'### 51.1 全局字段分类','### 51.2')
    hd,header,rows=parse_table(sec,'§51.1',{'字段','语义','类型','进签名','进intent','类别'})
    g={}; seen={}
    for ln,row in enumerate(rows,2):
        for n in re.split(r'/|\s+',getc(hd,row,'字段','§51.1')):
            if not n: continue
            if n in seen: raise SystemExit(f'PARSE ERROR(§51.1): duplicate canonical field {n} line {ln} (prev line {seen[n]})')
            seen[n]=ln
            g[n]={'sem':getc(hd,row,'语义','§51.1'),'type':getc(hd,row,'类型','§51.1'),
                  'sign':getc(hd,row,'进签名','§51.1'),'intent':getc(hd,row,'进intent','§51.1'),
                  'cat':getc(hd,row,'类别','§51.1')}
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
    ops={}; seen={}
    for ln,row in enumerate(rows,2):
        op=getc(hd,row,'operation_type','§51.2')
        if op.startswith('operation'): continue
        if op in seen: raise SystemExit(f'PARSE ERROR(§51.2): duplicate operation {op} line {ln} (prev {seen[op]})')
        seen[op]=ln
        ops[op]={'intent':getc(hd,row,'intent','§51.2'),'onlysig':getc(hd,row,'onlysig','§51.2'),
                  'forbidden':getc(hd,row,'forbidden','§51.2'),'cond':getc(hd,row,'条件','§51.2')}
    if len(ops)!=11: raise SystemExit(f'PARSE ERROR(§51.2): ops={len(ops)}')
    for op in ops:
        ops[op]['intent']=expand(ops[op]['intent'],ops)
        ops[op]['onlysig']=expand(ops[op]['onlysig'],ops)
    return ops

def build_43(t):
    sec=section(t,'## 43. Authoritative Per-Operation Message Schema','## 44. Unified Immutable Operation Result')
    ops={}; seen={}
    for m in re.finditer(r'### 43\.\d+ ([\w ]+)', sec):
        name=m.group(1).split()[0]
        if name in seen: raise SystemExit(f'PARSE ERROR(§43): duplicate operation {name}')
        seen[name]=1
        sub=sec[m.end():]
        nxt=re.search(r'### 43\.\d+', sub)
        sub=sub[:nxt.start()] if nxt else sub
        # header-driven: each sub-table has 项/定义 columns
        hd,header,rows=parse_table(sub,'§43.'+name,{'项','定义'})
        I,O,F,cond=[],[],[],''
        for row in rows:
            label=getc(hd,row,'项','§43.'+name)
            val=getc(hd,row,'定义','§43.'+name)
            if 'intent' in label and '仅' not in label:
                I += [x for x in re.split(r'[,、;；]',val) if x.strip() and not x.strip().endswith('?')]
            elif '必填' in label and '仅签名' in label:
                O += [x for x in re.split(r'[,、;；]',val) if x.strip()]
            elif '禁止' in label:
                F += [x for x in re.split(r'[,、;；]',val) if x.strip()]
            elif '条件' in label:
                cond=val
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
    ops={}; seen={}
    for ln,row in enumerate(rows,2):
        name=getc(hd,row,'操作','§39.1').strip('`').split('/')[0].strip()
        name=ALIAS.get(name,name)
        if name in seen: raise SystemExit(f'PARSE ERROR(§39.1): duplicate operation {name} line {ln}')
        seen[name]=ln
        if name not in ops: ops[name]={'req':[],'opt':[]}
        cell=getc(hd,row,'不可变业务意图字段','§39.1')
        for token in re.split(r'[,、;；]',cell):
            token=token.strip()
            if not token: continue
            if token.endswith('?'): ops[name]['opt'].append(token[:-1])
            else: ops[name]['req'].append(token)
    return ops

def build_50(t):
    s1=section(t,'### 50.1 字段分类','### 50.2')
    hd,header,rows=parse_table(s1,'§50.1',{'字段','进签名','进intent','类别','说明'})
    g={}; seen={}
    for ln,row in enumerate(rows,2):
        for n in re.split(r'/|\s+',getc(hd,row,'字段','§50.1')):
            if not n: continue
            if n in seen: raise SystemExit(f'PARSE ERROR(§50.1): duplicate canonical field {n} line {ln}')
            seen[n]=ln
            g[n]={'sign':getc(hd,row,'进签名','§50.1'),'intent':getc(hd,row,'进intent','§50.1'),'cat':getc(hd,row,'类别','§50.1')}
    s2=section(t,'### 50.2 逐操作一致性','校验方式：')
    hd2,header2,rows2=parse_table(s2,'§50.2',{'operation_type','签名独有','intent特有','一致性'})
    ops={}; seen2={}
    for ln,row in enumerate(rows2,2):
        op=getc(hd2,row,'operation_type','§50.2')
        if op.startswith('operation'): continue
        if op in seen2: raise SystemExit(f'PARSE ERROR(§50.2): duplicate operation {op} line {ln}')
        seen2[op]=ln
        ops[op]={'onlysig':getc(hd2,row,'签名独有','§50.2')}
    return g,ops

def model(t):
    return {'g51_1':build_51_1(t),'exp':build_51_2(t),'p43':build_43(t),'p39':build_39(t),'g50':build_50(t)[0],'o50':build_50(t)[1]}

def reorder_text(t, mode='std'):
    def perm_block(block, order):
        lines=[l for l in block.splitlines() if l.strip().startswith('|')]
        out=[]
        for l in lines:
            parts=[c.strip() for c in l.strip().strip('|').split('|')]
            if set(''.join(parts))<=set('-: '): out.append(l); continue
            out.append('| '+' | '.join(parts[i] for i in order)+' |')
        return '\n'.join(out)
    a=t.index('### 51.2 逐操作权威矩阵'); b=t.index('一致性 Gate：')
    blk=t[a:b]; lines=blk.splitlines()
    body=perm_block('\n'.join(lines[2:]),[0,4,3,2,1])
    t=t[:a]+lines[0].replace('| operation_type | intent | onlysig | forbidden | 条件 |','| operation_type | 条件 | forbidden | onlysig | intent |')+'\n'+lines[1]+'\n'+body+t[b:]
    a=t.index('### 50.1 字段分类'); b=t.index('### 50.2')
    blk=t[a:b]; lines=blk.splitlines()
    body=perm_block('\n'.join(lines[2:]),[0,3,1,2,4])
    t=t[:a]+lines[0].replace('| 字段 | 进签名 | 进 intent/hash | 类别 | 说明 |','| 字段 | 类别 | 进签名 | 进 intent/hash | 说明 |')+'\n'+lines[1]+'\n'+body+t[b:]
    if mode=='43swap':
        # 仅交换 §43 各子表中“定义”列与“项”列的列顺序（表头行保持不动）
        heads=[m for m in re.finditer(r'### 43\.\d+ [\w ]+', t)]
        bounds=[(m.start(), m.end()) for m in heads]+[(len(t),len(t))]
        for k in range(len(heads)):
            start=bounds[k][1]
            end=bounds[k+1][0]
            seg=t[start:end]
            out=[]
            for l in seg.splitlines():
                if l.strip().startswith('|'):
                    parts=[c.strip() for c in l.strip().strip('|').split('|')]
                    if set(''.join(parts))<=set('-: '):
                        out.append(l); continue
                    if len(parts)==2 and not any(p.startswith('-') for p in parts):
                        # 数据行：交换两列；表头行以“项/定义”识别并保持原位
                        out.append('| '+parts[1]+' | '+parts[0]+' |')
                    else:
                        out.append(l)
                else:
                    out.append(l)
            t=t[:start]+'\n'.join(out)+t[end:]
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
     'N01_s511_sign':('| nonce | 防重放 | 128-bit hex | 是 | 否 | TRANSPORT_ONLY |','| nonce | 防重放 | 128-bit hex | 否 | 否 | TRANSPORT_ONLY |'),
     'N02_s501_sign':('| nonce | 是 | 否 | TRANSPORT_ONLY | 防重放 |','| nonce | 否 | 否 | TRANSPORT_ONLY | 防重放 |'),
     'N03_s511_intent':('| restore_epoch | 恢复代际 | 非负整数字符串 | 是 | 是 | SIGNED_INTENT |','| restore_epoch | 恢复代际 | 非负整数字符串 | 是 | 否 | SIGNED_INTENT |'),
     'N04_s501_intent':('| restore_epoch | 是 | 是 | SIGNED_INTENT | 恢复代际绑定 |','| restore_epoch | 是 | 否 | SIGNED_INTENT | 恢复代际绑定 |'),
     'N05_s512_signer':('| submit | registry_id, restore_epoch','| submit | key_id, registry_id, restore_epoch'),
     'N06_global_intent':('| evidence_hash | 证据摘要 | 64 hex | 是 | 是（适用时，条件） | SIGNED_INTENT |','| evidence_hash | 证据摘要 | 64 hex | 是 | 否 | SIGNED_INTENT |'),
     'N07_derived_only':('| lease | registry_id, restore_epoch, producer_id, protocol_version, body_encoding_version, logical_operation_id | key_id, known_epoch, last_terminal_seq, nonce | producer_seq, event_id, terminal | NONE |',
                        '| lease | registry_id, restore_epoch, producer_id, protocol_version, body_encoding_version, logical_operation_id | key_id, nonce | producer_seq, event_id, terminal, known_epoch, last_terminal_seq | NONE |'),
     'N08_extra_col':('| lease | registry_id, restore_epoch, producer_id, protocol_version, body_encoding_version, logical_operation_id | key_id, known_epoch, last_terminal_seq, nonce | producer_seq, event_id, terminal | NONE |',
                      '| lease | registry_id, restore_epoch, producer_id, protocol_version, body_encoding_version, logical_operation_id | key_id, known_epoch, last_terminal_seq, nonce | producer_seq, event_id, terminal | NONE | extra |'),
     'N09_dup_op':('| submit | registry_id, restore_epoch','| submit | registry_id, restore_epoch\n| submit | registry_id, restore_epoch'),
     'N10_dup_canonical':('| nonce | 防重放 | 128-bit hex | 是 | 否 | TRANSPORT_ONLY |','| nonce | 防重放 | 128-bit hex | 是 | 否 | TRANSPORT_ONLY |\n| nonce | 防重放 | 128-bit hex | 是 | 否 | TRANSPORT_ONLY |'),
     'N11_header_collision':('| operation_type | intent | onlysig | forbidden | 条件 |','| operation_type | intent | intent/hash | forbidden | 条件 |'),
    }
    if inj=='POSITIVE_reorder': inj='POSITIVE_reorder_std'
    if inj and inj.startswith('POSITIVE'):
        mode='43swap' if '43' in inj else 'std'
        try: t=reorder_text(t,mode)
        except SystemExit as e: print(f'[{label}] PARSE ERROR: {e}'); return 2
        inj=None
    if inj:
        a,b=injs[inj]
        if a not in t: print(f'[{label}] ANCHOR NOT FOUND: {inj[:20]}'); return 3
        t=t.replace(a,b,1)
    diffs=[]
    try:
        M=model(t)
    except SystemExit as e:
        print(f'[{label}] PARSE ERROR: {e}'); return 2
    g51_1=M['g51_1']; exp=M['exp']; p43=M['p43']; p39=M['p39']; g50=M['g50']; o50=M['o50']
    # dup reports
    for op,e in exp.items():
        diffs+=dup_report(toks_ordered(e['intent']),'§51.2',op+'/intent')
        diffs+=dup_report(toks_ordered(e['onlysig']),'§51.2',op+'/onlysig')
    for op,v in p43.items():
        diffs+=dup_report(toks_ordered(' '.join(v['intent'])),'§43',op+'/intent')
        diffs+=dup_report(toks_ordered(' '.join(v['onlysig'])),'§43',op+'/onlysig')
    # §50.1 vs §51.1 (identity + sign/intent/cat attributes)
    for n in g50:
        if n not in g51_1: diffs.append(('§50.1','多字段: '+n))
    for n in g51_1:
        if n not in g50: diffs.append(('§50.1','漏字段: '+n))
        else:
            a=g51_1[n]; b=g50[n]
            def normcat(x):
                parts=[]
                for p in re.split(r'/|\s+',x):
                    p=re.sub(r'[（(].*','',p)
                    if p: parts.append(p)
                return frozenset(parts)
            if normcat(a['cat'])!=normcat(b['cat']): diffs.append(('§50.1','类别错误: '+n))
            if canonical(a['sign'])!=canonical(b['sign']): diffs.append(('§50.1','签名属性错误: '+n+' §51='+a['sign']+' §50='+b['sign']))
            if canonical(a['intent'])!=canonical(b['intent']): diffs.append(('§50.1','intent属性错误: '+n+' §51='+a['intent']+' §50='+b['intent']))
    # per-op + global cross-check
    for op,e in exp.items():
        req=set(toks_ordered(e['intent']))|COMMON
        osig=set(toks_ordered(e['onlysig']))
        forb=set(toks_ordered(e['forbidden']))
        cond=cond_entries(e['cond'])
        explicit=set(toks_ordered(e['intent']))
        if COMMON-explicit: diffs.append(('§51.2/'+op,'公共字段未显式列出: '+','.join(sorted(COMMON-explicit))))
        if SIGNER & (req-COMMON): diffs.append(('§51.2/'+op,'签名者标识进入 intent'))
        if EXCL & (req-COMMON): diffs.append(('§51.2/'+op,'排除字段进入 intent'))
        if req & forb: diffs.append(('§51.2/'+op,'字段同时在 intent 与 forbidden: '+','.join(sorted(req&forb))))
        if osig & req: diffs.append(('§51.2/'+op,'字段同时在 intent 与 onlysig'))
        # global attribute cross-check
        for f in req:
            if f in g51_1:
                g=g51_1[f]
                if canonical(g['sign'])!='是': diffs.append(('global/'+op,f+' 进intent 但 §51.1 进签名='+g['sign']))
                ic=canonical(g['intent'])
                if ic=='否': diffs.append(('global/'+op,f+' 进intent 但 §51.1 intent=否'))
                if normcat_cat(g['cat']) & NO_INTENT_CATS: diffs.append(('global/'+op,f+' intent 但类别不允许 intent: '+g['cat']))
            else:
                diffs.append(('global/'+op,'字段不在 §51.1: '+f))
        for f in osig:
            if f in g51_1:
                if canonical(g51_1[f]['sign']) not in ('是','是(可选)'): diffs.append(('global/'+op,f+' 仅签名但 §51.1 进签名='+g51_1[f]['sign']))
            else:
                diffs.append(('global/'+op,'onlysig 字段不在 §51.1: '+f))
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
            if c43!=cond: diffs.append(('§43/'+op,'条件表达式差异'))
        else:
            diffs.append(('§43','缺少操作 '+op))
        if op in p39:
            pi=set(toks_ordered(' '.join(p39[op]['req']))); po=set(toks_ordered(' '.join(p39[op]['opt'])))
            ei=req-COMMON
            if pi-ei: diffs.append(('§39/'+op,'required 多余: '+','.join(sorted(pi-ei))))
            if ei-pi: diffs.append(('§39/'+op,'required 缺失: '+','.join(sorted(ei-pi))))
            condfields=set(k for k in cond if k!='SEQ_PENDING')
            if po-condfields: diffs.append(('§39/'+op,'optional 无对应条件: '+','.join(sorted(po-condfields))))
            if condfields-po: diffs.append(('§39/'+op,'条件字段在 §39 缺失 OPTIONAL: '+','.join(sorted(condfields-po))))
        else:
            diffs.append(('§39','缺少操作 '+op))
        if op in o50:
            so=set(toks_ordered(o50[op]['onlysig']))
            if so-osig: diffs.append(('§50.2/'+op,'签名独有多余: '+','.join(sorted(so-osig))))
            if osig-so: diffs.append(('§50.2/'+op,'签名独有缺失: '+','.join(sorted(osig-so))))
        else:
            diffs.append(('§50.2','缺少操作 '+op))
    if set(p43)!=set(exp): diffs.append(('ops','§43 集合差异'))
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

def normcat_cat(x):
    parts=[]
    for p in re.split(r'/|\s+',x):
        p=re.sub(r'[（(].*','',p)
        if p: parts.append(p)
    return frozenset(parts)

if __name__=='__main__':
    adr=sys.argv[1]; inj=sys.argv[2] if len(sys.argv)>2 else None
    rc=check(load(adr), inj or 'BASELINE', inj)
    print(f'EXIT={rc}')
    sys.exit(rc)

```

## 3. 测试矩阵实测（本机，2026-12-13）

输入 ADR SHA-256：4ef76d67644346f71984c616fa9e4db07c9137e16a5c28402265692f5b92bbe4；Python 3.9.6。

| 组 | 数量 | 预期 | 实测 |
|---|---|---|---|
| BASELINE | 1 | exit 0，differences=0 | ✅ exit 0 |
| POSITIVE_reorder_std（§51.2+§50.1 列序置换） | 1 | exit 0 语义一致 | ✅ exit 0 |
| POSITIVE_reorder43（§43 项/定义列序置换） | 1 | exit 0 语义一致 | ✅ exit 0 |
| Round13 原 16 项注入 | 16 | exit 1 | ✅ 全部 1 |
| Round14 原 9 项状态/条件注入 | 9 | exit 1 | ✅ 全部 1 |
| Round14 原 5 项表头负测试 | 5 | exit 2 | ✅ 全部 2 |
| Round15 新增负注入 N01-N07（全局属性/派生变更） | 7 | exit 1 | ✅ 全部 1 |
| Round15 新增结构负测试 N08-N11（多列/重复 op/重复字段/表头冲突） | 4 | exit 2 | ✅ 全部 2 |
| 合计 | 44 | — | 全部符合预期 |

## 4. 红队审查（Round 15）

尝试：规范化前后身份变化、空串掩盖缺失、字典覆盖、全局属性丢弃、派生互洽但与权威冲突、注入被其他错误抢先触发、解析器与测试不同路径、解析失败算 PASS。
发现并修复：§43 CAS 行被“仅签名”分类误吸（grant_version/expected_last_seq）→ 分类条件改为“必填+仅签名”；reorder43 实现按段重写（避免 finditer 惰性迭代与就地修改的位置漂移）；规范化碰撞（intent vs intent/hash）改为报错而非覆盖。
残余限制（如实）：§41.2 自然语言条件仅以 PAIR 令牌核对；SQLite 运行时行为全部 SPECIFICATION_REVIEW_ONLY，未执行。

## 5. 全文一致性检查

§21/§38.2/§38.7/§38.8/§39/§43/§46.1/§50.1/§50.2/§51.1/§51.2/§52：权威层级未变（§51 唯一来源，§43/§39/§50 派生）；条件令牌一致；签名归属与继承一致；§46.1 保留 “Recommended implementation order — not a normative constraint”；SQLite DDL 方案未变；无 SPEC GAP 新增。

## 6. 未解决问题

Human Decision：普通 Producer VOID burn、VOID 独立权限、Recovery Authority、restore_epoch 外部锚、T1/T2/T3 时间基准。
External Validation（B-1）：SQLite 内联复合 FK + DEFERRABLE 行为、触发器/REPLACE/recursive_triggers/authorizer、WAL/多进程/文件权限、F1/F3 fencing、DDL 实际执行、logical_op_key 编码不变量。
残余风险：§46.6 时序侧信道、完全克隆、一致回滚、跨 Registry 双写、目标 D、审计可用性、CEB-1 迁移、operation_result 权限策略。

## 7. 授权遵循与最终状态

- 只修改两份授权文件；脚本经 /tmp 载体运行；未执行 PoC/DB 写入/迁移/恢复/WAL/多进程/fencing/旧 FD 实验；未执行 Git 工作区操作。
- ROUND_15_SELF_REVIEW_PASS + BLOCKED_BY_HUMAN_DECISION + PENDING_EXTERNAL_VALIDATION。
- **ADR State**: DRAFT；**Technical Review**: PENDING_CHATGPT_ROUND_15_REVIEW；**ADR Acceptance**: NOT ACCEPTED；**Implementation Authorization**: NOT GRANTED；**B-1/B-2**: BLOCKING；**C2-F**: NOT APPROVED；**PoC-1B**: NOT AUTHORIZED。

**结束。**
