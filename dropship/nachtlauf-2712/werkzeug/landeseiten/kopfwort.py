# Passt der Name zur Kategorie? Kopfwort des Titels (Bluse, Stiefel, Tasse …) gegen die sort-Tags, gelernt am ganzen Katalog.
# python3 kopfwort.py export.jsonl -> kopfwort.json  [{h,t,kopf,hat,soll,anteil,n}]
import json,re,sys,collections
F=sys.argv[1];P=[]
PR=re.compile(r'\s(?:mit|für|fürs|aus|in|im|ohne|von|vom|zum|zur|und|oder|auf|als|an|am|bis|ab|unter|wie|nach|gegen|·|–|-|«|»)\s|[,;:(·«0-9]')
for l in open(F,encoding='utf8'):
    j=json.loads(l)
    if 'title' in j: P.append((j['handle'],j['title'],[t for t in j['tags'] if t.startswith('sort-')],(j.get('category') or {}).get('fullName','')))
Z=collections.Counter()
def teile(w): return re.split(r'[-/&]',w.lower())
for h,t,S,c in P:
    for w in re.findall(r'[A-Za-zÄÖÜäöüéè&/-]{3,}',t): Z[teile(w)[-1]]+=1
W={w for w,n in Z.items() if n>=25 and len(w)>=4}
def grund(w):
    w=teile(w)[-1]
    for k in range(0,len(w)-3):
        s=w[k:]
        if s in W and k==0 and not any(w[i:] in W and len(w)-i>=4 for i in range(3,len(w)-3)): return s
    # kürzeste bekannte Endung ab 4 Buchstaben, sonst Wort selbst
    E=[w[i:] for i in range(len(w)-4,0,-1) if w[i:] in W and i>=3]
    return E[-1] if E else w
def kopf(t):
    v=PR.split(' '+t+' ',1)[0].strip() if not PR.match(' '+t) else t
    ws=[w for w in re.findall(r'[A-Za-zÄÖÜäöüéè&/-]{3,}',v) if w[0].isupper()]
    return grund(ws[-1]) if ws else ''
def geschl(S):
    d=any(x.startswith('sort-damen') for x in S);h=any(x.startswith('sort-herren') for x in S);k=any(x.startswith('sort-kinder') or x.startswith('sort-baby') for x in S)
    return ('d' if d else '')+('h' if h else '')+('k' if k else '') or '-'
ALL=collections.Counter(x for _,_,S,_ in P for x in S);TAG={x for x,n in ALL.items() if n>=10}
V=collections.defaultdict(collections.Counter);N=collections.Counter();K={}
for h,t,S,c in P:
    k=(geschl(S),kopf(t));K[h]=k;N[k]+=1
    for x in set(S)&TAG: V[k][x]+=1
O=[]
for h,t,S,c in P:
    k=K[h];n=N[k]
    if n<12 or not k[1] or not S: continue
    s=set(S)&TAG;best=[(x,m/n) for x,m in V[k].most_common(6)]
    if not best or best[0][1]<0.55 or best[0][0] in s: continue
    eng=[x for x in s if ALL[x]<6000];hoch=max([V[k][x]/n for x in eng] or [0])
    if hoch<0.06: O.append({'h':h,'t':t,'g':k[0],'kopf':k[1],'hat':sorted(s),'soll':best[0][0],'anteil':round(best[0][1],2),'n':n})
json.dump(O,open('kopfwort.json','w'),ensure_ascii=False)
G=collections.defaultdict(list)
for o in O: G[(o['g'],o['kopf'],o['soll'])].append(o)
print('Artikel',len(P),'auffällig',len(O),'Gruppen',len(G))
for k,L in sorted(G.items(),key=lambda x:-len(x[1]))[:70]: print(len(L),k,L[0]['anteil'],'|',' · '.join(x['t'][:42]+' ['+','.join(y[5:] for y in x['hat'][:2])+']' for x in L[:3]))
