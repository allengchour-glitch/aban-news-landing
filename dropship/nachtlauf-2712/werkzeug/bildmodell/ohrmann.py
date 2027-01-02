# Schmuck nach Bildbeschreibung suchen: python3 skripte/ohrmann.py "text;text" regex-im-namen anzahl
import sys,json,glob,re;sys.path.insert(0,'skripte')
from modell import *
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/';Q=sys.argv[1].split(';');rx=re.compile(sys.argv[2],re.I);n=int(sys.argv[3])
N=json.load(open(B+'../gmc/hl/neue_namen.json'));A={}
for l in open(B+'../gmc/hl/aktiv2.jsonl',encoding='utf8'):
    if '"handle"' in l:
        p=json.loads(l);A[p['id'].split('/')[-1]]=(p['handle'],N.get(p['handle'],p['title']),p['productType'])
T=Text();q=norm(T(['a photo of '+x for x in Q]).astype('f4'));R=[[] for _ in Q]
for f in sorted(glob.glob(B+'vek/*.ids.json')):
    d=json.load(open(f));v=norm(np.load(f.replace('.ids.json','.npy')).astype('f4'));s=v@q.T
    for j,i in enumerate(d):
        a=A.get(str(i))
        if a and rx.search(a[1]):
            for k in range(len(Q)):R[k].append((float(s[j,k]),a[0],a[1]))
O=[]
for k,x in enumerate(Q):
    print('##',x)
    for s,h,t in sorted(R[k],reverse=True)[:n]:print('  %.3f'%s,h[:58],'|',t[:56]);O.append(h)
json.dump(list(dict.fromkeys(O)),open(B+'../gmc/hl/om.json','w'))
