# Doppelte Namen finden: python3 einmalig.py liste_tit.json|q.json
import json,sys,glob
T={}
for l in open('frisch6.jsonl',encoding='utf8'):
    d=json.loads(l);T.setdefault(d['title'].lower(),d['handle'])
for f in ('ew1_tit.json','ew2_tit.json','ew3_tit.json','ewf_tit.json','lg_tit.json','mg1_tit.json'):
    try:
        for x in json.load(open(f)):
            if x.get('t'): T.setdefault(x['t'].lower(),x['h'])
    except FileNotFoundError: pass
Q=json.load(open(sys.argv[1]));Q=[(h,q.get('t')) for h,q in Q.items()] if isinstance(Q,dict) else [(x['h'],x.get('t')) for x in Q]
s={}
for h,t in Q:
    if not t: continue
    if T.get(t.lower(),h)!=h: print('DOPPELT',h,t,'=',T[t.lower()])
    if t.lower() in s: print('ZWEIMAL',t)
    s[t.lower()]=1
    if not 24<=len(t)<=60: print('LÄNGE',len(t),t)
print(len(s),'Namen geprüft')
