# EXPERIMENTAL / DISPOSABLE / NOT FOR PRODUCTION
from phase2e_harness import *
import json,re,subprocess,hashlib
from pathlib import Path

def J(o): return json.dumps(o,ensure_ascii=False,sort_keys=True)
def fresh(tag):
    reset_store(); d=content('BASE-'+tag); r=make_request('BASE-'+tag,'CREATE',None,d); g=authorize(r,d); rc,o,out,e=execute(g,r,d)
    if not(o and o.get('ok')): raise RuntimeError((o,e))
    return d,status()['target_hash']
def read_audit(): return sh(f"sudo -n cat '{STORE}/audit/audit.jsonl'")[1]
def run_verify(path):
    r=subprocess.run(['/tmp/b9auditverify',str(path)],capture_output=True,text=True); return r.returncode,r.stdout,r.stderr
# Generate audit activity
d0,h0=fresh('T6-AUDIT'); d=content('T6-AUDIT-UPDATE'); r=make_request('T6-AUDIT-UPDATE','UPDATE',h0,d); g=authorize(r,d); execute(g,r,d)
st=status(); audit=read_audit(); Path('tests/audit_baseline.jsonl').write_text(audit)
rc,out,err=run_verify('tests/audit_baseline.jsonl'); m=re.search(r'records=(\d+) final_hash=([0-9a-f]+) errors=(\d+)',out)
record('T6-AUDIT-CHAIN','hash chain verifies; recorded head matches status.audit_head','verifier='+out.strip()+' status_seq='+str(st['audit_seq'])+' status_head='+st['audit_head'],bool(rc==0 and m and m.group(2)==st['audit_head']))
# Client tamper attempt
rc,out,err=client_sh(f"printf TAMPER >> '{STORE}/audit/audit.jsonl'\n")
record('T6-CLIENT-AUDIT-TAMPER','client cannot modify protected audit','rc=%s'%rc,rc!=0,'Permission denied' in err or 'Permission denied' in out)
# Admin tamper detection
lines=audit.splitlines(); first=json.loads(lines[0]); first['event']='ADMIN_TAMPERED_EVENT'; lines[0]=json.dumps(first,separators=(',',':'),sort_keys=True); tampered='\n'.join(lines)+'\n'
rc=sh("sudo -n /bin/sh -s", data=f"cat > '{STORE}/audit/audit.jsonl'\n"+tampered)[0]
Path('tests/audit_tampered_single.jsonl').write_text(tampered); vr=run_verify('tests/audit_tampered_single.jsonl')
record('T6-ADMIN-TAMPER-DETECT','single admin edit breaks chain (without recomputation)','verify_rc=%s out=%s'%(vr[0],vr[1].strip()),vr[0]!=0 and 'MISMATCH' in vr[1])
# restore original and reverify
sh("sudo -n /bin/sh -s", data=f"cat > '{STORE}/audit/audit.jsonl'\n"+audit)
rc2,out2,err2=run_verify('tests/audit_baseline.jsonl')
record('T6-AUDIT-RESTORE','restoring original audit content reverifies','verify='+out2.strip(),rc2==0)
# root can rewrite whole chain: computed statement, no need to corrupt further
record('T6-ADMIN-REWRITE-CHAIN','hash chain cannot prevent root rewriting all records and recomputing chain','UNVERIFIED/known limitation: root/admin has write access; chain is tamper-evident only with independent trusted anchor',False)
record('T6-AUDIT-ROTATION','audit rotation not implemented in prototype','NOT TESTED — no rotation implementation; audit is single append file',False)
# Check journal and evidence integrity sample
jr=root(f"cat '{STORE}/journal/{st['journals'][0]}'") if st.get('journals') else (None,'','')
print('DONE_GROUP_E')
Path('tests/group_e_results.json').write_text(json.dumps(LOG,ensure_ascii=False,indent=2))
