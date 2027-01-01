import json,re
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/';K=[json.loads(l) for l in open(B+'ar_keys.jsonl',encoding='utf8')];H={}
def z(i,namen=None,werte=None,nur=None,ohne=None,hinweis=None):
    e={}
    if nur:e['nur']=nur
    if ohne:e['ohne']=ohne
    if namen:e['namen']=namen
    e['werte']=werte or {}
    if hinweis:e['hinweis']=hinweis
    H[K[i]['h']]=e
F={'White':'Weiss','Black':'Schwarz','Gray':'Grau','Grey':'Grau','Blue':'Blau','Green':'Grün','Red':'Rot','Yellow':'Gelb','Pink':'Rosa','Purple':'Violett','Orange':'Orange','Brown':'Braun','Khaki':'Khaki','Beige':'Beige','Navy Blue':'Marineblau','Navy':'Marineblau','Light Blue':'Hellblau','Gold':'Gold','Silver':'Silber','Dark Blue':'Dunkelblau','Dark Green':'Dunkelgrün','Dark green':'Dunkelgrün','Dark Purple':'Dunkelviolett','Coffee':'Kaffeebraun','Wine red':'Weinrot'}
z(0,{'Color':'Farbe','style':'Wägebereich'},{**F,'5KG1g':'bis 5 kg','5kg 1g':'bis 5 kg','10KG1g':'bis 10 kg','10kg 1g':'bis 10 kg','15kg 1g':'bis 15 kg'})
RG={f'No {a}':b for a,b in ((6,'52 (US 6)'),(7,'54 (US 7)'),(8,'57 (US 8)'),(9,'60 (US 9)'))};RG.update({k.replace('No ','No.'):v for k,v in RG.items()})
z(4,{'Color':'Farbe','Size':'Ringgrösse'},{**RG,'Gold White Diamond':'Gold mit klaren Steinen','Gold Lvzuan':'Gold mit grünen Steinen'})
z(41,{'Color':'Farbe','Size':'Ringgrösse'},{**RG,'2carats gold':'Goldfarben','2carats rose gold':'Roségoldfarben','2carats platinum':'Silberfarben'})
z(5,{'Color':'Ausführung'},{'15mm Ring':'Ring, 15 mm','15mm Stud Earrings':'Ohrstecker, 15 mm','20mm Stud Earrings':'Ohrstecker, 20 mm','23mm Ring':'Ring, 23 mm','37mm Side Clip':'Haarspange, 37 mm','47mm Hair Clip With Box':'Haarspange mit Box, 47 mm','47mm Side Clip':'Haarspange, 47 mm','59mm Side Clip':'Haarspange, 59 mm','59mm Side Clip With Box':'Haarspange mit Box, 59 mm','Brooch':'Brosche'})
z(6,{'Color':'Ausführung'},{'Grey':'Grau','Blue':'Blau','Green':'Grün','Orange':'Orange','Gray smart':'Grau, mit Zähler','Green smart':'Grün, mit Zähler','Blue smart':'Blau, mit Zähler','Silver gray 3D massage':'Silbergrau, mit Massagenoppen','Sakura powder 3D massage':'Rosa, mit Massagenoppen','Azure 3D massage':'Hellblau, mit Massagenoppen','Blue upgrade with drawstring':'Blau, mit Zugbändern','Green upgrade with drawstring':'Grün, mit Zugbändern','Orange upgrade with drawstring':'Orange, mit Zugbändern'},nur='^(Grey|Blue|Green|Orange|Gray smart|Green smart|Blue smart|Silver gray 3D massage|Sakura powder 3D massage|Azure 3D massage|(Blue|Green|Orange) upgrade with drawstring)$')
z(7,{'Color':'Länge'},{'105CM Pair Folding':'105 cm, 1 Paar','110CM Pair Folding':'110 cm, 1 Paar','130CM Pair Folding':'130 cm, 1 Paar'},nur='Pair Folding')
z(9,{'Specifications':'Ausführung'},{'LT412 Blue':'Blau, 1 Stück','LT412 Orange':'Orange, 1 Stück','LT412 Orange  10PCS':'Orange, 10 Stück'})
z(10,{'style':'Grösse'},{f'2423Kindergarten {s}':s for s in ('XS','S','M','L')})
z(11,{'Specification Model':'Ausführung'},{'Standard Sinusoidal FM':'Sinus, Standard','Square Wave Not Adjustable':'Rechteck, fest eingestellt','ZK 001':'Modell ZK-001'})
z(12,{'Specifications':'Ausführung'},{'11set Ruler':'11er-Set Lineale','90 ° Three set':'3er-Set Dreiecke, 90 Grad','90 ° Set Square 6 Inches':'Dreieck 15 cm (6 Zoll)','90 ° Set Square 8 Inches':'Dreieck 20 cm (8 Zoll)','90 ° Set Square 10 Inches':'Dreieck 25 cm (10 Zoll)','4 Stck':'4er-Set','5 Stck':'5er-Set','Set A':'Set A','6inch square cutting ruler':'Quadratlineal 15 cm (6 Zoll)'})
z(13,{'format':'Speicher'},{'EU':'ohne Speicherkarte','EU 16G':'mit 16-GB-Karte','EU 32G':'mit 32-GB-Karte','EU 64G':'mit 64-GB-Karte'},nur='^EU')
z(15,{'Light Color':'Motiv','Power':'Ausführung'},{'Moon Cloud 43.5X30cm':'Mond mit Wolke, 44 × 30 cm','Mountain 43X20cm':'Berge, 43 × 20 cm','Gear 34X28cm':'Zahnrad, 34 × 28 cm','BLUE MOON 35.5X31CM':'Blauer Mond, 36 × 31 cm','Be Kind 35.8X17.8cm':'Schriftzug «Be Kind», 36 × 18 cm','Dog 35X25':'Hund, 35 × 25 cm','GAME ON':'Schriftzug «Game On»','5v Dimmable':'dimmbar, USB','5V USB':'USB'},nur='^(Moon Cloud|Mountain|Gear|BLUE MOON|Be Kind|Dog|GAME ON)')
z(17,{'Color':'Farbe','Size':'Grösse'},{'121 Lotus Root Pink':'Altrosa','123 Leather Red':'Rotbraun','125 Gray Blue':'Graublau','24 Yellow Brown':'Gelbbraun','26 Pearl White':'Perlweiss','3 Navy Blue':'Marineblau','41 Silver Gray':'Silbergrau','7 Beige':'Beige','72 Olive Green':'Olivgrün','76 Yellow':'Gelb','84 Gray Coffee Color':'Graubraun','45x45cm':'45 × 45 cm'},ohne='^125grey')
z(19,{'Color':'Farbe','Pillowcase size':'Grösse','style':'Ausführung'},{**{f'C {k} {a}':f'{b}, Muster {k}' for k in (1,2) for a,b in (('Matcha','Matcha-Grün'),('brick red','Ziegelrot'),('gray','Grau'),('khaki','Khaki'),('off white','Naturweiss'))},'30x50cm':'30 × 50 cm','45x45cm':'45 × 45 cm','A pillowcase':'nur Bezug','Pillowcases and pillow c':'mit Füllung'})
z(20,{'Color':'Muster','Style':'Ausführung'},{'MZ 1963A':'Muster A','MZ 1963B':'Muster B','MZ 1963C':'Muster C','Single Pillowcase':'nur Bezug','Pillow':'mit Füllung'})
z(25,{'Color':'Farbe','Power Specifications':'Grösse'},{'Blue':'Blau','Green':'Grün','US 51x92cm':'51 × 92 cm','US 51x76cm':'51 × 76 cm'})
z(26,{'Color':'Farbe','Style':'Ausführung'},{'Deep wood grain':'Dunkles Holz','Light wood grain':'Helles Holz','EU':'ohne WLAN','EU WiFi':'mit WLAN'},nur='-EU')
z(28,{'Specifications':'Ausführung'},{'1.8L':'1,8 l, Form 1','2.2L':'2,2 l, Form 1','Style2 1.5L':'1,5 l, Form 2, mit Korb','Style2 2L':'2 l, Form 2, mit Korb','Style2 1.5L Without Basket':'1,5 l, Form 2, ohne Korb','Style2 2L Without Basket':'2 l, Form 2, ohne Korb'})
BE={'45x45cm Single Pillowcase':'nur Bezug','45x45cm Pillowcase Pillow Core':'mit Füllung'}
z(32,{'Color':'Muster','Size':'Ausführung'},{'Brick Red Flowers':'Ziegelrot, fein gestreift','Rahman A':'Orientalisches Muster',**BE})
z(33,{'Color':'Muster','Specifications':'Ausführung'},{'Chain Camel':'Kettenmuster, Beige','Nai Fu Bai':'Noppen, Naturweiss','Mountain And River Gray':'Zebramuster, Schwarz und Weiss','Khaki Poplin Velvet':'Fellimitat, Khaki','Khaki Fleece':'Fellimitat, Beige, länglich','Arched Story':'Bogenmuster, Braun','Frost':'Kleines Muster, Beige','Chain White':'Kettenmuster, Weiss','Stay cozy':'Schriftzug «Stay cozy»','Pillowcase Only':'nur Bezug','Non woven fabric pillow inner':'mit Füllung, Vliesbezug','Brushed Fabric Pillow Core':'mit Füllung, Stoffbezug'})
z(34,{'style':'Farbe','Size':'Grösse und Ausführung'},{'A':'Graublau mit Ornament','B':'Dunkelbraun mit Ornament','C':'Orange mit Zierstreifen','D':'Creme','E':'Dunkelbraun mit Zierstreifen','F':'Royalblau mit Ornament','G':'Royalblau mit Zierstreifen','H':'Graublau mit Zierstreifen','I':'Orange mit Ornament','30X50cm jacket only':'30 × 50 cm, nur Bezug','30X50cm jacket inner core only':'30 × 50 cm, mit Füllung','50x50cm jacket only':'50 × 50 cm, nur Bezug','50x50cm jacket inner core':'50 × 50 cm, mit Füllung'},ohne='^Oubei')
z(38,{'Specifications':'Motiv','Power':'Ausführung'},{'Z9 33x31cm':'Blau, 33 × 31 cm','Z0 33x31cm':'Gelb, 33 × 31 cm','Z10 33x31cm':'Pink, 33 × 31 cm','Z11 23x22cm':'Blau und Weiss, 23 × 22 cm','Z12 20x20cm':'Weiss mit Gesicht, 20 × 20 cm','Z13 22x23cm':'Gelb mit bunten Punkten, 22 × 23 cm','Z14 22x23cm':'Türkis und Gelb, 22 × 23 cm','Adjustable Brightness':'Helligkeit einstellbar','Unadjustable Brightness':'feste Helligkeit'},ohne='^Z12')
z(39,{'Color':'Lichtfarbe'},{'Warm light':'Warmweiss','White light':'Kaltweiss','Color light':'Bunt','Blue light':'Blau'},nur='-EU')
z(40,{'Color':'Farbe'},{'Black monochrome warm light':'Schwarz','White monochrome warm light':'Weiss','Silver monochrome warm light':'Silber'},nur='monochrome.*-EU')
z(42,{'Style':'App'},{'Cloud Ant EU':'App CloudAnt','Graffiti EU':'App Tuya'},nur='EU')
z(43,{'style':'Ausführung'},{'Pull type with chassis':'Kupferfarben, mit Bodenplatte','Regular draw':'Kupferfarben','Gun ash':'Dunkelgrau'})
z(44,{'Color':'Farbe','style':'Ausführung'},{'White':'Weiss','Dark green':'Dunkelgrün','Peacock blue':'Petrolblau','Key version':'mit Tasten','App version':'mit App','Video version':'mit App und Kamera'},nur='-EU$',ohne='set')
z(46,{'Model':'Speicher'},{'EU':'ohne Speicherkarte','EU 16G':'mit 16-GB-Karte','EU 32G':'mit 32-GB-Karte'},nur='^EU( 16G| 32G)?$')
z(48,{'Color':'Farbe'},{'White':'Weiss','Purple':'Violett','Gold':'Gold','Blue':'Blau','Silver':'Silber','Red':'Rot','Black':'Schwarz','New Black':'Schwarz, neue Form','New Golden':'Gold, neue Form','New Red':'Rot, neue Form','New Silver':'Silber, neue Form','New Blue':'Blau, neue Form'},ohne=' 1$')
z(49,{'Color':'Farbe'},{'A Set':'Gelb und Weiss','B Set':'Blau und Weiss','CR05 45x45':'Gelb und Weiss, 45 × 45 cm','CR06 30X50':'Gelb und Weiss, 30 × 50 cm','CR01 45x45':'Blau und Weiss, 45 × 45 cm','CR04 30X50':'Blau und Weiss, 30 × 50 cm'},nur='^[AB] Set$')
z(50,{'style':'Farbe'},{'Gold EU':'Gold','Rose goldEU':'Roségold','EU':'Weiss'},nur='EU$')
z(51,{'style':'Auflösung'},{'H723 720P':'720p','H723 1080P':'1080p'},nur='-EU-')
z(52,{'Color':'Farbe','Size':'Ausführung'},{'Autumn Gardenia Heart Pleat':'Senfgelb','Xidian Xinlan':'Weinrot','Pillow 40cm × 35cm':'Herzkissen, 40 × 35 cm','Chair Cushion 68cm × 54cm':'Stuhlkissen, 68 × 54 cm'})
z(55,{'Color':'Muster und Grösse','Size':'Ausführung'},{'Bend 30 X50cm':'Wellen, 30 × 50 cm','Egger 45 X45cm':'Rauten, 45 × 45 cm','Iris 45 X45cm':'Knoten, 45 × 45 cm','Without Pillow Core':'nur Bezug','Including Pillow Core':'mit Füllung'})
z(56,{'Style':'Für Akkus'},{'M12 18C':'M12 und M18','M18':'M18'},nur='-EU$')
z(57,{'style':'Menge'},{'A':'1 Stück','2PC A':'2 Stück'})
z(59,{'Color':'Farbe','Underwear size':'Grösse'},{'Black':'Schwarz','Laguna':'Lagunenblau','Light lvory':'Elfenbein','Pink lychee':'Lychee-Rosa','Rhino Grey':'Grau','Size4':'S (US 4)','Size6':'M (US 6)','Size8':'L (US 8)','Size10':'XL (US 10)'})
z(60,{'Color':'Farbe','format':'Dicke'},{**F,'Grass green grey':'Grün und Grau','1830610 8mm':'8 mm','183x61x6mm':'6 mm'})
z(61,{'Color':'Motiv'},{'Black White Ghost':'Gespenster, Schwarz und Weiss','Demon Angel':'Teufel und Engel','Fairy Unicorn':'Einhorn','Blue Phantom':'Blaues Gespenst','Frozen white snow bear dog':'Weisser Bär und Hund','Pig Chicken':'Schwein und Huhn','Dinosaur Shark':'Dinosaurier und Hai','Chicken Kitty':'Huhn und Katze','Big Face Cat':'Katze, grosses Gesicht','Ice Cream':'Glace','Happy Planet':'Planet','Fox Shrine':'Fuchs','Gung Frog':'Frosch','Game cat':'Katze, schwarz','MOE Nebula':'Sternennebel','Twin Bear':'Zwei Bären','Shiba Inu':'Shiba Inu','Fat Chirp':'Runder Vogel','Glow in the dark Ghos':'Gespenst, leuchtet im Dunkeln','Wideeyed Meow Meow':'Katze, grosse Augen','Lotus root duck':'Ente'},ohne='^Game cat')
z(62,{'Size':'Verpackung','style':'Anzahl Vögel'},{'Foam bag':'Schaumbeutel','Cowhide bag':'Papiertasche','Opp bag':'Folienbeutel','Seven':'7 Vögel','Four':'4 Vögel','Four metal':'4 Vögel aus Metall','Seven metal':'7 Vögel aus Metall','Six birds':'6 Vögel','Mix Packing Set':'gemischtes Set'})
z(63,{'quantity':'Ausführung'},{'Single black core':'Stift mit schwarzer Mine','Single blue core':'Stift mit blauer Mine','Single 5 black cores':'Stift mit 5 schwarzen Minen','Single 5 Blue cores':'Stift mit 5 blauen Minen','2 black refills in metal gift':'Metallbox, 2 schwarze Minen','Two blue refills in metal gift':'Metallbox, 2 blaue Minen','High grade gift box 2 black re':'Geschenkbox, 2 schwarze Minen','High grade gift box 2 blue cor':'Geschenkbox, 2 blaue Minen'})
z(65,{'Color':'Farbe','Size':'Ausführung'},{'Mocha 45x45cm':'Mokka','Tan Fenghua 45x45cm':'Hellbraun','Vertical Beam Coffee 45x45cm':'Kaffeebraun','Yangmei Tree Milk Tea 45x45cm':'Milchtee-Beige','Single Pillowcase':'nur Bezug','Pillow case and pillow core':'mit Füllung'})
z(66,{'Color':'Muster','Size':'Grösse'},{'Striped Pattern':'Streifen','Tattoo Fun Tattoo':'Grafikmuster','Wave Stripes':'Wellenstreifen',**{f'{a}x{b}cm':f'{a} × {b} cm' for a,b in ((180,x) for x in (130,150,180,200,230,260,280,300,340,360,380,420,480))}})
z(67,{'Style':'Farbe'},{'LT75 Qingyue':'Hellblau und Petrol','LT75 Sea Salt':'Weiss, Blau und Violett','1LT75 Youling':'Weiss, Mint und Grau','LT75 Shadow':'Schwarz'},ohne='^2LT75')
z(68,{'Color':'Muster'},{'Gebus':'Retro-Blüten','1 Lofi':'Blöcke auf Dunkelblau','2 Lofi':'Blöcke auf Creme','Langley':'Streifen, Rosa und Braun','1 Hannes':'Kieselsteine auf Creme','2 Hannes':'Kieselsteine auf Dunkelblau','Morocco':'Zickzack, Blau, länglich'})
C={'Black':'Schwarz','Matt Black':'Schwarz, matt','Red gold':'Rot und Gold','Silver':'Silber'};C.update({f'{a} {x}':f'{b}, Form {x}' for x in 'AB' for a,b in (('Black Gold','Schwarz und Gold'),('Black silver','Schwarz und Silber'),('Blue gold','Blau und Gold'),('Gold','Gold'),('Pink gold','Rosa und Gold'),('Powder silver','Rosa und Silber'),('Rose gold','Roségold'),('White gold','Weiss und Gold'))})
z(70,{'Color':'Farbe'},C)
z(71,{'style':'Wägebereich'},{'5kg x 0.1g':'bis 5 kg, auf 0,1 g genau','3kg x 0.1g':'bis 3 kg, auf 0,1 g genau','10kg x 1g':'bis 10 kg, auf 1 g genau'})
z(73,{'Style':'Farben'},{'Set A':'Set A','Set B':'Set B'})
z(74,{'Color':'Motiv'},{f'A{k} 20oz':f'Motiv {k}' for k in range(1,18)})
CO={'red':'Rot','yellow':'Gelb','blue':'Blau','orange yellow':'Orange und Gelb','blue white':'Blau und Weiss','sea blue':'Meerblau','pink edge':'Rand Rosa','green':'Grün','orange':'Orange','apricot blue':'Apricot und Blau','red yellow':'Rot und Gelb','white':'Weiss','blue edge':'Rand Blau','red edge':'Rand Rot','khaki edge':'Rand Khaki','military green':'Olivgrün','egg yolk':'Dottergelb','brick red':'Ziegelrot','pink':'Rosa','blue yellow':'Blau und Gelb','black':'Schwarz','white Blue yellow':'Weiss, Blau und Gelb'}
w={}
for x in K[75]['v']:
    v=(x[1] or '').rsplit('-',1)[0];m=re.match(r'^F53XSD2209(\d{3,5}?)\s*([a-zA-Z].*)$',v)
    if m and m.group(2) in CO: w[v]=f"Nr. {int(m.group(1))}, {CO[m.group(2)]}"
    else: print('Tuch ohne Name',v)
z(75,{'Color':'Muster'},w)
z(76,{'style':'Ausführung'},{'White Buzzer Model':'Weiss, mit Signalton','Pink BUZZER':'Rosa, mit Signalton','White English':'Weiss, mit englischer Ansage','Pink English':'Rosa, mit englischer Ansage'})
z(78,{'Color':'Farbe','Model':'Für Handy'},{**F,'Iphone 6p':'iPhone 6 Plus','Iphone 6 6s 7':'iPhone 6, 6s und 7'})
W={}
for mm in (8,9,10,11): W[f'{mm}mm']=f'{mm} mm'
for a in ('0.15','0.20'):
    for c in 'CD':
        for t in ('','\t'): W[f'{a}mm {c}{t}']=f"{a.replace('.',',')} mm, Schwung {c}"
z(81,{'Size':'Länge','style':'Dicke und Schwung'},W)
P={'2156 Tundra Green':'Tundragrün','2938 Dark Gray':'Dunkelgrau','2940 Brown':'Braun','2969 Orange':'Orange','4175 Sky Blue':'Himmelblau','4978 Titanium Gray':'Titangrau','4996 Bright Red':'Leuchtend Rot','6406 Nitroblue':'Kräftiges Blau','6406 Nitrogen Blue':'Kräftiges Blau','6601 Purple':'Violett','9002 Carbon Black':'Schwarz','9051 Cool Green':'Kühles Grün','9073 Dark Green':'Dunkelgrün'}
z(83,{'Color':'Form und Farbe'},{f'{x}{a}':f'Form {x}, {b}' for x in 'AB' for a,b in P.items()})
z(84,{'Color':'Farbe'},{'Gray Wool':'Grau meliert','Khaki Wool':'Khaki meliert','Coffee':'Kaffeebraun','Gray Purple':'Grau und Violett','Green Brown':'Grün und Braun','Solid Black':'Schwarz','Solid Color Blue':'Blau','Light Gray':'Hellgrau gemustert','Border Gray':'Grau mit Bordüre','Border Beige':'Beige mit Bordüre','Green Plaid':'Grün kariert','White':'Weiss','Solid Color Bean Green':'Bohnengrün','Solid Color Turmeric':'Kurkumagelb','Solid Mustard Yellow':'Senfgelb','Solid Color Sapphire Blue':'Saphirblau','Solid Color Navy Blue':'Marineblau','Solid Color Light Gray':'Hellgrau','Solid Dark Red':'Dunkelrot'},ohne='^Solid Color Black')
z(88,{'Item No':'Ausführung'},{'Crystal Disc 25cm Silver':'Rund, 25 cm, Silber','Crystal Disc 25cm Gold':'Rund, 25 cm, Gold','Changhong Glass Tray S Gold':'Glastablett S, Gold','Changhong Glass Tray S Silver':'Glastablett S, Silber','Changhong Glass Tray M Silver':'Glastablett M, Silber','Square Crystal Tray Silver':'Eckig, Silber','Square Crystal Tray gold':'Eckig, Gold','Square Crystal Tray Gold 20cm':'Eckig, 20 cm, Gold'},ohne='Square Crystal Tray Silver\\s+$')
z(90,{'Color':'Farbe'},{'A blue':'Blau, Form A','blue':'Blau','green':'Grün','yellow':'Gelb'})
z(91,{'Color':'Farbe','quantity':'Menge','Style':'Seite'},{'Black':'Schwarz','Balck':'Schwarz','Beige':'Beige','Beign':'Beige','Grey':'Grau','Brown':'Braun','1':'1 Stück','2':'2 Stück','Main driving copilot':'Fahrer und Beifahrer','Main driving':'Fahrerseite','Copilot':'Beifahrerseite'},nur='-2-')
z(94,{'Color':'Farbe','Plugs Type':'Ausführung'},{'White':'Weiss','Yellow':'Gelb','YELLOW':'Gelb','EU':'ohne Akku','EU BATTERY':'mit Akku'},nur='-EU')
z(95,{'Style':'Ausführung'},{'Carbon Film Rocker':'Sensor mit Kohleschicht','TMR Joystick':'TMR-Magnetsensor'},ohne='^TMR joystick$')
z(96,{'Color':'Farbe','Size':'Grösse'},{'Black':'Schwarz','Dark gray':'Dunkelgrau','Deep Gray':'Dunkelgrau','Blue':'Blau','Light Grey':'Hellgrau','Light gray':'Hellgrau'})
z(97,{'Color':'Farbe','Size':'Grösse'},{'Black':'Schwarz','Blac':'Schwarz','Khaki':'Khaki','Black Adult':'Schwarz, für Menschen','Khaki Adult':'Khaki, für Menschen','One size':'Einheitsgrösse'})
z(98,{'Color':'Farbe'},{'Army Green':'Olivgrün','Baby powder':'Babyrosa','Beige':'Beige','Black':'Schwarz','Blood tooth':'Apricot','Camel':'Camel','Dark brown':'Dunkelbraun','Dark green':'Dunkelgrün','Deep hemp gray':'Dunkelgrau meliert','Denim Blue':'Jeansblau','Hemp gray':'Hellgrau meliert','Jujube':'Rotbraun','Khaki':'Khaki','Light beige':'Hellbeige','Light gray':'Hellgrau','Light purple':'Flieder','Milk white':'Milchweiss','Navy':'Marineblau','Nude':'Nude','Orange':'Orange','Pink':'Rosa','Purple':'Violett','Red':'Rot','Red skin':'Altrosa','Rose red':'Pink','Royal blue':'Königsblau','Turmeric':'Kurkumagelb','Watermelon red':'Melonenrot','Wine red':'Weinrot','Yellow':'Gelb'},ohne='^(Orange1style|purple)-')
alt=json.load(open('/tmp/claude-0/s/427061884732/scratchpad/wtsg/dropship/auswahl-handuebersetzt.json'))
neu={k:v for k,v in H.items() if k not in alt};alt.update(neu)
json.dump(alt,open(B+'hand_neu.json','w'),ensure_ascii=False,indent=1);open(B+'hand_liste.csv','w').write('\n'.join(neu)+'\n');print(len(neu),'neue Einträge')
