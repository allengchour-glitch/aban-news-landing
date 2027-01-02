# Titelregeln, die ein Wortteil fangen (Pumpspender bei Pumps): python3 hl/titelfang.py aktiv2.jsonl titelregeln.json menu.json ziel.json
# meldet Artikel, die nur wegen des Namens in einer Kategorie stehen und deren Produktart dort fast nicht vorkommt
import json,re,collections,sys,os
N=json.load(open('hl/neue_namen.json')) if os.path.exists('hl/neue_namen.json') else {};M=json.load(open(sys.argv[3]));R=[x for x in json.load(open(sys.argv[2])) if any(r[0]=='TITLE' for r in x['r'])];D=[]
for l in open(sys.argv[1],encoding='utf8'):
    if '"handle"' not in l:continue
    d=json.loads(l);D.append((d['handle'],N.get(d['handle'],d['title']),d['productType'] or '',{t.lower() for t in d['tags']}))
aus=[]
for x in R:
    if x['h'] not in M or not x['o']:continue
    T=[r for r in x['r'] if r[0]=='TITLE' and r[1] in('CONTAINS','STARTS_WITH')];tg={r[2].lower() for r in x['r'] if r[0]=='TAG' and r[1]=='EQUALS'};ty=collections.Counter();tr=[]
    for h,t,y,g in D:
        tl=t.lower();k=next((r[2] for r in T if (r[2].lower() in tl if r[1]=='CONTAINS' else tl.startswith(r[2].lower()))),None)
        if k or g&tg:ty[y]+=1
        if k and not g&tg:tr.append((h,t,y,k))
    n=sum(ty.values());gross={y for y,c in ty.items() if c>=max(3,n*.05)};S=[z for z in tr if z[2] not in gross]
    if S:aus.append((x['h'],n,S))
aus.sort(key=lambda a:-len(a[2]))
for h,n,S in aus:
    print('##',h,n,len(S))
    for z in S[:9]:print('   ',z[3],'|',z[1][:62],'|',z[2],'|',z[0][:40])
json.dump([(h,S) for h,n,S in aus],open(sys.argv[4],'w'),ensure_ascii=False)
