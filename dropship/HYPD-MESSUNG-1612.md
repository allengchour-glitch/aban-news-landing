# HYPD-Messung 16.12.2026 (21:00–21:35 UTC, nur gelesen)

Quellen: HYPD (Merchant 5797470070, GSC `https://luxestyle.ch/`, GA4 properties/561291627, lp_audit_*), Shopify Admin (Bestellungen, Produkt).
Nichts geschrieben, keine Change-Drafts. Frische Berichte wurden nicht neu gemessen: MERCHANT-SPERREN-1612 (126 Sperren, Overlay-Klasse erledigt), KASSE-ABBRUCH-1612 (Kasse→Kauf 36 %), UHREN-PREISVERGLEICH-1612 (Uhren nicht zu teuer).

## 1. Merchant Center (28 T: 18.11.–15.12.)
- Kanäle: ADS 9'293 Impressionen / 97 Klicks (CTR 1,0 %), ORGANIC 6'709 / 77 (CTR 1,1 %, 1 Conversion). Merchant meldet 0 Conversions mit Wert ausser 1 Fall (CHF 23.90).
- Top-Angebote nach Klicks: **Rizinusöl-Wickel (Variante Schwarz/Bauch Klett) 32 Klicks / 564 Impr. über 3 Titelstände (CTR 4,5–7,7 %)**, dann nur Uhren: Quarz quadratisch 15/1'455 (1,0 %), Automatik Goldweiss 14/394, Chronograph Silber 14/933, Sport-Chronograph 11/674, Executive Blau 6/714 (0,8 %), Edle Quarzuhr Goldblau 6/1'190 (0,5 %), Mahagoni-Taschenuhr 5/860 (0,6 %).
- Preis-Wettbewerb (`price_competitiveness`, 4 Seiten, ~870 Zeilen DE+FR): erste 750 Zeilen = 447 Angebote mit Benchmark → **339 (76 %) über 1,25 × Benchmark**, 93 im Band 0,8–1,25, 15 darunter. Die Teuren sind fast nur Fortura-Ware: BRUDER/bworld-Figuren und -Zubehör (≥130 Angebote, 2,0–2,8 ×), Plüsch-Tiere (1,3–1,8 ×), Haribo/Trolli/Center Shock 100er (2,4–2,8 ×), Partybrillen/Hüfttaschen (2,2–2,6 ×); dazu CJ-Einzelfälle: Deerma-Dampfreiniger 124.90 vs 54.31 (2,3 ×), Glättungskamm 99.90 vs 59.62, Aquarell-Set 44.90 vs 25.70, Kabelloses Mikrofon 46.90 vs 25.08. Günstiger als Markt: Business-Rucksack Leder 32.90 vs 72.66, BANGE-Rucksack 56.90 vs 87.64, Taktischer Rucksack 48.90 vs 126.67, Isolierflasche 18.90 vs 27.86, Trekking-Rucksack 40.90 vs 57.30.
- `summarize_issues`/Sperren: siehe MERCHANT-SPERREN-1612 (nicht wiederholt). `competitive_visibility` nicht abgefragt (braucht Kategorie-ID, Uhren-Bericht zeigt: kein Benchmark für No-Name-Uhren).

## 2. Search Console (28 T: 16.11.–13.12., final)
- Seiten: `/products/rizinusol-wickel-wiederverwendbar-bauch-nacken` **51 Klicks / 977 Impr. / Pos. 8,0 / CTR 5,2 %** (Vorperiode 25/345 → Impressionen ×2,8). Startseite 25/98 (Pos. 8,1 → 14,6, −6 Klicks). Ratgeber `rizinusoel-wickel-anwendung-anleitung` **8 / 482 / Pos. 10,0 / CTR 1,7 %** (neu). `collections/lederarmbaender` 8/96 Pos. 54 (Abfrage «lederbänder» 8/16 Pos. 29,8).
- Abfragen: «rizinusöl wickel» **381 Impr. / Pos. 8,8 / CTR 1,0 %**, «rizinusöl wickel bauch» 135 / 6,9 / 3,0 %, «…kaufen» 31 / 4,2 / 6,5 %, «…set» 14 / 4,5, «…über nacht» 9 / 13,7. Marke «luxestyle» 16/22 Pos. 1.
- Kollektionen mit vielen Impressionen und 0–1 Klick, alle Pos. 40–76: aroma-diffuser-duftlampen 242, drohnen-fpv 238, weihnachtspullover 225 (Pos. 44,7), fussball-fanshop 191, herren-winterschuhe 182, damen-jeans 177, freizeit-sportrucksaecke 173 (Pos. 29,4), damen-kopfbedeckung 162, damen-winterschuhe 158, herren-hemden 148, beauty-geraete 144. Keine davon in Pos. 4–20 → kein Titel/Meta-Hebel, sondern Ranking (läuft im Kollektionstext-Versuch, Messung 21.12./28.12.).
- Pos. 4–20 mit nennenswerten Impressionen gibt es praktisch nur für das Rizinus-Cluster (Produkt + Ratgeber).

## 3. GA4 (28 T bis gestern) — Messung ist kaputt
- 1'761 Sitzungen, 16 Warenkörbe, 9 Checkouts, **2 Käufe (CHF 51.80)**; Shopify zählt im gleichen Zeitraum **25 Bestellungen** (seit 16.11.). GA4 erfasst ~8 % der Käufe.
- Landeseite «(not set)» 848 Sitzungen; 88+ Sitzungen mit Landeseite `/web-pixels@…/custom/web-pixel-402751879@1/sandbox/modern…` und `web-pixel-403079559` → **zwei Custom-Pixel senden GA4 aus der Sandbox** (Pfad falsch, teils doppelt). `itemName` = «(not set)» für alle 300 view_item. Kanal «AI Assistant» 565 Sitzungen / 0 Warenkörbe (unplausibel hoch, vermutlich Fehlzuordnung).
- Trichter (aktive Nutzer): view_item 182 → add_to_cart 7 (3,8 %) → begin_checkout 2 → purchase 0; Handy 150 → 5, Desktop 29 → 2. Wegen der Pixel-Lage nur Richtung, keine Zahl zum Steuern. Belastbar bleibt ShopifyQL (KASSE-ABBRUCH-1612: 1'367 → 77 → 45 → 16).
- Shopify-Bestellungen seit 16.11. nach Menge: Rizinusöl-Wickel 3, M22-Drohne 2, Katzenhängematte 2, Nackenkissen 2, Farbblock-Jacke 2, Ätherisches Öl 2. Rizinus-Variante Rosa/Klett Bestand −6 (= verkauft, Dropship).

## 4. Ladezeit (Folgeaufgabe 1)
- `lp_audit_lighthouse` mobil: **3× Zeitüberschreitung nach 60 s** (Startseite 2×, Rizinus 1×) → kein PageSpeed-Wert. Folgeaufgabe 1 bleibt ⏳.
- Ersatz `lp_audit_instant` (mobil, Rechenzentrum, kein Handy-Drosseln = Laborwert): Startseite LCP 2,73 s, TTFB 1,99 s, TTI 4,27 s, DOM fertig 4,88 s, 28 blockierende Skripte, 124 Skripte, 1,47 MB HTML entpackt; Rizinus-Produktseite LCP 2,42 s, TTFB 0,70 s, TTI 2,32 s, DOM fertig 4,52 s, 32 blockierende Skripte, 147 Skripte. Fehlende `alt` auf der Startseite.

## Die 5 grössten Hebel (nach erwartetem Verkaufsnutzen)
1. **Rizinusöl-Wickel = einziger Gewinner, ausbauen.** Beleg: GSC 51 Klicks/977 Impr. (×2,8), Shopping 32 Klicks, Shopify-Bestseller (3 Bestellungen/28 T). «rizinusöl wickel» 381 Impr. Pos. 8,8 CTR 1,0 %; Ratgeber 482 Impr. Pos. 10 CTR 1,7 %. Autonom: **ja**. Umsetzung: SEO-Titel/Meta auf die Hauptabfrage («Rizinusöl-Wickel kaufen Schweiz · Bauch, Nacken, Set ab CHF 16.90»), Ratgeber-Titel/Meta mit Kauf-Hinweis + sichtbarem Produktlink oben, FAQ «über Nacht / wie lange» (Abfragen vorhanden), Set-Variante (22.90) als Standard für Mengenrabatt/Gratisversand-Schwelle hervorheben, Zubehör-Paket (Rizinusöl 10 ml? nur wenn Lebensmittel-/Kosmetikregel es erlaubt — Öl war bisher «topische Kosmetik» = abgelehnt, also NICHT).
2. **GA4-Messung reparieren (zwei Custom-Pixel in der Sandbox).** Beleg: 2 von 25 Käufen erfasst, 848 Sitzungen «(not set)», itemName leer, Landeseiten `/web-pixels@…`. Ohne das optimieren Google-Ads/Microsoft/Meta auf ~0 Conversions. Autonom: **Draft** (Shopify «Kundenereignisse» ist nur in der Admin-Oberfläche; Betreiber-Klick: einen der zwei Pixel 402751879/403079559 löschen, den anderen auf `event.context.document.location` + `items[].item_name` umstellen, oder die native Google-&-YouTube-App-GA4-Verbindung allein laufen lassen). Ich kann den fertigen Pixel-Code liefern.
3. **Uhren-Shopping-Traffic konvertiert nicht — Uhren-Produktseiten statt Preis.** Beleg: 7 der Top-10 Shopping-Angebote sind Uhren, ~75 Klicks/28 T, 0 Warenkörbe; Preis ist nicht die Ursache (UHREN-PREISVERGLEICH-1612: 0,69–0,90 × Markt). CTR der Uhren 0,5–1,6 %. Autonom: **ja** (Inhalte) / **Draft** (Ads). Umsetzung: auf den 8 Uhren-Seiten Datenblatt-Block (Werk, Glas, Wasserdichte, Bandbreite, Batterie) zuerst; Variantenbilder Goldweiss/Goldblau prüfen; bezahlten Uhren-Test (Google 7198263241) nur als Change-Draft auf «pausieren» vorschlagen, falls bis 19.12. weiter 0 Warenkörbe — Betreiber genehmigt.
4. **Fortura-Spielwaren/Süsswaren 2–2,8 × über Google-Benchmark.** Beleg: 339 von 447 Angeboten >1,25 ×, davon ≥130 BRUDER/bworld, Plüsch, Haribo-100er. Diese Angebote bekommen in Shopping kaum Klicks (keins in den Top-40). Autonom: **nein/teilweise** — Preissenkung nur über EK-Boden (`preisfehler_varianten.boden_variante`, Fortura-EK + Versand); Kanal-Abwahl gehört dem GMC-Schaufenster (nicht anfassen). Umsetzung: Trockenlauf «Benchmark × 1,1 vs Boden» je Fortura-Angebot erstellen; wo Boden ≤ Benchmark × 1,1 → Preis senken (vorher Sicherung), sonst dem Schaufenster als «chancenlos» melden. Einzelne CJ-Ausreisser (Deerma 124.90 vs 54.31, Glättungskamm 99.90 vs 59.62, Mikrofon 46.90 vs 25.08) gleich mitprüfen.
5. **Startseite: TTFB 2,0 s und Ranking-Verlust (Pos. 8,1 → 14,6).** Beleg: GSC −6 Klicks, Laborwert TTFB 1,99 s (Produktseite 0,70 s), 1,47 MB HTML, 921 interne Links, 37 H2-Reihen. Autonom: **ja, mit Live-Datei + Sicherung**. Umsetzung: Reihen unterhalb des ersten Bildschirms kürzen (37 Abschnitte → ~15), Bilder ohne `alt` ergänzen, blockierende Skripte prüfen; danach `lp_audit_instant` nachmessen. Echter PageSpeed-Wert bleibt offen (braucht eigenen API-Schlüssel).

Nebenbefund: Kollektionen mit 100–240 Impr. stehen alle auf Pos. 40–76 — kein Snippet-Hebel; Wirkung des laufenden Kollektionstext-Versuchs 21.12./28.12. abwarten.

## Umgesetzt (16.12.2026 ~21:15–21:35 UTC, Bauer)
Sicherung vorher: `dropship/_hypd_fix_vor_1612.jsonl` (Produkt-SEO + FR, Artikel komplett inkl. FR-Übersetzung). Alles zurückgelesen.

**Hebel 1 — Rizinusöl-Wickel (Produkt `gid://shopify/Product/16592643817863`):**
- SEO-Titel: «Rizinusöl-Wickel Set für Bauch & Nacken kaufen | LuxeStyle» → **«Rizinusöl-Wickel kaufen · Bauch, Nacken, Set ab CHF 16.90»** (57 Z.).
- Meta: «…mit Knöpfen, Klett oder Gummiband, auch als Set. Versand in der Schweiz ab CHF 4.90, gratis ab CHF 50.» → **«Wiederverwendbarer Rizinusöl-Wickel aus Stoff: Bauchwickel ab CHF 16.90, Set Bauch + Nacken CHF 22.90. Knöpfe, Klett oder Gummiband, 4 Farben. Versand CH ab CHF 4.90.»**
- FR meta_title/meta_description nachgezogen («… set dès CHF 16.90», «… Livraison en Suisse dès CHF 4.90»).

**Hebel 1 — Ratgeber `rizinusoel-wickel-anwendung-anleitung` (Article 1002487841153):** Der Meta-Titel versprach «über Nacht, Dauer», der Text beantwortete beides nicht.
- 2 neue FAQ (DE, sichtbar + FAQPage-JSON-LD, jetzt 6 Fragen): «Wie lange und wie oft …?» (20–45 Min., keine feste Regel) und «Kann man den Wickel über Nacht tragen?» (Unterlage, gut schliessen, Hauttest, bei Reizung abnehmen). Kein Heilversprechen.
- Produktkarte oben: «Wiederverwendbar und waschbar, mit Knöpfen oder Klett» (waschbar ist durch CJ nicht belegt) → «Wiederverwendbar, mit Knöpfen, Klett oder Gummiband. Bauchwickel ab CHF 16.90, Set Bauch + Nacken CHF 22.90».
- «Im Doppelpack (z. B. Bauch + Nacken) 5 % günstiger» war falsch (das Set ist EIN Artikel) → «Ab 2 Stück 5 % Rabatt, ab 3 Stück 10 % (auch gemischt, im Warenkorb abgezogen)» (= aktive automatische Rabatte, Sammlung mengenrabatt-ab-2-stueck).
- Veralteter Satz «Die Ausführungen in Khaki sind als … mit Knöpfen erhältlich» → «Es gibt sie in Khaki, Weiss, Rosa und Schwarz: als Bauchwickel, Nackenwickel oder Set».
- FR-Artikeltext NICHT angefasst (Shopify führt ihn als veraltet; FR-Seite des Ratgebers ist kein Suchtreffer).
- IndexNow: beide URLs gemeldet (HTTP 200).

**Regel/Wächter:** `automation/seo_preis_wache.py` (--pruefen / --selbsttest) prüft, dass jeder «CHF x» in SEO-Titel/Meta (DE+FR) ein aktueller Variantenpreis ist und «ab/dès» = kleinster Preis; Produktliste `dropship/_seo_preis_produkte.txt`. In `tools/taegliche_pruefungen.py` als SEO-PREIS + SEO-PREIS-TEST. Erster Lauf: 1 Produkt, 0 Befunde.

**Hebel 3 Ads / Change-Drafts:** Kein neuer Draft. Gemessen in HYPD: beide Google-Ads-Kampagnen sind bereits PAUSED (Uhren-Test 1205 seit 13.12., Draft ns798v0…, Betreiber «ja pausieren»; Weihnachtspyjamas pausiert), und die Ausschlussliste «Uhren Ausschluesse 1612» (95 Phrasen, Draft ns78nqpd…) wurde heute 18:23 UTC angewendet. Der vorgeschlagene Pause-Draft ist damit erledigt; ein weiterer Draft auf pausierten Kampagnen hätte keine Wirkung.

**Nicht umgesetzt (bewusst):** Hebel 2 GA4-Pixel = Betreiber-Klick (Shopify → Einstellungen → Kundenereignisse: einen der Pixel 402751879/403079559 löschen). Hebel 4 Fortura-Preise = nur gemeldet (EK-Boden-Trockenlauf offen). Hebel 5 Startseite = Theme parallel in Arbeit (Theme-Knopf-Workflow), nicht angefasst.

**Nachmessung:** 30.12.2026 GSC (28 T) für `/products/rizinusol-wickel-wiederverwendbar-bauch-nacken` und den Ratgeber — Basis: Produkt 51 Klicks/977 Impr./CTR 5,2 %; Abfrage «rizinusöl wickel» CTR 1,0 % Pos. 8,8; Ratgeber CTR 1,7 % Pos. 10.

## Prüfung (unabhängiger Prüfer, 16.12.2026 ~22:00 UTC)
- **HYPD-Stichproben stimmen:** GSC 16.11.–13.12. Produktseite 51 Klicks / 977 Impr. (Pos 8,0), «rizinusöl wickel» 381 Impr. Pos 8,8 CTR 1,0 %, Ratgeber 482 Impr. Pos 10,0 CTR 1,7 %. Google Ads 7198263241: Uhren-Pause (13.12.) und Ausschlussliste (16.12. 18:23) applied mit Betreiber-Zustimmung; kein neuer Draft offen, keine Budget-Erhöhung.
- **Ratgeber ok:** 2 neue FAQ sichtbar + FAQPage-JSON gültig, kein Heilversprechen («ein Ritual, kein Heilmittel»); Rabattsatz deckt sich mit den aktiven Automatik-Rabatten (ab 2 Stück 5 %, ab 3 Stück 10 %, Produkt trägt `mengenrabatt-a`).
- **Behoben:** SEO-Texte des Rizinus-Wickels waren zu lang (Meta DE 166, FR 185 Zeichen) und der Titel las sich als «Set ab CHF 16.90» (Set kostet 22.90). Neu (Sicherung `dropship/_hypd_pruefung_vor_1612.jsonl`, zurückgelesen):
  - DE Titel «Rizinusöl-Wickel kaufen · Bauch & Nacken ab CHF 16.90» (53), Meta 157 Zeichen («Bauch oder Nacken ab CHF 16.90, Set CHF 22.90 …»).
  - FR Titel «Enveloppement huile de ricin · ventre & cou dès CHF 16.90» (57), Meta 156 Zeichen.
- **Regel:** `automation/seo_preis_wache.py` prüft jetzt auch die Länge (Titel ≤ 65, Meta ≤ 160); Selbsttest + Lauf: 0 Befunde.
