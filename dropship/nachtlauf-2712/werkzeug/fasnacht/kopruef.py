import json,re,collections
Zl=json.load(open('kostuem.json'));Z={x['h']:x for x in Zl};L=[x['h'] for x in json.load(open('ko_l.json'))];R=json.load(open('ko_r.json'));N={}
for f,A in (('ko1.txt',L),('ko2.txt',L),('ko3.txt',L),('ko4.txt',R)):
    for l in open(f,encoding='utf8'):
        i,t=l.rstrip('\n').split('|');N[A[int(i)]]=t
for h,t in N.items():
    if not 24<=len(t)<=60 and not (len(t)>=22 and 0):print('LÄNGE',len(t),t,'|',Z[h]['t'])
    if 'ß' in t:print('ß',t)
c=collections.Counter(N.values());print('doppelt',[(t,[Z[h]['t'] for h in N if N[h]==t]) for t,n in c.items() if n>1])
B=collections.defaultdict(list)
for l in open('frisch6.jsonl',encoding='utf8'):
    d=json.loads(l);B[d['title']].append(d['handle'])
for x in Zl:B[x['t']].append(x['h'])
for h,t in N.items():
    z={y for y in B.get(t,[]) if y!=h and N.get(y)in(None,t)}
    if z:print('SCHON DA',t,'|',Z[h]['t'],list(z)[:2])
def zahl(s):return {int(a) for a in re.findall(r'\d+',s)}
def gr(x):return next((v for n,v in x['o'] if n=='Grösse'),None)
for h,t in N.items():
    v=gr(Z[h]);tags=set(Z[h]['tags'])
    if re.search(r'für (Kinder|Mädchen|Jungen|Babys|Kleinkinder)',t) and not tags&{'kinderkostuem'}:print('KIND?',t,'|',Z[h]['t'],v and (v[0],v[-1]))
    if re.search(r'für (Damen|Herren|Erwachsene)',t) and 'kinderkostuem' in tags and not tags&{'damenkostuem','herrenkostuem','unisexkostuem'}:print('GROSS?',t,'|',Z[h]['t'],v and (v[0],v[-1]))
    if v:
        m=re.search(r'(\d+) bis (\d+)(?: cm| Jahre)?$',t)
        if m and m[0].endswith(('cm','Jahre')) or (m and int(m[1])>=34):
            z=sorted(zahl(' '.join(v)))
            if z and (int(m[1])!=z[0] or int(m[2])!=z[-1]):print('GRÖSSE?',t,v)
        m=re.search(r'((?:XX?S|S|M|L|X+L)(?:/\w+)?) bis ((?:\d?X*L|S|M)(?:/\w+)?)$',t)
        if m and not (m[1]==v[0].replace(' ','') or m[1].split('/')[0]==v[0].split('/')[0]):print('GR-A?',t,v)
        if m and not (m[2]==v[-1] or m[2]=={'XXXXXL':'5XL'}.get(v[-1],v[-1])):print('GR-E?',t,v)
json.dump([{'h':h,'t':t,'alt':Z[h]['t']} for h,t in N.items() if t!=Z[h]['t']],open('ko_tit.json','w'),ensure_ascii=False);print('Namen',len(N))
