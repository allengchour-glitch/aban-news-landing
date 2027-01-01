# Kategorie passt nicht zum Namen? Hauptwort -> uebliche Kategoriegruppe; Ausreisser melden -> katpruef.json [{h,t,kat,wort,ueblich,anteil}]
import json,re,collections,sys
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/'
T=json.load(open(B+'titel_jetzt.json'));P=[]
ENT=set()
import glob
for f in glob.glob(B+'marke_entwurf*.json'):
    for x in json.load(open(f)):ENT.add(x[0])
for l in open(B+'frisch.jsonl',encoding='utf8'):
    p=json.loads(l)
    if p['handle'] in ENT or not p.get('category'):continue
    P.append((p['handle'],T.get(p['handle'],p['title']),p['category']['fullName'],p['tags']))
AD=re.compile(r'^(?:\d.*|[a-zäöü].*)$')
def nomen(t):
    t=re.sub(r'«[^»]*»','',t);t=re.split(r'(?: (?:mit|für|fürs|aus|im|in|zum|zur|und|von|vom|ohne|bis|als|auf|ab|am|bei|zu|gegen|nach)\b|[·–,:(+/]| - )',t)[0]
    w=[x for x in re.findall(r'[A-Za-zÄÖÜäöüß-]+',t) if x[0].isupper() and len(x)>2];return w[-1].lower().replace('-','') if w else ''
def gr(c):
    s=c.split(' > ');return ' > '.join(s[:3])
N=[nomen(t) for _,t,_,_ in P];Z=collections.Counter(N)
# haeufige Endungen als Grundwort
G=[w for w,n in Z.most_common(1600) if n>=12 and len(w)>=3]
Gs=sorted(G,key=len)
def grund(w):
    if not w:return ''
    b=''
    for g in Gs:
        if w.endswith(g) and len(g)>=4:return g   # kuerzestes haeufiges Grundwort
    return w
U=[grund(w) for w in N];V=collections.defaultdict(collections.Counter)
for (h,t,c,_),u in zip(P,U):V[u][gr(c)]+=1
O=[]
for (h,t,c,tg),u in zip(P,U):
    v=V[u];n=sum(v.values())
    if not u or n<15:continue
    a=v[gr(c)]/n
    if a<0.035 and v.most_common(1)[0][1]/n>0.4:O.append({'h':h,'t':t,'kat':c,'wort':u,'ueblich':v.most_common(1)[0][0],'anteil':round(a,3),'sort':[x for x in tg if x.startswith('sort-')]})
json.dump(O,open(B+'katpruef.json','w'),ensure_ascii=False)
print(len(P),'Grundwoerter',len(V),'Ausreisser',len(O))
C=collections.Counter((o['wort'],gr(o['kat'])) for o in O);print(len(C))
for (w,k),n in C.most_common(40):print(n,w,'|',k,'| üblich:',V[w].most_common(1)[0][0])
# grobe Fehler: schon die oberste Ebene ist fuer das Grundwort selten
V1=collections.defaultdict(collections.Counter)
for (h,t,c,_),u in zip(P,U):V1[u][c.split(' > ')[0]]+=1
Q=[]
for (h,t,c,tg),u in zip(P,U):
    v=V1[u];n=sum(v.values());a=v[c.split(' > ')[0]]/n if n else 1
    if u and n>=12 and a<0.05 and v.most_common(1)[0][1]/n>0.5:Q.append({'h':h,'t':t,'kat':c,'wort':u,'ueblich':v.most_common(1)[0][0],'sort':[x for x in tg if x.startswith('sort-')]})
json.dump(Q,open(B+'katgrob.json','w'),ensure_ascii=False);print('grob',len(Q))
KU={'Apparel & Accessories':'AA','Animals & Pet Supplies':'Tier','Arts & Entertainment':'Kunst','Baby & Toddler':'Baby','Business & Industrial':'Ind','Cameras & Optics':'Kamera','Electronics':'El','Food, Beverages & Tobacco':'Essen','Furniture':'Möbel','Hardware':'Werk','Health & Beauty':'HB','Home & Garden':'HG','Luggage & Bags':'LB','Office Supplies':'Büro','Religious & Ceremonial':'Relig','Sporting Goods':'Sport','Toys & Games':'Spiel','Vehicles & Parts':'Auto','Mature':'18','Media':'Med','Software':'SW','Services':'Serv','Gift Cards':'GK','Uncategorized':'?','Bundles':'Bund','Product Add-Ons':'Add'}
Q.sort(key=lambda o:(o['wort'],o['kat']))
print('\n'.join(f"{i}|{o['t'][:58]}|{KU.get(o['kat'].split(' > ')[0],'?')}>{o['kat'].split(' > ')[-1][:26]}" for i,o in enumerate(Q)),file=open(B+'katgrob.txt','w'))
