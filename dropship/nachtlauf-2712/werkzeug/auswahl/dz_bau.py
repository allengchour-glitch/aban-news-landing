import json
L=json.load(open('hl/dt.json'));N=json.load(open('hl/neue_namen.json'))
HELM='Kein geprüfter Schutzhelm: Für Velo, Klettern oder Arbeit ist er nicht gedacht.'
SA={5:('Nachtlicht mit Drache und Flammenlicht, mit Akku','Ein Drache sitzt auf einer Wolke, die von innen wie Feuer leuchtet. Der Akku hält laut Hersteller 8 bis 10 Stunden.',{},'abbaubar'),
9:('Make-up-Set mit 78 Farben: Lidschatten, Rouge, Lipgloss','',{},''),
42:('Bluetooth-Lautsprecher mit Nachtlicht, Uhr und Wecker','Würfel mit weichem Licht, Uhrzeit, Weckfunktion und Lautsprecher für das Handy.',{},''),
55:('Laptop-Rucksack mit Klappe, Grau oder Schwarz','Schlanker Rucksack mit überlappender Klappe und gepolstertem Laptopfach.',{},'[Ww]asserfest|[Ww]asserdicht'),
56:('Reiserucksack mit Laptopfach, 49 × 32 × 15 cm','Grosser Rucksack für Laptops bis 17 Zoll, auf Wunsch mit kleiner Luftpumpe zum Komprimieren der Kleider.',{},'[Ww]asserdicht'),
58:('Trinkrucksack zum Velofahren und Wandern, zwölf Farben','Schmaler Rucksack für eine Trinkblase, mit gepolsterten Trägern und Brustgurt.',{},'[Ff]ahrradtasche|[Ww]asserdicht'),
63:('Sofaüberwurf aus Chenille in neun Farben','Weicher Überwurf für Sitzfläche oder Lehne, der Flecken und Tierhaare abhält.',{'Farbe':{'Festrot':'Rot'}},'Solid'),
65:('Make-up-Koffer im China-Stil mit Lidschatten und Lippenstift','Aufklappbarer Koffer mit Fächern für Lidschatten, Puder und Lippenstifte, aussen mit chinesischem Muster.',{},''),
67:('Hartschalen-Rucksack für Laptops, 20 bis 35 Liter','Fester, kantiger Rucksack, der seine Form behält und den Laptop gut schützt.',{},'[Ww]asserdicht'),
269:('Flacher Hartschalen-Rucksack für Laptops bis 14 Zoll','Schmaler, fester Rucksack, der seine Form behält. Gut für Pendler, die nur Laptop, Kabel und Papiere tragen.',{},'[Ww]asserdicht'),
100:('Edelstahlpfanne mit Wabenmuster, 24 bis 32 cm','',{},''),
101:('Airsoft-Helm mit Schienen, leicht, drei Farben','Leichter Helm mit verstellbarem Kinnriemen und seitlichen Schienen für Zubehör, gedacht für Airsoft und Kostüme. '+HELM,{},'[Ss]chutz|Aufprall'),
104:('Hundeleine mit zwei Griffschlaufen in bunten Farben','Lange Leine mit einer zweiten Schlaufe nahe am Hund, damit du ihn an der Strasse kurz halten kannst.',{'Farbe':{'Avocado Grün':'Avocadogrün','Erdbeere Rosa':'Erdbeerrosa','Trauben Violett':'Traubenviolett','Glücklich Orange':'Orange'}},''),
121:('Velo-Lenkertasche, 3 Liter, 25 × 13 × 8,5 cm','Kleine Tasche für Handy, Schlüssel und Pumpe, die mit Klettriemen am Lenker sitzt.',{'Farbe':{'Schwarz A':'Schwarz','Grau A':'Grau'}},'[Ww]asserdicht'),
123:('Faltbarer Helm für Velo und Trottinett, 55 bis 59 cm','Der Helm lässt sich seitlich zusammenschieben und passt so in die Tasche. Der Hersteller nennt uns keinen Prüfbericht; frag vor dem Kauf nach, wenn du einen brauchst.',{},'jeder Kopf|Sicherheit|[Ss]chutz'),
127:('Make-up-Pinsel-Set, 15 Stück, bunte Farben','',{},''),
131:('Trainingsstange mit Fitnessbändern, 96 cm, einzeln oder Set','Teilbare Stange, an die du Widerstandsbänder hängst, zum Beispiel für Kniebeugen und Rudern.',{'Farbe':{'A':'Nur Stange','11 Teile Set':'Set mit 11 Teilen','11 Teile TPE Set':'Set mit 11 Teilen, TPE-Bänder'}},''),
142:('Gaming-Maus mit Lochgehäuse, 6 Tasten, 1,5 m Kabel','',{},''),
160:('Luftbefeuchter als Turm, 1 Liter, schwarz','Eckiger Befeuchter für Schlafzimmer oder Büro. Nimm frisches Leitungswasser und leere den Tank, wenn du das Gerät nicht brauchst.',{},''),
161:('Laptop-Rucksack 17 Zoll mit Spannriemen, drei Farben','Grosser Rucksack für Reise und Arbeit mit seitlichen Riemen, die den Inhalt zusammenhalten.',{},'[Ww]asserdicht'),
162:('Business-Rucksack 17 Zoll mit Kompressionsriemen','Grosser Rucksack für Reise und Arbeit, der sich mit Riemen schmaler ziehen lässt.',{},'[Ww]asserdicht|ideal'),
166:('Halsband und Leine im Set, zweifarbig, mit Glöckchen','',{},''),
195:('Elastische Hundeleine, 75 bis 150 cm, sechs Farben','Die geflochtene Leine gibt etwas nach und dämpft so das Ziehen.',{},''),
205:('Hundegeschirr in Y-Form, fünf Farben, S bis XL','',{},''),
229:('Katzengeschirr mit Leine, reflektierend, S bis L','',{},'reissfest|ausbruch'),
237:('Erhöhter Katzennapf aus Keramik, 300 ml','Schräger Napf auf einem Sockel, damit deine Katze nicht so tief nach unten muss.',{},'[Bb]akterien'),
253:('Velo-Rücklicht mit Projektion auf die Strasse, 1200 mAh','Das Rücklicht wirft ein rotes Bild hinter dein Velo: Je nach Ausführung ein Velo oder zwei Flügel. Geladen wird per USB.',{'Farbe':{'Schwarzes Fahrrad':'Schwarz, Motiv Velo','Schwarze Flügel':'Schwarz, Motiv Flügel','Gelbes Fahrrad':'Gelb, Motiv Velo','Gelb':'Gelb, Motiv Flügel'}},''),
279:('Make-up-Koffer mit 177 Farben zum Aufklappen','',{},'alle Hauttypen'),
294:('Boho-Kissen mit Quasten, quadratisch oder rechteckig','',{},'[Mm]arokk'),
300:('Weisse Tüllgardine, 132 cm breit, 114 bis 274 cm hoch','Lichtdurchlässige Gardine, ein Stück je Bestellung. Du wählst die Höhe und ob sie mit Stangendurchzug oder mit Ösen aufgehängt wird.',{'Grösse':{f'{a} 132x{h}cm':f'{b}, 132 × {h} cm' for a,b in (('Stangendurchzug','Durchzug'),('Ösen','Ösen'),('Punch','Ösen')) for h in (114,160,183,213,243,274)}},'dick'),
303:('Laptop-Rucksack mit Hartschale, schwarz, 20 bis 35 Liter','Kantiger Rucksack mit fester Vorderseite, Laptopfach und Zahlenschloss-Öse.',{},'[Ww]asserdicht|[Vv]ielseitig'),
304:('Schulrucksack mit USB-Anschluss, drei Farben','Rucksack mit 20 bis 35 Litern, gepolstertem Rücken und Kabeldurchführung. Eine Powerbank gehört nicht dazu.',{},'[Ww]asserdicht'),
305:('Fotorucksack, 47 × 30 × 15 cm, dunkelgrau','Rucksack mit gepolsterten, verschiebbaren Trennwänden für Kamera und Objektive.',{},'[Ww]asserdicht|[Mm]ultifunk'),
306:('Make-up-Stick mit Pinsel, drei Hauttöne','',{},'[Mm]ultifunk'),
307:('Abisolierzange mit Drahtschneider','Zange zum Abisolieren und Schneiden von Kabeln. Arbeite nur an stromlosen Leitungen.',{},''),
310:('Kamerarucksack aus Nylon, dunkelblau','Rucksack mit gepolsterten Fächern für Kamera, Objektive und Laptop.',{},'[Ww]asserdicht'),
341:('Breites Lederhalsband für grosse Hunde, Schwarz oder Braun','',{},''),
343:('Reisetasche aus Wachs-Canvas, 56 × 32 × 24 cm','Kräftige Tasche mit Tragegriffen, Schultergurt und Besätzen in Lederoptik.',{},'[Ww]asserdicht'),
344:('Hundeball mit Seil zum Werfen, Blau oder Rot','Fester Ball mit Zugseil. Beaufsichtige deinen Hund beim Spielen und ersetze den Ball, sobald Teile abgehen.',{'Modell':{'Blau Cookie Stil':'Blau','Rot Cookie Stil':'Rot'}},'[Uu]nzerst|beissfest|Zahn'),
351:('Laptop-Rucksack mit vielen Fächern, fünf Farben','',{'Farbe':{'Marineblau / Blau':'Marineblau'}},'[Ww]asserdicht'),
356:('Laptop-Rucksack in Schwarz, mit oder ohne Schriftzug','',{},'[Ww]asserdicht|[Mm]ultifunk'),
365:('Hundeball mit Seil und Noppen, sechs Ausführungen','Ball mit Zugseil zum Werfen und Zerren. Beaufsichtige deinen Hund beim Spielen und ersetze den Ball, sobald Teile abgehen.',{'Modell':{'Cookie Blau':'Blau, glatt','Cookie Rot':'Rot, glatt','Pfotenabdruck Blau':'Blau, mit Noppen','Pfotenabdruck Orange':'Orange, mit Noppen','Pfotenabdruck In Blau 1 Seil':'Blau, mit Noppen, 1 Seil','Pfotenabdruck Rot 1 Seil':'Orange, mit Noppen, 1 Seil'}},'[Bb]eissfest|Zahn|Smart'),
367:('Selbstrollender Ball für Hund und Katze, fünf Farben','Der Ball rollt von selbst los, stoppt und ändert die Richtung. Geladen wird er per USB.',{'Farbe':{'Marineblau / Blau':'Marineblau'}},'[Ss]mart'),
397:('Mini-Beamer in sechs Ausführungen, 480p oder 720p','Kleiner Beamer für dunkle Räume. «Mit Spiegelung» zeigt den Handybildschirm, «Android» hat eigene Apps. Schau nicht direkt in die Linse.',{'Modell':{'480P Basisversion':'480p, Basis','480P Samescreen-Version':'480p, mit Spiegelung','480P Android-Version':'480p, Android','720P Basisversion':'720p, Basis','720P Samescreen-Version':'720p, mit Spiegelung','720P Android-Version':'720p, Android'}},'beeindruck'),
398:('Beamer P62, 480p oder 720p, sechs Ausführungen','Kleiner Beamer für dunkle Räume. «Mit Spiegelung» zeigt den Handybildschirm, «Android» hat eigene Apps. Schau nicht direkt in die Linse.',{'Modell':{'480P Basis-Version':'480p, Basis','480P Gleicher Bildschirm-Version':'480p, mit Spiegelung','480P Android-Version':'480p, Android','720P Basis-Version':'720p, Basis','720P Gleicher Bildschirm-Version':'720p, mit Spiegelung','720P Android-Version':'720p, Android'}},''),
409:('Reiserucksack mit Vakuumfach zum Komprimieren, schwarz','Im Hauptfach liegt ein Beutel, aus dem du die Luft drückst, damit Kleider weniger Platz brauchen.',{},'[Ww]asserdicht'),
418:('Rucksack aus Rindsleder mit Klappe, zwei Brauntöne','Rucksack mit breiter Klappe und zwei Schnallen. Material laut Hersteller: Rindsleder.',{},'Unisex'),
424:('Hundeweste mit Geschirr, gefüttert, Marineblau oder Rot','Warme Weste mit eingenähtem Geschirr und Ring für die Leine. Miss den Brustumfang deines Hundes, bevor du die Grösse wählst.',{},''),
425:('Sling-Tasche aus Oxford-Stoff mit Flaschenfach, fünf Farben','Schmale Tasche zum Umhängen mit Seitenfach für eine Flasche. Kurzer Regen macht ihr wenig aus, dauerhaft dicht ist sie nicht.',{},'[Ww]asserdicht')}
MO={61:('Sneaker im Used-Look mit dicken Schnürsenkeln','Flacher Schnürschuh mit ausgefransten Kanten, der bewusst gebraucht aussieht.',{'Ink Painting':'Weiss, Tuschemuster'},'beschädigt'),
80:('Plateau-Sneaker mit dicken Schnürsenkeln, drei Farben','Breiter Schnürschuh mit dicker Sohle und Kunstschriftzug an der Seite.',{},''),
107:('Stretch-Hemd für Herren, bügelleicht, zwölf Farben','Glattes Langarmhemd aus dehnbarem Stoff, das kaum knittert.',{},'bügelfrei'),
155:('Loafer für Herren mit goldener Spange, glänzend','Schuh zum Hineinschlüpfen mit goldfarbener Metallspange und flacher Sohle.',{},'Leder'),
176:('Kurzarmhemd für Herren mit Längsstreifen, acht Farben','Lockeres Hemd mit breiten, aufgedruckten Streifen und Brusttasche.',{},'3D'),
240:('Gestreiftes Kurzarmhemd für Herren, M bis 3XL','Lockeres Hemd mit breiten, aufgedruckten Längsstreifen und Umlegekragen.',{},'3D'),
180:('Kurzarmhemd für Herren mit Totenkopf-Motiv, dunkelblau','Lockeres Sommerhemd in Dunkelblau mit Totenköpfen und Blüten.',{},''),
181:('Herren-Halbschuhe zum Schnüren mit weicher Sohle','Bequemer Schuh für jeden Tag mit griffiger Sohle. Obermaterial laut Hersteller: Rindsleder.',{},'Leder'),
186:('Freizeitschuhe für Herren, zum Schnüren oder Schlüpfen','Breiter, weicher Schuh mit griffiger Sohle. Zur Wahl stehen ein Modell mit Schnürung und eines zum Hineinschlüpfen. Obermaterial laut Hersteller: Leder.',{'Schwarz Schnürung':'Schwarz, zum Schnüren','Braun Schnürung':'Braun, zum Schnüren','3238Khaki':'Khaki, zum Schnüren','3237Khaki':'Khaki, zum Schlüpfen','Schwarz':'Schwarz, zum Schlüpfen','Braun':'Braun, zum Schlüpfen','Dunkelbraun':'Dunkelbraun, zum Schlüpfen'},'Leder'),
197:('Pantoletten mit offener Spitze und Lochmuster','Zum Hineinschlüpfen: vorne offen, mit ausgestanztem Muster und kleinem Absatz.',{},'Ausschnitt'),
219:('Plateau-Sandalen mit Knöchelriemen, sechs Farben','Sandale mit dicker, leichter Sohle, breitem Riemen vorne und schmalem Riemen am Knöchel.',{},'JANA|Jana'),
270:('Slipper für Herren aus Canvas, hinten offen','Schuh zum Hineinschlüpfen ohne Ferse, mit weicher Innensohle.',{},''),
271:('Leichte Kinder-Turnschuhe aus Mesh, Grösse 21 bis 30','Luftiger Schuh mit flexibler Sohle. Miss zuerst die Fusslänge deines Kindes.',{},''),
280:('Festliche Mädchenschuhe mit Strass-Schleife, drei Farben','Flacher Schuh mit Riemchen, Perlen und Schleife, für Hochzeit oder Geburtstag.',{},'Prinzess'),
283:('Glitzer-Spangenschuhe für Mädchen, Gold oder Silber','Schuh mit Glitzer, Spange und kleinem Absatz.',{},'Prinzess'),
284:('Mädchenschuhe mit Glitzer und kleinem Absatz, sechs Farben','Festlicher Schuh mit Riemchen und kleinem Blockabsatz.',{},'Prinzess'),
328:('Glitzerschuhe für Mädchen mit gekreuzten Bändern','Festlicher Schuh mit Glitzer, gekreuzten Bändern und kleinem Absatz.',{},'Prinzess|[Hh]andgemalt'),
339:('Langarmhemd für Herren mit buntem Druck, sechs Muster','Lockeres Hemd mit aufgedruckten Karos, Streifen oder Farbverlauf.',{},'3D|vierseitig'),
342:('Arbeitshemd für Herren mit zwei Brusttaschen, sechs Farben','Kräftiges Langarmhemd mit Pattentaschen und Druckknöpfen.',{},'Workwear'),
371:('Kurzarm-Body für Babys, gelb, aus Baumwolle','Body mit Druckknöpfen im Schritt. Latzhose und Mütze auf den Fotos gehören nicht dazu.',{},'T-Shirt'),
438:('Knöchelhohe Kinderschuhe mit Klettverschluss','Schuh mit zwei Klettriemen, Ziehlasche und griffiger Profilsohle. Miss zuerst die Fusslänge deines Kindes.',{'Moonlight':'Marineblau mit Türkis','Marineblau':'Marineblau mit Hellgrün','Grau':'Grau mit Orange'},'[Ww]asserdicht|Wüsten')}
alle={}
for l in open('hl/aktiv2.jsonl',encoding='utf8'):
    if '"handle"' in l:d=json.loads(l);alle[N.get(d['handle'],d['title'])]=d['handle']
sa=[];mo=[]
for D,Z in ((SA,sa),(MO,mo)):
    for i,(t,z,w,pw) in D.items():
        h=L[i]['h'];assert 24<=len(t)<=62,(i,len(t),t)
        if alle.get(t,h)!=h:print('DOPPELT',i,t,alle[t])
        x={'h':h,'t':t}
        if z:x['zus']=z
        if w:x['w']=w
        if pw:x['pw']=pw
        if Z is mo:x['mat']='-'
        Z.append(x);N[h]=t
json.dump(sa,open('dz_sa.json','w'),ensure_ascii=False);json.dump(mo,open('dz_mo.json','w'),ensure_ascii=False);json.dump(N,open('hl/neue_namen.json','w'),ensure_ascii=False);print(len(sa),len(mo))
