# Verkaufs-Push 07.12.2026 — woher die Käufe kommen und was ihn wirklich anschiebt

Anlass: Betreiber nach LX1056 «push mehr verkäufe». Stand 07.12.2026 ~16:25 UTC, **nur gemessen und gelesen** (im Shop, in Werbekonten und in Klaviyo wurde nichts geändert).
Das Repo ist öffentlich: keine Namen, Adressen, Zugänge; Kunden nur als Bestellnummer. Marken: **GEMESSEN** = heute selbst abgefragt, **RECHNUNG**, **DRITTQUELLE** = nicht selbst belegt.

## 1. Kurzfassung

1. **Der Engpass bleibt der Verkehr** (30 T echte Besucher 1'327 → 75 Warenkörbe → 40 Kassen → 11 Käufe). Wochenreihe echter Besucher seit 31.08.: 275 · 270 · 198 · 66 · 413 · 175 · 151 · 231 · 266 · 317 · 323 · 235 · 335 · 340; Käufe je Woche 0–5. Heute (07.12., bis ~16:15 UTC) 31 Sitzungen, 4 Warenkörbe, 2 Käufe (#1055, #1056).
2. **Die Quellen der 17 Bestellungen seit 10.11.** (GEMESSEN, `customerJourneySummary`; Shop-App-Bestellungen tragen keine Journey-Daten): Shop-App/Autopilot 5 · ChatGPT 4 · direkt ohne Referrer 4 · Google Gratis-Einträge (`utm google/product_sync/sag_organic`) 2 · Google-Suche ohne Anzeige 2. **Keine Bestellung ist TikTok, Instagram, Pinterest, YouTube oder einer bezahlten Google-/Meta-Anzeige zugeordnet** (die 4 «direkt»-Bestellungen tragen keinen Referrer und könnten auch aus In-App-Browsern stammen — nicht belegbar).
3. **Die Gewinner sind Gebrauchs- und Wohlfühlware um CHF 22–40** (Nackenkissen, Massagekissen, Katzenhängematte, Herrenuhren, Jacke, Polygel-Set) — nichts, was ein Video «verkauft».
4. **Alles, was die Sitzung allein tun kann, läuft schon automatisch** (Abschnitt 4). Was noch Kunden bringt, braucht den Betreiber: Autopilot (3 Min.) und Meta-Identität (10 Min.), beide auf der Klickliste «Heute».

## 2. Die 17 Bestellungen nach Quelle (GEMESSEN)

| Quelle | Bestellungen | Landeseite / Produkt |
|---|---:|---|
| Shop-App (Autopilot, Kosten nur bei Verkauf) | 5 (#1040, #1047, #1048, #1049, #1050) | Smartwatch, Augencreme (erstattet), Quarzuhr, Ladegerät, Taschenuhr |
| ChatGPT (`utm_source=chatgpt.com`) | 4 (#1042, #1043, #1044, #1051) | Kollektion punk-gothic-schmuck, Kollektion damen-jacken-kunstfell, Polygel-Set, Rizinus-Wickel |
| direkt (kein Referrer) | 4 (#1046, #1054, #1055, #1056) | Mini-Projektor (erstattet), Startseite, Massagekissen (Erstbesuch 18 Tage vorher), Katzenhängematte ×2 |
| Google Gratis-Eintrag (`sag_organic`) | 2 (#1052, #1053) | Memory-Foam-Nackenkissen ×2 (FR-Seite), Herren-Quarzuhr |
| Google-Suche (SEO) | 2 (#1041, #1045) | Rizinus-Wickel |

Erstattungen: #1046 (Farbe nicht wie im Bild), #1047 (Produktbilder zeigten Marke, geliefert etwas anderes), #1042 teilweise (zwei Öle bei CJ ausgelistet) — 2 von 17 voll, 1 teilweise: **3 von 17 Bestellungen scheitern an Ware oder Listung des Lieferanten (CJ)**, nicht an der Nachfrage.

## 3. Trichter nach Quelle (GEMESSEN, 30 T, echte Besucher)

| `utm_source` | Sitzungen | Warenkörbe | Käufe |
|---|---:|---:|---:|
| chatgpt.com | 661 | 47 | 5 |
| (leer: direkt, Suche, übrige) | 578 | 26 | 6 |
| google | 80 | 4 | 1 |
| Pinterest / TikTok / Instagram / Facebook zusammen | 21 | 0 | 0 |

ChatGPT: 7,1 % Warenkorb, aber nur 5 Käufe aus 47 Warenkörben (11 %; leere Quelle 23 %). Der Bericht `CHATGPT-KANAL.md` führt die Lücke auf Kassen vor der E-Mail-Eingabe zurück. Neu dazu (GEMESSEN, Klaviyo 90 T): die Flow-Mail «Abandoned Checkout · 1 Std» ging an 20 Adressen, **7 davon unzustellbar (35 %)**, 0 Klicks, 0 Käufe (kleine Zahl, aber 35 % ist weit über dem Üblichen von unter 2 %). HYPOTHESE, nicht belegt: ein Teil der «Kassen» hinter ChatGPT-Karten stammt nicht von Kundinnen (Link-Vorschau, Tests, Agenten mit erfundenen Adressen); dann wäre die «Lücke» teilweise Rauschen und kein Hebel von +1,3 Käufen/Woche. Prüfen bei der Klaviyo-Nachmessung 18.12. (#81): Adressen der Unzustellbaren nur zählen, nicht ins Repo schreiben.

## 4. Was schon automatisch läuft (nicht doppelt bauen)

- Gewinner-Vorrang: `nachfrage_liebling.py` (Tag `nachfrage-liebling` ab 2 Warenkörben in 90 T) und `kunden-liebling` (schon gekauft) ziehen Bild, Reel, Pinterest, Story, IndexNow vor.
- **IndexNow ist gesättigt:** 68'990 Adressen im Ledger, Lauf alle 6 h (`indexnow_melden.py`). Neue Meldungen bringen nichts mehr.
- Klaviyo live: Welcome Series (12 Empfänger, 1 Bestellung über CHF 79.02, Betrag gleich #1052), Post-Purchase (11 Empfänger, 0 Unzustellbare), Abandoned Checkout 1 Std, Warenkorb-Erinnerung 4 Std. **Es gibt keine Klaviyo-Formulare** (`get_forms` leer); woher die Anmeldungen kommen, ist nicht geprüft.
- Google Ads (Konto 7198263241): Weihnachtspyjamas 31 Klicks in 7 Tagen, 0 Käufe, CHF 2.50/Tag, Ende 24.12. (Kipptag 09.12.); **Uhren-Test 1205 (Gebot seit heute 0.55): bis ~16:15 UTC 52 Einblendungen und 1 Klick (CHF 0.31), gestern 25 Einblendungen am ganzen Tag**; Klicktor Sa 12.12. (≥ 100 Einblendungen, ≥ 3 Klicks).
- Bestell-Ampel ~16:15 UTC: #1053–#1056 bezahlt, alle mit Sendungsnummer.

## 5. Sackgassen heute (mit Grund)

- **ChatGPT-Checkout / «Agentic Storefronts»** (DRITTQUELLEN, mehrere Webseiten Dez. 2026, Shopify-Hilfeseite selbst nicht gelesen): setzt voraus, dass der Shop an Kundinnen in den USA verkauft; unser Markt ist CH + LI. Kein Hebel ohne US-Markt (Betreiber-Strategie, nicht jetzt).
- **Bezahlte Klicks:** Gewinn je Bestellung ≈ CHF 15,5, Abschluss 0,83 % → ein Klick darf höchstens CHF 0,13 kosten. TikTok 0 von 624 Sitzungen, Google-Anzeige 0 von 57. Nur die Shop-App zahlt erst beim Verkauf.
- **Kollektionstexte im grossen Stil:** 782 von 1'006 veröffentlichten Kollektionen (≥ 15 Produkte) haben unter 80 Wörter Text, 149 haben 80–199, 75 mindestens 200 (GEMESSEN 07.12.). Ob Text die Sichtbarkeit hebt, ist offen: Basis der 85 schon geschriebenen Texte ist 2'171 Impressionen / 1 Klick in 3 Monaten, Messung 19.12. (#84). **Erst nach dieser Messung entscheiden, ob die übrigen 782 geschrieben werden.**
- **Mehr CJ-Import:** in der Stunde 16:00 UTC gingen 562 von 727 CJ-Aufrufen an `cj_versand_ch_sichtbar.py` (CH-Linien-Prüfung, Lieferanten-Plan Rang 4), nur 37 an die Importer. Bewusste Reihenfolge (Kundenschutz vor Katalogwachstum); der Topf füllt sich um 00:00 UTC.

## 6. Rangliste der Hebel (Kunden/Woche aus `kunden-0712/00_synthese.md`, unverändert gültig)

| Rang | Hebel | wer | Wirkung |
|---:|---|---|---|
| 1 | Shop-Autopilot: Region «Schweiz», Screenshot der ganzen Seite (Karte `autopilot_screenshot`) | Betreiber, 3 Min. | +0,2…+0,6 |
| 2 | Meta-Identität bestätigen (Karte `meta_identitaet`), danach Karussell aus verkauften Produkten | Betreiber, 10 Min. | +0,3…+1,0 aus den schon bezahlten CHF 100 |
| 3 | Uhren-Test weiterlaufen lassen, Tor Sa 12.12. | Sitzung | +0,02…+0,5 (Mitte 0,1) |
| 4 | GEO-Messungen 17./18./19.12. abwarten (#70, #81, #84) | Sitzung | entscheidet über weitere Texte |
| 5 | Kassen-Einstellungen (Trinkgeld/Crypto aus, TWINT nach vorn; Karte `shopify_kasse_einstellungen`) | Betreiber, 5 Min. | ≤ +0,1, Vertrauen |

## 7. Rezepte (damit die nächste Sitzung nichts neu herleitet)

- **Herkunft einer Bestellung:** Admin-GraphQL `orders { customerJourneySummary { daysToConversion momentsCount { count } firstVisit { source sourceType landingPage utmParameters { source medium campaign } } lastVisit { … } } }`. Fallen: `momentsCount` braucht `{ count }`; Bestellungen der Shop-App (`sourceName` 3890849) haben keine Journey-Daten.
- **Echte Besucher in ShopifyQL:** `WHERE human_or_bot_session = 'human'` (NICHT `human_or_automated_label`: «Column Not Found»). Gruppierung nach Quelle: `GROUP BY utm_source`; `referrer_source` zählt Bots mit (2'250 «direkt» in einer Woche).
- **Kollektionen im Onlineshop:** `publishedOnPublication(publicationId: "gid://shopify/Publication/301970915713")`; `publishedOnCurrentPublication` scheitert mit dem App-Token («Your app doesn't have a publication»).
- **Klaviyo-Flow-Bericht:** `get_flow_report` mit `filters=contains-any(flow_id,[…])`, `conversion_metric_id=W7XTVD` (Placed Order), Werte über `value_statistics`; kein `id`-Argument.
