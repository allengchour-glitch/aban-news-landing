# Uhr oder Uhrenarmband? Titel, Tags und Google-Kategorie – 17.12.2026

Folge des Befunds in `dropship/UHREN-WASSER-1712.md` («30 Produkte mit Tag `uhren` ohne Uhr im Titel»). Gemessen waren es deutlich mehr.
Werkzeug `automation/uhren_titel_armband.py`, Regel `automation/data/uhren_titel_regel.json` (dieselbe Datei liest `automation/lib/uhren_titel.mjs`
für die Importer). Urteile mit Beleg: `dropship/uhren-armband-1712/plan.json` (CJ-Name, CJ-Kategorie, Packliste je Produkt),
CJ-Rohdaten `dropship/uhren-armband-1712/cj.jsonl` (169 Abfragen über CJ-Zusatzkonto 2), Sicherung `dropship/uhren-armband-1712/vorher.jsonl`.

## Vorher / nachher (Bulk: aktive Produkte mit Tag `uhren` ODER Produkttyp `Uhren`)

| | vorher 17.12. ~09:15 UTC | nachher 17.12. ~11:40 UTC |
|---|---:|---:|
| Produkte der Uhren-Familie | 3'394 | 3'393 (1 Armband-Schmuck → Typ Armband) |
| Titel ohne Uhr-Wort (kein Tracker, kein erkennbares Zubehör) | 105 | 6 (alle als Ausnahme mit Grund) |
| Uhrenarmband/-zubehör mit Tag `uhren` | 40 | 0 |
| davon Wächter-Treffer ohne Ausnahmen (W1 / W2) | 39 / 99 | 0 / 0 |
| Fitness-Tracker («Smart-Armband», «Fitness-Armband») | 53 | 42 (11 davon sind laut Bild Smartwatches → jetzt «Smartwatch …») |
| Tag `uhren` gesamt | 2'228 | 2'161 |

Wächter nachher: `UHREN-TITEL: ok — 3393 Produkte der Uhren-Familie, jede Uhr mit Uhr-Wort, kein Uhrenarmband unter Tag uhren (Tracker 41, bekannte Ausnahmen 10)`.
Vorher hätte dieselbe Zeile ⚠️ 39 / 99 gemeldet (Gegenprobe mit dem Export vor dem Lauf).

## Geschrieben (SCHARF, 150 Urteile, alle zurückgelesen, 0 Fehler, 0 übersprungen)

| Klasse | Produkte | davon neuer Titel | was |
|---|---:|---:|---|
| Uhr | 33 | 33 | Titel mit Uhr-Wort + belegte Merkmale, SEO-Titel/-Text nachgezogen, Tag `uhren` (Band-Tags weg), Google «Jewelry > Watches» |
| Smartwatch | 12 | 12 | «Smart-Armband mit Touchscreen» u. ä., laut Hauptbild ein Uhrengehäuse mit Display → «Smartwatch …», Google «Watches» |
| Uhrenarmband | 96 | 68 | Titel «…Uhrenarmband…», Tag `uhren` weg, `sort-uhrenarmbaender-smartwatch` (+ `such-uhrenarmband`, wenn dessen Regel den Titel nimmt), Google «Watch Bands»; Produkttyp bleibt «Uhren» wie bei den übrigen 173 Bändern |
| Zubehör | 8 | 2 | Federstege, Verbindungssteg, Uhrenbox, Schutzhüllen/-gehäuse: Tag `uhren` weg, Google «Watch Accessories» |
| Armband-Schmuck | 1 | 1 | «Edelstahl-Armband für Herren» = Gliederarmband 22 cm (CJ «Titanium steel bracelet for men») → Typ Armband, Tags Schmuck, Google «Bracelets» |

Beispiele (Beleg = CJ-Name):
- «Wasserdichtes Herrenarmband» → «Herrenuhr mit Edelstahlarmband, rund» (Waterproof Round Mens Simple Steel-Strap Watch)
- «Holz-Quartz-Armband» → «Quarzuhr mit Holzarmband» (S02 Wooden Decoration Quartz Watch)
- «Mechanischer Automatikarmband» → «Mechanische Herren-Automatikuhr mit Skelett-Zifferblatt» (Mechanical Watch Men's Skeleton Automatic)
- «Schwarzes Mannschaftsbandschmuck» → «Vielseitige Herrenuhr in Schwarz» (Men's Waterproof Stylish And Versatile Watch)
- «Herren-Halbquarz-Wecker mit Kalender» → «Herren-Quarzuhr mit Kalender, Zweizeiger»
- «Schwarzes Uhrenband-Modell» → «Herren-Quarzuhr mit Doppelanzeige und Lederarmband» (Packliste «1* Watch»)
- «Ginkgo-Blatt Uhrenarmband für Damen» → «Damenuhr mit Ginkgo-Blatt-Zifferblatt und Edelstahlarmband» (Ginkgo leaf pattern female watch)
- «Sportliches Uhrenarmband-Quarzzeitmesser» → «Sportliche Herrenuhr, leuchtend, mit Nylon- oder Silikonarmband» (Packliste «1* Watch»)
- «Silikon-Armband» → «Magnetisches Silikon-Uhrenarmband» (Versatile Silicone Magnetic Strap); «Lederarmband 26mm» → «Leder-Uhrenarmband, 22/26 mm»
- «Carbon Fiber Lederarmband für iPhone» → «Uhrenarmband aus Carbon-Leder, passend für Apple Watch» (Bild: Apple Watch)
- «Metallgehäuse-Armband» → «Metall-Schutzgehäuse für Smartwatch, 40/44 mm (ohne Uhr)» (Packliste «1 * watch case, note: do not include the watch»)
- «Uhrband-Set mit 6-Wort Schnalle» → «Metall-Schnallen für Uhrenarmbänder · 100 Stück» (Packliste «Metal buckle x100pcs»)
- «Wasserdicht» fiel aus allen neuen Uhrentiteln; danach lief `uhren_wasser_beleg.py --lauf` (CJ-Konto 2): 34 Uhren nach Datenblatt
  geschrieben und zurückgelesen, `UHREN-WASSER: 0 von 2194 Uhren noch mit unbelegter Wasseraussage`.

Keine Titel-Dublette: das Werkzeug fragt vor jedem neuen Titel den Bestand ab (5 Planentwürfe kollidierten mit bestehenden Titeln und wurden
vorher umformuliert, einer fiel im Trockenlauf auf und wurde ersetzt). FR: keines der 150 Produkte hat eine FR-Übersetzung – nichts nachzuziehen.

## Nicht angefasst (Ausnahmen in `plan.json` «offen», vom Wächter erlaubt)

- `Sport-Armband für Fitbit Inspire HR` – CJ nennt «Model: Fitbit Inspire HR» für ein eigenes Gerät (Fremdmarken-Verdacht), kein eindeutiger Titel.
- `Geschenkset Love Money für Damen` – Set enthält Lipgloss (Kosmetik); eigene Frage, nicht nur Titel.
- `Bluetooth ANT Herzfrequenz-Armband` – Herzfrequenz-Messband (Oberarm), weder Uhr noch Band; Tag `uhren` falsch, Ziel-Kollektion unklar.
- `Anhänger Magic Teapot aus 925er Silber`, `USB-Vergrösserungslampe mit 3 Farben` – Produkttyp «Uhren» falsch (Charm, Lampe), eigene Klasse.
- `Vintage-Lederarmband für Xiaomi-Armbänder`, `QuickFit Silikonarmband für Garmin Fenix`, `Fitbit Blaze Edelstahl-Armband 23 mm` – als Zubehör erkennbar.
- `Wasserdichtes Sport-Armband` (Tracker ohne Tag `uhren`, «wasserdicht» unbelegt), `F18 Damen Sportarmband` (Tracker).
- Fitness-Tracker mit Titel «Smart-Armband …» (42) bleiben: «Smart-Armband» ist ein üblicher Name für Fitness-Bänder.
- Produkttyp der Bänder bleibt «Uhren»: Die Kollektion `uhren` nimmt Tag `uhren` ODER Typ «Uhren» – alle 173 vorhandenen Bänder stehen so
  darin (`uhren-herren`/`uhren-damen` schliessen «Uhrenarmband» per Titel aus). Ob Bänder ganz aus «Uhren» heraus sollen, ist eine
  Sortiments-Entscheidung, keine Titelfrage.
- Nur nach Titelmuster gesucht: Produkte mit Uhr-Titel, die laut CJ nur ein Band sind, wurden nur gefunden, wenn der Titel ein Zubehörwort
  trägt (40). Ein Voll-Abgleich aller 3'393 gegen CJ (Punkte) wurde nicht gemacht.

## Regel, Wächter, Importer

- **Regel** `data/uhren_titel_regel.json`: Titelklasse zubehör → tracker → uhr → ohne (Komposita: Armbanduhr = Uhr, Smartwatch-Armband /
  Uhrenarmband / «Armband für Apple Watch» / Federsteg / Uhrenbox = Zubehör); CJ-Urteil smart → zubehör → band → uhr (Bandwort zählt nicht,
  wenn der Name auf «… Watch» endet: «Steel-Strap Watch» = Uhr; Zubehörwort nach dem letzten Bandwort: «… Strap Connecting rod» = Zubehör).
- **Wächter** `UHREN-TITEL` in `tools/taegliche_pruefungen.py` (Art «wache», liest nur, fail-closed bei Fehler oder < 1'000 Produkten):
  ⚠️ bei Uhrenarmband/-zubehör mit Tag `uhren` (W1) oder Produkt der Uhren-Familie ohne Uhr-Wort (W2). Dazu `UHREN-TITEL-TEST`
  (`--selbsttest`: 40 Titel-, 22 CJ-, 13 Import-Kanarien aus echten Fällen inkl. «Smartwatch-Armband», «Uhrenbeweger», «Armbanduhr», Plan-Ziel
  je Klasse) und `UHREN-TITEL-IMPORT-TEST` (`lib/uhren_titel_test.mjs`, 95 Prüfungen: dieselben Kanarien in JS + Verdrahtung).
  `--mutationen` 10/10 gefangen; Verdrahtungs-Mutationen (Aufruf in fallenSicher / cj_category_fill entfernt) rot.
- **Importer (Quelle):** CJ-Uhrenkategorien liefern auch Bänder; Groq übersetzt «Quartz Watch» mit dem Band. Jetzt:
  `cj_copy_prompt.mjs fallenSicher` (alle drei CJ-Importer) → `titelAusCj`: Titel ohne Uhr-Wort + CJ sagt eindeutig Uhr → «…armband» wird
  «…uhr» («Uhr mit Lederarmband» bei Material-Präfix, Adjektiv -es/-er → -e), CJ sagt Band → «…-Uhrenarmband»; wird der Titel erst hier zur
  Uhr, läuft `wasserSicher` noch einmal. `cj_category_fill.mjs` → `uhrenTags`: Band aus Uhrengruppe ohne Tag `uhren`, mit
  `sort-uhrenarmbaender-smartwatch`; Zubehör ohne `uhren`. (`cj_trending_import` setzt nie `uhren`.)
- **cat_tags-Komposita-Falle (behoben):** `armband(?!uhr)` gab «Quarzuhr mit Holzarmband» und «Uhrenarmband» den Schmuck-Tag
  `kategorie-armband`, und `\buhr\b` verpasste «Quarzuhr/Automatikuhr» (kein `uhr`-Tag). Jetzt Armband-Schmuck nur ohne Uhr-Wort,
  Uhr-Komposita ja (Sand-/Spiel-/Eieruhr nein); 19 neue Kanarien in `cat_tags.mjs --test` (täglich als CAT-TAGS-TEST), beide Mutationen rot.
  Gleiche Muster `armband(?!uhr)` stehen noch in `kategorie_fein.py`, `geschenk_unterwelten.py` (Titel mit «Uhr mit Lederarmband» → Schmuck);
  `kategorie_wache.py`/`produkttyp_aus_kategorie.mjs` haben schon `(?<!uhr)`, verpassen aber «Uhr mit Holzarmband» – nicht angefasst.

Zurück (nur unveränderte Produkte): `SCHARF=1 python3 automation/uhren_titel_armband.py --zurueck`.
