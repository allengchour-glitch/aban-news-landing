# Titelfoto voller Werbeschrift → sauberes Foto derselben Galerie: python3 skripte/txtwahl.py txt_gal.jsonl txtv ziel.json
import sys,json,glob;sys.path.insert(0,'/tmp/claude-0/s/427061884732/scratchpad/bildmodell/skripte')
from modell import *
Q,Z,A=sys.argv[1:4]
S=['a size chart with a table of numbers','a plain cardboard box','an infographic with text and icons','an instruction diagram with arrows and measurements','a close-up of fabric texture only','a close-up detail of a product','a blank white picture','a collage of many small product photos','a cropped detail of a product','a blurry photo','a person seen from behind','the back side of a product','an empty package','loose small parts and screws','a product seen from below']
G=['a clean product photo on a white background','a studio photo of the complete product','the complete product seen from the front','a lifestyle photo with the product in use','a person wearing the product, seen from the front']
T=Text();QS=norm(T(S));QG=norm(T(G));V={}
for f in sorted(glob.glob(Z+'/*.ids.json')):
    d=json.load(open(f));v=norm(np.load(f.replace('.ids.json','.npy')).astype('f4'))
    for i,x in enumerate(d):V[x]=v[i]
M=json.load(open('/tmp/claude-0/s/427061884732/scratchpad/gmc/txt_menge.json'))
P=[json.loads(l) for l in open(Q,encoding='utf8')];P=[p for p in P if p['m'][0]['i'] in V];TX=norm(T([p['t'] for p in P]));O=[]
for p,t in zip(P,TX):
    m=[x for x in p['m'] if x['i'] in V]
    if len(m)<2:continue
    v=np.stack([V[x['i']] for x in m]);sim=v@t;foto=v@v[0];g=np.sort(v@QG.T,axis=1)[:,-2:].mean(1)-(v@QS.T).max(1);pk=0.9*sim+0.35*foto+0.8*g
    for i,x in enumerate(m):
        if min(x.get('w') or 0,x.get('h') or 0)<450:pk[i]-=0.05
        r=(x.get('w') or 1)/max(1,x.get('h') or 1)
        if r<0.55 or r>1.9:pk[i]-=0.03
    b=int(pk[1:].argmax())+1;O.append({'h':p['h'],'t':p['t'],'a':m[0],'b':m[b],'n':M.get(m[0]['i'],0),'sim0':round(float(sim[0]),3),'sim':round(float(sim[b]),3),'foto':round(float(foto[b]),3),'pk':round(float(pk[b]-pk[0]),3)})
O.sort(key=lambda x:-x['n']);json.dump(O,open(A,'w'),ensure_ascii=False);import collections;print(len(O),collections.Counter(min(9,int(x['foto']*10)) for x in O),sum(x['sim']>=x['sim0']-0.03 for x in O))
