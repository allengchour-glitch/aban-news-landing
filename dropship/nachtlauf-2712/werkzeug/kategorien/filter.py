import json,re,collections,random
S='/tmp/claude-0/s/427061884732/scratchpad/kat/'
V=json.load(open(S+'voll.json'))['produkte'];T=json.load(open(S+'../gmc/titel_jetzt.json'))
A=json.load(open(S+'v1.json'));R=json.load(open(S+'v2.json'))
def nomen(t):
    t=re.sub(r'«[^»]*»','',t);t=re.split(r'(?: (?:mit|für|fürs|aus|im|in|zum|zur|und|von|vom|ohne|bis|als|auf|ab|am|bei|zu|gegen|nach)\b|[·–,:(+/]| - )',t)[0]
    w=[x for x in re.findall(r'[A-Za-zÄÖÜäöüß-]+',t) if x[0].isupper() and len(x)>2];return w[-1].lower().replace('-','') if w else ''
Z=collections.Counter(nomen(T.get(p['handle'],p['title'])) for p in V);G=sorted([w for w,n in Z.items() if n>=10 and len(w)>=4],key=len)
C={}
def grund(w):
    if w in C:return C[w]
    r=w
    for g in G:
        if w.endswith(g):r=g;break
    C[w]=r;return r
M=collections.defaultdict(collections.Counter)
for p in V:
    u=grund(nomen(T.get(p['handle'],p['title'])))
    for t in p['tags']:
        if t.startswith('sort-') or t=='tassen-becher':M[t][u]+=1
# v2: nur Rucksack-Regeln dazunehmen
for h,o in R.items():
    a=A.setdefault(h,{'id':o['id'],'t':o['t'],'plus':[],'minus':[]})
    for t in o['plus']:
        if t not in a['plus']:a['plus'].append(t)
J=[];weg=collections.Counter();W=[];n=0
FREI=re.compile(r'(kinder|baby|tier|hunde|katzen|haustier|klemmbausteine|bausteine|nachtlichter|retro|handtaschen|herren-hemden|make-up|broschen|werkzeug-hand|wanderschuhe|damen-umhaengetaschen|herren-umhaengetaschen|blumen-schmetterlings|schmuck|kochgeschirr|damen-kleider|damen-schals|herren-jacken-maentel|damen-jacken-maentel|armbaender|ohr|ringe|ketten|halsketten|punk|vintage|vergoldet|zirkonia|edelstahl|perlen|herz|minimal|puzzles|notizb|schreibwaren|rucksaecke|uhrenarm|lampen|deckenleuchten)')
HART=[('sort-damen-roecke',r'kleid'),('sort-herren-hosen',r'kleid')]
for h,o in A.items():
    if re.search(r'(?i)drohne|quadrocopter|quadcopter|helm(?!ut)',o['t']):weg['Drohne/Helm']+=1;continue
    u=grund(nomen(o['t']));P=[]
    for t in o['plus']:
        m=M[t];k=sum(m.values())
        if t.startswith('sort-damen-roecke') and re.search('(?i)kleid',o['t']):weg['Kleid unter Rock']+=1;W.append((t,o['t']));continue
        if t.startswith('sort-damen-kleider') and (not re.search('(?i)kleid|robe|abaya|dirndl',o['t']) or re.search('(?i)nachthemd|bademantel|(?<!volant)(?<!falten)(?<!tüll)(?<!plissee-)rock(?!teil)|kleidungs|bekleid|verkleid|kleiderb|kleiders',o['t'])):weg['kein Kleid']+=1;W.append((t,o['t']));continue
        if t=='sort-schmuck' and re.search('(?i)kleid|hemd|schleife|tasche|hut(?![a-z])',o['t']):weg[t]+=1;W.append((t,o['t']));continue
        if t=='sort-buero' and m[u]<2 and not re.search('(?i)stift|heft|büro|schreib|papier|ordner|marker|füll(er|fed)|feder|kalender|notiz|block|mappe|locher|tacker|lineal|spitzer|radierer|stempel|taschenrechner|kreide|umschlag|brief|tisch|buch|kugel|tinte|klammer|akten|dokument|visitenkart|sticker|klebe',o['t']):weg[t]+=1;W.append((t,o['t']));continue
        if k>=25 and m[u]<max(2,k*0.002) and not FREI.match(t[5:]) and t!='sort-buero':weg[t]+=1;W.append((t,o['t']));continue
        P.append(t)
    if P:J.append({'id':o['id'],'h':h,'plus':P});n+=len(P)
json.dump(J,open(S+'plus.json','w'),ensure_ascii=False);json.dump(W,open(S+'plus_weg.json','w'),ensure_ascii=False)
print('Artikel',len(J),'Zuordnungen',n,'weggelassen',sum(weg.values()),weg.most_common(12))
random.seed(5);print('\n'.join(f'- {t[5:]} | {x[:58]}' for t,x in random.sample(W,34)))
