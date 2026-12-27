import json,re
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/'
N={q['n']:q for f in ('pz_h2_neu','pz_h3_neu') for q in json.load(open(B+f+'.json'))}
D={}
for l in open(B+'pw_d.jsonl',encoding='utf8'):
    d=json.loads(l);D[d['n']]=d
KAT=json.load(open(B+'k23.json'));KAT['443']={'g':'Weight Lifting > Free Weights','s':'sg-2-24-2'};KAT.pop('1119',None)
ENT={259:'marken-nachahmung-nicht-live',262:'fremdstecker-nicht-live',294:'sicherheit-offen-nicht-live',303:'gesundheit-nachweis-fehlt-nicht-live',455:'marken-nachahmung-nicht-live',568:'lizenz-nicht-live',534:'bild-passt-nicht-nicht-live',462:'bild-passt-nicht-nicht-live',252:'angaben-fehlen-nicht-live',261:'marken-echtheit-offen-nicht-live',287:'elektro-nachweis-fehlt-nicht-live',
620:'bild-passt-nicht-nicht-live',667:'angaben-fehlen-nicht-live',696:'bild-passt-nicht-nicht-live',983:'gesundheit-nachweis-fehlt-nicht-live',991:'sicherheit-offen-nicht-live',1008:'angaben-fehlen-nicht-live',1038:'verdeckte-ueberwachung',1089:'bild-passt-nicht-nicht-live',1098:'bild-passt-nicht-nicht-live',1111:'gesundheit-nachweis-fehlt-nicht-live',1115:'gesundheit-nachweis-fehlt-nicht-live'}
AUSW={'cj':0}
def glatt(s):
    s=re.sub(r',? ?laut (?:Lieferant|Datenblatt|Bild(?:ern)?|Fotos?|Verpackung)(?= |,|\.|:|$)','',s);return re.sub(r'\s{2,}',' ',s).strip()
def maske(v):
    m=re.match(r'^(.*?) · (Plano Linse|(\d+) Grad)$',v)
    if not m:return None
    f=m[1].replace('Metallsilbes','Metallicsilber').replace('Metallsilber','Metallicsilber').replace('Metallrot','Metallicrot').replace('Metallblau','Metallicblau').replace(' Gesichtsmaske',', nur Maske').replace(' Set',', mit Schnorchel').replace(' / ','/')
    return f+(', ohne Sehstärke' if m[2]=='Plano Linse' else f", −{int(m[3])/100:.1f}".replace('.',',')+' Dioptrien')
tier={'Set 1':'2 × Krabbe','Set 2':'3 × Krabbe','Set 3':'4 × Krabbe','Set 4':'5 × Krabbe','Set 5':'2 × Delfin','Set 6':'3 × Delfin','Set 7':'Krokodil und Delfin','Set 8':'4 × Delfin','Set 9':'5 × Delfin','Set 10':'2 × Krokodil','Set 11':'3 × Krokodil','Set 12':'4 × Krokodil','Set 13':'5 × Krokodil','Krabbe':'Krabbe, gelb','Krokodil':'Krokodil, grün','Delfin':'Delfin, schwarz'}
O={240:dict(p=['Zwei runde Wischpads','Reinigt auf einer geplanten Route','Eingebauter Akku mit 500 mAh','Lieferumfang: Fensterputzroboter mit Netzteil (EU) und Zubehör']),
246:dict(w={'Modell':{'Daunenkissen':'Kissen, weich gefüllt','Hochelastisch Baumwollkissen':'Kissen, fest gefüllt','Kissenbezug':'Nur Bezug'}}),
280:dict(w={'Farbe':{'A Weiss':'Kurzarm, kurze Hose ocker','B Weiss':'Langarm, lange Hose ocker','C Weiss':'Kurzarm, lange Hose braun','Weinrot':'Kurzarm, kurze Hose weinrot'}}),
302:dict(t='Stunt-Auto mit bunten Lichtern und Fernbedienung',e='Ein kleines Stunt-Auto mit grossen durchsichtigen Rädern, das sich dreht, überschlägt und farbig leuchtet. Du steuerst es mit der Fernbedienung, die bei diesem Modell mit einem Kabel am Auto hängt.',p=['Leuchtende Räder','Dreht sich und überschlägt sich','Aus Kunststoff, Fernbedienung mit Kabel','Lieferumfang: 1 Auto mit Fernbedienung']),
327:dict(e='Ein breiter Ring mit einem grünen Stein in Herzform, der von zwei Flügeln mit kleinen Zirkonia eingefasst ist. Innen steht der Schriftzug «Congratulations». Eigene Texte oder andere Steinfarben sind hier nicht möglich. Du wählst Farbe und Ringgrösse.'),
334:dict(e='Ein verstellbares Halsband mit Reflexstreifen oder Muster und einer breiten Metallschnalle, auf der Platz für Name und Telefonnummer ist. Das Schild kommt ohne Gravur, die Namen auf den Fotos sind Beispiele. Beschriften lassen kannst du es zum Beispiel beim Schlüsseldienst.',p=['Gewebeband aus Polyester, Schnalle aus Metall','Grössen S, M und L, verstellbar','Namensfeld ohne Gravur','Lieferumfang: 1 Halsband']),
344:dict(p=None),
356:dict(e='Eine kleine Trommel aus Stahl mit ausgeschnittenen Zungen, die du mit Schlegeln oder den Fingern anschlägst. So entstehen weiche, klingende Töne. Die Zahlen auf den Zungen helfen beim Nachspielen. Die Farbe ist nicht wählbar, die Fotos zeigen mehrere.'),
360:dict(t='Malbuch, Yogabuch oder Planer mit Spiralbindung',e='Du wählst eines von drei Büchern: ein Ausmalbuch mit Hawaii-Motiven, eine bebilderte Anleitung für Yoga im Sitzen oder einen Planer für deine Vorhaben. Titel und Texte sind auf Englisch.',p=['Drei verschiedene Bücher zur Wahl','Texte auf Englisch','Planer mit 120 Seiten','Lieferumfang: 1 Buch'],w={'Modell':{'Modell 1':'Ausmalbuch Hawaii','Modell 2':'Yoga im Sitzen','Modell 3':'Planer «Believe in Yourself»'}}),
365:dict(p=['Durchmesser 150 cm','Stoff mit rutschhemmender Unterseite','14 Motive zur Wahl','Lieferumfang: 1 Spielteppich'],b=6,w={'Modell':{'Modell 6':'Pferd mit Regenbogen','Modell 12':'Krokodil','Modell 16':'Karussell','Modell 4':'Fuchs im Wald','Modell 19':'Rotes Auto','Modell 11':'Bäume und Bienen','Modell 5':'Tierfreunde','Modell 8':'London','Modell 10':'Einhorn auf Regenbogen','Modell 17':'Kuh im Auto','Modell 14':'Fuchs mit Blumenkranz','Modell 7':'Elefant','Modell 9':'Strasse und Bahn','Modell 1':'Tanzende Waldtiere'}}),
370:dict(p=['Ganz aus ABS-Kunststoff','Tierform mit grossen Griffen','Gelb, Grün oder Schwarz','Lieferumfang: die gewählte Anzahl Scheren'],w={'Ausführung':tier}),
376:dict(w='maske'),
385:dict(e='Dieser Futterautomat gibt deinem Tier Trockenfutter in eine Schale aus Edelstahl. Über die eingebaute Kamera mit Nachtsicht siehst du dein Tier auch, wenn du unterwegs bist. Die Fütterungen planst du im Voraus.'),
399:dict(p=None),
415:dict(p=['Behälter 3 oder 6 Liter','Bedienung mit Tasten oder App','Wahlweise mit Trinkbrunnen','Lieferumfang: Automat, je nach Modell mit Trinkbrunnen'],e='Dieser Futterautomat gibt zu festen Zeiten eine eingestellte Menge Trockenfutter aus. Du wählst die Grösse, die Bedienung per Tasten oder per WLAN mit App und auf Wunsch einen Trinkbrunnen dazu. Die WLAN-Version braucht ein 2,4-GHz-Netz.',w={'Modell':{'Modell 1':'3 l, Tasten','Modell 2':'3 l, Tasten, mit Trinkbrunnen','Modell 3':'3 l, App','Modell 4':'3 l, App, mit Trinkbrunnen','Modell 5':'6 l, Tasten','Modell 6':'6 l, Tasten, mit Trinkbrunnen','Modell 7':'6 l, App','Modell 8':'6 l, App, mit Trinkbrunnen','Schwarzes Knopf-Design':'Schwarz, Tasten','Schwarzes APP-Modell':'Schwarz, App','Schwarzer Video-Stil':'Schwarz, mit Kamera'}}),
424:dict(p=['UV- und LED-Licht zum Härten von Gel','Mit Zeitanzeige','Rosa, Gold, Rot oder Weiss','Lieferumfang: 1 Nagellampe'],e='Eine Nagellampe, unter der du Gel-Nagellack mit UV- und LED-Licht aushärtest. Sie hat eine Öffnung für die Hand und eine Anzeige für die Zeit. Du wählst die Farbe.',w={'Farbe':{'Star5 pink':'Rosa','Star5 gold':'Gold','Star5, Rot':'Rot','Star5, Weiss':'Weiss'}}),
431:dict(e='Mit diesem kleinen, flachen Plättchen öffnest du Macadamia-Nüsse, die schon angesägt oder gerissen sind. Du steckst die Spitze in den Spalt und drehst, bis die Schale aufgeht. Geliefert wird ein Plättchen, die Fotos zeigen mehrere.'),
433:dict(p=['Android 11, HDMI-Anschluss','2 GB Arbeitsspeicher, 16 GB Speicher','WLAN und Bluetooth','Lieferumfang: Box, HDMI-Kabel, Fernbedienung, Netzteil (EU), Anleitung']),
449:dict(e='Diese flache Trinkflasche passt in Taschen und Rucksäcke, in denen runde Flaschen stören, zum Beispiel neben ein Notizbuch. Sie fasst 500 ml und hat einen dichten Schraubverschluss.'),
480:dict(w={'Ausführung':{'Modell 1':'Armband','Modell 2':'Ohrringe','Modell 3':'Halskette','Modell 4':'Ring'}}),
489:dict(t='Diamond Painting Sternennacht, 40 × 30 cm, runde Steine',e='Beim Diamond Painting klebst du kleine runde Steine auf die bedruckte Leinwand, bis das Bild entsteht: hier ein Nachthimmel mit Wirbeln, Sternen und Zypresse. Die ganze Fläche wird mit Steinen belegt. Einen Rahmen gibt es nicht dazu.'),
508:dict(p=['Passt ins Gurtschloss','Zwei Grössen: S und M','Hält Leine oder Geschirr, ist kein geprüftes Rückhaltesystem','Lieferumfang: 1 Adapter ohne Leine und Geschirr']),
524:dict(w={'Ausführung':{'Bär Oxford-Stoff · Dunkelblau · 1 Stück':'Dunkelblau, Modell A, 1 Stück','Bär · Dunkelblau · 1 Stück':'Dunkelblau, Modell B, 1 Stück','Mächtiger Bär · Dunkelblau · 1 Stück':'Dunkelblau, Modell C, 1 Stück','30 cm · Rosa · 1 Stück':'Rosa, 30 cm, 1 Stück','Mächtiger Bär · Rosa · 2 Stück':'Rosa, 2 Stück','Mächtiger Bär · Dunkelblau · 3 Stück':'Dunkelblau, 3 Stück','Mächtiger Bär · Rosa · 1 Stück':'Rosa, 1 Stück'}},e='Ein Stoffbär mit eingebautem Quietscher zum Werfen, Apportieren und Spielen. Der feste Oxford-Stoff hält mehr aus als Plüsch. Du wählst Farbe, Ausführung und Stückzahl.'),
540:dict(p=['Nylon 20D aussen','Gefüllt mit weissen Gänsedaunen, Bauschkraft 700','Für 0 bis −15 °C','Lieferumfang: 1 Paar Überschuhe']),
549:dict(p=['Format 30 × 30 cm','Elf Katzenmotive zur Wahl','Noch nicht fertig, du gestaltest selbst','Lieferumfang: 1 Diamond-Painting-Set'],w={'Modell':{'Modell 1':'Siamkatze mit Rose','Modell 4':'Katze im Blumenfeld','Modell 5':'Katze mit Kürbis','Modell 11':'Katze mit Blumenkranz','Modell 3':'Katze mit rotem Vogel','Modell 7':'Kätzchen mit Flügeln in der Tasse','Modell 6':'Graue Katze mit weisser Rose','Modell 9':'Kätzchen mit roter Rose','Modell 8':'Kätzchen mit Brille in der Tasse','Modell 2':'Katze mit Seifenblase','Modell 10':'Zwei Katzen im Mondlicht'}}),
554:dict(w={'Farbe':{'Schwarz':'Kamera ohne Speicherkarte','128G':'Nur Speicherkarte 128 GB','Kamera mit 128G':'Kamera mit 128-GB-Karte','Kamera mit 64G':'Kamera mit 64-GB-Karte','Kamera mit 32G':'Kamera mit 32-GB-Karte'}}),
566:dict(p=['Vier verstellbare Leisten mit kleinen Teilern','Weiss: ausziehbar von 43 bis 56 cm','Naturholz: ausziehbar von 32,5 bis 43 cm','Lieferumfang: 1 Set Schubladenteiler'],w={'Farbe':{'Weiss':'Weiss, 43 bis 56 cm','Braun':'Naturholz, 32,5 bis 43 cm'}}),
606:dict(e='Eine Box mit kleinen Helfern für Touren und Camping: Rettungsdecke, Taschenlampe, Kompass, Seil, Drahtsäge, Feuerstahl, Werkzeugkarte, kleines Klappmesser und Sicherheitsnadeln. Verbandsmaterial ist nicht dabei, eine Reiseapotheke brauchst du zusätzlich.',p=['Kunststoffbox, rund 390 g','Rettungsdecke, Lampe und Kompass','Mit Klappmesser: nur für Erwachsene','Lieferumfang: 1 Box mit Inhalt wie abgebildet']),
641:dict(t='Malen nach Zahlen: Schmetterling auf Schwarz, 30 × 40 cm'),
664:dict(p=['Stift mit Ein-Aus-Schalter am Kabel','Mehrere Metallaufsätze in verschiedenen Grössen','EU-Stecker, die Fotos zeigen einen anderen','Lieferumfang: Applikator, Aufsätze und Ständer']),
666:dict(w={'Farbe':{'Typ A':'Rosa und Violett','Typ B':'Violett und Orange','Typ C':'Rosa und Grün','Typ D':'Schwarz und Orange','E Stil':'Koralle und Grau','Typ F':'Orange und Mint','G Stil':'Gelb und Grün','H Stil':'Schwarz und Weiss','I Stil':'Blau und Gelb'}}),
674:dict(e='Eine klare Acrylplatte mit dem Linienmuster einer sitzenden Figur steckt in einem schwarzen Sockel und leuchtet so, dass sie räumlich aussieht. Sie wechselt zwischen sieben Farben und passt als Stimmungslicht ins Schlafzimmer oder in die Yogaecke.',p=['Sockel mit Berührschalter und USB-Kabel','Sieben Lichtfarben','Rund 30 × 20 cm','Lieferumfang: Acrylplatte, Sockel und Kabel']),
688:dict(w={'Farbe':{'1 Farbe':'Nr. 1 Beerenrot','2 Farben':'Nr. 2 Rosenholz und Braun','3 Farben':'Nr. 3 Pfirsich','4 Farben':'Nr. 4 Erdbeerrosa'}}),
711:dict(t='Rettungsschere mit feiner Zahnung und Tasche',e='Mit dieser Schere schneidest du im Notfall Gurte oder Kleidung auf, etwa als Ergänzung zur Autoapotheke oder im Rucksack. Eine Klinge ist fein gezahnt. Sie steckt in einer Tasche mit Klett, deren Farbe du wählst.',p=['Fein gezahnte Klinge','Tasche mit Klett zum Befestigen','Verschiedene Farben','Lieferumfang: 1 Rettungsschere mit Tasche']),
741:dict(e='Dieser schwarz-weisse Spielzeughund hat einen dehnbaren Körper und folgt den Befehlen der Fernbedienung. Er weicht Hindernissen aus, reagiert auf Berührung und läuft deinem Kind nach.'),
782:dict(w={'Menge':{'1 Welpen-Handtuch':'Golden Retriever','2 Welpen-Handtücher':'Französische Bulldogge','3 Welpen-Handtücher':'Husky','4 Welpen-Handtücher':'Dackel','5 Welpen-Handtücher':'Shih Tzu','6 Welpen-Handtücher':'Zwergspitz'}}),
793:dict(e='Dieses kleine Glätteisen passt in die Handtasche, für Pony oder einzelne Strähnen auf Reisen. Es läuft am USB-Kabel und hat keinen Akku. Nach dem Abkühlen verstaust du es mit der Kappe. Du wählst die Farbe.',p=['Heizplatten rund 6,2 × 1,3 cm','13 × 3 × 3,2 cm','Betrieb am USB-Kabel, ohne Akku','Lieferumfang: 1 Mini-Glätteisen']),
901:dict(w={'Farbe':{'Schwarz EU':'Schwarz'}},p=['Vibration und Wärmefunktion','Fernbedienung am Kabel','Betrieb über Netzteil mit EU-Stecker','Lieferumfang: Gurt, Netzteil, Fernbedienung und Anleitung']),
927:dict(p=['600 W, 220 V, Schutz gegen Trockenlaufen','36 × 20,2 × 13,6 cm, Topf 7 cm tief','Kochen, Dämpfen, Braten und Schmoren','Lieferumfang: 1 Kochtopf, EU-Stecker'],t='Elektrischer Mini-Kochtopf mit Deckel, 600 W, weiss'),
932:dict(e='In diesem kleinen Täschchen mit Reissverschluss und durchsichtigem Fenster bewahrt dein Kind kleine Sachen auf und sieht gleich, was drin ist. Du wählst zwischen vier Mustern. Wegen Band und Kleinteilen nicht für Kinder unter 3 Jahren.'),
998:dict(w={'Modell':{'A':'LOVE','B':'Happy Birthday','C':'Rentier'}}),
1018:dict(e='An dieser zarten Kette sitzt ein kleiner, runder Anhänger in Rollenform. Sie liegt nah am Schlüsselbein und passt zu Shirt oder Bluse. Du wählst Silber- oder Goldfarbe.',p=['Aus Titanstahl','Kleiner Anhänger in Rollenform','Silberfarben oder goldfarben','Lieferumfang: 1 Halskette'],w={'Modell':{'Modell 1':'Silberfarben','Modell 2':'Goldfarben'}}),
1064:dict(b=4),
1078:dict(e='Dieses flache Wärmekissen erhitzt du kurz in der Mikrowelle und hältst es dann in den Händen oder an den Bauch. Halte dich genau an die Zeit in der Anleitung, rund drei Minuten, und prüfe die Temperatur, bevor du es auflegst.',p=['Erwärmen in der Mikrowelle','Hält die Wärme bis zu mehreren Stunden','Ovale, flache Form','Lieferumfang: 1 Wärmekissen']),
1109:dict(e='Dieser kleine Aufsatz im Katzendesign wird zwischen Ladekabel und Handy gesteckt. Er unterbricht den Strom, sobald der Akku voll ist. Du wählst die Farbe.',p=['Anschluss USB-C','Schaltet bei vollem Akku ab','Rund 50 g','Lieferumfang: 1 Lade-Stopper'],w={'Farbe':{'Gelb und Weiss':'Gelb','Creme':'Weiss-Gelb'}}),
1199:dict(p=['Vier Räder, Rücklauf automatisch','Stahl und Kunststoff, bis 120 kg','Seitliche Griffe','Lieferumfang: 1 Bauchroller, ohne Kniepolster'])}
Q={};BI=[]
for n,q in N.items():
    if n in ENT:continue
    o={k:v for k,v in O.get(n,{}).items() if v is not None or k=='b'};r={'t':o.get('t') or q['t']}
    if q.get('e') or o.get('e'):r['e']=glatt(o.get('e') or q['e']);r['p']=[glatt(x) for x in (o.get('p') or q['p'])]
    w=o.get('w') or q.get('w')
    if w=='maske':w={'Ausführung':{v:maske(v) for v in D[n]['opt'][0][1] if maske(v)}}
    if w:r['w']=w
    k=KAT.get(str(n))
    if k:
        if k['s']:r['s']=k['s']
        if k['g']:r['g']=k['g']
    Q[q['h']]=r;b=o['b'] if 'b' in o else q.get('b')
    if b:BI.append(f"{q['h']}:{b}")
S=re.compile(r'(?i)\blaut\b|wirken wie|datenblatt|lieferant|vermutlich|nicht sichtbar')
for h,r in Q.items():
    s=r.get('e','')+' '.join(r.get('p',[]))
    if S.search(s):print('REST',h,s[:260])
    for op,W in r.get('w',{}).items():
        if len(set(W.values()))!=len(W):print('doppelt',h,op)
json.dump(Q,open(B+'h23_q.json','w'),ensure_ascii=False);json.dump(BI,open(B+'h23_b.json','w'));json.dump([[N[n]['h'],t] for n,t in ENT.items()],open(B+'marke_entwurf86.json','w'));print(len(Q),'Bilder',len(BI),'Entwurf',len(ENT),'mit Text',sum(1 for r in Q.values() if r.get('e')))
