# prüft und schreibt: python3 st_pr.py modul aus.json
import json,collections,sys,importlib
ziel=sys.argv[2];m=sys.argv[1];sys.path.insert(0,'hl');O=importlib.import_module(m).O
B=collections.defaultdict(list)
for l in open('hl/aktopt.jsonl',encoding='utf8'):
    d=json.loads(l)
    if 'title' in d:B[d['title'].lower()].append(d['handle'])
for h,t in json.load(open('hl/neue_namen.json')).items():B[t.lower()].append(h)
import glob
for f in ('sw0_mt.json','sw1_st.json','sw2_st.json','sw3_st.json'):
    try:
        for x in json.load(open(f)):B[x['t'].lower()].append(x['h'])
    except FileNotFoundError:pass
c=collections.Counter(x['t'].lower() for i,x in O);n=0
LOB='elegant stilvoll hochwertig ideal perfekt einzigartig bequem vielseitig trendig modisch schick süss edel premium kreativ luxur raffiniert'.split()
for i,x in O:
    t=x['t']
    if not 24<=len(t)<=62:print('LÄNGE',i,len(t),t);n+=1
    if c[t.lower()]>1 or [h for h in B[t.lower()] if h!=x['h']]:print('SCHON DA',i,t);n+=1
    if [w for w in LOB if w in t.lower().replace('edelstahl','').replace('süss- und salz','').replace('süsswasser','')]:print('LOB',i,t);n+=1
    if 'ß' in json.dumps(x,ensure_ascii=False):print('ESZETT',i);n+=1
    for o,w in x.get('w',{}).items():
        if len(set(w.values()))<len(w):print('GLEICH',i,o);n+=1
        for v in w.values():
            if len(v)>45:print('LANG',i,v)
WASSER=[['Wasserdichtigkeit','Schutz vor Spritzwasser'],['wasserdicht','wasserabweisend'],['Wasserdicht','Wasserabweisend'],['antibakteriell','pflegeleicht']]
if m=='st_d':
    for i,x in O:x['ers']=x.get('ers',[])+WASSER
json.dump([x for i,x in O],open(ziel,'w'),ensure_ascii=False);print(len(O),'Fehler',n)
