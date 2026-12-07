# Winkel 2 — SUCHE (Kunden-Hebel-Lauf 07.12.2026, nur lesend)

Stand: 07.12.2026, gemessen ca. 06:50–07:40 UTC. Nichts im Shop, in Werbekonten, Klaviyo, Metricool, Merchant Center oder Theme geändert. Einzige Schreibstelle: diese Datei.
Das Repo ist öffentlich: keine Namen, Mail-Adressen, Konto-Nummern; Kunden nur als Zahl.

## 1. Kernbefund in fünf Sätzen

1. Suche liefert 322 von 1'318 echten Sitzungen in 30 Tagen (24 %). Google allein 254, davon 16 Warenkörbe und 3 Käufe (1,2 %; über 13 Wochen 7 Käufe aus 472 Sitzungen = 1,5 %). Bing, DuckDuckGo, Ecosia und Yahoo zusammen 68 Sitzungen, 0 Warenkörbe.
2. Google-Suche wächst von selbst (Sitzungen je Woche: 13–25 im September, 35–55 im November, 95 in der Woche 30.11.–06.12.), aber 77 % aller Impressionen stehen auf Position über 35 und liefern dort 24 von 163 Klicks. Texte und Titel bewegen diese Seiten in 1–3 Wochen kaum: die 22 «nahen» Seiten (Position 10–35, mindestens 20 Impressionen) haben zusammen 1'490 Impressionen; selbst wenn ein Fünftel davon auf Seite 1 käme, wären das etwa +9 Klicks in 28 Tagen.
3. Der einzige belegte Hebel von Gewicht ist ein ZEITFENSTER, kein Textfeinschliff: Fasnacht. Schweizer Nachfrage im Cluster Januar+Februar 2026 = 83'670 Suchen (Keyword Planner), im Shop liegen 1'807 Kostüme in `kostueme-fasnacht` (55 Wörter Text, Position 42–47, 0 Klicks), 1'673 davon ab Schweizer Lager. Der Saison-Autopilot beginnt Fasnacht erst am 25.01.2027, Valentinstag am 24.01.2027 — also dann, wenn die Suche längst läuft und neue Seiten noch gar nicht ranken.
4. Wirkung ehrlich: im Zeitraum der nächsten 1–3 Wochen bringt Suche NULL zusätzliche Kunden aus neuen Seiten. Die Arbeit muss aber jetzt beginnen, weil der Nutzen ab etwa 10.01. fällt. Fasnacht: Median etwa 2 Kunden (Spanne 0–30) bis 10.02., Erwartungswert etwa 4. Valentinstag: etwa 0,2 Kunden. Alles andere in diesem Bericht ist kleiner.
5. Für die nächsten drei Wochen selbst sind Kanäle ohne Platzierungswettbewerb stärker als Suche: ChatGPT (648 Sitzungen/30 T = 49 %), Google-Gratis-Einträge (Merchant listings: 31,6 % Klickrate gegen 0,39 % bei Produkt-Snippets) — beides gehört zu anderen Winkeln; hier nur als Zahl.

## 2. Messungen (Quelle, Datum)

| Was | Wert | Quelle |
|---|---|---|
| GSC gesamt 07.11.–04.12. (28 T) | 194 Klicks, 25'204 Impressionen, 0,77 % Klickrate; Klicks/Tag 6,2 (erste 14 T) → 7,6 (letzte 14 T); Impressionen/Tag 793 → 1'007 | OpenSEO `get_search_console_performance` [date], 07.12. |
| GSC Land/Gerät, CH | Handy 8'822 Impr / 109 Klicks (1,24 %, Pos 43,5); PC 13'794 / 59 (0,43 %, Pos 54,8); Tablet 199 / 8 | [country, device], 07.12. |
| GSC Darstellung | Produkt-Snippets 17'913 Impr / 69 Klicks (0,39 %, Pos 55,6); **Händler-Einträge (Merchant listings) 57 Impr / 18 Klicks (31,6 %, Pos 8,1)**; Bewertungs-Snippets 26 / 0 | [searchAppearance], 07.12. |
| Positionsbänder (deutsche Seiten ohne Feed-URLs, 2'000 Seiten mit den meisten Klicks) | Pos ≤10: 345 Seiten, 1'655 Impr, 78 Klicks · 10–20: 235 S., 667, 52 · 20–35: 167 S., 1'765, 9 · 35–50: 274 S., 5'042, 7 · 50–100: 558 S., 8'348, 17 | [page] 2 Seiten à 1'000 Zeilen, selbst ausgewertet |
| Sammlungen (DE) | 459 Seiten, 11'297 Impr, 22 Klicks, mittlere Position 53,3; nur 27 Sammlungen auf Pos ≤ 10 | [page], 07.12. |
| Suche nach Suchmaschine, 30 T, nur Menschen | Google 254 (16 Warenkörbe, 3 Käufe) · DuckDuckGo 26 · Bing 22 · Ecosia 13 · Yahoo 7 (zusammen 0 Warenkörbe) | ShopifyQL `sessions … GROUP BY referrer_name WHERE referrer_source='search'`, 07.12. |
| Google-Suche je Woche (Sitzungen / Warenkörbe / Käufe) | 07.09. 18/0/0 · 14.09. 25/1/0 · 21.09. 16/1/1 · 28.09. 13/0/0 · 05.10. 48/0/0 · 12.10. 23/2/1 · 19.10. 25/1/0 · 26.10. 29/2/1 · 02.11. 35/3/1 · 09.11. 48/4/1 · 16.11. 42/1/0 · 23.11. 55/2/1 · **30.11. 95/6/1** (13 volle Wochen: 472 / 23 / 7) | ShopifyQL GROUP BY week, 07.12. |
| Kanäle, 30 T, nur Menschen | direkt 966 (55 Körbe, 7 Käufe) · Suche 322 (16, 3) · Social 23 (1, 0) · unbekannt 6 | ShopifyQL GROUP BY referrer_source, 07.12. |
| Landeseiten aus Suche, 30 T | Rizinus-Wickel-Produkt 46 Sitzungen / 6 Körbe / **2 Käufe (4,3 %)** · Startseite 36/2/0 · Weihnachtspyjama-Familie 34/3/0 · Rizinus-Ratgeber 29 (+12 FR) /0/0 · alle übrigen ≤ 4 Sitzungen | ShopifyQL GROUP BY landing_page_path, 07.12. |
| ChatGPT-Kanal | 648 Sitzungen/30 T (49 % der echten), Warenkorb 7,3 % gegen 4,0 %, Kasse→Kauf mobil 17 % (4/23) gegen 38 % (3/8); Wochen 150/168/118/161/156 | `dropship/_chatgpt_kanal_verlauf.tsv` (Messgerät `automation/chatgpt_kanal_messen.py`, 07.12. 03:09 UTC) |
| Sitemap | 115'051 Web-URLs + 113'670 Bild-URLs eingereicht, zuletzt gelesen 06.12. 06:18 UTC, 0 Fehler, 0 Warnungen; im 28-T-Fenster haben rund 2'000 Seiten überhaupt Impressionen | Opus Growth `gsc_sitemaps`, 07.12. |
| Rizinus-Cluster (GSC 04.09.–04.12.) | Produkt: «rizinusöl wickel» 252 Impr / 4 Klicks / Pos 9,4 · «… bauch» 173 / 4 / 7,6 · «… kaufen» 44 / 3 / 3,8 · «… schweiz» 37 / 4 / 1,9 · «… set» 24 / 0 / 6,7; 28-T-Seite: 853 Impr, 47 Klicks, 5,5 %, Pos 8,3. Ratgeber 120 Impr / 3 Klicks / Pos 9,9 | OpenSEO [query,page] Filter «rizinus», 07.12. |
| Nachfrage Rizinus (Keyword Planner CH/de) | «rizinusöl wickel»: 20–40 pro Monat bis Mai 2026, dann Juli 1'000 · Aug 590 · Sep 880 · Okt 720; «rizinusöl» 5'400, «rizinusöl kaufen» 480, «leberwickel» 320, «bauchwickel» 110 | Opus Growth → Google Ads `google_ads_keyword_historical_metrics`, 07.12. |
| Fasnacht (Keyword Planner CH/de, Jan+Feb 2026) | «fasnachtskostüme» 27'100+18'100, «fasnacht kostüm» 6'600+6'600, «faschingskostüm» 1'900+1'300, «karneval kostüm» 1'600+1'300, «kostüm damen» 1'000+880, «fasnachtskostüm damen» 1'000+720, «gruppenkostüm» 1'300+720, «clown kostüm» 1'300+1'000, «einhorn kostüm» 1'000+880, «fasnachts deko» 1'600+720 u. a. = **83'670** (Kopfbegriff «fasnacht» 22'200+49'500 nicht mitgezählt); Okt 2026 erst 590 («fasnacht kostüm»), 1'300 («fasnachtskostüme») | wie oben |
| Fasnacht-Seiten im Shop | `kostueme-fasnacht` 1'807 Produkte, 55 Wörter Text, SEO-Titel «Fasnachtskostüme: Kostüme, Perücken & Masken | LuxeStyle»; `kostueme-ch-lager` 1'673 Produkte, 70 Wörter; `ft-damenkostuem` 308 / `ft-kinderkostuem` 327 Produkte, 0 Wörter. GSC 3 Monate: `kostueme-fasnacht` 71 Impr, 0 Klicks, 19 Anfragen, Pos 42–47 («fasnachtskostüme schweiz» 42,7; «fasnachts kostüm ostschweiz» 42,2) | Admin API `collectionByHandle`, OpenSEO, 07.12. |
| Valentinstag (Keyword Planner Jan+Feb 2026) | «valentinstag geschenk» 8'100+18'100 (Kopf), Schwanz ohne Kopf 6'140: für ihn 320+720, für sie 110+210, freund 480+720, freundin 170+390, schweiz 90+260, ideen 390+1'300, deko 390+590 | wie oben |
| Valentinstag im Shop | keine Sammlung, keine Seite mit «valentin» im Titel (0 Treffer). Vorhanden: `herz-schmuck` 158 Produkte (Pos 31,5, 29 Impr), `herz-schmuck-ketten` 36, `-armbaender` 56, `-ringe` 23, `partner-paare` 15, `partnerlook-paare` 27 | Admin API, 07.12. |
| Saison-Kalender | Valentinstag 14.02.2027 → Aufbau ab 24.01.; Fasnacht Basel 15.02.2027 → ab 25.01.; Silvester ab 10.12.; `silvester-neujahr` hat 0 Produkte (Regel TAG «silvester»). Fasnacht 2027 liegt 8 Tage früher als 2026 (Basel 23.02.2026) | `python3 automation/saison_wache.py --liste`, Admin API, 07.12. |
| Index-Stand (inspect_urls, gratis) | «URL is unknown to Google»: `/pages/geschenkkarte-schweiz`, `/pages/geschenke`, `/collections/geschenke-unter-30`, `/collections/silvester-neujahr` (alle vier NICHT im Ledger der Index-Runden 1–9) und `/collections/rizinusoel` (Runde 8, am 06.12. «angeboten», am 07.12. immer noch unbekannt → Betreiber-Antrag offen oder Google hat noch nicht gelesen). «Discovered»: Ratgeber `luftbefeuchter-groesse-raum-ratgeber` (nicht im Ledger). «Crawled – currently not indexed»: `blitzversand-schweiz` (2'942 Produkte), `premium-geschenke` (Runde 8), `geschenke-fuer-kinder`. Indexiert: `luftbefeuchter`, `handwaermer`, `kuschel-heizdecken`, `winter-kaelte`, `geschenke-fuer-sie`/`-ihn`, `geschenke-unter-50-franken`, Seite `weihnachtsgeschenke-last-minute` | OpenSEO `inspect_urls` (3 Aufrufe), `dropship/_gsc_index_angefragt.tsv`, 07.12. |
| Geschenkkarte | Produkt `luxestyle-gutschein` «Digitale LuxeStyle Geschenkkarte per E-Mail», ACTIVE, CHF 25–100 | Admin API, 07.12. |
| Schaufenster-Stufe «Nachfrage/Anlass» | PR #3331 gemergt 06.12. 21:25 UTC (wirkt erst nach dem nächsten `aufnehmen`-Lauf) | `gh api repos/…/pulls/3331`, 07.12. |

## 3. Was nicht messbar war (und warum)

* **GA4 ist im OpenSEO-Projekt nicht verbunden** (`get_search_opportunities` → `ga4_not_connected`, `get_project_context` → `googleAnalytics.connected:false`). Ersatz: ShopifyQL (nur Menschen). GA4-Käufe sind ohnehin 0 (Task #102).
* **OpenSEO hat 1 Credit** (`whoami`), `get_keyword_metrics` und SERP-Abfragen entfielen. Ersatz für Suchvolumen: Google-Ads-Keyword-Planner über Opus Growth (lesend, gratis; Schweiz, Deutsch, 12 Monate bis Oktober 2026, gerundete Schätzungen, Monat November fehlt, «avg» ist das 12-Monats-Mittel).
* GSC anonymisiert seltene Anfragen: Summe der Anfrage-Klicks 72, der Seiten-Klicks 196. Daten ab 04.10.2026. Die letzten drei Tage sind unvollständig; das Fenster endet am 04.12.
* Keine Gegenprobe der öffentlichen Seiten per WebFetch nötig (nur Admin-API-Lesungen und GSC).

## 4. Befunde

* **B1 — Suche wächst, konvertiert aber nur wie der Durchschnitt.** Google 254 Sitzungen/30 T, 3 Käufe (1,2 %). Wochenreihe oben. Die Quote 1,2–1,5 % ist die Rechengrundlage für alle Wirkungsangaben unten.
* **B2 — Die Sichtbarkeit liegt hinter der Wahrnehmungsgrenze.** 77 % der Impressionen auf Position über 35; Sammlungen im Mittel Position 53. Die Kollektionstexte-Runden (Task #84: 85 Kollektionstexte; darunter 47 Elektronik-Seiten vom 05.12.) haben bisher keine messbare Wirkung (Nachmessung am 19.12.). Index-Runden 5 und 7 zeigten dasselbe: indexiert ≠ gefunden (Position 36–68 nach 3–4 Tagen).
* **B3 — Rizinus ist der einzige belegte Such-Treffer** (4,3 % Kaufquote aus 46 Sitzungen, 2 Käufe; Pos 1,9–9,4; Ratgeber und Produkt verlinken sich gegenseitig, FAQ-Block, Sammlung `rizinusoel`). Es ist bereits ausgereizt: mehr Klickrate bei gleicher Position bringt höchstens +6 Klicks im Monat (siehe Rechenweg suche-5). Das Öl selbst können wir nicht verkaufen (der Wickel nennt «Rizinusöl ist nicht enthalten»; das eigene Produkt ist eine Haaröl-Mischung mit Mineralöl).
* **B4 — Fasnacht ist die grösste ungenutzte Nachfrage mit passender Ware.** Siehe Messtabelle. Die Ware liegt in der Schweiz (Fortura, 1–3 Tage), die Seiten haben fast keinen Text, und der Saison-Autopilot ist für Werbung gebaut (21 Tage Vorlauf), nicht für Suche. Der Halloween-Fall (Journal 14.10.: Seite nie von Google abgerufen) ist dasselbe Muster.
* **B5 — Valentinstag: gleiche Lücke, aber kleiner** (Schwanz 6'140 Suchen; der Kopfbegriff 26'200 ist für uns nicht erreichbar). Lieferbarkeit: CJ-Ware braucht 10–20 Werktage (Bestellschluss 11.01.), nur CH-/EU-Lager schlägt die Frist später.
* **B6 — Händler-Einträge sind 80-mal besser als Produkt-Snippets.** 31,6 % gegen 0,39 % Klickrate (18 Klicks aus 57 Impressionen). Das stützt den Merge der Schaufenster-Stufe (#3331) und die Reihenfolge «Nachfrage zuerst»; weiterer Ausbau gehört zum Google-Winkel.
* **B7 — Index-Lücken bei Geschenk-Seiten.** Google kennt die Geschenkkarten-Seite, `/pages/geschenke` und `/collections/geschenke-unter-30` (5'231 Produkte) nicht; sie standen in keiner Index-Runde. `/collections/rizinusoel` (Nabe aller Rizinus-Produkte) steht seit 06.12. in Runde 8 und ist am 07.12. noch unbekannt — nachfragen, ob Runde 8 gestellt wurde. Anträge sind billig (Betreiber-Klick), bringen nach der Erfahrung der Runden 5 und 7 aber erst Sichtbarkeit, wenn die Seite etwas hat, das ranken kann.
* **B8 — Winter-Kopfbegriffe sind unerreichbar in 3 Wochen.** «luftbefeuchter» 18'100 (Dez 2025) / 22'200 (Jan 2026), «handwärmer» 6'600/5'400, «heizdecke» 5'400/3'600, «winterjacke damen» 27'100 (Nov 2025), «beheizbare socken» 3'600/5'400: unsere Seiten stehen auf Position 25–78 (`luftbefeuchter`-Produktseite 123 Impr, Pos 25,3; `handwaermer` 56 Impr, Pos 72–78). Der Ratgeber `luftbefeuchter-groesse-raum` ist «Discovered» (265 Wörter).
* **B9 — Weihnachten ist für CJ-Ware vorbei.** Weihnachtspyjama-Familie: 34 Such-Sitzungen, 3 Warenkörbe, 0 Käufe; Peak der Suche jetzt, aber 10–20 Werktage Lieferung. Nur Ware ab Schweizer Lager und die digitale Geschenkkarte (CHF 25–100, per E-Mail) kommen bis 24.12.
* **B10 — Leere Seite im Sitemap-Bestand:** `silvester-neujahr` hat 0 Produkte. Silvester-Suche 2025: «silvester deko» 2'400, «silvester outfit damen» 1'900 (Dezember), Ware müsste aus dem Schweizer Lager kommen; nicht lohnend (siehe unten).

## 5. Massnahmen (nach Nutzen geordnet; Umsetzung durch die Sitzung, ausser wo «Betreiber» steht)

### suche-1 — Fasnacht-Seiten jetzt aufbauen (statt am 25.01.)
* **Warum jetzt:** Die Suche beginnt Anfang Januar (2027 acht Tage früher als 2026); neue Seiten brauchen Wochen, bis sie ranken (belegt nur der Anfang: Runde 5, Position 36–68 nach 3–4 Tagen; der volle Weg bis Seite 1–2 ist hier nicht gemessen — Annahme 4–6 Wochen).
* **Was:** (1) Kaufberatungs-Abschnitt (H2, 5–7 Stichpunkte, 2–3 H3-Fragen, interne Links nur auf Menü-Sammlungen) für `kostueme-fasnacht`, `ft-damenkostuem`, `ft-kinderkostuem`, `kostueme-ch-lager` nach Muster `automation/elektronik_seo_0512.py` (Altwert-Ledger, Rückweg, Selbsttest, Wächter). (2) Bis zu vier neue Smart-Sammlungen nach Suchabsicht, nur wenn je ≥ 12 saubere Produkte (Gruppen-/Paarkostüme, Tierkostüme, Masken & Perücken, Herren), Regel nach Titel-KOPF mit Wortgrenzen, erst Trockenlauf; ohne Tags `dublette-fortura`/`doppelbestand-fortura`, ohne Erotik-/Klingen-/Waffenattrappen-Ware, ohne Lizenzfiguren. (3) Ein Ratgeber «Fasnachtskostüm kaufen: Damen, Herren, Kinder und Gruppen» (900–1'100 Wörter, 6–10 Links auf die Sammlungen). (4) IndexNow für alle neuen/geänderten URLs.
* **Betreiber:** nur der Index-Antrag der neuen Seiten (siehe suche-4, Runde 10b).
* **Rechenweg (Annahmen gekennzeichnet):** Suchen im Cluster Jan+Feb 2026 = 83'670. Szenario S1 (Seiten bleiben über Pos 35; Annahme 0,02 % der Suchen werden Klicks): 17 Klicks. S2 (Pos 15–30; Annahme 0,2 % — gestützt auf die eigene Klickrate 0,5 % je Impression in Pos 20–35, mal etwa 40 % Sichtbarkeit): 167 Klicks. S3 (Pos 6–12; 3 % der Suchen — gestützt auf den eigenen Rizinus-Cluster: 47 Klicks bei etwa 1'100 Suchen/Monat = 4,3 %, mit Abschlag): 2'510 Klicks. Gewichte 40/50/10 % (Schätzung, nicht gemessen): Erwartungswert 341 Klicks, Median S2 167 Klicks. Mal Kaufquote 1,2–1,5 % (gemessene Google-Suche): Median **etwa 2 Kunden**, Erwartungswert **etwa 4**, Spanne 0,2–38 bis 10.02.
* **Messung danach:** GSC [query,page] mit Seitenfilter `kostueme-` und `ft-`, am 21.12., 04.01., 18.01., 01.02.; Ziel bis 18.01.: Position ≤ 30 für «fasnachtskostüme schweiz» und «fasnacht kostüm», ≥ 300 Impressionen/Woche für den Cluster; ShopifyQL Landeseiten `/collections/kostueme-*` aus Suche (Sitzungen, Körbe, Käufe).

### suche-2 — Valentinstag-Sammlung und Ratgeber ab 20.12.
* **Was:** Sammlung `valentinstag-geschenke` aus Herz-/Partner-/Paar-Schmuck (`herz-schmuck*`, `partner-paare`, `partnerlook-paare`, `personalisierte-ketten`) und Geschenken unter CHF 50; Mitglieder nur, was bis 12.02. lieferbar ist (CH-/EU-Lager; CJ-Ware nur bis Bestellschluss 11.01., Rückbau-Datum im Saison-Eintrag); ein Ratgeber «Valentinstag-Geschenke Schweiz» (800–1'000 Wörter). Der Termin 20.12. ist 8 Wochen vor dem 14.02. (statt des bisherigen 24.01.); Fasnacht (15.02.) entsprechend 21.12., siehe suche-1 (dort früher, weil die Nachfrage grösser ist).
* **Rechenweg:** Schwanz-Cluster 6'140 Suchen (Jan 1'950, Feb 4'190). S2 (Pos 15–30, 0,2 %): 12 Klicks; Kopfbegriff 26'200 bei 0,02 %: 5 Klicks. Zusammen etwa 17 Klicks × 1,2–1,5 % = **0,2 Kunden** bis 14.02. Klein; die Arbeit lohnt, weil sie nur 2 Stunden kostet und die Sammlung zugleich Klaviyo/Metricool-Anlass ist.
* **Messung:** GSC [page] `valentinstag-geschenke` am 18.01. und 01.02.

### suche-3 — Saison-Autopilot: SEO-Vorlauf 8 Wochen
* **Was:** `automation/saison_wache.py` bekommt je Anlass eine zweite Frist `SEO-Start = Termin − 56 Tage` und meldet «SAISON-SEO: Anlass … fällig» in der Keepalive-Ampel (nur bei Fälligkeit, wie bisher); Fristen für Muttertag (09.05.2027 → 14.03.), Ostern (28.03. → 31.01.), Halloween (31.10. → 05.09.) kommen automatisch aus dem Kalender. Code-Änderung nur per Pull-Request (Betreiber merged), Selbsttest erweitern.
* **Warum:** Die 21 Tage Vorlauf stammen aus der Werbe-Logik (Black Week). Für Suche ist es zu spät; sonst wiederholt sich Fasnacht/Valentinstag bei Muttertag und Ostern.
* **Wirkung:** keine eigene Kundenzahl (Voraussetzung für suche-1, -2 in jeder künftigen Saison). Aufwand 1–1,5 h, risikoarm, per Git umkehrbar.

### suche-4 — Index-Runde 10 (Betreiber, 10 Minuten)
* **10a heute (4 URLs, keine steht in Runde 1–9):** `https://luxestyle.ch/pages/geschenkkarte-schweiz`, `https://luxestyle.ch/pages/geschenke`, `https://luxestyle.ch/collections/geschenke-unter-30`, `https://luxestyle.ch/blogs/ratgeber/luftbefeuchter-groesse-raum-ratgeber` (drei «unbekannt», einer «Discovered»; vorher Admin-Status ACTIVE prüfen, wie im Ledger-Verfahren). Dazu die Rückfrage, ob Runde 8 (u. a. `collections/rizinusoel`) gestellt wurde: `rizinusoel` war am 07.12. noch «unbekannt».
* **10b nach dem Bau von suche-1/-2 (vermutlich 14.–16.12.):** die neuen Fasnacht-Seiten und die Valentinstag-Sammlung (höchstens 10 Anträge pro Tag).
* **Menüpfad für den Betreiber:** search.google.com/search-console → Property `luxestyle.ch` → oben «URL prüfen» → URL einfügen → «Indexierung beantragen» (je URL etwa eine Minute; pro Tag ungefähr 10).
* **Nicht (erneut) beantragen:** `blitzversand-schweiz`, `geschenke-fuer-kinder` («Crawled – currently not indexed»; `premium-geschenke` stand schon in Runde 8): Anträge helfen dort nicht, es fehlt Inhalt/Verlinkung (Lehre Runde 5/7).
* **Wirkung ehrlich:** 0–2 Klicks in 3 Wochen. Sie ist Voraussetzung, damit die Fasnacht-Seiten rechtzeitig gecrawlt sind; der Index-Antrag der Geschenkkarten-Seite macht ausserdem den einzigen lieferzeitsicheren Artikel bis 24.12. auffindbar.
* **Messung:** `inspect_urls` am 10.12. und 14.12. (coverageState), GSC-Impressionen der fünf Seiten am 21.12.

### suche-5 — Rizinus-Ratgeber: Produktkarte über dem Text
* **Was:** Im Ratgeber `rizinusoel-wickel-anwendung-anleitung` (29 + 12 Sitzungen in 30 T, 0 Warenkörbe, nur zwei Textlinks) oberhalb der ersten Überschrift eine Produktkarte (Bild, Preis ab CHF 16.90, Knopf) auf `rizinusol-wickel-wiederverwendbar-bauch-nacken`; Wortlaut ohne Heilversprechen (der Artikel sagt selbst «Ritual, kein Heilmittel»). Artikel-Text vorher sichern, Rücklesen.
* **Rechenweg:** 41 Sitzungen/30 T × angenommene 10 % Durchklick = 4 Produktseiten × 4,3 % (gemessene Kaufquote dieses Produkts aus Suche) = **0,18 Käufe/30 T**. Klein, aber messbar und in 0,5 h gemacht.
* **Messung:** ShopifyQL Landeseite des Artikels: Warenkörbe vorher 0/41; nach 30 Tagen (06.01.) Körbe aus dieser Landeseite; Klicks auf den Knopf nur indirekt.

## 6. Verworfen / nicht empfohlen

* **Kopfbegriff-Sammlungen per Text nach vorne bringen** (Luftbefeuchter, Handwärmer, Heizdecke, Kapuzenjacken, Sportrucksäcke, Powerbank): Position 25–78 gegen Grossanbieter, die 22 nahen Seiten haben zusammen 1'490 Impressionen = höchstens +9 Klicks/28 T bei 20 % Erfolg; die Wirkung der Textrunde vom 05.12. ist noch nicht gemessen (Task #84, 19.12.). Erst dann entscheiden.
* **Weiteres Rizinus-SEO** (Titel, Meta, FAQ): Pos 1,9–9,4, +6 Klicks/Monat = +0,26 Kunden/Monat, dazu Heilversprechen-Risiko; Öl selbst nicht verkaufbar (Kosmetik-Entscheid 30.08., CJ-Öle eingestellt).
* **Index-Anträge für «Crawled – currently not indexed»-Seiten** (siehe suche-4).
* **Sitemap ausdünnen / Langschwanz-Produkte `noindex`:** 115'051 URLs bei etwa 2'000 Seiten mit Impressionen ist ein echtes Crawl-Thema, aber riskant und in 3 Wochen nicht messbar. Nur als Entscheid für 2027 vormerken.
* **Silvester-Seite aufbauen:** Termin 31.12., CJ-Ware kommt nicht mehr, `silvester-neujahr` hat 0 Produkte; Aufwand ohne Ware sinnlos. Entweder leer lassen oder aus dem Sitemap nehmen (Hygiene, kein Kundenhebel).
* **Weihnachts-Seiten weiter ausbauen** (Pyjama, Pullover): Peak der Suche jetzt, aber 10–20 Werktage Lieferung; 34 Sitzungen → 3 Körbe → 0 Käufe.
* **Geschenkgutschein/-karte als Suchbegriff** (2'400 + 2'400 Suchen im Dezember 2025): von Marken-Gutscheinen grosser Händler besetzt; unsere Karte höchstens als Antwort in KI-Antworten. Verlinkung auf den Last-Minute-Seiten ist trotzdem sinnvoll (kostenlos, in suche-4 mitgedacht), aber ohne Zahl.
* **Bing/DuckDuckGo/Ecosia gezielt bearbeiten:** 68 Sitzungen, 0 Warenkörbe in 30 T.
* **OpenSEO-Credits nachkaufen:** nicht nötig, der Keyword Planner über Opus Growth deckt Suchvolumen gratis ab.

## 7. KI-Sichtbarkeit (kurz)

ChatGPT bringt 648 Sitzungen/30 T. Die FAQ-Runden 5 und 6 sind live (Runde 6: 13 ChatGPT-Landekollektionen, Journal 03.12.), der tägliche Abgleich löscht die Blöcke nicht mehr (Journal 01.12.); Wirkung wird am 17.12. gemessen (Task #70). Beste ChatGPT-Landeseiten (30 T): `pc-gaming` 16 Sitzungen/0 Körbe, Startseite 15/2, `thermo-strumpfhose` 13/1, `damen-jacken-kunstfell` 11/4/1 Kauf, `weihnachten-2026` 8/1. Die Kassen-Lücke (Kauf/Kasse mobil 17 % gegen 38 %) ist kein Suchthema (anderer Winkel). Ein Index-Antrag für die Fasnacht-Seiten hilft auch Bing/ChatGPT, weil ChatGPT den Bing-Index liest (IndexNow läuft bereits).

## 8. Reproduktion (nur lesende Befehle)

* GSC: OpenSEO `get_search_console_performance` projectId `443c940c-93c9-4feb-9d0c-1e4d1d88c6cf`, `last_28_days`, Dimensionen `["query"]`, `["page"]` (je 2 Seiten à 1'000), `["date"]` (last_3_months), `["country","device"]`, `["searchAppearance"]`, `["query","page"]` mit `minImpressions 8`; Filter `query contains rizinus`, `page contains kostueme-fasnacht`.
* Index: OpenSEO `inspect_urls` (je ≤ 10 URLs), Opus Growth `gsc_sitemaps`.
* ShopifyQL über `automation/kaufwille_zeile.gql` (Admin-API, Eimer-Etikette im Helfer): `FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_completed_checkout GROUP BY <referrer_name | landing_page_path | week | referrer_source> WHERE human_or_bot_session = 'human' [AND referrer_source = 'search'] SINCE -30d UNTIL today`.
* Suchvolumen: Opus Growth `google_ads_read` → `google_ads_keyword_historical_metrics` (geo 2756 Schweiz, Sprache 1001 Deutsch).
* Shop-Lesungen: `collectionByHandle`, `articles`, `products(query:…)`, `collections(query:…)` (ohne das Feld `publishedOnCurrentPublication`, das die App nicht darf).
* Saison: `python3 automation/saison_wache.py --liste`.
