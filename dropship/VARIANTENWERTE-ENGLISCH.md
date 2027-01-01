# Englische Lieferanten-Variantenwerte — Bericht

> Werkzeug: `automation/variant_value_clean.py` (täglich im Aufseher). Durchgang seit 2026-12-31 16:27 UTC, Stand 2027-01-01 08:16 UTC — **läuft noch (Zahlen sind Zwischenstand)**.

> Übersetzt wird nur, wenn JEDES Wort eines Werts bekannt ist (farben_de.json, Farbkomposition, Begriffstabellen im Skript). Alles andere bleibt stehen und erscheint unten. Jede Umbenennung steht Wert für Wert in `dropship/_variant_value_clean_en.txt` (alt → neu, rückgängig machbar).

## Zahlen

- Produkte gesehen: **12'655**
- Optionen mit englischen Werten (Kandidaten): 194
- Optionen übersetzt: **0** · Werte übersetzt: **0**
- Optionen nur codebereinigt: 0
- Werte mit unbekanntem Wort (unverändert): 294
- Fehler Shopify: 0 · Rückgelesen abweichend: 0
- übersprungen «kleidungsstueck-im-wert»: 8
- übersprungen «kollision-nach-uebersetzung»: 2

## A · NUR MELDEN — Kleidungsstück als «Farbe» (Wahl bestellt evtl. eine andere Ware)

> Zwei verschiedene Kleidungsstücke in EINER Option, oder ein Kleidungsstück, das nicht zum Titel passt. Beispiel Jeansjacke: «Blue Coat» / «Blue Pants» — die zweite «Farbe» ist eine Hose. Entscheid am Bild und Preis: Option umbenennen (z. B. «Artikel»: Jacke/Hose) oder Variante entfernen.

- `15448011178369` [Motiv] **T-Shirt mit Print für Damen, 12 Motive** · 21 Sitzungen/30 T — pullover: Schriftzug «Delicious» | Schriftzug «Hoodie» | Schriftzug «Paradise» | Schriftzug «Motors» | Schriftzug «Potro» | Schriftzug «Vintage League» | Hase mit Schrift | California mit Palmen

## B · Kollision nach Übersetzung (nicht geschrieben)

> Die Übersetzung ergäbe zwei gleichlautende Werte (meist «Blue» neben «Blau»). Zusammenlegen ist Sache von `farbwert_dubletten.py` bzw. eines Menschen.

- `15450840596865` [Farbe] kompression-shorts-mit-taschen-ebe7fd: Weissweiss → Weiss; Schwarzschwarz → Schwarz
- `15454235689345` [Farbe] high-waist-yoga-pants-mit-beutlifting-effekt-632800: Kaffeebraun-Braun → Kaffeebraun

## C · Besuchte Seiten: Werte, die stehen blieben (unbekanntes Wort)

- 40 Sitzungen · `16809562603911` langarm-babybody-aus-reiner-baumwolle-624448 [Motiv]: Spruch Sweet Heart, Lachsrosa
- 40 Sitzungen · `16811571937671` casual-fashion-langesleeve-t-shirt-615800 [Farbe]: Olive, Stierkopf, Schulterdruck | Olive, Reiter, Ethnoärmel | Olive, Stierkopf, Ethnoärmel
- 30 Sitzungen · `15460672471425` tang-anzug-top-mit-3d-digitaldruck-607300 [Farbe]: Lotus
- 26 Sitzungen · `15497442165121` velo-freizeit-schuh-mit-gummi-sohle-238848 [Farbe]: Mountain bottom orange | Rainbow highway lock
- 25 Sitzungen · `16812501467527` mikrofaser-sandalen-mit-flachem-absatz-605376 [Farbe]: Melanin surface
- 24 Sitzungen · `15474465866113` elegante-nachtkleid-618800 [Farbe]: Schwarz, Kaki Blume | Schwarz, Lotus
- 23 Sitzungen · `16809412854151` wollmischmantel-mit-kunstfellkragen-611600 [Farbe]: Grau European Size | Navy Blau European Code
- 20 Sitzungen · `15447919722881` magnetische-lesebrille-zum-umhangen-601100 [Farbe]: 325 degrees-Schwarz Frame Rot Rope | 325 degrees-Schwarz Frame Grau Rope | 325 degrees-Braun Frame Schwarz Rope | 325 degrees-Grau Frame Rot Rope | 350 degrees-Schwarz Frame Rot Rope | 350 degrees-Schwarz Frame Grau Rope
- 20 Sitzungen · `15475023675777` sofa-kissenhulle-im-minimalistischen-design-639300 [Farbe]: Dudu Pink-45X45cm Pillow With Core | Dudu Pink-30X50cm Waist Pillow With Core | Denim Blau-45X45cm Pillow With Core | Denim Blau-30X50cm Waist Pillow With Core
- 19 Sitzungen · `15449108840833` leichter-sonnen-kimono-fur-paare-620800 [Farbe]: Pink Peacock
- 19 Sitzungen · `15470075871617` cotton-bettbezug-614900 [Farbe]: Chamomile Gelb Half Rice
- 18 Sitzungen · `16818547458439` herrenpullover-mit-hemdkragen-und-fleece-611000 [Farbe]: Smoky
- 16 Sitzungen · `16612790632839` milan-magnetisches-armbandband-aus-edelstahl-653504 [Modell]: Watch 4 Classic

## D · Besuchte Seiten mit «Set 1 / Set 2 …» ohne Inhaltsangabe (nur melden)

> Die Nummer unterscheidet die Pakete, sagt aber nicht, was drin ist. Das steht nur beim Lieferanten (Variantenbild/Preis) — umbenennen z. B. in «Set 1: Rasierer + 2 Köpfe».

- 24 Sitzungen · `16798895702407` armelloses-v-neck-kleid-mit-langem-cardigan-715776 [Farbe]: Kleid, Khaki | Schwarz, Trägerkleid | Blau, Trägerkleid | Weiss, Trägerkleid | Cardigan, Khaki | Schwarzer Cardigan | Blauer Cardigan | Weisser Cardigan

## E · Häufigste unbekannte Wörter (daraus wächst die Tabelle — nur mit EINER Lesart aufnehmen)

`carbon` 18, `elegant` 13, `water` 10, `perforated` 10, `four` 9, `degrees` 8, `rope` 8, `stone` 7, `basic` 7, `sunflower` 7, `wardrobe` 7, `obsidian` 6, `washed` 6, `universal` 6, `core` 5, `night` 5, `avocado` 5, `high` 5, `lotus` 4, `machine` 4, `halskette` 4, `fog` 4, `mokka` 4, `ice` 4, `fiber` 4, `⟨satzbau:nomen-vor-farbe⟩` 4, `moonlight` 4, `rock` 4, `end` 4, `kaki` 3, `handle` 3, `one` 3, `deep` 3, `c1color` 3, `c2color` 3, `c3color` 3, `c4color` 3, `c5color` 3, `skin` 3, `milk` 3, `cocoa` 3, `pearl` 3, `cherry` 3, `blossom` 3, `facelift` 3, `⟨satzbau:adjektiv-vor-nomen⟩` 3, `knives` 3, `forged` 3, `tea` 3, `langsamfutter` 3, `sweet` 2, `stierkopf` 2, `european` 2, `dudu` 2, `waist` 2, `extended` 2, `pinseltasche` 2, `smoke` 2, `making` 2, `use` 2

