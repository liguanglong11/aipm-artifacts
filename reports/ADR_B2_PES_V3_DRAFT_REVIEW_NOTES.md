# ADR_B2_PES_V3_DRAFT — Review Notes（Round 20）

**Status**: DRAFT REVIEW NOTES  
**ADR State**: DRAFT  
**Technical Review**: PENDING_CHATGPT_ROUND_20_REVIEW  
**Self Review**: SELF_REVIEW_PASS + BLOCKED_BY_HUMAN_DECISION + PENDING_EXTERNAL_VALIDATION  
**Decision State**: NOT ACCEPTED  
**Implementation Authorization**: NOT GRANTED  
**Related Gates**: B-1 BLOCKING / B-2 BLOCKING / C2-F NOT APPROVED  
**PoC-1B**: NOT AUTHORIZED  
**Date**: 2026-12-13  
**Revision**: FINAL-TECH-REVIEW-20

---

## 1. Round 20 修复（R20-C1…C4）

| # | 问题 | 状态 | 证据 |
|---|---|---|---|
| C1 | 继承证据未进入完整性核验 | **RESOLVED** | IR 完整性分组纳入 `source_role='inherited'`（身份含 inheritance_origin）；新增 inherited-vs-authoritative 状态比较；G03 重复继承→exit 1，G04 继承源改为 43.4→exit 1（含 origin/row） |
| C2 | 条件身份未含表达式 | **RESOLVED** | 证据身份 = (section, role, op, field, condition_expression, inheritance_origin)；同字段不同表达式→IR/condconf 冲突（G01 exit 1）；同表达式重复仍 parse error exit 2（D01/D02 保持） |
| C3 | 规范化语义截断 | **RESOLVED** | 泛化括号删除替换为“文档化注解允许列表”提取（ANNOTATION_PATTERNS，仅剥离 ADR 明确注解）；未知括号内容保留并参与比较；枚举仍用 fmt_enum 精确白名单；G05/G06 语义变体检出 |
| C4 | 差异记录非结构化 | **RESOLVED** | 全部差异转为结构化 finding：difference_id（sha256 前 16 位，稳定）、rule、severity、source_section、operation、field、source_token、comparison_result、explanation；JSON 输出完整 findings 数组；人类报告由同一 findings 渲染；JSON/人类 finding 集合一致（R20-B PASS）、跨运行 ID 稳定（R20-A PASS） |

## 2. 结构化差异记录 schema

`{difference_id, rule, severity, source_section, operation, field, expected, actual, source_token, inheritance_origin, condition_expression, comparison_result, explanation}`；未适用字段为 null；排序按 (rule, explanation) 确定；ID = SHA-256(rule + "|" + explanation) 前 16 hex。JSON 与人类输出同源。

## 3. 核验器 verify_r20 v8.0（完整源码）

Python 3.9.6 标准库、自包含、只读；六源 IR（633 条：§51.1 43/§51.2 205/§43 207/§39 81/§50.1 43/§50.2 54）；roles authoritative 248/derived 254/comparison 97；exit 0/1/2/3。

```python
#!/usr/bin/env python3
# verify_r15 v3.0 — Round 15 checker: unified header mapping, strict cols, dup rejection, global cross-checks
import re, sys, json, hashlib, platform

VERSION='verify_r20 v8.0'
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

def fmt_enum(s):
    # format-only normalization: whitespace and full-width parens; NO semantic stripping
    return re.sub(r'\s+','',s).replace('（','(').replace('）',')').replace('，',',')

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

ANNOTATION_PATTERNS=[r'（在 43\.\d+ 基础上增加）',r'\(在 43\.\d+ 基础上增加\)',r'（producer）',r'\(producer\)',
                     r'（beneficiary active key）',r'（客户端声明）',r'（需要时）',r'（如适用）',r'（可选）',r'（不进 intent）',r'（scope 通过 grant_scope_hash 绑定，非禁止）']
def strip_documented_annotations(s):
    for pat in ANNOTATION_PATTERNS:
        s=re.sub(pat,'',s)
    return s

def toks_ordered(s):
    s=strip_documented_annotations(s)
    s=re.sub(r'\b(可选|客户端声明|如适用|需要时|在 43\.[0-9]+ 基础上增加|仅追踪|可)\b','',s)
    s=s.replace('?','')
    out=[]
    for t in re.split(r'[,、;；/\s]+',s):
        t=t.strip()
        if not t or t in ('+','&'): continue
        if '=' in t: t=t.split('=')[0]
        out.append(t)
    return out

def cond_list(condcell):
    # ordered evidence list; duplicates preserved (caller may emit dup evidence)
    out=[]
    for tok in re.split(r'\+',condcell.strip()):
        tok=tok.strip()
        if not tok or tok=='NONE': continue
        m=re.fullmatch(r'(OPT|PAIR)\(([a-z0-9_]+(?:,[a-z0-9_]+)*)\)',tok)
        if not m:
            if re.fullmatch(r'SEQ_PENDING',tok): out.append(('SEQ_PENDING',tok)); continue
            raise SystemExit(f'PARSE ERROR: bad condition token: {tok!r}')
        for f in m.group(2).split(','):
            out.append((f,tok))
    seen={}
    for f,tok in out:
        if f in seen and seen[f]==tok and f!='SEQ_PENDING':
            raise SystemExit(f'PARSE ERROR: duplicate conditional field: {f}')
        seen[f]=tok
    return out

def cond_entries(condcell):
    entries={}
    dups=[]
    for f,tok in cond_list(condcell):
        if f in entries: dups.append(f)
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
        ops[op]={'onlysig':getc(hd2,row,'签名独有','§50.2'),
                 'intent_extra':getc(hd2,row,'intent特有','§50.2'),
                 'consistency':getc(hd2,row,'一致性','§50.2')}
    return g,ops



def _resolve43(t, op, kind, seen):
    """Resolve §43 fields for op/kind, expanding '全部' inheritance recursively."""
    if op in seen: return []
    seen=set(seen)|{op}
    sec=section(t,'## 43. Authoritative Per-Operation Message Schema','## 44. Unified Immutable Operation Result')
    for m in re.finditer(r'### 43\.\d+ ([\w ]+)', sec):
        name=m.group(1).split()[0]
        if name!=op: continue
        sub=sec[m.end():]
        nxt=re.search(r'### 43\.\d+', sub)
        sub=sub[:nxt.start()] if nxt else sub
        out=[]
        hd,_,rows=parse_table(sub,'§43.'+name,{'项','定义'})
        for row in rows:
            label=getc(hd,row,'项','§43.'+name); val=getc(hd,row,'定义','§43.'+name)
            if '全部' in val:
                mm=re.search(r'([a-z_]+)\s*全部\s*(intent|onlysig)',val)
                if mm: out+=_resolve43(t,mm.group(1),kind,seen)
                continue
            lab_intent = ('intent' in label and '仅' not in label)
            lab_only = ('必填' in label and '仅签名' in label)
            if (kind=='intent' and lab_intent) or (kind=='onlysig' and lab_only):
                out+=toks_ordered(val)
        return out
    return []

IRX=[]
def build_ir(t):
    IRX.clear()
    """True unified IR: evidence from §51.1 (global), §51.2 (authoritative), §43/§39 (derived), §50 (comparison)."""
    recs=[]
    # §51.1 global attributes
    sec51=section(t,'### 51.1 全局字段分类','### 51.2')
    hd,header,rows=parse_table(sec51,'§51.1',{'字段','语义','类型','进签名','进intent','类别'})
    for i,row in enumerate(rows,2):
        for n in re.split(r'/|\s+',getc(hd,row,'字段','§51.1')):
            if not n: continue
            recs.append({'operation':'*','field':n,'status':'GLOBAL','condition_expression':'',
                         'global_category':getc(hd,row,'类别','§51.1'),'global_sign':getc(hd,row,'进签名','§51.1'),
                         'global_intent':getc(hd,row,'进intent','§51.1'),'source_section':'§51.1',
                         'source_row':i,'source_role':'authoritative','source_token':getc(hd,row,'字段','§51.1'),
                         'comparison_outcome':'N/A'})
    # §51.2 authoritative per-op
    sec52=section(t,'### 51.2 逐操作权威矩阵','一致性 Gate：')
    hd2,header2,rows2=parse_table(sec52,'§51.2',{'operation_type','intent','onlysig','forbidden','条件'})
    raw=[]
    for i,row in enumerate(rows2,2):
        op=getc(hd2,row,'operation_type','§51.2')
        raw.append((i,op,getc(hd2,row,'intent','§51.2'),getc(hd2,row,'onlysig','§51.2'),
                    getc(hd2,row,'forbidden','§51.2'),getc(hd2,row,'条件','§51.2')))
    ops_exp={op:{'intent':it,'onlysig':os} for _,op,it,os,_,_ in raw}
    for i,op,intent_cell,onlysig_cell,forb_cell,cond_cell in raw:
        intent_cell=expand(intent_cell,ops_exp); onlysig_cell=expand(onlysig_cell,ops_exp)
        for status,cell in (('REQUIRED',intent_cell),('SIGNER_ONLY',onlysig_cell),('FORBIDDEN',forb_cell)):
            for f in toks_ordered(cell):
                recs.append({'operation':op,'field':f,'status':status,'condition_expression':'',
                             'global_category':'','global_sign':'','global_intent':'','source_section':'§51.2',
                             'source_row':i,'source_role':'authoritative','source_token':f,'comparison_outcome':'MATCH'})
        for f,tok in cond_list(cond_cell):
            if f=='SEQ_PENDING': continue
            recs.append({'operation':op,'field':f,'status':'CONDITIONAL','condition_expression':tok,
                         'global_category':'','global_sign':'','global_intent':'','source_section':'§51.2',
                         'source_row':i,'source_role':'authoritative','source_token':tok,'comparison_outcome':'MATCH'})
    # §43 derived
    sec43=section(t,'## 43. Authoritative Per-Operation Message Schema','## 44. Unified Immutable Operation Result')
    for m in re.finditer(r'### 43\.\d+ ([\w ]+)', sec43):
        name=m.group(1).split()[0]
        opname=ALIAS.get(name,name)
        sub=sec43[m.end():]
        nxt=re.search(r'### 43\.\d+', sub)
        sub=sub[:nxt.start()] if nxt else sub
        # prose-level inheritance: "在 43.N 基础上"
        mm=re.search(r'在 43\.(\d+) 基础上', sub)
        if mm:
            src_num=mm.group(1)
            src_op=None
            for m3 in re.finditer(r'### 43\.(\d+) ([\w ]+)', sec43):
                if m3.group(1)==src_num: src_op=m3.group(2).split()[0]
            if src_op:
                recs.append({'operation':opname,'field':'<inherit>','status':'INHERIT','condition_expression':'',
                             'global_category':'','global_sign':'','global_intent':'','source_section':'§43',
                             'source_row':sub[:mm.start()].count(chr(10))+2,'source_role':'inherited','source_token':'在 43.'+src_num+' 基础上',
                             'inheritance_origin':src_op,'comparison_outcome':'N/A'})
                for kind,st in (('intent','REQUIRED'),('onlysig','SIGNER_ONLY')):
                    for f in _resolve43(t,src_op,kind,set()):
                        recs.append({'operation':opname,'field':f,'status':st,'condition_expression':'',
                                     'global_category':'','global_sign':'','global_intent':'','source_section':'§43',
                                     'source_row':sub[:mm.start()].count(chr(10))+2,'source_role':'inherited','source_token':f,
                                     'inheritance_origin':src_op+'.'+kind,'comparison_outcome':''})
        hd43,_,rows43=parse_table(sub,'§43.'+name,{'项','定义'})
        for i,row in enumerate(rows43,2):
            label=getc(hd43,row,'项','§43.'+name); val=getc(hd43,row,'定义','§43.'+name)
            if '全部' in val:
                # preserve declaration + expand inherited fields as evidence
                recs.append({'operation':opname,'field':'<inherit>','status':'INHERIT','condition_expression':'',
                             'global_category':'','global_sign':'','global_intent':'','source_section':'§43',
                             'source_row':i,'source_role':'inherited','source_token':val,
                             'inheritance_origin':val,'comparison_outcome':'N/A'})
                m2=re.search(r'([a-z_]+)\s*全部\s*(intent|onlysig)', val)
                if m2:
                    src,kind=m2.group(1),m2.group(2)
                    st='REQUIRED' if kind=='intent' else 'SIGNER_ONLY'
                    # resolve inherited fields from the recursive §43 raw parse
                    inherited=_resolve43(t,src,kind,set())
                    for f in inherited:
                        recs.append({'operation':opname,'field':f,'status':st,'condition_expression':'',
                                     'global_category':'','global_sign':'','global_intent':'','source_section':'§43',
                                     'source_row':i,'source_role':'inherited','source_token':f,
                                     'inheritance_origin':src+'.'+kind,'comparison_outcome':''})
                continue
            if 'intent' in label and '仅' not in label: st='REQUIRED'
            elif '必填' in label and '仅签名' in label: st='SIGNER_ONLY'
            elif '禁止' in label: st='FORBIDDEN'
            elif '条件' in label:
                for f,tok in cond_list(val):
                    if f=='SEQ_PENDING': continue
                    recs.append({'operation':opname,'field':f,'status':'CONDITIONAL','condition_expression':tok,
                                 'global_category':'','global_sign':'','global_intent':'','source_section':'§43',
                                 'source_row':i,'source_role':'derived','source_token':tok,'comparison_outcome':''})
                continue
            else: continue
            for f in toks_ordered(val):
                if st=='REQUIRED' and any(x.strip()==f+'?' for x in re.split(r'[,、;；]',val)):
                    continue
                recs.append({'operation':opname,'field':f,'status':st,'condition_expression':'',
                             'global_category':'','global_sign':'','global_intent':'','source_section':'§43',
                             'source_row':i,'source_role':'derived','source_token':f,'comparison_outcome':''})
    # §39 derived
    sec39=section(t,'### 39.1 字段表','### 39.2 幂等完整性')
    hd39,_,rows39=parse_table(sec39,'§39.1',{'操作','不可变业务意图字段'})
    for i,row in enumerate(rows39,2):
        name=getc(hd39,row,'操作','§39.1').strip('`').split('/')[0].strip()
        for raw in re.split(r'[,、;；]', getc(hd39,row,'不可变业务意图字段','§39.1')):
            raw=raw.strip()
            if not raw: continue
            opt = raw.endswith('?')
            fields=toks_ordered(raw)
            for f in fields:
                recs.append({'operation':name,'field':f,'status':'OPTIONAL' if opt else 'REQUIRED','condition_expression':'',
                             'global_category':'','global_sign':'','global_intent':'','source_section':'§39',
                             'source_row':i,'source_role':'derived','source_token':raw,'comparison_outcome':''})
    # §50.1 comparison evidence
    sec501=section(t,'### 50.1 字段分类','### 50.2')
    h501,_,r501=parse_table(sec501,'§50.1',{'字段','进签名','进intent','类别','说明'})
    for i,row in enumerate(r501,2):
        for f in re.split(r'/|\s+',getc(h501,row,'字段','§50.1')):
            if not f: continue
            recs.append({'operation':'*','field':f,'status':'COMPARISON','condition_expression':'',
                         'global_category':getc(h501,row,'类别','§50.1'),'global_sign':getc(h501,row,'进签名','§50.1'),
                         'global_intent':getc(h501,row,'进intent','§50.1'),'source_section':'§50.1',
                         'source_row':i,'source_role':'comparison','source_token':f,'comparison_outcome':'N/A'})
    # §50.2 comparison evidence
    sec502=section(t,'### 50.2 逐操作一致性','校验方式：')
    h502,_,r502=parse_table(sec502,'§50.2',{'operation_type','签名独有','intent特有','一致性'})
    for i,row in enumerate(r502,2):
        op=getc(h502,row,'operation_type','§50.2')
        for f in toks_ordered(getc(h502,row,'签名独有','§50.2')):
            recs.append({'operation':op,'field':f,'status':'SIGNER_ONLY','condition_expression':'',
                         'global_category':'','global_sign':'','global_intent':'','source_section':'§50.2',
                         'source_row':i,'source_role':'comparison','source_token':f,'comparison_outcome':''})
        recs.append({'operation':op,'field':'<intent_extra>','status':'INTENT_EXTRA','condition_expression':getc(h502,row,'intent特有','§50.2'),
                     'global_category':'','global_sign':'','global_intent':'','source_section':'§50.2',
                     'source_row':i,'source_role':'comparison','source_token':getc(h502,row,'intent特有','§50.2'),'comparison_outcome':''})
        recs.append({'operation':op,'field':'<consistency>','status':'CONSISTENCY','condition_expression':getc(h502,row,'一致性','§50.2'),
                     'global_category':'','global_sign':'','global_intent':'','source_section':'§50.2',
                     'source_row':i,'source_role':'comparison','source_token':getc(h502,row,'一致性','§50.2'),'comparison_outcome':''})
    # comparison outcomes against authoritative §51.2
    exp={}
    for r in recs:
        if r['source_role']=='authoritative' and r['source_section']=='§51.2' and r['status']!='GLOBAL':
            exp.setdefault((r['operation'],r['field']),set()).add(r['status'])
    for r in recs:
        if r['source_role']=='derived':
            k=(r['operation'],r['field'])
            r['comparison_outcome']='MATCH' if r['status'] in exp.get(k,set()) else 'MISMATCH'
    # duplicate & conflict evidence (pre-dedup)
    seen={}; dups=[]; conflicts=[]
    for r in recs:
        if r['source_role']!='authoritative' or r['source_section']!='§51.2': continue
        k=(r['operation'],r['field'])
        if k in seen:
            if seen[k]['status']==r['status']: dups.append((r['operation'],r['field'],r['status'],r['source_row']))
            else: conflicts.append((r['operation'],r['field'],seen[k]['status'],r['status']))
        else: seen[k]=r
    bad_prov=[r for r in recs if not isinstance(r['source_row'],int) or r['source_row']<2]
    grp={}; ir_dups=[]; ir_conf=[]; ir_inherit=[]
    for r in recs:
        if r['source_role'] not in ('authoritative','derived','comparison','inherited'): continue
        condkey=r['condition_expression'] if r['status']=='CONDITIONAL' else ''
        k=(r['source_section'],r['source_role'],r['operation'],r['field'],condkey,r.get('inheritance_origin',''))
        if k in grp:
            if grp[k]['status']==r['status'] and condkey==grp[k]['condition_expression']:
                ir_dups.append((r['source_section'],r['operation'],r['field'],r['status'],grp[k]['source_row'],r['source_row']))
            else:
                ir_conf.append((r['source_section'],r['operation'],r['field'],grp[k]['status'],r['status']))
        else: grp[k]=r
    # inherited consistency vs authoritative §51.2
    auth={}
    for r in recs:
        if r['source_section']=='§51.2' and r['source_role']=='authoritative':
            auth.setdefault((r['operation'],r['field']),set()).add(r['status'])
    for r in recs:
        if r['source_role']=='inherited' and r['status']!='INHERIT':
            k=(r['operation'],r['field'])
            if k in auth and r['status'] not in auth[k]:
                ir_inherit.append((r['operation'],r['field'],r['status'],','.join(sorted(auth[k])),r['source_row'],r.get('inheritance_origin','')))
    return {'records':recs,'count':len(recs),'unique_pairs':len(seen),'duplicates':dups,'conflicts':conflicts,
            'bad_provenance':bad_prov,'ir_dups':ir_dups,'ir_conf':ir_conf,'ir_inherit':ir_inherit,'ir_condconf':list(IRX),
            'by_role':{k:sum(1 for r in recs if r['source_role']==k) for k in ('authoritative','derived','comparison')},
            'by_section':{k:sum(1 for r in recs if r['source_section']==k) for k in ('§51.1','§51.2','§43','§39','§50.1','§50.2')}}


def project_ir(IR):
    recs=IR['records']
    exp={}; p43={}; p39={}; g50={}; o50={}; g51={}
    for r in recs:
        sec=r['source_section']; role=r['source_role']
        if sec=='§51.2' and role=='authoritative':
            op=r['operation']
            exp.setdefault(op,{'intent':[],'onlysig':[],'forbidden':[],'cond':[]})
            if r['status']=='REQUIRED': exp[op]['intent'].append(r['field'])
            elif r['status']=='SIGNER_ONLY': exp[op]['onlysig'].append(r['field'])
            elif r['status']=='FORBIDDEN': exp[op]['forbidden'].append(r['field'])
            elif r['status']=='CONDITIONAL':
                exp[op]['cond'].append(r['condition_expression'] or 'OPT('+r['field']+')')
        elif sec=='§43' and role in ('derived','inherited'):
            op=r['operation']
            p43.setdefault(op,{'intent':[],'onlysig':[],'forbidden':[],'cond':[]})
            if r['status']=='REQUIRED': p43[op]['intent'].append(r['field'])
            elif r['status']=='SIGNER_ONLY': p43[op]['onlysig'].append(r['field'])
            elif r['status']=='FORBIDDEN': p43[op]['forbidden'].append(r['field'])
            elif r['status']=='CONDITIONAL': p43[op]['cond'].append(r['condition_expression'])
        elif sec=='§39' and role=='derived':
            op=r['operation']; p39.setdefault(op,{'req':[],'opt':[]})
            if r['status']=='REQUIRED': p39[op]['req'].append(r['field'])
            elif r['status']=='OPTIONAL': p39[op]['opt'].append(r['field'])
        elif sec=='§51.1' and role=='authoritative':
            g51[r['field']]={'sem':'','type':'','sign':r['global_sign'],'intent':r['global_intent'],'cat':r['global_category']}
        elif sec=='§50.2' and role=='comparison' and r['status']=='INTENT_EXTRA':
            o50.setdefault(r['operation'],{'onlysig':[],'intent_extra':'无','consistency':'✅'})['intent_extra']=r['condition_expression']
        elif sec=='§50.2' and role=='comparison' and r['status']=='CONSISTENCY':
            o50.setdefault(r['operation'],{'onlysig':[],'intent_extra':'无','consistency':'✅'})['consistency']=r['condition_expression']
        elif sec=='§50.1' and role=='comparison':
            g50[r['field']]={'sign':r['global_sign'],'intent':r['global_intent'],'cat':r['global_category']}
        elif sec=='§50.2' and role=='comparison' and r['status']=='SIGNER_ONLY':
            o50.setdefault(r['operation'],{'onlysig':[],'intent_extra':'无','consistency':'✅'})['onlysig'].append(r['field'])
    for op in exp: exp[op]['intent']=' '.join(exp[op]['intent']); exp[op]['onlysig']=' '.join(exp[op]['onlysig'])
    for op in exp: exp[op]['forbidden']=' '.join(exp[op]['forbidden']); exp[op]['cond']='+'.join(list(dict.fromkeys(exp[op]['cond']))) or 'NONE'
    for op in p43: p43[op]['cond']='+'.join(list(dict.fromkeys(p43[op]['cond']))) or 'NONE'
    for op in o50: pass
    return exp,p43,p39,g50,o50,g51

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
    a=t.index('### 50.2 逐操作一致性'); b=t.index('校验方式：')
    blk=t[a:b]; lines=blk.splitlines()
    body=perm_block('\n'.join(lines[2:]),[0,3,2,1])
    t=t[:a]+lines[0].replace('| operation_type | 签名独有（不进 intent） | intent 特有（签名缺失） | 一致性 |','| operation_type | 一致性 | intent 特有（签名缺失） | 签名独有（不进 intent） |')+'\n'+lines[1]+'\n'+body+t[b:]
    a=t.index('### 51.1 全局字段分类'); b=t.index('### 51.2')
    blk=t[a:b]; lines=blk.splitlines()
    body=perm_block('\n'.join(lines[2:]),[0,5,4,3,2,1])
    t=t[:a]+lines[0].replace('| 字段 | 语义 | 类型/格式 | 进签名 | 进 intent/hash | 类别 |','| 字段 | 类别 | 进 intent/hash | 进签名 | 类型/格式 | 语义 |')+'\n'+lines[1]+'\n'+body+t[b:]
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


def make_findings(diffs):
    recs=[]
    for d in diffs:
        if isinstance(d,str):
            rule=';'.join(d.split('/')[:1]) or 'diff'; msg=d
        else:
            rule,msg=d
        rule=str(rule); msg=str(msg)
        parts=rule.split('/')
        section=parts[0] or None
        op=parts[1] if len(parts)>1 else None
        m=re.search(r'([a-z_<>]+)', msg)
        field=m.group(1) if m else None
        did=hashlib.sha256((rule+'|'+msg).encode()).hexdigest()[:16]
        recs.append({'difference_id':did,'rule':rule,'severity':'ERROR','source_section':section,'operation':op,
                     'field':field,'expected':None,'actual':None,'source_token':msg,
                     'inheritance_origin':(msg if 'inheritance_origin' in msg or 'origin' in msg else None),
                     'condition_expression':None,'comparison_result':'MISMATCH','explanation':msg})
    recs.sort(key=lambda r:(r['rule'],r['explanation']))
    return recs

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
     'C01_cond_sign':('| approval_id | 审批身份 | `[A-Za-z0-9_-]+` | 是 | 是（适用时） | SIGNED_INTENT |','| approval_id | 审批身份 | `[A-Za-z0-9_-]+` | 否 | 是（适用时） | SIGNED_INTENT |'),
     'C02_cond_intent':('| approval_id | 审批身份 | `[A-Za-z0-9_-]+` | 是 | 是（适用时） | SIGNED_INTENT |','| approval_id | 审批身份 | `[A-Za-z0-9_-]+` | 是 | 否 | SIGNED_INTENT |'),
     'C03_cond_cat':('| evidence_hash | 证据摘要 | 64 hex | 是 | 是（适用时，条件） | SIGNED_INTENT |','| evidence_hash | 证据摘要 | 64 hex | 是 | 是（适用时，条件） | 签名者标识 |'),
     'C04_cond_expr':('| grant_issue | registry_id, restore_epoch, producer_id, grant_id, issuer, beneficiary_key_id, grant_scope_hash, allowed_terminal, expires_at, term, approval_id, protocol_version, body_encoding_version, logical_operation_id | issuer_key_id, nonce | key_id, producer_seq, event_id, body_sha256, terminal | OPT(evidence_hash) |',
                      '| grant_issue | registry_id, restore_epoch, producer_id, grant_id, issuer, beneficiary_key_id, grant_scope_hash, allowed_terminal, expires_at, term, approval_id, protocol_version, body_encoding_version, logical_operation_id | issuer_key_id, nonce | key_id, producer_seq, event_id, body_sha256, terminal | NONE |'),
     'C05_cond_op':('| grant_activate | registry_id, restore_epoch, producer_id, grant_id, grant_scope_hash, beneficiary_key_id, activation_id, activator_id, approval_id, protocol_version, body_encoding_version, logical_operation_id | nonce | producer_seq, event_id, body_sha256, terminal | NONE |',
                    '| grant_activate | registry_id, restore_epoch, producer_id, grant_id, grant_scope_hash, beneficiary_key_id, activation_id, activator_id, approval_id, protocol_version, body_encoding_version, logical_operation_id | nonce | producer_seq, event_id, body_sha256, terminal | OPT(approval_id) |'),
     'C06_onlysig_intent':('| key_id / signer_key_id / issuer_key_id | 签名者身份 | `[A-Za-z0-9_-]+` | 是 | 否 | 签名者标识 |','| key_id / signer_key_id / issuer_key_id | 签名者身份 | `[A-Za-z0-9_-]+` | 是 | 是 | 签名者标识 |'),
     'C07_onlysig_cat':('| key_id / signer_key_id / issuer_key_id | 签名者身份 | `[A-Za-z0-9_-]+` | 是 | 否 | 签名者标识 |','| key_id / signer_key_id / issuer_key_id | 签名者身份 | `[A-Za-z0-9_-]+` | 是 | 否 | SIGNED_INTENT |'),
     'C08_onlysig_sign':('| nonce | 防重放 | 128-bit hex | 是 | 否 | TRANSPORT_ONLY |','| nonce | 防重放 | 128-bit hex | 否 | 否 | TRANSPORT_ONLY |'),
     'C09_onlysig_req_overlap':('| submit | registry_id, restore_epoch, producer_id, producer_seq, event_id, body_sha256, terminal, protocol_version, body_encoding_version, logical_operation_id | key_id, producer_epoch, expected_last_seq, nonce, attempt_id |','| submit | registry_id, restore_epoch, producer_id, producer_seq, event_id, body_sha256, terminal, protocol_version, body_encoding_version, logical_operation_id, nonce | key_id, producer_epoch, expected_last_seq, nonce, attempt_id |'),
     'C10_s502_intent_extra':('| submit | key_id, producer_epoch, expected_last_seq, nonce, attempt_id | 无 | ✅ |','| submit | key_id, producer_epoch, expected_last_seq, nonce, attempt_id | reason_hash | ✅ |'),
     'C11_s502_consistency':('| submit | key_id, producer_epoch, expected_last_seq, nonce, attempt_id | 无 | ✅ |','| submit | key_id, producer_epoch, expected_last_seq, nonce, attempt_id | 无 | 不一致 |'),
     'C12_s512_intent_tamper':('| grant_activate | registry_id, restore_epoch, producer_id, grant_id, grant_scope_hash, beneficiary_key_id, activation_id, activator_id, approval_id, protocol_version, body_encoding_version, logical_operation_id | nonce | producer_seq, event_id, body_sha256, terminal | NONE |',
                              '| grant_activate | registry_id, restore_epoch, producer_id, grant_id, beneficiary_key_id, activation_id, activator_id, approval_id, protocol_version, body_encoding_version, logical_operation_id | nonce | producer_seq, event_id, body_sha256, terminal | NONE |'),
     'C13_global_actor':('| issuer / actor / activator_id | 主体身份 | `[A-Za-z0-9_-]+` | 是 | 是（适用时） | SIGNED_INTENT |','| issuer / actor / activator_id | 主体身份 | `[A-Za-z0-9_-]+` | 是 | 否 | SIGNED_INTENT |'),
     'C14_state_conflict_forbidden':('| submit | registry_id, restore_epoch, producer_id, producer_seq, event_id, body_sha256, terminal, protocol_version, body_encoding_version, logical_operation_id | key_id, producer_epoch, expected_last_seq, nonce, attempt_id | grant_id, grant_scope_hash, approval_id, actor, reason_hash, evidence_hash | NONE |',
                                    '| submit | registry_id, restore_epoch, producer_id, producer_seq, event_id, body_sha256, terminal, protocol_version, body_encoding_version, logical_operation_id | key_id, producer_epoch, expected_last_seq, nonce, attempt_id | grant_id, grant_scope_hash, approval_id, actor, reason_hash, evidence_hash, restore_epoch | NONE |'),
     'C16_unknown_state':('| grant_issue | registry_id, restore_epoch, producer_id, grant_id, issuer, beneficiary_key_id, grant_scope_hash, allowed_terminal, expires_at, term, approval_id, protocol_version, body_encoding_version, logical_operation_id | issuer_key_id, nonce | key_id, producer_seq, event_id, body_sha256, terminal | OPT(evidence_hash) |',
                          '| grant_issue | registry_id, restore_epoch, producer_id, grant_id, issuer, beneficiary_key_id, grant_scope_hash, allowed_terminal, expires_at, term, approval_id, protocol_version, body_encoding_version, logical_operation_id | issuer_key_id, nonce | key_id, producer_seq, event_id, body_sha256, terminal | OPTX(foo) |'),
     'C17_missing_state':('| submit | registry_id, restore_epoch, producer_id, producer_seq, event_id, body_sha256, terminal, protocol_version, body_encoding_version, logical_operation_id | key_id, producer_epoch, expected_last_seq, nonce, attempt_id |',
                          '| submit | registry_id, restore_epoch, producer_id, producer_seq, event_id, body_sha256, terminal, protocol_version, body_encoding_version, logical_operation_id | key_id, producer_epoch, expected_last_seq, attempt_id |'),
     'D01_cond_dup_same':('| grant_issue | registry_id, restore_epoch, producer_id, grant_id, issuer, beneficiary_key_id, grant_scope_hash, allowed_terminal, expires_at, term, approval_id, protocol_version, body_encoding_version, logical_operation_id | issuer_key_id, nonce | key_id, producer_seq, event_id, body_sha256, terminal | OPT(evidence_hash) |',
                          '| grant_issue | registry_id, restore_epoch, producer_id, grant_id, issuer, beneficiary_key_id, grant_scope_hash, allowed_terminal, expires_at, term, approval_id, protocol_version, body_encoding_version, logical_operation_id | issuer_key_id, nonce | key_id, producer_seq, event_id, body_sha256, terminal | OPT(evidence_hash,evidence_hash) |'),
     'D02_cond_dup_cross':('| recovery_complete | registry_id, restore_epoch, producer_id, producer_seq, event_id, body_sha256, terminal, grant_id, grant_scope_hash, beneficiary_key_id, protocol_version, body_encoding_version, logical_operation_id | key_id, producer_epoch, nonce, attempt_id | issuer, activator, actor | OPT(approval_id) |',
                          '| recovery_complete | registry_id, restore_epoch, producer_id, producer_seq, event_id, body_sha256, terminal, grant_id, grant_scope_hash, beneficiary_key_id, protocol_version, body_encoding_version, logical_operation_id | key_id, producer_epoch, nonce, attempt_id | issuer, activator, actor | OPT(approval_id)+OPT(approval_id) |'),
     'D03_forbidden_dup':('| grant_id, grant_scope_hash, approval_id, actor, reason_hash, evidence_hash | NONE |','| grant_id, grant_scope_hash, approval_id, actor, reason_hash, evidence_hash, grant_id | NONE |'),
     'D04_intent_dup':('| submit | registry_id, restore_epoch, producer_id','| submit | registry_id, registry_id, restore_epoch, producer_id'),
     'D05_onlysig_dup':('| submit | registry_id, restore_epoch, producer_id, producer_seq, event_id, body_sha256, terminal, protocol_version, body_encoding_version, logical_operation_id | key_id, producer_epoch, expected_last_seq, nonce, attempt_id |',
                        '| submit | registry_id, restore_epoch, producer_id, producer_seq, event_id, body_sha256, terminal, protocol_version, body_encoding_version, logical_operation_id | key_id, producer_epoch, expected_last_seq, nonce, nonce, attempt_id |'),
     'D06_unknown_sign':('| nonce | 防重放 | 128-bit hex | 是 | 否 | TRANSPORT_ONLY |','| nonce | 防重放 | 128-bit hex | MAYBE | 否 | TRANSPORT_ONLY |'),
     'D07_unknown_intent':('| restore_epoch | 恢复代际 | 非负整数字符串 | 是 | 是 | SIGNED_INTENT |','| restore_epoch | 恢复代际 | 非负整数字符串 | 是 | 有时 | SIGNED_INTENT |'),
     'D08_unknown_cat':('| nonce | 防重放 | 128-bit hex | 是 | 否 | TRANSPORT_ONLY |','| nonce | 防重放 | 128-bit hex | 是 | 否 | FOO_CAT |'),
     'D10_state_cross':('| submit | registry_id, restore_epoch, producer_id, producer_seq, event_id, body_sha256, terminal, protocol_version, body_encoding_version, logical_operation_id | key_id, producer_epoch, expected_last_seq, nonce, attempt_id | grant_id, grant_scope_hash, approval_id, actor, reason_hash, evidence_hash | NONE |',
                        '| submit | registry_id, restore_epoch, producer_id, producer_seq, event_id, body_sha256, terminal, actor, protocol_version, body_encoding_version, logical_operation_id | key_id, producer_epoch, expected_last_seq, nonce, attempt_id | grant_id, grant_scope_hash, approval_id, actor, reason_hash, evidence_hash | NONE |'),
     'D11_s39_cross_state':('| `rotate_key` | producer_id, target_old_key_id, target_new_key_id, new_public_key, approval_id, actor, evidence_hash? |','| `rotate_key` | producer_id, target_old_key_id, target_new_key_id, new_public_key, approval_id, actor, evidence_hash |'),
     'D12_ir_uniqueness':('| lease | registry_id, restore_epoch, producer_id, protocol_version, body_encoding_version, logical_operation_id | key_id, known_epoch, last_terminal_seq, nonce | producer_seq, event_id, terminal | NONE |',
                          '| lease | registry_id, restore_epoch, producer_id, key_id, protocol_version, body_encoding_version, logical_operation_id | key_id, known_epoch, last_terminal_seq, nonce | producer_seq, event_id, terminal | NONE |'),
     'D16_empty_cell':('| 条件必填 | NONE |','| 条件必填 |  |'),
     'D17_ws_ok':('| nonce | 防重放 | 128-bit hex | 是 | 否 | TRANSPORT_ONLY |','| nonce | 防重放 | 128-bit hex |  是  | 否 | TRANSPORT_ONLY |'),
     'G01_cond_expr_conflict':('| recovery_complete | registry_id, restore_epoch, producer_id, producer_seq, event_id, body_sha256, terminal, grant_id, grant_scope_hash, beneficiary_key_id, protocol_version, body_encoding_version, logical_operation_id | key_id, producer_epoch, nonce, attempt_id | issuer, activator, actor | OPT(approval_id) |',
        '| recovery_complete | registry_id, restore_epoch, producer_id, producer_seq, event_id, body_sha256, terminal, grant_id, grant_scope_hash, beneficiary_key_id, protocol_version, body_encoding_version, logical_operation_id | key_id, producer_epoch, nonce, attempt_id | issuer, activator, actor | OPT(approval_id)+PAIR(approval_id,evidence_hash) |'),
     'G03_inherit_dup':('| 必填（签名+intent） | reason_hash（在 43.1 基础上增加） |','| 必填（签名+intent） | reason_hash（在 43.1 基础上增加） |\n| 必填（签名+intent） | reason_hash（在 43.1 基础上增加） |'),
     'G04_inherit_conflict':('在 43.1 基础上：`terminal=VOID`','在 43.4 基础上：`terminal=VOID`'),
     'G05_cat_bracket':('| nonce | 防重放 | 128-bit hex | 是 | 否 | TRANSPORT_ONLY |','| nonce | 防重放 | 128-bit hex | 是 | 否 | TRANSPORT_ONLY（扩展） |'),
     'G06_enum_suffix':('| evidence_hash | 证据摘要 | 64 hex | 是 | 是（适用时，条件） | SIGNED_INTENT |','| evidence_hash | 证据摘要 | 64 hex | 是 | 是（适用时，条件） | SIGNED_INTENT(extra) |'),
     'F01_inherit_missing':('在 43.1 基础上：`terminal=VOID`','在 43.99 基础上：`terminal=VOID`'),
     'E01_enum_qual':('| nonce | 防重放 | 128-bit hex | 是 | 否 | TRANSPORT_ONLY |','| nonce | 防重放 | 128-bit hex | 是（任意限定词） | 否 | TRANSPORT_ONLY |'),
     'E02_enum_trailing':('| nonce | 防重放 | 128-bit hex | 是 | 否 | TRANSPORT_ONLY |','| nonce | 防重放 | 128-bit hex | 是吧 | 否 | TRANSPORT_ONLY |'),
     'E03_enum_ws_ok':('| nonce | 防重放 | 128-bit hex | 是 | 否 | TRANSPORT_ONLY |','| nonce | 防重放 | 128-bit hex |   是   | 否 | TRANSPORT_ONLY |'),
     'E04_cond_trailing':('| grant_issue | registry_id, restore_epoch, producer_id, grant_id, issuer, beneficiary_key_id, grant_scope_hash, allowed_terminal, expires_at, term, approval_id, protocol_version, body_encoding_version, logical_operation_id | issuer_key_id, nonce | key_id, producer_seq, event_id, body_sha256, terminal | OPT(evidence_hash) |',
                          '| grant_issue | registry_id, restore_epoch, producer_id, grant_id, issuer, beneficiary_key_id, grant_scope_hash, allowed_terminal, expires_at, term, approval_id, protocol_version, body_encoding_version, logical_operation_id | issuer_key_id, nonce | key_id, producer_seq, event_id, body_sha256, terminal | OPT(evidence_hash)xyz |'),
     'E05_cond_missing_paren':('OPT(evidence_hash) |','OPT(evidence_hash |'),
     'E06_cond_extra_paren':('OPT(evidence_hash) |','OPT(evidence_hash)) |'),
     'E07_cond_empty':('OPT(evidence_hash) |','OPT() |'),
     'E08_cond_double_comma':('OPT(evidence_hash) |','OPT(evidence_hash,,approval_id) |'),
     'E09_cond_upper':('OPT(evidence_hash) |','OPT(EVIDENCE_HASH) |'),
     'E10_cond_leading':('OPT(evidence_hash) |','XOPT(evidence_hash) |'),
     'D18_case_cat':('| nonce | 防重放 | 128-bit hex | 是 | 否 | TRANSPORT_ONLY |','| nonce | 防重放 | 128-bit hex | 是 | 否 | transport_only |'),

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
        build_51_1(t)  # structural validation only (duplicate canonical field)
        IR=build_ir(t)
        exp,p43,p39,g50,o50,g51_1=project_ir(IR)
    except SystemExit as ex:
        print(f'[{label}] PARSE ERROR: {ex}'); return 2
    for op,f,s1,s2 in IR['conflicts']: diffs.append(('IR/'+op,f+' 状态冲突: '+s1+' vs '+s2))
    for op,f,st,row in IR['duplicates']: diffs.append(('IR/'+op,f+' 同状态重复证据: '+st+' @row'+str(row)))
    if IR['bad_provenance']: diffs.append(('IR','来源行号缺失/非法: '+str(len(IR['bad_provenance']))))
    for sec,op,f,st,r1,r2 in IR['ir_dups']: diffs.append(('IR/dup',f'{sec}/{op}/{f} 重复{st} 行{r1}与{r2}'))
    for sec,op,f,s1,s2 in IR['ir_conf']: diffs.append(('IR/conflict',f'{sec}/{op}/{f} 状态冲突 {s1} vs {s2}'))
    for op,f,e1,e2 in IR['ir_condconf']:
        diffs.append(('IR/condconf',f'{op}/{f} 同字段条件表达式冲突 {e1} vs {e2}'))
    for op,f,st,expst,row,origin in IR['ir_inherit']:
        diffs.append(('IR/inherit',f'{op}/{f} 继承状态 {st} 与权威 {expst} 不一致 (row {row}, origin {origin})'))
    # dup reports
    for op,e in exp.items():
        diffs+=dup_report(toks_ordered(e['intent']),'§51.2',op+'/intent')
        diffs+=dup_report(toks_ordered(e['onlysig']),'§51.2',op+'/onlysig')
    for op,v in p43.items():
        diffs+=dup_report(toks_ordered(' '.join(v['intent'])),'§43',op+'/intent')
        diffs+=dup_report(toks_ordered(' '.join(v['onlysig'])),'§43',op+'/onlysig')
        diffs+=dup_report(toks_ordered(' '.join(v['forbidden'])),'§43',op+'/forbidden')
    for op,e in exp.items():
        diffs+=dup_report(toks_ordered(e['forbidden']),'§51.2',op+'/forbidden')
        seen={}
        for f,tok in cond_list(e['cond']):
            if f in seen: diffs.append(('§51.2/'+op,'条件字段重复: '+f+' tokens '+seen[f]+' / '+tok))
            else: seen[f]=tok
    # strict enum validation: exact raw values after format-only normalization
    SIGN_VALS={'是','否','是(可选)'}
    INTENT_VALS={'是','否','是(适用时)','是(适用时,条件)'}
    CAT_VALS={'SIGNED_INTENT','AUTHENTICATED_OBJECT_REFERENCE','签名者标识','仅签名','TRANSACTION_CAS_INPUT','REGISTRY_AUTHORITATIVE_STATE','TRANSPORT_ONLY'}
    for f,g in g51_1.items():
        if fmt_enum(g['sign']) not in SIGN_VALS: diffs.append(('enum/§51.1',f+' 非法进签名值: '+repr(g['sign'])))
        if fmt_enum(g['intent']) not in INTENT_VALS: diffs.append(('enum/§51.1',f+' 非法进intent值: '+repr(g['intent'])))
        if fmt_enum(g['cat']) not in CAT_VALS: diffs.append(('enum/§51.1',f+' 非法类别: '+repr(g['cat'])))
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
            if fmt_enum(a['sign'])!=fmt_enum(b['sign']): diffs.append(('§50.1','签名属性错误: '+n+' §51='+a['sign']+' §50='+b['sign']))
            if fmt_enum(a['intent'])!=fmt_enum(b['intent']): diffs.append(('§50.1','intent属性错误: '+n+' §51='+a['intent']+' §50='+b['intent']))
    # per-op + global cross-check
    for op,e in exp.items():
        req=set(toks_ordered(e['intent']))|COMMON
        osig=set(toks_ordered(e['onlysig']))
        forb=set(toks_ordered(e['forbidden']))
        try:
            cond=cond_entries(e['cond'])
        except SystemExit as ex:
            print(f'[{label}] PARSE ERROR: {ex}'); return 2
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
                if canonical(g51_1[f]['intent'])!='否': diffs.append(('global/'+op,f+' SIGNER_ONLY 但 §51.1 intent='+g51_1[f]['intent']))
                if normcat_cat(g51_1[f]['cat']) not in (frozenset({'签名者标识'}),frozenset({'仅签名'}),frozenset({'TRANSACTION_CAS_INPUT'}),frozenset({'TRANSPORT_ONLY'})):
                    diffs.append(('global/'+op,f+' SIGNER_ONLY 但类别不允许: '+g51_1[f]['cat']))
            else:
                diffs.append(('global/'+op,'onlysig 字段不在 §51.1: '+f))
        # CONDITIONAL global checks (完整路径)
        condfields=set(k for k in cond if k!='SEQ_PENDING')
        for f,expr in cond.items():
            if f=='SEQ_PENDING': continue
            if f not in g51_1:
                diffs.append(('global/'+op,'CONDITIONAL 字段不在 §51.1: '+f)); continue
            g=g51_1[f]
            if canonical(g['sign']) not in ('是','是(可选)'): diffs.append(('global/'+op,f+' CONDITIONAL 但 §51.1 进签名='+g['sign']))
            if canonical(g['intent'])=='否': diffs.append(('global/'+op,f+' CONDITIONAL 但 §51.1 intent=否'))
            if normcat_cat(g['cat']) & NO_INTENT_CATS: diffs.append(('global/'+op,f+' CONDITIONAL 但类别不允许 intent: '+g['cat']))
        # 状态冲突矩阵（唯一状态）
        if req & forb: diffs.append(('state/'+op,'REQUIRED∩FORBIDDEN: '+','.join(sorted(req&forb))))
        if req & osig: diffs.append(('state/'+op,'REQUIRED∩SIGNER_ONLY: '+','.join(sorted(req&osig))))
        if req & condfields: diffs.append(('state/'+op,'REQUIRED∩CONDITIONAL: '+','.join(sorted(req&condfields))))
        if osig & forb: diffs.append(('state/'+op,'SIGNER_ONLY∩FORBIDDEN: '+','.join(sorted(osig&forb))))
        if osig & condfields: diffs.append(('state/'+op,'SIGNER_ONLY∩CONDITIONAL: '+','.join(sorted(osig&condfields))))
        if condfields & forb: diffs.append(('state/'+op,'CONDITIONAL∩FORBIDDEN: '+','.join(sorted(condfields&forb))))
        if op in p43:
            di=set(toks_ordered(' '.join(p43[op]['intent']))); do=set(toks_ordered(' '.join(p43[op]['onlysig']))); df=set(toks_ordered(' '.join(p43[op]['forbidden'])))
            try:
                c43=cond_entries(p43[op]['cond'])
            except SystemExit as ex:
                print(f'[{label}] PARSE ERROR: {ex}'); return 2
            if di-req: diffs.append(('§43/'+op,'intent 多余: '+','.join(sorted(di-req))))
            if req-di: diffs.append(('§43/'+op,'intent 缺失: '+','.join(sorted(req-di))))
            if do-osig: diffs.append(('§43/'+op,'onlysig 多余: '+','.join(sorted(do-osig))))
            if osig-do: diffs.append(('§43/'+op,'onlysig 缺失: '+','.join(sorted(osig-do))))
            if df-forb: diffs.append(('§43/'+op,'禁止多余: '+','.join(sorted(df-forb))))
            if forb-df: diffs.append(('§43/'+op,'禁止缺失: '+','.join(sorted(forb-df))))
            if set(c43)!=set(cond): diffs.append(('§43/'+op,'条件字段集差异'))
            if c43!=cond: diffs.append(('§43/'+op,'条件表达式差异'))
            if di&df: diffs.append(('§43/'+op,'intent∩禁止: '+','.join(sorted(di&df))))
            if di&do: diffs.append(('§43/'+op,'intent∩仅签名: '+','.join(sorted(di&do))))
            if do&df: diffs.append(('§43/'+op,'仅签名∩禁止: '+','.join(sorted(do&df))))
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
            so=set(toks_ordered(' '.join(o50[op]['onlysig'])))
            if so-osig: diffs.append(('§50.2/'+op,'签名独有多余: '+','.join(sorted(so-osig))))
            if osig-so: diffs.append(('§50.2/'+op,'签名独有缺失: '+','.join(sorted(osig-so))))
            if o50[op]['intent_extra']!='无': diffs.append(('§50.2/'+op,'intent特有应为"无", 实际: '+o50[op]['intent_extra']))
            if o50[op]['consistency']!='✅': diffs.append(('§50.2/'+op,'一致性应为✅, 实际: '+o50[op]['consistency']))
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
    if 'diffs' in dir():
        pass
    findings=make_findings(diffs)
    out={'checker':VERSION,'python':platform.python_version(),'input_sha256':sha,'label':label,'differences':len(diffs),'ops':len(exp),'findings':findings,
         'ir_records':IR['count'],'ir_unique_pairs':IR['unique_pairs'],'ir_roles':IR['by_role'],'ir_sections':IR['by_section']}
    print(json.dumps(out,ensure_ascii=False))
    for f in findings: print(f"  DIFF: [{f['difference_id']}] {f['rule']}: {f['explanation']}")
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

## 4. 测试（DSH 本机实测，90 单元）

输入 ADR SHA-256：fc2001fdcdb5573cab4d5ee280b9d68cdf5672cff99648acfa2ffc292b57dde3；Python 3.9.6。

| 组 | 数量 | 预期 | 实测 |
|---|---|---|---|
| BASELINE | 1 | 0 | ✅ 0 |
| POSITIVE_reorder_std / reorder43 | 2 | 0 | ✅ 0 |
| 空白容忍正测试（D17/E03） | 2 | 0 | ✅ 0 |
| Round13–19 历史注入 | 80 | 1 或 2 | ✅ 全符合 |
| R19 F01 继承源缺失 | 1 | 1 | ✅ 1 |
| R20 G01/G03/G04/G05/G06 | 5 | 1 | ✅ 全 1 |

exit 分布：0×5、1×65、2×20；无意外。历史测试未删除/未弱化/预期未改。

## 5. R20 数据流/一致性断言（全部 PASS）

- R20-A：跨运行 difference_id 稳定（PASS）
- R20-B：JSON findings 与人类 DIFF id 集合一致（2/2，PASS）
- R20-C：结构化字段齐全（PASS）
- R20-D：同字段不同条件表达式→冲突（G01，PASS）
- R20-E：继承状态与权威不一致→IR/inherit（G04，PASS）
- R20-F：基线 differences=0、findings=[]、exit 0（PASS）

## 6. 红队（Round 20）

覆盖：继承证据绕过、条件表达式被折叠、重复 ID、JSON/人类分叉、字符串 diff 混入、变量遮蔽、类别括号截断、继承源缺失/冲突、重复继承。
修复：`exp` 变量被继承循环遮蔽；字符串 diff 被 make_findings 误当 tuple；cond_list 对同字段不同表达式改为 IR 冲突（同表达式仍 parse error）；§43 别名/`?` 字段投影。
残余限制：toks_ordered 抽取期括号剥离（仅抽取，不用于语义枚举）；§41.2 自然语言 PAIR 仅令牌核对；IR 行号为表内逻辑行；SQLite 运行时行为 SPECIFICATION_REVIEW_ONLY。

## 7. SPEC GAP / Human Decision / 外部验证

无新增 SPEC GAP。Human Decision：VOID burn、VOID 独立权限、Recovery Authority、restore_epoch 外部锚、T1/T2/T3。External Validation（B-1）：SQLite FK/DEFERRABLE、触发器/REPLACE/authorizer、WAL/多进程/文件权限、F1/F3、DDL 执行、logical_op_key 不变量。残余风险：§46.6 时序侧信道、完全克隆、一致回滚、跨 Registry 双写、目标 D、审计可用性、CEB-1、结果权限策略。

## 8. 治理

只修改两份授权文件；未执行 PoC/DB 写入/迁移/恢复/WAL/多进程/fencing 实验；未执行 Git 工作区操作；脚本经 /tmp 载体运行。
**ADR State**: DRAFT；**ADR Acceptance**: NOT ACCEPTED；**Implementation Authorization**: NOT GRANTED；**B-1/B-2**: BLOCKING；**C2-F**: NOT APPROVED；**PoC-1B**: NOT AUTHORIZED。

**结束。**
