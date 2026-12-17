# Neuimport-Qualität 17.12.2026: Grösse mit Punkt im CJ-Variantenschlüssel

**Ergebnis:** Die grösste Fehlerklasse ohne Wache war die «Punkt-Grösse». CJ liefert `Yellow-36.` neben `White-41`. Bei solchen Varianten sah die Kundin zwei widersprüchliche Grössen, zum Beispiel «Yellow-38. / 36». Die Ursache ist im Importer behoben, und 32 betroffene Produkte im Bestand sind korrigiert (362 Varianten, alle zurückgelesen). Die Klasse steht jetzt in der täglichen Prüfung.

## 1. Messung (Neuimporte 16.12. 12:27 bis 17.12. 12:27 UTC)

- **955 Produkte** angelegt (davon 942 ACTIVE und 13 DRAFT). Alle sind von CJ, Hersteller «LuxeStyle».
- **Bilder:** 1'133 von 1'195 haben 5 oder mehr Bilder. Nur 1 Produkt hat ein einziges Bild.
- **Kanäle:** 548 sind im Google-Kanal, 941 im Online Store, Shop, TikTok, Meta und Pinterest.
- **Google-Kategorie:** Das Metafeld fehlt bei 7 Produkten. Die Shopify-Kategorie fehlt bei 42 (vor allem Herrenmode und Damenschuhe).
- **Preis gegen Einkaufspreis:** Kein Preis liegt unter dem Einkaufspreis. 76 Produkte haben weniger als 20 % Marge (das ist der Boden des Verlustschutzes, etwa 19,3 %). 2 Produkte liegen bei 11–12 %: LED-Wandleuchte CHF 29.90 bei EK 26.60, Traumfänger-Wandteppich CHF 20.90 bei EK 18.35.
- **Bestehende Wachen für Neuimporte:** Folgende Wachen in `tools/taegliche_pruefungen.py` greifen auf Neuimporte:
  - TEIL-ALS-GERAET: neue CJ-Produkte der letzten 48 h
  - UHREN-WASSER und UHREN-TITEL
  - GEFAHRGUT und POWERBANK-CH
  - OHRLOCH-VERSPRECHEN
  - HAUTPFLEGE-MASKEN
  - VARIANTENBILD-500 (Importer-Nachlauf)
  - CAT-TAGS-TEST und AKKU-EINZELN-TEST (Importer-Regeln)
  - Fürs Tagesgeschäft zusätzlich `fixer_keepalive.sh`: kategorie_fein, variantenwert_ki (englische Auswahlwerte, 60 pro Tag) und groessenwert_kauderwelsch/-normieren (Grössenoption).

  Keine dieser Wachen prüft, ob die Werte der **Farbe-** und der **Grösse-Option zueinander passen**.
- **Stichprobe:** 40 zufällige aktive Produkte, Kontaktbogen der Hauptbilder selbst angesehen (Seed 1712). 35 sind sauber, Befunde unten.

## 2. Fehlerklassen

| # | Klasse | Neuimporte 24 h (vorher) | Bestand aktiv vorher | nachher | Beispiele | Wache vorher |
|---|---|---|---|---|---|---|
| 1 | **Grösse mit Punkt im Farbwert, Grösse-Option falsch** | 7 | **32** (+4 nur Farbe) | **0** widersprüchlich (Importer behoben) | «Sandalen mit Absatz und Blumenmuster» `Yellow-38. / 36`; «Bequeme Freizeitschuhe mit Klettverschluss» `Black-50. / 36`; «Sicherheitsschuhe mit Anti-Schlag- und Stichschutz» `Black-41. / 36`; «Hundemantel aus Baumwolle» `Camouflage-12. / 10` | **keine** |
| 2 | Englische Farbphrase im Auswahlwert | 31 (davon ca. 5 = Klasse 1) | nicht gezählt | unverändert | `Black Sleeve / S`, `Green Floral`, `White newspaper`, `Detachable black hat`, `Black and white mens style` | variantenwert_ki (KI, 60/Tag) |
| 3 | Ohne Shopify-Kategorie | 42 | nicht gezählt | unverändert | Herrenmode 12, Damenschuhe 11, Schmuck 6 | kategorie_fein (stündlich) |
| 4 | Fremdtext/Overlay im Hauptbild | 3/40 Stichprobe | nicht gezählt | unverändert | «Ultraschall-Hautschaber» (englische Werbetafeln), «Winddichtes Fenster- und Türdichtungsband» («3PCS», «Strong Adhesion»), «Kinder-Fitnessrahmen» («JSJ3-8») | textbild / Merchant-Overlay (teilweise) |
| 5 | Multipack-Stückzahl fehlt im Titel | 1/40 Stichprobe (Text-Suche: 8 Kandidaten, meist Sets) | nicht gezählt | unverändert | Dichtungsband: Bild «3PCS», Titel ohne Stückzahl | Multipack-Regel im Importer (greift auf den Beschreibungstext, nicht aufs Bild) |
| 6 | Englisches Wort im Titel | ca. 5 | nicht gezählt | unverändert | «Weisser Plüsch-Schneeball-Tannenbaum-Skirt», «Weihnachtsbaum-Skirt aus Vlies 48''», «Männer Snow Boots», «Pet Brustgeschirr», «Smart Bracelet» | Titel-Sprachwache (lässt Einzelwörter durch) |
| 7 | Titel passt nicht zum Bild | 1/40 Stichprobe | nicht gezählt | unverändert | «Bierfest-Hemd mit Tüllrock»: Das Bild zeigt ein Dirndl-Kleid, Tag `kategorie-rock` | keine (Einzelfall) |
| 8 | Marge unter 15 % | 2 | nicht gezählt | unverändert | LED-Wandleuchte, Traumfänger-Wandteppich | Verlustschutz (Boden etwa 19 %, diese beiden liegen darunter) |
| 9 | Lieferanten-/Modellcode im Titel | 1 | nicht gezählt | unverändert | «Projektor A10 RK3326 H713» | strip_supplier_leaks |
| 10 | Kostüm, Erotik, Tabak, Klinge, Waffe, Einzel-Akku oder Gefahrgut im Google-Kanal | **0** | nicht gezählt | unverändert | Der «Spitzen-Body für Damen» ist nicht im Google-Kanal | Google-Urteile, Klinge, Gefahrgut, Akku |

Klasse 1 hat ausgewählt, weil sie keine Wache hatte und weil sie eine echte Falschangabe ist: Die angezeigte Grösse widerspricht der Grösse, die über die SKU bestellt wird. Im Google-Feed stand ausserdem bei jeder dieser Varianten `size=36`. Die Klassen 2 und 3 sind zwar grösser, haben aber schon tägliche Heiler.

## 3. Ursache (an CJ belegt, 3 Abfragen über das Zusatzkonto 2)

Die rohen CJ-`variantKey`-Werte:

- CJBHNSNS16437: `White-41`, `Red-40`, … **`Yellow-36.`**, `Yellow-37.` …
- CJNS1327832: `Black-36` … `Black-49`, **`Black-50.`**, `Black-51.`
- CJBHNSNS12598: `Black-35.` … `Black-44.`, `Wine red-44.`

In `parseVar` gab `isSize("36.")` den Wert falsch zurück. Dadurch wurde der ganze Schlüssel zur Farbe, und `buildFashion` setzte die Grösse auf `sizes[0]`. Kommt in der CJ-Form ein Komma vor (`Pink, 34.`), fehlt der Bindestrich ganz.

## 4. Behebung an der Quelle

- **Regel:** `automation/data/punktgroesse_regel.json`. Sie enthält 17 Kanarien für Schlüssel und 12 für Werte. Die Kanarien stammen aus den echten Fällen: `Yellow-36.`, `Black-50.`, `Wine red-44.`, `Camouflage-10.`, `Pink, 34.`, `8258Red-47.`. Dazu kommen Gegenproben, die unverändert bleiben müssen: `Gelb-11.5 cm`, `Yellow-11.5`, `No.1-M`, `V1.0-Black`, `Beige-L-Vest`, `2.5mm`.
- **Importer:** `automation/lib/punktgroesse.mjs` stellt `keyNorm()` bereit. Es ist im `parseVar` von `cj_category_fill.mjs` (dem Grind der 4 Runner), `cj_trending_import.mjs` und `cj_variant_backfill.mjs` eingehängt. Sind die Kanarien rot, wird der Schlüssel roh weitergegeben (Muster wie bei farbcode_praefix).
  - Am echten `parseVar` aus `cj_category_fill.mjs` geprüft: `Yellow-36.` ergibt Gelb/36, `Black-50.` Schwarz/50, `Wine red-44.` Weinrot/44 und `Pink, 34.` Pink/34. `Beige-L-Vest` bleibt Beige/L/Vest, `Gelb-11.5 cm` bleibt unverändert.
  - Die laufenden Runner übernehmen die Regel beim nächsten Start von node, also im nächsten Durchlauf.
- **Bestand und Wächter:** `automation/punktgroesse.py`
  - `--selbsttest`: 38 von 38 grün. Er prüft Kanarien, Plan, Kollision, die Schreibweise «Gr. NN», das POD-Tor, den Gleichlauf JS=PY und die Verdrahtung der 3 Importer.
  - `--mutationen`: 6 von 6 rot.

## 5. Bestand bereinigt

- **Trockenlauf:** 33 Produkte, 368 Varianten, 7 gemeldet.
- **Sicherung:** `dropship/neuimport-1712/punktgroesse_vorher.jsonl`. Pro Produkt stehen dort die alten und neuen Optionswerte sowie die Metafelder. Rücklauf mit `SCHARF=1 python3 automation/punktgroesse.py --zurueck`.
- **SCHARF:** Zuerst 1 Testprodukt, danach 32 Produkte mit 362 Varianten.
  - Je Variante wurden Farbe (übersetzt über farben_de) und Grösse richtig gestellt. Die Metafelder `mm-google-shopping.size` und `color` wurden mitgezogen.
  - Die SKU bleibt unverändert, Bestellungen laufen also wie bisher.
  - Verwaiste Werte wie «Yellow-36.» hat Shopify selbst entfernt.
  - Ergebnis: **33 von 33 Produkten zurückgelesen, 0 Fehler.**
  - Beispiel nachher: «Bequeme Freizeitschuhe mit Klettverschluss» zeigt Farbe nur noch Schwarz, Beige, Dunkelgrau …, die Variante `Schwarz / 50` trägt size=50 und color=Schwarz.
  - Beim Testprodukt brach der erste Lauf nach dem Variantenupdate ab (ein Fehler im Code, inzwischen behoben). Die Metafelder habe ich aus der Sicherung nachgezogen.
- **Wache nachher:** `PUNKTGROESSE: ok · 0 widersprüchlich · 5 nur Farbe (Hinweis) · 1 mit Kollision`. Grundlage waren der Export und 2'249 Neuimporte der letzten 72 h, alle live gelesen.
- **Offen, bewusst nicht automatisch:**
  - 5 Produkte haben nur eine Farbe-Option, die Grösse steht im Farbwert: Arbeitsschuhe «Modell 2», Fleece-Babyschuhe, Babybody, Smartwatch-Armband, Herz-Pfeil-Ring. Dort ist nichts widersprüchlich, nur unschön. Eine neue Grösse-Option bräuchte einen Umbau.
  - Beim «Herren-Schnürschuh aus Kunstleder» gibt es eine Kollision: CJ führt `Grau-42` **und** `Grau-42.` (dasselbe Paar zweimal). Die beiden Punkt-Varianten (Grau und Khaki 42) sind stehen geblieben.

## 6. Tägliche Prüfung

- **`tools/taegliche_pruefungen.py`:** Neu sind PUNKTGROESSE-TEST, PUNKTGROESSE-MUTATION und PUNKTGROESSE (wache: liest nur, Exit 2 = ⚠️ widersprüchlich, 3 = unklar). Der Selbsttest des Registers ist grün (266 Prüfungen).
- **Bestehende Wache erweitert:** `automation/groessenwert_kauderwelsch.py` hängt an seine Tageszeile ein Segment «· PUNKTGRÖSSE n Produkte mit Grösse im Farbwert» an, berechnet aus demselben Optionen-Export.
- **`automation/fixer_keepalive.sh`:** Gleich nach groessenwert_normieren läuft `punktgroesse.py --plan` mit SCHARF. Das geschieht nur, wenn der Selbsttest grün ist, sonst erscheint «⛔ … kein SCHARF-Lauf».

## Nicht committet

Geänderte oder neue Dateien:

- `automation/cj_category_fill.mjs`
- `automation/cj_trending_import.mjs`
- `automation/cj_variant_backfill.mjs`
- `automation/fixer_keepalive.sh`
- `automation/groessenwert_kauderwelsch.py`
- `tools/taegliche_pruefungen.py`
- `automation/data/punktgroesse_regel.json`
- `automation/lib/punktgroesse.mjs`
- `automation/punktgroesse.py`
- `dropship/neuimport-1712/punktgroesse_vorher.jsonl`
- dieser Bericht

## Reste 17.12. (13:05–13:30 UTC)

Jeder Rest lief als Trockenlauf → Sicherung → SCHARF → Rücklesen. Die Sicherung liegt in `dropship/neuimport-1712/reste_vorher.jsonl`. Sie enthält 124 Einträge: drei 103, Einzelfälle 9, Marge 7, Kategorie 3, Kollision 1 und Englisch 1 (Verweis auf das Ledger). Das Werkzeug ist `automation/neuimport_reste_1712.py` mit den Befehlen `drei`, `kategorie`, `kollision`, `einzel` und `--selbsttest` (6 von 6 Prüfungen grün).

### 1. Dreistellige Grössen: 103 Produkte, 1'508 Varianten, 0 Fehler

- **Grösser als gedacht.** Betroffen sind nicht nur Babyschuhe. CJ gibt dreistellige Grössen auch bei Kinder- und Babykleidung (100–160 = Körpergrösse), bei Kinderschuhen (120–200) und bei Herrenmode (165–190 = Körpergrösse) an.
  - Mit Grösse-Option entstand derselbe Widerspruch wie beim Punkt, Beispiel: «Zweiteiliges Kinder-Set» mit `Grau-100 / 73`.
  - Ohne Grösse-Option stand die ganze Grössenauswahl im Farbfeld, Beispiel: «Kork-Babyschuhe» mit 72 Werten wie `Lila-130 … Lila-200.`.
- **Regel:** neuer Block `drei` in `automation/data/punktgroesse_regel.json`.
  - Als Grösse gilt nur eine reine Zahl von 100 bis 249, **und** der Produktname muss Kleidung, Schuh, Baby oder Kind nennen.
  - 13 Kanarien. `V100`, `200ml`, `Modell 300`, `300`, `250`, `099` und `LED table lamp-200` bleiben Farbe.
  - `key_komma` kennt jetzt auch drei Stellen (`Rosa, 130.` wird zu `Rosa-130`).
- **Importer:** `lib/punktgroesse.mjs` hat neu `dreiGroesse()` und `dreiKanarienGruen()`.
  - Eingehängt in `parseVar` von `cj_category_fill.mjs` und `cj_trending_import.mjs`. Den Kontext liefert `PV_NAME`, gesetzt in `buildFashion` aus `productNameEn` und der Kategorie.
  - Am echten Code-Ausschnitt beider Importer geprüft:
    - `Lila-200.` ergibt Lila/200, `Grau-100` (Kinder-Set) Grau/100, `Schwarz-175` (Herrenjacke) Schwarz/175.
    - `Lamp-200` und `White-200ml` bleiben Farbe.
  - `cj_variant_backfill.mjs` ist unverändert. Sein `SZ` nahm dreistellige Zahlen schon als Grösse an.
  - Kanarien rot heisst: Die dreistellige Zahl bleibt Farbe, wie bisher.
- **Prüfungen:** `punktgroesse.py --selbsttest` ist von 38 auf 58 Prüfungen gewachsen, dazu kommen Kanarien PY, Gleichlauf JS=PY und Verdrahtung «drei» in 2 Importern. Die Mutationsprobe ist weiterhin 6 von 6 rot.
- **Bestand** (`neuimport_reste_1712.py drei`, Quelle ist der Optionen-Export 12:55):
  - **58 Produkte getrennt.** Sie haben eine Grösse-Option, Farbe und Grösse wurden richtig gestellt.
  - **45 Produkte mit neu angelegter Grösse-Option.** Das geschah nur, wenn **jeder** Farbwert die Form «Farbe-NNN» hatte und das Produkt nur diese eine Option trug.
  - Die Grössenwerte sind numerisch sortiert (`productOptionsReorder`), die Google-Metafelder `size`/`color` sind mitgezogen, die SKU bleibt unverändert.
  - Alle Produkte zurückgelesen. Ein zweiter Trockenlauf ergibt 0 offene.
  - **3 gemeldet und nicht angefasst**, weil nicht eindeutig: «Kinderslipper mit Tiermotiv» (`Weiss-Gr. 150`), «Kinder-Hausschuhe aus Baumwolle» (`…-170mm`), «Kinder Sandalen & Hausschuhe mit Lochmuster» (`Pink-Muster 170` neben `Rosa, 130`).
- Wache danach: `PUNKTGROESSE: ok · 0 widersprüchlich · 5 nur Farbe · 0 mit Kollision`.

### 2. Englische Farbphrasen: Ursache an der Quelle behoben

- **Ursache:** Die Importer übersetzten nur **ganze** Werte über `farben_de.json`, zum Beispiel «black» zu «Schwarz». Den wortweisen Tabellen-Übersetzer gibt es zwar (`variant_value_clean.wert_de`), er kennt etwa «Green Floral» = «Grün geblümt» und «Black patent leather» = «Schwarz Lackleder». Er läuft aber per Cursor durch den **ganzen Katalog** (51k Produkte) und erreicht Neuware deshalb erst nach Tagen. `variantenwert_ki` ist nur für Wörter gedacht, die keine Tabelle kennt, und schafft 60 pro Tag.
- **Quelle:** neue Brücke `automation/wert_de_cli.py` und `lib/wert_de_bruecke.mjs`.
  - Pro Produkt wird einmal `variant_value_clean.option_plan` aufgerufen. Es gelten dieselben Tore wie im Tageslauf: Kleidungsstück im Wert nur melden, Kollision ergibt keine Änderung, POD wird nie angefasst.
  - Eingehängt in `cVal` von `cj_category_fill.mjs` und `cj_trending_import.mjs`, nur für die Option «Farbe». Codes, Familien-Sets und «Modell N» bleiben unberührt.
  - Bei Fehler, Zeitüberschreitung oder roten Kanarien bleiben die Werte unverändert.
  - Kanarien 6 von 6 grün. Neue Tagesprüfungen: `WERT-DE-BRUECKE-TEST` und `NEUIMPORT-RESTE-TEST` in `tools/taegliche_pruefungen.py` (Selbsttest des Registers: 270).
- **Bestand der 24 h** (`NUR_ID`, 69 Produkte mit englischem Wort):
  - Trockenlauf, dann scharf: **14 Optionen mit 30 Werten übersetzt**, 1 Option von Code befreit, 0 Fehler, 0 Abweichungen beim Rücklesen. Das Ledger `dropship/_variant_value_clean_en.txt` hält jeden Wert alt → neu fest.
  - Gemeldet, nicht geschrieben:
    - 2 Kleidungsstücke im Wert: «Brushed Plaid Shirt»-Codes; Partykleid mit `Red Top/Red Skirt/Red Suit`, das sind verschiedene Waren.
    - 1 Kollision: `Black Black` würde zu «Schwarz».
  - **Weiterhin offen:** 56 Produkte haben Wörter, die keine Tabelle kennt (`Dark`, `Pockets`, `Diamond`, `Chinese` …). `variantenwert_ki` meldete um 13:25 «KI-PAUSE, nicht erreichbar» und übernimmt sie, sobald die KI wieder läuft.

### 3. Shopify-Kategorie

- Von den 42 Neuimporten ohne Kategorie hatten um 13:05 schon **39** eine. Gesetzt hat sie `kategorie_wache` über die Typ-Tabelle (Herrenmode, Damenschuhe …), es war also nur eine zeitliche Verzögerung.
- **Ursache:** Die Importer setzen nur `productType`, keine Taxonomie-Kategorie. Das schliesst die Wache beim nächsten Lauf. Ein echtes Loch ist nur der Sammeltyp «Trend-Produkt», für den es keine Regel gibt.
- Die 3 übrigen Produkte sind alle vom Typ «Trend-Produkt». `kategorie_ki` setzte aus, weil kein unabhängiger Zweitprüfer frei war. Ich habe sie von Hand nach Titel und Bild gesetzt und zurückgelesen:
  - Navelring: Body Jewelry
  - Dichtungsband: Weatherstrip Seal
  - Tagesplaner: Planners

### 4. Herren-Schnürschuh: Kollision aufgelöst

- `CJ-CJBHNSNS02280-Grey-42.` und `-Khaki-42.` standen als `Grau-42. / 38` und `Khaki-42. / 38` neben den echten Varianten `Grau / 42` und `Khaki / 42`.
- Bestellbezug geprüft (SKU-Suche und alle Bestellungen seit Anlage des Produkts): **keiner**. Deshalb habe ich beide Varianten entfernt.
- Der verwaiste Farbwert ist weg, zurückgelesen: 95 Varianten.

### 5. Einzelfälle (9 Produkte, alle zurückgelesen, Sicherung mit altem Titel, Text, SEO und Bildreihenfolge)

| vorher | nachher | Grund |
|---|---|---|
| Bierfest-Hemd mit Tüllrock | **Dirndl-Kleid mit Spitzenschürze in Altrosa** | Bild und CJ-Packliste: Kleid und Schürze. Der Text sprach von «Hemd», auch in SEO korrigiert. |
| Weisser Plüsch-Schneeball-Tannenbaum-Skirt | Weihnachtsbaumdecke aus weissem Plüsch mit Schneebällen | Englisch |
| Weihnachtsbaum-Skirt aus Vlies 48'' | Weihnachtsbaumdecke aus Vlies, 122 cm | Englisch, Zoll |
| Männer Snow Boots mit Fellobermaterial | Herren-Schneestiefel mit Fellobermaterial | Englisch |
| Pet Brustgeschirr für kleine und mittlere Hunde | Brustgeschirr für kleine und mittlere Hunde | Englisch |
| Smart Bracelet mit Herzfrequenz … | Fitness-Armband mit Herzfrequenz … | Englisch |
| Kinder-Fitnessrahmen aus Buchenholz | **Baby-Spielbogen aus Buchenholz mit Hängefiguren** | Bild: Spielbogen. Der Text versprach «Training/Bewegungsabläufe» und «zehn» Varianten, es sind 14. |
| Winddichtes Fenster- und Türdichtungsband | … · 1, 3 oder 5 Rollen à 20 m | Bild «3PCS/5PCS», Option Menge. Neues Hauptbild: die graue Rolle ohne Text. |
| Ultraschall-Hautschaber (Titel bleibt) | Hauptbild: Gerät ohne Werbetafeln | Vorher englische Werbetafeln |

- **Fitnessrahmen/Spielbogen:** Alle 14 Bilder tragen den CJ-Code «JSJ3-x» oben rechts. Ein sauberes eigenes Bild gibt es nicht, das Hauptbild ist deshalb unverändert. Für eine Lösung braucht es einen Zuschnitt oder die Sichtung über `google_overlay_sichtung.py`.

### 6. Marge unter 15 %: 7 Produkte, 13 Varianten gehoben, Ursache behoben

- Es waren nicht 2, sondern **7 Produkte**: zusätzlich Hundegeschirr, Deckenventilator, Weidenkorb, Massivholz-Wandleuchte und Yogamatte.
- Gehoben mit der bestehenden Regel `preis_verlustschutz.py`: `NUR_IDS`, erst trocken, dann `SCHARF`, 13 Varianten. Die alten Preise stehen in der Sicherung.
  - LED-Wandleuchte 29.90 → **33.90** (EK 26.60)
  - Traumfänger 20.90 → **23.90** (EK 18.35)
  - Yogamatte 41.90 → 46.90
  - Weidenkorb 32.90 → 36.90
  - Deckenventilator 100.90 → 108.90
  - Wandleuchte Holz 81.90 → 86.90
  - Hundegeschirr 22.90 → 25.90
- Jetzt liegen alle Varianten bei 19,5–23,6 % Marge.
- Der versehentlich überschriebene Tagesbericht `PREIS-VERLUSTSCHUTZ.md` ist auf den Stand von HEAD zurückgesetzt.
- **Ursache:** nicht der Importer (`cj_preis.chf` hat den Boden), sondern **`auswahl_nachruesten.py`**. Alle 7 Produkte tragen den Tag `auswahl-nachgeruestet`.
  - Varianten bis 1,15× der günstigsten CJ-Variante behielten den Preis «wie heute», der EK wurde aber proportional mitgezogen. Bei 1,14× fiel die Marge so von etwa 23 % auf etwa 11 %.
  - **Behoben:** In `preis_plan` gilt jetzt je Zeile `max(vk, boden_verlustschutz(EK der Zeile))`. Die Rechnung ist gespiegelt aus `preis_verlustschutz.boden`.
  - Neue Prüfung im Test `auswahl_nachruesten_preis_test.py`, Fall Traumfänger: 29 von 29 grün.

### Hinweise

- Die laufenden CJ-Runner übernehmen die Importer-Änderungen (dreistellige Grösse, Farbbrücke) beim nächsten Start von node. `auswahl_nachruesten.py` übernimmt die Änderung beim nächsten Aufruf.
- Geändert oder neu, nicht committet:
  - `automation/data/punktgroesse_regel.json`
  - `automation/lib/punktgroesse.mjs`
  - `automation/punktgroesse.py`
  - `automation/cj_category_fill.mjs`
  - `automation/cj_trending_import.mjs`
  - `automation/lib/wert_de_bruecke.mjs` (neu)
  - `automation/wert_de_cli.py` (neu)
  - `automation/neuimport_reste_1712.py` (neu)
  - `automation/auswahl_nachruesten.py`
  - `automation/auswahl_nachruesten_preis_test.py`
  - `tools/taegliche_pruefungen.py`
  - `dropship/neuimport-1712/reste_vorher.jsonl`
  - dieser Bericht
- Mitgeschrieben haben die Ledger `dropship/_variant_value_clean*.txt` und `dropship/_preis_verlustschutz.txt`.
