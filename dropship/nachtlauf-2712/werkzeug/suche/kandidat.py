# Kandidaten für ein Suchwort: python3 hl/kandidat.py <<< "name :: regex :: typ-regex :: anzahl"   (nur bestellbare Artikel, Namen mit Umbenennungen)
import json,re,sys
N=json.load(open('hl/neue_namen.json'));V=[]
for l in open('hl/vp.jsonl',encoding='utf8'):
    d=json.loads(l);P=[float(v[1]) for v in d['v'] if v[2]]
    if P:V.append((d['h'],N.get(d['h'],d['t']),d['ty'],min(P),len(P)))
for z in sys.stdin.read().split('\n'):
    if not z.strip():continue
    a=[y.strip() for y in z.split('::')];n=a[0];r=re.compile(a[1],re.I);ty=re.compile(a[2],re.I) if len(a)>2 and a[2] else None;k=int(a[3]) if len(a)>3 and a[3] else 10
    L=[x for x in V if r.search(x[1]) and (not ty or ty.search(x[2] or ''))]
    print('##',n,len(L))
    for x in L[:k]:print('  ',x[0][:62],'|',x[1][:60],'|',x[2][:16],'|',x[3],x[4])
