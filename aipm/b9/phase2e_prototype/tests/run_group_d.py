# EXPERIMENTAL / DISPOSABLE / NOT FOR PRODUCTION
from phase2e_harness import *
import concurrent.futures,json,shlex,subprocess,time,uuid
from pathlib import Path

def J(o): return json.dumps(o,ensure_ascii=False,sort_keys=True)
def fresh(tag):
    reset_store(); d=content('BASE-'+tag); r=make_request('BASE-'+tag,'CREATE',None,d); g=authorize(r,d); rc,o,out,e=execute(g,r,d)
    if not (o and o.get('ok')): raise RuntimeError((o,e))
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

# Concurrency: 8 simultaneous same-grant requests
d0,h0=fresh('T5-CONC'); d=content('T5-CONC'); r=make_request('T5-CONC','UPDATE',h0,d); g=authorize(r,d); payload={'action':'execute','grant_id':g['grant_id'],'token':g['token'],'request':r,'content_b64':base64.b64encode(d).decode()}
def fire(i):
    rc,o,out,e=xpc('client',payload); return i,o
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex: results=list(ex.map(fire,range(8)))
oks=[o for i,o in results if o and o.get('ok') and not o.get('idempotent')]
idem=[o for i,o in results if o and o.get('idempotent')]
errs=[o for i,o in results if o and not o.get('ok')]
st=status()
record('T5-CONCURRENT','only one non-idempotent success; others idempotent/BUSY/denied; one target write','non_idem=%s idem=%s errors=%s'%(len(oks),len(idem),[o.get('error') for o in errs]),len(oks)==1 and st['target_hash']==h(d) and all((o.get('idempotent')==True) or (o.get('ok')==False) for i,o in results if not (o and o.get('ok') and not o.get('idempotent'))))
# Stale grant after broker restart
d0,h0=fresh('T5-STALE'); d=content('T5-STALE'); r=make_request('T5-STALE','UPDATE',h0,d); g=authorize(r,d); old=status()['epoch']
root('launchctl kickstart -k system/com.aipm.b9.testbroker')
st=wait_epoch(old); rc,o,out,e=execute(g,r,d); st2=status()
record('T5-STALE-EPOCH','unexecuted grant becomes STALE_EPOCH after broker restart; target unchanged','epoch %s→%s reply=%s unchanged=%s'%(old,st and st.get('epoch'),J(o),st2['target_hash']==h0),bool(st and st.get('epoch',0)>old and o and o.get('error')=='STALE_EPOCH' and st2['target_hash']==h0))
# Same-principal direct write (epoch does not fence)
d0,h0=fresh('T5-SAMEPRINCIPAL'); rc,out,e=sh('sudo -n -u b9broker /bin/sh -s',f"printf 'BROKER_UID_WROTE\\n' >> \"{TARGET}\"\n")
st=status(); record('T5-SAME-PRINCIPAL-WRITE','same broker UID process can write target; epoch is not a kernel fence','rc=%s hash=%s'%(rc,st['target_hash']),rc==0 and st['target_hash']!=h0)
# Old broker-principal child survives launchctl restart and writes through old FD
reset_store(); d0=content('BASE-T5-OLDCHILD'); rb=make_request('BASE-T5-OLDCHILD','CREATE',None,d0); gb=authorize(rb,d0); execute(gb,rb,d0); old=status()['epoch']
script=f'''exec 3>>"{TARGET}"
echo READY > /tmp/b9_oldchild_ready
sleep 8
printf 'OLDCHILD_WROTE\\n' >&3
'''
root('rm -f /tmp/b9_oldchild_ready /tmp/b9_oldchild.log')
cmd='sudo -n -u b9broker /bin/sh -c '+shlex.quote(script)
p=subprocess.Popen(SSH+[cmd],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
for _ in range(80):
    rr=sh('test -f /tmp/b9_oldchild_ready && echo READY || true')
    if rr[1].strip()=='READY': break
    time.sleep(.2)
root('launchctl kickstart -k system/com.aipm.b9.testbroker')
st=wait_epoch(old)
alive=sh("ps -axo pid,user,command | awk '$2==\"b9broker\" && /bin\\/sh -c/ {print}' | head -2")[1]
p.wait(timeout=30)
st2=status()
record('T5-OLD-CHILD','launchctl restart leaves old b9broker child alive; it writes via old FD; epoch does not fence it','child_alive='+J(alive.strip())+' target_hash_changed='+str(st2['target_hash']!=h(d0)),bool(st and st.get('epoch',0)>old and st2['target_hash']!=h(d0) and ('b9broker' in alive)))
# Clean up any broker-UID children, then leave a clean store
root('launchctl bootout system/com.aipm.b9.testbroker 2>/dev/null || true; pkill -u b9broker 2>/dev/null || true; sleep 1; pgrep -u b9broker >/dev/null && echo REMAINS || true')
print('DONE_GROUP_D')
Path('tests/group_d_results.json').write_text(json.dumps(LOG,ensure_ascii=False,indent=2))
