# Titelfotos, die den Artikel schlecht zeigen (Rückseite, Sohle, Stoffdetail, Anleitung, Karton): python3 skripte/titelsicht.py fragen.txt aus.json   (Fragen: Zeile = name|englische Beschreibung|Typfilter als RegExp)
import sys,json,glob,re;sys.path.insert(0,'skripte')
from modell import *
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/';Q=[x.rstrip('\n').split('|',2) for x in open(sys.argv[1]) if x.strip()]
A={}
for l in open(B+'aktiv.jsonl',encoding='utf8'):
    p=json.loads(l)
    if 'handle' in p:A[p['handle']]=(p['id'].split('/')[-1],((p.get('featuredMedia') or {}).get('image') or {}).get('url'))
N=json.load(open(B+'../gmc/hl/neue_namen.json'));W={}
for l in open(B+'../gmc/hl/vp.jsonl',encoding='utf8'):
    d=json.loads(l);a=A.get(d['h'])
    if a and a[1] and d['f'] and a[1].split('?')[0]==d['f'].split('?')[0]:
        e=next((v[4] for v in d['v'] if v[2] and v[4]),None);W[a[0]]=(d['h'],N.get(d['h'],d['t']),d['ty'],d['f'],e)
T=Text();vor=['a photo of {}','a product photo of {}','{}']
E=norm(T([v.format(x[1]) for x in Q for v in vor]).reshape(len(Q),len(vor),-1).mean(1))
NEG=['a product photo on white background','a person wearing clothes','a complete pair of shoes','a handbag seen from the front','the front of a watch','a household item','a toy','an electronic device','jewelry','a cosmetic product','a piece of furniture','a lifestyle photo of a product in use'];M=norm(T([v.format(x) for x in NEG for v in vor]).reshape(len(NEG),len(vor),-1).mean(1))
ids=[];V=[]
for f in sorted(glob.glob(B+'vek/*.ids.json')):
    d=json.load(open(f));v=np.load(f.replace('.ids.json','.npy'));k=[j for j,x in enumerate(d) if x in W]
    if k:ids+=[d[j] for j in k];V.append(v[k])
V=norm(np.concatenate(V).astype('f4'));S=V@E.T-0.6*(V@M.T).max(1,keepdims=True);print(V.shape);O={}
for r,q in enumerate(Q):
    rx=re.compile(q[2]) if len(q)>2 and q[2] else None;L=[]
    for j in np.argsort(-S[:,r]):
        w=W[ids[j]]
        if rx and not rx.search(w[2]+' '+w[1]):continue
        L.append({'h':w[0],'t':w[1],'f':w[3],'e':w[4],'s':round(float(S[j,r]),3)})
        if len(L)==400:break
    O[q[0]]=L;print(q[0],[x['s'] for x in L[::50]])
json.dump(O,open(sys.argv[2],'w'),ensure_ascii=False)
