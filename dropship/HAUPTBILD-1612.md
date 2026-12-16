# Hauptbild passt nicht zum Produkt — 16.12.2026

**Anlass:** «2-in-1 Haarglätter & Lockenstab» (15451915747713, CHF 31.90) zeigt in beiden Bildern eine Kosmetik-Collage
(Rosenseife, Haarserum, Lippenstift, Maskenstift, Glättbürste). Die Text-Wächter sehen so etwas nicht: kein Fremdtext, nur das falsche Motiv.

## Messung
- Grundgesamtheit: 300 aktive Produkte = meistbesuchte Produkt-Landeseiten 30 T (ShopifyQL, Mensch, CH/LI; 362 besuchte Handles) + der Haarglätter (nicht in den Top 300) = **301 geprüft**.
- Methode: 10 Kontaktbögen 5×6 (Hauptbild + Nr + Bildzahl + Titel), per Read gesichtet; 29 Verdachtsfälle als Galerie (alle Bilder) angesehen.
- **Treffer: 29** (9,6 %) — detail 12 · overlay 11 · tabelle 3 · anderes 2 · collage 1.
- Kanarien (gute Hauptbilder, nie markiert, im Selbsttest): Herren-Uhr mit Automatikwerk 15454601576833, Quarz-Edelstahl-Uhr 15510967910785, Tasse selbst gestalten 15427282633089.

## Aktionen (SCHARF 16.12. ~22:45 UTC, je zurückgelesen)
- **27× `productReorderMedia`**: vorhandenes gesichtetes Bild (≥ 500 px, READY) an Position 1; Quittung in `_textbild_geprueft.txt` VOR dem Umsortieren (kein Ping-Pong mit textbild_fix). 27/27 «Ziel vorn ✓».
- **2× Tag `hauptbild-pruefen`** (bleiben aktiv): Haarglätter (Collage, CJ-Produkt 1744647587224883200 hat nur diese 2 Bilder; Zuschnitt der Bürste wäre ~290 px breit) und Gaming-Controller JOY-02 (alle 14 Bilder mit Werbe-Panel).
- **0× DRAFT**: beide «anderes Produkt»-Fälle (Slipper zeigte Schnürschuh, Neon «Moon cloud» zeigte «Cactus Jack») hatten ein passendes Bild in der Galerie.
- Sicherung: `dropship/_hauptbild_fix_vor_1612.jsonl` (Reihenfolge, Status, Tags je Produkt). Rückweg: `SCHARF=1 python3 automation/hauptbild_passt_1612.py --zurueck`.

| Produkt-ID | Titel | Typ | Aktion | Grund |
|---|---|---|---|---|
| 15510920757633 | Multifunktionale Sport-Chronograph Uhr | detail | vorn | Rückseite statt Zifferblatt |
| 15452682944897 | M22 Drohne mit 4K- oder 6K-Kamera und bürstenlosem Motor, Fe | overlay | vorn | Werbetext «HD image transmission» |
| 15507829031297 | Nagellack-Display aus Acryl – Mehrstöckig | detail | vorn | Montagedetail mit Text statt Display |
| 15499899830657 | Faltbarer Drohnenflieger | detail | vorn | nur Akku-Detail (3D-Render) |
| 15413083898241 | Herren Leder-Slipper · elegant, zum Reinschlüpfen (Business  | anderes | vorn | Schnürschuh statt Slipper vorn |
| 15480571560321 | Lenkrad-Aufsatz für PS5-Controller | tabelle | vorn | Massgrafik «Product Dimensions» |
| 15505846960513 | Songbao Mini-Aquarium Sauerstoffpumpe | overlay | vorn | «Battery Power Display»-Werbebild |
| 15500936937857 | UV/LED Nagellampe mit Akku | overlay | vorn | «Small size but big energy»-Werbebild |
| 16615811252615 | Weihnachtskugeln – Antik-Look | tabelle | vorn | Massangaben/Gewicht im Bild |
| 15447627137409 | 2-in-1 Mini Glätteisen für Pony & kurze Haare | overlay | vorn | Temperatur-Infografik |
| 15510922461569 | 35 Farben Regenbogen Lidschatten-Palette | tabelle | vorn | Verpackung mit mm-Massen |
| 15497420571009 | Automatischer Lockenstab mit Infrarot-Technologie | detail | vorn | nur Griff-Ausschnitt |
| 16638319853959 | Doppelspirale LED-Nachtlicht | overlay | vorn | «PLEASE NOTE»-Masstext |
| 15522625094017 | E-Scooter Ladegerät 42 V / 2 A · EU-Stecker, Xiaomi-Anschlus | detail | vorn | leerer Versandkarton mit Massen |
| 15524881564033 | Elektronische Armbanduhr mit Alarmfunktion | detail | vorn | Seitenausschnitt der Uhr |
| 15508398375297 | EPP Vibrations-Faszienrolle mit Noppen | detail | vorn | Motor-Innenansicht statt Rolle |
| 15491599106433 | Farbiger Gel-Nagellackstift für einfache Maniküre | overlay | vorn | «QUICK-DRY FORMULA»-Werbebild |
| 15493855019393 | Gesichts-Massagekissen aus Memory-Schaum | overlay | vorn | Werbetext-Panel |
| 15520382058881 | Herren Freizeit-Sneaker mit dezenter Erhöhung | overlay | vorn | Höhenpfeil «8CM» |
| 15453942743425 | Herren Winterstiefel mit Reissverschluss | detail | vorn | nur Sohle |
| 15452680028545 | Holzofen für Zelte aus Edelstahl, mit Kaminrohren | detail | vorn | zerlegte Teile statt Ofen |
| 15506535940481 | Leder Mini-Umhängetasche für Herren | detail | vorn | Reissverschluss-Nahaufnahme |
| 15509391212929 | Mechanische Automatikuhr im Casual-Stil | detail | vorn | Rückseite statt Zifferblatt |
| 16617715106183 | Neon Wandleuchte «Moon cloud» | anderes | vorn | «Cactus Jack»-Schild statt Moon cloud |
| 15522116895105 | Saugroboter mit Wischfunktion (USB) | overlay | vorn | «White Rechargeable version»-Etikett |
| 15480432394625 | Schaumstoff-Drohne mit Schwerkraft-Illusion | overlay | vorn | «360° flip»-Collage |
| 16615821214087 | Schulrucksack wasserdicht & leicht | detail | vorn | Reissverschluss-Detail mit «01» |
| 16732213379463 | Gaming-Controller mit RGB-Beleuchtung | overlay | pruefen | alle 14 Bilder mit «JOY-02/Non-drifting sticks»-Panel |
| 15451915747713 | 2-in-1 Haarglätter & Lockenstab mit Ionen-Technologie | collage | pruefen | beide Bilder = Kosmetik-Collage (Seife, Serum, Lippenstift, Maske, Bürste); CJ hat keine weiteren Bilder |

## Nebenbefunde (nicht diese Klasse, nicht angefasst)
- Neon «Moon cloud» (16617715106183): Galerie enthält Marken-/Vereinsmotive (Cactus Jack, Ohio State, Celtics) → Markenrecht prüfen.
- Lenkradbezug Leopard (#225, BMW-Logo im Hauptbild), JK-Strumpfhose mit Gewehr-Motiv (#193), JOY-02 mit Zelda-Motiv → Marken-/Waffen-Wächter.

## Wächter — ehrlich, was automatisch geht
- **Automatisch (täglich, `fixer_keepalive.sh`):** `hauptbild_passt_1612.py --wache` → `/tmp/hauptbild_sicht.log`, Zeile
  «HAUPTBILD-SICHT: n von 300 … ungesichtet». Ungesichtet = (Produkt, aktuelles Erstbild) nicht in `dropship/_hauptbild_passt_gesichtet.tsv` (301 quittiert); ⚠️ ab 10.
- **Nicht automatisch:** das Urteil. Kein Bildmodell im Skript. Eine Sitzung macht: `--sammeln --nur-offen`, `--boegen`, Read, `--galerie`, Plan schreiben, `--anwenden` (Trockenlauf, dann SCHARF=1), `--quittieren`.

## Prüfung (unabhängiger Prüfer, 16.12.2026 ~21:50 UTC) — bestanden mit 1 Nachtrag
- Live gelesen: 27/27 «vorn» mit dem Zielbild als Erstbild, alle ACTIVE; 2/2 mit Tag `hauptbild-pruefen`, ACTIVE; 0 DRAFT. Neue Erstbilder als Kontaktbogen angesehen: alle zeigen das Produkt. Rest-Text bleibt bei Nagellack-Display («Six-layer display rack Size …») und Gesichtskissen («Beauty bed face pillow …») — in beiden Galerien hat JEDES Bild einen Textkopf, gewählt ist das sauberste.
- 15 zufällige NICHT markierte Produkte (Seed 16122026+7) selbst angesehen: 14 passen. **Übersehen:** «Faltbarer Kosmetikspiegel mit LED und Rotation» (15506306498945) zeigte nur die geschlossene rosa Box (kein Spiegel, keine LEDs) → Bild 8 (offen, LED-Spiegel mit Pinseln, 760 px, READY, keine Bildtausch-Sperre) nach vorn, zurückgelesen ✓. Sicherung in `_hauptbild_fix_vor_1612.jsonl` (Zeile «von: pruefer», `--zurueck` nimmt sie mit), Quittung `_textbild_geprueft.txt`, Ledger + gesichtet nachgetragen. Fehlerquote der Stichprobe 1/15 → im Rest der 272 «passt» sind schätzungsweise noch einige ähnliche (geschlossene Verpackung/Box) zu erwarten.
- Selbsttest `hauptbild_passt_1612.py` OK. Wächterblock HAUPTBILD-SICHT hat `9>&-` und eigenes Schloss; wirkt wie der Elektronik-Tagesjob erst nach dem Aufseher-Neustart (Routine 17.12. 00:11 UTC).
