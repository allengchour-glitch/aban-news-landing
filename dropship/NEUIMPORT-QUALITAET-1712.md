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
