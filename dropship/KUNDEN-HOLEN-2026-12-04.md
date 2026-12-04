# Kunden holen — Messung und Entscheidungsvorlage (04.12.2026, Betreiber «weiter machen und kunde holen»)

Alles GEMESSEN am 04.12. 09:00–09:45 UTC (ShopifyQL nur echte Besucher, Admin-API, Shopify-Hilfe). Nichts im Shop geändert.

## 1. Wo wir stehen (echte Besucher, ohne Bots)

| Zeitraum | Sitzungen | Warenkörbe | Kasse erreicht | Käufe |
|---|---:|---:|---:|---:|
| 7 Tage | 334 (Ø 48/Tag) | 18 | 8 | 1 |
| 30 Tage | 1'298 (Handy 79 %, Schweiz 89 %) | 76 | 37 | 11 |

Quellen 7 Tage: direkt 232 (15 Warenkörbe, 1 Kauf) · Suche 98 (3 Warenkörbe, 0 Käufe) · Social 3. Bestellungen 45 Tage: Onlineshop 19 (CHF 725) + Shop-App 6 (CHF 184) = 25.
Engpass bleibt der Verkehr; Kasse→Kauf liegt bei 10–30 % (üblich 45 %).

## 2. Der eine bezahlte Kanal mit Gewinn: Shop-Kampagne (Shop-App)

* **Shopify Hilfe «How Shop Campaigns works»: «You pay only for successful customer acquisitions.»** Das Tagesbudget begrenzt nur die Obergrenze; bezahlt wird pro gewonnenem Kunden.
* GEMESSEN (`FROM shop_campaign_insights … TIMESERIES day`): 25.11. CHF 9.50 · 26.11. 8.00 · 27.11. 8.00 · 30.11. 8.00 — an Tagen ohne Kauf 0.00. Ausgaben seit 20.11. **CHF 33.50 von CHF 162 Monatsbudget** → das Budget ist NICHT der Engpass.
* 4 Kunden in 6 Tagen (Ø Bestellwert CHF 30.65, ROAS 2.41 / 4.49 / 4.36 / 3.61), **seit 01.12. keine** (Black-Week-Welle vorbei oder Rang gefallen).
* Shopify: «A higher acquisition cost creates a more compelling offer, and results in your Shop Campaign being ranked higher.» → **der Hebel ist der CAC-Wert, nicht das Budget.** Der Betreiber setzte am 02.12. CAC CHF 12 und Ziel-ROAS 3×.
* Unser Gewinn je Bestellung: Ø CHF 16.24 (Journal 25.11., vor dem Mindestgewinn). Bei CAC 8 bleiben ≈ CHF 8 je Kunde, Break-even-CAC ≈ CHF 16.

**Vorschlag (Betreiber-Klick, 1 Minute, Shop-App → Marketing → Shop-Kampagnen → Kampagne bearbeiten):**
1. «Durchschnittliche Kundenakquisitionskosten» von CHF 12 auf **CHF 16** (Break-even; höheres Ranking), Zielbestellwert **CHF 35**.
2. Budget unverändert lassen.
3. Stopp-Regel: nach CHF 100 Ausgaben und ROAS unter 2.2 → zurück auf CHF 12. Nachmessen am 09.12. (Erinnerung `trig_01Y7my7jdSo4Rs8gDhx2jvKr`).
Grenze der Aussage: 6 Bestellungen in 45 Tagen, 4 davon in der Black-Week-Welle — eine Richtung, kein Beweis.

## 3. Google-Abdeckung: Nachfrage und Saison werden vom Schaufenster nicht geschützt

GEMESSEN (`productsCount` mit `publication_ids:302872297857`, Kanal «Google & YouTube»):

| Menge | aktiv | davon auf Google |
|---|---:|---:|
| alle | 57'740 | 23'207 (40 %) |
| Tag `weihnachten` | 291 | 13 (4.5 %) |
| Titel «weihnacht*» | 374 | 32 (8.6 %) |
| Kollektion «Weihnachtspyjamas für die ganze Familie» (30 Produkte, meistbesuchte Such-Landeseite: 17 Sitzungen/7 T) | 30 | **1** |
| die 16 meistbesuchten Produkt-Landeseiten (30 T, echte Besucher) | 16 | **6** |

Ursache (aus `automation/lib/gmc_schaufenster.mjs` auf main): Stufen «nie» → Fortura/CH-Lager → «bewährt» (bezahlte Bestellung oder ≥ 4 Sterne bei ≥ 3 Bewertungen) → Marge A/B (`mengenrabatt-a/-b`) → «der Rest ohne Ausschlussfeld», **wenige Varianten zuerst, je Google-Kategorie höchstens 15 %**, Produkte mit `excluded_destination=["Shopping_ads"]` (20'433 am 28.10.) gehen vom Kanal. **Besuche und Anlass kommen in der Rangfolge nicht vor.** Beispiel: Familien-Pyjamas haben viele Grössen-Varianten und fallen hinten raus; die LED-Wasserwellen-Leuchte (verkauft!) liegt mit Ausschlussfeld nicht mehr auf Google, obwohl «bewährt» sie schützen soll (Nachprüfung offen).
Einordnung: Google-Suche brachte 5 Käufe in 337 Sitzungen (1.5 %, der beste Kanal). Weihnachten aus China liefert nach dem 24.12. — der Nutzen für dieses Jahr ist klein, für Valentinstag (Bestellschluss 11.01.) und jede künftige Saison gross.

**Vorschlag:** kleine PR ab main: Stufe «Nachfrage/Anlass» im Schaufenster (Produkte mit Tag `google-behalten` bleiben/kommen immer, ausser «nie»), dazu ein Skript, das den Tag täglich aus ShopifyQL (≥ 3 echte Sitzungen in 30 Tagen) und den Anlass-Kollektionen setzt. Wirkt erst nach Merge UND einem `aufnehmen`-Lauf (Freigabedatei `GMC-SCHAUFENSTER-FREI.txt`). Vor dem Valentinstag-Paket (Erinnerung 28.12.) bauen.

## 4. Die Motoren laufen nur, solange die Sitzung wach ist

GEMESSEN aus den CJ-Aufruf-Zeitstempeln (`/tmp/cj_takt_<Datum>.log`, aktive Minuten, Lücken ≤ 10 min zusammengefasst): 30.11. 6.0 h (25 %) · 01.12. 12.4 h (52 %) · 02.12. 16.0 h (67 %) · 03.12. 21.1 h (88 %) · 04.12. bis 09:15 UTC 2.8 h (30 %). Jedes Wecken (Betreiber-Nachricht, Erinnerung, Routine) startet einen frischen Container (`uptime` 0–1 min), ein leerer wird nach höchstens ~12 min abgeräumt. Bestellungen werden bei jedem Wecken bearbeitet (Wecker: Verbesserungsrunde alle 4 h, Zahlungswache, Erinnerungen) — nie länger als die Wecker-Lücke ohne Bearbeitung. Der Grind (neue Produkte) und die Preis-/Bestandsschleifen laufen entsprechend nur in Schüben.

## 5. Was ich autonom weiter tue (ohne Klick)

* Alle Wächter/Nachmessungen laufen weiter (Erinnerungen 05.12., 09.12., 11.12., 14.12., 17.12.).
* SEO-Autopilot-Schleife und Eimer-Sonde sind behoben (Journal 04.12. 🔁/🪣).
* Nächster Schritt mit Wirkung auf Google: die Stufe «Nachfrage/Anlass» (Abschnitt 3) als Entwurfs-PR, sobald du sie willst.

## 6. Offene Betreiber-Punkte (unverändert)

`GEMINI_API_KEY_TEXT` anlegen (Groq-Tageskontingent seit 03.12. 20:50 UTC leer, ab 14.12. nur 100 Anfragen/Tag) · Kaufleiste «zweiter Tipp legt ein» (Standard: bleibt) · Bild-Reels auf Facebook/Instagram? (Quelle für CJ-Video-Reels erschöpft) · Hetzner-Bot seit 31 Tagen still.
