# Widerspruch entscheiden: uebliches Google-Feld des Hauptworts im Katalog
import json,re,collections
B='/tmp/claude-0/s/427061884732/scratchpad/'
P=json.load(open(B+'kat/voll.json'))['produkte'];T=json.load(open(B+'gmc/titel_jetzt.json'));R=json.load(open(B+'gmc/gkv_r.json'))
def nomen(t):
    t=re.sub(r'«[^»]*»','',t);t=re.split(r'(?: (?:mit|für|fürs|aus|im|in|zum|zur|und|von|vom|ohne|bis|als|auf|ab|am|bei|zu|gegen|nach)\b|[·–,:(+/&]| - )',t)[0]
    w=[x for x in re.findall(r'[A-Za-zÄÖÜäöüß-]+',t) if x[0].isupper() and len(x)>2];return w[-1].lower().replace('-','') if w else ''
Z=collections.Counter(nomen(T.get(p['handle'],p['title'])) for p in P)
G=sorted([w for w,n in Z.items() if n>=8 and len(w)>=4],key=len)
def grund(w):
    for g in G:
        if w.endswith(g):return g
    return w
V=collections.defaultdict(collections.Counter)
for p in P:
    if p.get('g'):V[grund(nomen(T.get(p['handle'],p['title'])))][p['g']]+=1
o=lambda c:c.split(' > ')[0]
A=[];U=[]
for i,x in enumerate(R):
    w=grund(nomen(x['t']));C=V[w];n=sum(C.values());Ob=collections.Counter()
    for k,v in C.items():Ob[o(k)]+=v
    if n>=8 and Ob:
        top,v=Ob.most_common(1)[0]
        x['w']=w;x['n']=n;x['ant']=round(v/n,2);x['top']=top
        if v/n>=.6:
            best=[k for k,_ in C.most_common(12) if o(k)==top]
            bg=max(best,key=lambda k:(C[k]))
            if top==o(x['g']):x['u']='google ok'
            elif top==o(x['s']) or (top,o(x['s'])) in {('Luggage & Bags','Apparel & Accessories'),('Apparel & Accessories','Luggage & Bags')}:x['u']='google falsch';x['neu']=bg
            else:x['u']='beide anders';x['neu']=bg
            A.append((i,x));continue
    U.append((i,x))
c=collections.Counter(x['u'] for _,x in A);print(c,'offen',len(U))
json.dump({'A':A,'U':U},open(B+'gmc/gkent.json','w'),ensure_ascii=False)
k=lambda c:c.split(' > ')[-1][:30]
for i,x in A:
    if x['u']=='google falsch':print(i,x['t'][:52],'|',x['w'],x['n'],x['ant'],'|',k(x['g']),'→',k(x['neu']))
