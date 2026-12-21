# Abgeschnittene Suchbeschreibungen heilen — Spur A (21.12.2026)

**Kurz:** 5'889 aktive Produkte (Trockenlauf 21.12. 19:04 UTC, Endstand nach der Nachbesserung §12) haben eine SEO-Beschreibung, die mitten
in einer Rabattzeile abbricht («… Jetzt –10% mit Code…»). Google übernimmt genau diesen Text in die Gratis-Einträge und in das Suchergebnis.
Das Werkzeug `automation/seo_beschreibung_heilen.mjs` ersetzt ihn durch die Vorlage aus `seo-optimizer.mjs` (ohne Code und ohne «…»).
**Heute wurde nichts geschrieben**, es gab nur Trockenläufe. Die Sitzung startet die Kanarie (§8), sobald sie es will — **vorher das Werkzeug
committen und pushen** (die Einträge im Tageslauf stehen schon auf origin, das Werkzeug noch nicht, §11).

## 1. Befund (gemessen)

Grundlage ist der Bulk-Export `/tmp/seo_voll_export.jsonl` vom 21.12. 16:36 UTC mit 67'386 aktiven Produkten. Live nachgelesen am 21.12. um 19:04 UTC
(Endstand nach der Nachbesserung; der erste Trockenlauf 18:20 UTC hatte 5'901, darunter 12 Druck-Produkte, die jetzt ausgenommen sind):

| Klasse | Export | live Kandidat | davon Google-Kanal | SEO-Titel leer |
|---|---:|---:|---:|---:|
| A «… Jetzt –10% mit Code…» | 4'354 | 4'345 | 1'571 | 1'621 |
| A «… Jetzt –10% mit…» | 694 | 694 | 273 | 592 |
| A «… Jetzt –10%…» | 267 | 263 | 104 | 210 |
| A «… Rückgabe. Jetzt…» | 197 | 197 | 92 | 45 |
| A «… 30 Tage Rückgabe…» | 119 | 119 | 47 | 3 |
| A «… 30 Tage…» | 24 | 24 | 11 | 0 |
| B Autopilot-Werbetext, abgeschnitten | 247 | 247 | 94 | 3 |
| **Welle 1 gesamt** | **5'902** | **5'889** | **2'192** | **2'474** |
| E leer (nur erkannt, AUS) | 41 | – | – | – |
| Welle 2: vollständige Werbevorlage «… Code WELCOME10.» (nur erkannt, AUS) | 16'215 | – | – | – |
| F «… …» aus `cj_snippet.mjs`: eigener, am Wort gekürzter Satz (nicht anfassen) | 448 | – | – | – |

- Ausgenommen: 1 Produkt, das seit dem Export nicht mehr aktiv ist (rc-panzer-gelandefahrzeug-mit-schussfunktion-808e43), und **12 Druck-Produkte**
  mit dem Tag `printful_personalized_product` (4 Schweiz-Sticker, 4 Tassen-Sets, 4 Partner-Shirts; 8 davon im Google-Kanal). Die erste Fassung
  erkannte nur die Tags «pod/printful/selbst-gestalten» und hatte sie als Kandidaten (Prüfer-Befund, §12). Sperrliste und leere Titel kamen nicht vor.
- Bei 368 Fällen weicht der Titel-Teil vom heutigen Titel ab: **360 nur im Trennzeichen/Leerraum** (« · » statt « – »), **8 mit wirklich anderem
  Titel** (gezählt mit der seoBasis-Normalisierung). Der neue Text nimmt immer den heutigen Titel.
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
  - Trennzeichen werden nur MIT Leerraum daneben zu « – »; Bereiche und Einheiten ohne Leerraum bleiben («S–2XL», «58–61 cm», «N·m»). Vorher
    machte `seoBasis` daraus «S – 2XL» (12 der Kandidaten-Texte, Nachbesserung §12).
- **SEO-Titel:** Er bleibt bytegenau, wie er live steht, null bleibt null. Er wird trotzdem **mitgesendet**, weil SEOInput beide Felder ersetzt (Falle Codex R511). Ist der SEO-Titel gleich dem Produkttitel, speichert Shopify null. Das gilt nicht als Fehler.
- **Ausnahmen:**
  - Druck-/Editor-Ware: ein Tag mit printful, prodigi, pod (als Wort), selbst-gestalten oder editor — Hausregel aus `alt_titel_abgleich.py`
    plus `DRUCK_TAGS` aus `druck_profil.py` (`printful_personalized_product`, `prodigi_personalized_product`)
  - `dropship/_seo_titel_einfrieren.tsv`, gilt bis einschliesslich «bis»
  - nicht ACTIVE
  - Produkttitel leer
  - neuer Text ungültig
  - vom Rückweg zurückgenommen
  - Pingpong: schon zweimal geheilt und wieder kaputt (wird nur gemeldet)
- **Sperrklassen bewusst NICHT ausgenommen** (Entscheid nach Prüfer-Befund, steht auch im Kopf des Werkzeugs): Gemessen sind 37 der 5'889
  Kandidaten in einer Sperrklasse von `google_preis_2112.sperrklasse` (heikel 32, Kostüm 16, Klinge 3, google-gesperrt 2, Rauchzubehör 1;
  überlappend), 8 Treffer davon im Google-Kanal. Der neue Text nennt nur Titel, Shop und Lieferung, ohne Werbetext und ohne neue Aussage, und
  ändert weder Kanal noch Sichtbarkeit; die Sperrklassen regeln Werbung und Google-Kanal (Schaufenster/`google_sperrliste`), nicht den Text.
  Ausschliessen hiesse, dass dort «… Jetzt –10% mit Code…» stehen bleibt. Wer anders entscheidet: einordnen() um eine Sperrklassen-Regel ergänzen.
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
  - Die Lage wird **vor jedem Paket neu gelesen** (gh api). Der Zeitplan «06:45 UTC» driftet über den ganzen Tag: gemessen 21.12. per gh api
    Starts 10.–13.12. 22:13–23:54, 15./16.12. 02:38, 16.–21.12. 12:44–17:33 UTC, je ~2 min. Ein festes sicheres Zeitfenster gibt es nicht; startet
    ein Lauf mitten in der Welle, warten die Produkte mit leerem SEO-Titel ab dem nächsten Paket («wartet-autopilot»), ein Rückfall dazwischen
    erscheint in SUCHTEXT-WACHE.
- **Export:** höchstens 30 h alt und mindestens 40'000 Produkte.
- **Je Paket à 25:**
  1. frisch lesen und live neu einordnen
  2. **vor** dem Schreiben eine Zeile in die Sicherung `sicherung_<lauf>.jsonl` (fsync)
  3. `productUpdate`
  4. aus der Antwort zurücklesen. Sind SEO-Titel und Beschreibung nicht genau wie gewollt, bricht der ganze Lauf ab (Exit 1).
- **Nach dem Lauf:** Ledger `ledger.tsv`, Stichprobe von 20 Produkten frisch zurückgelesen, Eimer-Etikette nach jeder Antwort.

## 5. Trockenlauf (Endstand 21.12.2026 19:04 UTC, liest nur)

Befehl: `SUCHTEXT_PLAN=…/nachbesserer/plan_a_endstand.jsonl node automation/seo_beschreibung_heilen.mjs`, 41 s, Exit 0.
Schlusszeile: «FERTIG (trocken): 5889 würden geschrieben · Plan … · keine gültige Freigabe».

- 5'902 live gelesen, **5'889 würden geschrieben**: 2'192 im Google-Kanal, 2'474 mit leerem SEO-Titel. Ausgenommen: 12 pod, 1 nicht-aktiv.
- Kontrollgruppe von `google_titel_2112` unter den Kandidaten: 584 (wird mitrepariert).
- Wiederholung 21.12. 22:21–22:31 UTC auf frischem Export (22:19 UTC, 67'452 Produkte; der alte Export ging beim Container-Neustart 22:02 UTC verloren und wurde nur lesend neu gezogen), Exit 0: 5'901 live gelesen, **5'889 würden geschrieben** (Google 2'192, SEO-Titel leer 2'474, Kontrollgruppe 584), Ausnahmen: pod 12; neuer Text endet auf «…» 0 · «Code» 0 · WELCOME10 0. Laufzeit 10½ min statt 41 s, weil parallele Workflows den API-Eimer teilen. Plan: `nachbesserer/runde2/plan_a.jsonl` im Sitzungs-Scratchpad.
- Neuer Text:
  - Länge 101 / p10 113 / Median 117 / p90 127 / max 151
  - endet auf «…» 0 · «Code» 0 · WELCOME10 0 · «%» 1 (Titel)
  - gegenüber dem Trockenlauf 18:20 UTC sind genau 12 Texte anders: Bereiche bleiben («(Damen, S–2XL)», «Grösse L 58–61 cm», «(3–6 Jahre)»)
- Alter der kaputten Texte (description_tag.updatedAt): Oktober 5'587 · November 142 · Dezember 160.
- Plan und Zusammenfassung liegen im Sitzungs-Scratchpad: `nachbesserer/plan_a_endstand.jsonl` und `…_zusammenfassung.json` (der erste Lauf
  18:20 UTC: `suchtexte_2112/plan_a.jsonl`).
- Kanarie-Vorschau (PROBE=20, Startwert 2112): je Untermuster abwechselnd mit und ohne SEO-Titel. 15481681019265 [A-code], 15449042485633 [A-mit],
  15447887282561 [A-10], 15450258112897 [A-jetzt], 15454201184641 [A-rueckgabe], 15453825401217 [A-30tage], 15449059131777 [B-clip],
  15473459331457 [A-code, leer] … (20 Stück; andere als um 18:20, weil die Druck-Produkte jetzt fehlen und der Zufall darauf aufbaut).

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
  - Zeilenkopf ist seit der Nachbesserung der Eintragsname: Aufseher-Zeile 19:07 UTC (über `_start` + `bewerte`) «⚠️ SUCHTEXT-WACHE: 3 neue kaputte
    Beschreibungen (kunstleder-casual-sneaker-mit-flacher-sohle-391872 «…be, sichere Zahlung. Code W…», …) · 48 h: 6431 Produkte geprüft …» —
    vorher stand der Name doppelt («⚠️ SUCHTEXT-WACHE: ⚠️ SUCHTEXT: …»). Das ⚠️ bleibt, bis die 3 B-Texte geheilt sind oder aus dem 48-h-Fenster fallen.
- **SUCHTEXT-HEILEN-TEST** `--selbsttest`:
  - Attrappen-Shop mit der SEOInput-Regel, kein Netz, Wegwerf-Ordner. Dazu ein echtes `mkApi` gegen ein gefälschtes fetch.
  - Endstand 21.12. (nach der Nachbesserung): **188/188 Prüfungen, Mutationsprobe 52/52 rot** (Kopie an einem anderen Pfad unverändert grün), 52 s bei Last 4–5, 195 s bei Last 13 (19:10 UTC).
- Register: Selbsttest grün (19:06 UTC 417 Prüfungen, 19:13/19:14 UTC 472 — die Zahl wächst durch parallele Workflows), Mutationsprobe 40/40 (19:07 UTC).
- Wiederholung nach dem Container-Neustart, 21.12. 22:11–22:16 UTC (Last 25 auf 4 Kernen): Werkzeug 188/188 und Mutationsprobe 52/52 rot, Register 472 Prüfungen grün, Register-Mutationsprobe 84 von 84.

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

- Der Rückweg nimmt den Text aus der **ersten** Sicherung und schreibt nur dort, wo live noch unser Wert steht. Der SEO-Titel bleibt **live**
  (google_titel_2112 darf ihn seit der Heilung geändert haben); weicht er von der Sicherung ab, zählt der Rückweg das («SEO-Titel live ≠ Sicherung n»,
  Shopify-null bei «Titel = Produkttitel» zählt nicht). Ist ein SEO-Titel verloren gegangen: gezielt
  `SCHARF=1 TITEL_ZURUECK=1 NUR=<pid> node automation/seo_beschreibung_heilen.mjs --zurueck` stellt den gesicherten mit zurück.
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
  - In der Search Console (HYPD/OpenSEO) Impressionen, Klicks und CTR der 5'889 geheilten Produktseiten vergleichen: 28 T vor dem Schreiben gegen 14 T danach.
  - Vergleichsgruppe sind die 16'215 Produkte mit vollständiger Werbevorlage (Welle 2, in Welle 1 unberührt, gleiche Vorlagen-Familie, gleich über die Gruppen von `google_titel_2112` verteilt). Daraus die Differenz der Differenzen.
  - Dazu Merchant-Klicks der 2'192 Google-Angebote (`merchant_center_get_product_performance`).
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
- **Werkzeug im Repo:** erledigt. Die Sitzung hat `automation/seo_beschreibung_heilen.mjs`, `automation/seo-optimizer.mjs` und
  `tools/taegliche_pruefungen.py` mit dem Sammel-Commit bc69114113 (19:16 UTC) eingecheckt und gepusht; um 22:17 UTC gemessen: Werkzeug und
  seo-optimizer gleich `origin/claude/luxestyle-status-tztnn1`.
- `automation/seo-optimizer.mjs` läuft auch als Actions-Workflow auf main (`seo-optimizer.yml`); die Bereichs-Änderung in `seoBasis` wirkt dort erst
  nach einem Merge nach main.
- Der Tageslauf läuft seit 19:09 UTC in Scheiben (Workflow «Konnektoren-Nachbesserung»). SUCHTEXT-WACHE lief darin um 19:31 UTC selbst
  (⚠️ 3 neue kaputte Beschreibungen, die bekannten B-Texte, 16 s). SUCHTEXT-HEILEN-TEST steht in `tools/taegliche_pruefungen.py --stand` noch als
  «fällig» (nie im Tageslauf gelaufen). Seit dem Container-Neustart 22:02 UTC ist bis 22:17 UTC keine neue Scheibe gestartet.

## 12. Nachbesserung nach der unabhängigen Prüfung (21.12. 18:50–19:10 UTC)

Je Befund zuerst ein Test, der auf dem alten Stand rot war, dann die Behebung:

| Befund (Schwere) | rot vorher | Behebung | grün nachher |
|---|---|---|---|
| POD-Regel traf den Druck-Tag nicht (mittel): 12 Printful-Produkte im Plan | Selbsttest 166/171 (Attrappen mit `printful_personalized_product` / `prodigi_personalized_product` geschrieben) | `POD = /printful\|prodigi\|\bpod\b\|selbst-gestalten\|editor/i` + 2 Mutanten | 171/171; Trockenlauf: «pod 12», genau die 12 pids des Prüfers |
| Werkzeug nicht committet (mittel) | — | nicht behebbar in diesem Schritt (Commit verboten) → Sitzung, §11 | — |
| Sperrklassen nicht entschieden (niedrig) | — | bewusst zugelassen, gemessen 37 Kandidaten, begründet in §3 und im Kopf des Werkzeugs | — |
| Autopilot nur einmal je Lauf geprüft (niedrig) | 171/173 (Attrappe: Autopilot startet nach Paket 2, leerer SEO-Titel aus Paket 3 wurde geschrieben) | Lage vor jedem Paket neu, Paketgrösse für den Test einstellbar, Mutant | 173/173 |
| Drei Schutzbedingungen ohne Test (niedrig) | Mutationsprobe 44/51: 6 Mutanten überlebten (Export-Mindestgrösse, Patch-Erkennung ×3, Läufe von gestern, Länge 155), der main()-Mutant war gar nicht anwendbar | Tests mit Attrappen-gh für `autopilotLage`, Export-Mindestgrösse, `main()`-Weiche (main steht jetzt VOR der Mutationsliste), `neuGueltig` > 155 | Mutationsprobe 52/52 |
| Rückweg stellte einen verlorenen SEO-Titel nie her (niedrig) | 174/176 | Rückweg zählt «SEO-Titel live ≠ Sicherung», `TITEL_ZURUECK=1` stellt den gesicherten mit zurück; Standard bleibt live (sonst würde google_titel_2112 rückgängig gemacht); 3 Mutanten | 176/176 |
| Präfix doppelt in der Aufseher-Zeile (nit) | 185/188 | Zeilenkopf = Eintragsname (`WACHE_NAME = 'SUCHTEXT-WACHE'`), Register-Beispiele auf das echte Format, statische Kopplungsprüfung im Register | 188/188, Register 417/417 |
| «380 ältere Titel» übertrieben (nit) | — | gezählt: 360 nur Trennzeichen, 8 wirklich anders (bei 368 nach POD-Ausschluss) | §1 |
| `mkSeo` spreizt Bereiche (nit) | seo-optimizer 31/32 | `seoBasis` ersetzt Striche/Punkte nur mit Leerraum daneben | 32/32; 12 Texte anders, nur die Bereiche |
