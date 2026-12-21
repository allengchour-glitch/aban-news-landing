# Abgeschnittene Suchbeschreibungen heilen — Spur A (21.12.2026)

**Kurz:** 5'901 aktive Produkte haben eine SEO-Beschreibung, die mitten in einer Rabattzeile abbricht («… Jetzt –10% mit Code…»).
Google übernimmt genau diesen Text in die Gratis-Einträge und in das Suchergebnis. Das Werkzeug
`automation/seo_beschreibung_heilen.mjs` ersetzt ihn durch die Vorlage aus `seo-optimizer.mjs` (ohne Code und ohne «…»).
**Heute wurde nichts geschrieben**, es gab nur einen Trockenlauf. Die Sitzung startet die Kanarie (§8), sobald sie es will.

## 1. Befund (gemessen)

Grundlage ist der Bulk-Export `/tmp/seo_voll_export.jsonl` vom 21.12. 16:36 UTC mit 67'386 aktiven Produkten. Live nachgelesen am 21.12. um 18:20 UTC:

| Klasse | Export | live Kandidat | davon Google-Kanal | SEO-Titel leer |
|---|---:|---:|---:|---:|
| A «… Jetzt –10% mit Code…» | 4'354 | 4'353 | 1'578 | 1'621 |
| A «… Jetzt –10% mit…» | 694 | 694 | 273 | 592 |
| A «… Jetzt –10%…» | 267 | 267 | 105 | 210 |
| A «… Rückgabe. Jetzt…» | 197 | 197 | 92 | 45 |
| A «… 30 Tage Rückgabe…» | 119 | 119 | 47 | 3 |
| A «… 30 Tage…» | 24 | 24 | 11 | 0 |
| B Autopilot-Werbetext, abgeschnitten | 247 | 247 | 94 | 3 |
| **Welle 1 gesamt** | **5'902** | **5'901** | **2'200** | **2'474** |
| E leer (nur erkannt, AUS) | 41 | – | – | – |
| Welle 2: vollständige Werbevorlage «… Code WELCOME10.» (nur erkannt, AUS) | 16'215 | – | – | – |
| F «… …» aus `cj_snippet.mjs`: eigener, am Wort gekürzter Satz (nicht anfassen) | 448 | – | – | – |

- Ausgenommen wurde 1 Produkt, das seit dem Export nicht mehr aktiv ist (rc-panzer-gelandefahrzeug-mit-schussfunktion-808e43). POD, Sperrliste und leere Titel kamen unter den Kandidaten nicht vor.
- Bei 380 Fällen stammt der Titel-Teil von einem älteren Produkttitel. Der neue Text nimmt immer den heutigen Titel.
- Wann der kaputte Text zuletzt geschrieben wurde (`description_tag.updatedAt`): Oktober 5'599, November 142, Dezember 160.
  - Bei B ist das der alte Shop-Autopilot (122 im November, 115 im Dezember).
  - Die 46 A-Fälle aus dem Dezember sind fast alle Uhren vom 16. und 17.12. `automation/uhren_wasser_beleg.py` hat dort das Wort «wasserdicht» per Textersatz entfernt und dabei die kaputte Vorlage stehen lassen.
  - Fazit: Kein Werkzeug erzeugt die alte Vorlage A neu. Werkzeuge, die Texte umschreiben, können sie aber erneut speichern.
- Quelle 1 ist geschlossen: `shop_autopilot.mjs` steht auf main seit PR #3507 (21.12. 17:55 UTC) mit der Marke `LX-SEO-OHNE-MARKE-2112` und ohne WELCOME10-Text. Das Werkzeug prüft das selbst über `gh api`.

## 2. Woher Google den Text nimmt (Beleg des Messers, Merchant 5797470070, HYPD `get_product`, 21.12. ~17:35 UTC)

- Ist eine SEO-Beschreibung gesetzt, übernimmt Merchant sie **zeichengleich**. Belegt an 3 Angeboten (A «Code…», A «mit…», Autopilot-Vorlage).
- Ist sie leer, nimmt Merchant den ganzen Produkttext samt «Sorglos shoppen …» und «Das könnte dir auch gefallen …». Gegenprobe: UV-Schutzmaske.
- Angebots-ID `de~CHF_99383214465~shopify_ZZ_<pid>_<vid>`, Sprachen de, fr und it:
  - FR nimmt die französische Übersetzung der Meta-Beschreibung. Die ist vollständig und bleibt unberührt.
  - IT ohne Übersetzung nimmt den deutschen Text.
- Die Reparatur wirkt also auf Gratis-Einträge und Shopping (DE und IT) und auf das Snippet in der Google-Suche.
- Die geprüften Angebote wurden zuletzt am 09.12. abgeglichen. Merchant darum erst nach dem App-Abgleich nachmessen, Codex R511 sah dabei Verzögerungen.

## 3. Regeln

- **Erkannt wird nur, was in der Tabelle `UNTERMUSTER` oben im Skript steht.** Jede Zeile hat einen Kanarienvogel aus dem echten Bestand und einen Gegenfall.
  - Bei A muss der Text nach dem ersten « bei LuxeStyle – Schweizer Online-Shop» **zeichengleich** einer der sechs Endungen entsprechen.
  - Bei B muss der Text exakt `clip(Vorlage, n)` des Autopiloten mit n 140–160 sein (gemessen: 242 Fälle mit n=158, 5 mit n=144/145).
- **Neuer Text** = `mkSeo(Produkttitel).description` aus `automation/seo-optimizer.mjs`, also EINE Quelle. Beispiel: «<Titel> bei LuxeStyle – Schweizer Online-Shop, Lieferung in die ganze Schweiz.» (101–151 Zeichen, Median 117).
  - Kein «…», kein Code, kein WELCOME10. Das einzige «%» stammt aus dem Titel «100% Baumwolle».
  - `mkSeo().title` wird nie benutzt.
- **SEO-Titel:** Er bleibt bytegenau, wie er live steht, null bleibt null. Er wird trotzdem **mitgesendet**, weil SEOInput beide Felder ersetzt (Falle Codex R511). Ist der SEO-Titel gleich dem Produkttitel, speichert Shopify null. Das gilt nicht als Fehler.
- **Ausnahmen:**
  - Tags pod, printful und selbst-gestalten
  - `dropship/_seo_titel_einfrieren.tsv`, gilt bis einschliesslich «bis»
  - nicht ACTIVE
  - Produkttitel leer
  - neuer Text ungültig
  - vom Rückweg zurückgenommen
  - Pingpong: schon zweimal geheilt und wieder kaputt (wird nur gemeldet)
- **E leer (41) bleibt AUS.** Ist die Beschreibung leer, zeigt Merchant den ganzen Produkttext mit Fakten. Die Vorlage hätte weniger Inhalt. Einschalten nur mit `leer=ja` in frei.txt **und** `MIT_LEER=1`.
- **Kontrollgruppe** (Empfehlung des Messers):
  - Welle 1 repariert Behandlungs- **und** Kontrollgruppe von `google_titel_2112` gleich. Unter den Kandidaten sind 586 Kontroll-Produkte (9,9 %), davon 231 im Google-Kanal.
  - Welle 2 hält eine eigene, unabhängige Gruppe zurück: `sha1("<pid>:suchtext")[:8] % 10 == 0`, abschaltbar mit `RUECKHALT=aus`.

## 4. Schutz beim Schreiben (SCHARF=1)

- **Freigabe:** `dropship/seo-beschreibung-2112/frei.txt` mit `bis=`, `deckel=` (je UTC-Tag), optional `gesamt=`, `wellen=`, `leer=`.
  - Fehlt sie oder ist sie abgelaufen, wird nichts geschrieben (Exit 11). Datei löschen = Stopp.
  - Umgebungsschalter können nur enger machen. Welle 2 und E brauchen Freigabe **und** Schalter.
- **Schreib-Sperre:** Dieselbe flock-Datei wie `google_titel_2112` (`/tmp/lock_google_titel_2112_schreiben.lock`). Belegt → Exit 12. Gemessen: Python-fcntl und flock sperren sich gegenseitig.
- **Shop-Autopilot:** Ein Produkt mit leerem SEO-Titel wird nur geschrieben, wenn kein Lauf aktiv ist.
  - Bei gepatchtem main genügt das (Stand heute).
  - Ungepatcht gilt die Regel von `google_titel_2112`: Der Lauf des Tages ist fertig und es ist vor 22:00 UTC.
- **Export:** höchstens 30 h alt und mindestens 40'000 Produkte.
- **Je Paket à 25:**
  1. frisch lesen und live neu einordnen
  2. **vor** dem Schreiben eine Zeile in die Sicherung `sicherung_<lauf>.jsonl` (fsync)
  3. `productUpdate`
  4. aus der Antwort zurücklesen. Sind SEO-Titel und Beschreibung nicht genau wie gewollt, bricht der ganze Lauf ab (Exit 1).
- **Nach dem Lauf:** Ledger `ledger.tsv`, Stichprobe von 20 Produkten frisch zurückgelesen, Eimer-Etikette nach jeder Antwort.

## 5. Trockenlauf (21.12.2026 18:20 UTC, liest nur)

Befehl: `SUCHTEXT_PLAN=…/plan_a.jsonl node automation/seo_beschreibung_heilen.mjs`, 33 s, Exit 0.

- 5'902 live gelesen, **5'901 würden geschrieben**: 2'200 im Google-Kanal, 2'474 mit leerem SEO-Titel. 1 ausgenommen (nicht-aktiv).
- Neuer Text:
  - Länge 101 / p10 113 / Median 117 / p90 127 / max 151
  - endet auf «…» 0 · «Code» 0 · WELCOME10 0 · «%» 1 (Titel)
- Plan und Zusammenfassung liegen im Sitzungs-Scratchpad: `plan_a.jsonl` und `plan_a_zusammenfassung.json`.
- Kanarie-Vorschau (PROBE=20, Startwert 2112): je Untermuster abwechselnd mit und ohne SEO-Titel. 15448605229441 [A-code], 15443495879041 [A-mit], 15475058147713 [A-10], 15450258112897 [A-jetzt], 15455268471169 [A-rueckgabe], 15453825401217 [A-30tage], 15493858427265 [B-clip], 15455746195841 [A-code, leer] … (20 Stück).

## 6. Zehn Beispiele (alt → neu, live gelesen)

| # | Produkt | alt | neu |
|---|---|---|---|
| 1 | 15412916060545 (A-code) | Sommerkleid «Savanna» – Western-Style Midi bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage Rückgabe. Jetzt –10% mit Code… | Sommerkleid «Savanna» – Western-Style Midi bei LuxeStyle – Schweizer Online-Shop, Lieferung in die ganze Schweiz. |
| 2 | 15412915470721 (A-mit, SEO-Titel leer) | Polka-Dot Retro-Kleid «Daisy» – Vintage mit Schleife bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage Rückgabe. Jetzt –10% mit… | Polka-Dot Retro-Kleid «Daisy» – Vintage mit Schleife bei LuxeStyle – Schweizer Online-Shop, Lieferung in die ganze Schweiz. |
| 3 | 15412919304577 (A-10, SEO-Titel leer) | Herren-Rüschenhemd «Monsieur» – French Court Style, Langarm bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage Rückgabe. Jetzt –10%… | Herren-Rüschenhemd «Monsieur» – French Court Style, Langarm bei LuxeStyle – Schweizer Online-Shop, Lieferung in die ganze Schweiz. |
| 4 | 15412301922689 (A-jetzt, Google) | Panda Handyhalter – süsser Schreibtisch-Ständer für Smartphones bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage Rückgabe. Jetzt… | Panda Handyhalter – süsser Schreibtisch-Ständer für Smartphones bei LuxeStyle – Schweizer Online-Shop, Lieferung in die ganze Schweiz. |
| 5 | 15412304773505 (A-rueckgabe, Google) | Profi Messerschärfer – Präzisions-Schleifer für scharfe Küchenmesser bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage Rückgabe… | Profi Messerschärfer – Präzisions-Schleifer für scharfe Küchenmesser bei LuxeStyle – Schweizer Online-Shop, Lieferung in die ganze Schweiz. |
| 6 | 15412302020993 (A-30tage, Google) | Vintage Baseball-Cap mit Strass-Schneeflocke – verstellbar, Unisex (6 Farben) bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage… | Vintage Baseball-Cap mit Strass-Schneeflocke – verstellbar, Unisex (6 Farben) bei LuxeStyle – Schweizer Online-Shop, Lieferung in die ganze Schweiz. |
| 7 | 15412830896513 (B-clip) | Relaxed-Fit Hoodie «Cosy» – mit Fell-Panel & Kordelzug – jetzt bei LuxeStyle Schweiz (Damenmode). Gratis-Versand ab CHF 50, 30 Tage Rückgabe, sichere Zahlung… | Relaxed-Fit Hoodie «Cosy» – mit Fell-Panel & Kordelzug bei LuxeStyle – Schweizer Online-Shop, Lieferung in die ganze Schweiz. |
| 8 | 15413086323073 (A-rueckgabe, Google) | Thermo-Isolierbecher – Edelstahl, hält warm & kalt (Suppe & Kaffee) bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage Rückgabe… | Thermo-Isolierbecher – Edelstahl, hält warm & kalt (Suppe & Kaffee) bei LuxeStyle – Schweizer Online-Shop, Lieferung in die ganze Schweiz. |
| 9 | 15412307100033 (A-rueckgabe, Google) | LED-Fahrradrucksack mit Blinker – Funk-Fernbedienung, wasserabweisend bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage Rückgabe… | LED-Fahrradrucksack mit Blinker – Funk-Fernbedienung, wasserabweisend bei LuxeStyle – Schweizer Online-Shop, Lieferung in die ganze Schweiz. |
| 10 | 15412677607809 (A-30tage, Google) | Elektrischer Krallenschleifer für Hund & Katze – leise, USB-Akku, mit LED bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage… | Elektrischer Krallenschleifer für Hund & Katze – leise, USB-Akku, mit LED bei LuxeStyle – Schweizer Online-Shop, Lieferung in die ganze Schweiz. |

## 7. Wächter und Tests (verdrahtet in `tools/taegliche_pruefungen.py`)

- **SUCHTEXT-WACHE** `--pruefen` (Art «wache», liest nur, ZEIT 600 s):
  - Prüft aktive Produkte, die seit 48 h angelegt oder geändert wurden.
  - «neu kaputt» heisst: Vorlage erkannt **und** `description_tag` in den 48 h geschrieben. Gemessen: `google_titel_2112` sendet die Beschreibung unverändert mit, ihr Zeitstempel bleibt dabei stehen. Ein blosses Anfassen löst also keinen Alarm aus.
  - Dazu kommt der Rückfall: im Ledger «ok», jetzt wieder kaputt.
  - Erster Lauf am 21.12. um 18:16 UTC: 13 s, 6'484 Produkte, **⚠️ 3 neue B-Texte** aus dem letzten alten Autopilot-Lauf. Info: 14 neue F-Kürzungen, 2 neue leere. Exit 1 ist hier richtig.
- **SUCHTEXT-HEILEN-TEST** `--selbsttest`:
  - Attrappen-Shop mit der SEOInput-Regel, kein Netz, Wegwerf-Ordner. Dazu ein echtes `mkApi` gegen ein gefälschtes fetch.
  - Ergebnis: 166/166 Prüfungen, **Mutationsprobe 38/38 rot** (Kopie an einem anderen Pfad unverändert grün), 48–68 s.
- Register: Selbsttest 408/408, Mutationsprobe 40/40 (davon 3 neue für SUCHTEXT). Lauf über `_start` + `bewerte`: SUCHTEXT-WACHE ⚠️ (Befund oben), SUCHTEXT-HEILEN-TEST ✅.

## 8. Startbefehl für die Sitzung

```bash
cd /home/user/aban-news-landing
/opt/node22/bin/node automation/seo_beschreibung_heilen.mjs --selbsttest        # muss «SELBSTTEST OK» drucken
/opt/node22/bin/node automation/seo_beschreibung_heilen.mjs                     # Trockenlauf frisch (liest nur, ~40 s)
mkdir -p dropship/seo-beschreibung-2112
printf 'bis=2026-12-23\ndeckel=20\ngesamt=20\nwellen=1\nleer=nein\n' > dropship/seo-beschreibung-2112/frei.txt
SCHARF=1 PROBE=20 /opt/node22/bin/node automation/seo_beschreibung_heilen.mjs   # Kanarie: 20, je Untermuster verteilt
```

**Prüfen nach der Kanarie:**
1. Exit 0, «Stichprobe frisch zurückgelesen 20/20», 20 Ledger-Zeilen «ok».
2. Zwei Seiten per **WebFetch** ansehen (nicht curl, siehe Cache-Falle in CLAUDE.md): `<meta name="description">` muss der neue Text sein.
3. Nach dem App-Abgleich (1–3 Tage): HYPD `merchant_center_get_product` auf die gedruckten `de~CHF_99383214465~shopify_ZZ_…`-IDs. Die description muss der neue Text sein, ohne neue itemLevelIssues.

**Volllauf** (mit grüner Kanarie):

```bash
printf 'bis=2026-12-31\ndeckel=3000\nwellen=1\nleer=nein\n' > dropship/seo-beschreibung-2112/frei.txt
SCHARF=1 /opt/node22/bin/node automation/seo_beschreibung_heilen.mjs            # Tag 1: bis 3'000
/opt/node22/bin/node automation/seo_beschreibung_heilen.mjs --pruefen           # danach: Rückfall 0?
SCHARF=1 /opt/node22/bin/node automation/seo_beschreibung_heilen.mjs            # Tag 2: Rest (~2'900); Export ≤ 30 h (seo_voll_audit läuft täglich)
```

Exit-Codes: 10 = es konnte nichts geschrieben werden (Autopilot läuft), später nochmals · 11 = Freigabe fehlt · 12 = `google_titel_2112` schreibt gerade.

## 9. Rückweg

```bash
/opt/node22/bin/node automation/seo_beschreibung_heilen.mjs --zurueck                          # zählt nur
SCHARF=1 NUR=15412916060545,15412301922689 /opt/node22/bin/node automation/seo_beschreibung_heilen.mjs --zurueck   # Probe an 2
SCHARF=1 /opt/node22/bin/node automation/seo_beschreibung_heilen.mjs --zurueck                 # alle
```

- Der Rückweg nimmt den Text aus der **ersten** Sicherung und schreibt nur dort, wo live noch unser Wert steht. Der SEO-Titel bleibt.
- Danach gilt das Produkt als «zurueckgenommen» und wird nicht wieder automatisch geheilt.
- Sofortstopp: `frei.txt` löschen.

## 10. Nachmessung

- **Gleich nach der Kanarie:**
  - Ledger 20 × ok, Stichprobe 20/20
  - WebFetch der Meta-Beschreibung an 2 Seiten
  - `--pruefen` ohne Rückfall
- **Nach 7 Tagen (28.12.):**
  - SUCHTEXT-WACHE ✅: neu kaputt 0, Rückfall 0.
  - Bestand laut Export (Zeile der Wache): A 0, B 0.
  - Merchant: 50 zufällige geheilte Google-Angebote haben description = neu.
  - `merchant_center_summarize_issues` zeigt keine neue Beschreibungs-Meldung. FR-Angebote unverändert.
- **Nach 14 Tagen (04.01.2027), Wirkung, nur als Hinweis:**
  - In der Search Console (HYPD/OpenSEO) Impressionen, Klicks und CTR der 5'901 geheilten Produktseiten vergleichen: 28 T vor dem Schreiben gegen 14 T danach.
  - Vergleichsgruppe sind die 16'215 Produkte mit vollständiger Werbevorlage (Welle 2, in Welle 1 unberührt, gleiche Vorlagen-Familie, gleich über die Gruppen von `google_titel_2112` verteilt). Daraus die Differenz der Differenzen.
  - Dazu Merchant-Klicks der 2'200 Google-Angebote (`merchant_center_get_product_performance`).
  - Weihnachten, Preis- und Titeländerungen verzerren den Vergleich. Die Zahl ist darum ein Hinweis, kein Beweis.

## 11. Offen

- **Inhalt:** `mkSeo` sagt nur Titel + Shop + Lieferung, keine Produktfakten. Der Text ist besser als der kaputte, aber dünner als möglich. Zwei Alternativen:
  - der Vorschlag des Messers: `cj_snippet` mit Fakten ≤ 155 Zeichen, sonst `mkSeo`
  - eine **leere** Beschreibung: Merchant nimmt dann den ganzen Produkttext
  - Entscheid nach der Kanarie und dem Merchant-Nachweis.
- **Welle 2** (16'215, davon 5'452 im Google-Kanal) ist vorbereitet, aber aus. Vorher klären, ob WELCOME10 noch gilt (Google-Richtlinie 6324468: kein Werbetext in der Beschreibung).
- **F** (448, in 48 h 14 neue) entsteht in den drei CJ-Importern (`automation/cj_snippet.mjs`, Quelle 2). Nicht Teil dieses Schritts.
- **E leer** (41) bleibt bewusst aus (Begründung §3).
- Werkzeuge, die Texte per Ersatz umschreiben (z. B. `uhren_wasser_beleg.py`), speichern noch nicht geheilte Vorlagen neu. Die Wache meldet das als «neu kaputt», bis Welle 1 durch ist.
- 3 der vom Messer gezählten 250 B-Texte lassen sich nicht sicher als Vorlage erkennen. Sie bleiben in F.
- Für die FR-Übersetzung der Meta-Beschreibung meldet Shopify «veraltet». Der FR-Text ist vollständig und bleibt.
