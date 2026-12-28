# Englische Lieferanten-Variantenwerte — Bericht

> Werkzeug: `automation/variant_value_clean.py` (täglich im Aufseher). Durchgang seit 2026-12-28 17:40 UTC, Stand 2026-12-28 18:16 UTC — **läuft noch (Zahlen sind Zwischenstand)**.

> Übersetzt wird nur, wenn JEDES Wort eines Werts bekannt ist (farben_de.json, Farbkomposition, Begriffstabellen im Skript). Alles andere bleibt stehen und erscheint unten. Jede Umbenennung steht Wert für Wert in `dropship/_variant_value_clean_en.txt` (alt → neu, rückgängig machbar).

## Zahlen

- Produkte gesehen: **10'229**
- Optionen mit englischen Werten (Kandidaten): 176
- Optionen übersetzt: **1** · Werte übersetzt: **1**
- Optionen nur codebereinigt: 0
- Werte mit unbekanntem Wort (unverändert): 270
- Fehler Shopify: 0 · Rückgelesen abweichend: 0
- übersprungen «kleidungsstueck-im-wert»: 6
- übersprungen «kollision-nach-uebersetzung»: 1

## A · NUR MELDEN — Kleidungsstück als «Farbe» (Wahl bestellt evtl. eine andere Ware)

> Zwei verschiedene Kleidungsstücke in EINER Option, oder ein Kleidungsstück, das nicht zum Titel passt. Beispiel Jeansjacke: «Blue Coat» / «Blue Pants» — die zweite «Farbe» ist eine Hose. Entscheid am Bild und Preis: Option umbenennen (z. B. «Artikel»: Jacke/Hose) oder Variante entfernen.

- `15448011178369` [Motiv] **T-Shirt mit Print für Damen, 12 Motive** · 21 Sitzungen/30 T — pullover: Schriftzug «Delicious» | Schriftzug «Hoodie» | Schriftzug «Paradise» | Schriftzug «Motors» | Schriftzug «Potro» | Schriftzug «Vintage League» | Hase mit Schrift | California mit Palmen
- `15447969595777` [Ausführung] **Freizeit Cheongsam Familien-Set im China-Stil** — hose, oberteil · Titel nennt Set: Herren Oberteil | Herren, Shorts | Damen-Shirt | Damen, Rock | Grün Cheongsam Anzug

## B · Kollision nach Übersetzung (nicht geschrieben)

> Die Übersetzung ergäbe zwei gleichlautende Werte (meist «Blue» neben «Blau»). Zusammenlegen ist Sache von `farbwert_dubletten.py` bzw. eines Menschen.

- `15450840596865` [Farbe] kompression-shorts-mit-taschen-ebe7fd: Weissweiss → Weiss; Schwarzschwarz → Schwarz

## C · Besuchte Seiten: Werte, die stehen blieben (unbekanntes Wort)

- 32 Sitzungen · `16811571937671` casual-fashion-langesleeve-t-shirt-615800 [Farbe]: Olive, Stierkopf, Schulterdruck | Olive, Reiter, Ethnoärmel | Olive, Stierkopf, Ethnoärmel
- 30 Sitzungen · `16809562603911` langarm-babybody-aus-reiner-baumwolle-624448 [Motiv]: Spruch Sweet Heart, Lachsrosa
- 29 Sitzungen · `15460672471425` tang-anzug-top-mit-3d-digitaldruck-607300 [Farbe]: Lotus
- 25 Sitzungen · `16800016236935` oxford-hemd-schlank-geschnitten-baumwolle-621900 [Farbe]: Grau Grid
- 24 Sitzungen · `15474465866113` elegante-nachtkleid-618800 [Farbe]: Schwarz, Kaki Blume | Schwarz, Lotus
- 21 Sitzungen · `16755872563591` baumwoll-wickeldecke-mit-hut-fur-neugeborene-612600 [Farbe]: Covered Champagne | Avocado
- 20 Sitzungen · `15447919722881` magnetische-lesebrille-zum-umhangen-601100 [Farbe]: 325 degrees-Schwarz Frame Rot Rope | 325 degrees-Schwarz Frame Grau Rope | 325 degrees-Braun Frame Schwarz Rope | 325 degrees-Grau Frame Rot Rope | 350 degrees-Schwarz Frame Rot Rope | 350 degrees-Schwarz Frame Grau Rope
- 20 Sitzungen · `16809412854151` wollmischmantel-mit-kunstfellkragen-611600 [Farbe]: Grau European Size | Navy Blau European Code
- 19 Sitzungen · `15495153451393` freizeitschuhe-fur-kinder-mit-weicher-sohle-601600 [Farbe]: Carbon Grau
- 18 Sitzungen · `16818547458439` herrenpullover-mit-hemdkragen-und-fleece-611000 [Farbe]: Smoky
- 15 Sitzungen · `16766346428807` wasserschuhe-fur-strand-fluss-fitness-405632 [Farbe]: Moonlight
- 13 Sitzungen · `15510926918017` dunne-yogamatte-aus-naturkautschuk-883904 [Farbe]: Glücks-Lotus
- 12 Sitzungen · `16820681802119` mannerpullover-cordyrowe-fleece-mit-stehkragen-612700 [Farbe]: Plus Velvet Grau

## D · Besuchte Seiten mit «Set 1 / Set 2 …» ohne Inhaltsangabe (nur melden)

> Die Nummer unterscheidet die Pakete, sagt aber nicht, was drin ist. Das steht nur beim Lieferanten (Variantenbild/Preis) — umbenennen z. B. in «Set 1: Rasierer + 2 Köpfe».

- 24 Sitzungen · `16798895702407` armelloses-v-neck-kleid-mit-langem-cardigan-715776 [Farbe]: Kleid, Khaki | Schwarz, Trägerkleid | Blau, Trägerkleid | Weiss, Trägerkleid | Cardigan, Khaki | Schwarzer Cardigan | Blauer Cardigan | Weisser Cardigan

## E · Häufigste unbekannte Wörter (daraus wächst die Tabelle — nur mit EINER Lesart aufnehmen)

`carbon` 15, `water` 10, `perforated` 10, `elegant` 9, `degrees` 8, `rope` 8, `stone` 7, `basic` 7, `obsidian` 6, `hot` 6, `one` 6, `cherry` 6, `blossom` 6, `washed` 6, `universal` 6, `lotus` 5, `avocado` 5, `night` 5, `high` 5, `sunflower` 5, `moonlight` 4, `⟨satzbau:adjektiv-vor-nomen⟩` 4, `tea` 4, `machine` 4, `halskette` 4, `mokka` 4, `ice` 4, `fiber` 4, `end` 4, `kaki` 3, `grid` 3, `handle` 3, `fog` 3, `deep` 3, `c1color` 3, `c2color` 3, `c3color` 3, `c4color` 3, `c5color` 3, `skin` 3, `milk` 3, `cocoa` 3, `pearl` 3, `zifferblatt` 3, `facelift` 3, `knives` 3, `forged` 3, `rock` 3, `stierkopf` 2, `sweet` 2, `european` 2, `extended` 2, `pinseltasche` 2, `smoke` 2, `making` 2, `use` 2, `optik` 2, `copperplated` 2, `c6color` 2, `⟨satzbau:adjektivfolge⟩` 2

