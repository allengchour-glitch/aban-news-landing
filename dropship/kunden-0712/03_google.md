# Winkel 3 — GOOGLE-GRATIS-EINTRÄGE (Merchant Center, Kunden-Hebel-Lauf 07.12.2026, nur lesend)

Stand: 07.12.2026, gemessen 08:42–09:20 UTC. Nichts im Shop, in Werbekonten, Klaviyo, Metricool, Merchant Center, Theme oder bei Social geändert. Einzige Schreibstelle: diese Datei (die Planer-Kopie lag im Scratchpad, nicht im Repo).
Das Repo ist öffentlich: keine Namen, Adressen, Konto-Zugänge; Kunden nur als Zahl. Marken: **GEMESSEN** = heute abgefragt, **RECHNUNG** = aus gemessenen Zahlen, **SETZUNG** = Annahme.
Vorarbeit gelesen (nichts davon neu gebaut): `KUNDEN-HOLEN-2026-12-04.md` §3, `GOOGLE-FEEDBACK.md`, `GOOGLE-BEHALTEN.md`, `GOOGLE-VERKEHR-WARUM-2026-10-09.md`, `origin/main:dropship/GMC-SCHAUFENSTER-2810.md`, `automation/google_behalten.py`, Schwesterberichte `02_suche`, `04_saison`, `05_bezahlt`, `08_sortiment`. Der Vorgänger-Spähtrupp zu diesem Winkel war an «API Error 529» ausgefallen; die Werkzeuge liefen diesmal, Ausfälle siehe §8.

## 1. Kernbefund in sechs Sätzen

1. **Der Gratis-Kanal wächst gerade von selbst, ist aber winzig:** Shopify zählt Sitzungen mit `utm_campaign=sag_organic` (= Merchant-Link) pro Woche 3 → 5 → 13 → **20** (09.11., 16.11., 23.11., 30.11.); das Merchant Center zählt Klicks 18 → **34** (Woche 23.–29.11. → 30.11.–06.12.). Das macht bei der gemessenen Kaufquote (1.0–1.9 %) rechnerisch **0.2–0.4 Kunden pro Woche**. Zwei der letzten Bestellungen (#1052 am 30.11., #1053 am 04.12.) kamen über diesen Weg.
2. **Ablehnungen sind kein Engpass:** 130 Angebote (höchstens 0.15 % der 88 519 Varianten; Merchant zählt Angebote, mindestens ein Teil steht zusätzlich im fr-Feed) sind abgelehnt oder offen, davon 10 veraltete Geschenkkarten-Zeilen; die Geschenk-Kollektionen stehen zu 99–100 % im Kanal. Mehr Produkte auf Google zu legen bringt nichts: 59 Klicks auf 24 245 Produkte = **0.0024 Klicks je Produkt und Monat**; 48 Produkte (0.06 % der Varianten) tragen alle Klicks und Impressionen der letzten 90 Tage.
3. **Die Stufe «Nachfrage/Anlass» ist gebaut, gemergt und wirkt:** PR #3331 gemergt 06.12. 21:25 UTC, Handstart `aufnehmen` 21:45 UTC (249 Produkte zurück, davon 96 über Nachfrage-Tags); heute stehen 187 Produkte (1 769 Varianten, 22 % der Obergrenze von 8 000) allein über diese Stufe im Schaufenster. Es fehlen zwei Dinge: **11 von 48 sichtbaren Produkten tragen kein Schutz-Tag**, und die **Anlass-Datei ist leer** (`anlaesse: []`).
4. **Weihnachten auf Google nachzuziehen lohnt nicht:** `weihnachten-2026` steht zu 12 % im Kanal (38 von 318), 246 der fehlenden 280 tragen das Ausschlussfeld (billige Ware), CJ-Ware kommt nach dem Kipptag (09./10.12.) nicht mehr bis 24.12.; die einzige lieferbare Ware (CH-Lager, bestellbar bis Mo 14.12.) steht schon zu 100 % (ohne Kostüme) im Kanal. Rechnung: 246 zusätzliche Produkte = 0.6 Klicks im Monat.
5. **Valentinstag ist die einzige Saison mit echter Lücke im Kanal** (Herz-/Partner-Schmuck: 54 von 166 im Kanal, 83 wegen Ausschlussfeld, Kategorie «Jewelry» am Deckel 11 696/11 700 im heutigen Plan, «Clothing» 11 697) — aber die Nachfrage beginnt im Januar; Wirkung bis 14.02. rechnerisch ≤ 0.1–0.3 Kunden. Das gehört als Beifang in die Saison-Sammlung, nicht als eigene Arbeit.
6. **Ehrliche Summe:** Alle Google-Massnahmen dieses Berichts zusammen ändern in 1–3 Wochen höchstens **±0.1 Kunden/Woche**. Ihr Wert ist Schutz und Messung; der Kunden-Hebel liegt in anderen Winkeln (Shop-Kampagne, Rizinus-Muster). Ohne Eingriff laufen rechnerisch 0.2–0.4 Kunden/Woche aus dem Gratis-Kanal weiter.

## 2. Messungen (Quelle, Datum)

| Was | Wert | Quelle |
|---|---|---|
| Aktive Produkte / im Kanal «Google & YouTube» | **58 933 / 24 245** (41 %); Varianten auf Google jetzt **88 519** (Budget 78 000, Merchant-Quote 150 000) | `productsCount(... publication_ids:302872297857, limit:null)` (EXACT) und Planer-Lauf `PHASE=plan`, 07.12. ca. 08:55 UTC |
| Merchant Center (Konto 5797470070), Quellen | zwei Primär-Feeds «Shopify App API»: de (CH, LI) und fr (CH); eine Ergänzungsquelle «AUTOFEED Pflichtattribute»; keine Konto-Probleme (`account_issues` leer) | Opus `merchant_center_data_sources`, `merchant_center_account_issues` |
| Status der Angebote | `NOT_ELIGIBLE_OR_DISAPPROVED` **130** Angebote (40 Produkte; 162 Meldungen mit Schweregrad DISAPPROVED, 17 PENDING) · `PENDING` 2 · `ELIGIBLE_LIMITED` **33 121** (nur Shopping-Anzeigen: «Over capacity for Shopping ads (CSS)», Gratis-Einträge nicht betroffen) · `ELIGIBLE` und die Gesamtzahl: **nicht lesbar** (3 Zeitüberschreitungen bei 60 s) | Opus `merchant_center_products` mit `status` je Filter |
| Ablehnungsgründe nach Produkten (130 Angebote, de+fr gezählt) | Bild mit Werbeaufdruck (`image_unwanted_overlays`) **14 Produkte / 60 Angebote** · «Over capacity CSS» zusätzlich zu anderen Gründen 17 / 45 (nur Anzeigen) · Landeseite nicht erreichbar (`landing_page_error`) 10 / 14 · Bild wartet auf Abruf (`image_link_pending_crawl`) 6 / 17 · Bild zu klein 1 / 10 · Pflichtattribut fehlt/Preis weicht ab: 1 / 10 (Geschenkkarte, **veraltete** Varianten, Produkt steht nicht im Kanal, Tag `nicht-google-bewerben`) · Bild-Abruffehler 2 / 5 · Tabak 2 / 5 · je 1: Lokalrecht, persönliche Notlage, lebende Tiere, Waffenteile | wie oben, Datei ausgewertet mit `python3 -I` |
| Leistung Gratis-Einträge (ORGANIC), Woche 30.11.–06.12. | **34 Klicks, 1 393 Impressionen, 1 Umsatz-Zählung** | Opus `merchant_center_performance days=7` |
| dasselbe, 14 / 30 / 90 Tage | 52 / 1 551 · 59 / 1 601 · 72 / 1 754 (Klicks/Impressionen); Woche 23.–29.11.: **18 Klicks, 158 Impressionen** (14 T minus 7 T); davor 11 Wochen (08.09.–22.11.) zusammen 20 Klicks, 203 Impressionen | `days=14/30/90` |
| Anzeigen (ADS) | 30 T: 0 Klicks, 21 Impressionen; 90 T: 24 Klicks, 21 Impressionen (alte Kampagne «Sales-Shopping-1») | `merchant_center_performance` |
| Wer die Klicks trägt (30 T) | Rizinus-Wickel (ein Angebot) **21 von 59 Klicks (36 %)**, 378 Impressionen, Klickrate 5.6 % (30 T) und 8.6 % (letzte 7 T) · Uhren/Wearables (GPC «Jewelry > Watches» u. a.) etwa 20 · alle übrigen 18 | wie oben, Titel und Kategorie über `mm-google-shopping.google_product_category` |
| Wer die Impressionen trägt (30 T) | **«Analoguhr mit Edelstahlarmband»: 957 von 1 601 (60 %), 0 Klicks** · GPS-Tracker «mit Gesundheitsfunktionen» 113 · Kinder-Smartwatch 73 (nicht mehr im Kanal) · Fitness-Tracker 62 + 36 · T-Shirt «Eidgenoss» 45 | wie oben |
| Datenqualität der Leistungszahlen | 44 von 48 Zeilen haben Klicks, aber 0 Impressionen: **Impressionen je Angebot sind nicht belastbar**, Klickraten je Produkt nur grob | eigene Auszählung |
| Shopify-Sicht Gratis-Einträge (`utm_campaign='sag_organic'`, echte Besucher) | Sitzungen je Woche seit 07.09.: 4, 1, –, 2, 1, 2, 1, –, 1, 3, 5, **13, 20**; 13 Wochen zusammen 53 Sitzungen, 2 Warenkörbe, 1 Kauf (1.9 %, n = 1); Wochen 30.11.: 20 Sitzungen, 2 Warenkörbe, 1 Kasse, 1 Kauf | ShopifyQL `GROUP BY week`, 07.12. |
| Gratis-Sitzungen nach Seite und Gerät (30 T, 41 Sitzungen) | 34 Landeseiten (alle Sprachen) mit 1–3 Sitzungen, davon 9 Sitzungen auf `/fr/`-Seiten (22 %); Handy 23 / PC 17 / Tablet 1; Rizinus selbst nur 1 Sitzung mit diesem UTM (seine Google-Besuche kommen als Suche ohne UTM) | ShopifyQL `GROUP BY landing_page_path`, `session_device_type` |
| Google-Sitzungen insgesamt (`referrer_name='google'`) je Woche | 25, 25, 16, 13, 48, 23, 25, 29, 35, 48, 42, 55, **95** (Woche 30.11.) | ShopifyQL, 07.12. |
| GSC «Händler-Einträge» (28 T, 07.11.–04.12.) | 57 Impressionen, 18 Klicks; die Zeilen sind überwiegend Einzel-Einträge (1 Impression, 1 Klick) auf Produktseiten **mit** dem Merchant-UTM, etwa die Hälfte Uhren/Smartwatches; Abfragen wie «usb ssd», «usb klimaanlage», «tracker ohne abo», «uhr mit saphirglas», «uhr mit totenkopf», «zeesea cosmetics»; Position meist 1–13 | OpenSEO `get_search_console_performance` mit Filter `searchAppearance = MERCHANT_LISTINGS` (Seiten und Abfragen) |
| Schaufenster heute (Planer-Lauf, nur lesen, Code von `origin/main`) | Stufe 0: 1 628 Produkte / 14 210 Var. (davon Nachfrage/Anlass 187 / 1 769, Obergrenze 8 000) · Stufe 1: 609 / 623 · Stufe 2: 2 032 / 10 553 · Stufe 3: 19 127 / 52 609 · zusammen 77 995. **ABWÄHLEN 849 Produkte / 10 524 Var.** (Ausschlussfeld 411, Budget 291, Kategorie-Deckel 129, ohne Kategorie 18), AUFNEHMEN 0 | `PHASE=plan` im Scratchpad, 07.12. 08:5x UTC |
| Lauf-Geschichte | Zeitplan täglich (zuletzt 06.12. 13:54 UTC, `abwaehlen`, 158 Produkte); Handstarts 06.12. 21:42 (`plan`) und 21:45 UTC (`aufnehmen`: 249 von 249, Fehler 0, 74 s); danach «Varianten auf Google 83 514»; Manifest auf `main` mit 249 Zeilen `auf` vom 06.12. | `gh api …/actions/workflows/gmc-schaufenster.yml/runs`, Job-Logs 47705562795 / 47705840742 / 47657655479 |
| Nachfrage-Tag-Schreiber | `google-behalten` auf **197** aktiven Produkten (Google-Besuch 197, Anlass 0), 30 nicht getaggt (Hausregel/nicht aktiv), 2 «Rückkehr offen» | `GOOGLE-BEHALTEN.md`, `productsCount(tag:google-behalten)` = 197 aktiv, 195 im Kanal |

## 3. Antworten auf (a) bis (d)

### (a) Bestand, Genehmigung, Sichtbarkeit, Blocker
* **Im Kanal:** 24 245 Produkte, 88 519 Varianten. Das Merchant Center führt Angebote je Feed (de für CH/LI, fr für CH; für die Geschenkkarte stehen beide Sprachen, ob jede Variante in beiden Feeds liegt, ist nicht gemessen).
* **Genehmigt:** abgelehnt oder offen sind nur 130 Angebote (0.15 %); `ELIGIBLE_LIMITED` (33 121) betrifft nur bezahlte Shopping-Anzeigen, nicht die Gratis-Einträge. Die genaue Zahl «voll genehmigt» war nicht lesbar (Zeitüberschreitung), sie ist hier aber nicht die Frage: Genehmigung bremst nicht.
* **Sichtbar:** in 90 Tagen hatten 48 Produkte Klicks oder Impressionen (das sind 0.06 % der Varianten); 36 von ihnen tragen ein Nachfrage-Tag, 11 nicht, 1 liegt nicht mehr im Kanal.
* **Blocker nach Menge:** siehe Tabelle; 90 % der Ablehnungen sind Bildprobleme (Werbeaufdruck 60, wartet auf Abruf 17, zu klein 10, Abruffehler 5) oder nur-Anzeigen-Meldungen. Die Nachmessung zum Aufdruck (LED-Maske, Lippenstift, Alpaka-Set) läuft als Aufgabe #86 am 08.12.
* **Fazit (a):** Das Problem ist nicht Genehmigung oder Abdeckung, sondern **Sichtbarkeit**: 1 601 Impressionen in 30 Tagen bei 24 245 Produkten.

### (b) Stufe «Nachfrage/Anlass»
* **Gebaut: ja. Gemergt: ja** (PR #3331, 06.12. 21:25:58 UTC). `automation/lib/gmc_schaufenster.mjs` auf `main` enthält `NACHFRAGE_TAGS = ['nachfrage-liebling','google-behalten']`, `NACHFRAGE_MAX_VARIANTEN = 8000`. **Wirksam seit dem Handstart `aufnehmen` 06.12. 21:45 UTC** (249 Rückkehrer, davon 96 Nachfrage, danach «Defekt 0»).
* **Heutige Wirkung:** Nachfrage-Produkte 187 / 1 769 Varianten (22 % der Obergrenze). Von den 48 Produkten mit Klicks/Impressionen sind 36 geschützt; **heute steht keines der 48 im Abwahlplan** (849 Produkte, geprüft über die Produkt-IDs).
* **Zwei Lücken (Messung):**
  1. **11 sichtbare Produkte ohne Schutz** (5 mit mindestens 1 Klick, 6 nur Impressionen, darunter der Impressionen-Spitzenreiter): `google_behalten.py` zählt nur Shopify-Sitzungen (Merchant-UTM oder Google-Suche, 120 T, ≥ 1 Sitzung). Ein Klick im Merchant Center ohne Sitzung (Absprung, Bot-Filter) oder eine Impression ohne Klick löst kein Tag aus. Sie liegen in Stufe 3 (Rest) und teilen das Schicksal der 849 täglichen Abwahlen (Median 7 Varianten, 65 % mit ≥ 6 Varianten; die Uhren der Gruppe haben 6–10 Varianten).
  2. **Anlass-Fenster: keines.** `dropship/google_anlaesse.json` hat `anlaesse: []`; Weihnachten ist bewusst nicht drin (Kipptag), Valentinstag fehlt, weil es **keine Sammlung `valentinstag…` gibt** (0 Treffer, Saison-Bericht und Such-Bericht). Ohne Sammlung kann die Stufe nichts tun.
* **Weitere Beobachtung:** Der Zeitplan fährt nur `abwaehlen`; `aufnehmen` nur von Hand. Neue Nachfrage-Produkte kommen deshalb erst beim nächsten Handstart zurück (heute «AUFNEHMEN 0»: nichts offen).

### (c) Weihnachten, Geschenke, Valentinstag: lieferbar und NICHT im Kanal
Aktive Produkte der Sammlungen und Zahl im Kanal (`publishedOnPublication`, 07.12.):

| Sammlung | aktiv | im Kanal | fehlen: Grund |
|---|---:|---:|---|
| `geschenke-fuer-sie` | 400 | 400 | – |
| `geschenke-fuer-ihn` | 387 | 386 | 1 |
| `premium-geschenke` | 384 | 383 | 1 |
| `geschenke-unter-50-franken` | 390 | 389 | 1 |
| `hype-jetzt` | 65 | 62 | 3 |
| **`weihnachten-2026`** | 318 | **38 (12 %)** | 280: Ausschlussfeld 246, Rest (Budget/Deckel) 30, Kostüm 3, CH-Lager 1 |
| `weihnachtspyjama-familie` | 30 | 4 (13 %) | 26 (Budget/Deckel); CJ-Ware, Kipptag |
| **`herz-schmuck`** | 126 | **45 (36 %)** | 81: Ausschlussfeld 76, Rest 5 |
| `partner-paare` / `partnerlook-paare` | 13 / 27 | 9 / 0 | 4 / 27 (Ausschlussfeld 7, Rest 20) |
| `valentinstag…` | – | – | existiert nicht |
| CH-Lager gesamt (Tag `profil-ch-lager`) | 1 596 | 609 | 987: **Kostüm 927 (Hausregel: nie in Werbekanäle)**, übrige ≤ 60, davon 41 mit `bild-zu-klein` |

* **Lieferbar bis 24.12.:** nur CH-Lager (Bestellung bis Mo 14.12.) und die Geschenkkarte (steht bewusst nicht im Kanal). Beides ist im Kanal, soweit es darf. Offen bleiben ≤ 60 CH-Lager-Artikel ohne Kostüm (41 brauchen ein grösseres Bild).
* **Rechenweg:** Ertrag je Produkt im Kanal = 59 Klicks / 24 245 Produkte / 30 T = **0.0024 Klicks**; 41 Merchant-Sitzungen / 24 245 = 0.0017 Sitzungen. 246 Weihnachts-Produkte mit Ausschlussfeld zurückzuholen = +0.6 Klicks/Monat = +0.006 Kunden. Die 60 CH-Lager-Artikel: +0.15 Klicks/Monat. Valentinstag-Schmuck: 112 Produkte fehlen = +0.3 Klicks/Monat im Mittel; selbst bei zehnfacher Saisonnachfrage 3 Klicks.

### (d) Feed-Qualität, die Klicks kostet
* **Ablehnungen:** nur 0.15 % der Angebote (§2); Bildprobleme überwiegen, alle Einzelfälle.
* **Titel:** Muster `<Titel> | LuxeStyle CH <Variante>` (App hängt Marke und Variantenwerte an), Beispiel «Analoguhr mit Edelstahlarmband | LuxeStyle CH Rose / Schwarz / Mann». Die erfolgreichen Gratis-Einträge in der Suche haben **unterscheidende Merkmale im Titel** («Saphirglas», «Totenkopf», «ohne Abo»-Tracker, «USB»), nicht die allgemeine Kategorie. Das stützt die Titelarbeit von `GOOGLE-TITEL-REPARATUR.md`, ist aber **nicht als Hebel belegt** (Klicks je Produkt 0–2).
* **Beschreibung:** Stichprobe 12 Angebote (Uhren und andere): 9 tragen als Feed-Beschreibung den SEO-Satz mit **Werbetext** («… Gratis-Versand ab CHF 50, 30 Tage Rückgabe. Jetzt –10 % mit Code WELCOME10.»), 3 echte Produktsätze. Google nennt Werbetext in der Beschreibung unerwünscht; das Merchant Center meldet dazu **nichts** (`issues` leer). Wirkung auf Klicks: nicht messbar bei diesem Volumen → nur Beobachtung.
* **Marke/Kennung:** überall `LuxeStyle`, keine GTIN in den gelieferten Attributen (CJ-Ware hat keine); Kategorie gesetzt (z. B. 201 «Uhren»). Nichts zu tun.
* **Bilder:** die Impressionen-Spitze (Analoguhr, Bild gesichtet: sauberes Produktfoto, 800×800, Zifferblatt trägt die Fremdmarke «REWARD VIP») hat 957 Impressionen und 0 Klicks (Obergrenze der Klickrate mit 95 % Sicherheit 0.3 %), aber Impressionen je Angebot sind unzuverlässig (s. o.).
* **Anzeigen-Hindernis (Beifang für den Winkel «bezahlt»):** von 12 Uhren-Test-Produkten (je eine Variante) ist 1 für Shopping-Anzeigen «Over capacity CSS» gesperrt, 11 sind zugelassen. Die schwache Auslieferung des Uhren-Tests (25 Impressionen) kommt also **nicht** vom Merchant Center, sondern vom Gebot (CHF 0.30).

## 4. Befunde

* **google-b1 — Gratis-Kanal wächst, bleibt klein.** Sitzungen/Woche 3 → 5 → 13 → 20, MC-Klicks 18 → 34; 0.2–0.4 Kunden/Woche (Kaufquote 1.0–1.9 %). Dezember ist Saison-Spitze; ab etwa 21.12. ist Rückgang zu erwarten (Annahme). Beobachtet in der letzten Woche: 1–2 Käufe aus diesem Weg (n klein, #1052 und #1053 liegen am Wochenrand); die Rechnung mit der Langzeitquote 1.0–1.9 % ist die vorsichtigere Grösse. Der Zeitplan des Schaufensters läuft täglich (Cron 04:41 UTC, tatsächlich meist 13–14 UTC, zuletzt 06.12. 13:54).
* **google-b2 — Sichtbarkeit ist hochkonzentriert.** 48 Produkte tragen alles; ein Produkt (Rizinus) 36 % der Klicks, ein anderes (Analoguhr) 60 % der Impressionen.
* **google-b3 — Mehr Abdeckung bringt nichts**: 0.0024 Klicks je Produkt und Monat (§3c).
* **google-b4 — Stufe «Nachfrage/Anlass» steht**, zwei Restlücken (Schutz der 11, leere Anlass-Datei).
* **google-b5 — Schaufenster-Durchlauf:** +5 000 Varianten in 11 Stunden (83 514 → 88 519); täglich werden rund 850 Produkte abgewählt. Das ist gewollt (Budget), erklärt aber, warum ungeschützte Sichtbare ein Dauerrisiko sind.
* **google-b6 — Gratis-Einträge in der Suche sind Treffer für Einzelfälle** (1 Impression / 1 Klick auf Position 1–13), nicht Masse.
* **google-b7 — Geschenkkarte:** im Merchant Center stehen 10 abgelehnte Zeilen alter Varianten; das aktuelle Produkt steht nicht im Kanal und trägt `nicht-google-bewerben`. Kein Handlungsbedarf, nur Hinweis, weil `04_saison` «nicht im Feed» schreibt (richtig für heute).

## 5. Massnahmen

### google-1 — Sichtbare Gewinner absichern (Quelle «Google zeigt es»)
* **Wirkungsweg:** Produkte, die Google schon zeigt oder anklickt, bleiben im Kanal, auch wenn Budget (88 519 > 78 000) und Kategorie-Deckel täglich ~850 Produkte abwählen.
* **Tun (Sitzung, 0.5 h, umkehrbar):** die 11 ungeschützten Produkte der Liste in §7 mit den Tags `google-behalten` UND `gb-manuell` versehen (`tagsAdd`, vorher Hausregel prüfen: kein Kostüm/Klinge/Erotik/Tabak; Sperr-Tags beachten), danach `DRY=1 python3 automation/google_behalten.py` (darf nichts entfernen); später wöchentlich dieselbe Auszählung aus Opus `merchant_center_performance days=30` (≥ 1 Klick oder ≥ 20 Impressionen) und die Handles nachtragen. Eine dritte Quelle im Skript (`dropship/google_sichtbar.txt` → Begründungs-Tag `gb-sichtbar`) ist die saubere Fassung, braucht Code und Test (1 h), gehört in den Betreiber-Zweig, nicht in den Schaufenster-Code.
* **Rechenweg:** Heute **0 von 48** im Abwahlplan, also heute Wirkung 0. Wären die 5 Klick-Produkte betroffen: 5 Klicks/90 T × 1.0–1.9 % = 0.05–0.1 Kunden je Quartal. Schutzwert, kein Gewinn.
* **Messung danach:** `publishedOnPublication` der 11 am 09.12., 14.12., 21.12. (alle true); MC-Klicks der Gruppe nach 14 Tagen.

### google-2 — Valentinstag-Fenster im selben Zug wie die Sammlung (Beifang)
* **Voraussetzung:** die Sammlung `valentinstag-geschenke` aus den Berichten `02_suche` (suche-2) / `04_saison` entsteht ohnehin. Dann **ein Eintrag** in `dropship/google_anlaesse.json`: `{"id":"valentinstag","von":"2027-01-04","bis":"2027-02-12","kollektionen":["valentinstag-geschenke"],"max":300}` (Fenster vor dem Suchanstieg; CJ-Ware nur bis Bestellschluss 11.01., danach nur CH-/EU-Lager in die Sammlung). Danach Handstart `aufnehmen` (Tage vor 04.01. wegen Google-Laufzeit: 02.01.).
* **Warum über Anlass-Tags:** die Herz-/Partner-Ware trägt zu 83 von 112 fehlenden Produkten das Ausschlussfeld und liegt in «Jewelry» am Deckel (11 696/11 700 im heutigen Plan): nur Stufe 0 überstimmt beides.
* **Rechenweg:** 112 fehlende Produkte × 0.0024 Klicks = 0.3 Klicks/Monat; bei 10-facher Saisonnachfrage 3 Klicks × 1.0–1.9 % = **0.03–0.06 Kunden**. Aufwand zusätzlich 0.2 h. Nur sinnvoll als Beifang.

### google-3 — Wächter «GOOGLE-GRATIS» (Zeile in der Ampel)
* **Wirkungsweg:** ein Einbruch des Kanals (Fehllauf des Schaufensters, Tag-Schreiber, neue Sperre) fällt am nächsten Tag auf statt nach Wochen.
* **Tun (Sitzung, 1 h):** im Aufseher eine tägliche Zeile aus ShopifyQL (`utm_campaign='sag_organic'`, Sitzungen/Woche, Warenkörbe, Käufe; 7-Tage gegen 7-Tage) und aus `productsCount` (Produkte im Kanal); Alarm bei Rückgang um mehr als 50 % gegenüber der Vorwoche oder bei weniger als 8 Sitzungen in 7 Tagen. Nur lesend; Selbsttest mit erfundenen Reihen.
* **Rechenweg:** Ein Einbruch von 20 auf 5 Sitzungen/Woche kostet 15 × 1.0–1.9 % = 0.15–0.3 Kunden je Woche; zwei Wochen unbemerkt = 0.3–0.6 Kunden. Direkter Kundengewinn: 0.
* **Messung danach:** Zeile erscheint in der nächsten Keepalive-Ausgabe; Probe: künstlich auf 3 Sitzungen gesetzt = Alarm.

### Beobachtung (keine Massnahme): Werbetext in der Feed-Beschreibung
* 9 von 12 geprüften Angeboten tragen «Jetzt –10 % mit Code WELCOME10» in der Beschreibung. Nicht als Massnahme mit Kundenwirkung empfohlen (siehe §6); vorgemerkt, bis das Volumen eine Messung trägt (Gegenprobe: Opus `merchant_center_product` je Angebot, Feld `description`).

## 6. Verworfen / nicht empfohlen (mit Rechnung)

| Idee | Grund |
|---|---|
| Mehr Weihnachts-Ware auf Google (246 Produkte mit Ausschlussfeld zurückholen) | CJ-Ware kommt nach dem Kipptag zu spät; Ertrag 0.0024 Klicks je Produkt/Monat → +0.6 Klicks/Monat. Entscheid 04.12. («Weihnachten bewusst nicht») bestätigt. |
| CH-Lager-Kostüme (927) auf Google | Hausregel: Kostüme nie in Werbekanäle; Fasnacht nur über die Suche (Winkel 2). |
| CH-Lager-Rest (≤ 60 Artikel, 41 mit kleinem Bild) auf Google | +0.15 Klicks/Monat. |
| Kategorie-Deckel «Jewelry» (Uhren) von 15 % auf 20 % anheben (PR auf `main`) | Uhren bringen etwa 20 von 59 Klicks (1.7 Klicks je 1 000 Varianten gegen 0.76 im Schnitt); +3 900 Varianten bei Durchschnittsertrag = +6.6 Klicks/Monat = +0.07–0.13 Kunden/Monat, in Wirklichkeit weniger (Randprodukte sind schwächer). Nicht lohnend; Code am Schaufenster nur per PR. |
| Weitere Zeiträume/Budget für Anzeigen aus diesem Winkel | gehört zu «bezahlt» (`05_bezahlt`); Merchant-Hindernis nicht belegt (11 von 12 Test-Produkten zugelassen). |
| Geschenkkarte auf Google legen | Das aktuelle Produkt trägt bewusst `nicht-google-bewerben`; Google-Regel für Guthabenkarten ungeprüft; Suchbegriff von Marken besetzt (`02_suche` §6). |
| Beschreibungstexte der 24 000 Produkte umschreiben | Werbetext in der Beschreibung ist nur eine Beobachtung (Merchant meldet nichts), Wirkung bei 34 Klicks/Woche nicht messbar; Risiko: Textänderungen setzen Prüfungen neu («Title under review»). |
| Titel-Massenumbau für Google | keine messbare Wirkung belegt; `GOOGLE-TITEL-REPARATUR.md` besteht. |
| Ablehnungsgründe «abarbeiten» (130 Angebote) | 0.15 % der Angebote; Kundenwirkung ≈ 0. Aufdruck-Fälle laufen als Aufgabe #86. |

## 7. Die 11 ungeschützten sichtbaren Produkte (Stand 07.12., Stufe 3, im Kanal)

`analoguhr-mit-edelstahlarmband-e0f2d3` (957 Impr., 10 Var.) · `gps-tracker-mit-gesundheitsfunktionen-19594f` (113) · `fitness-tracker-stepgo-herzfrequenz-schritte-637200` (36) · `smart-armband-fur-herzfrequenz-schlaf-635900` (21) · `smart-armband-mit-gesundheitsfunktionen-370944` (21) · `shirt-eidgenoss` (45) · `fitness-smart-armband-mit-schrittzahler-und-le-623600` (1 Klick) · `sanda-herren-sportuhr-mit-wecker-und-licht-623600` (1 Klick) · `multifunktionaler-mixer-entsafter-grinder-603500` (1 Klick) · `kabelloses-gamepad-mit-ladehafen-618800` (1 Klick) · `projektions-nachtlicht-usb-sternenhimmellampe-609300` (1 Klick). Dazu `kinder-smartwatch-mit-vibrationsalarm-602800` (73 Impr., nicht mehr im Kanal).
Hinweis zu den Wearables: Titel und Texte dieser Produkte nennen «Herzfrequenz»/«Gesundheitsfunktionen». Die Massnahmen fassen keinen Text an und führen **kein** Mess- oder Heilversprechen (Blutdruck, EKG, Blutzucker) ein; die Text-Wächter bleiben unberührt.

## 8. Nicht messbar / Ausfälle

* **Anzahl «voll genehmigt» / Gesamtzahl Angebote:** `merchant_center_products` ohne Filter und mit `ELIGIBLE` lief je in die 60-Sekunden-Grenze (3 Versuche, dazu 1 gleich zu Beginn). Ersatz: Status-Filter mit kleiner Menge (130, 2, 33 121) und die Schaufenster-Zahlen.
* **Impressionen je Angebot:** in den Leistungsdaten unzuverlässig (44 von 48 Zeilen: Klicks ohne Impressionen). Klickraten je Produkt nicht belastbar.
* **Merchant-Versand/Lieferzeit/Rückgabe:** über die Werkzeuge nicht lesbar (nur 7 Merchant-Lesefunktionen; `account_issues` leer, also keine Meldung). Lesung der Scorecard vom 29.09. («Lieferzeit fehlt») nicht erneuert.
* **Planer-Lauf:** nur `PHASE=plan` mit dem Code von `origin/main` (im Scratchpad), ohne `LIVE`; er liest den Katalog per Bulk-Abfrage und die Bestellungen, schreibt nichts. Er zeigt 849 Abwahlen; das Workflow-Protokoll von 21:43 UTC zeigte 369, weil seither +5 000 Varianten neu auf Google liegen.
* **Preis-/Wettbewerbsvergleich der Angebote** (Preiswettbewerb-Bericht des Merchant Centers) ist von hier nicht lesbar.
* **Opus-Werkzeuge:** keine Überlastung (529) in diesem Lauf; die 60-Sekunden-Grenze betraf nur die grossen Statusabfragen.

## 9. Reproduktion (nur lesende Befehle)

* **MC-Leistung:** Opus `merchant_center_performance` (`days` = 7/14/30/90, `limit` 1–0). **Status:** `merchant_center_products` mit `status` = `NOT_ELIGIBLE_OR_DISAPPROVED` (`limit` 0, Ausgabe in Datei, mit `python3 -I` ausgewertet), `ELIGIBLE_LIMITED`/`PENDING` (`limit` 2). **Einzelangebot:** `merchant_center_product` mit `product_id = de~CHF_99383214465~shopify_ZZ_<Produkt>_<Variante>`.
* **Kanal:** `productsCount(query:"status:active AND publication_ids:302872297857", limit:null)`; Sammlungen: `collectionByHandle … products(first:100){ nodes{ publishedOnPublication(publicationId:"gid://shopify/Publication/302872297857") … }}`.
* **Gratis-Sitzungen:** ShopifyQL `FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout GROUP BY week WHERE human_or_bot_session = 'human' AND utm_campaign = 'sag_organic' SINCE -91d UNTIL today` (auch `GROUP BY landing_page_path`, `session_device_type`); Google insgesamt mit `referrer_name = 'google'`.
* **GSC Händler-Einträge:** OpenSEO `get_search_console_performance` (Projekt LuxeStyle CH) mit `filters=[{dimension:searchAppearance, expression:MERCHANT_LISTINGS}]`, `dimensions=["page"]` bzw. `["query"]`.
* **Schaufenster:** `git archive origin/main automation/gmc_schaufenster.mjs automation/lib dropship/gmc_schaufenster_manifest.jsonl | tar -x -C <Scratchpad>`; dort `PHASE=plan PLAN_AUS=… MANIFEST=… FEHLERDATEI=… FREIGABE=… node gmc_schaufenster.mjs` (nur lesen); Workflow: `gh api repos/…/actions/workflows/gmc-schaufenster.yml/runs`, `…/actions/jobs/<id>/logs`.
