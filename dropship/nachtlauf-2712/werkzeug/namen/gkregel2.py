# Zweite Runde: Taschen, Huellen, Kissen, Uhren ... Name gegen beide Kategoriefelder. python3 hl/gkregel2.py aus.json
import json,re,sys
from collections import defaultdict
A='Apparel & Accessories > ';HB=A+'Handbags, Wallets & Cases > ';SG='Sporting Goods > ';L='Luggage & Bags > ';HK='Home & Garden > Kitchen & Dining > '
# Name, Ausschluss, erlaubt im Google-Feld (letzter Teil), id, Pfad
R=[
 ('velo',r'(?:Fahrrad|Velo|Rad(?:taschen|sport)|Oberrohr|Lenkertasche|Satteltasche|Gepäckträgertasche|Lenker-Front|Hecktasche).*?(?:[Tt]asche|Transport)|(?:Oberrohr|Lenker|Sattel|Rahmen|Hecktr)tasche',r'Motorrad|Töff|Velolampe|Gürteltasche|Transporttasche für|Werkzeug|[Rr]ucksack|Camping|Brusttasche|Bauchtasche|Hüfttasche|Handschuh|Trikot|Hose|Weste|[Aa]usgang|Triathlon|[Hh]andtasche',r'Bicycle',"sg-4-4-1-1",SG+'Outdoor Recreation > Cycling > Bicycle Accessories > Bicycle Bags & Panniers'),
 ('motorrad',r'(?:Motorrad|Töff)\S*(?:.*?)(?:[Tt]asche|[Kk]offer)',r'[Rr]ucksack|Hose|Jacke|Weste|Handschuh|Bauchtasche|Gürtel|helm|Brusttasche|Werkzeug',r'Motorcycle Bags','vp-1-7-6','Vehicles & Parts > Vehicle Parts & Accessories > Vehicle Storage & Cargo > Motorcycle Bags & Panniers'),
 ('angeln',r'(?:Angel\S*|Anglert|[Ff]ür Angel\S*) ?.*?(?:[Tt]asche|Brusttasche)|(?:tasche|Tasche) (?:zum|für) Angel|Angeltasche|Anglertasche',r'(?i)weste|hose|jacke|kühltasche|köder, als',r'Tackle|Fishing','sg-4-6-17',SG+'Outdoor Recreation > Fishing > Tackle Bags & Boxes'),
 ('yogatasche',r'Yogatasche|Yogamatten-Tasche|Yoga-Tasche|Tragetasche für Yoga|Yogamattentasche',r'',r'Yoga Mat Bags','sg-2-26-5',SG+'Exercise & Fitness > Yoga & Pilates > Yoga Mat Bags & Straps'),
 ('tennis',r'(?:Tennis|Badminton|Schläger|Pickleball)\S*(?:tasche|[- ]Tasche)|(?:[Tt]ennis- und Badmintontasche)|Sporttasche für Schläger',r'Tischtennis',r'Racquet Bags|Racket','sg-1-20-6-2',SG+'Athletics > Tennis > Tennis Racquet Accessories > Tennis Racquet Bags'),
 ('kuehl',r'Kühl(?:trage)?tasche|Isolierte Kühl|[Kk]ühlrucksack|Isolierter Rucksack',r'Lenker|Wein|Beauty|Angel',r'Insulated|Coolers|Lunch','hg-11-3-6',HK+'Food & Beverage Carriers > Insulated Bags'),
 ('lunch',r'[Ll]unchtasche|Lunch-Tasche',r'rucksack-Set',r'Lunch|Insulated|Coolers','LUNCH',HK+'Food & Beverage Carriers > Lunch Boxes & Totes'),
 ('kamera',r'Kameratasche|Objektivtasche|Kamerarucksack|Fotorucksack',r'',r'Camera Bags','co-1-4-2','Cameras & Optics > Camera & Optic Accessories > Camera Parts & Accessories > Camera Bags & Cases'),
 ('hilfe',r'Erste[- ]Hilfe',r'Poster|Aufkleber|Hüfttasche|Gürteltasche',r'First Aid','hb-1-8-4','Health & Beauty > Health Care > First Aid > First Aid Kits'),
 ('kofferhuelle',r'Kofferhülle|Kofferschutz|Kofferüberzug',r'',r'Luggage Covers','lb-9-2',L+'Luggage Accessories > Luggage Covers'),
 ('pass',r'(?:Reisepass|Pass)(?:-?[Hh]ülle|-?[Ee]tui|halter|-Beutel|tasche)|Reise-?[Dd]okumententasche|Reise-Dokumenten|Reisepass- und|Reise- und Passtasche|Nackenbeutel für Ausweis',r'Hund|Katze|Gürteltasche|Geldbörse|Kartenetui|Kartenfäch',r'Travel Pouches|Passport','lb-9-8',L+'Luggage Accessories > Travel Pouches'),
 ('muenz',r'[Mm]ünz(?:börse|beutel|portemonnaie)|[Gg]eldbeutel|[Bb]rieftasche|(?:[Kk]arten(?:etui|halter|fach))\b',r'Visiten|Zigarett|Magnet-Karten|Schultertasche|rucksack|Rucksack|Umhängetasche|Anhänger-Armband|Armband mit|Multifunktionaler Karten|Polizei|Metall-Karten|Lenkrad|Auto|Spiel|Foto|Stifte|Handy|Hand[sy]|SD|Trading|Sammel|Yugi|Tarot|Tisch|Weihnacht|Platz|Gewürz|Halterung|Kostüm|Mittelalter|Holz',r'Wallets|Card Cases|Money Clips|Coin','aa-5-5-7',HB+'Wallets & Money Clips'),
 ('stillkissen',r'Stillkissen|Schwangerschaftskissen|Seitenschläferkissen',r'Bezug für|[Kk]issenbezug',r'Nursing Pillows|Pillows|Maternity','bt-10-14','Baby & Toddler > Nursing & Feeding > Nursing Pillows'),
 ('tiertasche',r'Haustiertasche|Haustier-Rucksack|Hundetasche|Tragetasche für (?:Haustiere|Hunde|Katzen)|Tiertragetasche|Umhängetasche für Katzen|Hunde- und Katzenrucksack|Katzenrucksack|Haustier-Mesh-Tasche|Tote für Haustiere',r'Spielzeug',r'Pet Carriers','ap-2-16','Animals & Pet Supplies > Pet Supplies > Pet Carriers & Crates'),
 ('pluesch',r'^(?:\S+ ){0,2}(?:Plüschtier|Kuscheltier|Plüschfigur|Plüschhund|Plüsch-Hase|Katzen-Plüschtier)\b',r'(?i)für (?:hund|katz)|quietsch|haustier|welpen|futter|anhänger|rucksack|hausschuh|kissen|hund-|kauspiel|magnet|tasche|decke',r'Stuffed','tg-5-8-11','Toys & Games > Toys > Dolls, Playsets & Toy Figures > Stuffed Animals'),
 ('handyarm',r'(?:Arm(?:tasche|band)|Sportarm\S*)\b.*Handy|Handy-?[Aa]rm(?:tasche|band)',r'Smartwatch|Uhr',r'Mobile Phone','el-4-8-4-2','Electronics > Communications > Telephony > Mobile Phone Accessories > Mobile Phone Cases'),
 ('instr',r'Gitarrentasche|Ukulele-Rucksack|Tasche für Musikinstr|Umhängetasche für Musikinstr|Geigenkoffer|Ukuleletasche',r'',r'Musical|String|Instrument','ae-2-7','Arts & Entertainment > Hobbies & Creative Arts > Musical Instrument & Orchestra Accessories'),
 ('werkzeug',r'Werkzeugtasche|Werkzeugrolle|Werkzeug-Gürteltasche',r'Friseur|Coiffeur|Töpfer|Barber|Motorrad|Fahrrad|Gürtel',r'Tool','ha-6-24-3','Hardware > Hardware Accessories > Tool Storage & Organization > Tool Bags'),
 ('rolle',r'[Ss]chaumstoffrolle|[Ff]aszienrolle|[Mm]assage-?[Rr]olle[r]? mit Noppen',r'Maler|Farb|Gesicht|Bauchtrainer|Hände|Faszienstab',r'Foam Rollers|Yoga','sg-2-12',SG+'Exercise & Fitness > Foam Rollers'),
 ('schluessel',r'[Ss]chlüssel(?:etui|tasche|hülle)\b',r'Motorr|Auto|Bluetooth|passend|für (?:BMW|VW|Audi|Tesla|Toyota|Honda)|Ortung|Tracker|Selbst|Spray|Haken|Display|Messer',r'Keychain|Key|Vehicle|Jewelry|Cases','aa-4-1',A+'Handbag & Wallet Accessories > Keychains'),
 ('kultur',r'[Kk]ulturbeutel|[Tt]oilettentasche|[Kk]osmetiktasche|[Nn]ecessaire\b|[Ss]chminktasche|[Kk]osmetikkoffer',r'Nagel|Manik|Set aus|Portemonnaie und|Make-up-Set',r'Train|Cosmetic & Toiletry|Packing|Cosmetic Bags|Makeup|Travel','lb-3',L+'Cosmetic & Toiletry Bags'),
 ('reise',r'[Rr]eisetasche|[Ww]eekender|(?<!an)[Ss]porttasche|[Tt]urnbeutel|[Dd]uffel',r'Hund|Katz|Schläger|Golf|Rucksack|Turnbeutel|Uhren-|Kompressions|Kleidersack|Set\b',r'Duffel|Gym|Garment|Suitcase|Pet|Tote','lb-6',L+'Duffel Bags'),
 ('schlafsack',r'(?<!Baby-)(?<!Baby)[Ss]chlafsack\b',r'Baby|Kinder|Neugeb|Hund|Katze|Inlett|Puck',r'Sleeping|Blankets|Baby','sg-4-2-14',SG+'Outdoor Recreation > Camping & Hiking > Sleeping Bags'),
 ('wickeltasche',r'[Ww]ickeltasche|[Ww]ickelrucksack',r'Organizer',r'Diaper','lb-4',L+'Diaper Bags'),
 ('beintasche',r'[Bb]eintasche',r'Motorrad|Reiten|[Hh]ose',r'Fanny|Motorcycle','lb-7',L+'Fanny Packs'),
 ('wanduhr',r'[Ww]anduhr',r'Uhrwerk|Batterie|Zeiger',r'Clock','hg-3-17-4','Home & Garden > Decor > Clocks > Wall Clocks'),
 ('tischuhr',r'[Tt]ischuhr',r'Uhrwerk|Lautsprecher|Lade|Schlüssel|Armband',r'Clock','UHR','Home & Garden > Decor > Clocks > Desk & Shelf Clocks'),
 ('tischdecke',r'[Tt]ischdecke|[Tt]ischtuch',r'Klammer|Gewicht|Beschwer|Folie',r'Table Linens|Tablecloths','TUCH','Home & Garden > Linens & Bedding > Table Linens > Tablecloths'),
 ('tierflasche',r'Trinkflasche für (?:Hunde|Katzen|Haustiere)|Hunde-Trinkflasche|Wasserflasche für Hunde',r'',r'Pet|Dog|Cat','ap-2-14','Animals & Pet Supplies > Pet Supplies > Pet Bowls, Feeders & Waterers'),
 ('smartwatch',r'^(?:\S+ )?[Ss]martwatch\b',r'(?i)armband|ladekabel|ladeger|schutz|folie|hülle|halter|band für|ständer|charger|lade-?station|gehäuse|haarring|armbänder',r'Watches|Smart|Activity','aa-6-12',A+'Jewelry > Watches'),
]
K=[json.loads(l) for l in open('hl/gkat.jsonl',encoding='utf8')]
from collections import Counter
G2=defaultdict(Counter)
for d in K:
    if d['g'] and d['k'] and d['g'].split(' > ')[-1]==d['k'].split(' > ')[-1]:G2[d['g']][d['i']]+=1
fest={p['h'] for p in json.load(open('gk_all.json'))}
O=[];B=defaultdict(list);Z=Counter()
for d in K:
    t=d['t'] or ''
    if d['h'] in fest or re.search(r'(?i)\bset\b.*\bund\b.*(?:uhr|schmuck)',t):continue
    if re.search('Kostüm|Baby & Kinder',d['ty'] or '') and not re.search('Stillk|Wickel|Schwanger|Plüsch|Kuschel',t):continue
    for n,r,no,ok,i,g in R:
        if re.search(r,t) and not (no and re.search(no,t)):
            gl=(d['g'] or '').split(' > ')[-1];kl=(d['k'] or '').split(' > ')[-1]
            gg=bool(re.search(ok,(d['g'] or '').replace('Handbags, Wallets & Cases',''))) ;kk=bool(re.search(ok,(d['k'] or '').replace('Handbags, Wallets & Cases','')))
            if not gg or not kk:
                j=i if '-' in i else (G2[g].most_common(1) or [(None,0)])[0][0]
                if not j:print('keine id',n,g);break
                O.append({'h':d['h'],'id':j,'g':g if not gg else d['g']});Z[n]+=1;B[n].append((t,kl,gl))
            break
json.dump(O,open(sys.argv[1],'w'),ensure_ascii=False);print(len(O))
for n,l in B.items():print('##',n,len(l),' ; '.join(f'{t[:40]}<{k[:9]}|{g[:9]}>' for t,k,g in l[:60]))
