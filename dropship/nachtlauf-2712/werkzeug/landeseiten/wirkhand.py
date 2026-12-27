import json,re,runpy,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):G=runpy.run_path('wirkfix.py')
T,H=G['T'],G['H']
A="Nicht direkt ins Licht schauen, Augen während der Anwendung geschlossen halten"
S="Nicht verwenden bei Herzschrittmacher, Metallimplantaten oder in der Schwangerschaft"
E={
1:("Elektrische Bürste, die beim Kämmen die Kopfhaut sanft massiert. Dazu leuchten rotes oder blaues Licht.",["Zwei Lichtfarben zur Auswahl","Massage in mehreren Stufen","Kabellos in der Hand zu halten"]),
2:("Massageroller mit zwei Kugeln, die links und rechts über die Wange gleiten. Du rollst ihn ohne Strom von der Kinnmitte nach aussen.",["Zwei drehbare Kugeln","Ohne Strom und Batterien","Klein genug für das Reisenecessaire"]),
9:("Kleines Gerät mit Unterdruck, das die Haut auf der Nase und am Kinn absaugt. Eine Wärme- und eine Kältefunktion ergänzen die Reinigung.",["Absaugen mit Vakuum","Wärme- und Kältefunktion","Farbe: Weiss"]),
10:("Flexible schwarze Matte mit vielen roten und infraroten LED. Du legst sie um Rücken, Bauch oder Schultern.",["Leistung 40 W","Rotes und infrarotes Licht","Einheitsgrösse, Farbe Schwarz"]),
11:("Set mit Gel-Nagellacken in Glitzerfarben. Die Farbe wird aufgetragen und unter einer UV- oder LED-Lampe ausgehärtet.",["Verschiedene Farbzusammenstellungen, das Foto wechselt mit der Auswahl","Härtet unter UV- oder LED-Licht aus","Eine Nagellampe ist nicht dabei"]),
12:("Gel-Nagellack mit zartem Perlmutt-Schimmer. Die Farbe härtet unter einer UV- oder LED-Lampe aus.",["Viele Farbtöne, das Foto wechselt mit der Auswahl","Härtet unter UV- oder LED-Licht aus","Eine Nagellampe ist nicht dabei"]),
17:("Kleines elektrisches Gerät für die Gesichtspflege zu Hause. Es leuchtet farbig, während du es über die Haut führst.",["Farbiges LED-Licht","Weisses, handliches Gehäuse",A]),
18:("Handgerät mit sieben Lichtfarben für die Gesichtspflege zu Hause oder unterwegs. Der Akku ist eingebaut.",["Sieben Lichtfarben","Kabellos dank Akku","Spritzwassergeschützt nach IPX3",A]),
20:("Fäustling mit Wärme und rotem Licht: Du steckst die Hand hinein und schliesst den Reissverschluss.",["80 rote LED im Inneren","Per USB aufladbar, danach kabellos","Anleitung auf Deutsch und Englisch"]),
23:("Kleine UV-Lampe in U-Form für Gelnägel. Du steckst sie per USB an und stellst sie über die Finger.",["Weiss oder Schwarz","Anschluss per USB","Leicht und für unterwegs geeignet"]),
24:("UV- und LED-Lampe zum Aushärten von Gel-Nagellack. Die ganze Hand hat darin Platz.",["Leistung 90 W, 42 LED-Perlen","Timer","Mit EU-Stecker","Farbe: Weiss"]),
25:("Nagellampe mit Akku, die auch ohne Steckdose läuft. Sie härtet UV- und LED-Gele aus.",["Leistung 96 W, 42 LED-Perlen","Akku mit 15 600 mAh","Farbverlauf in Gold oder Blau, EU-Stecker"]),
26:("Grosse Nagellampe zum Aushärten von Gel-Nagellack für Hände und Füsse.",["Leistung 180 W, 57 LED-Perlen","Härtet UV- und LED-Gele aus","Einzeln oder im Doppelpack"]),
27:("Nageltrockner M8 mit zwei Lichtarten für UV- und LED-Gele. Hände und Füsse passen hinein.",["Leistung 96 W, 48 LED-Perlen","Wellenlängen 365 und 395 bis 405 nm","Mit EU-Stecker"]),
28:("Leichte Gesichtsmaske mit farbigem LED-Licht für die Hautpflege zu Hause. Sie läuft mit Akku und braucht kein Kabel im Gesicht.",["Modell SP-1102B mit 90 LED","Kabellos","" + A]),
29:("Gesichtsmaske aus Silikon mit LED-Licht für die Hautpflege zu Hause. Sie liegt weich an und wird mit einem Band gehalten.",["Farben: Schwarz oder Kaffeebraun","Weiches Silikon",A]),
30:("Weiche Gesichtsmaske aus Silikon mit rotem LED-Licht für die Hautpflege zu Hause.",["Biegsames Silikon, passt sich dem Gesicht an","Einfache Bedienung",A]),
31:("LED-Maske mit abnehmbarem Teil für den Hals. Du wählst aus sieben Lichtfarben.",["Für Gesicht und Hals","Sieben Lichtfarben","Mit EU-Stecker",A]),
32:("Weiche LED-Maske aus Silikon, die Gesicht und Hals bedeckt. Das Licht lässt sich in vier Stufen einstellen.",["Vier Helligkeitsstufen","Biegsames Silikon",A]),
33:("LED-Maske für den Hals mit rotem und blauem Licht. Sie wird wie ein Schal umgelegt.",["Rotes und blaues LED-Licht","Mehrere Ausführungen, das Foto wechselt mit der Auswahl",A]),
34:("Silikonmaske mit LED-Licht für die Hautpflege zu Hause. Die Helligkeit stellst du am Gerät oder per App ein.",["Vier Helligkeitsstufen","Steuerung auch per App",A]),
35:("LED-Maske aus weichem Silikon, je nach Ausführung mit Teil für den Hals. Den Strom liefert ein USB-Anschluss.",["Drei Helligkeitsstufen","Anschluss per USB","Einzeln oder als Set",A]),
36:("Nagelgerät SUN998, das zwei Aufgaben übernimmt: Es härtet Gel-Nagellack aus und saugt beim Feilen den Staub ab.",["UV- und LED-Licht","Eingebaute Staubabsaugung","Für zu Hause und das Nagelstudio"]),
37:("Lockeres Langarmhemd für den Sommer aus elastischem, knitterarmem Stoff.",["Material: Polyester mit Stretch","Trocknet schnell, kaum bügeln","Grössen S bis 4XL"]),
38:("LED-Maske fürs Gesicht mit zusätzlichem Teil für den Hals. Sie wird per USB aufgeladen und läuft dann kabellos.",["Mit Halsteil, je nach Ausführung","Aufladbar per USB",A]),
39:("Leichtes Sommerhemd mit bequemem Schnitt aus knitterarmem Stoff.",["Bügelarm und pflegeleicht","Weiss oder Schwarz","Grössen M bis 2XL"]),
41:("Handgerät mit Radiofrequenz für die Gesichtspflege zu Hause.",["Handliche Stabform","Einfache Bedienung mit wenigen Tasten",S]),
43:("Kleines Mikrostrom-Gerät von Uutone für die Gesichtsmassage. Es liegt gut in der Hand und hat einen Akku.",["Mikrostrom-Massage","Kabellos","Einzeln oder im Mehrfachpack",S]),
46:("Sportliches Polo-Shirt aus pflegeleichtem Stoff, der wenig knittert und schnell trocknet.",["Hoher Polyesteranteil","Viele Farben","Grössen S bis 4XL"]),
47:("UV-Lampe zum Aushärten von Gel-Nagellack mit digitaler Anzeige der Restzeit.",["Schwarz oder Weiss","Für UV- und LED-Gele","Platz für die ganze Hand"]),
48:("Massagegerät für Hals und Gesicht mit Vibration, Wärme und drei Lichtfarben.",["Vier Modi, drei Stufen","Aufladbar per USB","Lieferumfang: Gerät, Kabel und Anleitung"]),
49:("Hochfrequenz-Stab für die Gesichtspflege zu Hause mit vier wechselbaren Glas-Aufsätzen, vom Kamm bis zur Pilzform.",["Vier Aufsätze aus Glas","Stufenlos regelbar",S]),
53:("Kabelloses Handgerät mit Radiofrequenz für die Gesichtspflege zu Hause.",["Akku mit 2 200 mAh","Wasserdicht nach IPX5","5 × 5 × 18,5 cm gross",S]),
54:("Weiche LED-Maske mit zusätzlicher Vibration für die Hautpflege zu Hause.",["Vier Stufen","Mit Vibration","Biegsames Material",A]),
55:("LED-Maske aus Silikon mit sieben Lichtfarben. Du wählst sie einlagig oder doppellagig.",["Sieben Lichtfarben","Kabellos dank Akku","Weiches Silikon",A]),
56:("Biegsame LED-Maske mit Wabenmuster für die Hautpflege zu Hause.",["Schwarz, Grau oder Grün, je mit Gold","Vier Helligkeitsstufen",A]),
57:("Handliches Gesichtsgerät, das farbiges Licht mit Mikrostrom verbindet.",["Farblicht und Mikrostrom","Ausführungen mit und ohne Elektroden",S]),
58:("Festes Nagelgel in einer Palette mit zwölf Farben. Es wird aufgetragen und unter einer UV- oder LED-Lampe ausgehärtet.",["Zwölf Farben zu je 3 g","Handliche Palette, 15,5 × 12 cm","Mehrere Farbzusammenstellungen"]),
59:("Hemd mit klassischem Kragen und langem Arm, das nach dem Waschen fast glatt bleibt.",["Knitterarmer Stoff","Mehrere Farben und Streifen, das Foto wechselt mit der Auswahl","Fällt eher klein aus: im Zweifel eine Grösse grösser wählen"]),
60:("Set mit Nagelpuder für Dip-Nägel zu Hause. Die Farben passen jeweils zueinander.",["Vier Farbwelten: Rot, Blau, Kaffeebraun und Rosa-Grau","Inhalt 17 g","Komplett in einer Box"]),
61:("LED-Maske mit Touch-Bedienung und Akku für die Hautpflege zu Hause.",["Mehrere Lichtfarben","Aufladbar per USB, Kabel liegt bei","Farben: Weiss oder Schwarz",A]),
62:("Runde Leuchte mit weichem, gleichmässigem Licht für Nachttisch, Schreibtisch oder Regal.",["Schlichtes, modernes Design","Steht auf einem eigenen Fuss","Betrieb mit 12-Volt-Netzteil"]),
63:("Klappbares LED-Lichtgerät zum Hinstellen. Du legst dich darunter oder setzt dich davor.",["Sieben Lichtfarben","Anschluss 100 bis 240 V","Zusammenklappbar",A]),
64:("Handliches Pflegegerät mit mehreren Lichtmodi, das die tägliche Gesichtsreinigung ergänzt.",["Silber oder Rosa","Ladezeit rund 3 Stunden","Modell 2149",A]),
66:("Handgerät mit LED-Licht, das die tägliche Reinigung und Pflege des Gesichts ergänzt.",["Sieben Stufen","Drei Pflegefunktionen in einem Gerät",A]),
67:("Handgerät mit blauem und rotem Licht für kleine Stellen im Gesicht. Zum Laden stellst du es auf die Station.",["24 blaue und 12 rote LED","Kopf um 70 Grad schwenkbar","Kabelloses Laden auf der Station","Leuchtet nur bei Kontakt mit der Haut"]),
68:("LED-Panel mit rotem, blauem und mehrfarbigem Licht zum Hinstellen oder Halten.",["Drei Modelle, das Foto wechselt mit der Auswahl","Fünf bis acht Stufen","Anschluss ans Stromnetz",A]),
69:("Leichtes Gesichtsschild mit rotem, gelbem und blauem LED-Licht. Es wird wie eine Brille aufgesetzt.",["Drei Lichtfarben","Bedienung per Touch",A]),
70:("Durchsichtiges Gesichtsschild mit rotem, blauem und orangem LED-Licht. Es läuft mit Akku und ohne Kabel.",["Drei Lichtfarben","Aufladbar, Kabel liegt bei","Weicher Halt aus Silikon",A]),
71:("Grosses Set für Gelnägel zu Hause mit UV-Lampe, Farben und Zubehör. Welche Teile dabei sind, siehst du auf dem Foto der gewählten Ausführung.",["Sechs Zusammenstellungen","Mit UV-Lampe","Ein guter Start für Einsteigerinnen"]),
72:("LED-Gesichtsmaske mit Kabel-Fernbedienung für die Hautpflege zu Hause.",["Weiss oder Gold, mit oder ohne Box","Bedienung über die Fernbedienung",A]),
73:("LED-Gesichtsmaske mit sieben Lichtfarben und einstellbarer Helligkeit.",["Sieben Lichtfarben","Helligkeit in Stufen","Kabellos",A]),
75:("Schmales Massagegerät fürs Gesicht mit Anzeige. Es wird per USB geladen und passt in jedes Necessaire.",["17,8 × 5 × 3,9 cm","Grün, Rosa oder Weiss","Aufladen per USB"]),
76:("Handgerät fürs Gesicht mit Vibration, Wärme und Mikrostrom. Nach Gebrauch steht es im eigenen Ständer.",["Akku für rund 80 Minuten","Ladezeit rund 3 Stunden","Mit Ständer und USB-Kabel",S]),
77:("Durchsichtiges Gesichtsschild mit LED-Licht zum Aufsetzen, kabellos und leicht.",["Mehrere Ausführungen, das Foto wechselt mit der Auswahl","20,7 × 12 × 22,7 cm","Aufladbar per USB",A]),
78:("Weiche Bandage, die um Kinn und Kopf gelegt und mit Klett geschlossen wird. Viele tragen sie zu Hause beim Entspannen.",["Einheitsgrösse mit Klettverschluss","Zwei Rosatöne","Einzeln oder im Doppelpack"]),
79:("Kurzarmhemd aus schnell trocknendem Stoff, der wenig knittert.",["100 % Polyester","Sechs Farben, slim geschnitten","Grössen M bis 6XL"]),
80:("Kleines EMS-Gerät für die Partie um Kinn und Wangen. Es wird aufgelegt und arbeitet mit sanften Stromimpulsen.",["Mehrere Ausführungen, auch Ersatz-Pads","Aufliegende Pads aus Silikon",S]),
82:("Weisse UV-Lampe zum Aushärten von Gel-Nagellack. Dank Sensor schaltet sie sich ein, sobald die Hand darin liegt.",["45 LED-Perlen","Automatik mit Sensor","23,5 × 21,5 × 10,9 cm"]),
83:("Schmales Massagegerät mit Licht für die Augenpartie. Es ist kaum länger als ein Stift.",["14 cm lang, rund 45 g leicht","Kabellos, Ladezeit rund 3 Stunden","Rosa, Violett oder Silber"]),
84:("Gesichtsgerät, das Ionen, LED-Licht und Mikrostrom verbindet. Eine Kühlfunktion gehört dazu.",["Rotes und blaues Licht","Kühlfunktion",S]),
85:("Kompakte LED-Lampe mit rotem und infrarotem Licht. Die äusseren LED und das Licht in der Mitte schaltest du getrennt.",["Zwölf LED mit 630, 660 und 850 nm","19,4 × 19,4 × 7 cm, weisses Gehäuse",A]),
86:("LED-Gesichtsmaske mit 330 LED und sieben Lichtfarben. Helligkeit und Zeit stellst du selbst ein.",["Zehn Helligkeitsstufen","Timer von 5 bis 30 Minuten","Mit EU-Stecker",A]),
87:("Gesichtsgerät mit Wärme, rotem LED-Licht und sanften Stromimpulsen. Ein Pflegegel liegt bei.",["Drei Stufen","Lieferumfang: Gerät und Pflegegel",S]),
88:("Leichtes LED-Gesichtsschild zum Aufsetzen mit zusätzlicher Vibration.",["Drei oder sieben Lichtfarben, je nach Ausführung","Silber-Weiss oder Roségold","Anschluss per USB, Tasche liegt bei",A]),
89:("Silberfarbene LED-Maske mit rotem und blauem Licht. Der Akku ist eingebaut, darum stört kein Kabel.",["Rotes und blaues Licht","Lieferumfang: Maske, USB-Kabel und Anleitung",A]),
90:("Nagellampe mit Akku, die überall funktioniert. Sie härtet UV- und LED-Gele aus.",["Akku mit 6 000 mAh","28 LED mit 365 und 405 nm","Kabellos"]),
91:("Kurze Yoga-Hose mit eingebauter Mikrostrom-Massage. Das kleine Steuergerät wird aussen angesteckt.",["Aufladbar, mit Timer","Einheitsgrösse, dehnbar","Auch mit Heizfunktion erhältlich",S]),
92:("Gerät zum Auflegen auf Hals und Gesicht mit Vibration und sieben Lichtfarben.",["Sieben Lichtfarben","Mit Vibration","Einzeln oder im Doppelpack",A]),
94:("Massage-Kamm mit weichen Silikonspitzen, Vibration und rotem Licht für die Kopfhaut.",["Drei Stufen","Anwendung 5 bis 10 Minuten","Schwarz oder Weiss, Laden per USB"]),
95:("Pinkes Gesichtsgerät mit rotem und blauem Licht und Mikrostrom für die Pflege zu Hause.",["Rotes und blaues Licht","Handlich und leicht",S]),
96:("LED-Gesichtsmaske aus Silikon mit 328 LED und vier Modi. Der Akku sitzt in der kleinen Fernbedienung.",["Akku für 1 bis 1,5 Stunden","Ladezeit rund 3,5 Stunden","Weiches Silikon",A]),
97:("Kabelloses Gesichtsgerät mit Farblicht und Wärme für die Pflege zu Hause.",["Farbiges LED-Licht","Mit Wärmefunktion","Akku mit 2 200 mAh, Laden per USB"]),
99:("Biegsame LED-Maske aus Silikon mit Wabenmuster für die Gesichtspflege zu Hause.",["Weiches Silikon mit Kopfband","Lieferumfang: Maske, Kabel und Anleitung",A])}
Q={}
for i,t in T.items():
    if i not in E:print('ohne Text',i);continue
    e,p=E[i];Q[H[i]]={'t':t,'e':e,'p':[x for x in p if x],'ohne_tab':0}
bad=re.compile(r'(?i)therap|verjüng|falten(?!muster)|straff|akne|kollagen|heil|schmerz|ß')
for h,q in Q.items():
    s=q['t']+' '+q['e']+' '+' '.join(q['p'])
    if bad.search(s):print('PRUEFEN',h,bad.search(s).group(0))
    if len(q['t'])>70:print('lang',q['t'])
json.dump(Q,open('wirkhand.json','w'),ensure_ascii=False);print(len(Q))
# Auswahl
W={17:{'Modell':{'Englisches Handbuch':'Mit englischer Anleitung'}},24:{'Farbe':{'Weiss-EU':'Weiss, EU-Stecker'}},25:{'Farbe':{'Farbverlauf Gold-EU':'Farbverlauf Gold, EU-Stecker','Farbverlauf Blau-EU':'Farbverlauf Blau, EU-Stecker'}},26:{'Farbe':{'Weiss':'1 Stück, weiss','Weiss x2pack':'2 Stück, weiss'}},27:{'Farbe':{'Rotlicht Nagellampe-EU':'Mit EU-Stecker'}},
33:{'Ausführung':{'Halscontroller':'Halsmaske mit Steuergerät','Maskenhalscontroller':'Gesicht und Hals mit Steuergerät','Modell 2309':'Gesichtsmaske, Waben','Modell 2303':'Gesichtsmaske, Ornamente','2309Set':'Set Gesicht und Hals, Waben','2303Set':'Set Gesicht und Hals, Ornamente'}},
35:{'Farbe':{'Braun-USB':'Braun','Weissgrün-USB':'Weiss-Grün','Grün Set-USB':'Set, grün','Braun Set-USB':'Set, braun'}},38:{'Farbe':{'Weiss Set':'Weiss, Set mit Halsteil','Maske Ohne Box':'Nur Maske, ohne Box'}},
57:{'Ausführung':{'MRY22020 Elektrodenlos':'Ohne Elektroden','MRY22020SEMS Elektrode · Silber':'Mit Elektroden, silber','MRY22020SEMS Elektrode · Gold':'Mit Elektroden, gold','MRY22021SEMS Elektrode · Silber':'Modell 22021, silber','MRY22021SEMS Elektrode · Gold':'Modell 22021, gold'}},
68:{'Farbe':{'D1 Kleine Reihe Hell':'Modell D1, klein','D2 Kleine Reihe Hell':'Modell D2, klein','X2 Grosses Display Hell':'Modell X2, gross','X3 Grosses Display Hell':'Modell X3, gross'}},
71:{'Modell':{'1':'Set 1, ohne Lampe','2':'Set 2, mit Lampe','3':'Set 3, mit Lampe und mehr Farben','4':'Set 4, mit Lampe und mehr Farben','5':'Set 5, mit Lampe und mehr Farben','6':'Set 6, mit Lampe und mehr Farben'}},
72:{'Farbe':{'Weiss Fernbedienung Box':'Weiss, Fernbedienung, mit Box','Weiss Fernbedienung Ohne Box':'Weiss, Fernbedienung, ohne Box'}},
77:{'Modell':{'Silber Ohne Logo':'Silber, ohne Aufdruck','Siebenfarbiges Muster':'Gemustert, 7 Lichtfarben','Siebenfarbiges Licht':'Glatt, 7 Lichtfarben','3 Farben Kabellos':'Transparent, 3 Lichtfarben','K3 Weiss':'Halsgerät K3, weiss','K3 Weiss und Siebenfarbiges Licht':'Halsgerät K3 und Maske im Set','Silber Mit Logo':'Silber, 3 Lichtfarben'}},
80:{'Farbe':{'Replace silicone-A pair':'Nur Ersatz-Pads, 1 Paar','Replace silicone-Two pair':'Nur Ersatz-Pads, 2 Paar','Weiss-235x65x15 mm':'Gerät weiss, 23,5 × 6,5 cm','Grau-245x160x60 mm':'Gerät grau, in Box'}},
86:{'Farbe':{'Mit Originalverpackung, EU':'1 Stück, mit Verpackung','Ohne Originalverpackung, EU':'1 Stück, ohne Verpackung','Mit Originalverpackung 2 Stk., EU':'2 Stück, mit Verpackung','Mit Originalverpackung 3 Stk., EU':'3 Stück, mit Verpackung','Ohne Originalverpackung 2 Stk., EU':'2 Stück, ohne Verpackung','Ohne Originalverpackung 3 Stk., EU':'3 Stück, ohne Verpackung'}},
88:{'Leistung':{'3.Farben':'3 Lichtfarben','7.Farben':'7 Lichtfarben'}},91:{'Farbe':{'Yoga Hose Console':'Hose mit Steuergerät','Yoga pants heating zone 4':'Hose mit Steuergerät und 4 Heizzonen'}},92:{'Menge':{'1 Stk.':'1 Stück','2 Stk.':'2 Stück'}}}
for i,w in W.items():Q[H[i]]['w']=w
Q[H[71]].update(t="Set für Gelnägel mit Farben und Zubehör, mit oder ohne Lampe",e="Grosses Set für Gelnägel zu Hause mit Gel-Farben, Feilen, Pinsel und weiterem Zubehör. Welche Teile dabei sind, zeigt das Foto der gewählten Ausführung.",p=["Set 1 ohne Lampe, Set 2 bis 6 mit rosa UV-Lampe","Set 3 bis 6 mit besonders vielen Farben","Ein guter Start für Einsteigerinnen"])
Q[H[68]].update(t="LED-Panel mit rotem, gelbem und blauem Licht, vier Modelle",p=["Vier Modelle in zwei Grössen, das Foto wechselt mit der Auswahl","Mit Standfuss auf der Rückseite",A])
Q[H[68]]['e']="LED-Panel mit rotem, gelbem und blauem Licht zum Hinstellen auf Tisch oder Kommode."
Q[H[33]].update(t="LED-Maske für Hals und Gesicht, einzeln oder im Set",e="Biegsame schwarze LED-Masken mit goldenem Muster. Du wählst nur den Teil für den Hals, nur das Gesicht oder beide zusammen.",p=["Rotes und blaues LED-Licht","Muster: Waben oder Ornamente",A])
Q[H[77]].update(t="LED-Gesichtsschild zum Aufsetzen, 3 oder 7 Lichtfarben")
for h,q in Q.items():
    if len(q['t'])>70:print('lang',len(q['t']),q['t'])
json.dump(Q,open('wirkhand.json','w'),ensure_ascii=False);print('mit Auswahl',len(W))
