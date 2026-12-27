# Englische Lieferanten-Variantenwerte — Bericht

> Werkzeug: `automation/variant_value_clean.py` (täglich im Aufseher). Durchgang seit 2026-12-27 08:14 UTC, Stand 2026-12-27 16:30 UTC — **läuft noch (Zahlen sind Zwischenstand)**.

> Übersetzt wird nur, wenn JEDES Wort eines Werts bekannt ist (farben_de.json, Farbkomposition, Begriffstabellen im Skript). Alles andere bleibt stehen und erscheint unten. Jede Umbenennung steht Wert für Wert in `dropship/_variant_value_clean_en.txt` (alt → neu, rückgängig machbar).

## Zahlen

- Produkte gesehen: **15'614**
- Optionen mit englischen Werten (Kandidaten): 421
- Optionen übersetzt: **7** · Werte übersetzt: **14**
- Optionen nur codebereinigt: 2
- Werte mit unbekanntem Wort (unverändert): 857
- Fehler Shopify: 0 · Rückgelesen abweichend: 0
- übersprungen «kollision-nach-uebersetzung»: 12
- übersprungen «kleidungsstueck-im-wert»: 6

## A · NUR MELDEN — Kleidungsstück als «Farbe» (Wahl bestellt evtl. eine andere Ware)

> Zwei verschiedene Kleidungsstücke in EINER Option, oder ein Kleidungsstück, das nicht zum Titel passt. Beispiel Jeansjacke: «Blue Coat» / «Blue Pants» — die zweite «Farbe» ist eine Hose. Entscheid am Bild und Preis: Option umbenennen (z. B. «Artikel»: Jacke/Hose) oder Variante entfernen.

- `15447969595777` [Ausführung] **Freizeit Cheongsam Familien-Set im China-Stil** — hose, oberteil · Titel nennt Set: Herren Oberteil | Herren, Shorts | Damen-Shirt | Damen, Rock | Grün Cheongsam Anzug
- `15449108578689` [Farbe] **Damen Langarm-Top aus Gold-Samt** — weste: Lange Ärmel | Vest | Off shoulder

## B · Kollision nach Übersetzung (nicht geschrieben)

> Die Übersetzung ergäbe zwei gleichlautende Werte (meist «Blue» neben «Blau»). Zusammenlegen ist Sache von `farbwert_dubletten.py` bzw. eines Menschen.

- `15447603937665` [Farbe] herren-jacquard-polo-shirt-mit-reissverschluss-614101: Marineblaublau → Marineblau
- `15447606657409` [Farbe] leinenhemd-kurzarm-fur-herren-605000: Marineblaublau → Marineblau
- `15447603413377` [Farbe] leinenhemd-kurzarm-loose-fit-fur-herren-613900: Marineblaublau → Marineblau
- `15447603806593` [Farbe] casual-loose-fit-t-shirt-mit-zwei-taschen-628400: Marineblaublau → Marineblau
- `15447606198657` [Farbe] jacquard-polo-shirt-mit-reverskragen-602400: Marineblaublau → Marineblau
- `15447596302721` [Farbe] glanzendes-mini-kleid-mit-raffung-634500: Marineblaublau → Marineblau
- `15447598268801` [Farbe] damen-kleid-mit-puffarmeln-und-taillengurtel-613900: Marineblaublau → Marineblau
- `15447604658561` [Farbe] polo-shirt-kurzarm-slim-fit-pique-baumwolle-615000: Marineblaublau → Marineblau
- `15447605510529` [Farbe] leinenhemd-langarmlig-fur-herren-624700: Marineblaublau → Marineblau
- `15447606428033` [Farbe] herren-langarmhemd-mit-revers-619700: Marineblaublau → Marineblau
- `15450840596865` [Farbe] kompression-shorts-mit-taschen-ebe7fd: Weissweiss → Weiss; Schwarzschwarz → Schwarz
- `15454235689345` [Farbe] high-waist-yoga-pants-mit-beutlifting-effekt-632800: Kaffeebraun-Braun → Kaffeebraun

## C · Besuchte Seiten: Werte, die stehen blieben (unbekanntes Wort)

- 31 Sitzungen · `16815757951367` sandalen-mit-blockabsatz-und-strickgewebe-605800 [Farbe]: Dunkles Apricot, gerade Maserung | Helles Apricot, gerade Maserung
- 28 Sitzungen · `16805306696071` manner-sneaker-mit-baumwoll-polster-und-fleece-518336 [Farbe]: Schwarz First Layer | Khaki Pig Eight Skin
- 24 Sitzungen · `15474465866113` elegante-nachtkleid-618800 [Farbe]: Schwarz, Kaki Blume | Schwarz, Lotus
- 22 Sitzungen · `16812501467527` mikrofaser-sandalen-mit-flachem-absatz-605376 [Farbe]: 2black glossy
- 20 Sitzungen · `15483876704641` cargo-hosen-273280 [Farbe]: Slabstone Grau
- 20 Sitzungen · `16809412854151` wollmischmantel-mit-kunstfellkragen-611600 [Farbe]: Grau European Size | Navy Blau European Code
- 19 Sitzungen · `16766073569671` atmungsaktive-mesh-sandalen-mit-flachem-absatz-e91781 [Farbe]: Lila hollow | Weiss hollow | Rot hollow
- 18 Sitzungen · `15479631643009` bequeme-halbsocken-schuhe-fur-den-sommer-625700 [Farbe]: Fluorescent Rosa
- 18 Sitzungen · `16818547458439` herrenpullover-mit-hemdkragen-und-fleece-611000 [Farbe]: Smoky
- 16 Sitzungen · `15447919722881` magnetische-lesebrille-zum-umhangen-601100 [Farbe]: 325 degrees-Schwarz Frame Rot Rope | 325 degrees-Schwarz Frame Grau Rope | 325 degrees-Braun Frame Schwarz Rope | 325 degrees-Grau Frame Rot Rope | 350 degrees-Schwarz Frame Rot Rope | 350 degrees-Schwarz Frame Grau Rope
- 15 Sitzungen · `15510925541761` ice-cotton-polo-shirt-mit-kontrastkragen-621500 [Farbe]: Bean Flour
- 15 Sitzungen · `16807011451271` sandalen-mit-dicker-sohle-klettverschluss-609500 [Farbe]: Purplish Blau
- 13 Sitzungen · `15510926918017` dunne-yogamatte-aus-naturkautschuk-883904 [Farbe]: Glücks-Lotus
- 12 Sitzungen · `15520410075521` kurzarm-t-shirt-work-wear-618000 [Farbe]: Traceless Peach Pink
- 12 Sitzungen · `16820681802119` mannerpullover-cordyrowe-fleece-mit-stehkragen-612700 [Farbe]: Plus Velvet Grau
- 11 Sitzungen · `16805107499399` leichte-sandalen-mit-farbblocken-571e22 [Farbe]: Apricot palm
- 11 Sitzungen · `16815267250567` bluetooth-kopftuch-mit-lautsprecher-416384 [Grösse]: Heather Grau E Label | Heather Grau M Label
- 11 Sitzungen · `16820009271687` herren-radhose-fur-mountainbike-533184 [Grösse]: Asian Size M | Asian Size L | Asian Size XL | Asian Size XXL | Asian Size XXXL
- 10 Sitzungen · `15522141831553` satin-kissenbezug-diverse-farben-e39822 [Ausführung]: Seidenweiss · 75 × 50 cm · 1pc | Champagner · 75 × 50 cm · 1pc | Kaffeebraun · 51 × 91,5 cm · 1pc | Silber · 51 × 91,5 cm · 1pc
- 10 Sitzungen · `16819505332615` sandalen-mit-7-cm-und-11-cm-absatzen-627400 [Farbe]: Stiletto Heel 11cm | Stiletto Heel 11cm Butterfly
- 10 Sitzungen · `16820743373191` sommerkleid-mit-neckholder-822224 [Farbe]: Orange powder
- 10 Sitzungen · `15447602364801` herren-leinenhemd-langarm-606900 [Farbe]: Leinen Apricot | Leinen Apricot-2XL
- 10 Sitzungen · `16755872563591` baumwoll-wickeldecke-mit-hut-fur-neugeborene-612600 [Farbe]: Covered Champagne | Avocado
- 10 Sitzungen · `16784970908039` kissenbezug-aus-plusch-35-x-55-cm-629248 [Farbe]: Carbon Grau
- 10 Sitzungen · `15447576183169` heisspragefolie-fur-leder-kunststoff-603200 [Farbe]: Roségold width 5cmlength120cm
- 9 Sitzungen · `16798895341959` lassiges-kapuzenpullover-fur-herren-regular-fi-631700 [Farbe]: Raw Velvet Rice | Raw Velvet Camel

## D · Besuchte Seiten mit «Set 1 / Set 2 …» ohne Inhaltsangabe (nur melden)

> Die Nummer unterscheidet die Pakete, sagt aber nicht, was drin ist. Das steht nur beim Lieferanten (Variantenbild/Preis) — umbenennen z. B. in «Set 1: Rasierer + 2 Köpfe».

_keine_


## E · Häufigste unbekannte Wörter (daraus wächst die Tabelle — nur mit EINER Lesart aufnehmen)

`⟨satzbau:adjektiv-vor-nomen⟩` 23, `eyelashes` 23, `high` 22, `end` 21, `carbon` 18, `powder` 17, `cherry` 17, `line` 16, `tc` 15, `lotus` 14, `elegant` 14, `dragon` 12, `⟨satzbau:nomen-vor-farbe⟩` 11, `avocado` 11, `blossom` 11, `tea` 10, `four` 10, `deep` 10, `water` 10, `perforated` 10, `ding` 10, `oxford` 10, `one` 9, `stone` 9, `rock` 9, `basic` 9, `degrees` 8, `rope` 8, `cocoa` 8, `sport` 8, `button` 8, `skin` 7, `×` 7, `raw` 7, `hot` 7, `full` 7, `milk` 7, `night` 7, `fiber` 7, `fruit` 7, `sunflower` 7, `wardrobe` 7, `kaki` 6, `⟨satzbau:material-vor-farbe⟩` 6, `obsidian` 6, `fog` 6, `mokka` 6, `plum` 6, `soft` 6, `ice` 6, `lemon` 6, `washed` 6, `universal` 6, `15promax` 6, `⟨satzbau:nomen-nomen⟩` 6, `log` 6, `farbverpackung` 6, `of` 6, `asian` 5, `smoke` 5

