# Englische Lieferanten-Variantenwerte — Bericht

> Werkzeug: `automation/variant_value_clean.py` (täglich im Aufseher). Durchgang seit 2026-12-28 17:40 UTC, Stand 2026-12-28 17:44 UTC — **läuft noch (Zahlen sind Zwischenstand)**.

> Übersetzt wird nur, wenn JEDES Wort eines Werts bekannt ist (farben_de.json, Farbkomposition, Begriffstabellen im Skript). Alles andere bleibt stehen und erscheint unten. Jede Umbenennung steht Wert für Wert in `dropship/_variant_value_clean_en.txt` (alt → neu, rückgängig machbar).

## Zahlen

- Produkte gesehen: **1'021**
- Optionen mit englischen Werten (Kandidaten): 15
- Optionen übersetzt: **0** · Werte übersetzt: **0**
- Optionen nur codebereinigt: 0
- Werte mit unbekanntem Wort (unverändert): 25
- Fehler Shopify: 0 · Rückgelesen abweichend: 0
- übersprungen «kleidungsstueck-im-wert»: 2

## A · NUR MELDEN — Kleidungsstück als «Farbe» (Wahl bestellt evtl. eine andere Ware)

> Zwei verschiedene Kleidungsstücke in EINER Option, oder ein Kleidungsstück, das nicht zum Titel passt. Beispiel Jeansjacke: «Blue Coat» / «Blue Pants» — die zweite «Farbe» ist eine Hose. Entscheid am Bild und Preis: Option umbenennen (z. B. «Artikel»: Jacke/Hose) oder Variante entfernen.

- `15448011178369` [Motiv] **T-Shirt mit Print für Damen, 12 Motive** · 21 Sitzungen/30 T — pullover: Schriftzug «Delicious» | Schriftzug «Hoodie» | Schriftzug «Paradise» | Schriftzug «Motors» | Schriftzug «Potro» | Schriftzug «Vintage League» | Hase mit Schrift | California mit Palmen

## B · Kollision nach Übersetzung (nicht geschrieben)

> Die Übersetzung ergäbe zwei gleichlautende Werte (meist «Blue» neben «Blau»). Zusammenlegen ist Sache von `farbwert_dubletten.py` bzw. eines Menschen.

_keine_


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

`degrees` 8, `rope` 8, `lotus` 3, `stierkopf` 2, `european` 2, `schulterdruck` 1, `reiter` 1, `spruch` 1, `sweet` 1, `heart` 1, `lachsrosa` 1, `kaki` 1, `blume` 1, `grid` 1, `covered` 1, `avocado` 1, `size` 1, `code` 1, `carbon` 1, `smoky` 1, `moonlight` 1, `⟨satzbau:adjektiv-vor-nomen⟩` 1

