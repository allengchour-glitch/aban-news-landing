# Ohrclip-Rest (Folgeaufgabe 24) — 17.12.2026

Auftrag: `dropship/alle-aufgaben-0612/FOLGEAUFGABEN.md` Punkt 24; Vorgeschichte Journal 06.12. Welle 1 Punkt 7 (`automation/ohrclip_titel_0612.py`), QA-Bericht `dropship/LANDESEITEN-QA-0312-BERICHT.md` B25 / Entscheid 7.

## Messung (live, 17.12. ~00:30 UTC)

Quelle: Kandidaten aus dem Export `/tmp/versprechen_export.jsonl` (16.12. 20:42) ∪ Shopify-Suche (Ohrclip, Ohrklemme(n), clip-on, «ohne Ohrloch»), jedes Produkt live gelesen (Titel, Text, SEO, Bild-Alts). 30 Produkte, alle aktiv, 23 mit Treffer.

| Zahl | vorher | nachher |
|---|---|---|
| (a) aktive Produkte, die «ohne Ohrloch» **versprechen** (verneinte Klarstellung «nicht automatisch ohne Ohrloch» der 5 Fälle vom 06.12. nicht mitgezählt) | 2 | 1 (Conch-Cuff, belegt richtig) |
| davon falsch (Fotos zeigen Ohrloch-Schmuck) | 1 | 0 |
| (b) Bild-Alt-Texte mit «Ohrclip/Ohrklemme», deren Produkttitel kein Clip mehr ist | 0 (die 35 vom 06.12. hat der Tageslauf `alt_titel_abgleich.py` in `versprechen_kette.sh` schon angeglichen) | 0 |
| Alt-Texte «Ohrklemmen» beim Old-Money-Set (eigenes Schema «– Ansicht N», das `alt_titel_abgleich.py` nicht kennt) | 7 | 0 |

`alt_titel_abgleich.py` läuft täglich (Kette `automation/versprechen_kette.sh`, gestartet aus `fixer_keepalive.sh`; letzter Lauf 16.12. 13:46–13:49 UTC: 64 Produkte, 447 Alt-Texte, 0 Fehler). Ein Handlauf war nicht nötig: der Trockenlauf-Befund (b) war 0.

## Befund je Produkt

**`vergoldete-mehrlagige-conch-ohrklemmen-626400`** (gid 15506707153281) — **Klemme, Aussage stimmt, nichts geändert.**
Bild 1 und 3: offene, mehrlagige Manschette ohne Stecker oder Bügel; Bild 2: am Conch (Ohrmuschel) getragen, kein Durchstich; Bild 4 und 5: am oberen Ohrrand bzw. Conch, der Ohrschmuck im Ohrläppchen ist Styling; Bild 6: zwei offene Manschetten. CJ (pid 2605190631171626400): «Gold-plated Beaded Multi-layer Conch Earrings», Beschreibung «Earring Type: Cuff Earrings» (die CJ-Kategorie «Rings» und der chinesische Name «开口戒指» = offener Ring sind ein Lieferanten-Fehler, die Fotos und die englische Angabe zeigen einen Ear-Cuff). «Keine Ohrlöcher nötig» bleibt.

**`old-money-style-ohrklemmen-mit-perlmutt-224514`** (gid 15448902369665, 7 Modelle) — **keine Klemmen, Ohrloch nötig → korrigiert.**
Bild 3: Ohrhänger mit Haken (Fischhaken); Bild 6: Huggie-Creole mit Anhänger; Bild 4 und 5: Stecker, durch die Verkaufskarte gesteckt (Bild 5 trägt zudem die Lieferantenkarte «Export to HongKong»); Bild 1, 2, 7: Ohrstecker-Optik, kein Klemmbügel zu sehen. CJ (pid 2072920108652224514, SKU CJLX2965841): «Old Money Style Natural White MOP Ear Cuffs …», Namen «Women's Dangle Earrings», keine Beschreibung — das Wort «Ear Cuffs» ist dieselbe Falle wie am 06.12. («Ear Clip» = Huggie): die Fotos gewinnen.

| Feld | alt | neu |
|---|---|---|
| Titel | Old Money Style Ohrklemmen mit Perlmutt | Old Money Style Ohrringe mit Perlmutt |
| Text Satz 1 | Diese eleganten Ohrklemmen im «Old Money Style» … | Diese eleganten Ohrringe im «Old Money Style» … |
| Text Satz 3 | Die Ohrklemmen sind so konzipiert, dass sie ohne Ohrlöcher getragen werden können und bieten eine komfortable Passform. | Es sind Ohrringe für Ohrlöcher (Stecker, Haken oder Creole, je nach Modell) und keine Ohrklemmen; den Verschluss siehst du auf den Bildern. |
| Liste | Keine Ohrlöcher erforderlich | Für Ohrlöcher: Stecker, Haken oder Creole je nach Modell |
| SEO-Titel / -Beschreibung | … Ohrklemmen … | … Ohrringe … |
| 7 Bild-Alts | Old Money Style Ohrklemmen mit Perlmutt[ – Ansicht N] | Old Money Style Ohrringe mit Perlmutt[ – Ansicht N] |

Unverändert: Handle, Preis, Varianten, Tags (auch `sort-creolen-ohrclips`), Bilder, Fuss (Sorglos-Kasten, Cross-Sell, Marker). FR-Übersetzungen: keine vorhanden (beide Produkte, gemessen). Geschrieben 17.12. ~00:36 UTC unter dem Text-Schloss, zurückgelesen: gleich.

Werkzeug `automation/ohrloch_rest_1712.py` (Selbsttest 9/9, Trockenlauf Standard). Sicherung `dropship/ohrclip-rest-1712/vorher.json` (nur Produktdaten).
**Rückweg:** `SCHARF=1 python3 automation/ohrloch_rest_1712.py --zurueck` (stellt nur her, wenn das Produkt noch genau so steht wie geschrieben; Trockenlauf geprüft).

## Wächter

Neu `automation/ohrloch_versprechen_wache.py` (nur lesen): aktive Produkte mit nicht verneintem «ohne Ohrloch / kein(e) Ohrloch/Ohrlöcher» in Titel, Text oder SEO →
* ⚠️ `kein-clip-wort`: Titel ohne Clip/Klemme/Magnet/Cuff/Manschette;
* ⚠️ `ungesichtet`: Titel MIT solchem Wort, Handle aber nicht in `GESICHTET` (Lehre heute: auch «Ohrklemmen» im Titel kam vom CJ-Namen und war falsch).

Selbsttest 11 Kanarien (5 positiv, 6 negativ inkl. Klarstellungssatz, «nicht ohne Ohrloch», Ohrlochstecher, Ohrlochkissen); Gegenprobe am echten Vorher-Stand des Old-Money-Sets → `ungesichtet`; Mutationsprobe 4/4 (Verneinung aus, Clip-Liste leer, GESICHTET leer, Versprechen-Muster eng). Live 17.12.: «OHRLOCH-VERSPRECHEN: ok — 9 Treffer der Suche, 1 mit «ohne Ohrloch», alle mit Klemm-/Clip-Wort und gesichtet». Täglich über `tools/taegliche_pruefungen.py` (Zeilen OHRLOCH-VERSPRECHEN-TEST und OHRLOCH-VERSPRECHEN; Selbsttest des Tagesblocks 217 Prüfungen ok).

## Offen (nicht Teil dieses Auftrags)

* Drei Ohrring-Texte nennen «Ohrclip» als Trageoption, ohne «ohne Ohrloch» zu versprechen: `ethnische-ohrringe-628300` («als Ohrring oder als Ohrclip»), `damen-ohrringe-mit-zirkonia-zweifarbig-611300` («einzelne Ohrclips»), `gold-perlen-ohrringe-aus-304-edelstahl-604200` («Tragekomfort durch einen Ohrclip»). Fotos ungesichtet.
* `schmetterling-ohrclip-ohrhaken-486336` (Ear-Climber, 06.12. gesichtet) heisst weiter «Ohrclip» — bewusst so belassen.
* Old-Money-Set Bild 5 zeigt die Lieferantenkarte «Export to HongKong» (Fremdtext im Galeriebild).
* Quelle (Importer/Prompt): CJ «Ear Clip»/«Ear Cuffs» wird weiter zu «Ohrclip/Ohrklemme» übersetzt; der Wächter fängt nur das «ohne Ohrloch»-Versprechen, nicht den Titel selbst (B25 Stufe 3 im QA-Bericht).

## Nachtrag 17.12.2026 ~01:00 UTC: Prüfer-Befund «ohne Piercing»
Der unabhängige Prüfer fand eine Lücke im Wächter: Dasselbe Versprechen mit «ohne Piercing» / «Kein Piercing nötig» sah er nicht. Zwei aktive Produkte waren betroffen. Kontaktbogen gesichtet:
- `ear-cuffs-papillon-blauer-schmetterling`: Alle 7 Bilder zeigen Ohrstecker (Rose/Schmetterling), keinen Cuff. Neuer Titel «Ohrstecker «Papillon» – blauer Schmetterling», Text/SEO/7 Alts angepasst, Tag `sort-creolen-ohrclips` entfernt.
- `herzformiger-strass-ohrknochen-clip-656900`: Klapp-Huggies mit Scharnier (Bild 1/6). Neuer Titel «Herzförmige Strass-Huggie-Ohrringe», Text/SEO/7 Alts angepasst, falscher Tag `sonnenbrille` entfernt.
Werkzeug `automation/ohrloch_piercing_1712.py` (Trockenlauf Standard, Sicherung `dropship/ohrclip-rest-1712/piercing_vorher.json`, Rückweg `SCHARF=1 … --zurueck`), zurückgelesen 2/2 gleich.
Wächter erweitert: Suchwort «Piercing», Muster `ohne|kein(e) … Piercing(s)`, Titel-Wort «fake» gilt als Clip-Form. Selbsttest 16/16 (5 neue Kanarienvögel inkl. Pflegespray-Negativ). Live-Wache: 18 Treffer, 1 Versprechen (Conch-Cuff, gesichtet), Exit 0.
Offen (nicht dringend): 3 Texte nennen «Ohrclip» als Trageoption (ethnische-ohrringe-628300, damen-ohrringe-mit-zirkonia-zweifarbig-611300, gold-perlen-ohrringe-aus-304-edelstahl-604200); Quelle B25 Stufe 3: Importer übersetzt CJ «Ear Clip/Ear Cuffs» weiter zu Clip/Klemme.
