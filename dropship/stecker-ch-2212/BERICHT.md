# Netzstecker CH/LI (22.12.2026)

Anlass: Glätteisen 281472 hatte den US-Stecker vorausgewählt. Der tägliche Wächter vom 13.10. kannte mehrere Schreibweisen nicht
(«U.S. regulations», «BlackUSplug», «Britische Regulierung», «China / …», «Chinesische Version» neben «EU», «Koreanisch», «Israel Gauge»,
«110 V» neben «220 V») und sperrte nur (DENY): die fremde Variante blieb in der Auswahl stehen.

## Vorher / nachher (Bulk-Export aller aktiven Produkte, gleiche Regeln)

| | vorher (10:10 UTC, 67'879 Produkte) | nachher (67'871) |
|---|---:|---:|
| Produkte mit fremder Steckervariante | 129 | 1 (Akku-Rasierer, Liste) |
| fremde Varianten | 514 | 2 |
| davon kaufbar | 191 (49 Produkte) | 2 |
| fremder Stecker auf Position 1 | 58 | 1 |

## Behoben
- **A/B: 125 Produkte, 491 Varianten entfernt** (A: fremd stand vorn 55, B: zusätzlich wählbar 70), davon 168 kaufbar; 80 Produkte
  waren vorher nur gesperrt. EU-Variante an Position 1. Reine Stecker-Optionen heissen «Stecker: EU-Stecker», «EU Schwarz» → «Schwarz».
- **C: 3 auf Entwurf** (Tag `stecker-unpassend-ch`): Ozon-Maschine (nur UK), beheizbare Schreibtischunterlage (nur US), Wand-Touch-Steckdose (nur Israel).
- **D (Einzelvariante mit fremdem Code in der SKU): 0.** Einzelvarianten ohne Code in der SKU prüft weiter der bestehende Lauf über CJ (150/Tag).
- Texte: Sätze mit «verschiedene Steckertypen» u. ä. auf EU berichtigt (`texte.json`); Stromwandler-Text nannte 110 V → 220 V; FR-Optionswerte nachgezogen.

## Warum entfernt statt nur DENY
DENY lässt «US-Stecker» ausgegraut in der Auswahl und im Google-Feed, und jeder andere Automat sieht die Variante weiter. Entfernt ist sie weg;
Sicherung je Produkt (`sicherung/<pid>.json`: SKU, Preis, EK, Gewicht, Bild, Position, Metafelder, Text). Vorher geprüft: keine offene
Bestellung trägt eine entfernte Variante oder SKU. `cj_lager_abgleich` sieht entfernte Varianten nicht mehr und kann sie nicht öffnen.
Zurück: `python3 automation/cj_stecker_ch_heilen.py --zurueck <pid>` (an einem Produkt durchgespielt: 26/26 Varianten samt FR gleich; neue Varianten-IDs).

## Tor und Wächter
- Regeln: `data/stecker_ch_regel.json`, gleiche Kanarien für `automation/lib/stecker_ch.py` und `.mjs`; Mutationsprobe 7/7.
- Importer `cj_category_fill`, `cj_sku_import`, `cj_trending_import` und `auswahl_nachruesten`: fremde Varianten werden nicht angelegt, EU zuerst,
  nur fremd → nicht importiert. Mit echten CJ-Daten von 17 Produkten durchgespielt; ein scharfer Neuimport lief noch nicht.
- Der tägliche Wächter `cj_stecker_pruefen.py --varianten` erkennt die neuen Formen mit; die zwei Ausnahmen stehen in der Regeldatei.
- `tools/taegliche_pruefungen.py`: STECKER-CH (Neuimporte 72 h + bereinigte; nachher: ok, 2'585 Produkte) und vier Tests.

## Offen
1. **Akku-Rasierer 16811576557959:** CJ führt nur «USA 220V»; Ladeart unbelegt. Nicht auf Entwurf.
2. **Unbelegte Stecker** (`unklar.tsv`): «Chinesische Version/China» ohne EU-Geschwister (kann Sprache sein), «Mit Adapterstecker»,
   «Universal», «Vier in Einem». Nach dem Punkte-Reset (00:00 UTC) bei CJ nachsehen.
3. **«EU-Stecker» bei CJ kann Schuko (Typ F) sein**, vor allem bei Heizgeräten; in der Schweiz braucht der einen Adapter. Aus den Daten nicht erkennbar.
4. Nicht Stecker, aber US-Norm: Gartenschlauch «America», Bidet «Amerikanischer Stil», Moppstiel-Adapter (Gewinde).

CJ-Aufrufe: 17.

## Nachprüfung (unabhängiger Prüfer, 22.12., 11:00–11:45 UTC)
Mit eigenem Muster waren noch **30 Produkte mit kaufbarem fremdem Stecker** im Shop, die Regel und Wächter nicht kannten:
- **«CH» heisst bei CJ China, nicht Schweiz** (Datenblatt Takoyaki-Gerät «Red-CH»: «China plug 3 head»). Die Regel hatte «CH» als passend geführt und die
  Funk-Türklingel deshalb mit dem China-Stecker nach vorn gestellt.
- **Wörtlich übersetzte Kürzel:** «Sundial»/«Sonnenuhr»/«Alltagsregeln» (日规, Japan), «Nationale Bestimmungen»/«Landesstandard» und «Mittlere Stärke» (China),
  «Schöner Stecker» (美, USA), «PSE», «Japen», «CHN», «Dreiecksstecker», «GB», «Andere Stecker».
- **Grössenschutz zu breit:** «1.8US», «45US», «US 2-Stlg.», «Set 4 AU» galten als Grösse → Zwillingsregel (gleicher Text mit «EU» vorhanden = Stecker).

Behoben: 33 Produkte, 96 Varianten entfernt (gleicher Weg: Sicherung, Rücklesen, Position 1 = EU), davon 8 schon vorher bereinigte. Regeln + Kanarien 61/61, Tor-Mutanten 9/9.
Zusätzlich: der Bestell-Automat (`cj_variante_bild.waehlen`) schliesst fremde Stecker vor dem Bildvergleich aus (Produkte mit nur einer Shop-Variante).
Rest kaufbar fremd: 3 Produkte (Rasierer; Gesichtsdampfer 15506446418305 und Zuckerwattemaschine 15510918857089 = nur «CH»-Fassung im Shop, bei CJ nach 00:00 UTC auf EU prüfen).
CJ-Aufrufe Prüfer: 23 (zusammen 40).

## Stecker-Reste (23.12.2026, 69 CJ-Datenblätter gelesen, `cj_2312.jsonl`)
- **Neue Regel:** nacktes «220 V» neben «EU» derselben Ware = China-Stecker (Toaster «White-220V» neben US/EU/UK/AU). Dazu «Kundenspezifikationen» neben EU. Kanarien 67/67, Korpus-Probe 25'125 Produkte: nur echte Treffer.
- **10 Produkte bereinigt**, darunter Toaster, Dampfglätter, Glacemaschine, Warmluftbürste, Kaffeewärmer, Nagellackentferner («Uni» = CJ «UC» = American standard).
- **Gesichtsdampfer und Zuckerwattemaschine:** CJ führt nur «CH» (= China) → bleiben Entwurf, Ausnahme gestrichen. **Akku-Rasierer** (nur «USA 220V») und **Funk-Türklingel** (nur UK/China) → Entwurf.
- **Durchlauferhitzer 3000 W** (China-Stecker + Adapter) → Entwurf: über der Last einer Schweizer 10-A-Steckdose (2300 W).
- **Nur Sprache, kein Stecker** («Chinesisch/Englisch», «… Version», «… Verpackung», «… Handbuch»): der Rest von `unklar.tsv`, bei USB-Geräten belegt. «Universal»/«Vier in Einem» bei Pfannen, Aufsätzen und Mikrofon = Bauform.
- **Weiter unbelegt:** «Mit Adapterstecker/Konverterkopf» (China-Stecker + Adapter, CJ nennt den Adaptertyp nicht): 15448933958017, 15478336455041, 16617706226055, 16638319722887, 16808312930695, 15454915002753, 15468632801665, 15503876292993, 15517554737537.
- **Neue Klasse (Folgeaufgabe):** chinesische Sprachfassungen sind kaufbar, obwohl eine englische/fremdsprachige daneben steht (Kinder-Smartwatches 15516155707777, 15517550772609, 15523223404929, 16779134370183, Kamera 15449485508993, Türklingel 15493258936705).
