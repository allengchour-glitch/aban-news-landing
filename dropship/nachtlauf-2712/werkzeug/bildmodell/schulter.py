# Stimmt ein Merkmal im Namen mit dem Titelfoto überein? python3 skripte/schulter.py REGEXP_IM_NAMEN aus.json "richtig|richtig2" "falsch|falsch2|…"
import sys,json,glob,re;sys.path.insert(0,'skripte')
from modell import *
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/';R=re.compile(sys.argv[1],re.I);JA=sys.argv[3].split('|');NE=sys.argv[4].split('|')
A={}
for l in open(B+'aktiv.jsonl',encoding='utf8'):
    p=json.loads(l)
    if 'handle' in p:A[p['handle']]=p['id'].split('/')[-1]
N=json.load(open(B+'../gmc/hl/neue_namen.json'));W={}
for l in open(B+'../gmc/hl/vp.jsonl',encoding='utf8'):
    d=json.loads(l);t=N.get(d['h'],d['t'])
    if d['h'] in A and R.search(t):W[A[d['h']]]=(d['h'],t,d['f'])
T=Text();vor=['a photo of {}','a product photo of {}','{}']
def e(L):return norm(T([v.format(x) for x in L for v in vor]).reshape(len(L),len(vor),-1).mean(1))
J,K=e(JA),e(NE);O=[]
for f in sorted(glob.glob(B+'vek/*.ids.json')):
    d=json.load(open(f));k=[j for j,x in enumerate(d) if x in W]
    if not k:continue
    v=norm(np.load(f.replace('.ids.json','.npy'))[k].astype('f4'));a=(v@J.T).max(1);b=v@K.T
    for r,j in enumerate(k):
        w=W[d[j]];O.append({'h':w[0],'t':w[1],'f':w[2],'d':round(float(a[r]-b[r].max()),3),'n':NE[int(b[r].argmax())]})
O.sort(key=lambda x:x['d']);json.dump(O,open(sys.argv[2],'w'),ensure_ascii=False);print(len(O),'falsch',sum(1 for x in O if x['d']<0))
for x in O[:60]:print(x['d'],x['n'][:34],'|',x['t'][:60])
