# Bestes Titelfoto je Artikel aus einer eigenen Galerieliste: python3 skripte/galwahl2.py gal.jsonl vektorordner ziel.json [mindestvorsprung]
import sys,json,glob;sys.path.insert(0,'/tmp/claude-0/s/427061884732/scratchpad/bildmodell/skripte')
from modell import *
Q,Z,A=sys.argv[1:4];MV=float(sys.argv[4]) if len(sys.argv)>4 else 0.02
S=['a size chart with a table of numbers','a table with measurements','a plain cardboard box','an infographic with text and icons','a text banner with writing only','an instruction diagram with arrows and measurements','a close-up of fabric texture only','a close-up of a zipper, button or seam','a close-up of a collar','a close-up of a sleeve cuff','the sole of a shoe seen from below','the back side of a garment','a person seen from behind','a blank white picture','a collage of many small product photos','a before and after comparison','a garment label','a cropped detail of a product','a blurry photo']
G=['a clean product photo on a white background','a person wearing the whole outfit, seen from the front','a studio photo of the complete product','the complete garment seen from the front','a pair of shoes seen from the side','the complete product seen from the front','a lifestyle photo with the product']
T=Text();QS=norm(T(S));QG=norm(T(G));V={}
for f in sorted(glob.glob(Z+'/*.ids.json')):
    d=json.load(open(f));v=norm(np.load(f.replace('.ids.json','.npy')).astype('f4'))
    for i,x in enumerate(d):V[x]=v[i]
P=[json.loads(l) for l in open(Q,encoding='utf8')];P=[p for p in P if len(p['m'])>1 and p['m'][0]['i'] in V]
TX=norm(T([p['t'] for p in P]));O=[]
for p,t in zip(P,TX):
    M=[m for m in p['m'] if m['i'] in V]
    if len(M)<2:continue
    v=np.stack([V[m['i']] for m in M]);s=v@QS.T;g=v@QG.T;sim=v@t;q=np.sort(g,axis=1)[:,-2:].mean(1)-s.max(1);pk=q+0.8*sim
    for i,m in enumerate(M):
        if min(m.get('w') or 0,m.get('h') or 0)<450:pk[i]-=0.05
        r=(m.get('w') or 1)/max(1,m.get('h') or 1)
        if r<0.55 or r>1.9:pk[i]-=0.02
    b=int(pk[1:].argmax())+1;O.append({'h':p['h'],'t':p['t'],'q':p.get('q',''),'neu':b,'d':round(float(pk[b]-pk[0]),4),'a':M[0],'b':M[b],'sa':S[int(s[0].argmax())],'sb':S[int(s[b].argmax())]})
O.sort(key=lambda x:-x['d']);print(len(O),[(t,sum(x['d']>t for x in O)) for t in (0.06,0.05,0.04,0.03,0.02,0.01,0)]);json.dump([x for x in O if x['d']>MV],open(A,'w'),ensure_ascii=False)
