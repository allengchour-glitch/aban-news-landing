# Ohrschmuck: Quelle geschlossen (17.12.2026)

Vorgeschichte: `dropship/OHRCLIP-REST-1712.md` (Bestand korrigiert, Wächter `ohrloch_versprechen_wache.py`). Offen war dort B25 Stufe 3: Der Importer übersetzte CJ «Ear Clip/Ear Cuffs» weiter zu «Ohrclip/Ohrklemme» und schrieb «ohne Ohrloch/Piercing». Dieser Auftrag schliesst die Quelle. Den Bestand fasst er nicht an.

## Vorher-Messung (live, nur lesen, 17.12.2026)

Shopify-Suche (status:active, created_at ≥ 17.11.2026) nach Titel-Wörtern Ohrclip/Ohrklemm/Cuff/Clip, Text-Wörtern Ohrloch/Ohrlöcher/Piercing/Ohrclip/Ohrklemme sowie Tag/Typ «Ohrringe». Jedes Produkt wurde mit Titel und Beschreibung gelesen.

| Zahl | Wert |
|---|---|
| Kandidaten aus den 30 Tagen | 21 |
| davon Ohrschmuck-Titel | 12 |
| **mit Ohrclip/Ohrklemme/Ear-Cuff im Titel** | **0** |
| **mit «ohne/kein(e) Ohrloch/Ohrlöcher/Piercing» im Text** | **0** |

Zum Vergleich der gesamte aktive Bestand (Tag `ohrringe` und Suchwörter, 242 Produkte): 4 Titel mit Clip-/Cuff-Wort. Darunter sind der Conch-Cuff (gesichtet, richtig), der Ear-Climber `schmetterling-ohrclip-ohrhaken-486336` (bewusst belassen) und die Knochenschall-Kopfhörer (kein Schmuck). Neu aufgefallen ist `doppelseitige-perlmutt-ear-cuffs-old-money-sty-448002`, siehe Offen. Mit Ohrloch-Wort im Text sind es 6 Produkte. Fünf davon sind die verneinte Klarstellung vom 06.12. («nicht automatisch ohne Ohrloch»), das sechste ist der Conch-Cuff.
Die letzten 30 Tage sind also sauber, weil kaum Ohrschmuck importiert wurde. Die Quelle war trotzdem offen: Der Prompt erlaubte die Übersetzung, und es gab keinen Nachfilter.

## Fundstellen

`grep` über die Importer findet **kein** festes «clip → Ohrclip»-Mapping. Weder `cj_sku_import.mjs` noch `cj_category_fill.mjs`, `cj_trending_import.mjs`, `cj_specs.mjs` (Faktenblock: nur `closure`-Tabelle ohne Ohr-Verschlüsse) oder `cat_tags.mjs` (Ohrschmuck → Tag `ohrringe`) enthalten eine solche Zuordnung. Die Übersetzung macht die Text-KI. Alle drei Importer holen Titel und Text an einer Stelle:
* `automation/cj_copy_prompt.mjs` `copyPrompt()`: Bisher stand dort nichts zu Ohrschmuck, das Modell übersetzte «Ear Clip/Ear Cuffs» wörtlich.
* `automation/cj_copy_prompt.mjs` `fallenSicher(o, nameEn)`: Das ist der deterministische Nachfilter, den alle drei Importer aufrufen (`cj_sku_import.mjs:122` und Vorgabe-Pfad `:403`, `cj_category_fill.mjs:644`, `cj_trending_import.mjs:234`). Bisher prüfte er nichts zu Ohrschmuck.
* `dropship/_text_vorgaben.json` (Sitzungstexte) läuft ebenfalls durch `fallenSicher`. Ohrschmuck-Einträge gibt es dort keine.

## Regel

`automation/data/ohrschmuck_verschluss_regel.json`: eine Datei, die von zwei Zwillingen gelesen wird.
* `automation/ohrschmuck_verschluss.mjs` ist für die Importer und hängt über `ohrschmuckObjekt()` in `fallenSicher`.
* `automation/ohrschmuck_verschluss.py` enthält Selbsttest und Mutationsprobe.

Ablauf:
1. **Tor:** Die Regel greift nur bei Ohrschmuck, erkannt am deutschen Titel (Ohrring/-clip/-klemm/-stecker/…/Huggie/Creole) oder am CJ-Namen (earring, ear clip/cuff/stud/bone …). Ausgeschlossen sind Kopfhörer/Knochenschall/Hörgerät, Nase/Nasen, Haar/Hair, Lippe und Bauchnabel.
2. **Beleg (CJ-Name + CJ-Beschreibung):** clip-on, non-pierced/unpierced, no/without (ear) piercing, no/without (ear) hole(s), magnetic ear/earring/stud/clip, earrings/studs (are) magnetic, screw(-back) clip, spring clip, 无耳洞/不用耳洞/不需要耳洞, dazu deutsch «ohne Ohrloch», Schraubclip, Klemmbügel. «Magnetic gift box» ist kein Beleg. Ein blosses «clip» oder «cuff» ist es auch nicht. **Ist ein Beleg da, bleibt alles unverändert.**
3. **Ohne Beleg:**
   * **Titel:** Ohrclip(s), Ohrklemme(n), Ohrknochen-Clip, Ear Cuff(s), Ohrmanschette, Ear Clip(s) und Clip-/Klemm-Ohrringe werden zu «Ohrring(e)». Ist die Klemme ein Wortende, bleibt der Ersatz klein geschrieben («Perlenohrclips» → «Perlenohrringe»). Eine Ohrloch-Aussage im Titel fällt weg.
   * **Mit typisierter CJ-Angabe «Earring Type: Cuff»** wird stattdessen «Ohr-Cuff(s)» gesetzt, ebenfalls ohne Ohrloch-Aussage.
   * **Text:** Jeder Satz und jeder Stichpunkt mit einer NICHT verneinten Aussage wird gestrichen. Dazu zählen «ohne/kein(e) … Ohrloch/Ohrlöcher/Piercing», «Ohrlöcher sind nicht nötig» und «ungestochene Ohren». Verneinte Klarstellungen («nicht automatisch ohne Ohrloch») bleiben stehen, ebenso «keine Ohrklemmen» und «Bezeichnung Ohrclip». Clip- und Klemm-Wörter werden wie im Titel ersetzt. «Die Ohrklemme» wird zu «Der Ohrring», damit der Artikel passt.
   * Der Importer protokolliert jeden Eingriff als «👂 ohrschmuck-verschluss (…)».
4. **Prompt** (`copyPrompt`, im festen Teil, die Cache-Reihenfolge bleibt): Unter «Ohrschmuck» steht jetzt, dass CJ mit «Ear Clip», «Ear Cuff(s)», «Clip Earrings» und «Ear Bone Clip» meist normale Ohrringe für Ohrlöcher meint. Der Titel heisst «Ohrringe …». «Ohne Ohrloch/Piercing» darf die KI nur schreiben, wenn Name oder Features clip-on, non-pierced, no piercing, magnetic ear/stud oder screw clip ausdrücklich nennen.
5. **Verdrahtung:** `fallenSicher(o, nameEn, quelle = '')`. Die drei Importer geben `feats` (die CJ-Beschreibung) mit. Der Vorgabe-Pfad in `cj_sku_import` macht es genauso.

## Tests

* `node automation/ohrschmuck_verschluss_test.mjs` prüft Kanarien in JS und Python, die Mutationsprobe auf beiden Seiten und den Gleichlauf JS=PY (Zusatzproben mit `PROBE=datei.json`). **Ergebnis: 16/16 Kanarien je Seite, Mutationsprobe 15/15 je Seite, Gleichlauf 262/262.** Der Gleichlauf lief mit den Kanarien, 5 Randfällen und 241 echten aktiven Ohrschmuck-Texten aus dem Shop, die nur gelesen wurden.
* Kanarien (aus echten Fällen):
  * Old-Money-Set (CJ «Ear Cuffs» = Stecker): Titel «Old Money Style Ohrringe mit Perlmutt», Versprechen weg.
  * Papillon: «Ohrringe «Papillon» …», «Kein Piercing nötig» weg.
  * Herz-Huggie (CJ «Ear Bone Clip»): «Herzförmiger Strass-Ohrring».
  * Conch-Cuff echt («Earring Type: Cuff Earrings»): «…Conch-Ohr-Cuffs», trotzdem ohne Ohrloch-Aussage.
  * Bleiben unverändert: echtes Clip-on mit «non-pierced», Magnet-Stecker mit «no piercing», Schraubclip in der Beschreibung und 无耳洞.
  * Magnet nur in der Geschenkbox ist kein Beleg.
  * Bleiben ebenfalls unverändert: verneinte Klarstellung, Knochenschall-Kopfhörer, Fake-Nasenring, Fake-Piercing-Set ohne Ohr-Wort (Tor-Probe) und die Klarstellung «keine Ohrklemmen».
  * Kompositum mit Titel-Versprechen: «Perlenohrclips ohne Ohrloch» wird zu «Perlenohrringe».
  * Einzahl mit Artikel: «Der Ohrring glitzert».
* Mutationsprobe: Jede der 15 Schutzbedingungen wurde einzeln ausgebaut, und jedes Mal wurde mindestens eine Kanarie rot. Die Bedingungen: gate, kein_ohrschmuck, beleg, beleg_magnet_eng, beleg_clip_eng, beleg_cuff, verneinung, piercing, titel_ersatz, titel_versprechen, text_streichen, text_ersatz, artikel, kompositum und ersatz_verneint.
* Tagesblock: `tools/taegliche_pruefungen.py` hat die Zeile **OHRSCHMUCK-VERSCHLUSS-TEST**. Der Selbsttest des Tagesblocks meldet «SELBSTTEST OK (219 Prüfungen)».
* `node --check` ist grün für `cj_copy_prompt.mjs`, `cj_sku_import.mjs`, `cj_category_fill.mjs`, `cj_trending_import.mjs`, `ohrschmuck_verschluss.mjs` und `ohrschmuck_verschluss_test.mjs`. Die Nachbartests bleiben grün: wahlsicher, versprechen_gleichlauf (59/59), klima_gleichlauf (13/13), uhren_wasser_import, teil_als_geraet_gleichlauf (47/47) und textpolitur.
* Es gab **keinen Lauf gegen den Shop, der schreibt**, und kein laufender Prozess wurde angefasst. Laufende Importer nehmen die Regel erst beim nächsten Start mit.

## Offen

* `doppelseitige-perlmutt-ear-cuffs-old-money-sty-448002` (aktiv, angelegt 05.07.) heisst «… Ear Cuffs – Old Money Style». Es ist dieselbe CJ-«Ear Cuffs»-Familie wie das korrigierte Old-Money-Set, eine Ohrloch-Aussage gibt es im Text nicht. Die Fotos sind nicht gesichtet: erst sichten, dann den Titel entscheiden.
* Weiter offen aus `OHRCLIP-REST-1712.md` sind die Trageoption «Ohrclip» in `ethnische-ohrringe-628300`, `gold-perlen-ohrringe-aus-304-edelstahl-604200` und `damen-ohrringe-mit-zirkonia-zweifarbig-611300`.
* Die Grammatik nach dem Ersatz ist nicht perfekt («Elegante Ohr-Cuff» aus «Elegante Ohrmanschette»). Der Artikel wird nur bei die/eine/diese/jede + Ohrklemme/Ohrmanschette angepasst, Adjektivendungen im Titel nicht.
* Die Regel prüft nur `<p>` und `<li>` ohne Attribute. Den Faktenblock und den Sorglos-Kasten hängt der Importer danach an. Beide enthalten keine Ohrloch-Aussage.
* Andere Textwege laufen nicht durch `fallenSicher`, zum Beispiel `text_ki_ausweich.py` für Bestandstexte oder Hand-Skripte. Dort wirkt nur der Bestandswächter `ohrloch_versprechen_wache.py`.

## Nachtrag 17.12. ~01:20 UTC
Prüfer-Lücke geschlossen: `automation/produkttext_duenn.py` (schreibt im Aufseher scharf ganze Texte neu) ruft nach `neu_html` jetzt `ohrschmuck_sicher` (CJ-Name + -Beschreibung als Beleg). Prüfer ergänzte den Verdrahtungstest (fallenSicher + 3 Importer). Offen: `doppelseitige-perlmutt-ear-cuffs-old-money-sty-448002` (Fotos ungesichtet), 3 Texte mit Trageoption «Ohrclip».
