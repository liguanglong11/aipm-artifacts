import json,hashlib,re
G=json.load(open('UPDATED_TEST_GATE_MATRIX.json'))['gates']
MATRIX=json.load(open('/tmp/r21_phase2a2b-readiness/UPDATED_SOURCE_DATAFLOW_MATRIX.json'))['sites']
V=['static_mapping_status','dataflow_verification_status','positive_test_status','negative_test_status','json_output_validation_status','human_output_validation_status','dedup_validation_status']
VKEYS=['evidence_ref','evidence_commit','evidence_path','evidence_sha256','evidence_subject_source_id','evidence_validation_id','evidence_result']
AKEYS=['applicability_status','applicability_reason','applicability_evidence_ref','applicability_reviewer','applicability_decision_id']
FKEYS=['ir_object_or_comparison','expected_source','actual_source','condition_source','source_token_source','source_evidence_source','expected_canonical_rule']
C='8be98cd083fea74f5d52a4c94733d297ec5f0672'
P='reports/round21/phase2a2d-readiness/EVIDENCE_GATE_CLOSURE_REPORT.md'
S=hashlib.sha256(open('/tmp/r21_2a2d_remote/EVIDENCE_GATE_CLOSURE_REPORT.md','rb').read()).hexdigest()
FIX={(C,P):open('/tmp/r21_2a2d_remote/EVIDENCE_GATE_CLOSURE_REPORT.md','rb').read()}
def resolve(c,p): return FIX.get((c,p))
def verify_evidence(e,sid,vid):
    if not isinstance(e,dict): return False
    if not all(e.get(k) for k in VKEYS): return False
    if not re.fullmatch(r'[0-9a-f]{40}',e['evidence_commit']): return False
    b=resolve(e['evidence_commit'],e['evidence_path'])
    if b is None: return False
    if hashlib.sha256(b).hexdigest()!=e['evidence_sha256']: return False
    if e['evidence_subject_source_id']!=sid: return False
    if e['evidence_validation_id']!=vid: return False
    return e['evidence_result']=='PASSED'
def na_ok(k,v): return False  # all seven validations are REQUIRED for every site
def derive(fields,vals,rec,human):
    fset={k:v for k,v in fields.items() if not k.startswith('_')}; sid=fields.get('_sid')
    fok=set(fset)==set(FKEYS) and all(o['status'] in ('VERIFIED','NOT_APPLICABLE') for o in fset.values())
    fok=fok and all((o.get('evidence') for o in fset.values() if o['status']=='VERIFIED'))
    fok=fok and all(('NOT_APPLICABLE' in o['value'] for o in fset.values() if o['status']=='NOT_APPLICABLE'))
    failed=set(vals)==set(V) and any(o['status']=='FAILED' for o in vals.values())
    vok=set(vals)==set(V)
    for k,o in vals.items():
        if o.get('status')=='PASSED': vok=vok and verify_evidence(o,sid,k)
        elif o.get('status')=='NOT_APPLICABLE': vok=vok and na_ok(k,o)
        else: vok=False
    recok=(rec.get('status')=='PASSED' and set(rec.get('covered_validations',[]))==set(V) and verify_evidence(rec,sid,'independent_acceptance'))
    indep='FAILED' if failed else ('PASSED' if (fok and vok and recok) else 'NOT_STARTED')
    ready=fok and vok and indep=='PASSED' and human=='GRANTED'
    return indep,('READY' if ready else 'NOT_READY'),('ALLOWED' if ready else 'BLOCKED')
