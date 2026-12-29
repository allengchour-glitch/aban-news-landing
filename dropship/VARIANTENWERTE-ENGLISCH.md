# Englische Lieferanten-Variantenwerte — Bericht

> Werkzeug: `automation/variant_value_clean.py` (täglich im Aufseher). Durchgang seit 2026-12-29 16:42 UTC, Stand 2026-12-29 16:49 UTC — **läuft noch (Zahlen sind Zwischenstand)**.

> Übersetzt wird nur, wenn JEDES Wort eines Werts bekannt ist (farben_de.json, Farbkomposition, Begriffstabellen im Skript). Alles andere bleibt stehen und erscheint unten. Jede Umbenennung steht Wert für Wert in `dropship/_variant_value_clean_en.txt` (alt → neu, rückgängig machbar).

## Zahlen

- Produkte gesehen: **6'027**
- Optionen mit englischen Werten (Kandidaten): 80
- Optionen übersetzt: **0** · Werte übersetzt: **0**
- Optionen nur codebereinigt: 0
- Werte mit unbekanntem Wort (unverändert): 127
- Fehler Shopify: 0 · Rückgelesen abweichend: 0
- übersprungen «kleidungsstueck-im-wert»: 5

## A · NUR MELDEN — Kleidungsstück als «Farbe» (Wahl bestellt evtl. eine andere Ware)

> Zwei verschiedene Kleidungsstücke in EINER Option, oder ein Kleidungsstück, das nicht zum Titel passt. Beispiel Jeansjacke: «Blue Coat» / «Blue Pants» — die zweite «Farbe» ist eine Hose. Entscheid am Bild und Preis: Option umbenennen (z. B. «Artikel»: Jacke/Hose) oder Variante entfernen.

- `15448011178369` [Motiv] **T-Shirt mit Print für Damen, 12 Motive** · 21 Sitzungen/30 T — pullover: Schriftzug «Delicious» | Schriftzug «Hoodie» | Schriftzug «Paradise» | Schriftzug «Motors» | Schriftzug «Potro» | Schriftzug «Vintage League» | Hase mit Schrift | California mit Palmen
- `15447969595777` [Ausführung] **Freizeit Cheongsam Familien-Set im China-Stil** — hose, oberteil · Titel nennt Set: Herren Oberteil | Herren, Shorts | Damen-Shirt | Damen, Rock | Grün Cheongsam Anzug

## B · Kollision nach Übersetzung (nicht geschrieben)

> Die Übersetzung ergäbe zwei gleichlautende Werte (meist «Blue» neben «Blau»). Zusammenlegen ist Sache von `farbwert_dubletten.py` bzw. eines Menschen.

_keine_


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

`degrees` 8, `rope` 8, `hot` 6, `stone` 6, `washed` 6, `core` 4, `machine` 4, `elegant` 4, `kaki` 3, `handle` 3, `one` 3, `fog` 3, `c1color` 3, `c2color` 3, `c3color` 3, `c4color` 3, `c5color` 3, `ice` 3, `skin` 3, `pearl` 3, `zifferblatt` 3, `facelift` 3, `stierkopf` 2, `lotus` 2, `sweet` 2, `dudu` 2, `waist` 2, `european` 2, `⟨satzbau:adjektiv-vor-nomen⟩` 2, `extended` 2, `pinseltasche` 2, `smoke` 2, `making` 2, `use` 2, `carbon` 2, `copperplated` 2, `deep` 2, `mokka` 2, `c6color` 2, `melting` 2, `avocado` 2, `cocoa` 2, `imitation` 2, `ab` 2, `schulterdruck` 1, `reiter` 1, `spruch` 1, `heart` 1, `lachsrosa` 1, `bottom` 1, `blume` 1, `size` 1, `code` 1, `smoky` 1, `python` 1, `half` 1, `meters` 1, `vanilla` 1, `color` 1, `fluorescent` 1

