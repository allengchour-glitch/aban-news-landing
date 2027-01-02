# Galeriefotos, die nicht zum Artikel passen: python3 skripte/fremdfoto.py txt_gal.jsonl txtv ziel.json
import sys,json,glob;sys.path.insert(0,'/tmp/claude-0/s/427061884732/scratchpad/bildmodell/skripte')
from modell import *
Q,Z,A=sys.argv[1:4];V={}
for f in sorted(glob.glob(Z+'/*.ids.json')):
    d=json.load(open(f));v=norm(np.load(f.replace('.ids.json','.npy')).astype('f4'))
    for i,x in enumerate(d):V[x]=v[i]
P=[json.loads(l) for l in open(Q,encoding='utf8')];TX=norm(Text()([p['t'] for p in P]));O=[]
for p,t in zip(P,TX):
    m=[x for x in p['m'] if x['i'] in V]
    if len(m)<3:continue
    v=np.stack([V[x['i']] for x in m]);s=v@t;S=v@v.T;np.fill_diagonal(S,np.nan);n=np.nanmax(S,axis=1)
    for i,x in enumerate(m):
        O.append({'h':p['h'],'t':p['t'],'i':x['i'],'s':round(float(s[i]),3),'ds':round(float(np.delete(s,i).max()-s[i]),3),'n':round(float(n[i]),3),'a':m[0]['i'] if i else m[1]['i']})
O.sort(key=lambda x:x['n']-x['ds']);json.dump(O[:400],open(A,'w'),ensure_ascii=False);print(len(O),[(x['t'][:30],x['n'],x['ds']) for x in O[:6]])
