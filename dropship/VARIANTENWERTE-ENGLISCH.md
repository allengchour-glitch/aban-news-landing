# Englische Lieferanten-Variantenwerte — Bericht

> Werkzeug: `automation/variant_value_clean.py` (täglich im Aufseher). Durchgang seit 2026-12-02 12:00 UTC, Stand 2026-12-02 12:01 UTC — **läuft noch (Zahlen sind Zwischenstand)**.

> Übersetzt wird nur, wenn JEDES Wort eines Werts bekannt ist (farben_de.json, Farbkomposition, Begriffstabellen im Skript). Alles andere bleibt stehen und erscheint unten. Jede Umbenennung steht Wert für Wert in `dropship/_variant_value_clean_en.txt` (alt → neu, rückgängig machbar).

## Zahlen

- Produkte gesehen: **1'000**
- Optionen mit englischen Werten (Kandidaten): 12
- Optionen übersetzt: **0** · Werte übersetzt: **0**
- Optionen nur codebereinigt: 0
- Werte mit unbekanntem Wort (unverändert): 129
- Fehler Shopify: 0 · Rückgelesen abweichend: 0

## A · NUR MELDEN — Kleidungsstück als «Farbe» (Wahl bestellt evtl. eine andere Ware)

> Zwei verschiedene Kleidungsstücke in EINER Option, oder ein Kleidungsstück, das nicht zum Titel passt. Beispiel Jeansjacke: «Blue Coat» / «Blue Pants» — die zweite «Farbe» ist eine Hose. Entscheid am Bild und Preis: Option umbenennen (z. B. «Artikel»: Jacke/Hose) oder Variante entfernen.

_keine_


## B · Kollision nach Übersetzung (nicht geschrieben)

> Die Übersetzung ergäbe zwei gleichlautende Werte (meist «Blue» neben «Blau»). Zusammenlegen ist Sache von `farbwert_dubletten.py` bzw. eines Menschen.

_keine_


## C · Besuchte Seiten: Werte, die stehen blieben (unbekanntes Wort)

- 10 Sitzungen · `15449407783297` selbstreinigende-haarburste-894400 [Farbe]: Elegant Weiss | Elegant Weiss 2 Stk
- 3 Sitzungen · `15450839122305` kristall-tischlampe-mit-touch-funktion-775808 [Ausführung]: Transparent-Plugin models three colors-USB | Transparent-Charging touch 3colors-USB | Transparent-Plugin models 16colors-USB | Amber-Plugin models three colors-USB | Amber-Charging touch 3colors-USB | Amber-Plugin models 16colors-USB
- 2 Sitzungen · `15500936937857` uv-led-nagellampe-mit-akku-606800 [Ausführung]: Weiss Light EU | Silber Diamant Light EU
- 1 Sitzungen · `15472047456641` herzring-aus-titanstahl-mit-zirkonia-617300 [Farbe]: Gold Powder Drill-6 | Gold Powder Drill-7 | Gold Powder Drill-8 | Gold Powder Drill-9 | Golden White Diamond-6 | Golden White Diamond-7
- 1 Sitzungen · `16613787468167` anti-statischer-arbeitsschuh-mit-flyknit-obert-629300 [Farbe]: Size 41696 Black And Red-41-696 Black And Red | Size 42696 Black And Red-42-696 Black And Red | Size 43696 Black And Red-43-696 Black And Red | Size 44696 Black And Red-44-696 Black And Red | Size 45696 Black And Red-45-696 Black And Red | Size 46696 Black And Red-46-696 Black And Red
- 1 Sitzungen · `15509389246849` dekorativer-wandfacher-aus-bambus-626500 [Grösse]: 75x150cm Gradient powder
- 1 Sitzungen · `15459837510017` goldene-kreuzkette-634200 [Farbe]: 18K Shiny Bead Chain | 18K Round Snake Chain | 18K Square Snake Chain | 18K Flat S Chain | 18K Hammered Square Chain | Rose Gold Shiny Bead Chain
- 1 Sitzungen · `16610395160967` faltbare-babybadewanne-mit-temperaturanzeige-458112 [Farbe]: Star Schwimmmatte
- 1 Sitzungen · `15414490399105` oversized-sonnenbrille-street-getont-square-style-3-farben [Farbe]: Transparent-Tea
- 1 Sitzungen · `16615704756615` stickbild-set-fur-fotorahmen-blumenmuster-629900 [Grösse]: 25x25cm Without Stamp Pin | 25x25cm Including Stamp Pin
- 1 Sitzungen · `15483793768833` haarentferner-106496 [Farbe]: Bright pink-Colorful package | Bright pink-OPP packaging | Shiny gold-Colorful package | Shiny gold-OPP packaging | 2pcs Matt white-OPP packaging | 3pcs Matt white-OPP packaging
- 1 Sitzungen · `16608455655815` butterfly-auto-sitzbezug-aus-baumwolle-566528 [Modell]: Four Paare

## D · Besuchte Seiten mit «Set 1 / Set 2 …» ohne Inhaltsangabe (nur melden)

> Die Nummer unterscheidet die Pakete, sagt aber nicht, was drin ist. Das steht nur beim Lieferanten (Variantenbild/Preis) — umbenennen z. B. in «Set 1: Rasierer + 2 Köpfe».

- 10 Sitzungen · `15449407783297` selbstreinigende-haarburste-894400 [Farbe]: Weiss, gepresste Haarentfernung | Schwarzgold | Elegant Weiss | Schwarzlila | Schwarz-Gold Set | Set · Weiss | Schwarz-Lila Set | Rosenrot, gepresste Haarentfernung
- 1 Sitzungen · `15483793768833` haarentferner-106496 [Farbe]: Bright pink-Colorful package | Bright pink-OPP packaging | Glänzendes Schwarz, Bunte Verpackung | Glänzendes Schwarz, OPP Verpackung | Glänzendes Dunkelblau, Bunte Verpackung | Glänzendes Dunkelblau, OPP Verpackung | Glänzendes Silber, Bunte Verpackung | Glänzendes Silber, OPP Verpackung

## E · Häufigste unbekannte Wörter (daraus wächst die Tabelle — nur mit EINER Lesart aufnehmen)

`diamond` 36, `⟨satzbau:adjektiv-vor-nomen⟩` 29, `opp` 20, `chain` 16, `size` 6, `snake` 6, `powder` 5, `plugin` 4, `models` 4, `drill` 4, `bright` 4, `bead` 3, `elegant` 2, `three` 2, `touch` 2, `modelle` 2, `light` 2, `hammered` 2, `pin` 2, `stk` 1, `drei` 1, `diamant` 1, `cross` 1, `starry` 1, `star` 1, `schwimmmatte` 1, `tea` 1, `including` 1, `four` 1, `paare` 1

