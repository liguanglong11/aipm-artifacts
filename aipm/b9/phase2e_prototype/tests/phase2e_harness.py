#!/usr/bin/env python3
# EXPERIMENTAL / DISPOSABLE / NOT FOR PRODUCTION
# Phase 2E disposable VM test harness. Not production.
import base64, hashlib, json, os, secrets, subprocess, sys, time, uuid
from pathlib import Path

WORK=Path('/Users/wang/Downloads/AIPM-Workspace/.b9_phase2e_work')
KEY=str(WORK/'guest_key'); HOST='b9admin@192.168.64.2'
APP='/Library/Application Support/AIPM-B9Test'
BIN=APP+'/bin'; STORE=APP+'/store'; TARGET=STORE+'/current/B9_TEST_TARGET.txt'
SSH=['ssh','-i',KEY,'-o','StrictHostKeyChecking=no','-o','UserKnownHostsFile=/dev/null','-o','LogLevel=ERROR',HOST]
LAUNCH='system/com.aipm.b9.testbroker'
LOG=[]

def sh(cmd, data=None, timeout=120):
    r=subprocess.run(SSH+[cmd], input=data, text=True, capture_output=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr

def root(script, timeout=120):
    return sh('sudo -n /bin/sh -s', script, timeout)

def client_sh(script, timeout=120):
    return sh('sudo -n -u b9client /bin/sh -s', script, timeout)

def record(tid, expected, actual, cond, evidence=''):
    row={'id':tid,'expected':expected,'actual':actual,'pass':bool(cond),'evidence':evidence}
    LOG.append(row); print('REC',json.dumps(row,ensure_ascii=False)); return row

def parse_reply(out):
    for line in reversed(out.splitlines()):
        line=line.strip()
        if line.startswith('{'):
            try:return json.loads(line)
            except Exception:pass
    return None

def xpc(role, payload):
    s=json.dumps(payload,separators=(',',':'))
    if role=='authorizer':
        cmd=f"'{BIN}/b9authorizer' -"
    elif role=='client':
        cmd=f"sudo -n -u b9client '{BIN}/b9client' -"
    elif role=='rogue':
        cmd=f"'{BIN}/b9rogue' -"
    else: raise ValueError(role)
    rc,o,e=sh(cmd,s)
    return rc,parse_reply(o),o,e

def status():
    rc,o,out,e=xpc('authorizer',{'action':'status'}); assert o is not None,(rc,out,e); return o

def reset_store(wait=True):
    script=f"""set +e
sudo -n launchctl bootout {LAUNCH} 2>/dev/null
sudo -n rm -rf '{STORE}'
sudo -n mkdir -p '{STORE}/current' '{STORE}/tmp' '{STORE}/backup' '{STORE}/journal' '{STORE}/evidence' '{STORE}/audit' '{STORE}/state/grants' '{STORE}/logs'
sudo -n chown -R b9broker:staff '{STORE}'
sudo -n chmod -R go-rwx '{STORE}'
sudo -n launchctl bootstrap system /Library/LaunchDaemons/com.aipm.b9.testbroker.plist
sudo -n launchctl enable {LAUNCH}
"""
    rc,o,e=sh('sudo -n /bin/sh -s',script,timeout=120)
    if wait:
        for i in range(20):
            try:
                st=status()
                if st and st.get('ok'): return st
            except Exception: pass
            time.sleep(0.5)
        raise RuntimeError('broker not ready after reset: '+str((rc,o,e)))
    return None

def h(b): return hashlib.sha256(b).hexdigest()
def content(tag): return ('B9-PHASE2E '+tag+'\n').encode()

def make_request(tag, op, pre, data, ttl=3600, change_id=None, overrides=None):
    r={'change_id':change_id or ('CHG-'+tag), 'request_id':str(uuid.uuid4()), 'caller':'com.aipm.b9.testclient',
       'target_path':TARGET, 'operation':op, 'expected_pre_hash':pre if pre else 'ABSENT',
       'expected_post_hash':h(data), 'expiration':str(int(time.time())+ttl),
       'nonce':secrets.token_hex(16), 'idempotency_key':'IDEM-'+tag,
       'authorization_state':'ACTIVE', 'audit_reference':'AUDIT-'+tag}
    if overrides: r.update(overrides)
    return r

def authorize(r, data):
    rc,o,out,e=xpc('authorizer',{'action':'authorize','request':r,'content_b64':base64.b64encode(data).decode()})
    if o is None: raise RuntimeError(('authorize no json',rc,out,e))
    return o

def execute(g, r, data, fault=None):
    p={'action':'execute','grant_id':g['grant_id'],'token':g['token'],'request':r,'content_b64':base64.b64encode(data).decode()}
    if fault: p['__fault']=fault
    rc,o,out,e=xpc('client',p)
    return rc,o,out,e

def update_via_broker(tag, newdata):
    st=status(); pre=st['target_hash']; r=make_request(tag,'UPDATE',pre,newdata); g=authorize(r,newdata); rc,o,out,e=execute(g,r,newdata); return r,g,o

def sha(b): return hashlib.sha256(b).hexdigest()

if __name__=='__main__':
    print('status',json.dumps(status(),indent=2))
