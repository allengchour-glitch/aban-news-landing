# Motivbild nach vorn (Malen nach Zahlen, Diamond Painting, Kreuzstich, Wandbilder): python3 motiv.py gal.jsonl vek ziel.json
import sys,json,glob;sys.path.insert(0,'/tmp/claude-0/s/427061884732/scratchpad/bildmodell/skripte')
from modell import *
Q,VZ,Z=sys.argv[1:4]
S=['a rolled up blank white canvas','a blank canvas with faint printed numbers','small paint pots with lids and brushes','many little containers of acrylic paint','paint brushes on a white table','tools and accessories of a craft kit','a hand painting a small area','a size chart with measurements','an instruction sheet with steps','a plain cardboard tube or box','a close-up of rhinestones','a wooden frame without a picture','a bag of colored beads']
G=['a finished colorful painting','a painting of a landscape','a painting of an animal','a painting of flowers','a portrait painting','a finished picture hanging on a wall','a colorful artwork filling the whole image','a mosaic picture made of rhinestones showing a motif']
n=lambda x:x/np.linalg.norm(x,axis=1,keepdims=True)
T=Text();QS=n(np.array(T(S)));QG=n(np.array(T(G)));V={}
for f in sorted(glob.glob(VZ+'/*.ids.json')):
    d=json.load(open(f));v=n(np.load(f.replace('.ids.json','.npy')).astype('f4'))
    for i,x in enumerate(d):V[x]=v[i]
P=[json.loads(l) for l in open(Q,encoding='utf8')];P=[p for p in P if all(m['i'] in V for m in p['m'])]
TX=n(np.array(T([p['t'] for p in P])));O=[]
for p,t in zip(P,TX):
    v=np.stack([V[m['i']] for m in p['m']]);pk=(v@QG.T).max(1)-(v@QS.T).max(1);sim=v@t;w=pk+0.8*sim;b=int(w[1:].argmax())+1
    O.append({'h':p['h'],'t':p['t'],'d':round(float(w[b]-w[0]),4),'q0':round(float(pk[0]),4),'q1':round(float(pk[b]),4),'neu':b,'a':p['m'][0],'b':p['m'][b]})
O.sort(key=lambda o:o['q0']);json.dump(O,open(Z,'w'),ensure_ascii=False);print(len(P),sum(o['q0']<0 for o in O),sum(o['q0']<0 and o['d']>0.03 for o in O))
