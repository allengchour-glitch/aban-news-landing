# Google-Ads-Lauf 1712: Messprotokoll + Wache

Stand 17.12.2026. Klasse ADS-WACHE. Kein HYPD-Aufruf mit Schreibwirkung, nichts freigegeben/angewendet, kein Budget angefasst.

## Befund (vorher)
- Zwei Shopping-Kampagnen existieren seit 17.12. (Bessere Produkte 1712 = 24637553211, Schmuck 1712 = 24648692050, Konto 7198263241). Stand der Berichte: beide PAUSIERT, Kosten 0.
- Stopp-Regeln (CHF 30 ohne Kauf, CHF 8 je Produkt, Marken-Anteil, 14 Tage) standen nur als Prosa in `GOOGLE-ADS-SCHMUCK-1712.md` §5. Keine Abfrage, keine Rechnung, kein Skript: die Routine haette bei jeder Runde neu denken muessen.
- Tracking: Aktion «Kauf» (7840141331) hat am 16.12. 19:56 UTC erstmals einen Aufruf empfangen, kein Kauf einem Klick zugeordnet.

## Ursache
Waechter fehlte (Dauerauftrag 05.10.: jede Klasse braucht Regel + Waechter). HYPD ist nur in Sitzungen aufrufbar, darum kann der Aufseher die Live-Daten nicht selbst holen: Abfragen und Rechnung muessen getrennt sein.

## Aenderung
- `automation/ads_wache_gaql.json`: fertige GAQL (Kampagne, Produkt je item_id, Suchbegriffe, Kauf-Aktion), Schwellen, Marken-/Muellliste (aus den Negativlisten beider Berichte + Echtgold/Diamant/Gebraucht usw.), Eingabeschema.
- `automation/ads_wache_auswerten.py`: liest die Ergebnisdatei, druckt «ADS: …» + Pause-/Negativ-ENTWURF-Text, Exit 0/1/2. `--selbsttest`: 25 Koeder/Gegenproben (CHF 31 ohne Kauf ⚠️, mit Kauf nicht, 29.99 nicht, 30.00 ⚠️, pausiert nicht, Status fehlt = ENABLED, Produkt 8.00/7.99, Wortgrenze «christmas»≠«christ», Laufzeit 14/13 Tage, Tracking nie/5 Tage/nicht gelesen, verschachtelte GAQL-Zeile, leere Eingabe = unklar). `--mutation`: 10 absichtlich kaputte Varianten (Grenzen verschoben, Conversions/Status ignoriert, > statt >=, ohne Wortgrenze, leere Markenliste) muessen alle erkannt werden.
- `tools/ads_wache.md`: Ablauf fuer die Routine (4 Schritte, ohne Nachdenken).
- `tools/taegliche_pruefungen.py`: Eintraege ADS-WACHE-TEST und ADS-WACHE-MUTATION (laufen im Aufseher-Tageslauf; Live-Auswertung nur in der Runde, weil HYPD nur in Sitzungen geht).
- Zeile in `dropship/AUTONOMER-MODUS.md` (Verweis auf tools/ads_wache.md).

## Zahlen nachher
- Selbsttest OK (25 Pruefungen), Mutation 10 von 10 erkannt, Register-Selbsttest OK (303 Pruefungen).
- Probelauf mit dem heutigen Stand (beide PAUSED, 0 Kosten, Kauf-Aufruf 16.12.): `ADS: ✅ 2 Kampagnen (0 laufen), CHF 0.00, 0 Klicks, 0 Kaeufe; Kauf-Aufruf zuletzt 16.12. 19:56 UTC, Kauf zugeordnet nie`, Exit 0.

## Messprotokoll (von der Runde fortzuschreiben, eine Zeile je Lauf)
| Zeit UTC | ADS-Zeile | Entwurf angelegt | Bemerkung |
|---|---|---|---|
| 17.12. 22:30 | ✅ 0 laufen, CHF 0.00 (Probelauf aus Berichtsstand, nicht live gemessen) | nein | Wache gebaut |

## Offen
- Erste echte Live-Abfrage: GAQL-Feldnamen gegen die HYPD-Antwort pruefen (`shopping_performance_view`, `search_term_view` fuer Shopping-Kampagnen kann leer sein; dann «unklar» statt ok). Produkt-«Warenkorb» ist nur messbar, wenn eine Warenkorb-Aktion existiert; sonst zaehlt all_conversions = 0 bei jedem Produkt (Regel greift dann nach CHF 8 immer: gewollt streng).
- Marken-Liste und Schwellen aendern nur in der JSON, danach beide Proben.

## PRÜFER (17.12., unabhängig)
- Selbsttest, Mutation (10/10), Register-Selbsttest (303) und JSON frisch gelaufen: OK. Eigene Köder (CHF 31 ohne Kauf ⚠️, mit Kauf nur Produkt/Marken-Regeln, leere Eingabe = unklar Exit 2): wie behauptet.
- KORRIGIERT: «925» stand in der Müllliste, ist aber ein legitimer Suchbegriff des Schmuck-Sortiments (Silberarmband 925, S925-Cuban) und steht auch nicht in der Negativliste 1712 → Wache hätte «925» als Negativ vorgeschlagen und Marken-/Müll-Anteil aufgebläht. Entfernt; Proben danach OK.
- Unbewiesen bis zum ersten Live-Lauf: `segments.date >= …` ohne Obergrenze (falls HYPD «Datumsbereich» ablehnt: `BETWEEN '2026-12-17' AND '<heute>'`), und `last_received` ist kein sicheres GAQL-Feld von conversion_action (von Hand übertragen, wie im Hinweis steht).

| 18.12. 01:45 UTC | Uhren-Test 1205: 88 Impr./0 Klicks/CHF 0 seit Wiedereinschalten; Schmuck 1712: 1 Impr.; Bessere Produkte 1712: 0 Impr. (Klicks maximieren, Cap 0.50 seit 17.12. ~23:00); keine Stopp-Regel ausgelöst | nächste Kontrolle 09:43 UTC |

| 18.12. 09:45 UTC | Uhren-Test 1205: CHF 1.57, 3 Klicks, 438 Impr., 0 Conv. · Schmuck 1712: 8 Impr., CHF 0 · Bessere Produkte 1712: 5 Impr., CHF 0 (seit 17.12.) · Stoppregel nicht ausgelöst · kein Google-Kauf |

## Lauf 18.12.2026 17:45 UTC (HYPD GAQL, 17.–18.12.)
Uhren-Test 1205: CHF 6.09 · 13 Klicks · 1'474 Impr. · 0 Conv. · Bessere Produkte 1712: CHF 0.36 · 1 Klick · 91 Impr. · 0 Conv. · Schmuck 1712: CHF 0 · 24 Impr. Stopp-Regel (≥ CHF 30 neue Kosten ohne Kauf) nicht erreicht, keine Änderung. Nächster Lauf 19.12. 01:45 UTC (trig_01Rx21CP3psPrbeRzme2w3Ee).

## Lauf 19.12.2026 01:45 UTC (HYPD GAQL, 17.–19.12.)
- Uhren-Test 1205: CHF 12.15 · 26 Klicks · 1'912 Impr. · 0 Conv. (davor 6.09/13/1'474).
- Bessere Produkte 1712: CHF 3.64 · 9 Klicks · 634 Impr. · 0 Conv. (davor 0.36/1/91).
- Schmuck 1712: CHF 0.80 · 2 Klicks · 100 Impr. · 0 Conv. (davor 0/0/24).
- Stoppregel (≥ CHF 30 neue Kosten ohne Kauf, Produkt ≥ CHF 8 ohne Warenkorb): nicht erreicht. Kein Pause-Entwurf. Naechste Kontrolle in 8 h.

## Lauf 19.12. 09:46 UTC (GAQL seit 17.12.)
Uhren-Test 1205: CHF 13.60 · 29 Klicks · 2'228 Impr. · 0 Conv. (Tagesbudget CHF 20 laut Betreiber-App). Bessere Produkte 1712: CHF 3.80 · 10 · 936 · 0. Schmuck 1712: CHF 0.80 · 2 · 131 · 0. Stopp-Regel (≥ CHF 30 NEUE Kosten seit 17.12. ohne Kauf) nicht erreicht, kein Pause-Entwurf. Gesamttest Uhren seit 05.12.: CHF 58.56/125 Klicks/0 Käufe (Ende-Bericht in ADS-TESTS-0512.md); Betreiber-Frage «pausiere Google / weiter» offen. Nächster Lauf 19.12. 17:47 UTC.

## Lauf 19.12.2026 17:50 UTC (Routine, HYPD GAQL 17.–19.12.)
- Uhren-Test 1205 (PAUSIERT seit 19.12.): CHF 13.60 · 29 Klicks · 2'271 Impr. · 0 Conv.
- Bessere Produkte 1712: CHF 7.04 · 18 Klicks · 2'036 Impr. · 0 Conv.
- Schmuck 1712: CHF 0.80 · 2 Klicks · 214 Impr. · 0 Conv.
- Stopp-Regeln (≥ CHF 30 neu ohne Kauf / Produkt ≥ CHF 8 ohne Warenkorb): nicht erreicht. Keine neue Bestellung mit utm google. Weiter laufen lassen, nächste Kontrolle 20.12. 01:49 UTC.

## 19.12.2026 abends · R478 · manuelle Gegenprüfung

- Seit 17.12. Bessere Produkte 1712 CHF 10.58 / 27 Klicks / 2937 Impressionen. Schmuck 1712 CHF 0.80 / 2 / 268. Beide aktiv, je CHF 5 Tagesbudget, je 0 gemeldete Conversions. Uhren-Test pausiert.
- Stichprobe 8 Varianten und 15 Suchbegriffe. Höchste Produktkosten CHF 3.17. Aktion 7840141331 aktiv, Datum des letzten Signals unbekannt. Kein Budget- oder Kampagneneingriff. [Kaufweg und Vorschlag](codex-social/antwort/CODEX-LUXESTYLE-20261219.md).

## Lauf 20.12.2026 01:50 UTC
Seit 17.12.: Bessere Produkte 1712 CHF 12.37 / 31 Klicks / 3142 Impr. / 0 Conv.; Schmuck 1712 CHF 0.80 / 2 / 283 / 0; Uhren-Test 1205 (pausiert) CHF 13.60 / 29 / 2271 / 0. Teuerstes Produkt CHF 3.38 (Fitness-Tracker, 8 Klicks). Stopp-Regeln (Kampagne CHF 30, Produkt CHF 8 ohne Warenkorb) nicht erreicht. Suchbegriffe: Uhren-Test zog Ricardo/Fremdmarken (pausiert), die zwei neuen ohne offensichtlichen Müll. Nächste Kontrolle 20.12. 09:51 UTC.

## Lauf 20.12.2026 09:52 UTC
Seit 17.12.: Bessere Produkte 1712 CHF 14.48 / 36 Klicks / 3396 Impr. / 0 Conv.; Schmuck 1712 CHF 0.80 / 2 / 334 / 0. Teuerstes Produkt CHF 3.63 (Senioren-Smartwatch, 8 Klicks). Keine Bestellung seit #1068 (17.12.), kein Klick-Kauf. Stopp-Regeln (Kampagne CHF 30, Produkt CHF 8) nicht erreicht, nichts geändert. Nächste Kontrolle 20.12. 17:52 UTC.

- 20.12. 20:00 UTC: Bessere Produkte 1712 CHF 19.23/47 Klicks/4267 Impr./0 Conv.; Schmuck 1712 CHF 0.98/3/523/0; Stopp-Regeln nicht erreicht, keine Aenderung. Folge-Kontrolle 21.12. 04:03 UTC.

- 21.12. 04:05 UTC: Bessere Produkte 1712 CHF 20.37/50 Klicks/4766 Impr./0 Conv.; Schmuck 1712 CHF 1.78/5/633/0; Top-Produkt Senioren-Smartwatch CHF 4.39/10 Klicks. Stopp-Regeln (30/8) nicht erreicht, keine Aenderung. Folge 21.12. 12:05 UTC.

## Lauf 21.12. 12:06 UTC
Bessere Produkte 1712: CHF 21.64 · 54 Klicks · 5036 Impr. · 0 Conv. (ENABLED). Schmuck 1712: CHF 1.78 · 5 · 642 · 0 (PAUSED seit 21.12. ~07:45, Betreiber). Top-Produkt Senioren-Smartwatch CHF 4.72/11 Klicks, Fitness-Tracker 4.25/10, Plüsch Berner 2.53/8. Stopp-Regeln (≥ CHF 30 / Produkt ≥ CHF 8) nicht erreicht → nichts geändert. Hinweis: Ad-Titel zeigen noch alte SEO-Titel mit «| LuxeStyle CH» — Google übernimmt die neuen Titel vom 21.12. mit Verzögerung.

## 21.12.2026 ~15:35 UTC · Kampagne pausiert (Werbefreigabe des Betreibers)
«Bessere Produkte 1712» 24637553211 ENABLED → PAUSED (Adspirer `pause_campaign`), zurückgelesen per HYPD-GAQL: 5 von 5 Kampagnen PAUSED. Schlussstand 17.–21.12.: CHF 22.85 · 59 Klicks · 5'291 Impr. · 0 Conv. (heute CHF 2.85/10 Klicks). Die 8-h-Kette endet; ab jetzt tägliche Werbe-Wache (nur lesen) und Neustart-Entwurf am 26.12. Regeln: `dropship/ADS-AUTOMATION-2112.md`.

## 21.12.2026 19:05 UTC · Ads-Wache repariert, Probelauf mit echten HYPD-Antworten (nur Lesen)
HYPD lehnte die Abfragen mit `segments.date >= …` ab (gemessen: «Expects filters … finite date range»), der Auswerter las das HYPD-Format nicht (ENABLED mit CHF 31 → ✅ CHF 0.00) und prüfte die Produktregel je Zeile. Jetzt `--abfragen` (BETWEEN START AND HEUTE), HYPD-Antworten unverändert, Produktregel je Produkt-ID über alle Varianten. Probelauf 17.–21.12.: `ADS: ✅ 2 Kampagnen (0 laufen), CHF 24.63, 64 Klicks, 0 Kaeufe; Kauf-Aufruf zuletzt 16.12. 19:56 UTC`. Je Produkt-ID ist der Fitness-Tracker (3 Varianten, CHF 6.87) teurer als die Senioren-Smartwatch (CHF 5.34) — die Läufe oben verglichen nur Einzelzeilen. Kein Produkt ≥ CHF 8. Der Kauf-Tag hat seit 16.12. 19:56 UTC keinen Aufruf: vor dem Neustart prüfen.
