# Englische Lieferanten-Variantenwerte — Bericht

> Werkzeug: `automation/variant_value_clean.py` (täglich im Aufseher). Durchgang seit 2026-12-29 16:42 UTC, Stand 2026-12-29 17:42 UTC — **läuft noch (Zahlen sind Zwischenstand)**.

> Übersetzt wird nur, wenn JEDES Wort eines Werts bekannt ist (farben_de.json, Farbkomposition, Begriffstabellen im Skript). Alles andere bleibt stehen und erscheint unten. Jede Umbenennung steht Wert für Wert in `dropship/_variant_value_clean_en.txt` (alt → neu, rückgängig machbar).

## Zahlen

- Produkte gesehen: **14'441**
- Optionen mit englischen Werten (Kandidaten): 233
- Optionen übersetzt: **0** · Werte übersetzt: **0**
- Optionen nur codebereinigt: 0
- Werte mit unbekanntem Wort (unverändert): 362
- Fehler Shopify: 0 · Rückgelesen abweichend: 0
- übersprungen «kleidungsstueck-im-wert»: 7
- übersprungen «kollision-nach-uebersetzung»: 2

## A · NUR MELDEN — Kleidungsstück als «Farbe» (Wahl bestellt evtl. eine andere Ware)

> Zwei verschiedene Kleidungsstücke in EINER Option, oder ein Kleidungsstück, das nicht zum Titel passt. Beispiel Jeansjacke: «Blue Coat» / «Blue Pants» — die zweite «Farbe» ist eine Hose. Entscheid am Bild und Preis: Option umbenennen (z. B. «Artikel»: Jacke/Hose) oder Variante entfernen.

- `15448011178369` [Motiv] **T-Shirt mit Print für Damen, 12 Motive** · 21 Sitzungen/30 T — pullover: Schriftzug «Delicious» | Schriftzug «Hoodie» | Schriftzug «Paradise» | Schriftzug «Motors» | Schriftzug «Potro» | Schriftzug «Vintage League» | Hase mit Schrift | California mit Palmen
- `15447969595777` [Ausführung] **Freizeit Cheongsam Familien-Set im China-Stil** — hose, oberteil · Titel nennt Set: Herren Oberteil | Herren, Shorts | Damen-Shirt | Damen, Rock | Grün Cheongsam Anzug

## B · Kollision nach Übersetzung (nicht geschrieben)

> Die Übersetzung ergäbe zwei gleichlautende Werte (meist «Blue» neben «Blau»). Zusammenlegen ist Sache von `farbwert_dubletten.py` bzw. eines Menschen.

- `15450840596865` [Farbe] kompression-shorts-mit-taschen-ebe7fd: Weissweiss → Weiss; Schwarzschwarz → Schwarz
- `15454235689345` [Farbe] high-waist-yoga-pants-mit-beutlifting-effekt-632800: Kaffeebraun-Braun → Kaffeebraun

## C · Besuchte Seiten: Werte, die stehen blieben (unbekanntes Wort)

- 32 Sitzungen · `16811571937671` casual-fashion-langesleeve-t-shirt-615800 [Farbe]: Olive, Stierkopf, Schulterdruck | Olive, Reiter, Ethnoärmel | Olive, Stierkopf, Ethnoärmel
- 30 Sitzungen · `16809562603911` langarm-babybody-aus-reiner-baumwolle-624448 [Motiv]: Spruch Sweet Heart, Lachsrosa
- 29 Sitzungen · `15460672471425` tang-anzug-top-mit-3d-digitaldruck-607300 [Farbe]: Lotus
- 25 Sitzungen · `16732105277831` kapuzen-baumwollmantel-mit-fellkragen-627000 [Farbe]: Navy Blau Grau Bottom
- 24 Sitzungen · `15474465866113` elegante-nachtkleid-618800 [Farbe]: Schwarz, Kaki Blume | Schwarz, Lotus
- 20 Sitzungen · `15447919722881` magnetische-lesebrille-zum-umhangen-601100 [Farbe]: 325 degrees-Schwarz Frame Rot Rope | 325 degrees-Schwarz Frame Grau Rope | 325 degrees-Braun Frame Schwarz Rope | 325 degrees-Grau Frame Rot Rope | 350 degrees-Schwarz Frame Rot Rope | 350 degrees-Schwarz Frame Grau Rope
- 20 Sitzungen · `15475023675777` sofa-kissenhulle-im-minimalistischen-design-639300 [Farbe]: Dudu Pink-45X45cm Pillow With Core | Dudu Pink-30X50cm Waist Pillow With Core | Denim Blau-45X45cm Pillow With Core | Denim Blau-30X50cm Waist Pillow With Core
- 20 Sitzungen · `16809412854151` wollmischmantel-mit-kunstfellkragen-611600 [Farbe]: Grau European Size | Navy Blau European Code
- 18 Sitzungen · `16818547458439` herrenpullover-mit-hemdkragen-und-fleece-611000 [Farbe]: Smoky
- 17 Sitzungen · `15466876666241` wasserdichter-outdoor-jacket-632700 [Farbe]: Python Pattern
- 17 Sitzungen · `15470075871617` cotton-bettbezug-614900 [Ausführung]: Himmelblau And A Half Meters | Vanilla Color
- 14 Sitzungen · `15450855440769` spaghetti-strap-jumpsuit-fur-sport-yoga-249216 [Farbe]: Fluorescent Rosa
- 14 Sitzungen · `16765147611527` outdoor-sports-herren-suede-low-top-wanderschu-646400 [Farbe]: New Grau | New Olivgrün

## D · Besuchte Seiten mit «Set 1 / Set 2 …» ohne Inhaltsangabe (nur melden)

> Die Nummer unterscheidet die Pakete, sagt aber nicht, was drin ist. Das steht nur beim Lieferanten (Variantenbild/Preis) — umbenennen z. B. in «Set 1: Rasierer + 2 Köpfe».

- 24 Sitzungen · `16798895702407` armelloses-v-neck-kleid-mit-langem-cardigan-715776 [Farbe]: Kleid, Khaki | Schwarz, Trägerkleid | Blau, Trägerkleid | Weiss, Trägerkleid | Cardigan, Khaki | Schwarzer Cardigan | Blauer Cardigan | Weisser Cardigan

## E · Häufigste unbekannte Wörter (daraus wächst die Tabelle — nur mit EINER Lesart aufnehmen)

`carbon` 18, `elegant` 14, `lotus` 10, `avocado` 10, `water` 10, `perforated` 10, `oxford` 10, `kaki` 9, `four` 9, `basic` 9, `degrees` 8, `rope` 8, `stone` 8, `cherry` 7, `sunflower` 7, `wardrobe` 7, `color` 6, `obsidian` 6, `hot` 6, `washed` 6, `blossom` 6, `universal` 6, `core` 5, `⟨satzbau:adjektiv-vor-nomen⟩` 5, `deep` 5, `night` 5, `high` 5, `rock` 5, `mango` 5, `tea` 4, `machine` 4, `halskette` 4, `fog` 4, `mokka` 4, `ice` 4, `skin` 4, `fiber` 4, `fruit` 4, `moonlight` 4, `end` 4, `handle` 3, `one` 3, `c1color` 3, `c2color` 3, `c3color` 3, `c4color` 3, `c5color` 3, `milk` 3, `cocoa` 3, `pearl` 3, `raw` 3, `zifferblatt` 3, `facelift` 3, `knives` 3, `pendant` 3, `forged` 3, `straight` 3, `tree` 3, `1er` 3, `langsamfutter` 3

