import json
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/'
H=json.load(open(B+'selt1h.json'));I={}
for l in open(B+'frisch.jsonl',encoding='utf8'):
    p=json.loads(l)
    if p['handle'] in H:I[p['handle']]=p['id']
gr='Asiatische Grössen fallen kleiner aus: Liegst du zwischen zwei Grössen, nimm die grössere.'
R={
4:dict(p=['Mit der weichen Quaste tupfst du einen Hauch Schimmer auf Wangen, Dekolleté und Schultern.','Das Döschen passt in jede Handtasche.'],l=['Für alle Hauttypen laut Hersteller','Mit Puderquaste']),
8:dict(t='Langes, lockeres Kleid mit Ärmeln, zehn Muster',p=['Langes Kleid mit Ärmeln und lockerem Schnitt, das im Alltag genauso gut aussieht wie beim Familienfest.',gr],l=['Zehn Muster zur Wahl','A-Linie, lockerer Sitz','Grössen S bis 5XL']),
10:dict(p=['Die Tasche ist vorne schmal und hinten breit, genau wie Skischuhe und Schlittschuhe. Auch Inlineskates oder ein Helm passen hinein.'],l=['Masse: 41 × 38 × 24 cm','Material: Polyester','Farbe: Schwarz','Schuhe und Helm auf den Bildern sind nicht dabei']),
16:dict(p=['Das Plüschhuhn hat einen langen Hals zum Packen und Schütteln und quietscht, wenn dein Hund zubeisst.'],l=['Material: Plüsch','Höhe: rund 36 cm','Mit Quietscher','Farben: Grün, Orange, Schwarz oder alle drei']),
19:dict(p=['Eine Blume als Handy-Griff: Sie gibt den Fingern Halt beim Fotografieren und stützt das Handy auf dem Tisch.'],l=['Grösse: rund 7,8 cm','Vier Ausführungen, zum Kleben oder mit Magnet','Material: Kunststoff']),
21:dict(t='Kinder-Sweatshirt mit Schriftzug, 80 bis 110 cm',p=['Bequemes Sweatshirt aus Baumwolle mit langen Ärmeln und grossem Schriftzug auf der Brust.',gr],l=['Material: Baumwolle','Farben: Grün, Weiss, Braun, Grau','Körpergrösse 80 bis 110 cm']),
26:dict(t='Haarspange Schmetterling im Retro-Look, eisblau',p=['Ein zarter Schmetterling in Eisblau und Grau setzt sich ins Haar und hält Strähnen an ihrem Platz.'],l=['Material: Legierung','Farbe: Eisblau und Grau'],vorn=2),
29:dict(p=['Eng anliegender Body mit kurzen Ärmeln und kleiner Knopfleiste. Er sitzt unter Jeans, Rock oder Blazer glatt und rutscht nicht heraus.',gr],l=['Material: Polyester','Farbe: Schwarz','Grössen S, M und L']),
32:dict(t='Crossbody-Rucksack in Drachenkopf-Form',p=['Ein Drachenkopf auf dem Rücken: Die Tasche fällt an der Fasnacht, am Festival und zum Gothic-Look sofort auf.','Innen ist Platz für Handy, Portemonnaie und Schlüssel.'],l=['Farben: Schwarz, Gold oder Silber','Futter aus Nylon','Verstellbarer Schultergurt','Gewicht: rund 680 g']),
38:dict(p=['Die rechteckige Tasche trägst du am Griff oder über der Schulter. Sie nimmt Windeln, Znüni oder Reiseunterlagen mit.'],l=['Masse: 27 × 17 × 10 cm','Material: Polyester, wasserabweisend','Viele Muster zur Wahl']),
41:dict(p=['Ein kleiner Wandarm mit Anhänger schaut zwischen den Büchern hervor: Dein Regal bekommt ein Stück Märchengasse.'],l=['Material: Metall','Höhe: rund 20 cm','Drei Ausführungen'],w={'Farbe':{'Land Of Happiness':'Schild «Happy Place»','Buchstütze Geist B':'Gespenst'}},on={'Farbe':'Ausführung'}),
59:dict(p=['Weihnachtswichtel verdecken den Griff am Kühlschrank und bringen Festtagsstimmung in die Küche.'],l=['Für Kühlschränke mit Griff','Gewicht: rund 75 g']),
62:dict(p=['Langes, schulterfreies Kleid, das glatt fällt und den Rücken frei lässt. Schön für Hochzeit, Ferienabend und Sommerfest.',gr],l=['Material: Polyester','Sechs Farben uni, drei mit Print','Grössen S bis XL']),
75:dict(p=['Zahlencode eintippen, Türchen auf: Die Spardose macht das Sparen zum Spiel und hält neugierige Geschwister fern.'],l=['Masse: 16,8 × 12,7 × 19 cm','Material: Kunststoff','Farben: Cyan, Rosa, Hellbraun, Rot']),
78:dict(p=['Getrocknete Gräser und Löwenzahn, zur Kugel geflochten: zum Knabbern, Rollen und Verstecken.'],l=['Für Kaninchen, Meerschweinchen und Hamster','Aus getrocknetem Löwenzahn und Gras']),
81:dict(p=['Grosser bunter Totenkopf auf der Brust, zwei weitere an den Ärmeln: ein Hoodie für den Día de los Muertos und alle, die gern auffallen.',gr],l=['Material: Polyester','Farbe: Grün','Grössen XS bis 3XL'],vorn=1),
82:dict(p=['Das Werkzeug dehnt die Manschette mit Druckluft auf, damit sie sich über das Gelenk der Antriebswelle ziehen lässt.'],l=['Modell: YL03074','Material: Karbonstahl','Betrieb mit Druckluft']),
83:dict(p=['Wenden, greifen, servieren: Die Zange hebt Pancakes, Spiegeleier und Rösti aus der Pfanne, ohne dass etwas zerfällt.'],l=['Material: Edelstahl','Masse: 34 × 12 × 9 cm','Gewicht: 190 g']),
84:dict(p=['Auffällig dicke Sohle, leichtes Obermaterial: Den Sneaker gibt es in Damen- und Herrengrössen, also auch im Partnerlook.',gr],l=['Obermaterial: Leinen und Polyester','Sohle aus Gummi','Farben: Schwarz, Grau, Weiss','Grössen 36 bis 45']),
85:dict(p=['Glas oder Becher kopfüber aufdrücken, und ein kräftiger Wasserstrahl spült ihn in Sekunden aus. Praktisch neben Spüle, Kaffeemaschine und Hausbar.'],l=['Material: Edelstahl','Gewicht: rund 650 g','Wird an die Wasserleitung angeschlossen']),
92:dict(p=['Griff fassen, Fuss aufstellen, hochstemmen: Die Stütze hilft beim Aufstehen vom Boden, im Garten, beim Camping oder beim Putzen.'],l=['Höhe: 40 bis 52 cm, verstellbar','Standfuss: 18 cm','Material: Aluminiumlegierung']),
95:dict(p=['Decke, Spielsachen oder Zeitschriften verschwinden im Pouf, oben drauf sitzt du oder legst die Füsse hoch.'],l=['Masse: 61 × 47 × 35 cm oder 50 × 48 × 41 cm','Bezug: Kunstleder','Fassungsvermögen: rund 50 Liter']),
100:dict(p=['Zwölf Teile für die erste eigene Küche: Töpfe mit Deckel in kräftigen Farben, dazu goldfarbene Griffe.'],l=['Material: Edelstahl, unbeschichtet','Farben: Orange, Rosa, Rot, Silber','Zwölf Teile']),
110:dict(p=['Gestreifter Body mit Hosenträger-Print, braune Hose und Mütze mit Truthahn-Gesicht: ein lustiges Set für den Herbst.'],l=['Drei Teile: Body, Hose, Mütze','Material: Baumwolle','Körpergrösse 60 bis 100 cm','Aufdruck auf der Mütze: «My 1st Thanksgiving»']),
112:dict(p=['Spulen einklicken, Etagen stapeln: So findest du beim Nähen sofort die richtige Farbe, und kein Faden wickelt sich ab.'],l=['Stapelbare Etagen','Für Unterfadenspulen','Spulen sind nicht dabei'],vorn=2),
115:dict(p=['Stecken statt schrauben: Mit den Anschlüssen verbindest du Gartenschlauch, Wasserhahn und Brause.'],l=['Material: PP-Kunststoff','Passt laut Hersteller zu den meisten Stecksystemen','Einzeln oder im Set']),
120:dict(p=['Klappe auf, trinken, weiterlaufen: An der Skala siehst du, wie viel du schon getrunken hast.'],l=['Inhalt: 700 ml','Material: Tritan','Mit Trinkhalm','Farben: Weiss oder Rosa'],vorn=1,kat='gid://shopify/TaxonomyCategory/hg-11-6-15'),
121:dict(p=['Vorne offen, an den Seiten ausgeschnitten, hinten mit Schliesse: Die Stiefelette passt zu Jeans und Kleid.',gr],l=['Obermaterial in Wildleder-Optik','Blockabsatz','Grössen 36 bis 43']),
125:dict(p=['Kleider hineinlegen, Reissverschluss zu, zusammendrücken: Die Packwürfel schaffen Platz im Koffer und halten Ordnung.'],l=['Material: Nylon','Fassungsvermögen: 20 bis 35 Liter','Sieben Farben zur Wahl']),
141:dict(t='Lesekissen mit Armlehnen aus Plüsch',p=['Anlehnen wie im Sessel: Das Kissen stützt Rücken und Arme, beim Lesen im Bett, beim Gamen am Boden oder auf dem Sofa.'],l=['Bezug: Plüsch','Mit zwei Armlehnen','Farben: Blau, Violett, Braun, Grau, Rosa']),
150:dict(p=['Knöpfe zu, und dein Hund bleibt auf dem Winterspaziergang warm: gestrickte Jacke mit kleinen Bären.'],l=['Grössen XS bis XL','XS: Rückenlänge 20 cm, Brustumfang 32 cm','Fünf Farben']),
145:dict(p=['Weltkarte mit den grossen Meeresströmungen, als weiches Tuch für die Wand über Bett, Sofa oder Schreibtisch.'],l=['Material: Polyester','Zum Aufhängen']),
}
TT={H[i]:None for i in R}
for j in json.load(open(B+'selt1_neu.json')):TT[j['h']]=j['t']
J=[]
for i,d in R.items():
    assert 'ß' not in json.dumps(d,ensure_ascii=False)
    d={'t':TT.get(H[i]),**d} if 't' not in d else d;assert d['t'],i
    J.append({'i':f'sl-{i}','h':H[i],'id':I[H[i]],**d})
json.dump(J,open(B+'slx_job.json','w'),ensure_ascii=False);print(len(J))
