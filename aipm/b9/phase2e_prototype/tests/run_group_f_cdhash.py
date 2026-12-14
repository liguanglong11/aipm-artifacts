# EXPERIMENTAL / DISPOSABLE / NOT FOR PRODUCTION
from phase2e_harness import *
import json
from pathlib import Path
# client authenticated with pinned cdhash
rc,o,out,e=xpc('client',{'action':'status'})
record('T2-CDCHASH-CLIENT','authorized client cdhash accepted','peer_uid='+str(o and o.get('peer_uid'))+' broker_uid='+str(o and o.get('broker_uid')),bool(o and o.get('peer_uid')==503 and o.get('broker_uid')==502))
rc,o,out,e=xpc('authorizer',{'action':'status'})
record('T2-CDCHASH-AUTHORIZER','authorized authorizer cdhash accepted','peer_uid='+str(o and o.get('peer_uid')),bool(o and o.get('peer_uid')==501))
rc,out,e=sh("printf '%s' '{\"action\":\"status\"}' | sudo -n -u b9client '/Library/Application Support/AIPM-B9Test/bin/b9rogue' -")
record('T2-CDCHASH-ROGUE','different signature rejected under pinned cdhash requirement','reply='+repr(parse_reply(out))+' rc='+str(rc),parse_reply(out) is None and rc!=0)
rc,out,e=sh("printf '%s' '{\"action\":\"status\"}' | sudo -n -u b9client '/Library/Application Support/AIPM-B9Test/bin/b9fakeclient' -")
record('T2-CDCHASH-SAME-IDENTIFIER-FAKE','same identifier but different cdhash rejected','reply='+repr(parse_reply(out))+' rc='+str(rc),parse_reply(out) is None and rc!=0)
rc,out,e=sh("sudo -n -u b9client /bin/cp '/Library/Application Support/AIPM-B9Test/bin/b9client' /tmp/b9client_same_cdhash; printf '%s' '{\"action\":\"status\"}' | sudo -n -u b9client /tmp/b9client_same_cdhash -")
o2=parse_reply(out); record('T2-SAME-CDCHASH-COPY','exact copy of signed client accepted (same cdhash); signature is code identity, not Human intent','reply='+json.dumps(o2,sort_keys=True),bool(o2 and o2.get('ok') and o2.get('peer_uid')==503))
Path('tests/group_f_results.json').write_text(json.dumps(LOG,ensure_ascii=False,indent=2))
