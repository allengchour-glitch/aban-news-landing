# DE-Startreife: Texte, Schaufenster-Schutz, Google-Lücke (17.12.2026)

Grundlage: `DE-SICHTBARKEIT-1712.md` (offene Punkte §4.1–4.2), `DE-TEST-1712.md`. Markt `de-test` bleibt **DRAFT**.

**Fazit**
1. **A – DE-Texte geschrieben, CH unverändert:** 50/50 Produkte haben eine marktspezifische Fassung für «Deutschland (Test)» (85 Felder: 50 × Beschreibung, 35 × SEO-Beschreibung). CH-Text vorher/nachher per Hash identisch (50/50). `--pruefen`: 85 Adaptionen, 0 veraltet, 0 CH-Rest, 0 fehlend.
2. **B – Schaufenster-Schutz als Draft-PR #3444** (https://github.com/allengchour-glitch/aban-news-landing/pull/3444): Tag `markt-de-test` = Stufe 0, wird nie abgewählt (ausser bei Sperrgrund). Tests 222/222 + 71/71. Nicht gemergt.
3. **C – 17 Produkte nicht auf Google:** 16 hat das Schaufenster abgewählt (im Manifest, kommen nach Merge + `PHASE=aufnehmen` zurück, ≈ 314 Varianten), 1 ist gesperrt (`niedrig-bewertet-nicht-bewerben`, 5 Sterne/15) und muss im DE-Katalog ersetzt werden.
4. **Betreiber:** PR #3444 mergen, danach `PHASE=aufnehmen` des Schaufensters laufen lassen.

## A. Marktspezifische Produkttexte DE
**Möglich? Ja, laut Doku.** shopify.dev «Manage translations of merchant-provided content», Schritt 6 «Adapt content for a market»: `translationsRegister` mit `locale` = Hauptsprache des Shops (`de`) **und** `marketId` legt eine Adaption an, die nur Kunden dieses Markts sehen. Ohne `marketId` lehnt Shopify die Hauptsprache ab (`INVALID_LOCALE_FOR_SHOP`), der CH-Text lässt sich auf diesem Weg also gar nicht überschreiben. Die Plan-Einschränkung der Doku betrifft nur Theme-Inhalte, nicht Produkttexte.

**Ersetzt (nur diese Sätze, Rest Byte für Byte gleich):**
| CH | DE-Fassung |
|---|---|
| Lieferzeit Schweiz: … · Versand nur in die Schweiz und nach Liechtenstein | Lieferzeit Deutschland: … · Shop aus der Schweiz, Lieferung nach Deutschland |
| Versand CHF 7, ab CHF 50 gratis / Versand in der Schweiz ab CHF 50 gratis / Gratis-Versand ab CHF 50 / 🇨🇭 Gratis-Versand in der Schweiz ab CHF 50 | Versand 5,90 €, gratis ab 60 € |
| 30 Tage Rückgabe / 30 Tage Rückgaberecht / 30-Tage-Rückgaberecht | 14 Tage Widerrufsrecht / 14-tägige Widerrufsrecht |
| 🇨🇭 Schweizer Shop / Schweizer (Online-)Shop, Lieferung in die ganze Schweiz bzw. CH & LI / bei LuxeStyle Schweiz | Shop aus der Schweiz, Lieferung nach Deutschland |
| 💳 TWINT, Karte & Klarna / mit TWINT oder Klarna / · TWINT & Klarna | 💳 Karte & Klarna / mit Karte oder Klarna / (weg) |
| CHF 49.90 · … (Preis im Text) | (weg; Preis steht in EUR an der Kasse) |

- Trockenlauf mit Diff (3 Beispiele: Mesh-Bluse, Leinen-Set, Abendkleid Sirène) → `dropship/de-test-1712/markttexte/trockenlauf.json`.
- Scharf: 85 geschrieben, 85 zurückgelesen (Wert + Markt-ID), 0 Fehler, CH-Hash 50/50 gleich → `…/markttexte/geschrieben.json`.
- Gegenprobe: Produkt ohne Markt-Filter hat weiter die CH-Sätze, 0 globale `de`-Übersetzungen.
- Werkzeug `automation/de_markttexte_1712.py`: Trockenlauf Standard, `SCHARF=1`, `--pruefen`, `--zurueck` (translationsRemove mit `marketIds` = nur DE), `--selbsttest` 19/19 (inkl. fail-closed: unbekannter CH-Satz → Feld wird nicht geschrieben).

**Nicht belegt / offen:**
- Ob die App «Google & YouTube» für einen DE-Feed die Markt-Adaption nimmt oder den Grundtext. Nach dem Live-Schalten im Merchant-Export prüfen (z. B. `mechanische-automatikuhr-im-casual-stil-473344`).
- `-10% mit WELCOME10` bleibt im DE-Text (nicht Teil des Auftrags). Gilt der Code im DE-Markt nicht, Satz nachziehen.
- Ändert jemand später den CH-Text, wird die Adaption «outdated», bleibt aber sichtbar. `--pruefen` meldet das (Exit 2) → Wächter-Kandidat für die Startphase.
- Titel und SEO-Titel enthalten keine CH-Sätze, darum unverändert.

## B. GMC-Schaufenster-Schutz
- Branch `claude/gmc-schutz-markt-de-1712` von `origin/main`, Draft-PR **#3444**.
- Änderung: `MARKT_SCHUTZ_TAGS = ['markt-de-test']`; in `stufe()` nach «bewährt» → Stufe 0 (auch mit Ausschlussfeld, ohne Kategorie-Deckel, ohne Nachfrage-Obergrenze). Sperrgründe schlagen das Tag weiter.
- Tests: `gmc_schaufenster_test.mjs` 222/222 (vorher 213), `gmc_schaufenster_lauf_test.mjs` 71/71; ohne die neue Zeile 4 rot.

## C. Google-Kanal-Lücke (17 von 50, gemessen 17.12., Publication 302872297857)
Spalten: Varianten · Manifest (letzte Aktion) · Grund heute → mit PR #3444.

| Produkt (Handle) | Var. | Manifest | heute | mit PR |
|---|---|---|---|---|
| polka-dot-retro-kleid-daisy-deep-v-mit-schleife | 16 | ab-versucht 24.11. | Stufe 3 (Budget/Deckel) | Stufe 0 |
| blumen-maxikleid-fleurette-neckholder-mit-fishtail | 45 | ab-versucht 24.11. | Stufe 3 | Stufe 0 |
| herren-sommerhemd-monsieur-french-court-style-kurzarm | 15 | ab-versucht 24.11. | Stufe 3 | Stufe 0 |
| etuikleid-lumea-cut-out-sheath | 24 | ab-versucht 24.11. | Stufe 3 | Stufe 0 |
| t-shirt-kleid-casa-locker-mit-print | 30 | ab-versucht 24.11. | Stufe 3 | Stufe 0 |
| sommer-top-sole-v-neck-mit-knopfleiste | 16 | ab-versucht 24.11. | Stufe 3 | Stufe 0 |
| boho-kleid-indigo-armellos-mit-knopfleiste-volant | 30 | ab-versucht 24.11. | Stufe 3 | Stufe 0 |
| herren-strickhemd-amalfi-ajour-knit-camp-kragen | 15 | ab-versucht 24.11. | Stufe 3 | Stufe 0 |
| strick-cape-aria-solid-poncho-optik | 12 | ab-versucht 24.11. | Stufe 3 | Stufe 0 |
| quadratische-doppelsteg-sonnenbrille-aus-metal-621900 | 7 | ab-versucht 10.12. | Stufe 3 | Stufe 0 |
| breites-edelstahlarmband-fur-damen-631400 | 9 | ab-versucht 02.11. | Stufe 3 | Stufe 0 |
| armellose-strickweste-mit-rundhalsausschnitt-633100 | 25 | ab-versucht 28.10. | Stufe 3 | Stufe 0 |
| retro-armband-aus-edelstahl-627100 | 2 | ab-versucht 28.10. | Ausschlussfeld `Shopping_ads` | Stufe 0 |
| dreiteiliges-winter-set-mutze-schal-handschuhe-615100 | 10 | ab-versucht 09.11. | Stufe 3 | Stufe 0 |
| atmungsaktiver-viskose-schal-fur-damen-630300 | 28 | ab-versucht 03.11. | Stufe 3 | Stufe 0 |
| herren-langarmshirt-stehkragen-610800 | 30 | ab-versucht 28.10. | Stufe 3 | Stufe 0 |
| sommerkleid-armellos-damen-tailliert-elegant-schwarz | 4 | – | Sperrtag `niedrig-bewertet-nicht-bewerben` | bleibt draussen → im DE-Katalog ersetzen |

- «ab-versucht» zählt im Manifest als abgewählt (`parseManifest`), also holt `PHASE=aufnehmen` die 16 nach dem Merge zurück.
- Kein Produkt wurde von hier publiziert (der Kanal gehört dem Schaufenster).

## Dateien
- `automation/de_markttexte_1712.py` (neu)
- `dropship/de-test-1712/markttexte/trockenlauf.json`, `geschrieben.json` (Rückweg: `SCHARF=1 … --zurueck`)
- PR #3444: `automation/lib/gmc_schaufenster.mjs`, `automation/lib/gmc_schaufenster_test.mjs`
- Hinweis: Werkzeug und Protokolle hat der Auto-Committer im Sitzungszweig mitgenommen (Commit `bf469b5ba2`), nicht diese Sitzung.

## Unabhängige Prüfung (17.12.2026, live)
Urteil: **OK**. Alle Angaben oben nachgemessen; nichts korrigiert werden musste am Shop oder am PR.
- CH-Texte: 50/50 Produkte, Fingerabdruck jetzt = `ch_sha_vorher` = `ch_sha_nachher` aus `geschrieben.json`; 0 globale `de`-Übersetzungen (Abfrage ohne `marketId`).
- DE-Fassungen: alle 85 Adaptionen sind byte-gleich mit `umschreiben(Original)` → es gibt keine anderen Änderungen als die Ersetzungstabelle. Rest-Suche über alle 85 (CHF, TWINT, 🇨🇭, Liechtenstein, «30 Tage», «Schweiz» ausser im Satz «Shop aus der Schweiz, Lieferung nach Deutschland»): 0. HTML-Tag-Stapel aller 50 Beschreibungen vorher = nachher. Stichprobe 6 Felder (Ring 606900, Midikleid 600200, Strick-Cape, Ohrringe 025280, Leinen-Set Lino, Sommer-Top Sole) von Hand gelesen: sauber.
- `--selbsttest` 19/19, `--pruefen` 85/0/0/0 Exit 0.
- PR #3444: offen, Draft, nicht gemergt, nur die 2 Dateien (+38/−1), Zweig enthält `origin/main`. Tests im Zweig: 222/222, lauf 71/71, workflow 51/51, pins 22/22. Gegenprobe: Zeile entfernt → 218 ok, 4 Fehler. Die «nie»-Gründe stehen in `stufe()` vor der neuen Zeile.
- C: 17 von 50 nicht auf Publication 302872297857 bestätigt; 16 im Manifest auf `origin/main` mit «ab-versucht», Varianten 318 − 4 = 314.

**Zusätzliche offene Punkte (Prüfer):**
- Der DE-Text verspricht «Versand 5,90 €, gratis ab 60 €» — das ist der **geplante** Tarif (`DE-TEST-1712.md` Schritt 10); die DE-Versandzone gibt es noch nicht. Beim Anlegen der Zone genau diese Werte nehmen, sonst Texte nachziehen.
- «Lieferzeit Deutschland: 10–20 Werktage» ist aus dem CH-Text übernommen; die DE-Linienwahl erlaubt bis 25 Tage. Vor dem Live-Schalten mit den echten DE-Laufzeiten abgleichen.
- Sommerkleid `sommerkleid-armellos-damen-tailliert-elegant-schwarz`: 5 Sterne/15 Bewertungen, trägt aber `niedrig-bewertet-nicht-bewerben` → das Tag wirkt veraltet. Vor dem Ersetzen klären, wer es gesetzt hat (nur auf Anweisung entfernen).
- 23 der 35 DE-SEO-Beschreibungen sind länger als 160 Zeichen (max. 194), weil «Shop aus der Schweiz, Lieferung nach Deutschland» länger ist — Google kürzt nur die Anzeige, kein Fehler.
- Bericht und Prüfabschnitt sind noch nicht committet (der Auto-Committer nimmt `dropship/` mit).
