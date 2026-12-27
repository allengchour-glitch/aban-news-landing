# Valentinstag: Kandidaten ueber Bildmodell und Titel suchen, Blaetter zum Aussuchen: python3 valkand.py
import sys,json,glob,re,os,subprocess,concurrent.futures as cf,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/427061884732/scratchpad/bildmodell/skripte')
from modell import *
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/'
A={}
for l in open('frisch2.jsonl',encoding='utf8'):
    d=json.loads(l)
    if not d.get('id','').startswith('gid://shopify/Product/'):continue
    A[d['id'].split('/')[-1]]=dict(h=d['handle'],t=d['title'],tags=d['tags'],u=((d.get('featuredMedia') or {}).get('image') or {}).get('url'),ty=d.get('productType'))
print('aktiv',len(A))
P={'kette':'a necklace with a heart shaped pendant','ring':'a ring with a heart','ohr':'heart shaped earrings','armband':'a bracelet with a heart charm','paar':'two matching couple bracelets or necklaces for him and her','rose':'a preserved red rose in a glass dome','rosen':'a bouquet of soap roses in a gift box','baer':'a teddy bear made of roses','pluesch':'a cute plush toy holding a red heart','lampe':'a heart shaped night light lamp','tasse':'a mug with red hearts','box':'a red heart shaped gift box','pyjama':'red satin pajamas for women','backen':'a heart shaped baking mould','kerze':'a scented candle with roses','rahmen':'a photo frame for couples with hearts','kissen':'a heart shaped pillow','schatulle':'a velvet jewelry box with a ring','socken':'socks with red hearts','karte':'a love greeting card with hearts','herr':'a personalized leather wallet gift for a man','musik':'a music box with a dancing couple'}
n=lambda x:x/np.linalg.norm(x,axis=1,keepdims=True)
Q=n(np.array(Text()(list(P.values()))))
ids=[];V=[]
for f in sorted(glob.glob(B+'vek/*.ids.json')):
    d=json.load(open(f));v=np.load(f.replace('.ids.json','.npy'));k=[j for j,x in enumerate(d) if x in A]
    if k:ids+=[d[j] for j in k];V.append(v[k])
V=n(np.concatenate(V).astype('f4'));S=V@Q.T
SPERR=re.compile(r'18plus|raucher|smoke|nicht-bewerben|nicht-live|google-policy|personalisier')
O={};seen=set()
for r,k in enumerate(P):
    L=[]
    for j in np.argsort(-S[:,r]):
        a=A[ids[j]]
        if ids[j] in seen or any(SPERR.search(t) for t in a['tags']) or not a['u']:continue
        seen.add(ids[j]);L.append(dict(i=ids[j],s=round(float(S[j,r]),3),**{x:a[x] for x in ('h','t','u')}))
        if len(L)==36:break
    O[k]=L
RX=re.compile(r'(?i)valentin|ich liebe|\bi love|soulmate|seelenverw|partner(?:arm|ket|ring|look|-)|paar(?:ket|arm|ring)|verliebt|ewige rose|rosenbär|liebes(?:brief|schloss|botsch)')
O['titel']=[dict(i=i,s=0,h=a['h'],t=a['t'],u=a['u']) for i,a in A.items() if RX.search(a['t']) and i not in seen and a['u'] and not any(SPERR.search(t) for t in a['tags'])][:120]
json.dump(O,open('val/kand.json','w'),ensure_ascii=False);print({k:len(v) for k,v in O.items()})
