# Heisst ein Artikel anders als alle, die auf dem Foto fast gleich aussehen? python3 skripte/namenachbar.py aus.json
# Je Artikel die 10 ähnlichsten Titelfotos; gemeldet wird, wenn mindestens 60 % davon dasselbe Hauptwort tragen und der eigene Name keines ihrer Wörter kennt
import sys,json,glob,re,collections;import numpy as np
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/';G=B+'../gmc/'
N=json.load(open(G+'hl/neue_namen.json'));A={}
for l in open(G+'hl/aktiv2.jsonl',encoding='utf8'):
    if '"handle"' in l:
        p=json.loads(l);A[p['id'].split('/')[-1]]=(p['handle'],N.get(p['handle'],p['title']),p['productType'])
V=[];I=[]
for f in sorted(glob.glob(B+'vek/*.ids.json')):
    d=json.load(open(f));v=np.load(f.replace('.ids.json','.npy')).astype('f4')
    for j,x in enumerate(d):
        if str(x) in A:I.append(str(x));V.append(v[j])
V=np.stack(V);V/=np.linalg.norm(V,axis=1,keepdims=True);n=len(I);print(n,'Fotos')
ST=set('damen herren kinder unisex farbe farben grösse grössen motiv motive edelstahl kunststoff silikon baumwolle polyester leder lederoptik kunstleder schwarz weiss braun rosa blau grün grau gelb gold silber goldfarben silberfarben stück einfarbig gross klein lang kurz breit schmal tragbar modern retro vintage stil design muster optik mit ohne oder und für aus zum zur der die das einem einer einen vier fünf sechs sieben acht neun zehn zwei drei ärmeln ärmel passend verstellbar faltbar wasserdicht akku anschluss licht beleuchtung zuhause auto outdoor baby hund hunde katze katzen haustier set sets teilig teilige holz metall aluminium glas keramik stoff'.split())
def w(t):
    t=t.lower().replace('-',' ');return {x for x in re.findall(r'[a-zäöü]{5,}',t) if x not in ST}
W=[w(A[i][1]) for i in I]
def teil(a,b):
    for x in a:
        for y in b:
            if x[:6]==y[:6] or (len(x)>6 and x in y) or (len(y)>6 and y in x) or (len(x)>7 and len(y)>7 and (x[-6:]==y[-6:])):return True
    return False
O=[]
for s in range(0,n,2048):
    S=V[s:s+2048]@V.T
    K=np.argpartition(-S,12,axis=1)[:,:12]
    for r in range(S.shape[0]):
        i=s+r;k=[j for j in sorted(K[r],key=lambda j:-S[r,j]) if j!=i and S[r,j]>0.86][:10]
        if len(k)<4:continue
        C=collections.Counter()
        for j in k:
            for x in W[j]:C[x]+=1
        if not C:continue
        x,c=C.most_common(1)[0]
        if c<max(3,0.6*len(k)):continue
        if teil(W[i],set().union(*[W[j] for j in k])):continue
        O.append({'h':A[I[i]][0],'t':A[I[i]][1],'ty':A[I[i]][2],'wort':x,'n':c,'k':len(k),'s':round(float(np.mean([S[r,j] for j in k])),3),'nb':[A[I[j]][1][:44] for j in k[:3]]})
O.sort(key=lambda x:-x['s']*x['n']/x['k']);json.dump(O,open(sys.argv[1],'w'),ensure_ascii=False);print(len(O),collections.Counter(x['ty'] for x in O).most_common(12))
