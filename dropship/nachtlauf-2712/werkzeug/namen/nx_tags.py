import json
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/'
A=list(json.load(open(B+'namfakt_1.json')).values())+list(json.load(open(B+'namfakt_2.json')).values())
def h(a):
    c=[x for x in A if x.startswith(a)];assert len(c)==1,(a,c);return c[0]
S=lambda s:['sort-'+x for x in s.split()]
P=[]
def z(a,plus='',minus=''): P.append({'h':h(a),'plus':S(plus),'minus':S(minus)})
# Kleidung aus der Berechnung, mit Korrekturen von Hand
U={a['h']:a for a in json.load(open(B+'nx_umz_aus.json'))}
OHNE={h(x) for x in('herren-outdoor','blaues-skinny','stiefelett','worker-boots','kleines-quad','minimalistischer')}
for k,a in U.items():
    if k in OHNE or not(a['plus'] or a['minus']): continue
    P.append({'h':k,'plus':a['plus'],'minus':a['minus']})
z('herren-outdoor','herren-sneaker herren-sneaker-mesh-atmungsaktiv','herren-sportschuhe herren-sportschuhe-laufschuhe')
z('stiefelett','damen-sandalen damen-sandalen-absatz','damen-stiefel')
z('kleines-quad','damen-umhaengetaschen','herren-handtaschen')
z('lampe-chandelier','deckenleuchten','lampen')
z('grune-gemuse','kuechengeraete','')
z('katzenfutter','tier-katzenspielzeug-minze','')
z('pet-brustschutz','hunde tier-geschirre tier-leinen','')
z('kabelloser-sim','streaming-hdmi-adapter','')
z('farbenfrohe-aug','makeuptools','augenbrauen-wimpernpflege')
z('coil-band','kalender notizbuecher','')
z('notizbuch-pl','kalender','')
z('kinder-18','kinder-malen-basteln bastelsets-diy-kits','kinderzimmer-textilien-deko')
z('yoga-lavendel','raeucherwerk-duftoele','kerzen-kerzenhalter')
z('outdoor-tragbare','lunchboxen-kuehltaschen lunchboxen-kuehltaschen-picknick','aufbewahrungsbeutel-taschen')
z('plum-blossom','werkzeug-zubehoer','werkzeug-elektro')
z('entgraten','werkzeug-zubehoer','')
z('kristall-epi','haarentfernung-epilierer','')
z('bauklotze','klemmbausteine-bausaetze','bausteine-fahrzeug-bausaetze')
z('aoxin','kochgeschirr','siebe-muehlen-messhilfen siebe-muehlen-oelspender')
z('silky','teint-make-up make-up','make-up-sets')
z('feuchtigkeitssp','teint-make-up','')
z('eisbrau','thermobecher-trinkbecher thermobecher-isoliert thermobecher-strohhalm','tassen-kaffeebecher')
z('edelstahl-papier','wc-zubehoer-taschentuchboxen','kuechenorganizer')
z('elektronischer-dig','werkzeug-mess','')
z('gesichts-scraper','gua-sha-gesichtsroller gesichts-kopf-massagegeraete','')
z('wasserfester-eye','eyeliner-kajal augen-make-up','makeuptools')
z('marmor-bad','seifenspender-bad-accessoires','')
z('ketten-spanner','velo-werkzeug-reparatur','')
z('luftreiniger-magic','luftbefeuchter-raumbefeuchter luftbefeuchter-mini-usb','')
z('pet-stufen','kuechenorganizer','')
z('ladebare-nacht','nachttischlampen lampen','')
z('tassengarnitur','trinkflaschen-thermosflaschen trinkflaschen-thermos','tassen-kaffeebecher')
z('cloud-spiegel','wanddeko','')
z('reflektierender-sitz','tier-geschirre tier-leinen tier-geschirre-reflektierend','tier-auto')
z('multifunktionaler-high','','fitness-tracker-smartbands')
z('automatischer-toi','wc-zubehoer-taschentuchboxen','')
z('28-zoll','','kinder-baby spiele-karten-geschick')
json.dump(P,open(B+'nx_tag.json','w'),ensure_ascii=False);print(len(P))
# Kategorien
I=json.load(open(B+'nx_ids.json'));G=I.pop('g');E={}
for l in open(B+'frisch5.jsonl',encoding='utf8'):
    j=json.loads(l)
    if 'title' in j: E[j['handle']]=(j.get('category') or {}).get('fullName')
K=[{'h':k,'alt':E[k],'id':i,'g':G[k]} for k,i in I.items() if k in E]
json.dump(K,open(B+'nx_kat.json','w'),ensure_ascii=False)
N={'kinder-18':'Art & Craft Kits','aoxin':'Skillets & Frying Pans','lampe-chandelier':'Chandeliers','kabelloser-sim':'Streaming & Home Media Players','eisbrau':'Tumblers','wasserfester-eye':'Eyeliners','luftreiniger-magic':'Humidifiers','ladebare-nacht':'Table Lamps','tassengarnitur':'Thermoses','silky':'Face Primer','feuchtigkeitssp':'Face Primer','plum-blossom':'Drill & Screwdriver Bits','reflektierender-sitz':'Pet Harnesses','pet-brustschutz':'Pet Harnesses','farbenfrohe-aug':'Makeup Brushes','grune-gemuse':'Salad Spinners','pet-stufen':'Spice Organizers','gan-schnell':'Power Adapters & Chargers','yoga-lavendel':'Incense Holders','v-waiste':'Leggings'}
json.dump([{'h':h(k),'name':v} for k,v in N.items()],open(B+'nx_kat_ein.json','w'),ensure_ascii=False)
