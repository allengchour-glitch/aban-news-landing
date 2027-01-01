# Englische Lieferanten-Variantenwerte — Bericht

> Werkzeug: `automation/variant_value_clean.py` (täglich im Aufseher). Durchgang seit 2026-12-31 16:27 UTC, Stand 2027-01-01 20:30 UTC — **läuft noch (Zahlen sind Zwischenstand)**.

> Übersetzt wird nur, wenn JEDES Wort eines Werts bekannt ist (farben_de.json, Farbkomposition, Begriffstabellen im Skript). Alles andere bleibt stehen und erscheint unten. Jede Umbenennung steht Wert für Wert in `dropship/_variant_value_clean_en.txt` (alt → neu, rückgängig machbar).

## Zahlen

- Produkte gesehen: **39'606**
- Optionen mit englischen Werten (Kandidaten): 490
- Optionen übersetzt: **1** · Werte übersetzt: **2**
- Optionen nur codebereinigt: 0
- Werte mit unbekanntem Wort (unverändert): 807
- Fehler Shopify: 0 · Rückgelesen abweichend: 0
- übersprungen «kleidungsstueck-im-wert»: 14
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

`elegant` 50, `carbon` 31, `avocado` 30, `high` 29, `one` 26, `french` 24, `basic` 22, `×` 16, `2er` 15, `speed` 15, `hard` 15, `disk` 15, `tea` 13, `ink` 13, `water` 12, `four` 12, `moonlight` 12, `watch` 11, `lotus` 10, `kaki` 10, `obsidian` 10, `perforated` 10, `rock` 10, `end` 10, `3er` 10, `oxford` 10, `rope` 9, `⟨satzbau:nomen-vor-farbe⟩` 9, `sunflower` 9, `star` 9, `cloud` 9, `degrees` 8, `two` 8, `stone` 8, `you` 8, `⟨satzbau:adjektiv-vor-nomen⟩` 7, `wardrobe` 7, `happy` 7, `twilight` 7, `support` 7, `halsband` 7, `schwamm` 7, `elevator` 7, `4er` 6, `fog` 6, `night` 6, `ice` 6, `washed` 6, `universal` 6, `hand` 6, `nur` 6, `heart` 5, `surface` 5, `core` 5, `halskette` 5, `⟨satzbau:praeposition⟩` 5, `deep` 5, `skin` 5, `pearl` 5, `cherry` 5

