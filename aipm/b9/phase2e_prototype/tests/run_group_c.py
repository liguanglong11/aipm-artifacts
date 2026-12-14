# EXPERIMENTAL / DISPOSABLE / NOT FOR PRODUCTION
from phase2e_harness import *
import json,time
from pathlib import Path

def J(o): return json.dumps(o,ensure_ascii=False,sort_keys=True)
def fresh(tag):
    st=reset_store(); d=content('BASE-'+tag); r=make_request('BASE-'+tag,'CREATE',None,d); g=authorize(r,d); rc,o,out,e=execute(g,r,d)
    if not (o and o.get('ok')): raise RuntimeError(('base',o,e))
    return d,status()['target_hash']
def getstatus():
    try:return status()
    except Exception:return None
def wait_epoch(gt):
    for _ in range(60):
        st=getstatus()
        if st and st.get('epoch',0)>gt:return st
        time.sleep(.5)
    return None

# Pre-hash mismatch
d0,h0=fresh('T4-PREHASH'); d=content('T4-PREHASH'); r=make_request('T4-PREHASH','UPDATE','0'*64,d); g=authorize(r,d); rc,o,out,e=execute(g,r,d); st=status()
record('T4-PREHASH','expected_pre_hash mismatch rejected; target unchanged','reply='+J(o)+' unchanged='+str(st['target_hash']==h0),bool(o and o.get('error')=='PRE_HASH_MISMATCH' and st['target_hash']==h0))
# CREATE no-replace exists
r=make_request('T4-CREATE-EXISTS','CREATE',None,content('T4-CREATE-EXISTS')); g=authorize(r,content('T4-CREATE-EXISTS')); rc,o,out,e=execute(g,r,content('T4-CREATE-EXISTS'))
record('T4-CREATE-NOREPLACE','CREATE on existing target denied (no replace)','reply='+J(o),bool(o and o.get('error')=='TARGET_EXISTS'))
# Authorize content mismatch
r=make_request('T4-POST-MISMATCH','UPDATE',h0,content('T4-POST-MISMATCH'),overrides={'expected_post_hash':'00'*32}); g=authorize(r,content('T4-POST-MISMATCH'))
record('T4-POST-MISMATCH','authorize rejects content not matching expected_post_hash','reply='+J(g),bool(g.get('ok')==False and g.get('error')=='AUTHORIZE_CONTENT_HASH_MISMATCH'))
# Fault before replace
d0,h0=fresh('T4-BEFORE'); d=content('T4-BEFORE'); r=make_request('T4-BEFORE','UPDATE',h0,d); g=authorize(r,d); old=status()['epoch']; rc,o,out,e=execute(g,r,d,fault='before_replace'); st=wait_epoch(old)
target_unchanged=st and st['target_hash']==h0; block=st and st.get('blocked') is not None
jname=(st or {}).get('blocked',{}).get('tx_id')
jstate=None
if jname:
    jr=root(f"cat '{STORE}/journal/{jname}.json'")
    if jr[0]==0:
        try:jstate=json.loads(jr[1]).get('state')
        except Exception:pass
record('T4-FAULT-BEFORE-REPLACE','SIGKILL before rename: target unchanged; recovery BLOCKED; no auto resume','epoch=%s target_unchanged=%s blocked=%s journal=%s'%(st and st.get('epoch'),target_unchanged,block,jstate),bool(st and st.get('epoch',0)>old and target_unchanged and block and jstate=='RECOVERY_BLOCKED'))
# New execute after blocked fails closed
d2=content('T4-AFTERBLOCK'); r2=make_request('T4-AFTERBLOCK','UPDATE',h0,d2); g2=authorize(r2,d2); rc,o2,out,e=execute(g2,r2,d2)
record('T4-BLOCKED-FAIL-CLOSED','after recovery BLOCKED, new valid grant cannot write','reply='+J(o2),bool(o2 and o2.get('error')=='RECOVERY_BLOCKED'))
# Fault after replace
d0,h0=fresh('T4-AFTER'); d=content('T4-AFTER'); r=make_request('T4-AFTER','UPDATE',h0,d); g=authorize(r,d); old=status()['epoch']; rc,o,out,e=execute(g,r,d,fault='after_replace'); st=wait_epoch(old); target_changed=st and st['target_hash']==h(d); block=st and st.get('blocked') is not None
record('T4-FAULT-AFTER-REPLACE','SIGKILL after rename: target is new; recovery BLOCKED; no auto-complete','epoch=%s target_changed=%s blocked=%s'%(st and st.get('epoch'),target_changed,block),bool(st and st.get('epoch',0)>old and target_changed and block))
# fsync / power-loss not directly verifiable
record('T4-FSYNC-POWERLOSS','fsync calls present but actual power loss/durability not simulated','UNVERIFIED — process-kill simulation only; no power loss/filesystem crash test',False)
print('DONE_GROUP_C')
Path('tests/group_c_results.json').write_text(json.dumps(LOG,ensure_ascii=False,indent=2))
