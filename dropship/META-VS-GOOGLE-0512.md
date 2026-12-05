# Meta oder Google? — Betreiberfrage «oder meta besser» (05.12.2026)

**Antwort in einem Satz:** Meta ist für diesen Shop **nicht besser, eher schlechter** als der kleine Google-Uhren-Test — bei den heutigen Zahlen (3 Käufe pro Woche, Marge CHF 7–17 je Verkauf, 0 Käufe aus allem bisher bezahlten oder sozialen Verkehr) rechnet sich keine Klick-Werbung ausser der Shop-Autopilot-Kampagne, die nur je Neukunde zahlt. Zahlen tragen **GEMESSEN** (Shopify, 05.12.2026), **QUELLE** (mit Adresse) oder **SETZUNG** (meine Annahme).

## 1. Befund

**Eigener Verkehr (GEMESSEN, Shopify, nur Menschen, 90 Tage; `tools/besucher_quellen.py`-Muster, ShopifyQL):**

| Quelle | Sitzungen | Körbe | Kauf-Sitzungen |
|---|---:|---:|---:|
| chatgpt.com | 1'080 | 77 | 9 |
| Facebook (Referrer «social») | 93 | 0 | 0 |
| TikTok (bezahlt + Video-Anzeige) | 152 | 2 | 0 |
| Pinterest | 58–80 | 0–3 | 0 |
| Instagram (Bio, Social, Referrer) | 9 | 0 | 0 |
| Google-Anzeigen (`google / cpc`) | 57 | 2 | 0 |
| Google-Gratis-Einträge (`product_sync`) | 52 | 2 | 1 |

- **Es gab in 90 Tagen keinen bezahlten Meta-Verkehr** (kein `utm_medium=paid` bei Facebook/Instagram). Das ist keine Aussage über Meta-Anzeigen, sondern über den Stand: Meta wurde nie getestet.
- Alle sozialen Quellen zusammen (Facebook, Instagram, TikTok, Pinterest, rund 330 Sitzungen) brachten **0 Käufe**; die TikTok-Anzeigen kosteten CHF 143.71 für 0 Käufe (`MEHR-KAEUFER-2026-10-13.md` §5, GEMESSEN Oktober).
- **Technik:** Das Meta-Pixel `1676528663551701` läuft über die App «Facebook & Instagram», der Kanal ist verbunden (GEMESSEN: Web-Pixel-Liste der Startseite und Kanalliste, 05.12.). Ein Meta-Werbekonto ist in keinem Konnektor verbunden (Opus Growth nur Search Console, Adspirer nur Google Ads); der Meta-Datenzugang der alten App endete am 05.10.2026.

**Fremde Zahlen (QUELLE, US-geprägte Medianwerte, für die Schweiz nicht nachgemessen):**
- E-Commerce, Meta, 2026: CPM Median USD 15.72 (typisch 10–20), Klickrate 2.48 %, Kaufquote 1.51 %, **CPA USD 39.73, ROAS 1.88×** (Triple Whale-Medianwerte laut sparkugc.com/resources/meta-ads-benchmarks-by-business-type-2026); Kaufquote 1.53 % laut adadvisor.ai/blog/meta-ads-benchmarks-by-industry; im vierten Quartal CPM über USD 25 (adbeacon.com/facebook-ads-benchmarks-2026).
- **Lernphase:** Advantage+ Shopping braucht seit April 2026 **25 Käufe pro Woche** (vorher 50), empfohlenes Minimum rund USD 100 pro Tag (1clickreport.com und adbeacon.com); Meta selbst nennt für Shops-Anzeigen mindestens 17 Käufe über die Website und 5 über Meta (facebook.com/business/help/112167992830700).

## 2. Rechnung (Marge je Verkauf nach Zahlungsgebühr: Uhren-Test-Liste Median CHF 16.62, Pyjamas Median CHF 7.46, GEMESSEN)

| Kanal | Klickpreis | Kaufquote | Kosten je Kauf | Ergebnis je Kauf (Uhr / Pyjama) |
|---|---:|---:|---:|---:|
| Meta kalt, Benchmark | CHF 0.52 (SETZUNG: CPM 12.96 geteilt durch Klickrate 2.48 %, Kurs 0.82435) | 1.51 % | CHF 34.61 | −17.99 / −27.15 |
| Meta kalt, mit unserer Shop-Quote | CHF 0.52 (SETZUNG) | 0.9 % (GEMESSEN) | CHF 58.07 | −41.45 / −50.61 |
| Google Shopping, Uhren-Test | CHF 0.30 (SETZUNG) | 0.9–2.5 % | CHF 33.30–12.00 | −16.70 … +4.60 / — |
| Shop Campaigns (Autopilot) | je Neukunde | — | CHF 5.65 (GEMESSEN, 6 Neukunden) | +10.97 / +1.81 |

## 3. Warum Meta hier schlechter ist

1. **Zu wenig Daten:** 12 Kauf-Sitzungen in 30 Tagen sind rund 3 Käufe pro Woche — gebraucht werden 25. Meta könnte nicht auf Käufe optimieren und bliebe in der Lernphase; es würde auf Klicks oder Warenkörbe optimieren, und genau dort hat der Shop 0 Käufe aus Social.
2. **Marge unter dem Benchmark-CPA:** Der Median-CPA (rund CHF 33) liegt über der Marge unserer Ware (CHF 7.5–16.6). Selbst bei Durchschnittswerten ist jeder Kauf ein Verlust.
3. **Lieferzeit:** Meta ist Impulswerbung; unsere Lieferung dauert 10–20 Werktage (Direktversand aus Asien). Das erzeugt Rückfragen und Erstattungen (Lehre #1017/#1019).
4. **Eigene Historie:** 0 Käufe aus 330 sozialen und bezahlten Sitzungen; die einzige Quelle mit Käufen sind ChatGPT, Gratis-Einträge und direkter Besuch.
5. **Technik:** kein verbundenes Werbekonto, Zugang abgelaufen — vor einem Test wären erst Klicks nötig.

## 4. Wann Meta Sinn hätte (Bedingungen, kein Auftrag)

- Erst ab etwa 25 Käufen pro Woche oder wenn die Marge je Verkauf über CHF 35 liegt (Preis ab etwa CHF 80).
- Davor höchstens **Retargeting** (Besucher mit Warenkorb) mit CHF 3–5 pro Tag, höchstens CHF 70, Abbruch bei CHF 30 ohne Warenkorb. Die Zielgruppe ist klein (rund 53 Warenkorb-Sitzungen in 90 Tagen, GEMESSEN), und die Warenkorb-Mail von Klaviyo deckt dieselben Leute kostenlos ab.
- Organisches Meta läuft weiter über Metricool (Reels, Karussells) und kostet nichts.

## 5. Empfehlung und Entscheid

**Nicht starten.** Reihenfolge für bezahlte Reichweite: (1) Shop-Autopilot (nur je Neukunde, Paket §8), (2) ChatGPT und Gratis-Einträge ausbauen (laufen), (3) der kleine Google-Uhren-Test (`GOOGLE-ADS-PAKET-0512.md` §3, CHF 5/Tag, höchstens CHF 70, nur auf deinen Entscheid). Willst du Meta trotzdem testen: Werbekonto im Business Manager mit Zahlungsmittel anlegen, Pixel und Katalog prüfen lassen, dann nur Retargeting nach den Regeln oben — sag «meta test», dann bereite ich Zielgruppe und Anzeigentexte vor.

## 6. Gegenprobe und offene Lücken

- Die Rechnung nutzt US-Medianwerte (SETZUNG für die Schweiz) und kleine Stichproben (1'328 Sitzungen in 30 Tagen); sie zeigt die Grössenordnung, keine Prognose. Der Schluss hält auch, wenn man die Benchmark-Kaufquote verdoppelt (3 %: Kosten je Kauf CHF 17.42, Ergebnis −0.80 bei Uhren-Marge).
- Nicht geprüft: ob ein Meta-Werbekonto existiert; Meta-Richtlinien für Uhren; Zielgruppengrösse der Retargeting-Liste.
- Nachmessung: wenn die Käufe pro Woche über 10 steigen, die Frage neu rechnen (`tools/besucher_quellen.py`).
