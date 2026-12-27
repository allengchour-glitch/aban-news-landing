import json,re
A=json.load(open('drohnen_a.json',encoding='utf8'))
K=lambda *a:dict(a)
MP={'0.3MP':'0,3-MP-Kamera','2.0MP':'2-MP-Kamera'}
T={ # i: (Titel, {Option:{alt:neu}}, {Option alt:Option neu}, Text p, Liste l)
0:('Faltbare Mini-Drohne, Kamera wählbar bis 4K-Dual',{'Modell':K(('Modell A','Ohne Kamera, im Karton'),('Modell B','1080p-Kamera, im Karton'),('Modell C','4K-Kamera, im Karton'),('Modell D','4K-Dual-Kamera, im Karton'),('Modell E','1080p-Kamera, mit Tasche'),('Modell F','4K-Kamera, mit Tasche'),('Modell G','4K-Dual-Kamera, mit Tasche'))},{'Modell':'Ausführung'}),
1:('Faltbare Drohne, mit oder ohne Kamera',{'Modell':K(('4k Einzelkamera','4K-Kamera'),('4K Doppelkamera Doppelelektro','4K-Dual-Kamera, 2 Akkus'),('4k Doppelkamera','4K-Dual-Kamera'))},{'Modell':'Kamera'}),
2:('Drohne mit HD-Kamera und Bildschirm-Fernbedienung',{'Ausführung':K(('Elektro Version','1 Akku'),('Zweite Elektro Version','2 Akkus'),('Dreistufige Version','3 Akkus'))},{'Ausführung':'Akkus'}),
3:('Mini-Drohne mit 720p-Kamera, per Handy gesteuert',{},{}),
4:('Faltbare Drohne mit WLAN-Kamera',{'Modell':K(('200 W','2-MP-Kamera'),('30 W','0,3-MP-Kamera'),('200W Weitwinkelobjektiv','2-MP-Weitwinkelkamera'))},{'Modell':'Kamera'}),
5:('E99 Pro2 Falt-Drohne, Kamera wählbar',{'Farbe':K(*[(f'{n}Stil',v) for n,v in enumerate(['Schwarz, 0,3-MP-Kamera','Grau, 0,3-MP-Kamera','Schwarz, 2-MP-Kamera','Grau, 2-MP-Kamera','Schwarz, 5-MP-Kamera','Grau, 5-MP-Kamera','Schwarz, 4K-Kamera','Grau, 4K-Kamera','Schwarz, 4K-Dual-Kamera','Grau, 4K-Dual-Kamera'],1)])},{'Farbe':'Ausführung'}),
6:('Faltbare Drohne, 720p oder 1080p',{'Modell':K(('720P','720p-Kamera'),('1080P','1080p-Kamera'))},{'Modell':'Kamera'},['Eine faltbare Drohne mit Kamera. Ein Sensor an der Unterseite hilft ihr, ruhig an einer Stelle zu schweben. Fotos kannst du mit einer Handbewegung auslösen.'],['40 × 30 × 6 cm, ausgeklappt','Kamera mit 720p oder 1080p','Steuerung mit Fernbedienung, Bild aufs Handy']),
7:('Faltbare Mini-Drohne in Kugelform, ohne Kamera',{},{},['Zusammengeklappt ist diese kleine Drohne fast eine Kugel. Zum Fliegen klappst du die vier Arme aus. Sie hält ihre Flughöhe selbst, das macht den Einstieg leichter.','Diese Ausführung hat keine Kamera.'],['Gefaltet 8,5 × 8,5 × 8 cm, offen 18 × 18 × 9 cm','Flugzeit etwa 10 Minuten, Ladezeit etwa 30 Minuten','Reichweite bis 100 m laut Hersteller','Fernbedienung braucht 2 AA-Batterien (nicht dabei)']),
8:('Quadrocopter 28 cm, mit oder ohne Kamera',{'Modell':K(('Standardversion','Standard'),('Pixelhöhe','Mit Kamera und Höhenhaltung'),('Feste Höhe','Mit Höhenhaltung'))},{'Modell':'Ausführung'},['Ein Quadrocopter mit Schutzbügeln um die Propeller. Er dreht auf Knopfdruck einen Überschlag, startet und landet per Taste und findet mit einem Knopfdruck zurück.','Die Kamera gibt es nur in der Ausführung «Mit Kamera und Höhenhaltung».'],['28 × 28 × 12 cm','Ab 14 Jahren','Flugzeit etwa 25 Minuten, Ladezeit etwa 2 Stunden (Herstellerangabe)','Reichweite etwa 150 m','Fernbedienung braucht 4 AA-Batterien (nicht dabei)']),
9:('F69 Quadrocopter, mit oder ohne Kamera',{'Modell':K(('4k','4K-Kamera'),('480P','480p-Kamera'),('1080P','1080p-Kamera'),('Keine Luftaufnahmen','Ohne Kamera'))},{'Modell':'Kamera'}),
10:('Faltbare GPS-Drohne mit 4K-Kamera',{},{},['Diese Drohne kennt dank GPS ihren Startpunkt. Bei schwachem Akku, zu grosser Entfernung oder verlorener Verbindung fliegt sie laut Hersteller von selbst zurück.','Vorn sitzt eine 4K-Kamera, unten eine zweite mit 1080p.'],['Flugzeit etwa 25 Minuten, Ladezeit 1 bis 2 Stunden','Akku 7,4 V, 1800 mAh','Gehäuse aus ABS-Kunststoff','Rückkehr zum Startpunkt per Knopfdruck']),
11:('S26 Mini-Drohne, mit oder ohne Kamera',{'Farbe':K(*[(f'{f} {m}',f'{f}, {n}') for f in('Rot','Weiss','Schwarz') for m,n in(('0.3MP','0,3-MP-Kamera'),('2.0MP','2-MP-Kamera'),('ohne Kamera','ohne Kamera'))])},{'Farbe':'Ausführung'}),
12:('Micro-Drohne mit Fernbedienung',{},{}),
13:('3-in-1-Drohne: fliegt, fährt und schwimmt',{},{}),
14:('L103 Falt-Drohne mit Kamera',{'Farbe':K(('4K Weiss','Weiss, 4K-Kamera'),('Weiss','Weiss, 720p-Kamera'),('4K Schwarz','Schwarz, 4K-Kamera'),('Schwarz','Schwarz, 720p-Kamera'),('1080P Schwarz','Schwarz, 1080p-Kamera'),('1080P Weiss','Weiss, 1080p-Kamera'))},{'Farbe':'Ausführung'},['Die L103 lässt sich flach zusammenklappen. Ein Sensor an der Unterseite hält sie beim Filmen ruhig an der Stelle, das Bild siehst du live auf dem Handy.','Sie kann dir folgen, startet und landet per Taste und kommt auf Knopfdruck zurück.'],['Kamera mit 720p, 1080p oder 4K','Schwarz oder Weiss','LED-Lichter für die Dämmerung']),
15:('UFO-Mini-Drohne mit Handsteuerung',{},{}),
16:('Faltbarer Mini-Quadrocopter',{},{}),
17:('Mini-Drohne für Luft, Land und Wasser',{},{}),
18:('DM107S Falt-Drohne mit 4K-Dual-Kamera',{},{}),
19:('Faltbare Mini-Drohne mit Kamera und VR-Brille',{'Farbe':K(('Schwarz 2million','Schwarz, 2-MP-Kamera'),('Weiss 2million','Weiss, 2-MP-Kamera'),('Schwarz 5million','Schwarz, 5-MP-Kamera'),('Weiss 5million','Weiss, 5-MP-Kamera')),'Modell':K(('Offiziell','1 Akku'),('Doppelkraft','2 Akkus'),('Sanden','3 Akkus'))},{'Farbe':'Ausführung','Modell':'Akkus'}),
20:('Ferngesteuerter Flugsaurier oder Falke',{'Farbe':K(('Pterosaur','Flugsaurier'),('Falcon','Falke')),'Modell':K(('1 Batteriesatz','1 Akku'),('2 Batteriesatz','2 Akkus'),('3 Batteriesatz','3 Akkus'))},{'Farbe':'Figur','Modell':'Akkus'}),
21:('Mini-Drohne mit 6 Rotoren für drinnen',{},{}),
22:('X52 Quadrocopter mit Weitwinkel-Kamera',{},{}),
23:('Quadrocopter mit Fernbedienung, Blau oder Graffiti',{'Modell':K(('Modell 1','Blau'),('Modell 2','Graffiti, bunt'))},{'Modell':'Design'}),
24:('Mini-Drohne für Überschläge, 14,5 cm',{'Modell':K(('Halterung','Mit Halterung')),'Modell 2':K(('1 Batterie','1 Akku'),('2 Batterien','2 Akkus'))},{'Modell':'Ausführung','Modell 2':'Akkus'}),
25:('KY606D Falt-Drohne, mit oder ohne Kamera',{'Modell':K(('Keine Kamera','Ohne Kamera'),('640P','640p-Kamera'),('1080P','1080p-Kamera'),('4K','4K-Kamera'))},{'Modell':'Kamera'}),
26:('Quadrocopter mit Dual-Kamera',{'Modell':K(('1080P','1080p'),('720P','720p'))},{'Modell':'Kamera'}),
28:('Mini-Quadrocopter mit Schutzringen',{},{}),
29:('V8 Mini-Drohne mit Gestensteuerung',{'Modell':K(('A','Mit Kamera, 3 Steuerarten'),('B','Ohne Kamera, 2 Steuerarten'))},{'Modell':'Ausführung'}),
30:('Faltbare Mini-Drohne mit 8-MP-Kamera, 4 Akkus',{'Farbe':K(('4Schwarz','Schwarz'),('4Blau','Blau'))},{}),
31:('V4 Falt-Drohne mit 4K-Dual-Kamera',{},{}),
32:('Faltbare Mini-Drohne mit Schutzbügeln',{'Modell':K(('Rot','Orange, ohne Kamera'),('Streifen','Rot, 5-MP-Kamera'),('Klassik','Rot, 8-MP-Kamera'))},{'Modell':'Ausführung'},['Schmal zusammengeklappt passt diese Drohne in eine Hand. Die Bügel schützen die Propeller, wenn sie einmal anstösst. Sie hält ihre Flughöhe selbst.','Achte auf die Auswahl: Die orange Ausführung hat keine Kamera.'],['Orange ohne Kamera, Rot mit 5- oder 8-Megapixel-Kamera','Ab 14 Jahren','Dabei sind ein Akku und ein Ladegerät']),
33:('Faltbare Mini-Drohne, mit oder ohne Kamera',{'Modell':K(*[(f'{a} {b}',f'{c}, {d}') for a,c in(('Ohne Kamera','Ohne Kamera'),('720P Kamera','720p-Kamera'),('1080P Kamera','1080p-Kamera'),('4K Kamera','4K-Kamera')) for b,d in(('Farbkarton','im Karton'),('Aufbewahrungstasche','mit Tasche'))])},{'Modell':'Ausführung'}),
34:('Mini-Drohne im Koffer, mit Kamera',{'Farbe':K(('Titangrau 480P','Titangrau, 480p-Kamera'),('Titangrau 720P','Titangrau, 720p-Kamera'))},{'Farbe':'Ausführung'}),
35:('Fliegender Vogel mit Fernbedienung',{},{}),
36:('Schaumstoff-Flieger mit LED-Licht',{'Modell':K(('Grüner Griff','Grün, Fernbedienung'),('Blauer Griff','Blau, Fernbedienung'),('Grüner Schwerkraftsensor','Grün, Bewegungssteuerung'),('Blauer Schwerkraftsensor','Blau, Bewegungssteuerung'),('Verbesserter Grüner Griff','Grün, 2. Generation, Fernbedienung'),('Verbesserter Blauer Griff','Blau, 2. Generation, Fernbedienung')),'Ausführung':K(('Standard Einzelstrom','1 Akku'),('Doppelakku','2 Akkus'))},{'Modell':'Farbe und Steuerung','Ausführung':'Akkus'}),
37:('JJRC H43WH Falt-Drohne mit WLAN-Kamera',{},{}),
38:('JY018 Falt-Drohne mit WLAN-Kamera',{},{}),
40:('LS-MIN Falt-Mini-Drohne mit Kamera',{'Modell':K(('A','480p-Kamera, im Karton'),('B','4K-Kamera, im Karton'),('C','480p-Kamera, mit Tasche'),('D','4K-Kamera, mit Tasche'))},{'Modell':'Ausführung'}),
41:('Faltbare Mini-Drohne mit Kamera',{'Farbe':K(('Schwarz','Schwarz, 1 Akku'),('Schwarz 3electric','Schwarz, 3 Akkus')),'Modell':K(('Aufbewahrungstasche','Mit Tasche'),('Farbbox','Im Karton'))},{'Farbe':'Ausführung','Modell':'Verpackung','Modell 2':'Kamera'}),
42:('Quadrocopter mit WLAN-Kamera, 30 cm',{'Modell':K(('2 Modell','WLAN-Kamera, fest'),('1 Modell','WLAN-Kamera, elektrisch verstellbar'))},{'Modell':'Kamera'},['Ein Quadrocopter mit Landebügeln und Schutzbügeln um die Propeller. Das Kamerabild siehst du über WLAN auf dem Handy.','Es gibt ihn mit fester Kamera oder mit einer Kamera, deren Winkel du von der Fernbedienung aus verstellst.'],['30 × 30 × 10 cm','Flugzeit 20 bis 25 Minuten, Ladezeit etwa 90 Minuten','Reichweite etwa 150 m','Handyhalter, 4 Ersatzpropeller und Schutzbügel sind dabei','Fernbedienung braucht 4 AA-Batterien (nicht dabei)']),
43:('Quadrocopter mit HD-Kamera, ab 14 Jahren',{'Farbe':K(('Rote 4K Kamera','Rot, 4K-Kamera'),('Schwarze 200W','Schwarz, 2-MP-Kamera'),('Rote 30W','Rot, 0,3-MP-Kamera'),('Schwarze 30W','Schwarz, 0,3-MP-Kamera'),('Weisse 200W','Weiss, 2-MP-Kamera'),('Weisse 30W','Weiss, 0,3-MP-Kamera'),('Rote 200W','Rot, 2-MP-Kamera')),'Modell':K(('Zwei Batterien','2 Akkus'),('USB','1 Akku'))},{'Farbe':'Ausführung','Modell':'Akkus'},['Ein grosser Quadrocopter mit Landebügeln und abnehmbarer Kamera. Das Bild siehst du über WLAN auf dem Handy.'],['Kamera mit 0,3 oder 2 Megapixeln oder 4K','Rot, Schwarz oder Weiss','Ab 14 Jahren','Handyhalter, Schutzbügel und Ersatzpropeller sind dabei']),
44:('Quadrocopter mit 8- oder 16-MP-Kamera',{'Modell':K(('1600 W','16-MP-Kamera'),('800 W','8-MP-Kamera'))},{'Modell':'Kamera'},['Dieser Quadrocopter überträgt das Kamerabild über WLAN auf dein Handy. Er startet und landet auf Knopfdruck und kommt mit einem Knopfdruck zurück.'],['Kamera mit 8 oder 16 Megapixeln laut Hersteller','Drei Geschwindigkeiten','Schwarz oder Weiss, unter 30 cm gross']),
45:('Ferngesteuerter Adler mit LED-Licht',{'Ausführung':K(('Three Kanal','3-Kanal-Fernbedienung'),('Doppelkanal','2-Kanal-Fernbedienung'))},{}),
46:('Mini-Stunt-Drohne mit Fernbedienung',{},{}),
48:('Faltbare GPS-Drohne mit 1080p-Kamera',{},{}),
50:('GW168 Drohne mit Kamera, 33 cm',{},{}),
51:('LF606 Falt-Mini-Drohne mit 4K-Kamera',{},{}),
52:('Ferngesteuerter Vogel, 27 cm Spannweite',{},{}),
53:('H37 Falt-Mini-Drohne mit 0,3-MP-Kamera',{},{},['Flach wie ein Handy: Die H37 faltet ihre Arme ein und passt in die Hosentasche. Gesteuert wird sie über das Handy, das Kamerabild kommt per WLAN.','Die Kamera hat 0,3 Megapixel. Das reicht zum Spielen, für scharfe Fotos nicht.'],['Gefaltet 13,5 × 6,5 × 2,5 cm','Flugzeit 7 bis 8 Minuten, Ladezeit etwa 2 Stunden','Reichweite etwa 40 m','Dabei: Akku, 4 Ersatzpropeller, USB-Ladekabel, Schutzbeutel']),
54:('Mini-Drohne mit Handgelenk-Steuerung',{},{}),
55:('E58 Pro Falt-Drohne, 1080p bis 4K-Dual',{'Farbe':K(('1Stil','1080p-Kamera'),('2Stil','4K-Kamera'),('3Stil','4K-Dual-Kamera'))},{'Farbe':'Kamera'}),
56:('Faltbare Mini-Drohne mit 4K-Kamera',{'Farbe':K(('Schwarz 2','Nur Ersatzakku (ohne Drohne)'),('Schwarz','Drohne, Schwarz'))},{'Farbe':'Ausführung'},['Eine kleine Drohne mit Schutzbügeln, die ihre Flughöhe selbst hält. Das Kamerabild siehst du auf dem Handy.','Achte auf die Auswahl: «Nur Ersatzakku» ist ein einzelner Akku ohne Drohne.'],['Gefaltet 8 × 4 × 7 cm','Flugzeit etwa 15 Minuten, Akku 600 mAh','Reichweite etwa 150 m laut Hersteller','Dabei: Fernbedienung, Schutzbügel, Ersatzpropeller, USB-Ladekabel']),
57:('Faltbare Mini-Drohne, passt in die Fernbedienung',{},{}),
58:('Ventilator, Powerbank und Mini-Drohne in einem',{},{}),
59:('Flache Falt-Drohne mit 2-MP-Kamera',{'Farbe':K(('Tarnmuster','Camouflage'))},{}),
60:('Faltbare Drohne ZD5, ohne Kamera',{'Farbe':K(('Schwarz-Muster A','Schwarz'),('Weiss-Muster A','Weiss'),('Rot-Muster A','Rot'))},{},['Eine faltbare Drohne zum Üben und Fliegen, ohne Kamera. Sie liegt mit 29 cm ruhig in der Luft und lässt sich nach dem Flug flach zusammenklappen.'],['29 × 29 × 6 cm','Flugzeit 15 bis 16 Minuten, Ladezeit etwa 100 Minuten','Reichweite 100 bis 120 m','Akku 3,7 V, 1600 mAh, Laden per USB','Fernbedienung braucht 3 AA-Batterien (nicht dabei)']),
61:('Schaumstoff-Flieger mit bunten LED',{},{}),
62:('Faltbare Mini-Drohne, mit oder ohne Kamera',{'Farbe':K(*[(f'{k} {n} {s}' if k[0]!='N' else f'{k}-{n} {s}',f'{t}, {n} '+('Akku' if n==1 else 'Akkus')) for n in(1,2,3,4) for k,t,s in(('No aerial','Ohne Kamera, mit Tasche','set'),('No aerial package','Ohne Kamera, ohne Tasche','set'))],*[(f'{k}-{n} Set',f'{k}-Kamera, {n} '+('Akku' if n==1 else 'Akkus')) for n in(1,2,3,4) for k in('2K','4K')])},{'Farbe':'Ausführung'},['Eine kleine Falt-Drohne, die es mit 2K-Kamera, mit 4K-Kamera und ganz ohne Kamera gibt. Mit Kamera siehst du das Bild live auf dem Handy, dafür ist die Halterung an der Fernbedienung.','Du wählst auch, wie viele Akkus dabei sind: ein bis vier.'],['Ab 14 Jahren','Aufbewahrungstasche dabei, ausser bei «ohne Tasche»','Laden per USB','Dabei: Fernbedienung, Ersatzpropeller, Schutzbügel']),
63:('GPS-Drohne mit 4K-Kamera, bürstenlos',{},{'Ausführung':'Akkus'}),
64:('S608 GPS-Drohne mit Dual-Kamera',{'Farbe':K(('A · Orange','608S, Orange'),('A · Schwarz','608S, Schwarz'),('A · Grau','608S, Grau'),('608pRO · Schwarz','608 Pro, Schwarz'),('608pRO · Grau','608 Pro, Grau'),('608pRO · Orange','608 Pro, Orange'))},{'Farbe':'Ausführung'}),
65:('X2000 GPS-Drohne mit Gimbal und 4K-Kamera',{'Farbe':K(('Original1Batterie','Original, 1 Akku'))},{'Farbe':'Ausführung'}),
66:('SG107 Drohne mit 4K-Kamera',{'Farbe':K(('4K Dualkamera Farbbox','4K-Dual-Kamera'),('4K Einzelkamera Farbbox','4K-Kamera'))},{'Farbe':'Kamera'}),
67:('GPS-Drohne mit Follow-Me',{'Farbe':K(*[(f'{a}-{f}',f'{f}, {b}-Kamera') for a,b in(('4K','4K'),('1080P','1080p')) for f in('Schwarz','Rot','Weiss')])},{'Farbe':'Ausführung'}),
68:('Faltbare GPS-Drohne mit 1080p-Kamera',{},{}),
69:('Quadrocopter mit 1080p-Weitwinkelkamera',{},{}),
70:('Mini-Drohne mit LED-Licht, mit oder ohne Kamera',{'Modell':K(('Einzelleistung','1 Akku'),('Doppelbatterie','2 Akkus'),('Sanden','3 Akkus')),'Ausführung':K(('Standardversion','Ohne Kamera'),('480p','480p-Kamera'),('720p','720p-Kamera'))},{'Modell':'Akkus','Ausführung':'Kamera'}),
71:('Mini-Drohne, passt in die Fernbedienung',{'Modell':K(('Modell 1','Ohne Kamera, mit Tasche'),('Modell 2','1080p-Kamera, mit Tasche'),('Modell 3','4K-Kamera, mit Tasche'),('Modell 4','Ohne Kamera, im Karton'),('Modell 5','1080p-Kamera, im Karton'),('Modell 6','4K-Kamera, im Karton'),('Modell 7','1080p-Kamera, mit Tasche, 2 Akkus'))},{'Modell':'Ausführung'},['Die kleinste Garage der Welt: Diese Mini-Drohne faltet sich zusammen und verschwindet in ihrer eigenen Fernbedienung. So geht unterwegs nichts verloren.'],['Gefaltet 6 × 7,5 × 3 cm, offen 10 × 10 × 3 cm','Ohne Kamera, mit 1080p oder mit 4K','Im Karton oder mit Tragetasche','Fernbedienung ist dabei']),
72:('SG108 GPS-Drohne mit 4K-Kamera',{'Modell':K(('Einzelversion','1 Akku'),('Doppelte Elektro-Version','2 Akkus'))},{'Modell':'Akkus'}),
73:('Quadrocopter mit 1080p-Kamera, 34 cm',{},{},['Ein Quadrocopter mit fester Kamera und Schutzbügeln. Er hält die Flughöhe selbst, startet und landet auf Knopfdruck und kommt mit einem Knopfdruck zurück.','Die Kamera filmt mit 1080p.'],['34,5 × 34,5 × 11,5 cm','Flugzeit etwa 20 Minuten, Ladezeit etwa 100 Minuten','Reichweite bis 300 m laut Hersteller','Foto und Video per Handzeichen']),
75:('S88 Mini-Drohne mit 4K-Kamera',{},{'Farbe':'Ausführung'}),
76:('Faltbare Drohne mit 4K-Kamera',{'Modell':K(('Schwarz','Schwarz, 4K-Kamera'),('Rot','Rot, 4K-Kamera'),('Modell A','Schwarz, 4K-Dual-Kamera'),('Modell B','Rot, 4K-Dual-Kamera, GPS'))},{'Modell':'Ausführung'},['Eine faltbare Drohne mit 4K-Kamera. In der Dual-Ausführung schaltest du zwischen einer Kamera vorn und einer unten um, in Rot gibt es sie zusätzlich mit GPS.'],['Ab 14 Jahren','Fernbedienung und ein Akku sind dabei','Schwarz oder Rot']),
77:('Mini-Drohne mit Handsteuerung',{'Farbe':K(('Einzelgerät','Handsteuerung, ohne Fernbedienung'),('Verpackung 1','Mit kleiner Fernbedienung'),('Verpackung 2','Mit grosser Fernbedienung'))},{'Farbe':'Ausführung'}),
78:('Quadrocopter mit WLAN-Kamera',{'Farbe':K(('200W720PWIFI Konfiguration','720p-Kamera, 2 MP'),('30W480PWIFI Konfiguration','480p-Kamera, 0,3 MP'))},{'Farbe':'Kamera'},['Dieser faltbare Quadrocopter überträgt das Kamerabild per WLAN aufs Handy. Gesteuert wird er mit der Fernbedienung.'],['Kamera mit 480p oder 720p','Unter 30 cm gross','Fernbedienung ist dabei']),
}
W=set(json.loads('['+','.join(re.findall(r'(?m)(?:[{,])(\d+):\(',re.search(r'(?m)^W=\{.*\}$',open('drneu.py',encoding='utf8').read())[0]))+']'))
O=[]
for i,p in enumerate(A):
    t=T.get(i);j={'i':i,'h':p['handle'],'id':p['id'],'alt':p['title']}
    if t:
        j['t']=t[0];opt={o['name']:o['values'] for o in p['options']}
        for on,m in t[1].items():
            f=[a for a in m if a not in opt.get(on,[])]
            if on not in opt or f:print('FEHLT',i,on,f,opt)
        j['w']={on:{a:b for a,b in m.items() if a in opt.get(on,[])} for on,m in t[1].items()};j['on']={a:b for a,b in t[2].items() if a in opt}
        if [a for a in t[2] if a not in opt]:print('OPTION FEHLT',i,t[2],list(opt))
        if len(t)>3:j['p'],j['l']=t[3],t[4]
    if i in W:j['bild']=f'dr/neu/{i}.jpg'
    elif i in(7,):j['vorn']=1;j['weg']=[0,5]
    elif i==53:j['vorn']=1
    elif i==70:j['vorn']=2
    if i in(9,51):j['weg']=[0]
    if len(j.get('t',''))>60:print('LANG',i,j['t'])
    O.append(j)
json.dump(O,open('dr_job.json','w'),ensure_ascii=False);print(len(O),'mit Titel',sum(1 for j in O if 't' in j),'mit Bild',sum(1 for j in O if 'bild' in j),'mit Text',sum(1 for j in O if 'p' in j),sorted(W-set(range(79))))
