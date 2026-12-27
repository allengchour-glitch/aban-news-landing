# Titelbilder, die kein Produktfoto sind: schlecht-Fragen gegen gut-Fragen. -> tb_kand.json [[handle, art, punkte]]
import sys,json,glob;sys.path.insert(0,'/tmp/claude-0/s/427061884732/scratchpad/bildmodell/skripte')
from modell import *
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/'
S={'tabelle':['a size chart with a table of numbers','a table with measurements in centimeters'],'karton':['a plain brown cardboard box','stacked shipping boxes on the floor','a closed white packaging box'],'grafik':['an infographic with text and icons','a text banner with writing only','an instruction diagram with arrows and measurements','a page with paragraphs of text'],'stoff':['a close-up of fabric texture only','a macro photo of knitted texture','a close-up of a zipper or seam'],'leer':['a completely blank white picture','an empty grey surface'],'collage':['a collage of many small product photos'],'schnapp':['an amateur snapshot of a product with its manual and cable on a table'],'vergleich':['a before and after comparison of skin']}
G=['a clean product photo on a white background','a person wearing clothing','a product being used at home','a studio photo of a single product','a lifestyle photo with the product','shoes','a bag','jewelry','a toy','a piece of furniture','a printed fabric sold by the meter','a poster or painting']
A={}
for l in open(B+'aktiv.jsonl',encoding='utf8'):
    p=json.loads(l);A[p['id'].split('/')[-1]]=p
live={json.loads(l)['handle'] for l in open('/tmp/claude-0/s/427061884732/scratchpad/gmc/seo.jsonl',encoding='utf8')}
T=Text();n=lambda x:x/np.linalg.norm(x,axis=1,keepdims=True)
PS=[(k,p) for k,l in S.items() for p in l];QS=n(np.array(T([p for _,p in PS])));QG=n(np.array(T(G)))
O=[]
for f in sorted(glob.glob(B+'vek/*.ids.json')):
    d=json.load(open(f));v=n(np.load(f.replace('.ids.json','.npy')).astype('f4'));s=v@QS.T;g=v@QG.T
    for j,x in enumerate(d):
        if x not in A or A[x]['handle'] not in live or (A[x].get('mediaCount') or {}).get('count',0)<2:continue
        i=int(s[j].argmax());O.append([A[x]['handle'],PS[i][0],round(float(s[j,i]-np.sort(g[j])[-2:].mean()),4),(A[x].get('category') or {}).get('fullName','')])
O.sort(key=lambda o:-o[2]);json.dump(O[:4000],open(B+'tb_kand.json','w'))
import collections;print(len(O),collections.Counter(o[1] for o in O[:800]),[o[2] for o in O[::200][:8]])
