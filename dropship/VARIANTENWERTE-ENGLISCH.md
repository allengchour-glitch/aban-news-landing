# Englische Lieferanten-Variantenwerte — Bericht

> Werkzeug: `automation/variant_value_clean.py` (täglich im Aufseher). Durchgang seit 2026-12-30 17:39 UTC, Stand 2026-12-30 18:13 UTC — **läuft noch (Zahlen sind Zwischenstand)**.

> Übersetzt wird nur, wenn JEDES Wort eines Werts bekannt ist (farben_de.json, Farbkomposition, Begriffstabellen im Skript). Alles andere bleibt stehen und erscheint unten. Jede Umbenennung steht Wert für Wert in `dropship/_variant_value_clean_en.txt` (alt → neu, rückgängig machbar).

## Zahlen

- Produkte gesehen: **59'435**
- Optionen mit englischen Werten (Kandidaten): 705
- Optionen übersetzt: **0** · Werte übersetzt: **0**
- Optionen nur codebereinigt: 0
- Werte mit unbekanntem Wort (unverändert): 1'133
- Fehler Shopify: 0 · Rückgelesen abweichend: 0
- übersprungen «kleidungsstueck-im-wert»: 21
- übersprungen «kollision-nach-uebersetzung»: 2

## A · NUR MELDEN — Kleidungsstück als «Farbe» (Wahl bestellt evtl. eine andere Ware)

> Zwei verschiedene Kleidungsstücke in EINER Option, oder ein Kleidungsstück, das nicht zum Titel passt. Beispiel Jeansjacke: «Blue Coat» / «Blue Pants» — die zweite «Farbe» ist eine Hose. Entscheid am Bild und Preis: Option umbenennen (z. B. «Artikel»: Jacke/Hose) oder Variante entfernen.

- `15448011178369` [Motiv] **T-Shirt mit Print für Damen, 12 Motive** · 21 Sitzungen/30 T — pullover: Schriftzug «Delicious» | Schriftzug «Hoodie» | Schriftzug «Paradise» | Schriftzug «Motors» | Schriftzug «Potro» | Schriftzug «Vintage League» | Hase mit Schrift | California mit Palmen
- `15447969595777` [Ausführung] **Freizeit Cheongsam Familien-Set im China-Stil** — hose, oberteil · Titel nennt Set: Herren Oberteil | Herren, Shorts | Damen-Shirt | Damen, Rock | Grün Cheongsam Anzug
- `16614832112007` [Farbe] **Halloween Kostümkleid Set** — rock · Titel nennt Set: 8735 One Skirt | 8735, Einzelner Umhang | 8735 Skirt Cloak
- `16615656194439` [Farbe] **Petticoat aus Tüll** — jacke, oberteil, rock: Top Skirt Blazer | Oberteil, Rock, Bluse, Ärmel | Schwarz, Rockstütze
- `16798126735751` [Farbe] **Baby Strampler Set aus Baumwolle, 2-teilig** — jacke, overall · Titel nennt Set: Red coat | Baby romper

## B · Kollision nach Übersetzung (nicht geschrieben)

> Die Übersetzung ergäbe zwei gleichlautende Werte (meist «Blue» neben «Blau»). Zusammenlegen ist Sache von `farbwert_dubletten.py` bzw. eines Menschen.

- `15450840596865` [Farbe] kompression-shorts-mit-taschen-ebe7fd: Weissweiss → Weiss; Schwarzschwarz → Schwarz
- `15454235689345` [Farbe] high-waist-yoga-pants-mit-beutlifting-effekt-632800: Kaffeebraun-Braun → Kaffeebraun

## C · Besuchte Seiten: Werte, die stehen blieben (unbekanntes Wort)

- 36 Sitzungen · `16811571937671` casual-fashion-langesleeve-t-shirt-615800 [Farbe]: Olive, Stierkopf, Schulterdruck | Olive, Reiter, Ethnoärmel | Olive, Stierkopf, Ethnoärmel
- 33 Sitzungen · `16809562603911` langarm-babybody-aus-reiner-baumwolle-624448 [Motiv]: Spruch Sweet Heart, Lachsrosa
- 29 Sitzungen · `15460672471425` tang-anzug-top-mit-3d-digitaldruck-607300 [Farbe]: Lotus
- 27 Sitzungen · `16732105277831` kapuzen-baumwollmantel-mit-fellkragen-627000 [Farbe]: Navy Blau Grau Bottom
- 24 Sitzungen · `15474465866113` elegante-nachtkleid-618800 [Farbe]: Schwarz, Kaki Blume | Schwarz, Lotus
- 21 Sitzungen · `16809412854151` wollmischmantel-mit-kunstfellkragen-611600 [Farbe]: Grau European Size | Navy Blau European Code
- 20 Sitzungen · `15475023675777` sofa-kissenhulle-im-minimalistischen-design-639300 [Farbe]: Dudu Pink-45X45cm Pillow With Core | Dudu Pink-30X50cm Waist Pillow With Core | Denim Blau-45X45cm Pillow With Core | Denim Blau-30X50cm Waist Pillow With Core
- 20 Sitzungen · `15447919722881` magnetische-lesebrille-zum-umhangen-601100 [Farbe]: 325 degrees-Schwarz Frame Rot Rope | 325 degrees-Schwarz Frame Grau Rope | 325 degrees-Braun Frame Schwarz Rope | 325 degrees-Grau Frame Rot Rope | 350 degrees-Schwarz Frame Rot Rope | 350 degrees-Schwarz Frame Grau Rope
- 18 Sitzungen · `16818547458439` herrenpullover-mit-hemdkragen-und-fleece-611000 [Farbe]: Smoky
- 16 Sitzungen · `16612790632839` milan-magnetisches-armbandband-aus-edelstahl-653504 [Modell]: Watch 4 Classic
- 14 Sitzungen · `15478612459905` tulpen-diffuser-stein-fur-aromatherapie-600900 [Ausführung]: Karte «Happy new year» | Rose-Happy new year-French Classic | Rose-Love you-French Classic | Rose-Thank you-French Classic | Twilight-Best wishes-French Classic | Twilight-Blank Card-French Classic
- 14 Sitzungen · `15510926918017` dunne-yogamatte-aus-naturkautschuk-883904 [Farbe]: Glücks-Lotus

## D · Besuchte Seiten mit «Set 1 / Set 2 …» ohne Inhaltsangabe (nur melden)

> Die Nummer unterscheidet die Pakete, sagt aber nicht, was drin ist. Das steht nur beim Lieferanten (Variantenbild/Preis) — umbenennen z. B. in «Set 1: Rasierer + 2 Köpfe».

- 24 Sitzungen · `16798895702407` armelloses-v-neck-kleid-mit-langem-cardigan-715776 [Farbe]: Kleid, Khaki | Schwarz, Trägerkleid | Blau, Trägerkleid | Weiss, Trägerkleid | Cardigan, Khaki | Schwarzer Cardigan | Blauer Cardigan | Weisser Cardigan

## E · Häufigste unbekannte Wörter (daraus wächst die Tabelle — nur mit EINER Lesart aufnehmen)

`elegant` 65, `avocado` 39, `carbon` 37, `one` 33, `lotus` 32, `high` 32, `basic` 31, `french` 24, `2er` 19, `watch` 17, `obsidian` 17, `water` 16, `×` 16, `kaki` 15, `tea` 15, `four` 15, `moonlight` 15, `star` 15, `speed` 15, `hard` 15, `disk` 15, `ink` 14, `rock` 13, `sunflower` 13, `3er` 13, `skin` 12, `end` 12, `rope` 11, `two` 10, `perforated` 10, `oxford` 10, `⟨satzbau:adjektiv-vor-nomen⟩` 9, `cloud` 9, `starlight` 9, `touchpanels` 9, `degrees` 8, `you` 8, `4er` 8, `fog` 8, `stone` 8, `1er` 8, `5er` 8, `schnittstelle` 8, `happy` 7, `twilight` 7, `optik` 7, `⟨satzbau:praeposition⟩` 7, `night` 7, `ice` 7, `cherry` 7, `blossom` 7, `raw` 7, `royal` 7, `wardrobe` 7, `all` 7, `full` 7, `support` 7, `halsband` 7, `schwamm` 7, `elevator` 7

