# Datenblätter nach Nummer der Liste: faktn.py liste.json cj.jsonl länge nr,nr,…
import json,re,sys
H=json.load(open(sys.argv[1]));I={h:i for i,h in enumerate(H)};W=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else None
D={}
for l in open(sys.argv[2],encoding='utf8'):
    c=json.loads(l);D[I.get(c['h'],-1)]=c
for i in (W or sorted(D)):
    c=D.get(i)
    if not c:print('##',i,'fehlt noch');continue
    t=re.sub(r'\s+',' ',re.sub(r'@font-face.*?\}|[a-z.]+\{.*?\}|&nbsp;|Product [Ii]nformation:?|Overview:?|Product Image:?|100% (new|brand new).{0,60}?\.|Specifications?:?|Packing [Ll]ist:?|Note:? ?1\. ?Asian.*?following images\.','',c['t']))
    print('##',i,c['n'][:90],'|',[v[1] for v in c['v']][:14],'| g',c['v'][0][2],'|',t[:int(sys.argv[3])])
