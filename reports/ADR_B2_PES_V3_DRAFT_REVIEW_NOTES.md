# ADR_B2_PES_V3_DRAFT — Review Notes（Round 12）

**Status**: DRAFT REVIEW NOTES  
**ADR State**: DRAFT  
**Technical Review**: PENDING_CHATGPT_ROUND_12_REVIEW  
**Self Review**: SELF_REVIEW_PASS + BLOCKED_BY_HUMAN_DECISION + PENDING_EXTERNAL_VALIDATION  
**Decision State**: NOT ACCEPTED  
**Implementation Authorization**: NOT GRANTED  
**Related Gates**: B-1 BLOCKING / B-2 BLOCKING / C2-F NOT APPROVED  
**PoC-1B**: NOT AUTHORIZED  
**Date**: 2026-12-13  
**Revision**: FINAL-TECH-REVIEW-12

---

## 1. Round 12 问题逐项追踪

| # | 问题 | 严重度 | 修订位置 | 修订方法 | 状态 |
|---|---|---|---|---|---|
| R12-01 | §51 与 §50.2 权威关系矛盾 | P0 | §51、§50.2、§43、§39 | §51 = 唯一规范来源（§51.1 全局分类 + §51.2 逐操作权威矩阵，含 required/conditional/forbidden/类型/语义/签名归属）；§43/§39/§50 全部降级为派生视图；§50.2 校验方式改为“预期唯一取自 §51.2” | RESOLVED |
| R12-02 | §38.7 将 Result 先插入描述为唯一合法顺序 | P0 | §38.7、§38.2、§21、§38.8 | 统一“同一事务内两表 INSERT 顺序任意；COMMIT 为双向完整性强制检查点；先 result 后 registry 仅为 recommendation” | RESOLVED |
| R12-03 | Review Notes 缺少可复现核验脚本 | P1 | 本文件 §4 | 完整脚本源码（Python 3.9.6 标准库）+ 实际基线执行 + 五种错误注入实测，全部随本文件交付 | RESOLVED |
| R12-04 | logical_op_key 编码合法性强制层级不明确 | P1 | ADR §52 | A 数据库（唯一性，不验证语义）/ B 应用层规范编码验证（算法/字符集/反解析/拒绝行为）/ C 受控写入架构；CHECK 方案评估为不采用（SQLite 无正则语义）；B-1 实测项列明 | RESOLVED（B 项为 B-1 应用层不变量，PENDING_EXTERNAL_VALIDATION） |

## 2. R12-01 字段权威模型

- §51.1：全局字段分类（名称/语义/类型格式/签名/intent/类别）。
- §51.2：11 行逐操作权威矩阵（intent / onlysig / forbidden / 条件），继承（producer_void←submit、recovery_void←recovery_complete）以“X 全部 intent/onlysig”表达并由脚本展开。
- §43/§39/§50 不再自称唯一来源；全文无残留“唯一字段来源/唯一权威 schema”表述（grep 复核仅剩 §51 与“单一权威（operation_type/result_state）”语义句）。

## 3. R12-02 插入顺序统一结果

§21、§38.2、§38.7、§38.8 现统一为：同一事务内 Registry/Result 任意插入顺序；DEFERRABLE 双向复合 FK 负责最终一致性；COMMIT 为强制检查点，引用不完整则事务失败；“先插 result 再插 registry”明确标注为 recommendation。grep 复核无“唯一合法顺序”残留。

## 4. R12-03 可复现自动字段核验脚本

运行方式：`python3 verify_r12.py <ADR路径> [--inject <id>]`。输入 ADR SHA-256：ae3ae9270dd484f82422fa37c90134cd80a86c4ae49a169b56b4848264ecd74d。Python 版本：3.9.6。脚本只读输入文件，无任何写操作、无第三方依赖、无副作用（执行于内存；临时副本 /tmp/verify_r12.py 仅为运行载体，非项目文件）。

脚本功能：解析 §51.2 构建逐操作预期集合（不内置硬编码）；解析 §43（签名+intent/仅签名/禁止，含继承展开与 '?' 条件拆分）、§39.1（公共/排除字段按 §39 原文解析）、§50；检查缺失/多余/重复/归属/必填状态/签名字段归属/权威层级冲突；解析失败显式报错并返回非零；differences=0 输出 PASS（exit 0），否则 exit 1，解析错误 exit 2。

**完整源码**：

```python
#!/usr/bin/env python3
# Round 12 Canonical Field Registry consistency checker (reads ADR, no writes).
import re, sys

INHERIT={'producer':'submit','producer_void':'submit','recovery_void':'recovery_complete'}
ALIAS={'producer':'producer_void','governance':'governance_void'}

def load(p): return open(p,encoding='utf-8').read()
def section(t,a,b):
    if a not in t: raise SystemExit(f'PARSE ERROR: marker missing: {a}')
    if b not in t: raise SystemExit(f'PARSE ERROR: marker missing: {b}')
    return t[t.index(a):t.index(b)]
def cells(l): return [c.strip() for c in l.split('|')]
def toks(s):
    s=re.sub(r'[（(][^）)]*[）)]','',s)
    s=re.sub(r'\b(可选|客户端声明|如适用|仅追踪|需要时|在 43\.4 基础上增加)\b','',s)
    s=s.replace('?','')
    out=[]
    for t in re.split(r'[,、;；/\s]+',s):
        t=t.strip()
        if not t: continue
        if t in ('+','&'): continue
        if '=' in t: t=t.split('=')[0]
        out.append(t)
    return set(out), [d for d in set(out) if list(out).count(d)>1]

def common_excluded(t):
    m=re.search(r'所有消息公共字段：([^\n]+)',t)
    if not m: raise SystemExit('PARSE ERROR: §39 公共字段行缺失')
    common=set(re.findall(r'`([a-z_]+)`',m.group(1)))
    m2=re.search(r'所有消息排除[^：]*：([^\n]+)',t)
    if not m2: raise SystemExit('PARSE ERROR: §39 排除行缺失')
    excl=set(re.findall(r'`([a-z_]+)`',m2.group(1)))
    return common,excl

def expand(cell, ops):
    while True:
        m=re.search(r'(\w+)\s*全部\s*(intent|onlysig)', cell)
        if not m: break
        src,kind=m.group(1),m.group(2)
        if src not in ops: raise SystemExit(f'PARSE ERROR: inherit source unknown: {src}')
        cell=cell[:m.start()]+ops[src][kind]+cell[m.end():]
    return cell

def parse51(t):
    sec=section(t,'### 51.2 逐操作权威矩阵','一致性 Gate：')
    ops={}
    for line in sec.splitlines():
        if not line.startswith('|'): continue
        c=cells(line)
        if len(c)<6 or c[1].startswith('operation_type') or set(c[1])<=set('-:'): continue
        ops[c[1]]={'intent':c[2],'onlysig':c[3],'forbidden':c[4],'cond':c[5]}
    if len(ops)!=11: raise SystemExit(f'PARSE ERROR: §51.2 expected 11 ops, got {len(ops)}: {sorted(ops)}')
    for op in ops:
        ops[op]['intent']=expand(ops[op]['intent'],ops)
        ops[op]['onlysig']=expand(ops[op]['onlysig'],ops)
    return ops

def parse43(t):
    sec=section(t,'## 43. Authoritative Per-Operation Message Schema','## 44. Unified Immutable Operation Result')
    ops={}
    for m in re.finditer(r'### 43\.\d+ ([\w ]+)', sec):
        name=m.group(1).split()[0]
        sub=sec[m.end():]
        nxt=re.search(r'### 43\.\d+', sub)
        sub=sub[:nxt.start()] if nxt else sub
        I,O,F=[],[],[]
        for line in sub.splitlines():
            if not line.startswith('|'): continue
            c=cells(line)
            if len(c)<3: continue
            hdr=c[1]
            if '签名+intent' in hdr:
                req=' '.join(t for t in re.split(r'[,、;；]',c[2]) if not t.strip().endswith('?'))
                I.append(req)
            elif '仅签名' in hdr: O.append(c[2])
            elif '禁止' in hdr: F.append(c[2])
        ops[name]={'intent':I,'onlysig':O,'forbidden':F}
    for op in ops:
        if op in INHERIT:
            src=INHERIT[op]
            ops[op]['intent']=ops[src]['intent']+ops[op]['intent']
            ops[op]['onlysig']=ops[src]['onlysig']+ops[op]['onlysig']
    return {ALIAS.get(k,k):v for k,v in ops.items()}

def parse39(t):
    sec=section(t,'### 39.1 字段表','### 39.2 幂等完整性')
    ops={}
    for line in sec.splitlines():
        if not line.startswith('|'): continue
        c=cells(line)
        if len(c)<3 or c[1].startswith('操作'): continue
        name=c[1].strip('`').split('/')[0].strip()
        name=ALIAS.get(name,name)
        if name not in ops: ops[name]={'req':[],'opt':[]}
        req,opt=[],[]
        for token in re.split(r'[,、;；]',c[2]):
            token=token.strip()
            if not token: continue
            if token.endswith('?'): opt.append(token[:-1])
            else: req.append(token)
        ops[name]['req']+=req; ops[name]['opt']+=opt
    return ops

def check(t,label,inj=None):
    if inj=='missing_field': t=t.replace('| submit | registry_id, restore_epoch','| submit | registry_id',1)
    if inj=='extra_field': t=t.replace('| submit | registry_id, restore_epoch','| submit | extra_field, registry_id, restore_epoch',1)
    if inj=='wrong_attribution':
        t=t.replace('lease | registry_id, restore_epoch, producer_id, protocol_version, body_encoding_version, logical_operation_id | key_id, known_epoch, last_terminal_seq, nonce',
                    'lease | registry_id, restore_epoch, producer_id, known_epoch, last_terminal_seq, protocol_version, body_encoding_version, logical_operation_id | key_id, nonce',1)
    if inj=='required_status': t=t.replace('| recovery_complete | registry_id, restore_epoch','| recovery_complete | approval_id, registry_id, restore_epoch',1)
    if inj=='signer_attribution': t=t.replace('| grant_issue | registry_id, restore_epoch','| grant_issue | issuer_key_id, registry_id, restore_epoch',1)
    diffs=[]
    try:
        exp=parse51(t); p43=parse43(t); p39=parse39(t); COMMON,EXCL=common_excluded(t)
    except SystemExit as e:
        print(f'[{label}] PARSE ERROR: {e}'); return 2
    signer={'key_id','signer_key_id','issuer_key_id'}
    for op,e in exp.items():
        ei,di_=toks(e['intent']); eo,do_=toks(e['onlysig']); ef,_=toks(e['forbidden'])
        if di_ or do_: diffs.append((op,'§51.2 重复字段'))
        if signer & ei: diffs.append((op,'§51.2 签名者标识错误进入 intent: '+','.join(sorted(signer&ei))))
        if EXCL & ei: diffs.append((op,'§51.2 排除字段错误进入 intent: '+','.join(sorted(EXCL&ei))))
        req_common=(COMMON-{'domain_label','operation_type'})
        if req_common-ei: diffs.append((op,'§51.2 公共字段缺失: '+','.join(sorted(req_common-ei))))
        full=ei|(COMMON-{'domain_label','operation_type'})
        if op in p43:
            di,dd=toks(' '.join(p43[op]['intent'])); do,dd2=toks(' '.join(p43[op]['onlysig'])); df,_=toks(' '.join(p43[op]['forbidden']))
            if dd or dd2: diffs.append((op,'§43 重复字段'))
            if di-full: diffs.append((op,'§43 intent 多余: '+','.join(sorted(di-full))))
            if full-di: diffs.append((op,'§43 intent 缺失: '+','.join(sorted(full-di))))
            if eo-do: diffs.append((op,'§43 onlysig 缺失: '+','.join(sorted(eo-do))))
            if di&do: diffs.append((op,'§43 intent/onlysig 重叠: '+','.join(sorted(di&do))))
            if df-ef: diffs.append((op,'§43 禁止多余: '+','.join(sorted(df-ef))))
            if ef-df: diffs.append((op,'§43 禁止缺失: '+','.join(sorted(ef-df))))
        else:
            diffs.append((op,'§43 缺少该操作'))
        if op in p39:
            pi,_=toks(' '.join(p39[op]['req']))
            ei39=ei-(COMMON-{'domain_label','operation_type'})
            if pi-ei39: diffs.append((op,'§39 intent 多余: '+','.join(sorted(pi-ei39))))
            if ei39-pi: diffs.append((op,'§39 intent 缺失: '+','.join(sorted(ei39-pi))))
        else:
            diffs.append((op,'§39 缺少该操作'))
    print(f'[{label}] operations={len(exp)} differences={len(diffs)}')
    for d in sorted(diffs): print('  DIFF:',d)
    return 1 if diffs else 0

if __name__=='__main__':
    adr=sys.argv[1]; inj=sys.argv[2] if len(sys.argv)>2 else None
    sys.exit(check(load(adr), inj or 'BASELINE', inj))

```

**实际执行结果**（2026-12-13 本机实测）：

- BASELINE：`[BASELINE] operations=11 differences=0`，exit 0（PASS）。
- 五种错误注入（各自独立复制基线输入、注入单一错误、独立执行）：

| 注入 | 输入变化 | 检测差异（节选） | exit |
|---|---|---|---|
| missing_field | 从 §51.2 submit 行删除 restore_epoch | §51.2 公共字段缺失: restore_epoch（submit、producer_void） | 1 |
| extra_field | §51.2 submit 行加入 extra_field | §43/§39 intent 缺失: extra_field（submit、producer_void） | 1 |
| wrong_attribution | §51.2 lease 把 known_epoch/last_terminal_seq 移入 intent | §39/§43 intent 缺失: known_epoch,last_terminal_seq（lease） | 1 |
| required_status | §51.2 recovery_complete 把 approval_id 从条件改为必填 intent | §39/§43 intent 缺失: approval_id（recovery_complete、recovery_void） | 1 |
| signer_attribution | §51.2 grant_issue 把 issuer_key_id 移入 intent | §51.2 签名者标识错误进入 intent: issuer_key_id + §43/§39 缺失 | 1 |

五种注入全部检出（ALL-5-DETECTED），退出码均为非零。脚本在解析失败时不会当作 PASS（返回 exit 2）。无法自动覆盖项：§41.2 governance_void 成对条件的自然语言语义（脚本仅比对字段集合与条件列非空），如实报告。

## 5. R12-04 logical_op_key 强制层级（ADR §52 摘要）

- A 数据库原生：PK/UNIQUE/FK 只保证已写入编码值唯一，不验证语义；
- B 应用层：规范编码算法（registry_id + "/" + producer_id + "/" + logical_operation_id；分量 `[A-Za-z0-9_-]+`；先验分量→拼接→反解析一致性；非法输入 `INVALID_LOGICAL_OP_KEY` 不写入；所有受控入口共用同一编码函数）；
- C 受控写入架构/进程隔离（§47）。
- 方案评估：不采用 SQLite CHECK 完整验证（无正则、GLOB 语义不足、不假定自定义函数）；不增加三分量冗余列（避免重复真相源）；DDL 维持 Round 11 方案不变。
- B-1 实测项：入口唯一编码函数、非法分量拒绝、绕过入口写入的审计发现、PK/UNIQUE 行为。该项为 B-1 应用层不变量：PENDING_EXTERNAL_VALIDATION。

## 6. 红队审查（Round 12）

- R1 字段权威：逐章 grep 确认 §43/§39/§50 无唯一来源自称；脚本从 §51.2 而非硬编码取预期 → 通过；
- R2 插入顺序：§21/§38.2/§38.7/§38.8 逐节比对 → 一致，无“唯一合法顺序”残留；
- R3 脚本对抗：注入五类错误分别检出；解析失败显式报错非 PASS；对无法自动覆盖的 §41.2 条件语义如实披露；
- R4 logical_op_key：编码歧义/非法字符/绕过路径逐项在 §52 分层回答 → 通过（B 层验证待 B-1）。
修复记录：红队发现 §43.2/§43.5 原为纯文字继承，无法被脚本解析 → 补显式表格行；§43.6 禁止行含“producer key_id”歧义 → 改为 key_id。均已修复并复跑基线 PASS。

## 7. 未解决问题与外部依赖

Human Decision：普通 Producer VOID burn、VOID 独立权限、Recovery Authority、restore_epoch 外部锚、T1/T2/T3 时间基准。
B-1 外部实测：SQLite 内联复合 FK + DEFERRABLE 执行行为、触发器/REPLACE/recursive_triggers/authorizer、WAL/多进程/文件权限、F1/F3 fencing、DDL 实际执行、logical_op_key 编码不变量（§52）。
残余风险：§46.6 时序侧信道（缓解实现未授权）、完全克隆、一致回滚、跨 Registry 双写、目标 D 攻击者、审计存储可用性、CEB-1 迁移、operation_result 权限策略、§41.2 条件语义未全自动化。

## 8. 授权遵循与 SELF_REVIEW 结论

- 只修改两份授权文件；脚本经 /tmp 载体运行（非项目文件）；未执行 PoC/数据库写入/迁移/恢复；未执行 Git 工作区操作；未修改其他文件。
- SELF_REVIEW_PASS（授权范围内 R12-01~04 已闭环）+ BLOCKED_BY_HUMAN_DECISION + PENDING_EXTERNAL_VALIDATION。SELF_REVIEW_PASS 不代表 ChatGPT 验收通过。

## 9. 最终状态

- **ADR State**: DRAFT；
- **Technical Review**: PENDING_CHATGPT_ROUND_12_REVIEW；
- **ADR Acceptance**: NOT ACCEPTED；
- **Implementation Authorization**: NOT GRANTED；
- **B-1**: BLOCKING；
- **B-2**: BLOCKING；
- **C2-F**: NOT APPROVED；
- **PoC-1B**: NOT AUTHORIZED。

**结束。**
