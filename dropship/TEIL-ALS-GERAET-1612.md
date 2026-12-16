# Teil als Gerät beschrieben (16.12.2026)

**Anlass:** «Tiger Power FPV Racing Drohne» (15481842729345) stand für CHF 113.90 als komplette Drohne «inklusive Akku,
sofort einsatzbereit» im Shop. CJ liefert darunter eine T-Motor-F7-Mini-Flugsteuerung (Platine, 5.1 g, CJ-Name
«Flight Controller Tiger Power FPV Racing Drone …»). Die Text-KI nahm die Gerätewörter und liess das Teilwort weg.
Das Produkt stand beim Start dieses Laufs schon auf DRAFT (Tags `falsch-beschrieben-flugsteuerung`, `kompatibilitaet-unklar`).

## Signale
- **Titel behauptet ein Gerät:** Klassenwort (Tabelle unten) als **Wortende** (Mini-Beamer, Sternenprojektor; nicht
  «Laptopfach», «Kameratasche», «Kamera- und Laptop-Rucksack»), nicht nach «für/zu/in Form eines», und kein
  Zubehörwort im Titel (Akku, Hülle, Propeller, Armband, Rahmen, Gestell …; nach «mit/inkl.» zählt es nicht).
- **(b) CJ-Englischname** trägt ein Teilwort (flight controller, motor, frame, PCB, board, module, case, lens,
  propeller, charger, mount, strap, rack, stand …), aber nicht nach «with/including/spare/2 …» und nicht in
  Merkmalsfloskeln (brushless motor, charging case, dual lens, battery life, 6-blade, eye bags …).
  Stark = Teilwort in den **ersten 3 Wörtern** oder **direkt nach dem Gerätewort** («Drone Propeller», «Watch Case»).
- **(b2) CJ-Packliste** mit genau **einer** Position, die ein Teilwort ist und kein Gerätewort («Packing list: Rack * 1»).
  Mehrteilige Listen zählen nicht (CJ lässt bei echten Drohnen oft das Gerät weg: «USB cable, screwdriver, battery»).
- **(a) Gewicht** (Shopify-Variante oder CJ productWeight, der kleinere) über 0 und unter dem Klassen-Mindestgewicht.
- Urteil: **stark** = (b) im Kopf, (b2), oder (b) irgendwo + (a). **verdacht** = nur (a) oder nur schwaches (b).
  CJ-Kategorie «Accessories & Parts» allein zählt NICHT (CJ hängt sie an echte Geräte, Astronaut-Lautsprecher 1.1 kg).

## Geräteklasse → Mindestgewicht
| Klasse | min | Begründung |
|---|---|---|
| drohne | 50 g | kleinste Spielzeug-Minidrohne mit Akku und Fernbedienung wiegt verpackt > 100 g; eine Flugsteuerung 5 g, Propeller 2-10 g |
| beamer | 100 g | Mini-Beamer/Sternenprojektor >= 150 g; Linse, Platine, Lampe < 100 g |
| staubsauger | 150 g | Hand-Staubsauger >= 250 g; Duese, Filter, Buerste < 150 g |
| lautsprecher | 30 g | kleinster Bluetooth-Lautsprecher >= 50 g; Treiber/Gitter/Huelle < 30 g |
| kamera | 20 g | Mini-Kamera mit Akku >= 20 g; Objektiv/Modul/Platine darunter |
| kopfhoerer | 15 g | True-Wireless mit Ladeetui >= 30 g; Ohrpolster/Tips < 15 g |
| smartwatch | 15 g | Smartwatch >= 25 g; Armband, Huelle, Folie < 15 g |
| konsole | 80 g | Retro-Handheld >= 100 g; Schale/Tasten < 80 g |
| drucker | 150 g | Mini-Thermodrucker >= 180 g; Rolle/Papier/Platine < 150 g |
| tablet | 150 g | Tablet >= 250 g; Huelle/Folie < 150 g |
| ventilator | 60 g | Hand-/Halsventilator >= 80 g; Fluegel < 60 g |
| haartrockner | 100 g | Foehn/Glaetteisen >= 150 g; Aufsatz/Duese < 100 g |
| rasierer | 40 g | Trimmer >= 60 g; Scherkopf/Klinge < 40 g |
| massage | 50 g | Massagegeraet >= 80 g; Aufsatz < 50 g |
| powerbank | 60 g | Powerbank >= 100 g; Huelle/Kabel < 60 g |
| funkgeraet | 60 g | Funkgeraet >= 100 g; Antenne/Clip < 60 g |
| auto_rc | 50 g | RC-Fahrzeug mit Fernbedienung >= 80 g; Ersatzteil < 50 g |

## Messung (Export 16.12. ~20:40 UTC, aktive Produkte)
- Aktiv 63'921, davon CJ 61'839; Titel mit Geräte-Behauptung **2'114** (Smartwatch 627, Haartrockner/Glätteisen 266, Kamera 217, Beamer 162, Massage 139, RC 128, Kopfhörer 127 …).
- Signal (a) allein über alle 2'114 (ohne CJ-Abfrage): **4 Verdacht, 0 echt** (Lockenstäbe 56–70 g = falsche CJ-Gewichte, 45-W-Geräte laut Datenblatt).
- Ab CHF 30: **1'404** Kandidaten; CJ-Name/Beschreibung geholt für **995** (Drohne, Beamer, Kamera, Kopfhörer, Lautsprecher,
  Konsole, Staubsauger, Drucker, Powerbank, Funk, Tablet, Mikrofon, RC, Roboter, Ventilator, Rasierer, Massage, Haartrockner
  vollständig, Smartwatch teilweise). CJ-Aufrufe NUR Zusatzkonto 2, ≈ 1'405 im Lauf (Cache scratchpad/cjcache + /tmp/teil_als_geraet_cjcache).
- **Stark: 1, echt: 1** (Handprüfung Bild + Name + Beschreibung). Verdacht: 20, davon 0 echt (alle echte Geräte; Gewicht falsch oder Merkmal-Teilwort).
- Kalibrierung: der erste Regelentwurf meldete 22 «stark» aus Packlisten und 7 aus Namen — alles Fehlalarme (Packliste nennt Zubehör ohne Gerät,
  «FC game console», «Speaker Accessories», «Laptopfach», «Six-blade Shaver», «Wall Mount For Home»). Jede Falle ist jetzt eine Kanarie.

## Echte Fälle und was getan wurde
| ID | alter Titel | Befund | Aktion |
|---|---|---|---|
| 15481842729345 | Tiger Power FPV Racing Drohne (CHF 113.90) | Flugsteuerung 5.1 g | schon vor diesem Lauf DRAFT (Aufrufer) |
| 15453742989697 | FPV-Maschine mit Spider-Stand (CHF 116.90, EK 63.55) | CJ «FPV Crossing Machine Flower Spider Stand», Packliste «Rack * 1», Hauptbild = nackter Carbon-Rahmen; Text versprach «FPV-Funktion» und Drohnen-Flugwetter | **DRAFT** + `falsch-beschrieben-teil`, `kompatibilitaet-unklar` (zurückgelesen) |

Kein Umbenennen: ein FPV-Rahmen ohne Grössen-/Kompatibilitätsangabe ist für Endkundinnen nicht sinnvoll verkäuflich. Sicherung
`dropship/_falsch_beschrieben_vor_1612.jsonl` (Titel, Status, Tags, Beschreibung); Rückweg `SCHARF=1 python3 automation/teil_als_geraet_1612.py --zurueck`.

## Regel an der Quelle + Wächter
- Regel EINMAL: `automation/data/teil_als_geraet_regel.json` (Klassen, Wortlisten, 47 Kanarien inkl. Tiger-Power und Spider-Rahmen).
- Python `automation/teil_als_geraet.py` (`--selbsttest`, `--wache`), JS `automation/teil_als_geraet.mjs`; Gleichlauf
  `node automation/teil_als_geraet_gleichlauf_test.mjs` (Kanarien + 1'313 echte Proben: 0 Abweichungen).
- Importer: `cj_sku_import.mjs` (nach Titel, vor Technik-Wache; stark → nicht anlegen + Ledger; `--selbsttest` hat jetzt
  «TEIL-ALS-GERÄT-SELBSTTEST», rot = Queue-Runner startet nicht), `cj_category_fill.mjs` (Grind) und `cj_trending_import.mjs` gleich.
- Selbsttest an einer Kopie unter scratchpad/kopie: grün; mutierte Regel (Flugsteuerung gestrichen) → ROT, Exit 1.
  Mutationsprobe der Regeldatei: 11 von 11 Mutanten rot.
- Wächter: `tools/taegliche_pruefungen.py` → TEIL-ALS-GERAET-TEST (Gleichlauf) + TEIL-ALS-GERAET (`--wache`, aktive CJ-Produkte
  der letzten 48 h, Deckel 120 CJ-Aufrufe Konto 2; Exit 0 still/ok, Exit 2 ⚠️). Lauf 16.12.: 62 neue Gerätetitel, 0 stark, 1 Verdacht, Exit 0.

## Rest (nicht geprüft / nur Verdacht)
- 409 Kandidaten ab CHF 30 ohne CJ-Name (meist Smartwatches, einige ohne ableitbare CJ-SKU) — nächster Lauf nach dem Punkte-Reset:
  dieselbe Liste mit `teil_als_geraet.teil_als_geraet()` aus dem Cache weiterführen.
- 710 Kandidaten unter CHF 30: nur Gewicht geprüft (0 stark).
- «FPV Racing Flower Flying Paddle Blade» (15495590773121, CHF 14.90): Propeller mit englischem Titel — als Teil erkennbar, kein Gerät behauptet, Titel-Übersetzung offen.
- Verdachtsliste (alles echte Geräte nach Sichtung, keine Aktion):
- 15480283005313 151.9 1400.0 | X5 Smart HD Bluetooth Projektor für Zuhause | X5 Smart Hidden PTZ Bracket Android HD Bluetooth Projector F | cj-teil:bracket
- 16747845779847 108.9 None | Digitales Zeichen-Tablet mit 10-Zoll-Panel | English Version Of Digital Drawing Electronic Drawing Board | cj-teil:board
- 15453792502145 83.9 170.0 | Kamera-Halsband für Haustiere | 4G Pet-View Camera Recorder Collar Strap | cj-teil:strap
- 15450857275777 79.9 1040.0 | Thermodrucker Bluetooth Etiketten Express | Thermal Label Printer Bluetooth Express Electronic Face Sing | cj-teil:sticker
- 16769094451591 70.9 None | Mini-LED-Beamer mit USB und HDMI | Mini LED Pocket Projector Home  USB HDMI Video Portable Proj | cj-teil:battery
- 15452709355905 67.9 56.0 | Negative Ionen Glätt- und Lockenstab 2in1 | Negative Ion Straightening Comb Straight Hair Curling Iron D | gewicht:56<100
- 15472687776129 64.9 190.0 | Outdoor-Smartwatch | GPS Positioning Outdoor Mens Wristband | cj-teil:wristband
- 15447631724929 58.9 70.0 | Rotierender Keramik-Lockenstab | Iridescent Rotating Curling Iron Ceramic Curling Iron Suitab | gewicht:70<100
- 15454198497665 51.9 310.0 | Turbo-Handventilator | Fan High Speed Motor Violent Turbo Fan Handheld | cj-teil:motor
- 16603336049031 50.9 139.0 | Smartwatch mit Herzfrequenz, SpO2 und Bluetoo | Smart Watch Headphone 2-in-1 Magnetic Suction Charging Cable | cj-teil:charging cable
- 15454105993601 49.9 90.0 | Haarglätter mit USB-Ladung | USB Wireless Charging Hair Straightener Comb | gewicht:90<100
- 15503090844033 46.9 1122.0 | Astronaut Sternenlicht Bluetooth Lautsprecher | Astronaut Starlight LED Luminous Bluetooth Speaker Accessori | cj-teil:accessories
- 15523908223361 42.9 49.0 | Augenmassagegerät mit Wärmetherapie | Eye Massager With Heat Therapy For Eye Bags And Dark Circles | gewicht:49<50
- 15499055432065 41.9 365.0 | Bian Stein Massagegerät mit Wärmefunktion | Left Point Bian Stone Scraping Board Hot Compress Massager | cj-teil:board
- 15501021970817 40.9 60.0 | Ion-Kurzsträhner und Lockenstab | Negative Ion Hair Straightening Comb And Curling Iron | gewicht:60<100
- 15480826233217 40.9 520.0 | Oculus Quest 3 Kopfband mit 10000mAh Powerban | Oculus Quest3 Head Wear 18W Fast Charge VR Glasses Meta Head | cj-teil:accessories
- 16769687388551 38.9 350.0 | Netzwerk-Überwachungskamera mit Nachtsicht ·  | Night vision home gimbal surveillance camera | cj-teil:gimbal
- 15495394263425 38.9 60.0 | Keramik-Haarglätter für Pony und kurze Haare | Straight Clip Ceramic Not To Hurt Hair Bangs Pull Plate Stra | gewicht:60<100
- 15449481412993 34.9 628.0 | Rasierer mit LCD-Display und 2-in-1-Klinge | Large Capacity Lithium Battery LCD Display Two-In-One Stainl | cj-teil:battery/blade
- 15451915747713 31.9 660.0 | 2-in-1 Haarglätter & Lockenstab mit Ionen-Tec | New 2 In 1 Hair Straightener Hot Comb Negative Ion Curling T | cj-teil:brush

## Prüfung (unabhängiger Prüfer, 16.12.2026 ~21:30 UTC) — BESTANDEN
- **Live (Admin-API):** 15453742989697 «FPV-Maschine mit Spider-Stand» = DRAFT, Tags `falsch-beschrieben-teil` + `kompatibilitaet-unklar`, Titel unverändert;
  Hauptbild gesichtet = nackter Carbon-Rahmen ohne Elektronik → Draft korrekt. 15481842729345 Tiger Power = DRAFT (unverändert). Sicherung
  `dropship/_falsch_beschrieben_vor_1612.jsonl` vorhanden (ACTIVE-Stand, Tags, Beschreibung). Nur 2 gedraftete Produkte → Stichprobe = alle; kein Fehl-Draft.
- **Nicht angefasste Kandidaten mit Signal:** alle 20 der Verdachtsliste per Kontaktbogen + CJ-Packliste gesichtet = echte Geräte (Packlisten
  «Watch *1», «Hair straightener x1», «Massager x1pc», «Projection lamp+remote» …). Dazu 15 Cache-Produkte mit Teilwort vorne im CJ-Namen
  (3D-Drucker-Teile, Ladegeräte, Abwurfmodul, Uhrenarmband …): Titel nennen das Teil ehrlich — bis auf einen:
  - **15433464250753** «Faltbarer Joystick mit Display-Fernbedienung» (CHF 18.90–19.90) = ein Paar Steuerknüppel für DJI-Fernsteuerungen
    (Bild + Text «Im Lieferumfang ist ein Paar»), der Titel las sich wie eine Fernbedienung → **umbenannt** in «Steuerknüppel für
    DJI-Fernsteuerung · 2 Stück» (Titel + SEO-Titel/-Text), zurückgelesen, ACTIVE belassen. Sicherung `dropship/_teil_als_geraet_pruefer_vor_1612.jsonl`.
    Lücke der Regel: «Fernbedienung» ist keine der 17 Geräteklassen (Titel ohne Klasse → kein Signal).
- **Nebenbefund (andere Klasse, nicht angefasst):** 15451915747713 «2-in-1 Haarglätter & Lockenstab» (CHF 31.90) zeigt auf BEIDEN Bildern
  eine Kosmetik-Collage (Herz-Seife, Lippenstift, grüner Maskenstift), kein Glätteisen → Bildtausch oder Draft in einer Bild-Runde.
  15453792502145 Haustier-Kamera: Hauptbild = Geschirr ohne sichtbare Kamera (Varianten-Bild), Produkt selbst echt.
- **Regel/Importer:** Python-Kanarien 47/47, JS 47/47, Gleichlauf 0 Abweichungen, `cj_sku_import.mjs --selbsttest` grün (Exit 0).
  Falsch-Positive geprüft: «Drohne inkl. Ersatzpropeller», «Kamera mit Hülle», «Uhr mit Ersatzarmband», «Kopfhörer mit Ladecase»,
  «Mini-Beamer mit Stativ», «FPV Drohne mit Akku» → nicht stark (nicht gesperrt); «Smartwatch mit 2 Armbändern» → nur Verdacht (Log).
  Echte Fälle (Flugsteuerung 5 g, Linse, Armband-Packliste, Rack-Packliste) → stark.
- **Wächter:** `teil_als_geraet.py --wache` = ok, 62 Gerätetitel/48 h, 0 stark, 1 Verdacht (Massagegerät 20 g), Exit 0, 0 CJ-Aufrufe (Cache);
  `taegliche_pruefungen.py --selbsttest` OK (203).
