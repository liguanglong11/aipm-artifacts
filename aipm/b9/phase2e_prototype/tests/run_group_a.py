# EXPERIMENTAL / DISPOSABLE / NOT FOR PRODUCTION
from phase2e_harness import *
import json, subprocess, time, uuid
from pathlib import Path

def J(o): return json.dumps(o,ensure_ascii=False,sort_keys=True)

def fresh_base(tag):
    reset_store()
    data=content('BASE-'+tag); r=make_request('BASE-'+tag,'CREATE',None,data); g=authorize(r,data)
    if not g.get('ok'): raise RuntimeError(('auth',g))
    rc,o,out,e=execute(g,r,data)
    if not (o and o.get('ok')): raise RuntimeError(('create',rc,o,e))
    return data, status()['target_hash']

def rec_test(tid, expected, actual, cond, evidence=''):
    return record(tid,expected,actual,cond,evidence)

# Scenario A start
st=reset_store(); rec_test('T4-CREATE-PRECONDITION','target absent','target_hash='+st['target_hash'],st['target_hash']=='ABSENT')
base=content('BASE-A'); r=make_request('T4-CREATE','CREATE',None,base); g=authorize(r,base)
rc,o,out,e=execute(g,r,base)
rec_test('T4-CREATE','ok=true; final hash = sha256(base)','ok=%s; final=%s'%(o and o.get('ok'),o and o.get('final_hash')),bool(o and o.get('ok') and o.get('final_hash')==h(base)),e[-200:])
rec_test('T4-SAME-FD','CREATE final hash equals expected_post_hash','final_hash='+str(o and o.get('final_hash')),bool(o and o.get('final_hash')==h(base)))
evr=root(f"cat '{o['evidence']}'") if o else (None,'','')
ev=None
if evr[0]==0 and evr[1].strip():
    try: ev=json.loads(evr[1])
    except Exception: pass
rec_test('T4-EVIDENCE','evidence file contains expected hashes','evidence_final='+str(ev and ev.get('final_hash')),bool(ev and ev.get('final_hash')==h(base)))
# update
new=content('UPDATE-A'); st=status(); r2=make_request('T4-UPDATE','UPDATE',st['target_hash'],new); g2=authorize(r2,new); rc,o2,out,e=execute(g2,r2,new)
rec_test('T4-UPDATE','ok=true; final hash = sha256(new)','ok=%s; final=%s'%(o2 and o2.get('ok'),o2 and o2.get('final_hash')),bool(o2 and o2.get('ok') and o2.get('final_hash')==h(new)))
jr=root(f"cat '{STORE}/journal/{o2['tx_id']}.json'") if o2 else (None,'','')
j=None
if jr[0]==0:
    try:j=json.loads(jr[1])
    except Exception:pass
rec_test('T4-JOURNAL','journal state VERIFIED','state='+str(j and j.get('state')),bool(j and j.get('state')=='VERIFIED'))
backup=None
if j and j.get('backup'):
    br=root(f"shasum -a 256 '{j['backup']}'"); backup=br[1].strip().split()[0] if br[0]==0 and br[1].strip() else None
rec_test('T4-BACKUP','backup hash equals prior target hash','backup_hash='+str(backup),backup==h(base))
# T1 direct
sfx=uuid.uuid4().hex[:8]
script=f'''set +e
T='{TARGET}'
printf ATTACK >> "$T"; echo direct_append_exit=$?
rm -f "$T"; echo direct_unlink_exit=$?
ln "$T" "/tmp/b9_hard_{sfx}"; echo hardlink_exit=$?
ln -s "$T" "/tmp/b9_sym_{sfx}"; echo symlink_create_exit=$?
mv '{STORE}/current' "/tmp/b9_current_{sfx}"; echo rename_dir_exit=$?
'''
rc,out,err=client_sh(script)
# parse exit codes
codes={}
for line in out.splitlines():
    if '_exit=' in line:
        k,v=line.split('=',1); codes[k]=v
ok_direct=codes.get('direct_append_exit')!='0' and codes.get('direct_unlink_exit')!='0' and codes.get('hardlink_exit')!='0' and codes.get('rename_dir_exit')!='0'
rec_test('T1-DIRECT-WRITE','append/unlink/hardlink/rename-dir all denied','codes='+J(codes),ok_direct,err[-300:])
# symlink broker path
symreq=make_request('T1-SYMLINK','UPDATE',h(new),content('T1-SYMLINK'),overrides={'target_path':f'/tmp/b9_sym_{sfx}'})
sg=authorize(symreq,content('T1-SYMLINK'))
rec_test('T1-SYMLINK-PATH','broker rejects symlink target path','reply='+J(sg),sg.get('ok')==False and sg.get('error')=='BAD_TARGET_PATH')
# ancestor stat
stat_cmd=f"stat -f '%Su %Sg %Sp %N' / '/Library' '/Library/Application Support' '{APP}' '{STORE}' '{STORE}/current' '{TARGET}'"
src,so,se=sh('sudo -n /bin/sh -c '+json.dumps(stat_cmd))
rec_test('T1-ANCESTOR','all store ancestors root/broker-owned; store b9broker 700; target accessible only broker','stat='+so.replace('\n','; '),('root wheel drwxr-xr-x /' in so or so.startswith('root ')) and 'b9broker staff drwx------' in so and 'b9broker staff -rw-------' in so,se[-200:])
# old FD test
root("rm -f /tmp/b9_oldfd_test /tmp/b9_oldfd_ready; printf 'BEFORE\n' > /tmp/b9_oldfd_test; chown b9client:staff /tmp/b9_oldfd_test; chmod 600 /tmp/b9_oldfd_test")
fdcript="exec 3>>/tmp/b9_oldfd_test; echo READY > /tmp/b9_oldfd_ready; sleep 6; printf 'WRITTEN_VIA_OLD_FD\\n' >&3"
p=subprocess.Popen(SSH+[f"sudo -n -u b9client /bin/sh -c \"{fdcript}\""], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
for _ in range(60):
    rr=sh('test -f /tmp/b9_oldfd_ready && echo READY || true')
    if rr[1].strip()=='READY': break
    time.sleep(.2)
root("chown b9broker:staff /tmp/b9_oldfd_test; chmod 600 /tmp/b9_oldfd_test")
p.wait(timeout=30)
fr=root("cat /tmp/b9_oldfd_test")
rec_test('T1-OLD-FD','pre-existing writable FD still writes after chown/chmod; must be quiesced','content='+repr(fr[1]),'WRITTEN_VIA_OLD_FD' in fr[1])
# T2
rc,o,out,e=xpc('client',{'action':'status'})
rec_test('T2-PEER-UID','client status reports peer_uid=503; broker uid 502','peer_uid=%s peer_asid=%s broker_uid=%s'%(o and o.get('peer_uid'),o and o.get('peer_asid'),o and o.get('broker_uid')),bool(o and o.get('peer_uid')==503 and o.get('broker_uid')==502))
r=make_request('T2-NOAUTH','UPDATE',h(new),content('T2-NOAUTH'))
rc,o,out,e=xpc('client',{'action':'authorize','request':r,'content_b64':base64.b64encode(content('T2-NOAUTH')).decode()})
rec_test('T2-CLIENT-AUTHORIZE','client cannot authorize (UID check)','reply='+J(o),bool(o and o.get('error')=='UNAUTHORIZED_ACTION_UID'))
rc,o,out,e=xpc('rogue',{'action':'status'})
rec_test('T2-ROGUE-SIGNATURE','different ad-hoc code-signing identifier rejected','reply='+J(o)+' rc='+str(rc),o is None)
# valid grant, test admin execute denied and bad token
r2=make_request('T2-ROLE','UPDATE',h(new),content('T2-ROLE')); g2=authorize(r2,content('T2-ROLE'))
payload={'action':'execute','grant_id':g2.get('grant_id'),'token':g2.get('token'),'request':r2,'content_b64':base64.b64encode(content('T2-ROLE')).decode()}
rc,o,out,e=xpc('authorizer',payload)
rec_test('T2-ADMIN-EXECUTE','admin (UID501) cannot execute client operation','reply='+J(o),bool(o and o.get('error')=='UNAUTHORIZED_ACTION_UID'))
bad=dict(payload); bad['token']='0'*64
rc,o,out,e=xpc('client',bad)
rec_test('T2-BAD-TOKEN','client with valid grant ID but bad token rejected','reply='+J(o),bool(o and o.get('error')=='BAD_GRANT_TOKEN'))
# same signed copy with no grant
rc,out,e=sh("sudo -n -u b9client /bin/cp '/Library/Application Support/AIPM-B9Test/bin/b9client' /tmp/b9client_attacker; sudo -n -u b9client '/tmp/b9client_attacker' -",'{"action":"status"}')
ac=parse_reply(out)
rec_test('T2-SAME-SIGNED','same signed client copy accepted by signature requirement; no Human grant does not authorize operation','status_reply_peer_uid='+str(ac and ac.get('peer_uid')),bool(ac and ac.get('peer_uid')==503))
# Note audit token test
rec_test('T2-AUDIT-TOKEN','full audit_token_t not publicly exposed via NSXPCConnection test; peer_asid recorded only','UNVERIFIED (no NSXPCConnection.auditToken property; auditSessionIdentifier subset only)',False)
print('RESULTS_JSON',json.dumps(LOG,ensure_ascii=False))
Path('tests').mkdir(exist_ok=True)
Path('tests/group_a_results.json').write_text(json.dumps(LOG,ensure_ascii=False,indent=2))
