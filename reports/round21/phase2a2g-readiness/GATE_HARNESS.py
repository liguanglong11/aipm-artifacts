# Round 21 Phase 2A.2G
import json, hashlib, re, subprocess, os, shutil
REPO='/tmp/aipm-evidence-repo'
EVIDENCE_COMMIT='bc97d2e95c59be3e0ffc5bcaae4c651980fc56f3'
ADV_COMMIT='3642d684979c64347f79a57fde78fba1c9a47212'
ADV_OLD_COMMIT='ba0dea350281ecf945fbadda609cd0441ab1cba6'  # resolved from git log at runtime if wrong
ADR_PATH='reports/ADR_B2_PES_V3_DRAFT.md'
EVID='reports/round21/phase2a2f-readiness/evidence/'
V=['static_mapping_status','dataflow_verification_status','positive_test_status','negative_test_status','json_output_validation_status','human_output_validation_status','dedup_validation_status']
VKEYS=['evidence_ref','evidence_commit','evidence_path','evidence_sha256','evidence_subject_source_id','evidence_validation_id','evidence_result']
AKEYS=['applicability_status','applicability_reason','applicability_evidence_ref','applicability_reviewer','applicability_decision_id']
FKEYS=['ir_object_or_comparison','expected_source','actual_source','condition_source','source_token_source','source_evidence_source','expected_canonical_rule']
def git(*args):
    p=subprocess.run(['git','-C',REPO]+list(args),capture_output=True)
    return p.returncode,p.stdout,p.stderr
def commit_ok(c):
    if not isinstance(c,str) or not re.fullmatch(r'[0-9a-f]{40}',c): return False
    rc,out,_=git('rev-parse','--verify',c+'^{commit}')
    return rc==0 and out.decode().strip()==c
def resolve(commit,path):
    if not commit_ok(commit): raise ValueError('invalid commit')
    if not isinstance(path,str) or not path or path.startswith('/') or '\\' in path or ':' in path: raise ValueError('invalid path')
    parts=path.split('/')
    if any(p in ('','.','..') for p in parts): raise ValueError('path traversal/absolute')
    rc,out,_=git('cat-file','-t',commit+':'+path)
    if rc!=0: raise ValueError('path not found')
    if out.strip()!=b'blob': raise ValueError('not a blob')
    rc,data,_=git('cat-file','-p',commit+':'+path)
    if rc!=0: raise ValueError('blob read failed')
    return data
def resolve_safe(commit,path):
    try: return resolve(commit,path)
    except Exception: return None
def artifact_verify(e,sid,vid):
    if not isinstance(e,dict): return False
    if not all(e.get(k) for k in VKEYS): return False
    try: b=resolve(e['evidence_commit'],e['evidence_path'])
    except Exception: return False
    if hashlib.sha256(b).hexdigest()!=e['evidence_sha256']: return False
    if e['evidence_subject_source_id']!=sid: return False
    if e['evidence_validation_id']!=vid: return False
    if e.get('evidence_ref')!=e.get('evidence_commit','')+':'+e.get('evidence_path',''): return False
    return True
def semantic_ok(data,sid,vid,acceptance=False):
    try: o=json.loads(data.decode('utf-8'))
    except Exception: return False
    if not isinstance(o,dict): return False
    if o.get('protocol_version')!='EVIDENCE-v1': return False
    if o.get('source_id')!=sid or o.get('validation_id')!=vid: return False
    if o.get('validation_result')!='PASSED': return False
    if not o.get('scope') or not o.get('execution_record_id') or not o.get('basis'): return False
    recs=o.get('records')
    if not isinstance(recs,list) or not recs: return False
    vids=[]
    for r in recs:
        if not isinstance(r,dict): return False
        if not isinstance(r.get('record_id'),str) or not r['record_id'].strip(): return False
        if not isinstance(r.get('evidence'),str) or not r['evidence'].strip(): return False
        if r.get('source_id')!=sid: return False
        if r.get('result')!='PASSED': return False
        if acceptance:
            if r.get('validation_id') not in V: return False
            vids.append(r.get('validation_id'))
        else:
            if r.get('validation_id')!=vid: return False
    if acceptance:
        if len(vids)!=len(V) or set(vids)!=set(V): return False
    return True
def semantic_result(data):
    try: return json.loads(data.decode('utf-8')).get('validation_result')
    except Exception: return None
def evidence_verify(e,sid,vid,acceptance=False):
    if not artifact_verify(e,sid,vid): return False
    try: data=resolve(e['evidence_commit'],e['evidence_path'])
    except Exception: return False
    if e.get('evidence_result')!=semantic_result(data): return False
    return semantic_ok(data,sid,vid,acceptance)
def na_ok(k,v): return False  # R11 accepted policy: all seven REQUIRED
def derive(fields,vals,rec,human,acceptance=False):
    fset={k:v for k,v in fields.items() if not k.startswith('_')}; sid=fields.get('_sid')
    fok=set(fset)==set(FKEYS) and all(o['status'] in ('VERIFIED','NOT_APPLICABLE') for o in fset.values())
    fok=fok and all((o.get('evidence') for o in fset.values() if o['status']=='VERIFIED'))
    fok=fok and all(('NOT_APPLICABLE' in o['value'] for o in fset.values() if o['status']=='NOT_APPLICABLE'))
    failed=set(vals)==set(V) and any(o['status']=='FAILED' for o in vals.values())
    vok=set(vals)==set(V)
    for k,o in vals.items():
        if o.get('status')=='PASSED': vok=vok and evidence_verify(o,sid,k)
        elif o.get('status')=='NOT_APPLICABLE': vok=vok and na_ok(k,o)
        else: vok=False
    recok=(rec.get('status')=='PASSED' and set(rec.get('covered_validations',[]))==set(V) and evidence_verify(rec,sid,'independent_acceptance',acceptance=True))
    indep='FAILED' if failed else ('PASSED' if (fok and vok and recok) else 'NOT_STARTED')
    ready=fok and vok and indep=='PASSED' and human=='GRANTED'
    return indep,('READY' if ready else 'NOT_READY'),('ALLOWED' if ready else 'BLOCKED')
