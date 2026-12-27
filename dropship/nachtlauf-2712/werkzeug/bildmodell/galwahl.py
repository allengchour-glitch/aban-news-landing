# Bestes Titelbild je Artikel: python3 galwahl.py ziel.json [seit_index] -> [{h,alt_i,neu_i,ids,punkte}]
import sys,json,glob,os;sys.path.insert(0,'/tmp/claude-0/s/427061884732/scratchpad/bildmodell/skripte')
from modell import *
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/'
S=['a size chart with a table of numbers','a table with measurements in centimeters','a plain brown cardboard box','stacked shipping boxes on the floor','a closed white packaging box','an infographic with text and icons','a text banner with writing only','an instruction diagram with arrows and measurements','a page with paragraphs of text','a close-up of fabric texture only','a macro photo of knitted texture','a close-up of a zipper or seam','a completely blank white picture','a collage of many small product photos','a before and after comparison','a snapshot of a messy room','a blurry photo of a warehouse','a product packaging with foreign writing','a close-up detail of a product','the back of a person seen from behind','the sole of a shoe','a hand holding a small part']
G=['a clean product photo on a white background','a person wearing the whole outfit','a product being used at home','a studio photo of a single product','a lifestyle photo with the product','the complete product seen from the front']
n=lambda x:x/np.linalg.norm(x,axis=1,keepdims=True)
T=Text();QS=n(np.array(T(S)));QG=n(np.array(T(G)))
V={}
for f in sorted(glob.glob(B+'galvek/*.ids.json')):
    d=json.load(open(f));v=n(np.load(f.replace('.ids.json','.npy')).astype('f4'))
    for i,x in enumerate(d):V[x]=v[i]
TI={}
for l in open('/tmp/claude-0/s/427061884732/scratchpad/gmc/seo.jsonl',encoding='utf8'):
    p=json.loads(l);TI[p['handle']]=p['title']
P=[json.loads(l) for l in open(B+'gal.jsonl',encoding='utf8')]
P=[p for p in P if p['h'] in TI and len(p['m'])>1 and all(m['i'] in V for m in p['m'])]
TX=n(np.array(T([TI[p['h']] for p in P])));O=[]
for p,t in zip(P,TX):
    v=np.stack([V[m['i']] for m in p['m']]);s=(v@QS.T);g=(v@QG.T);sim=v@t
    q=np.sort(g,axis=1)[:,-2:].mean(1)-s.max(1);pk=q+0.8*sim
    for i,m in enumerate(p['m']):
        if min(m.get('w') or 0,m.get('h') or 0)<450:pk[i]-=0.05
    b=int(pk[1:].argmax())+1;O.append({'h':p['h'],'t':TI[p['h']],'k':p['k'],'art':p['art'],'neu':b,'d':round(float(pk[b]-pk[0]),4),'q0':round(float(q[0]),4),'q1':round(float(q[b]),4),'s0':round(float(sim[0]),4),'s1':round(float(sim[b]),4),'a':p['m'][0],'b':p['m'][b]})
O.sort(key=lambda o:-o['d']);json.dump(O,open(sys.argv[1],'w'),ensure_ascii=False);print(len(P),sum(o['d']>0.03 for o in O),sum(o['d']>0.06 for o in O),sum(o['d']>0.1 for o in O))
