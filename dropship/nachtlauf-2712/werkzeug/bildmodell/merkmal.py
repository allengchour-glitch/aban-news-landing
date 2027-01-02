# Merkmale im Namen gegen das Titelfoto: python3 skripte/merkmal.py aus.json   (Kurzarm/Langarm/ärmellos, Kragen, Länge, Kapuze)
import sys,json,glob,re;sys.path.insert(0,'skripte')
from modell import *
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/'
K=json.load(open(sys.argv[2])) if len(sys.argv)>2 else None;M=[(k['n'],k['rx'],k.get('dazu','.'),k['ja'],k['nein']) for k in K] if K else [('kurzarm',r'kurzarm|kurzen Ärmeln|kurzärm','Hemd|Shirt|shirt|hemd|Bluse|bluse|Polo|Top',['a short sleeve shirt','a person wearing a short sleeve t-shirt'],['a long sleeve shirt','a person wearing a long sleeve shirt','a sweater with long sleeves','a sleeveless tank top']),
('langarm',r'langarm|langen Ärmeln|langärm','.',['a long sleeve shirt','a garment with long sleeves','a dress with long sleeves'],['a short sleeve shirt','a t-shirt with short sleeves','a sleeveless top','a sleeveless dress']),
('aermellos',r'ärmellos|Trägerkleid|Trägertop|Tanktop|Tank-Top|Camisole','.',['a sleeveless dress','a sleeveless top','a dress with spaghetti straps','a tank top'],['a long sleeve shirt','a dress with long sleeves','a short sleeve t-shirt']),
('rollkragen',r'Rollkragen|Stehkragen','Pullover|pullover|Kleid|kleid|Shirt|shirt|Top',['a turtleneck sweater','a high neck top','a turtleneck dress'],['a crew neck sweater','a v-neck sweater','a shirt with a wide round neckline']),
('vausschnitt',r'V-Ausschnitt','.',['a v-neck top','a v-neck dress','a v-neck sweater'],['a crew neck sweater','a turtleneck','a round neck t-shirt','a square neckline dress']),
('kapuze',r'Hoodie|Kapuzenpullover|Kapuzenjacke|mit Kapuze','.',['a hoodie with a hood','a jacket with a hood'],['a crew neck sweatshirt without hood','a jacket with a collar and no hood','a sweater without hood']),
('mini',r'Minikleid|Kurzes [\w-]*[Kk]leid','.',['a short mini dress above the knee'],['a long maxi dress down to the ankles','a midi dress below the knee']),
('maxi',r'Maxikleid|Langes [\w-]*[Kk]leid','.',['a long maxi dress down to the ankles','a floor length dress'],['a short mini dress above the knee','a top or blouse']),
('hose',r'(?<!Blusen)(?:Hose|hose|Jeans)\b(?!n)','^(?!.*(?:Set|Zweiteiler|teilig|und|mit Hose|Jacke|Hemd|Overall|Latz|Kleid|hemd|jacke|Shirt|Trägerkleid|Rock|Jupe|Handschuh)).*$',['a pair of trousers','a pair of jeans','a person wearing pants'],['a skirt','a dress','a shirt','a jacket']),
('jupe',r'\b(?:Jupe|Rock|\w+rock|\w+jupe)\b','^(?!.*(?:Set|Zweiteiler|teilig|und|Kleid|kleid|Top)).*$',['a skirt','a woman wearing a skirt'],['a pair of trousers','a dress','a shirt','shorts'])]
TY=re.compile(next((k['ty'] for k in (K or []) if k.get('ty')),'mode|Mode|kostüm'))
A={}
for l in open(B+'aktiv.jsonl',encoding='utf8'):
    p=json.loads(l)
    if 'handle' in p:A[p['handle']]=p['id'].split('/')[-1]
N=json.load(open(B+'../gmc/hl/neue_namen.json'));W={}
for l in open(B+'../gmc/hl/vp.jsonl',encoding='utf8'):
    d=json.loads(l);t=N.get(d['h'],d['t'])
    if d['h'] in A and TY.search(d.get('ty') or '') and '«' not in t:W[A[d['h']]]=(d['h'],t,d['f'])
ids=[];V=[]
for f in sorted(glob.glob(B+'vek/*.ids.json')):
    d=json.load(open(f));k=[j for j,x in enumerate(d) if x in W]
    if k:ids+=[d[j] for j in k];V.append(np.load(f.replace('.ids.json','.npy'))[k])
V=norm(np.concatenate(V).astype('f4'));T=Text();vor=['a photo of {}','a product photo of {}','{}'];O={}
def e(L):return norm(T([v.format(x) for x in L for v in vor]).reshape(len(L),len(vor),-1).mean(1))
for n,rx,dazu,ja,nein in M:
    R=re.compile(rx,re.I if n not in('hose','jupe') else 0);D=re.compile(dazu);k=[j for j,i in enumerate(ids) if R.search(W[i][1]) and D.search(W[i][1])]
    a=(V[k]@e(ja).T).max(1);b=V[k]@e(nein).T;L=sorted(({'h':W[ids[j]][0],'t':W[ids[j]][1],'f':W[ids[j]][2],'d':round(float(a[r]-b[r].max()),3),'n':nein[int(b[r].argmax())]} for r,j in enumerate(k)),key=lambda x:x['d'])
    O[n]=L;print(n,len(L),'auffällig',sum(1 for x in L if x['d']<-0.01),[x['d'] for x in L[:3]])
json.dump(O,open(sys.argv[1],'w'),ensure_ascii=False)
