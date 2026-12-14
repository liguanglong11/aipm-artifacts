# EXPERIMENTAL / DISPOSABLE / NOT FOR PRODUCTION
from phase2e_harness import *
import json,subprocess
from pathlib import Path

def J(o): return json.dumps(o,ensure_ascii=False,sort_keys=True)
def fresh(tag):
    reset_store(); d=content('BASE-'+tag); r=make_request('BASE-'+tag,'CREATE',None,d); g=authorize(r,d); rc,o,out,e=execute(g,r,d)
    if not(o and o.get('ok')): raise RuntimeError((o,e))
    return d,status()['target_hash']
def read(path): return sh(f"sudo -n cat '{path}'")[1]
def verify(path, head=None):
    args=['/tmp/b9auditverify',str(path)]+([str(head)] if head else [])
    r=subprocess.run(args,capture_output=True,text=True); return r.returncode,r.stdout.strip()

# F-01: audit chain link/seq validation
d0,h0=fresh('T6-FIX'); d=content('T6-FIX-UPDATE'); r=make_request('T6-FIX-UPDATE','UPDATE',h0,d); g=authorize(r,d); execute(g,r,d); st=status()
audit=read(f'{STORE}/audit/audit.jsonl'); headtxt=read(f'{STORE}/audit/head.json')
Path('tests/audit_fixed.jsonl').write_text(audit); Path('tests/audit_fixed_head.json').write_text(headtxt)
rc,out=verify('tests/audit_fixed.jsonl','tests/audit_fixed_head.json')
record('T6-FIX-CHAIN','new verifier validates self-hash + prev-link + seq + head','rc=%s %s status_seq=%s'%(rc,out,st['audit_seq']),rc==0 and ('records='+str(st['audit_seq'])+' ') in out and 'errors=0' in out)
lines=audit.splitlines()
# middle deletion
mid=lines[:]; del mid[len(mid)//2]; Path('tests/audit_fixed_deleted_middle.jsonl').write_text('\n'.join(mid)+'\n'); rc1,o1=verify('tests/audit_fixed_deleted_middle.jsonl')
record('T6-FIX-MIDDLE-DELETE','deleting a middle record now fails linkage/seq','rc=%s %s'%(rc1,o1),rc1!=0 and ('LINK_MISMATCH' in o1 or 'SEQ_MISMATCH' in o1))
# first deletion
first=lines[1:]; Path('tests/audit_fixed_deleted_first.jsonl').write_text('\n'.join(first)+'\n'); rc2,o2=verify('tests/audit_fixed_deleted_first.jsonl')
record('T6-FIX-FIRST-DELETE','deleting first record fails','rc=%s %s'%(rc2,o2),rc2!=0)
# reorder
sw=lines[:]; sw[1],sw[2]=sw[2],sw[1]; Path('tests/audit_fixed_reordered.jsonl').write_text('\n'.join(sw)+'\n'); rc3,o3=verify('tests/audit_fixed_reordered.jsonl')
record('T6-FIX-REORDER','reordering records fails','rc=%s %s'%(rc3,o3),rc3!=0)
# tail truncation with head
tr=lines[:-2]; Path('tests/audit_fixed_tail_truncated.jsonl').write_text('\n'.join(tr)+'\n'); rc4,o4=verify('tests/audit_fixed_tail_truncated.jsonl','tests/audit_fixed_head.json')
record('T6-FIX-TAIL-HEAD','tail truncation fails against supplied head','rc=%s %s'%(rc4,o4),rc4!=0 and ('HEAD_' in o4 or 'SEQ_' in o4))
# tail + head rollback is still accepted: declared admin rewrite limitation
hh=json.loads(headtxt); last=json.loads(tr[-1]); hh2={'seq':len(tr),'hash':last['hash']}; Path('tests/audit_fixed_head_rollback.json').write_text(json.dumps(hh2))
rc5,o5=verify('tests/audit_fixed_tail_truncated.jsonl','tests/audit_fixed_head_rollback.json')
record('T6-FIX-HEAD-ROLLBACK','tail truncation + matching head rewrite still passes: root/admin rewrite is outside guarantee','rc=%s %s'%(rc5,o5),rc5==0 and 'errors=0' in o5)

# F-02: FD leak fixed; perform three updates and count target FDs
d0,h0=fresh('T4-FD'); cur=h0
for i in range(3):
    dd=content('T4-FD-'+str(i)); rr=make_request('T4-FD-'+str(i),'UPDATE',cur,dd); gg=authorize(rr,dd); q=execute(gg,rr,dd)[1];
    if not(q and q.get('ok')): raise RuntimeError(q)
    cur=status()['target_hash']
rc,out,e=sh("pid=$(pgrep -u b9broker -f '/Library/Application Support/AIPM-B9Test/bin/b9brokerd' | head -1); echo pid=$pid; sudo -n lsof -p $pid 2>/dev/null | grep -F 'AIPM-B9Test/store/current/B9_TEST_TARGET.txt' | wc -l")
record('F-02-FD-LEAK-FIX','no target FDs leaked after 3 successful updates','lsof_target_fd_count='+out.strip(),out.strip().splitlines()[-1].strip()=='0')

# F-03: parent swap after authorize is rejected at execute revalidation
d0,h0=fresh('T4-TOCTOU'); d=content('T4-TOCTOU'); r=make_request('T4-TOCTOU','UPDATE',h0,d); g=authorize(r,d)
root(f"mkdir -p /tmp/b9_toctou_parent; cp '{TARGET}' /tmp/b9_toctou_parent/B9_TEST_TARGET.txt; mv '{STORE}/current' '{STORE}/current.real'; ln -s /tmp/b9_toctou_parent '{STORE}/current'")
rc,o,out,e=execute(g,r,d); outside=root("cat /tmp/b9_toctou_parent/B9_TEST_TARGET.txt")[1]
record('F-03-PARENT-TOCTOU-FIX','parent swap after authorization rejected at execute path revalidation','reply='+J(o)+' outside_written='+str(outside!=d0.decode()),bool(o and o.get('error')=='TARGET_PATH_REVALIDATION_FAILED' and outside==d0.decode()))
# restore/reset for next check
reset_store()

# F-05: malformed admin authorize no crash
d=content('T4-BADTYPE'); r=make_request('T4-BADTYPE','CREATE',None,d); r['authorization_state']=123
rc,o,out,e=xpc('authorizer',{'action':'authorize','request':r,'content_b64':base64.b64encode(d).decode()}); st=status()
record('F-05-ADMIN-BADTYPE','numeric authorization_state returns error, broker stays up','reply='+J(o),bool(o and o.get('error')=='BAD_TYPE_authorization_state' and st.get('ok')))
print('DONE_GROUP_G')
Path('tests/group_g_results.json').write_text(json.dumps(LOG,ensure_ascii=False,indent=2))
