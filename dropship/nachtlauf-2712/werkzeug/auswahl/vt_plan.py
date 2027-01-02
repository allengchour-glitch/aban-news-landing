# Ausführung mit dem Titelfoto nach vorn? python3 hl/vt_plan.py  -> hl/vt_roh.json
import json,re,collections
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/hl/'
def name(u):return re.sub(r'\?.*','',u or '').split('/')[-1]
U=r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}'
def wurzel(u):
    n=re.sub(r'\.(jpe?g|png|webp|gif)$','',name(u),flags=re.I)
    m=re.match('('+U+')',n)
    if m:return m.group(1)
    m=re.match(r'(\d{8,})',n)
    if m:return m.group(1)
    return re.sub('_'+U+'$','',n)
C=collections.Counter();R=[]
for l in open(B+'alle_v.jsonl',encoding='utf8'):
    d=json.loads(l);V=[v for v in d['v'] if v[1]];C['alle']+=1
    if not V or not d['fu'] or not V[0][2]:C['ohne Foto']+=1;continue
    f=name(d['fu']);fw=wurzel(d['fu']);e=V[0]
    if name(e[2])==f:C['schon gleich']+=1;continue
    if wurzel(e[2])==fw:C['gleiche Vorlage, erste']+=1;R.append([d['h'],'E',0]);continue
    i=next((i for i,v in enumerate(V) if name(v[2])==f),None)
    if i is not None:C['andere, exakt']+=1;R.append([d['h'],'X',i]);continue
    i=next((i for i,v in enumerate(V) if v[2] and wurzel(v[2])==fw),None)
    if i is not None:C['andere, gleiche Vorlage']+=1;R.append([d['h'],'W',i]);continue
    C['keine']+=1
print(dict(C));json.dump(R,open(B+'vt_roh.json','w'))
