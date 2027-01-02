# Falsches Geschlecht am Satzanfang: python3 hl/genus.py texte.jsonl aus.json ; lernt das Geschlecht aus allen Texten
import json,re,sys,html,collections
T=[]
for l in open(sys.argv[1],encoding='utf8'):
    d=json.loads(l);t=html.unescape(re.sub(r'<[^>]+>',' ',re.split(r'🛡️|Versand &amp; Lieferung',d['d'] or '')[0]));T.append((d['h'],d['t'],re.sub(r'\s+',' ',t).replace('\u00ad','')))
G={'Der':'m','Dieser':'m','Die':'f','Diese':'f','Das':'n','Dieses':'n'}
R=re.compile(r'(?:(?<=[.!?¦] )|^ ?)(Der|Dieser|Die|Diese|Das|Dieses)((?: [a-zäöü][a-zäöüß-]+e)*) ((?:[A-ZÄÖÜ][\w-]*[- ]?)*[A-ZÄÖÜ][a-zäöüß]{2,}) (ist|besteht|hat|bietet|sorgt|misst|verfügt|lässt|eignet|passt|kommt|trägt|wird|kann|besticht|überzeugt|vereint|sitzt|enthält|kombiniert|verleiht|macht|hält|schützt|wiegt)\b')
C=collections.defaultdict(collections.Counter);F=[]
def kopf(n):
    w=re.split(r'[- ]',n)[-1];return w
for h,t,x in T:
    for m in R.finditer(x):
        k=kopf(m.group(3));C[k.lower()][G[m.group(1)]]+=1;F.append((h,t,m.group(1),m.group(2),m.group(3),k,x[m.start():m.start()+150]))
# Endteile zusammenlegen: das häufigste bekannte Ende entscheidet
E=collections.defaultdict(collections.Counter)
for w,c in C.items():
    for i in range(0,len(w)-3):E[w[i:]].update(c)
def g(w):
    w=w.lower()
    for i in range(0,len(w)-3):
        c=E.get(w[i:])
        if c and sum(c.values())>=8:
            a,n=c.most_common(1)[0]
            if n/sum(c.values())>=.8:return a,n,sum(c.values()),w[i:]
            return None
    return None
O=[]
for h,t,a,adj,n,k,x in F:
    r=g(k)
    if r and r[0]!=G[a]:O.append({'h':h,'t':t,'a':a,'adj':adj,'n':n,'soll':r[0],'basis':r[1:],'x':x})
print(len(F),len(C),len(O),len({o['h'] for o in O}));json.dump(O,open(sys.argv[2],'w'),ensure_ascii=False)
for o in O[:60]:print(o['soll'],'|',o['basis'],'|',o['x'][:110])
