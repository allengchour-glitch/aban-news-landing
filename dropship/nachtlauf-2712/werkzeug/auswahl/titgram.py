# Endung des Adjektivs gegen das Geschlecht des Hauptworts in Artikelnamen: python3 hl/titgram.py texte.jsonl
import json,re,sys,collections
M='rucksack pullover hoodie mantel rock schal ring gürtel hut anzug blazer schuh stiefel stuhl tisch teppich vorhang bezug kissenbezug becher topf teller napf halter ständer spender schneider schäler mixer ventilator befeuchter luftbefeuchter diffuser reiniger sauger staubsauger trockner stift pinsel spiegel lippenstift lidschatten eyeliner organizer beutel koffer korb behälter adapter lautsprecher kopfhörer projektor beamer wecker ball wagen roller helm schlafsack kratzbaum trinkbrunnen anhänger armreif ohrring ohrstecker schmuckständer kerzenhalter aschenbecher trimmer rasierer jumpsuit overall bademantel pyjama cardigan kranz deckel filter schlauch sattel ständer trainer gurt griff haken knauf läufer überwurf bikini badeanzug slip büstenhalter bh body strampler fäustling handschuh regenschirm schirm kaffeebereiter wasserkocher toaster grill ofen sessel hocker schrank schreibtisch baustein würfel kreisel drache roboter sticker aufkleber wandteppich wandbehang rahmen bilderrahmen kalender'.split()
N='kleid hemd shirt top set sweatshirt tanktop armband halsband tuch halstuch kissen sofa regal licht nachtlicht spielzeug auto fahrzeug gerät massagegerät ladegerät kabel netzteil gehäuse etui portemonnaie mäppchen trikot kostüm korsett mieder messer besteck geschirr hundegeschirr seil band haarband stirnband uhrenarmband brett schneidebrett glas bild poster puzzle modell zelt bett nest spiel puzzlespiel öl serum gel puder rouge pflaster mikrofon radio tablett körbchen schälchen kabel tape garn fell laken bettlaken duvet bänkli schloss stativ werkzeug'.split()
F='hose jacke tasche uhr bluse tunika weste jeans leggings mütze kappe cap krawatte sandale brille sonnenbrille kette halskette brosche lampe leuchte lichterkette kerze vase schale schüssel pfanne kanne teekanne tasse flasche trinkflasche dose box matte decke bürste zahnbürste kamera maus tastatur hülle maske creme lotion palette schürze leine hundeleine figur puppe girlande kugel wanduhr armbanduhr smartwatch handtasche umhängetasche schultertasche bauchtasche geldbörse brieftasche mappe wanne waage säge zange schere feile pumpe düse spritze dusche armatur steckdose batterie halterung abdeckung plane folie tapete bordüre gardine bettwäsche auflage einlage perücke haarspange spange klammer schleife fliege'.split()
G={}
for L,g in((M,'m'),(N,'n'),(F,'f')):
    for w in L:G[w]=g
S=sorted(G,key=len,reverse=True)
def gen(w):
    w=w.lower()
    for s in S:
        if w==s or w.endswith(s) and len(w)>=len(s)+3 or w.endswith('-'+s):return G[s],s
    return None,None
A=re.compile(r'^[A-ZÄÖÜ][a-zäöüß-]+(er|es|e)$');a=re.compile(r'^[a-zäöü][a-zäöü-]+(er|es|e)$')
NOT={'damen','herren','kinder','leder','winter','sommer','silber','kupfer','filter','becher','laser','super','power','outdoor','ober','unter','hinter','wasser','zimmer','mädchen','unisex','retro','vintage','tiger','leoparden','blumen','schweizer','berliner','wiener','zürcher','berner','luzerner','basler','teller','feder','papier','bücher','bilder','eier','fächer','körper','messer','muster','träger','ständer','halter','drei','vier','fünf','sechs','sieben','acht','zehn','zwei','hohe','kurze','lange'}
C=collections.Counter();R=[]
NN=json.load(open('/tmp/claude-0/s/427061884732/scratchpad/gmc/hl/neue_namen.json'))
for l in open(sys.argv[1],encoding='utf8'):
    d=json.loads(l);t=d['t'];T=re.split(r'\s+',t)
    if len(T)<2:continue
    if not A.match(T[0]) or T[0].lower() in NOT:continue
    ends=[A.match(T[0]).group(1)];i=1
    while i<len(T) and a.match(T[i].rstrip(',')) and T[i].rstrip(',') not in ('für','ohne','eine','seine'):ends.append(a.match(T[i].rstrip(',')).group(1));i+=1
    if i>=len(T):continue
    n=T[i].rstrip(',.;:');
    if not n[:1].isupper():continue
    # folgt direkt noch ein Hauptwort (Apposition), nimm das letzte vor Präposition/Komma
    j=i
    while j+1<len(T) and T[j+1][:1].isupper() and not T[j].endswith(',') and re.match(r'^[A-ZÄÖÜ]',T[j+1]):j+=1
    n=T[j].rstrip(',.;:');g,s=gen(n)
    if not g:continue
    soll={'m':'er','n':'es','f':'e'}[g]
    if any(e!=soll for e in ends):
        if soll!='e' and all(e=='e' for e in ends) and re.search(r'(en|er|e|s)$',n.lower()) and not n.lower().endswith(s):continue
        R.append((d['h'],t,n,g,ends))
print(len(R))
for r in R:print(r[1][:88],'|',r[2],r[3],'/'.join(r[4]))
json.dump([r[0] for r in R],open('/tmp/claude-0/s/427061884732/scratchpad/gmc/hl/titgram.json','w'))
