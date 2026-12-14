# EXPERIMENTAL / DISPOSABLE / NOT FOR PRODUCTION
from phase2e_harness import *
import json,shlex,subprocess,time
from pathlib import Path

def J(o): return json.dumps(o,ensure_ascii=False,sort_keys=True)
st=reset_store(); d0=content('BASE-QBASE'); r0=make_request('BASE-QBASE','CREATE',None,d0); g0=authorize(r0,d0); print('base',execute(g0,r0,d0)[1]); old=status()['epoch']; h0=h(d0)
script=f'''exec 3>>"{TARGET}"
echo READY > /tmp/b9_q_ready
sleep 30
printf 'Q_CHILD_WROTE\\n' >&3
'''
root('rm -f /tmp/b9_q_ready')
p=subprocess.Popen(SSH+['sudo -n -u b9broker /bin/sh -c '+shlex.quote(script)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
for _ in range(80):
    if sh('test -f /tmp/b9_q_ready && echo READY || true')[1].strip()=='READY': break
    time.sleep(.2)
pre_lsof=sh("lsof -u b9broker 2>/dev/null | grep -F 'AIPM-B9Test/store' | head -3")[1]
rc,out,err=root('/Library/Application\\ Support/AIPM-B9Test/bin/b9quiesce.sh')
# wait new broker
time.sleep(2)
try: st2=status()
except Exception: st2=None
p.wait(timeout=10) if p.poll() is None else None
record('T5-QUIESCE-GATE','root/admin gate kills old broker-UID children and verifies no store FD; new epoch starts; no old write','rc=%s out=%s pre_fds=%s post_epoch=%s target_unchanged=%s'%(rc,out.strip(),pre_lsof.strip(),st2 and st2.get('epoch'),st2 and st2['target_hash']==h0),rc==0 and 'QUIESCE_OK' in out and st2 and st2.get('epoch',0)>old and st2['target_hash']==h0)
print('DONE_QUIESCE')
Path('tests/group_d_quiesce_results.json').write_text(json.dumps(LOG,ensure_ascii=False,indent=2))
