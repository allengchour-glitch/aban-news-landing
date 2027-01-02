# Welche Anlegetage beim Lieferanten lohnen sich: python3 tage.py offen.json aus.json ; offen = Liste von Handles, die uns am meisten nützen
import json,glob,re,collections,bisect,datetime,sys,os
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/'
C=json.load(open(B+'cjcode.json'));S={}
for k,v in C.items():
    for h,s in v:
        m=re.match(r'^CJ([A-Z]{2,4})(\d{5,8})\d{2}[A-Z]{2}$',re.sub(r'^CJ-','',s))
        if m:S[h]=int(m.group(2))
P={}
for f in glob.glob(B+'*cj*.jsonl')+glob.glob(B+'hl/*cj*.jsonl'):
    for l in open(f,encoding='utf8',errors='ignore'):
        try:p=json.loads(l)
        except Exception:continue
        if p.get('pid') and p.get('h'):P[p['h']]=str(p['pid'])
T=collections.defaultdict(list)
for h,p in P.items():
    if h in S and re.fullmatch(r'\d{19}',p) and p[:2] in('24','25','26'):
        try:T[datetime.date(2000+int(p[:2]),int(p[2:4]),int(p[4:6]))].append(S[h])
        except ValueError:pass
D=sorted((d.toordinal(),sorted(v)[len(v)//2]) for d,v in T.items())
# monoton machen
M=[];hi=0
for o,n in D:
    if n>hi:M.append((o,n));hi=n
O=[o for o,_ in M];N=[n for _,n in M];print('Stützpunkte',len(M),datetime.date.fromordinal(O[0]),N[0],datetime.date.fromordinal(O[-1]),N[-1])
def tag(n):
    i=bisect.bisect(N,n)
    if i==0 or i==len(N):return None
    a,b=N[i-1],N[i];return O[i-1]+(O[i]-O[i-1])*(n-a)/(b-a)
def menge(o):
    i=min(max(bisect.bisect(O,o),1),len(O)-1);return (N[i]-N[i-1])/(O[i]-O[i-1])
off=set(json.load(open(sys.argv[1])));A=collections.Counter();Z=collections.Counter();alt=altz=0
for h,n in S.items():
    t=tag(n)
    if t is None:alt+=1;altz+=h in off;continue
    A[int(t)]+=1;Z[int(t)]+=h in off
print('zu alt/neu',alt,'davon gesucht',altz)
R=[(Z[o]/max(menge(o),100)*100,datetime.date.fromordinal(o).isoformat(),Z[o],A[o],round(menge(o))) for o in A]
R.sort(reverse=True);json.dump([(r[1],r[2],r[3],r[4]) for r in R],open(sys.argv[2],'w'));print('Tage',len(R));print(R[:12])
for k in (25,50,100,200,400):print(k,'Tage: gesucht',sum(r[2] for r in R[:k]),'alle',sum(r[3] for r in R[:k]),'Artikel beim Lieferanten',sum(r[4] for r in R[:k]),'Punkte',sum(r[4] for r in R[:k])//2)
