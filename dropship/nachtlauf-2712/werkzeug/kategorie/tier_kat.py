# Tierartikel: Kategorie nach dem Hauptwort im Namen. tier_kat.py namen.json export.jsonl plan.json
import json,re,sys
from collections import defaultdict
N=json.load(open(sys.argv[1]));P=[];B=defaultdict(list);S='sort-tier-'
SP={'spielzeug','katzenspielzeug','kauspielzeug','baelle','plueschspielzeug','intelligenzspielzeug','interaktives-spielzeug','weiteres-spielzeug'}
NA={'naepfe','futterautomaten','trinkbrunnen','anti-schling','erhoehte-naepfe','napfzubehoer'}
LE=r'^(?:leinen|halsbaender|geschirre|halsband-leine-sets|sets-)'
# Name, Ausschluss, genuegt eines davon, sonst dazu, immer dazu, weg
R=[('halskrausen',r'halskrag|halskraus|leckschutz',r'^keramik|napf|body',{'halskrausen'},['halskrausen'],['pflege'],LE),
('hilfsmittel',r'blinde|gehhilfe|hebegeschirr|hinterbeine von|hinterbeinstütze|gelenkschützer|stützkissen',r'',{'hilfsmittel'},['hilfsmittel'],['pflege'],r'^(?:halsbaender|betten)'),
('transport',r'tragetasche|transporttasche|hundetrage|tragetuch|haustier-?rucksack|katzenrucksack|tiertasche|brusttrage',r'',{'transport'},['transport'],['pflege'],r'^(?:spielzeug)'),
('pullover',r'(?:hunde|katzen|haustier|strick|winter|weihnachts)-?(?:pullover|hoodie|sweatshirt|strickjacke)|strickjacke für|hoodie für',r'dich und',{'pullover'},['pullover'],['kleidung'],r'^(?:maentel|leinen|halsbaender|geschirre)'),
('mantel',r'(?:hunde|strick|regen|katzen)(?:mantel|jacke|weste)\b|kühlweste|regenmantel',r'strickjacke',{'maentel-jacken'},['maentel-jacken'],['kleidung'],r'^(?:pullover|halsbaender)'),
('kleid',r'hunde(?:kleid|shirt|pyjama|overall|body|kostüm)|katzen(?:kleid|shirt|pyjama)|latzhose|schlafanzug|\bshirt für',r'',{'kleider-shirts','accessoires'},['kleider-shirts'],['kleidung'],r'^(?:maentel|pullover|halsbaender)'),
('anti',r'anti-schling-?napf|napf gegen schlingen|schleckmatte|leckschale|schlecknapf|leckmatte',r'',{'anti-schling'},['anti-schling'],[],r'^(?:betten)'),
('kratz',r'kratz(?:baum|brett|matte|säule|rolle|box|ball|kugel|schale|möbel)|kletterbaum|katzenbaum',r'katzenliege|spielzeug',{'kratzmoebel'},['kratzmoebel'],['betten'],r'^(?:kleidung|naepfe)'),
('bett',r'(?:hunde|katzen|haustier)(?:bett|sofa|korb|höhle|liege|matte|zelt|nest|sessel)\b|kühlmatte|feldbett|(?:zelt|hängematte) für (?:hunde|katzen|haus)',r'spielset|auto|krallenschneiden|taschen',{'betten-koerbe'},['betten-koerbe'],['betten'],r'^(?:spielzeug|katzenspielzeug)'),
('katzenspiel',r'katzen(?:spielzeug|angel|ball)\b|(?:ball|spielzeug|kugelbahn|spielmaus|handpuppe|plüschvogel|plüschvögel|spielbox|plüschbälle|plüschclown) für katzen|katzenminze',r'kratz',{'katzenspielzeug'},['katzenspielzeug'],[],r'^(?:leinen|halsbaender|pflege|transport)'),
('spiel',r'(?:hunde|futter|kau|quietsch|schnüffel|wurf|zerr|schwimm|beiss|intelligenz)[- ]?(?:spielzeug|ball|knochen|stab|scheibe|teppich|puzzle|turm|kreisel|ente|ring)\b|(?:ball|spielzeug|plüschtier) für hunde|futterpuzzle|apportier',r'leine|napf|schale|schüssel',SP,['spielzeug'],[],r'^(?:betten|leinen|halsbaender)'),
('napf',r'(?<!saug)(?<!falt)napf\b|(?<!saug)näpfe\b|futterschale|trinkschale|futterspender|tränke\b|futterschüssel|futterteller|napfunterlage|napfhalter|trinkbrunnen|futterautomat',r'leine|laufgürtel|spielzeug|ball',NA,['naepfe'],[],r'^(?:halsbaender|leinen)'),
('pflege',r'bürste\b|fellkamm|krallen(?:schere|zange|schleifer)|pflegehandschuh|haarentferner|badehandtuch',r'spielzeug|massagebogen',{'pflege'},['pflege'],[],r'^$')]
for l in open(sys.argv[2],encoding='utf8'):
    d=json.loads(l);t=N.get(d['handle']) or d['title'] or '';T={x[10:] for x in d['tags'] if x.startswith(S)}
    if d['productType']!='Haustierbedarf' or 'sort-haustier' not in d['tags']:continue
    for n,r,no,ok,dazu,immer,weg in R:
        if re.search(r,t,re.I) and not(no and re.search(no,t,re.I)):
            p=[x for x in ([] if T&ok else dazu)+immer if x not in T];m=[x for x in T if re.search(weg,x) and x not in p] if not(T&ok) or n in('halskrausen','katzenspiel') else []
            if n in('pullover','kleid') and re.search('geschirr|leine',t,re.I):m=[x for x in m if not re.search(LE,x)]
            if p or m:P.append({'h':d['handle'],'plus':[S+x for x in p],'minus':[S+x for x in m]});B[n].append((t,p,m))
            break
json.dump(P,open(sys.argv[3],'w'),ensure_ascii=False);print(len(P))
for n,l in B.items():print('##',n,len(l),' ; '.join(f"{t[:44]} +{','.join(p)} -{','.join(m)}" for t,p,m in sorted(l,key=lambda z:-len(z[2]))[:28]))
