import json,re,collections,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):exec(open('umleitziel.py').read())
RE=[(r'IPL|Haarentfern|Epilier','haarentfernung-epilierer'),(r'Press-?on|Cat.?s Eye Nail|Kunstn[äa]gel','kunstnaegel-press-on'),
(r'Nagel(?:fräse|feile|pflege|lampe)|Lichttherapie-Nägel|Nagel-','nagelpflege-werkzeuge'),(r'Nagel|Nägel|Nail','kunstnaegel-press-on'),
(r'Akku-?Rasier|Rasierer|Bart','sub-bart-rasur'),(r'Microneedl|Dermaroll|Lifting|EMS|Mikrostrom|Ultraschall.*(?:Haut|Gesicht|Körper)|Hochfrequenz|Radiofrequenz|Thermage|Beauty-(?:Gerät|Instrument)','mikrostrom-lifting-geraete'),
(r'Augenmassage','augenmassagegeraete'),(r'(?:Nacken|Schulter|Rücken|Taillen).*Massage|Massage.*(?:Nacken|Schulter|Rücken)','nacken-ruecken-massagegeraete'),(r'Massagekissen|Massagematte|Sitzauflage','massagekissen-matten'),(r'Massage|Massager','gesichts-kopf-massagegeraete'),
(r'Mitesser|Porenrein|Poren','porenreiniger-mitesser'),(r'Maske.*Gesicht|Gesichtsmaske|Masken-?Pad|Brust-Pad','gesichtsmasken-peelings'),(r'Reinigungs?gerät.*(?:Gesicht|Haut)|Gesichtsreinig','gesichtsreinigung-toner'),
(r'Creme|Cream|Serum|Lotion|Salbe|Toner|Sonnenschutz|Sonnencreme|SPF|Gel\b.*Haut|Rollerball|Öl für','gesichtscreme-serum'),(r'Steamer|Dampfgerät|Gesichtsdampf','gesichtsdampfer-nanospray'),
(r'Parfüm|Parfum|Fragrance|Duft(?:öl|kerze|lampe|set)|Aroma|Räucher|Wachs-Schmelz|Diffus','aroma-diffuser-duftlampen'),
(r'Router|WLAN|Ethernet|Switch für|Signalverst|Gigabit','netzwerk-router'),(r'Survival|Überleben|Outdoor.*(?:Kit|Werkzeug)|Erste-Hilfe-Bein|Taktische','wander-kletter-survival'),
(r'Shisha|Feuerzeug|Kohleanz|Aschenbecher|Kerzenanz|Lighter','camping-outdoor'),(r'Radarwarn|Tacho|OBD','auto-diagnose-messgeraete'),
(r'Hund.*(?:Trainer|Bell|Zündung|Zaun|Erzieh)|Drahtloser Zaun|Bellent','haustier-hunde'),(r'Hunde?.*(?:Pullover|Sweater)|Haustierpullover','tier-pullover'),(r'Katze.*(?:Spiel|Laser)|Laser.*Katze','tier-katzenspielzeug'),
(r'(?:Uhr|Watch).*(?:Damen|Frauen|Mädchen)|Damen.*(?:Uhr|Watch)','uhren-damen'),(r'Kinder.*(?:uhr|Watch)|(?:uhr|Watch).*Kinder','digitaluhren'),
(r'Mixer|Mahlwerk|Entsafter|Küchenmaschine|Standmixer|Eierkocher|Dampfgarer|Kochtopf.*elektr|Elektrischer Kochtopf','kuechenmaschinen-geraete'),(r'Wasserfilter|Wasserspender','wasserfilter-wasserspender'),
(r'Klemmbaustein|Bauklötze|Bausteine|Baustein','klemmbausteine-bausaetze'),(r'Solar.*(?:Lamp|Licht|Leucht)|Gartenl','garten-aussenleuchten'),(r'Nachtlicht|Rauschgerät','nachtlichter-ambiente'),
(r'Tischlampe|Bettlampe|Nachttisch|Leselampe|Schreibtischlampe','tisch-nachttischlampen'),(r'Lichterkette|LED-Baum|Neon','led-streifen-lichterketten'),(r'UV-.*Lampe|UV-Lampe|Desinfekt|Steril','desinfektion-reinigungsgeraete'),(r'Lichtwecker|Wecker','wecker-radiowecker'),(r'Taschenlampe|Stirnlampe','taschenlampen'),
(r'Basketball|Fussball|Trainings?-Ball|Training-Ball','ballsport-teamsport'),(r'Badeshort','herren-bademode'),(r'Helm','motorrad-zubehoer-teile'),(r'Hantel|Kettlebell|Fitness|Expander','fitness-training'),(r'Schwimmweste|Schwimm','schwimmen-tauchen-wassersport'),
(r'Luftdruckpumpe|Luftkompressor|Kompressor','reifen-luftpumpen'),(r'Ladegerät|Ladekabel|USB-A','ladegeraete-netzteile'),(r'Arbeitsschuh|Sicherheitsschuh','arbeitsschuhe'),(r'Einlegesohle|Sohlen für','herren-sportschuhe'),
(r'Wärmepad|Heizkissen|Handwärmer|Heizschal|beheiz|Heizsocken','waerme-komfort'),(r'Sticker','sticker-aufkleber'),(r'Flugzeug|Helikopter|Drohne|Vierteltrieb|Tuner','rc-helikopter-flugzeuge'),(r'Kostüm','ft-kostuem-accessoire'),
(r'Tasche|Beutel|Sack\b|Kleidersäcke','sub-taschen'),(r'Tätowier|Tattoo','make-up-sets'),(r'Make-up|Pinsel','make-up-pinsel-tools'),(r'Ozon|Luftreinig|Lufterfrisch','luftreiniger-klimageraete'),(r'Schlüsselanh|Schlüssel-','schluessel-taschenanhaenger'),
(r'Hammer|Zange|Werkzeug|Schneidemaschine|Versiegel|Kalibrator|Messgerät','werkzeug-maschinen'),(r'Baby.*(?:Formkissen|Kissen)|Babykissen','baby-decken-nester-tuecher'),(r'Geschenk','geschenkverpackung')]
OB={'Health & Beauty':'gesichtspflege-geraete','Home & Garden':'wohnen-dekoration','Electronics':'smart-home-gadgets','Apparel & Accessories':'schmuck','Sporting Goods':'camping-outdoor','Toys & Games':'spielzeug','Animals & Pet Supplies':'sub-haustier','Hardware':'werkzeug-maschinen','Vehicles & Parts':'auto-kfz-zubehoer','Baby & Toddler':'baby-ausstattung','Arts & Entertainment':'basteln-diy','Cameras & Optics':'smart-home-gadgets','Luggage & Bags':'sub-taschen','Office Supplies':'buro-home-office','Business & Industrial':'werkzeug-maschinen','Food, Beverages & Tobacco':'kaffee-tee-trinken','Furniture':'wohnen-dekoration','Gift Cards':'geschenkverpackung'}
A=[];F=[]
for x in O:
    if not x['path'].startswith('/products/'):continue
    p=x.get('p') or {};t=p.get('title') or x['path'][10:].replace('-',' ');c=(p.get('category') or {}).get('fullName') or ''
    h=next((z for r,z in RE if re.search(r,t,re.I if len(r)>3 else 0)),None);q='wort'
    if c.endswith('Watches'):h='uhren-damen' if re.search('Damen|Frauen|Women|Mädchen|Strass|Blume|Herz',t) else 'herren-uhren' if re.search('Herren|Männer|Outdoor|Survival|Sport|Kompass|Militär|Chrono|Tactical',t) else 'quarzuhren'
    elif c.endswith('False Nails'):h='kunstnaegel-press-on'
    if not h:
        z,cc,n,a=ziel(p);q='kat'
        if z and a>=.45:h=z
        else:h=OB.get(c.split(' > ')[0]);q='ober'
    if not h:h='trends-gadgets';q='rest'
    A.append({'id':x['id'],'path':x['path'],'ziel':'/collections/'+h});F.append((h,q,t,c.split(' > ')[-1]))
print(collections.Counter(q for _,q,_,_ in F));fehlt={h for h,_,_,_ in F if h not in menu and h not in GR};print('unbekannt',fehlt,'nicht im Menü',{h for h,_,_,_ in F}-menu)
json.dump(A,open('umleitneu.json','w'),ensure_ascii=False)
G=collections.defaultdict(list)
for h,q,t,c in F:
    if h not in('kunstnaegel-press-on','herren-uhren','uhren-damen','quarzuhren'):G[h].append(('' if q=='wort' else '*' if q=='kat' else '!')+t[:46])
for h in sorted(G):print(h,'|',' ; '.join(G[h]))
U=[(r'Seilbremse','wander-kletter-survival'),(r'Basketball-Sneaker','herren-sportschuhe'),(r'Sportschuhe für Training und Fussball','ballsportschuhe'),(r'Luftdruckpumpe|Reifenpumpe','reifen-luftpumpen'),(r'Halloween-Kostüm für Hunde','tier-kleider-shirts'),(r'Low-Cut Herrenschuh|Bretter Retro','herren-freizeitschuhe'),(r'Herren-Winterstiefel|Herren-Wanderstiefel','herren-stiefel'),(r'^Jacke mit Kragen','herren-jacken'),(r'^Baby-Strampler','kinder-baby-strampler-bodys'),(r'^Baby-Set','kinder-sets-outfits'),(r'Schlüsseletui','schluessel-taschenanhaenger'),(r'Lederarmband für Apple','armbaender-apple-watch'),(r'Sicherheitsgurt verst','tier-auto'),(r'Gürtelschnalle','herren-guertel'),
(r'french|manicure|armor|eyeline|almond|strass|handchenkunst|aufkleben|schutzgeflecht','kunstnaegel-press-on'),(r'Aufkleber für Reifen|Türaufkleber|Offroad-Schein','auto-aussen-dekor-licht'),(r'Weihnacht|Advent','saison-weihnachtsdeko'),(r'Wandkalender','kalender-planer'),(r'Hängedeko','wandbilder-wanddeko'),(r'^Aufblasbare','party-deko-ch'),(r'Beckenboden|Tummy|Stichheil|Wundversch|Moxa|Erste-Hilfe-Set|Beinmassage','gesundheit-alltagshilfen'),(r'Aschenbecher','wohnen-dekoration'),(r'Ultraschall-Reinigungsgerät','brillen-brillenzubehoer'),(r'Zahnaufhell','mundpflege'),(r'^Beard','sub-bart-rasur'),(r'CD-Player','radios-audioplayer-diktiergeraete'),(r'Type-C-Kabel','ladekabel-datenkabel'),(r'^Baukästen|^Baukasten','klemmbausteine-bausaetze'),(r'Steckdosenleiste','ladegeraete-netzteile'),(r'Lichtschalter','elektro-installation'),(r'für den Kühlschrank','kuechen-organizer'),(r'Herren-Umhängetasche|Umhängetasche für Herren|umhangetasche fur herren','herren-umhaengetaschen-crossbody'),(r'^Reisetasche','herren-reisetaschen'),(r'Laptop-Rucksack','laptop-business-rucksaecke'),(r'Kleidersäcke','kleiderbuegel-schuhregale'),(r'Notfalltaschen-Set fürs Auto','auto-kfz-zubehoer'),(r'Stiftetasche','buro-home-office'),(r'Luftkühler','luftreiniger-klimageraete'),(r'Tee-Porzellan','teekannen-kaffeeservice'),(r'3D-Becher','tassen-kaffeebecher'),(r'Badeshort','shorts-bermudas')]
TT={a['path']:f[2] for a,f in zip(A,F)}
for a in A:
    h=next((z for r,z in U if re.search(r,TT[a['path']],re.I)),None)
    if h and a['ziel'] not in('/collections/herren-uhren','/collections/uhren-damen','/collections/quarzuhren') :
        if a['ziel']=='/collections/kunstnaegel-press-on':continue
        a['ziel']='/collections/'+h
A=[a for a in A if a['path']!='/products/collections/all']
json.dump(A,open('umleitneu.json','w'),ensure_ascii=False);print('NEU',len(A),collections.Counter(a['ziel'].split('/')[-1] for a in A).most_common(200))
