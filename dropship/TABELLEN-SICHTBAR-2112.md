# Verschluckte Tabellen und Absätze in Produkttexten (21.12.2026)

Spur B des Auftrags «Abgeschnittene Suchtexte und verschluckte Tabellen» (Befund Codex R510/R511,
`dropship/codex-social/antwort/CODEX-LUXESTYLE-20261221.md`, Abschnitt «Offen · Grössentabelle verschwindet im Theme»).
Werkzeug: `automation/tabellen_vorziehen_2112.py`. Sicherungen und Ergebnisse: `dropship/tabellen-2112/`.

## Ergebnis in einem Satz

Das Theme hat am 21.12. **keine einzige Tabelle** verschluckt. Echter Verlust lag bei **2 Produkten** vor, beide Male Absätze.
Beide sind behoben (18:07 und 18:08 UTC) und öffentlich bestätigt; um 19:05 UTC live nachgelesen: unser Stand steht, 0 Verlust. Am Theme wurde
nichts geändert. Der Wächter TABELLEN-SICHTBAR ist gebaut, getestet und im Tageslauf eingetragen. Stand 21.12. 22:17 UTC: Der Tageslauf läuft seit
19:09 UTC in Scheiben (Block in `automation/fixer_keepalive.sh`, Workflow «Konnektoren-Nachbesserung»); die erste Scheibe hat die Wache um
19:31 UTC selbst gestartet («ok · VERSCHLUCKT: Tabellen 0 · Absätze 0 · Listen 0 · Text 0», 12 s, `tools/taegliche_pruefungen.py --stand`).
Der Eigentest TABELLEN-SICHTBAR-TEST steht dort noch als «fällig» (nie im Tageslauf gelaufen); von Hand ist er grün (22:13 UTC).

## Befund

Bei «Trail» stand die Grössentabelle in `<div class="ls-produktdetails">`. Das Live-Theme nimmt diesen Block zur Laufzeit aus der
Beschreibung. Tabelle und Grössenhinweis fehlten deshalb auf der Seite, im JSON-LD standen sie noch. Codex hat Trail am 21.12. von Hand behoben.
Die Frage war, wie viele andere Produkte dasselbe Problem haben.

## Theme-Bedingung (Live-Theme MAIN 214565814663, gelesen 21.12. 17:30 UTC)

Die Logik steckt nicht in Snippets, sondern in zwei custom-liquid-Blöcken (`main/product-details`: `lux_beschreibung`, `lux_spezifikationen`).
Diese sind in `templates/product.json`, `product.lxszene.json` und `product.viele-varianten.json` identisch.
md5 von `settings.custom_liquid`: `lux_beschreibung` a2009ab1cebbbe579e6326f75636c9ba, `lux_spezifikationen` 83cb34f06065071fb706b8603fd90fd9.
Um 18:06 UTC über die Admin-API nachgeprüft, beide unverändert. Die Bedingung prüft weder Tag noch Typ noch Kategorie, sie gilt für jedes Produkt.
Nacheinander schneidet das Theme aus `product.description`:

| # | Anfang | Ende | gedacht für |
|---|---|---|---|
| 1 | `<h4>Details</h4>` | erstes `</ul>` danach | Fortura-Faktenliste |
| 2 | `<h4>Warum bei LuxeStyle kaufen?</h4>` | erstes `</ul>` | Vertrauensliste |
| 3 | `<p class="ls-liefer"` | `</p>` | Lieferzeile (steht im Block lux_delivery) |
| 4 | `<div style="background:#f7faf7` | `</div>` | Vertrauenskasten (steht im Block lux_trust) |
| 5 | `<p>Gratis-Versand ab CHF 50 ·` | `</p>` | Gratis-Zeile |
| 6–8 | `<div class="ls-produktdetails">`, `ls-feed-details`, `gmc-details` | **erstes** `</div>` danach | Faktenblöcke der Importer |

Für den Marker zählt jeweils das **letzte** Vorkommen (Liquid `split … | last` folgt Ruby `String#split`: hintere Leerfelder fallen weg).
`remove_first` entfernt das erste Vorkommen des ausgeschnittenen Stücks. `lux_spezifikationen` holt aus den Bereichen 1 und 6–8 nur die Stücke,
die mit `<li>` beginnen und `</strong>` enthalten, und zeigt sie als Zeilen. Alles andere in diesen Bereichen sieht die Kundin nicht:
Tabellen, Absätze, Listenpunkte ohne `</strong>`, Listenpunkte mit Attribut (`<li class=…>`) und freier Text.

Der Nachbau in `tabellen_vorziehen_2112.py` bildet die acht Schnitte nach und führt Buch darüber, welches Originalzeichen welcher Schnitt
entfernt. Jeder Baustein (Tabelle, Listenpunkt, Absatz, Überschrift, freier Text) erhält damit ein Urteil: sichtbar, harmlos/absichtlich
(Überschrift, Zeile, Lieferzeile, Vertrauensliste) oder **Verlust** (Tabelle, Absatz, Liste, Text).

## Zahlen vorher (Export 16:36 UTC, 67'386 Produkte)

Den Export hat der Messer-Lauf erstellt. Gezählt haben zwei unabhängige Werkzeuge: das Werkzeug des Messers und dieses Werkzeug.

| Kennzahl | Wert |
|---|---|
| Produkte mit `<table>` | 579 (601 Tabellen) |
| davon verschluckt | **0** |
| Produkte mit einem Bereich 1/2/6–8 | 34'452 |
| echter Verlust | **2 Produkte, 3 Absätze** |
| harmlos: Überschriften im Bereich | 35'635 (z. B. 71 gmc-«Produktdetails») |
| harmlos: Vertrauensliste | 6'212 Listenpunkte (darunter 10 Fortura-Kostüme mit leerer «Details»-Überschrift) |

Die zwei Fälle:

- **armbanduhr-mit-stahlarmband-und-strasssteinen-0ba651**: Ein Text-Schreiber (Marke `ls-text-v2`, kein Skript im Repo) hatte die Überschrift
  `<h4>Details</h4>` vor zwei Absätze gesetzt. Regel 1 schnitt von dort bis zum `</ul>` im ls-produktdetails-Block. Verschluckt waren
  «Das Uhrglas ist mineralverstärktes Glas …» und «Trage sie deshalb nicht zum Schwimmen oder Duschen». Zurück blieb ein loses `</div>`.
- **keramiktasse-mit-schmetterlingsmuster-632400**: Der Absatz «Für die Modellreihe ist ein Fassungsvermögen von 201–300 ml angegeben …»
  stand im ls-produktdetails-Block ohne `<li>`.

Eine Gegenprobe per WebFetch um 18:06 UTC zeigte: Bei beiden Produkten fehlten die Sätze auf der öffentlichen Seite.

Die erste Fassung des Werkzeugs meldete ein drittes Produkt (`sicherheitsgurt-fur-hund-katze-528768`). Das war ein Fehlalarm des Werkzeugs:
Der kaputte Tag `<li:einfache und benutzerfreundliche befestigung im auto>` wurde als Listenpunkt gelesen, der bis in den Block reichte.
Der Tag-Name muss jetzt enden (`<li(?=[\s>/])`). Ein Köder im Selbsttest und ein Mutant sichern das ab. Der Defekt selbst ist echt
und gehört nicht zu diesem Auftrag, siehe «Offen».

## Entscheid: Produkttexte ändern, nicht das Theme

Die Schnitte wirken auf 34'452 Texte, betroffen waren 2. Eine Theme-Änderung hätte ein Risiko für alle Texte bedeutet, um zwei Fälle zu lösen.
Kein laufender Schreiber setzt Tabellen oder Absätze in die Schnittbereiche:
- `cj_specs.mjs` und `fuellmenge_nachtragen.py` schreiben `<li><strong>`.
- `masstabelle_schreiben.py` setzt Tabellen vor den Block.
Das Theme wird erst angefasst, wenn der Wächter einen wiederkehrenden Schreiber zeigt. Dann gilt Plan B des Messers: Regel 1 nur vor `<ul>`,
Klassen-Schnitt bis `</ul>` statt `</div>`, vorher ein Vergleich über alle Texte.

## Regel des Werkzeugs

Das Werkzeug arbeitet je verschluckendem Bereich:
- **Fortura-Fehlgriff** (Bereich 1, die Überschrift steht nicht direkt vor `<ul>`): Genau diese Überschrift wird zu `<h4>Weitere Details</h4>`.
- **Vorziehen**, sonst: Verschluckte `<table>`/`<p>` kommen in Originalreihenfolge vor den Marker des Bereichs, an dieselbe Stelle wie bei
  `masstabelle_schreiben.py`. Eine Tabelle zieht zusammen mit einer direkt davorstehenden Überschrift um, ausser der allgemeinen
  Bereichsüberschrift «Produktdetails». Sie steht dann in `<div class="ls-masstabelle">…</div><!--/ls-masstabelle-->`, ohne Standardfussnote,
  Zellen durch Zeilenumbrüche getrennt, damit das JSON-LD «S» und «76» nicht zu «S76» verkettet. Absätze ohne Tabelle ziehen ohne Hülle um.
- **Nie automatisch** («von Hand»): Listenpunkte ohne `</strong>`, freier Text, eine Tabelle bei schon vorhandener ls-masstabelle
  (`masstabelle_schreiben.py` würde diesen Block ersetzen).
- Vor dem Schreiben prüft das Werkzeug jeden Plan gegen den Nachbau:
  - danach 0 Verlust;
  - Spezifikationszeilen gleich;
  - jeder verschluckte Text sichtbar;
  - jeder vorher sichtbare Text weiter sichtbar;
  - übriger Text bytegleich (Diff nur die verschobenen Bausteine bzw. die eine Überschrift).

## Kanarie und Volllauf (live)

| Zeit (UTC) | Lauf | Produkt | Änderung | Rücklesen |
|---|---|---|---|---|
| 18:07:42 | Kanarie `SCHARF=1 PROBE=1 HANDLES=…0ba651`, Sicherung `sicherung_20261221T180740Z.jsonl` | Armbanduhr 0ba651 | `<h4>Details</h4>` → `<h4>Weitere Details</h4>` | Antwort und frischer Lesestand bytegleich, Nachbau 0 Verlust, 4 Zeilen unverändert, loses `</div>` weg |
| 18:08:33 | Volllauf `SCHARF=1` über alle Export-Kandidaten, Sicherung `sicherung_20261221T180812Z.jsonl` | Keramiktasse 632400 | Absatz vor `<div class="ls-produktdetails">` gezogen | bytegleich zurückgelesen |

Im Volllauf war die Armbanduhr schon «kein Verlust» und wurde übersprungen. Geschrieben wurde nur `descriptionHtml`, ohne `seo`-Feld.
Grund: SEOInput leert den SEO-Titel (Codex R511). Beide Produkte haben weiter SEO-Titel und SEO-Beschreibung, `shop_autopilot.mjs` fasst sie
deshalb nicht an. Dauer: Sperre `/tmp/lock_produkttext.lock` (Schloss aller Schreiber auf descriptionHtml), etwa 2 bis 20 Sekunden je Lauf.
Die Sicherung wurde mit fsync vor der Mutation geschrieben.

Öffentliche Prüfung per WebFetch (anderer Ausgang, Abfrageparameter gegen den 15-min-Cache), 18:08–18:11 UTC:

| Seite | Ergebnis |
|---|---|
| Armbanduhr DE | «Weitere Details», «mineralverstärktes Glas», «nicht zum Schwimmen oder Duschen» sichtbar; Spezifikationen Material/Gewicht/Wasserdicht/Stromversorgung unverändert |
| Keramiktasse DE | «Fassungsvermögen von 201–300 ml» sichtbar, Motivliste unverändert |
| Gegenprobe Smartwatch Pro 1.78 | «Technische Daten» mit «Anschluss · USB 2.0» unverändert sichtbar |
| Gegenprobe Reise-Rucksack mit Kettengriff | Tabelle «Stil · Europäisch und amerikanisch Vintage» unverändert |
| Gegenprobe Trail | Grössentabelle S–XXL mit allen 15 Werten und Hinweis «1–2 Nummern kleiner» unverändert |

**FR** (nicht angefasst):
- Die Armbanduhr hat keine französische Beschreibung. Die FR-Seite zeigt deshalb den deutschen Text samt Korrektur, geprüft per WebFetch.
- Die Keramiktasse hat eine FR-Übersetzung vom 28.11. Sie trägt «Contenance … 201 à 300 ml» in einem eigenen Absatz ausserhalb jedes Blocks.
  Seit der deutschen Änderung ist sie als veraltet markiert, wird aber weiter ausgespielt, geprüft per WebFetch.
- FR-Übersetzungen, die eine Tabelle im Detailblock tragen, bleiben unverändert. Laut Codex stehen die FR-Seiten auf noindex.

## Rückweg

Der Rückweg arbeitet aus der Sicherung. Zurückgesetzt wird nur dort, wo live noch genau unser Stand steht. Andernfalls lautet das Urteil
«seit dem Lauf geändert — von Hand».

```
python3 automation/tabellen_vorziehen_2112.py --zurueck dropship/tabellen-2112/sicherung_20261221T180740Z.jsonl            # Trockenlauf
SCHARF=1 python3 automation/tabellen_vorziehen_2112.py --zurueck dropship/tabellen-2112/sicherung_20261221T180812Z.jsonl   # schreibt
```

Der Trockenlauf um 18:11 UTC meldete für beide Sicherungen «würde zurückgesetzt».

## Quelle für neue Importe: Wächter TABELLEN-SICHTBAR

`python3 automation/tabellen_vorziehen_2112.py --pruefen` steht in `tools/taegliche_pruefungen.py` als «TABELLEN-SICHTBAR» (Art «wache», 900 s)
und «TABELLEN-SICHTBAR-TEST» (Art «exit»). Die Prüfung läuft so:
1. md5 der beiden Theme-Blöcke in den drei Vorlagen vergleichen. Weicht er ab, gibt es ⚠️, und das Werkzeug verweigert SCHARF.
2. Eigenen Bulk-Export **aller aktiven** Produkte ziehen (Cache 20 h), auch Neuimporte.
3. Den Nachbau über jeden Text mit Bereich laufen lassen.
4. Kandidaten live bestätigen.

Exit 2 = ⚠️ mit Handle und Handlungshinweis, Exit 3 = unklar (nie «0»).

Tests (Endstand nach der Nachbesserung, 21.12. 19:03 UTC; nach dem Container-Neustart um 22:11–22:16 UTC wiederholt, gleiche Zahlen):
- Selbsttest: **100 Prüfungen**, Mutationsprobe **47/47** erkannt. Beide arbeiten mit Kopien an einem anderen Pfad, Wegwerf-Ordner für
  Sicherung und Sperre, ohne Netz, etwa 12 s. Neu seit der Nachbesserung: Schreiblauf, Rückweg, Wache, HANDLES und Bulk-Export laufen mit
  Attrappen-gql durch (siehe «Nachbesserung»).
- Register-Selbsttest in `taegliche_pruefungen.py`: grün (19:06 UTC 417 Prüfungen, 19:13/19:14 UTC 472 — wächst durch parallele Workflows), Register-Mutationsprobe 40/40 (19:07 UTC). Wiederholung 22:11–22:16 UTC: Selbsttest 472 Prüfungen grün, Mutationsprobe 84 von 84 (parallele Workflows haben Mutanten ergänzt).

⚠️ **Der Tageslauf erreicht diesen Eintrag heute nicht.** Der Aufseher startet `tools/taegliche_pruefungen.py` mit `timeout 900`
(`automation/fixer_keepalive.sh`, Block «TÄGLICHE PRÜFUNGEN»). Das Log vom 20.12. 20:43 UTC endet nach Prüfung 30 von 136
(KI-GUTHABEN-AMPEL). Es fehlt die Schlusszeile, und `PYTHONUNBUFFERED` ist im Aufseher gesetzt, die Zeilen sind also vollständig geschrieben.
UHREN-DATENBLATT allein lief 300 s in die Zeitüberschreitung. Die hinteren 106 Prüfungen laufen also nie, auch diese hier.
Das betrifft alle Wächter, die seit dem 08.12. hinten angehängt wurden. Es ist ein Befund für die Sitzung, siehe «Offen».

## Nachmessung

Wächterlauf `--pruefen` um 18:09–18:12 UTC mit eigenem, frischem Bulk-Export (`/tmp/tabellen_sichtbar_export.jsonl`, 18:12:18 UTC,
67'395 aktive Produkte, alle in den drei Vorlagen). Dauer 3 min 38 s, davon etwa 3 min 20 s Bulk-Export.

| Kennzahl | vorher (16:36) | nachher (18:12) |
|---|---|---|
| Tabellen verschluckt | 0 | **0** (601 Tabellen in 579 Produkten sichtbar) |
| Absätze verschluckt | 3 (2 Produkte) | **0** |
| Listenpunkte / freier Text verschluckt | 0 | **0** |
| Produkte mit Bereich 1/2/6–8 | 34'452 | 34'476 (Neuimporte) |
| Theme-Blöcke | unverändert | unverändert (md5 wie oben) |

Wächterzeile: `TABELLEN-SICHTBAR: ok · VERSCHLUCKT: Tabellen 0 · Absätze 0 · Listen 0 · Text 0 · 601 Tabellen in 579 Produkten sichtbar ·
harmlos 193127 · Bestand tabellen_sichtbar_export.jsonl (0.0 h alt), 67395 aktive geprüft, 34476 mit Bereich · Theme-Blöcke unverändert`
(Exit 0). Im frischen Export stehen beide Produkte mit `updatedAt` 18:07:42 bzw. 18:08:33 UTC und 0 Verlust.

## Nachbesserung nach der unabhängigen Prüfung (21.12. 18:50–19:10 UTC)

- **Schutzbedingungen im Schreiblauf und in der Wache waren ohne Test** (Prüfer: 10 von 10 eigenen Mutanten überlebten). `lauf()`, `zurueck()`,
  `pruefen()`, `_kandidaten()` und `export_laden()` nehmen jetzt gql, Ordner, Sperre, Theme-Urteil, Handles und Export als Parameter (ohne
  Verhaltensänderung im echten Lauf; einzige Änderung: `sperre_holen` vergleicht `>=` statt `>` mit der Wartezeit, damit 0 s sofort aufgibt).
  Die 10 Mutanten stehen in `MUTATIONEN`; **vor den neuen Tests überlebten alle 10** (19:02 UTC, 37 von 47), danach 47/47 (19:03 UTC).
  Abgedeckt, je mit Gegenprobe: geänderte Theme-Prüfsumme bei SCHARF (Exit 3, kein Ordner), PROBE-Deckel, live-Entwurf wird nie geschrieben,
  belegte Sperre in `lauf()` und `zurueck()` (Exit 3, keine Mutation), Wache: Ausfall = Exit 3, Mini-Export = Exit 3, Theme-Ergebnis erreicht
  die ⚠️-Zeile, HANDLES nur exakt, Bulk-Export ohne url (0 Objekte) wird abgelehnt.
- **Falsch geschriebenes Produkt: keines.** Live nachgelesen 19:05 UTC: Armbanduhr 0ba651 (updatedAt 18:07:42) und Keramiktasse 632400
  (18:08:33) tragen genau unseren Stand (Rückweg-Trockenlauf «würde zurückgesetzt»), Nachbau 0 Verlust, die Sätze sind sichtbar. Nichts
  zurückgestellt. Um 22:17 UTC nochmals live gelesen: beide «würde zurückgesetzt», also weiter unser Stand.
- **Aussage «täglich»** in Kopfsatz und Betreiber-Meldung korrigiert (siehe oben). Die Ursache (Tageslauf mit `timeout 900`) behebt der
  Workflow «Konnektoren-Nachbesserung» (wf_01b1a837-b47, Bauer «Tagesprüfungen»); hier bewusst nicht angefasst, um keine gleichzeitigen
  Änderungen an `automation/fixer_keepalive.sh` und `tools/taegliche_pruefungen.py` zu erzeugen.

Vorschlag Betreiber-Meldung (höchstens 3 Zeilen):
> Verschluckte Tabellen gab es nie; 2 Produkttexte mit unsichtbaren Sätzen (Uhr: Hinweis «nicht zum Schwimmen», Tasse: Füllmenge) sind seit 18:08 UTC sichtbar.
> Der Wächter dafür läuft seit 19:31 UTC im Tageslauf mit (erste Meldung: ok).
> Du musst nichts tun.

## Offen

1. **Tageslauf:** seit 19:09 UTC in Scheiben (Workflow «Konnektoren-Nachbesserung»), TABELLEN-SICHTBAR lief 19:31 UTC darin (ok). Noch offen:
   Die Scheibe von 19:29 UTC hat ihr Log nicht ersetzt (`/tmp/taegliche_pruefungen.log.neu` blieb liegen, vermutlich der Stopp der Workflows),
   und seit dem Container-Neustart 22:03 UTC ist bis 22:17 UTC keine neue Scheibe gestartet. Nachweis «läuft täglich» = TABELLEN-SICHTBAR mit
   Datum 22.12. in `--stand`; das gehört zum Workflow «Konnektoren-Nachbesserung».
2. **masstabelle_schreiben.py** schreibt Zellen ohne Zeilenumbruch (`<tr><td>S</td><td>40</td>…`). Im JSON-LD verketten sich deshalb
   die Zahlen (Codex R510). Betroffen sind die 24 vorhandenen ls-masstabelle-Blöcke ausser Trail. Sichtbar ist das nicht, es betrifft
   nur strukturierte Daten.
3. **sicherheitsgurt-fur-hund-katze-528768**: Der dritte Aufzählungspunkt steht als kaputter Tag `<li:einfache …>` im Text. Der Satz
   «Einfache und benutzerfreundliche Befestigung im Auto» ist dadurch für niemanden sichtbar. Das ist 1 Produkt aus dem Export 16:36.
   Diese Klasse ist nicht Teil von Spur B.
4. **10 Fortura-Kostüme**: Vor der Vertrauensliste steht eine leere `<h4>Details</h4>`. Die Spezifikationstabelle zeigt deshalb eine Zeile
   «🇨🇭 Versand ab Schweizer Lager · mit DPD, meist in 2–3 Werktagen». Der Inhalt stimmt, harmlos.
5. **Werkzeug und Registrierung versionieren:** erledigt. Die Sitzung hat `automation/tabellen_vorziehen_2112.py` mit dem Sammel-Commit
   bc69114113 (19:16 UTC) eingecheckt und gepusht; um 22:17 UTC gemessen: Datei gleich `origin/claude/luxestyle-status-tztnn1`.
6. **Schreiber ohne gemeinsames Schloss:** `automation/cj_specs_backfill.mjs` (lief 21.12. als PID 29981) schreibt `descriptionHtml` ohne
   `/tmp/lock_produkttext.lock`. Bestand schon vorher; Zielmengen überschneiden sich kaum, bei den 2 Produkten gab es keinen Wettlauf.
   Behebung beim nächsten Neustart des Backfills (flock wie `sperreNehmen` in `seo_beschreibung_heilen.mjs`); nicht Teil dieses Auftrags.
7. **Nachbau ohne Optionsfilter:** `lux_spezifikationen` blendet eine `<li><strong>Farbe:</strong>`-Zeile aus, wenn es eine gleichnamige
   Variantenoption gibt (`unless optnames contains kdc`). Der Nachbau zählt sie als sichtbare Zeile. Der Inhalt steht dann in der Variantenwahl,
   es geht nichts verloren, und Vorher-nachher-Vergleiche bleiben gleich — bewusste Vereinfachung (Export trägt keine Optionen).
8. **Keramiktasse: leere Hülle** `<div class="ls-produktdetails"><!--ls-feed-details--><h4>Produktdetails</h4></div>` blieb nach dem
   Vorziehen stehen. Das Theme schneidet sie weg (für Kundinnen unsichtbar); im Rohtext/JSON-LD steht das Wort «Produktdetails» ohne Inhalt.
   Ein weiterer Schreibvorgang dafür war nicht freigegeben (Nachbesserung: nur falsch geschriebene Produkte zurückstellen).
