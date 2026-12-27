# Adjektivendung gegen das Geschlecht des Hauptworts pruefen; Geschlecht kommt aus der Mehrheit der eigenen Titel
import json,re,collections,sys
A=[json.loads(l) for l in open('../bildmodell/aktiv.jsonl',encoding='utf8')]
ADJ=r'[A-ZÄÖÜa-zäöü][a-zäöüß]+?(?:[a-zäöü]+-[a-zäöü]+?)?'
RX=re.compile(r'(?:^|(?<=[–·,|:] )|(?<=& )|(?<=und ))((?:[A-ZÄÖÜ]?[a-zäöü-]*[a-zäöü](?:er|es|e),? )+)((?:[A-ZÄÖÜ0-9][\wäöüÄÖÜ]*[-‑ ])*?)([A-ZÄÖÜ][a-zäöü]{2,})\b')
NIX=set('eine der die das ihre seine deine ohne sowie alle beide zwei drei jede diese viele mehrere andere ihrer deiner unser unserer wenige einige keine meine welche solche aller vier'.split())
F=[]
for p in A:
    t=p['title']
    for m in RX.finditer(t):
        ad=[x.strip(' ,') for x in m[1].split()];mid=m[2];n=m[3]
        if m.start()==0 or True:
            if any(x.lower() in NIX for x in ad):continue
            # Hauptwort kann noch folgen: «Schwarze Leder Tasche» -> letztes Substantiv der Kette
            rest=t[m.end():];k=re.match(r'((?:[-‑ ][A-ZÄÖÜ][a-zäöüA-ZÄÖÜ]+)*)',rest)[1]
            kette=re.split(r'[-‑ ]',(mid+n+k).strip());kopf=kette[-1].lower()
            if not re.fullmatch(r'[a-zäöü]{3,}',kopf):continue
            F.append((p['handle'],t,ad,kopf,m.start(1),m[1]))
C=collections.defaultdict(collections.Counter)
E=lambda a:'er' if a.endswith('er') else 'es' if a.endswith('es') else 'e'
VOR={}
for h,t,ad,k,_,_2 in F:
    e={E(a) for a in ad}
    if len(e)==1:C[k][e.pop()]+=1
gr={k:c for k,c in C.items() if sum(c.values())>=12}
kurz=sorted(gr,key=len)
def stamm(k):
    b=None
    for s in kurz:
        if len(s)>=4 and k.endswith(s) and k!=s and len(k)-len(s)>=3:b=s;break
    return b or k
S=collections.defaultdict(collections.Counter)
for h,t,ad,k,_,_2 in F:
    e={E(a) for a in ad}
    if len(e)==1:S[stamm(k)][e.pop()]+=1
G={}
for k,c in S.items():
    n=sum(c.values());b,z=c.most_common(1)[0]
    if n>=10 and z/n>=.72:G[k]=b
W=[]
for h,t,ad,k,pos,roh in F:
    s=stamm(k)
    if s in G and any(E(a)!=G[s] for a in ad):W.append((s,G[s],h,t,ad))
print(len(F),'Stellen',len(G),'Woerter',len(W),'Verstoesse')
json.dump([W,G],open('gram.json','w'),ensure_ascii=False)
c=collections.Counter(w[0] for w in W)
print(' '.join(f"{k}:{G[k]}/{sum(S[k].values())}/{c[k]}" for k,_ in c.most_common(400)))
# ---- zweiter Teil: echte Adjektive, Vorschlag bauen
import html
W2=collections.Counter()
for l in open('texte.jsonl',encoding='utf8'):
    W2.update(re.findall(r'(?<![\wäöüß-])[a-zäöüß-]{3,}(?![\wäöüß])',html.unescape(re.sub(r'<[^>]+>',' ',json.loads(l)['descriptionHtml']))))
def stammadj(a):
    a=a.lower()
    for e in('er','es','e'):
        if a.endswith(e):
            s=a[:-len(e)]
            if sum(W2[s+x]>=2 for x in('e','er','es','en','em'))>=3:return s,e
    return None
GLEICH={'sneaker':'er','kissen':'es','pullover':'er','stiefel':'er','anhänger':'er','becher':'er','gürtel':'er','halter':'er','organizer':'er','lautsprecher':'er','slipper':'er','controller':'er','lidschatten':'er','ärmel':'er','concealer':'er','wecker':'er','kopfhörer':'er','strampler':'er','loafer':'er','ständer':'er','sneakers':'e','luftbefeuchter':'er','halsketten':'e','haarschneider':'er','kochtopf':'er','nagelsticker':'er','slip':'er','pumps':'e','overall':'er','cardigan':'er','jumpsuit':'er','ventilator':'er'}
WEG={'licht','form','design','press','outdoor','stil','schwarz','taille','unisex','schnitt','stoff','fassungsvermögen','farben','grössen','hunde','ärmel','flops','box','baumwolle','slip','kissenbezug','stift','ball','uhr','ring'} 
WEG-={'ball','uhr','ring','kissenbezug','stift','box'}
J=[];R=[]
for h,t,ad,k,pos,roh in F:
    s=stamm(k)
    if s not in G or s in WEG:continue
    ziel=G[s];q=[stammadj(a) for a in ad]
    if None in q:continue
    if s in GLEICH:
        erlaubt={GLEICH[s],'e'}
        if all(e in erlaubt for _,e in q) and len({e for _,e in q})==1:continue
        ziel=GLEICH[s] if not all(e=='e' for _,e in q) else 'e'
    if all(e==ziel for _,e in q):continue
    neu=roh
    for a,(st,e) in zip(ad,q):
        b=a[:len(st)]+ziel
        neu=re.sub(r'(?<![\wäöüß-])'+re.escape(a)+r'(?![\wäöüß])',b,neu,1)
    if neu==roh:continue
    R.append((s,ziel,h,t,t[:pos]+neu+t[pos+len(roh):],pos))
R0=[r for r in R if r[5]==0];print('Vorschlaege',len(R),'am Anfang',len(R0));json.dump(R,open('gram_vor.json','w'),ensure_ascii=False)
