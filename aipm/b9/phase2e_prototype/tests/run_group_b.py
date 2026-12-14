# EXPERIMENTAL / DISPOSABLE / NOT FOR PRODUCTION
from phase2e_harness import *
import copy,json,time
from pathlib import Path

def J(o): return json.dumps(o,ensure_ascii=False,sort_keys=True)
def fresh(tag):
    reset_store()
    d=content('BASE-'+tag); r=make_request('BASE-'+tag,'CREATE',None,d); g=authorize(r,d); rc,o,out,e=execute(g,r,d)
    if not (o and o.get('ok')): raise RuntimeError(('base',o,e))
    return d,status()['target_hash']
def getstatus():
    try:return status()
    except Exception:return None
def wait_epoch(gt):
    for i in range(40):
        st=getstatus()
        if st and st.get('epoch',0)>gt: return st
        time.sleep(.5)
    return None

# Field mutation
d0,h0=fresh('T3-MUT'); d=content('T3-MUT'); r=make_request('T3-MUT','UPDATE',h0,d); g=authorize(r,d); r2=copy.deepcopy(r); r2['change_id']='CHG-OTHER'
rc,o,out,e=execute(g,r2,d); st=status()
record('T3-FIELD-MUTATION','execute altered change_id rejected; target unchanged','reply='+J(o)+' hash_unchanged='+str(st['target_hash']==h0),bool(o and o.get('error')=='AUTHORIZATION_MISMATCH' and st['target_hash']==h0))
# Revoke
d,hrev=fresh('T3-REV'); r=make_request('T3-REV','UPDATE',hrev,d); g=authorize(r,d); rv=xpc('authorizer',{'action':'revoke','grant_id':g['grant_id']})[1]; rc,o,out,e=execute(g,r,d)
record('T3-REVOKE','revoked grant rejected','revoke='+J(rv)+' execute='+J(o),bool(rv and rv.get('ok') and o and o.get('error')=='REVOKED'))
# Expiry
reset_store(); base=content('BASE-T3-EXP'); rb=make_request('BASE-T3-EXP','CREATE',None,base); gb=authorize(rb,base); execute(gb,rb,base); h0=status()['target_hash']
d=content('T3-EXP'); r=make_request('T3-EXP','UPDATE',h0,d,ttl=4); g=authorize(r,d); time.sleep(5); rc,o,out,e=execute(g,r,d)
record('T3-EXPIRY','grant past expiration rejected','reply='+J(o),bool(o and o.get('error')=='EXPIRED'))
# Cross-change ID (fresh)
d0,h0=fresh('T3-XCH'); d=content('T3-XCH'); r=make_request('T3-XCH','UPDATE',h0,d); g=authorize(r,d); r2=copy.deepcopy(r); r2['change_id']='CHG-DIFFERENT'
rc,o,out,e=execute(g,r2,d); record('T3-CROSS-CHANGE','grant bound to Change ID cannot execute another','reply='+J(o),bool(o and o.get('error')=='AUTHORIZATION_MISMATCH'))
# Idempotent duplicate
d0,h0=fresh('T3-IDEM'); d=content('T3-IDEM'); r=make_request('T3-IDEM','UPDATE',h0,d); g=authorize(r,d); rc,o,out,e=execute(g,r,d); rc2,o2,out2,e2=execute(g,r,d); st=status()
record('T3-IDEMPOTENT','second identical execute returns stored result without rewrite','first='+J(o)+' second='+J(o2)+' hash_ok='+str(st['target_hash']==h(d)),bool(o and o.get('ok') and o2 and o2.get('ok') and o2.get('idempotent')==True and o2.get('tx_id')==o.get('tx_id') and st['target_hash']==h(d)))
# Crash after consume -> no re-execute
d0,h0=fresh('T3-CRASH'); d=content('T3-CRASH'); r=make_request('T3-CRASH','UPDATE',h0,d); g=authorize(r,d); old=status()['epoch']
rc,o,out,e=execute(g,r,d,fault='after_consume'); st=wait_epoch(old)
rc2,o2,out2,e2=execute(g,r,d); st2=status()
record('T3-CRASH-NO-DUPLICATE','SIGKILL after grant consumption: retry denied; no target write','initial_epoch='+str(old)+' new_epoch='+str(st and st.get('epoch'))+' retry='+J(o2)+' target_unchanged='+str(st2['target_hash']==h0),bool(st and st.get('epoch',0)>old and o2 and o2.get('error') in ('STALE_EPOCH','ALREADY_CONSUMED') and st2['target_hash']==h0))
print('DONE_GROUP_B')
Path('tests/group_b_results.json').write_text(json.dumps(LOG,ensure_ascii=False,indent=2))
