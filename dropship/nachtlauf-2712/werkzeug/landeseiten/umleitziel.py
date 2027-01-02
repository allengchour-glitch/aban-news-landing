# Ziel je alter Adresse: gleiche Google-Kategorie -> häufigste Menü-Kategorie der aktiven Artikel; Wörter im Namen gehen vor
import json,re,collections
O=json.load(open('umleitall.json'));R=json.load(open('titelregeln.json'));M=json.load(open('menu-vorher-1798848802080.json'))
menu=set(re.findall(r'/collections/([a-z0-9-]+)',json.dumps(M)))
T=collections.defaultdict(set)
for x in R:
    if x['h'] in menu and x['r'] and all(y[0]=='TAG' and y[1]=='EQUALS' for y in x['r']) and (x['o'] or len(x['r'])==1):
        for y in x['r']:
            if y[2].startswith(('sort-','kat-')):T[y[2].lower()].add(x['h'])
GR={x['h']:len(x['r']) for x in R}
C=collections.defaultdict(collections.Counter);N=collections.Counter();W=[]
for l in open('frisch6.jsonl',encoding='utf8'):
    d=json.loads(l);c=(d.get('category') or {}).get('fullName')
    if d.get('status') not in (None,'ACTIVE') or not c:continue
    N[c]+=1;z={h for t in d['tags'] for h in T.get(t.lower(),())}
    for h in z:C[c][h]+=1
K=collections.Counter(h for c in C for h,n in C[c].items() for _ in range(n))
def ziel(p):
    c=(p or {}).get('category') and p['category']['fullName']
    while c:
        if N[c]>=8 and C[c]:
            # bevorzugt die engste Kategorie, die mindestens 30 % abdeckt
            k=[(h,n) for h,n in C[c].items() if n>=.3*N[c]]
            if k:return min(k,key=lambda x:(K[x[0]],-x[1]))[0],c,N[c],round(dict(k)[min(k,key=lambda x:(K[x[0]],-x[1]))[0]]/N[c],2)
            h,n=C[c].most_common(1)[0]
            if n>=.15*N[c]:return h,c,N[c],round(n/N[c],2)
        c=c.rsplit(' > ',1)[0] if ' > ' in c else None
    return None,None,0,0
Z=collections.defaultdict(list)
for x in O:
    p=x.get('p');h,c,n,a=ziel(p);Z[(h,(p or {}).get('category') and p['category']['fullName'],a)].append((p or {}).get('title') or x['path'])
for k,v in sorted(Z.items(),key=lambda x:-len(x[1])):print(len(v),k[0],k[2],'|',(k[1] or '-').split(' > ')[-1],'|',' ; '.join(s[:44] for s in v[:4]))
