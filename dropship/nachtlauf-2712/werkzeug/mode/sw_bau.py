import json,collections,re,sys
I=json.load(open('hl/sw_i.json'));N={};Z={}
for l in open('hl/sw_namen.txt',encoding='utf8'):
    l=l.rstrip('\n')
    if not l:continue
    a=l.split('|',2);i=int(a[0])
    if i in N:print('ZWEIMAL',i)
    N[i]=a[1]
    if len(a)>2:Z[i]=json.loads(a[2])
B=collections.defaultdict(list)
for l in open('hl/aktopt.jsonl',encoding='utf8'):
    d=json.loads(l)
    if 'title' in d:B[d['title'].lower()].append(d['handle'])
for f in ('sw1_st.json','sw2_st.json'):
    for x in json.load(open(f)):B[x['t'].lower()].append(x['h'])
U=json.load(open('hl/neue_namen.json'))
for h,t in U.items():B[t.lower()].append(h)
OP={}
for l in open('hl/aktopt.jsonl',encoding='utf8'):
    d=json.loads(l)
    if 'handle' in d:OP[d['handle']]={o['name']:[v['name'] for v in o['optionValues']] for o in d['options']}
ST={x['h'] for f in ('sw1_st.json','sw2_st.json') for x in json.load(open(f))};DR={x['h'] for x in json.load(open('aw57_dr.json'))}
c=collections.Counter(t.lower() for t in N.values());O=[];f=0
LOB='elegant stilvoll hochwertig ideal perfekt einzigartig bequem vielseitig trendig modisch schick süss edel premium kreativ luxur raffiniert'.split()
for i,x in enumerate(I):
    h=x[0]
    if i not in N:
        if h not in ST and h not in DR:print('OFFEN',i,x[1]);f+=1
        continue
    if h in ST or h in DR:print('AUCH ANDERSWO',i,N[i]);f+=1;continue
    t=N[i]
    if not 24<=len(t)<=62:print('LÄNGE',i,len(t),t);f+=1
    if c[t.lower()]>1 or [y for y in B.get(t.lower(),[]) if y!=h]:print('SCHON DA',i,t,[y for y in B.get(t.lower(),[]) if y!=h][:2]);f+=1
    if [w for w in LOB if w in t.lower().replace('edelstahl','')]:print('LOB',i,t);f+=1
    z=Z.get(i,{})
    for n,w in z.get('w',{}).items():
        v=OP.get(h,{}).get(n)
        if v is None:print('OPTION FEHLT',i,n,list(OP.get(h,{})));f+=1;continue
        for a in w:
            if a not in v:print('WERT FEHLT',i,repr(a),v[:6]);f+=1
        nv=[w.get(a,a) for a in v]
        if len(set(nv))<len(nv):print('WERTE GLEICH',i,nv);f+=1
    O.append({'h':h,'t':t,**z})
json.dump(O,open('sw0_mt.json','w'),ensure_ascii=False);print(len(O),'Fehler',f)
