# Winkel 5 — Bezahlte Kanäle und Messlücke (07.12.2026, gelesen 07:00–07:40 UTC)

Nur gelesen: nichts im Shop, in Werbekonten, Klaviyo, Metricool oder Merchant Center geändert. Zahlen tragen Quelle und Datum. **GEMESSEN** = heute abgefragt, **RECHNUNG** = aus gemessenen Zahlen, **SETZUNG** = Annahme, als solche markiert. Kundendaten, Kontaktdaten und Schlüssel stehen nicht im Bericht (das Repo ist öffentlich).

Gelesene Vorarbeit (nichts davon neu gebaut): `ADS-TESTS-0512.md` (§0–§10e), `KUNDEN-HOLEN-2026-12-04.md`, `KUNDEN-WEGE-2611.md`, `GA4-VERBINDEN-0512.md`, `BETREIBER-ANLEITUNG-0612.md` (Karten Kaufmessung, YouTube-Klick, Meta-Identität, Autopilot, Microsoft), `verkauf-2511/ANALYSE.md` (Conversion-Pixel-Abschnitt), `CLARITY-BEFUNDE-2026-10-05.md` (Pixel-Zählung), Betreiber-Seite (Datenbank: nur `pr3331` abgehakt).

## 0. Kurzfassung

1. **Real läuft nur Google, und das mit Mini-Mengen:** seit 10.10. CHF 29.35 ausgegeben, 58 Klicks, 0 Käufe. Der neue Uhren-Test lieferte in 32 Stunden 25 Impressionen, 0 Klicks, CHF 0.00. **Meta (CHF 100) und Microsoft (CHF 100) liefern nichts aus** (Meta: keine Anzeige wegen Identitätsprüfung; Microsoft: Konto «Pending»). TikTok-Konto: «Vertrag offen», Guthaben 0.
2. **Bei der gemessenen Kaufquote von 0.78 % ist kein Klick-Kanal rentabel**, solange der Klick mehr als CHF 0.09–0.12 kostet (Google 0.30–0.50, Meta 0.21–0.52, Microsoft 0.40). Einzig die **Shop-Kampagne rechnet sich** (gemessen: Kosten je Kunde CHF 6.99, ROAS 4.92, aber seit 01.12. 0 Bestellungen).
3. **Neuer Befund:** Die Rizinusöl-Wickel-Seite kauft mit **3 von 58 Sitzungen (5.2 %)**, das 6.6-fache des Schnitts; die Uhren-Tests zielen auf eine Liste, die nach Marge, nicht nach Nachfrage gebaut wurde. Wird der Meta-Test auf das Gewinnerprodukt gerichtet, sind bei gleichem Budget rechnerisch 3.3-mal so viele Käufe zu erwarten.
4. **Messlücke, Ursache belegt:** Es ist keine Störung, sondern fehlende Verdrahtung. (a) Der Tag der Ads-Aktion «Kauf» (`AW-18193126949/FqGnCJOgvJodEKWslOND`) steht auf keiner Seite des Shops; (b) die Google-&-YouTube-App meldet Käufe an ein **anderes** Konversions-Konto (`AW-18174567886`), das mit dem Opus-Zugang nicht erreichbar ist; (c) die App ist **nicht mit GA4 verbunden** (keine `G-`-Kennung in ihrer Konfiguration), darum fehlen in GA4 alle Handelsereignisse. **Kleinster Schritt:** das vorbereitete eigene Pixel (Betreiber, 10 Minuten). Die Sitzung kann es nicht selbst einbauen (keine API für eigene Pixel).
5. **Ehrlich:** Die Kaufmessung bringt **keinen einzigen zusätzlichen Kunden**; die Gebote sind manuell, und Gebote auf Käufe brauchen rund 30 Käufe im Monat (Shop: 10). Sie ist Auswertung, kein Hebel. Die Hebel sind die Shop-Kampagne (Betreiber-Klick) und die Zielseite des Meta-Tests.

## 1. Was real läuft (GEMESSEN 07.12.)

| Kanal | Stand | Ausgaben / Impressionen / Klicks / Käufe | woran es hängt |
|---|---|---|---|
| **Google Ads** (Konto 7198263241) | 2 Kampagnen aktiv: «Weihnachtspyjamas» (Suche), «Uhren-Test 1205» (Shopping); «Sales-Shopping-1» beendet | seit 10.10.: **CHF 28.35, 1'484 Impr., 58 Klicks, 0 Conv.** (`account_snapshot`, bis 06.12.); `accountBudget.amountServed` = **CHF 29.35** (inkl. 07.12.) | nichts blockiert; Auslieferung ist schwach (s. unten) |
| – Pyjama-Suche | läuft, Tagesausgabe ~CHF 2.48, 5 Klicks/Tag, CPC 0.49–0.50 | 30 T: CHF 16.84, 748 Impr., 34 Klicks (CTR 4.55 %); Shopify: **36 Sitzungen, 2 Warenkörbe, 0 Kasse, 0 Käufe** (`utm_campaign=weihnachtspyjama_ch_58`) | Rang: 19–90 % der Impressionen gehen am Rang verloren; Lieferung vor Weihnachten laut eigener Anzeige «nicht garantiert» |
| – Uhren-Test 1205 | seit 05.12. 22:34 Zürcher Zeit (21:34 UTC), Anzeige **APPROVED**, Kampagne ELIGIBLE | 06.12.: **25 Impr., 0 Klicks, CHF 0.00**; nur 5 von 35 Artikelgruppen bekamen überhaupt eine Impression (21 davon eine einzige Uhr «Quarz quadratisch Blau») | Gebot CHF 0.30 gewinnt kaum Auktionen; kein Betreiber-Schritt offen |
| **Meta** (Konto 1009159934884793) | Konto aktiv, Ausgabenlimit CHF 100, **ausgegeben 0**; Kampagne und Gruppe stehen auf ACTIVE, aber **die Gruppe hat keine Anzeige** | Juni-Test: CHF 14.10, 2'158 Impr., 68 Klicks, **CPC 0.21**, CTR 3.15 %, 0 Käufe; Pixel «luxeshop» feuerte zuletzt 07.12. 00:53 MEZ | **Betreiber:** Identitätsprüfung (Karte `meta_identitaet`, nicht abgehakt). Laufzeit der Gruppe 06.12. 08:00 bis 16.12. 23:59: jeder Tag Warten verkürzt den Test |
| **Microsoft** (Konto G1203U3V) | Konto **PENDING**; 4 Kampagnen (3 «Active») | seit 11.10. **0 Impr., 0 Klicks, CHF 0** | **Betreiber:** Kontostatus/Abrechnung (Karte `microsoft_pending`); die Anzeige selbst ist redaktionell «Active». **Nicht dokumentiert:** am 06.12. kam eine Shopping-Kampagne «Uhren-Test 1205» (`490862603`, CHF 5/Tag) dazu; der Merchant-Store hatte am 26.11. «0 aktive Produkte» |
| **TikTok Ads** (Konto 7691398659300179974) | `STATUS_CONTRACT_PENDING`, Guthaben 0 (seit 30.09., 68 Tage) | keine Ausgaben. Shopify zählt 9 Sitzungen `tiktok / video_ad` in 29 Tagen, 0 Warenkörbe (Herkunft unklar: altes, nicht erreichbares Konto oder Link mit Anzeigen-Parameter) | **Betreiber:** Vertrag/Zahlung; Nutzen gering (s. §7) |
| **Shop-Kampagne** («Autopilot (Shopify Managed)») | läuft, aber **seit 30.11. keine Bestellung** | 90 T: Ausgaben **CHF 41.91**, Umsatz CHF 206.39, **6 Kunden**, ROAS 4.92, Kosten je Kunde **CHF 6.99**, Ø Bestellwert CHF 34.40 | **Betreiber:** Leitplanken (Karten `autopilot_region_cac`, `autopilot_region_schweiz`, nicht abgehakt) |

Abweichungen von den Plänen (neu, bisher nirgends vermerkt):
* **Suchpartner-Netzwerk:** am 06.12. 09:32:53 Zürcher Zeit (08:32 UTC) wurde in **beiden** Google-Kampagnen `targetSearchNetwork` von aus auf an gestellt (Quelle: `google_ads_get_change_history`, Client «GOOGLE_ADS_MOBILE_APP», Betreiber-Login; beide Kampagnen im selben Moment, typisch für eine angewendete Empfehlung). Der Plan (§9) sah «nur Google-Suche» vor. Der Schalter ist vom Betreiber gesetzt: **nicht zurückstellen ohne sein Wort.**
* **Microsoft-Shopping-Kampagne** `490862603`: in `ADS-TESTS-0512.md` nicht erwähnt, ohne Katalog vermutlich ohne Auslieferung, kostet nichts.
* **YouTube-Aktionen:** beide stehen heute auf `includeInConversionsMetric = false` (zwei unabhängige Lesungen: `google_ads_list_conversion_actions` und GAQL `conversion_action`). Am 05.12. 21:45 stand «Subscriptions» noch auf `true`. Die Betreiber-Karte «YouTube-Abos nicht als Kauf zählen» ist damit **überholt** (nichts zu tun; nur «Kauf» ist biddable). Wer es geändert hat, zeigt der Änderungsverlauf nicht (Conversion-Aktionen sind dort nicht erfasst).

## 2. Was ein Kunde kostet (Rechenweg aus gemessenen Zahlen)

**Basis (GEMESSEN, ShopifyQL `FROM sessions … WHERE human_or_bot_session = 'human' SINCE -29d UNTIL today`, 07.12.):** 1'284 echte Sitzungen, 72 mit Warenkorb (5.6 %), 39 bis zur Kasse (3.0 %), **10 Käufe = 0.779 %**. Nach Quelle (`GROUP BY utm_source, utm_medium, utm_campaign`):

| Quelle (30 T) | Sitzungen | Warenkorb | Kasse | Käufe | Kaufquote |
|---|---:|---:|---:|---:|---:|
| chatgpt.com (unbezahlt) | 633 | 46 | 25 | 5 | 0.79 % |
| ohne UTM (direkt) | 545 | 22 | 13 | 4 | 0.73 % |
| google / product_sync (Gratis-Listings) | 41 | 2 | 1 | 1 | 2.4 % (n = 1) |
| **google / cpc (Pyjama)** | 36 | 2 | 0 | 0 | 0 |
| tiktok / video_ad | 9 | 0 | 0 | 0 | 0 |
| Pinterest / organic | 9 | 0 | 0 | 0 | 0 |
| shop_campaigns / paid | 2 | 0 | 0 | 0 | 0 |

**Gewinn je Bestellung:** CHF 12–16 (Vorgabe aus dem Auftrag, Ø Bestellwert 35–38).
**Break-even-Klickpreis** = Kaufquote × Gewinn = 0.00779 × 12 bis 16 = **CHF 0.094 bis 0.125**.
**Kosten je Kunde** = Klickpreis / 0.00779 = 128.4 × Klickpreis:

| Kanal | Klickpreis | Kosten je Kunde | Netto je Kunde (Gewinn 12–16) |
|---|---|---:|---:|
| Shop-Kampagne | zahlt je Kunde | **6.99 (gemessen, n = 6)** | **+5.0 bis +9.0** |
| Meta (Traffic) | 0.21 (Juni gemessen) / 0.52 (Setzung §4) | 27.0 / 66.8 | −15 bis −11 / −55 bis −51 |
| Google Shopping Uhren | 0.30 (gesetzt) | 38.5 | −26.5 bis −22.5 |
| Microsoft Suche | 0.40 (Gebot) | 51.4 | −39 bis −35 |
| Google Suche Pyjama | 0.50 (gemessen) | 64.2 | −52 bis −48 |
| TikTok | – | nicht startbar | – |

Das stimmt mit der Rechnung vom 05.12. überein (Break-even bei 1.8–3 % Kaufquote), jetzt mit der heutigen Quote.

**Das Gewinnerprodukt (neu).** Landeseite `/products/rizinusol-wickel-wiederverwendbar-bauch-nacken` (ShopifyQL `GROUP BY landing_page_path`, 29 T, echte Besucher): **58 Sitzungen, 7 Warenkörbe (12.1 %), 4 Kasse, 3 Käufe = 5.17 %** (Wilson-95 %-Bereich 1.8–14.1 %). Verkauf 59 Tage (`FROM sales GROUP BY product_title`): **5 Bestellungen, CHF 126.75, Ø 25.35**, das meistverkaufte Produkt (5 von 32 Bestellungen = 16 %); alle über den Online-Shop, keine über «Shop». Einkaufspreise (Admin-API `unitCost`): CHF 6.20–9.33 je Variante bei Preisen 16.90–22.90, Marge vor Gebühren 8.81–13.57; **Gewinn je Bestellung ~CHF 8–12 (SETZUNG: MwSt. und Gebühren geschätzt).**
Vergleich: Uhren verkauften 5 Bestellungen in 59 Tagen (davon 3 über «Shop», also die Hälfte aller «Shop»-Bestellungen); die Uhren-Auswahlseite ist neu und unverlinkt, es gibt keinen Kaufquoten-Beleg für sie.

**Setzung für kalte bezahlte Klicks:** halbe gemessene Rate = 2.6 %, weil die 58 Sitzungen überwiegend aus ChatGPT/Suche mit Kaufabsicht kommen.
Break-even-Klickpreis Rizinus = 0.026 × 10 = **CHF 0.26** (Spanne 0.18–0.52 über die Raten 1.8 %–5.2 % bei Gewinn 10).

CHF 100 Meta-Budget, Ergebnis nach Klickpreis (Klicks = 100 / CPC):

| | CPC 0.21 (476 Klicks) | CPC 0.35 (286) | CPC 0.52 (192) |
|---|---:|---:|---:|
| Uhren (0.78 %, Gewinn 14): Käufe / Netto | 3.7 / −48 | 2.2 / −69 | 1.5 / −79 |
| Rizinus (2.6 %, Gewinn 10): Käufe / Netto | 12.4 / **+24** | 7.4 / **−26** | 5.0 / −50 |
| Rizinus schlechtester Fall (0.78 %, Gewinn 10) | 3.7 / −63 | 2.2 / −78 | 1.5 / −85 |
| Rizinus bester Fall (5.2 %, Gewinn 10) | 24.8 / +148 | 14.9 / +49 | 10.0 / 0 |

Lesart: Der Klickpreis entscheidet, die Zielseite verschiebt das Ergebnis um rund CHF 40–50 und verdreifacht die erwarteten Käufe. Auch im besten Fall gibt es keine Gewissheit (n = 3 Käufe).

## 3. Messlücke «Kauf»: Ursache am echten Ereignisweg

### 3.1 Belege (alle GEMESSEN 07.12.)

| Stelle | Befund | Quelle |
|---|---|---|
| Ads-Aktion «Kauf» (`7840141331`, WEBPAGE, primär) | Kennung **`AW-18193126949/FqGnCJOgvJodEKWslOND`**; `last_tag_request` = 1970-01-01 (nie eine Anfrage); 0 Conversions in 30 T; Standardwert 1 USD, Zählung «viele je Klick»; Kundendaten-Bedingungen nicht akzeptiert, erweiterte Conversions aus | `google_ads_conversion_tracking_health`, `google_ads_get_conversion_settings`, GAQL `conversion_action` |
| Startseite des Shops (curl, 1.37 MB, 07:26 UTC) | `AW-18174567886` ×8, `GT-WVRZQPLZ` ×1, `MC-CW38CV2EJ1` ×3; **`AW-18193126949` ×0; keine `G-`-Kennung** | `curl` + `grep -o` auf der gespeicherten Seite |
| Pixel-Liste (`webPixelsConfigList`, 13 Einträge) | App-Pixel «Google & YouTube» (`apiClientId 1780363`, Laufkontext OPEN, **`privacyPurposes` leer**): `google_tag_ids = [AW-18174567886, GT-WVRZQPLZ]`; Ereignis `purchase` → **`AW-18174567886/xMQDCNaM7L8cEM7Lp9pD`** und `MC-CW38CV2EJ1`; sieben Ereignisse (page_view, view_item, add_to_cart, begin_checkout, add_payment_info, search, purchase), alle nur an Ads-/Merchant-Ziele | gleiche Seite, JSON der Liste zerlegt (`python3 -I`) |
| Wem gehört `AW-18174567886`? | Nicht dem Konto 719-826-3241 (dessen Kennung ist 18193126949). Mit dem Opus-Zugang nicht erreichbar: `list_google_ads_accounts all_accessible=true` zeigt nur 7198263241 | Opus `list_google_ads_accounts` |
| GA4 `properties/561291627`, Datenstrom `G-YJXJVC5KRX` (luxestyle.ch) | 28 T (09.11.–06.12.): **1'339 Sitzungen**; Ereignisse nur user_engagement 2'064, page_view 2'063 (in nur 442 Sitzungen), session_start 1'326, first_visit 1'271, scroll 743, form_start 733, form_submit 195, view_search_results 184, click 3; **kein view_item, add_to_cart, begin_checkout, purchase**; Schlüsselereignisse `purchase`, `close_convert_lead`, `qualify_lead` alle 0; **keine GA4–Ads-Verknüpfung** | Opus `ga4_report dimension=event`, `ga4_list_conversions`, `ga4_list_ads_links` |
| Eigene Pixel | Eintrag `shopify-custom-pixel` (Typ CUSTOM, LAX) steht in der Liste, hat aber keine Konfiguration; die Liste zählte schon am 05.10. 13 Einträge. **Ob dahinter eigener Code liegt, ist weder per API noch im Seitentext lesbar.** | Seitentext; `CLARITY-BEFUNDE-2026-10-05.md` |
| API für eigene Pixel | Mutationen mit «pixel»: `webPixelCreate/-Update/-Delete` (nur das Pixel der eigenen App), `serverPixel*`. **Keine** für «Kundenereignisse → Eigene Pixel» | `graphql_schema operation=mutation search=pixel` |
| Einwilligung | Kein Hindernis nach Messung: App-Pixel ohne Zweckschranke, GA4 zählt vergleichbar viel wie Shopify (1'339 in 28 T gegen 1'284 echte in 30 T), Meta-Pixel feuert am 07.12. 00:53 MEZ. Der Shop hat einen eigenen Banner (`#lx-cookie-banner`). **Nicht gemessen:** ob der Banner Zusagen an Shopify weitergibt (für die Schweiz ohne Bedeutung, für Liechtenstein/EWR relevant) | Seitentext, `list_meta_pixels` |
| Checkout-Erweiterungen | nicht untersucht; für den kleinsten Schritt nicht nötig, weil der Kauf über das Web-Pixel-Ereignis `checkout_completed` läuft | – |

### 3.2 Ursache in drei Sätzen

1. **Google Ads sieht keine Käufe,** weil der Tag der Aktion «Kauf» nirgends eingebaut ist (die Aktion ist vom Typ WEBPAGE und braucht einen eigenen Tag; der Checkout nimmt keine Theme-Skripte) und die App ihre Käufe an ein anderes Konversions-Konto schickt.
2. **GA4 sieht keine Käufe,** weil die App nicht mit GA4 verbunden ist: ohne `G-`-Kennung in `google_tag_ids` sendet sie keine Handelsereignisse an GA4. Die Sitzungen und Auto-Ereignisse kommen allein vom Google-Tag `GT-WVRZQPLZ` im Seitenkontext (deshalb page_view, scroll, form_*, aber nichts aus dem Warenkorb).
3. **Einwilligung und Banner sind nicht die Ursache;** das ist eine Verdrahtungslücke, keine Störung.

### 3.3 Kleinster nötiger Schritt

**Betreiber, ~10 Minuten, rückgängig mit einem Klick («Trennen»): das in `BETREIBER-ANLEITUNG-0612.md` (Karte «Kaufmessung einbauen») vorbereitete eigene Pixel «LuxeStyle Kaufmessung».** Es sendet nur `checkout_completed` an GA4 (`purchase`, `G-YJXJVC5KRX`) und an Google Ads (`AW-18193126949/FqGnCJOgvJodEKWslOND`) und trägt die Bestell-ID als Doppelzählschutz. Die Sitzung kann es **nicht** selbst einbauen (keine API, s. Tabelle) und prüft danach nur lesend.

Zur Karte, nach heutiger Messung:
* **Schritt 2 der Karte (vorher prüfen, ob GA4 im Kanal verbunden ist) kann entfallen:** gemessen nicht verbunden (keine `G-`-Kennung in der App-Konfiguration).
* **Schritt 3 bleibt Pflicht** («Eigene Pixel» ansehen), weil der Eintrag `shopify-custom-pixel` schon da ist und eigener Code nicht lesbar ist.
* **Karte «YouTube-Abos nicht als Kauf zählen» ist überholt** (s. §1).
* **Doppelzählung ausgeschlossen:** die App sendet ihre Käufe an `AW-18174567886` (anderes Konto) und keine an GA4; das eigene Pixel ist der einzige Absender an `AW-18193126949` und an GA4-`purchase`.

Verworfene Alternative: GA4 im Kanal «Google & YouTube» verbinden. Das liefert GA4 die Handelsereignisse, aber **nicht** die Ads-Aktion «Kauf», und dieselbe Messkennung wäre dann zugleich Ziel des Google-Tags `GT-WVRZQPLZ` (mögliche doppelte Seitenaufrufe, nicht gemessen). Das Ads-Konto in der App zu verbinden würde den Kauf-Hit der App auf das Konto umlenken, mit nicht gemessenen Folgen für die Merchant-Center-Verknüpfung; die Betreiber-Anleitung hat das schon so bewertet.

### 3.4 Was die Messung bringt (ehrlich)

* **Kunden: +0.** Beide Google-Kampagnen laufen mit manuellen Geboten; Gebote auf Käufe brauchen rund 30 Käufe im Monat, der Shop hat ~10.
* **Nutzen:** Ads und GA4 zeigen Käufe; Shopify bleibt die Wahrheit (UTM und `gclid` in der Landeadresse der Bestellung). Bei den heutigen Mengen (Uhren-Test: erwartet ~3 Klicks in 14 Tagen) liefert die Plattform-Messung nichts, was Shopify nicht schon liefert.
* **Reihenfolge deshalb:** Shop-Kampagne und Meta vor der Kaufmessung.

### 3.5 Zusätzliche Messfallen der laufenden Tests

* **Doppelte UTM-Schlüssel (Uhren-Test):** Die Tracking-Vorlage hängt `utm_source/medium/campaign` an Händler-Adressen, die schon `utm_medium=product_sync&utm_campaign=sag_organic` tragen. Welcher Wert in Shopify gewinnt, ist erst am ersten Klick prüfbar (`FROM sessions SHOW sessions GROUP BY utm_source, utm_medium, utm_campaign`, gesucht `uhren-test` gegen `sag_organic`). Bei Verwechslung zählt nur `gclid` in der Landeadresse der Bestellung.
* **GA4 zählt Nicht-Menschen mit:** `facebook / paid`, Kampagne `meta-test-1205`: 7 GA4-Sitzungen, obwohl es keine Meta-Anzeige gibt; Shopify (echte Besucher) zählt 0. Die Kampagnennamen stimmen, aber GA4 ist für die Tests nicht die Wahrheit.
* **Suchpartner an** seit 06.12. (s. §1): beeinflusst die Uhren-Impressionen, nicht die Rechnung.

## 4. Shop-Kampagne

**Stand (GEMESSEN, `FROM shop_campaign_insights SHOW shop_campaign_ad_spend, shop_campaign_sales, shop_campaign_orders, shop_campaign_customers, shop_campaign_return_on_ad_spend, shop_campaign_average_customer_acquisition_cost, shop_campaign_average_order_value GROUP BY shop_campaign_name SINCE -90d UNTIL today`; Spaltennamen aus Shopify-Hilfe, Schema `shop_campaign_insights`):**

| 90 Tage | Wert |
|---|---:|
| Ausgaben | CHF 41.91 |
| Umsatz | CHF 206.39 |
| Bestellungen / Kunden | 6 / 6 |
| ROAS | 4.92 |
| Kosten je Kunde (CAC) | CHF 6.99 |
| Ø Bestellwert | CHF 34.40 |

Tage mit Bestellung: 11.11. (Ausgabe 4.21), 25.11. (9.50), 26.11. (8.00), 27.11. (8.00), 30.11. (8.00), dazu eine frühere (07.11. laut Journal); **seit 01.12. keine, 7 Tage Stille** (`TIMESERIES day`). Das Monatsbudget (CHF 162) ist nicht der Engpass: 41.91 in 90 Tagen.

**Netto:** 6 Kunden × Gewinn 12–16 = CHF 72–96, minus 41.91 = **CHF +30 bis +54** in 90 Tagen. Der einzige bezahlte Kanal mit gemessen positiver Rechnung.

**CAC 12 → 16?** Aus der API nicht lesbar (Autopilot). Indizien: Betreiber-Seite: Karte `autopilot_region_cac` nicht abgehakt, Sammlung `antwort` leer; Bestellungen seit 01.12. null, also kein Preis auf dem neuen Niveau sichtbar. **Behandeln als: nicht gestellt**, bis ein Screenshot der Leitplanken kommt.

**Neu in der Rechnung (Deckel aus zwei Werten):** Der wirksame Höchstbetrag je Bestellung ist `min(CAC, Ø Bestellwert / Ziel-ROAS)`. Bei Ø 34.40: Ziel-ROAS 3 → **CHF 11.47**, Ziel-ROAS 2.2 → **CHF 15.64**. Mit «CAC 16, ROAS 3» bliebe der Deckel bei 11.47, **die Änderung der Karte wirkt nur, wenn beide Werte zusammen geändert werden** (das steht in der Karte schon so: CAC 16 und ROAS 2.2). Die Beobachtung 25.–30.11. (Ausgaben 8.00–9.50 je Kunde) liegt unter beiden Deckeln, die Stille seit 01.12. erklärt der Deckel also nicht; plausibel bleibt das Ende der Black-Week-Welle. Wirkung der Erhöhung: Shopify schreibt, ein höheres CAC erzeuge «a more compelling offer» und ein höheres Ranking (Shopify-Hilfe «How Shop Campaigns works», Auszug im Journal 04.12.). **Nicht zusicherbar** (n = 6).

## 5. Freigegebene Budgets, die ungenutzt liegen, und der beste Einsatz

| Budget | Betrag | genutzt | Hindernis |
|---|---:|---:|---|
| Google, vorausbezahlt (10.10., Betreiber) | CHF 70 | 29.35 | keines; Rest rechnerisch **~CHF 40.65** (RECHNUNG; das Guthaben selbst ist per API nicht lesbar) |
| Meta, Test (05.12., Ausgabenlimit CHF 100) | CHF 100 | 0 | Identitätsprüfung (Betreiber) |
| Microsoft (05.12.) | CHF 100 | 0 | Konto «Pending» (Betreiber) |
| Shop-Kampagne, Monatsdeckel | CHF 162 | 41.91 in 90 T | Leitplanken (Betreiber) |
| TikTok | 0 | 0 | Vertrag/Zahlung; kein Geld hinterlegt |

**Rangfolge nach Kosten je Kunde** (aus §2): (1) Shop-Kampagne 7 (gemessen) · (2) Meta auf das Gewinnerprodukt ~8–20 (SETZUNG: kalte Rate 2.6 %) · (3) Meta auf die Uhren-Liste 27–67 · (4) Google Shopping Uhren 38 (Auslieferung faktisch null) · (5) Microsoft 51 (Konto tot, Bing-Vorgeschichte: 34 Sitzungen in 90 Tagen, 0 Warenkörbe) · (6) Google Pyjama 64.

**Bester Einsatz:** erst die Shop-Kampagne freigeben (kostet nur bei Erfolg), dann den Meta-Test **auf das Gewinnerprodukt** richten. Die übrigen Budgets **nicht aufstocken** und nicht umschichten: die Microsoft-Einzahlung und der Google-Rest bleiben, wo sie sind; die Stopp-Regeln aus `ADS-TESTS-0512.md` bleiben.

## 6. Massnahmen

### bezahlt-1 — Shop-Kampagne freigeben (Betreiber, 3 Minuten)
* **Wirkungsweg:** höheres CAC-Gebot und passender Ziel-ROAS → höheres Ranking in der Shop-App → mehr Kunden, bezahlt nur je gewonnenem Kunden.
* **Betreiber-Schritt (Menüpfad, Einfügetext):** `https://admin.shopify.com/store/au3j0y-hq` → Growth → Autopilot → «Guardrails» → «Edit»: **CAC 16.00**, **Ziel-ROAS 2.2**, Regionen «Schweiz» (falls wählbar mit Liechtenstein), Zielbestellwert 35, «Save». Screenshot an die Sitzung. Wortlaut zum Antworten: `Autopilot gesetzt am <TT.MM.>: CAC = 16.00, Ziel-ROAS = 2.2`.
* **Rechenweg:** Ist-Zustand: 0 Kunden in den letzten 7 Tagen. 6 Kunden in 31 Tagen (07.11.–07.12.) = 1.35 Kunden/Woche; 4 Kunden in den 11 Tagen 20.–30.11. = 2.5/Woche. Kehrt die Rate zum 31-Tage-Schnitt zurück: **+1.35 Kunden/Woche**; zur Rate vom 20.–30.11.: **+2.5/Woche** (Obergrenze); Untergrenze 0, falls die Stille nichts mit dem Gebot zu tun hat (Ende der Black-Week-Welle). Kosten ≤ CHF 16 je Kunde (Break-even), gemessen 6.99: **netto +0 bis +9 je Kunde.**
* **Stopp-Regel:** nach CHF 100 Ausgaben und ROAS unter 2.2 zurück auf CAC 12 (unverändert aus `KUNDEN-HOLEN-2026-12-04.md`).

### bezahlt-2 — Meta-Test auf das Gewinnerprodukt richten und starten (beide)
* **Wirkungsweg:** Der bereits freigegebene Test (CHF 100) schickt seine Klicks auf eine Seite, die mit 5.2 % kauft, statt auf eine unverlinkte Uhren-Liste ohne Quotenbeleg.
* **Betreiber-Schritt:** Meta-Identitätsprüfung (Karte «Meta: Identitätsprüfung», 5 Minuten): `https://business.facebook.com/latest/settings/authorizations_verifications?verification_type=GENERIC_UNIVERSAL_REGULATORY&verification_tab=business_portfolio` → Werbekonto «Luxestyle.ch» wählen → «Verifizierung starten» (falls nur «Wird überprüft»: nichts tun) → der Sitzung `Meta verifiziert` schreiben. **Zusätzlich ein Wort:** `Meta-Test auf Rizinus ja` (oder `nein`, dann bleiben die Uhren).
* **Sitzung (danach, ein Versuch):** Link-Anzeige (kein Karussell nötig) auf die Produktseite, Bilder als `format=pjpg&width=1080`, UTM `facebook/paid/meta-test-1205`, Anzeige pausiert anlegen → mit `list_meta_ads`/`preview_meta_ad` zurücklesen → einschalten; Gruppenbeginn auf «jetzt», Ende 16.12. bleibt. **Text ohne Körperfunktionen und Beschwerden** (Meta-Gesundheitsregeln und die Wächterliste des Shops: kein Blutdruck, EKG, Blutzucker, keine Heilversprechen), nur Produkt, Material, Wiederverwendbarkeit, Preis, Lieferzeit 10–20 Werktage, 30 Tage Rückgabe.
* **Rechenweg:** §2, zweite Tabelle. Mittlerer Fall CPC 0.35 und kalte Rate 2.6 %: 286 Klicks → **7.4 Käufe, Netto −CHF 26**; Uhren am selben CPC: 2.2 Käufe, −CHF 69. Spanne Rizinus −78 bis +49. **Erwartete zusätzliche Kunden in 10 Tagen: 2 bis 15, Mitte 7**; rentabel nur, wenn der Klick unter ~CHF 0.26 bleibt (Juni-Test: 0.21, nur 68 Klicks).
* **Stopp:** CHF 30 ohne Warenkorb (dann beide Gruppen pausieren), CHF 100 gesamt, Häufigkeit > 3.

### bezahlt-3 — Kaufmessung: kleinster Schritt (Betreiber, 10 Minuten)
* **Betreiber-Schritt:** `https://admin.shopify.com/store/au3j0y-hq/settings/customer_events` → Reiter «Eigene Pixel» ansehen (steht schon ein Google-/GA4-Code darin: melden, kein zweites anlegen) → «Eigenes Pixel hinzufügen» → Name `LuxeStyle Kaufmessung` → Codeblock aus `dropship/BETREIBER-ANLEITUNG-0612.md` (Karte «Kaufmessung einbauen», unverändert einfügen) → «Speichern» → «Verbinden». Test: `https://luxestyle.ch/?lxtest=1` öffnen, 10 Sekunden warten, in GA4-Echtzeit (`https://analytics.google.com/analytics/web/#/p561291627/realtime/overview`) muss `lx_pixel_test` erscheinen. Dann `Kaufmessung verbunden` schreiben.
* **Wirkung:** +0 Kunden (§3.4). **Priorität nach bezahlt-1 und bezahlt-2.**
* **Nachprüfung (Sitzung, lesend):** `ga4_report dimension=event`: `lx_pixel_test` ≥ 1; nach der ersten echten Bestellung `purchase` ≥ 1 und `google_ads_conversion_tracking_health`: `last_tag_request` jünger als 1970, Conversions ≥ 1.

### bezahlt-4 — Verlustbegrenzung und Messschutz der laufenden Google-Tests (Sitzung)
* **Tun:** (1) Pyjama-Kampagne wie geplant am **Mi 09.12.** pausieren (Erinnerung besteht); (2) Uhren-Test **nicht** erhöhen (s. §7); (3) beim ersten Klick des Uhren-Tests die UTM-Verwechslung prüfen (§3.5) und das Ergebnis im Journal vermerken; (4) Stopp-Regeln unverändert: CHF 30 ohne Warenkorb, CHF 70 gesamt, Pause von Hand am Sa 19.12.
* **Rechenweg:** Pyjama kostet 5 Klicks × 0.50 = CHF 2.48/Tag; Pause am 09.12. statt Laufzeit bis 24.12. spart 15 Tage × 2.48 = **CHF 37**; wer schon heute pausiert, spart weitere CHF 5. Kunden-Effekt: 36 Sitzungen ohne Kauf; bei 0.78 % entfallen höchstens 0.1 Kunden in den zwei Tagen. Lieferung: die eigene Anzeige nennt 10–20 Werktage und «vor Weihnachten nicht garantiert».

## 7. Verworfen / nicht empfohlen

| Idee | Grund |
|---|---|
| Uhren-Test: Gebot von 0.30 auf 0.45–0.50 anheben (Regel «unter 20 Impr./24 h») | 25 Impr. in 32 h = 19/24 h, knapp unter der Regel. Selbst bei dreifacher Auslieferung ~8 Klicks in 14 Tagen (CHF 3.6, 6 % Kaufchance): der Test kann bei diesem Volumen nichts messen, und jeder Klick kostet 58 CHF je Kunde. Er kostet unverändert fast nichts und sagt fast nichts. |
| Microsoft-Konto aktivieren lassen (Support) und die Shopping-Kampagne dort | Erwartete Kosten je Kunde 51; Bing brachte in 90 Tagen 34 Sitzungen, 0 Warenkörbe; Merchant-Store ohne bestätigte Produkte. Nur 3 Minuten Betreiber-Prüfung (Karte `microsoft_pending`), wenn es ohnehin passt; kein Aufwand der Sitzung wert. |
| TikTok-Ads-Vertrag abschliessen und aufladen | Konto seit 68 Tagen «Vertrag offen»; keine Käufe in 9 TikTok-Sitzungen; Betreiber-Entscheid vom 22.09. (alle Kampagnen aus) steht. |
| Gebote auf Käufe (Ziel-CPA/-ROAS, «Conversions maximieren») nach der Kaufmessung | ~10 Käufe im Monat reichen nicht (Richtwert ~30); manuelle Gebote bleiben. |
| Budgets über die freigegebenen CHF 270 hinaus | Bei 0.78 % kein Klick-Kanal im Verlustbereich zu rechtfertigen; Lernkosten sind bereits gedeckelt. |
| Suchpartner wieder ausschalten | Vom Betreiber selbst gesetzt (06.12. 09:32, Google-Ads-App); ohne sein Wort nicht zurückstellen. |
| Pyjama-Schlüsselwörter nachbessern (Ausschlüsse) | Die Kampagne endet faktisch am 09.12.; höchstens CHF 3 Ersparnis (Suchbegriffe: Fremdmarke «c&a», französische Begriffe wurden angezeigt). |
| GA4 über die App verbinden statt eigenem Pixel | löst die Ads-Aktion nicht, mögliche doppelte Seitenaufrufe (GT-Tag und Messkennung), nicht gemessen. |
| Rizinus-Produkt für Google-Shopping-Anzeigen freischalten | Das Produkt trägt `excluded_destination = ["Shopping_ads"]` (Metafeld, GEMESSEN); Schaufenster-Regeln könnten die Aufhebung zurücknehmen; bei CPC ≥ 0.30 und kalter Rate 2.6 % bestenfalls break-even (Kosten je Kunde ≥ 11.5 bei Gewinn ~10). Erst nach dem Meta-Ergebnis prüfen. |

## 8. Korrekturen und Ergänzungen zur Vorarbeit

* `ADS-TESTS-0512.md` §9, «Klick 1 geht NICHT per API»: heute sind beide YouTube-Aktionen `includeInConversionsMetric=false`. Die Betreiber-Karte ist überholt; die Sitzung sollte sie bei der nächsten Betreiber-Seiten-Pflege schliessen.
* `ADS-TESTS-0512.md` §9, «Messlücke … Ursache offen»: Ursache jetzt belegt (§3).
* `ADS-TESTS-0512.md` §8: Microsoft-Shopping-Kampagne `490862603` und Suchpartner-Schalter vom 06.12. sind dort nicht erfasst.
* `KUNDEN-HOLEN-2026-12-04.md` §2: Zahlen nachgeführt (90 Tage: CHF 41.91, 6 Kunden, CAC 6.99 statt 33.50 / 4 Kunden in 6 Tagen); der Deckel aus CAC **und** ROAS ist neu.
* Die Annahme «Uhren statt Gewinner» der Tests stammt aus der Margenliste (`tools/ads_artikel_ids.py --cj-frisch`) und hat keinen Nachfragebeleg; die Gewinner stehen in `GEMESSEN` §2.

## 9. Befehle und Quellen (zum Wiederholen)

* **Verbindungen/Stände:** Opus `get_connection_status`, `account_snapshot` (platform google_ads / microsoft / meta, `include_inactive=true`, 30 Tage), `list_google_ads_accounts` (`all_accessible`), Meta `list_meta_ad_accounts`, `list_meta_adsets`, `list_meta_ads`, `list_meta_pixels`, Microsoft `list_microsoft_accounts`, `list_microsoft_campaigns`, `list_microsoft_ads` (ad_group_id 1231454764992982), TikTok `advertiser_info_get` (7691398659300179974).
* **Google Ads:** `google_ads_conversion_tracking_health`, `google_ads_list_conversion_actions`, `google_ads_get_conversion_tags`, `google_ads_get_conversion_settings`, `google_ads_get_change_history` (7 Tage; **Vorsicht: sehr lang, nur mit `limit` ≤ 10 abrufen**), `google_ads_search_terms_report`; GAQL: `SELECT … FROM campaign WHERE segments.date DURING LAST_14_DAYS`, `FROM shopping_performance_view … campaign.id = 24606001564`, `FROM account_budget`, `FROM conversion_action`, `FROM ad_group_ad`.
* **GA4:** `ga4_list_data_streams`, `ga4_list_conversions`, `ga4_list_ads_links`, `ga4_report dimension=event|source_medium|campaign days=28`.
* **ShopifyQL (Admin-GraphQL `shopifyqlQuery`):** `FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout GROUP BY utm_source, utm_medium, utm_campaign WHERE human_or_bot_session = 'human' SINCE -29d UNTIL today`; dasselbe `GROUP BY landing_page_path`, `GROUP BY referrer_source`; `FROM sales SHOW orders, total_sales GROUP BY product_title|sales_channel SINCE -59d UNTIL today`; `FROM shop_campaign_insights SHOW shop_campaign_ad_spend, shop_campaign_sales, shop_campaign_orders, shop_campaign_customers, shop_campaign_return_on_ad_spend, shop_campaign_average_customer_acquisition_cost[, shop_campaign_average_order_value] [GROUP BY shop_campaign_name | TIMESERIES day]`.
* **Admin-API:** `products(query:"handle:…")` mit `metafields(namespace:"mm-google-shopping")`, `variants.inventoryItem.unitCost`, `resourcePublicationsV2`; `graphql_schema mutation search=pixel`.
* **Seitentext:** `curl -sL https://luxestyle.ch/` → `grep -o 'AW-[0-9]\{8,\}'`, JSON `webPixelsConfigList` zerlegt (Werkzeug-Skripte nur im Scratchpad, nichts im Repo). Hinweis aus CLAUDE.md: Die Storefront von dieser IP kann eine alte Kopie liefern; die Pixel-Konfiguration ist stabil und stimmt mit der Messung vom 05.12. überein.
* **Betreiber-Seite:** `ArtifactData list` Sammlung `klick` (nur `pr3331`), `antwort` (leer).
* **Nicht gemessen:** ob Autopilot-Leitplanken verändert wurden; Google-Guthaben; Meta-Katalogstatus; ob hinter `shopify-custom-pixel` Code liegt; Microsoft-Merchant-Produktzahl; wer `AW-18174567886` besitzt.
