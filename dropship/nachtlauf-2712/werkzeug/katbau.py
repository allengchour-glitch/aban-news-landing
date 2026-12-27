# aus ziel.json den Schreibauftrag bauen: Shopify-Kategorie (id) + Google-Feld (haeufigster Wert bei Artikeln dieser Kategorie)
import json,collections
B='/tmp/claude-0/s/427061884732/scratchpad/'
Z=json.load(open(B+'kat/ziel.json'));P=json.load(open(B+'kat/pruef.json'));ID=json.load(open(B+'kat/id.json'))
G=collections.defaultdict(collections.Counter);g={p['handle']:p.get('g') for p in json.load(open(B+'kat/voll.json'))['produkte']}
for l in open(B+'gmc/frisch.jsonl',encoding='utf8'):
    p=json.loads(l);k=(p.get('category') or {}).get('fullName');v=g.get(p['handle'])
    if k and v:G[k][v]+=1
TP="Home & Garden > Decor > Throw Pillows";O=[];aus=collections.Counter()
ENT=set();import glob
for f in glob.glob(B+'gmc/marke_entwurf*.json'):
    for x in json.load(open(f)):ENT.add(x[0])
for z in Z:
    o=P[z['i']];ziel=z['ziel']
    if o['h'] in ENT:aus['Entwurf']+=1;continue
    if z['i'] in (490,491,493):ziel=TP
    if o['kat'].endswith('Backpack Handbags') and 'Camera' not in ziel:aus['Rucksack-Handtasche']+=1;continue
    if ziel not in ID:aus['fehlt '+ziel]+=1;continue
    w=G[ziel].most_common(1);
    ob=ziel.split(' > ')[0]
    w=[(x,n) for x,n in G[ziel].most_common(5) if x.split(' > ')[0].split(' &')[0]==ob.split(' &')[0]] or w
    O.append({'h':o['h'],'t':o['t'],'alt':o['kat'],'altg':g.get(o['h']),'ziel':ziel,'id':ID[ziel],'g':w[0][0] if w else ziel})
json.dump(O,open(B+'gmc/kat_job.json','w'),ensure_ascii=False);print(len(O),aus)
for z in sorted({(o['ziel'].split(' > ')[-1],o['g']) for o in O}):print(z[0],'=>',z[1])
