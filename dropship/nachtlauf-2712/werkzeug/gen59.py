import json
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/';G=json.load(open(B+'farb_gen.json'))
N='''Handgemachte French Press-on-Nägel
Quarz-Herrenuhr mit Metallarmband und Leuchtzeigern
Outdoor-Freizeitsneaker mit Profilsohle
Armbanduhr im Felgen-Design mit Silikonband
Herrenuhr mit drei Hilfszifferblättern und Lederband
Hundespielzeug in Football-Form
Mehrreihiges Lederarmband
Plateau-Sandalen mit Schnallenriemen
Stretch-Hemd für Herren
Tennisarmband mit Zirkonia
Weiche Strand-Sandalen mit Riemen
Spitze Slingpumps mit Stilettoabsatz
Kissenbezug mit Karomuster und Quasten
Offene Slingpumps mit Silberbesatz
Sandaletten mit Knöchelriemen und kleinem Absatz
Riemchen-Sandalen mit weicher Sohle
Natürlicher Kristall-Cluster
Einfarbiger Kissenbezug mit Struktur
Sandalen mit Blockabsatz und Knöchelriemen
Schulterfreies Abendkleid mit Rüschen und Schlitz
Langarmhemd für Herren mit Muster Ton in Ton
Reise-Organizer-Tasche mit Reissverschluss
Magnetarmband aus Kupfer
Mono-Rouge in matten Tönen
Kleine Umhängetasche mit mehreren Fächern
Halbhohe Sneaker mit Klettriemen und Profilsohle
Quarz-Herrenuhr mit schlichtem Zifferblatt und Lederband
Langarm-Poloshirt mit Karokragen für Herren
Taillierter Wollmantel mit Knöpfen
Werkzeuggürtel mit 26 Taschen
Weite Jeans mit hohem Bund
Stretch-Jeans mit ausgestelltem Bein
Sandaletten mit kleinem Blockabsatz
Hohe Schnürstiefel im Army-Look
Freizeit-Sneaker mit dicker Sohle
Flache Schnür-Sneaker für Herren
Chelsea-Stiefeletten in Lackoptik
Low-Top-Sneaker für Herren
Langärmliges T-Shirt mit Rundhals
Strick-Sneaker mit dicker Sohle
Wollschal zum Durchstecken
Gefütterte Schnürstiefel für Kinder
Handtuch-Set aus Baumwolle in roter Geschenkbox
Sommerbluse mit Stickerei an den Ärmeln
Gefütterte Mädchenstiefel mit Hasenohren
Weite Jeans im Used-Look für Herren
Chenille-Vorhang mit Goldmuster
Doppelreihige Samtjacke für Damen
CaDA Klemmbaustein-Sportwagen mit Fernsteuerung
Gestreifte Bluse mit freier Schulter
Herren-Armbanduhr mit Mesh-Armband und Datum
Haustier-Rucksack mit Sichtfenster, bis 10 kg
Perlenschmuck mit Blume: Halskette, Armband, Ohrstecker
Gesichtsmasken-Stift mit grünem Tee oder Aubergine
A-Linien-Kleid mit eckigem Ausschnitt
Ballongirlande-Set, 155 Stück, Avocado und Gold
LED-Maske aus Silikon für Gesicht und Hals
Ärmelloses Hemdblusenkleid mit Stufenrock und Gürtel
Anbindehaken für Pferde mit Strickklemme, 3er-Set'''.split('\n')
assert len(N)==len(G)==59
X={48:dict(e='Aus kleinen Klemmbausteinen baust du einen Sportwagen in Rot, Gelb oder Blau, der danach wirklich fährt. Gesteuert wird er mit der Fernbedienung oder über die App, mit der du auch einfache Abläufe programmierst. Fertig gebaut misst er 19,8 × 9,6 × 5,5 cm.',p=['Marke CaDA','Fernsteuerung und App-Programmierung','Modell 19,8 × 9,6 × 5,5 cm','Enthält kleine Teile, nichts für Kinder unter 3 Jahren','Lieferumfang: 1 Klemmbaustein-Set'],g='Building Toys',s='tg-5-7'),
51:dict(e='Im Rucksack reist deine Katze oder ein kleiner Hund auf dem Rücken mit. Vorne sitzt ein rundes Sichtfenster, an den Seiten sorgen Netz und Löcher für Luft. Er misst 30 × 26 × 40 cm, trägt bis 10 kg und hat zwei Fronttaschen für Leckerli und Beutel.',p=['30 × 26 × 40 cm, bis 10 kg','Oxford-Stoff','Rundes Sichtfenster, Netz an den Seiten','Zwei Fronttaschen','Lieferumfang: 1 Rucksack'],w={'Farbe':{'Beige Lila Schwarz Kreis':'Beige/Violett, Ring schwarz','Beige Grün Schwarz Kreis':'Beige/Grün, Ring schwarz','Reis Rosa Schwarz Kreis':'Reisweiss/Rosa, Ring schwarz','Rosa Rosa Kreis':'Rosa, Ring rosa','Blau Rosa Schwarz Kreis':'Blau/Rosa, Ring schwarz','Matcha Grün Gold Kreis':'Matcha-Grün, Ring gold','Carbon Grau Gold Kreis':'Karbongrau, Ring gold','Khaki Grün Gold Kreis':'Khaki/Grün, Ring gold'}},g='Pet Carriers & Crates',s='PC'),
52:dict(e='Feiner Perlenschmuck in Weiss, Türkis und Rot, von Hand aufgefädelt, mit einer bunten Blumenperle in der Mitte. Du wählst, ob du die Halskette, das Armband oder die Ohrstecker möchtest. Die Halskette ist 41 bis 50 cm lang.',p=['Halskette 41–50 cm lang','Perlen von Hand aufgefädelt','Halskette, Armband und Ohrstecker einzeln wählbar','Lieferumfang: das gewählte Stück, nicht das ganze Set']),
53:dict(e='Die Tonerdemaske kommt als Stift: aufdrehen, auf das Gesicht streichen, kurz einwirken lassen und abwaschen. So bleiben die Hände sauber. Es gibt sie mit grünem Tee oder mit Aubergine, einzeln oder als Set.',p=['Zum Auftragen ohne Pinsel','Mit grünem Tee oder Aubergine','Einzeln, als 2er-Set oder als 3er-Set','Lieferumfang: die gewählte Anzahl Stifte'],w={'Farbe':{'Eggplant slime':'Aubergine'}}),
56:dict(e='Die weiche Maske leuchtet in sieben Farben und wird mit Bändern am Kopf befestigt. Bedient wird sie mit einem kleinen Steuergerät. Du wählst die Maske nur für das Gesicht oder das Set mit Halsteil. Schütze deine Augen mit den mitgelieferten Augenpolstern und frag bei Hautkrankheiten oder Medikamenten zuerst eine Fachperson.',p=['Weiches Silikon, sieben Lichtfarben','Nur Gesicht oder Gesicht und Hals','Mit Steuergerät, Bändern und Augenpolstern','Lieferumfang: 1 Maske, mit oder ohne Halsteil']),
58:dict(e='Mit dem Haken bindest du dein Pferd an der Stallwand oder am Putzplatz an: Der Strick läuft durch die Klemme, der Karabiner hängt an einem Ring oder einer Ringschraube. Du wählst Schwarz oder Silber, geliefert werden immer drei Stück.',p=['Aus Karbonstahl','Klemme für den Strick, Karabiner zum Einhängen','Schwarz oder Silber','Lieferumfang: 3 Anbindehaken, ohne Strick und Halfter']),
20:dict(e='Ein langärmliges Hemd mit Kragen und Knopfleiste, schmal geschnitten. Der Stoff ist aus Polyester und hat ein feines Muster Ton in Ton. Du wählst zwischen vielen Farben, von Schwarz und Dunkelblau bis Gelb, Rosa und Grün.',p=['Slim Fit, Grössen S bis XXL','Polyester','Kragen und durchgehende Knopfleiste','Lieferumfang: 1 Hemd'])}
ID=json.load(open(B+'../kat/id.json'));Q={}
for i,(g,t) in enumerate(zip(G,N)):
    q={'t':t};q.update(X.get(i,{}))
    if q.get('s')=='PC':q['s']=ID['Animals & Pet Supplies > Pet Supplies > Pet Carriers & Crates']
    if q.get('s')=='tg-5-7':q['s']=next(v for k,v in ID.items() if k.endswith('Toys & Games > Toys > Building Toys') or k=='Toys & Games > Toys > Building Toys')
    Q[g['h']]=q
json.dump(Q,open(B+'gen59_q.json','w'),ensure_ascii=False)
