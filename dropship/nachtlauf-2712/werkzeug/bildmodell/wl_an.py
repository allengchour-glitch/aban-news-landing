# Namen der Arbeitsliste prüfen und in Schreiblisten teilen: python3 wl_an.py wil.json wl/ ziel   -> ziel_mt.json (Kleider, Schuhe), ziel_st.json (übrige)
import json,sys,re,glob,collections
L=json.load(open(sys.argv[1]));D=sys.argv[2];Z=sys.argv[3];R='/tmp/claude-0/s/427061884732/scratchpad/gmc/'
LOB=re.compile(r'elegant|stilvoll|hochwertig|\bideal|perfekt|einzigartig|bequem|vielseitig|trendy|trendig|modisch|schick|\bsüss(?!igkeit|wasser)|\bedel(?!stahl)|edles|premium|kreativ|luxuriös|raffiniert|stylish|\bcool\b|angenehm|wunderschön',re.I)
ANS=[r'kapuze|hoodie',r'langarm|lange[nr]? ärmel|langärm|long ?sleeve',r'kurzarm|kurzärm|kurze[nr]? ärmel|short ?sleeve',r'ärmellos|ohne ärmel',r'v-ausschnitt|v-neck|v-hals',r'rundhals|rundkragen|runde[rn]? ausschnitt|o-ausschnitt|rundausschnitt',r'rollkragen|stehkragen|hohe[rn]? kragen',
 r'blumen|floral|blüten',r'streif',r'karo|kariert',r'leopard|leo-',r'punkte|gepunktet|tupfen',r'spitze(?!r)\b|spitzen',r'strick',r'jeans|denim',r'(?<!kunst)leder',r'mantel',r'jacke',r'weste',r'overall|jumpsuit|strampler',r'\brock\b|(?<!b)röcke',r'kleid\b',r'hose',r'shorts',r'hemd',r'bluse',r't-shirt',r'pullover|sweatshirt|pulli',r'cardigan|kardigan',
 r'sandale|sandalette',r'stiefel|boots',r'slip-?on|slipper|loafer|mokassin|hineinschlüpf',r'schnür',r'sneaker|laufschuh|turnschuh|sportschuh',r'absatz|pumps|heel',r'hausschuh|pantoffel',r'geschirr',r'halsband|halsbänder',r'leine\b|leinen\b(?=.*hund)',r'rucksack',r'umhängetasche|schultertasche|crossbody',r'bauchtasche|gürteltasche|hüfttasche',r'clutch',r'halskette|collier',r'armband|armreif',r'ohrstecker',r'ohrhänger',r'brosche',r'puzzle',r'einfarbig|unifarben|\buni\b',r'maxi|bodenlang|knöchellang',r'mini',r'midi|knielang',r'für (?:herren|männer)|herren',r'für (?:damen|frauen)|damen',r'skinny|slim|eng anliegend',r'samt\b',r'seide',r'bikini|zweiteil',r'badeanzug|einteil',r'fleece|plüsch|flanell',r'wasserdicht',r'kette\b']
ANS=[re.compile(x,re.I) for x in ANS]
N={}
for f in sorted(glob.glob(D+'/n*.txt')):
    for z in open(f,encoding='utf8'):
        z=z.strip()
        if not z:continue
        t=z.split('|');n=int(t[0]);
        if n in N:print('DOPPELTE NUMMER',n,f)
        N[n]=(t[1].strip(),t[2].strip() if len(t)>2 else None)
weg={int(z.split()[0]) for z in open(D+'/weg.txt')} if glob.glob(D+'/weg.txt') else set()
NN=json.load(open(R+'hl/neue_namen.json'));T={};K={}
for l in open(R+'hl/aktopt_neu.jsonl',encoding='utf8'):
    p=json.loads(l);T[p['handle']]=NN.get(p['handle'],p['title']);K[p['handle']]=(p.get('category') or {}).get('fullName') or ''
neu={L[n]['h']:t for n,(t,_) in N.items()}
ALT=collections.defaultdict(list)
for h,t in T.items():
    if h not in neu:ALT[t.lower()].append(h)
S=collections.Counter(t.lower() for t in neu.values());F=0;M=[];Q=[];V=0
for n,(t,zus) in sorted(N.items()):
    x=L[n];h=x['h']
    if n in weg:continue
    if not 24<=len(t)<=62:print('LÄNGE',n,len(t),t);F+=1
    if LOB.search(t):print('LOB',n,t);F+=1
    if 'ß' in t:print('ESZETT',n,t);F+=1
    if S[t.lower()]>1:print('DOPPELT hier',n,t);F+=1
    if t.lower() in ALT:print('DOPPELT im Shop',n,t,ALT[t.lower()][:2]);F+=1
    if t==T.get(h):V+=1;continue
    o=T.get(h,x['t']);pw=[a.pattern for a in ANS if a.search(o) and not a.search(t)]
    e={'h':h,'t':t}
    if zus:e['zus']=zus
    if pw:e['pw']='|'.join(pw)
    k=K.get(h,'')
    if 'Clothing' in k and 'Accessories >' not in k.split('Clothing')[-1][:13] or '> Shoes' in k or 'Uniforms' in k:M.append(e)
    else:Q.append(e)
json.dump(M,open(R+Z+'_mt.json','w'),ensure_ascii=False);json.dump(Q,open(R+Z+'_st.json','w'),ensure_ascii=False)
print('Namen',len(N),'Kleider/Schuhe',len(M),'übrige',len(Q),'gleich',V,'Fehler',F)
