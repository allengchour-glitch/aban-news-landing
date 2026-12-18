# ChatGPT-Kanal — Trichter und Lücke (Messgerät `automation/chatgpt_kanal_messen.py`)

Stand 2026-12-18 06:12 UTC. ShopifyQL `sessions`, nur Menschen (`human_or_bot_session = 'human'`), Länder: CH+LI, Quelle `utm_source = 'chatgpt.com'` gegen alle übrigen (NULL zählt zu «übrige»).

Lesart: ChatGPT bringt rund die Hälfte der echten Besucher und legt doppelt so oft in den Warenkorb wie alle anderen. Dass nur etwa jede fünfte mobile Kasse mit einem
Kauf endet (übrige: jede zweite), ist laut Einzelmessung (Klaviyo, Abschnitt unten) KEIN Zahlungsfehler: ChatGPT-Besucher, die ihre E-Mail eingeben, kaufen so oft wie alle
(8 von 15). Der Verlust liegt vor der E-Mail-Eingabe. Kleine Zahlen (Kassen im Bereich 20–30): ein Hinweis, kein Beweis.

### 30 Tage

| Gruppe | Gerät | Sitzungen | Warenkorb | Kasse erreicht | Kauf | Warenkorb/Sitzung | Kasse/Warenkorb | Kauf/Kasse |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ChatGPT | mobile | 574 | 37 | 23 | 6 | 6,4 % | 62 % | 26 % |
| ChatGPT | desktop | 107 | 7 | 2 | 1 | 6,5 % | 29 % | 50 % |
| ChatGPT | tablet | 2 | 0 | 0 | 0 | 0,0 % | – | – |
| übrige | mobile | 518 | 23 | 14 | 5 | 4,4 % | 61 % | 36 % |
| übrige | desktop | 163 | 8 | 7 | 4 | 4,9 % | 88 % | 57 % |
| übrige | tablet | 9 | 0 | 0 | 0 | 0,0 % | – | – |

### 60 Tage

| Gruppe | Gerät | Sitzungen | Warenkorb | Kasse erreicht | Kauf | Warenkorb/Sitzung | Kasse/Warenkorb | Kauf/Kasse |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ChatGPT | mobile | 1025 | 68 | 38 | 10 | 6,6 % | 56 % | 26 % |
| ChatGPT | desktop | 175 | 10 | 3 | 2 | 5,7 % | 30 % | 67 % |
| ChatGPT | tablet | 3 | 0 | 0 | 0 | 0,0 % | – | – |
| übrige | mobile | 885 | 36 | 24 | 12 | 4,1 % | 67 % | 50 % |
| übrige | desktop | 288 | 15 | 10 | 6 | 5,2 % | 67 % | 60 % |
| übrige | tablet | 10 | 0 | 0 | 0 | 0,0 % | – | – |

### Wochen (Sitzungen ChatGPT, letzte = laufende Woche)

`68 / 116 / 152 / 149 / 180 / 112`

## Einzel-Kassen (Klaviyo, gemessen 04.12.): die Lücke liegt vor der E-Mail-Eingabe

Quelle: Klaviyo-Ereignisse «Checkout Started» (Metrik XhnJPv) und «Placed Order» (W7XTVD), 04.10.–03.12., verbunden über das Kassen-Token (`$extra.token` = `$extra.checkout_token`);
Herkunft aus `$extra.full_landing_site` (`utm_source=chatgpt.com` = ChatGPT, `srsltid`/`utm_source=google` = Google, `/cart/c/` = Shop-App-Link). «Checkout Started» entsteht
erst, wenn die E-Mail eingegeben ist — gezählt werden also Kassen, die den ersten Schritt schon hinter sich haben.

| Quelle | Kassen mit E-Mail | Bestellungen | Rate |
|---|---:|---:|---:|
| ChatGPT | 15 | 8 | 53 % |
| Google | 7 | 6 | 86 % |
| Shop-App-Link | 3 | 3 | 100 % |
| direkt / unbekannt (Landeseite `/`) | 25 | 9 | 36 % |
| sonst (Warenkorb-Links, einzelne Seiten) | 22 | 4 | 18 % |
| zusammen | 72 | 30 | 42 % |

13 der 22 «sonst»-Kassen stammen vom 13.10.: Warenkorb-Links mit immer denselben Variantenpaaren, keine Bestellung (wahrscheinlich Eigentests); dazu je zwei Kassen am 24.10. und
02.11. mit gleichem Wert. Ohne diese 17 liegt die Quote bei 30 von 55 (55 %). Gegenprobe: alle 30 Bestellungen haben so eine Kasse (0 ohne) — der Strom ist vollständig.

30-Tage-Fenster ChatGPT: ShopifyQL zählt 24 Kassen (22 mobil), davon hatten 11 eine E-Mail, 5 endeten mit einem Kauf — das sind die 5 echten ChatGPT-Bestellungen; ShopifyQL
zählt die Käufe also richtig, die «Kasse erreicht» aber auch Besuche, die nie eine Adresse tippen. Die 7 ChatGPT-Kassen mit E-Mail ohne Kauf (CHF 19.90 bis 255.20, zusammen
CHF 520) sind Fälle für die Abbruch-Mail (Klaviyo-Nachmessung 11.12.).

Rezept (nur über den Klaviyo-Konnektor möglich, kein Skript): `get_events` mit `equals(metric_id,"XhnJPv"),greater-or-equal(datetime,<Start>)`, `fields_event` =
`datetime`, `event_properties.$value`, `event_properties.Item Count`, `event_properties.$extra.token`, `event_properties.$extra.full_landing_site`,
`event_properties.$extra.referring_site`, `page_size` 500, `sort` -datetime; dasselbe mit `W7XTVD` und `$extra.checkout_token`/`$extra.name` für die Bestellungen;
verbinden über die ersten 8 Zeichen des Tokens, Herkunft aus `full_landing_site`.

## Was vor der E-Mail passieren kann (nicht belegt)

1. **Kasse ohne Kaufabsicht:** die ChatGPT-Karten führen mit einem Tipp in die Kasse; wer nur schauen wollte, geht, bevor er die Adresse tippt. Das ist kein Fehler im Shop.
2. **In-App-Browser der ChatGPT-App:** Shopify bezahlt dort (Apple Pay und Google Pay gingen bei ChatGPT-Käufen, 3 von 9 bezahlten); ohne gespeicherte Wallet muss am Handy alles
   getippt werden. Wer die E-Mail einmal eingegeben hat, kauft normal — ein Zahlungsproblem (TWINT-App-Wechsel, Klarna-Weiterleitung) ist damit nicht belegt.
3. **Versandzuschlag:** unter CHF 50 kommen CHF 7.00 dazu (5 von 11 abgebrochenen Kassen seit 04.11. mit Kontaktdaten); der Warenkorb zeigt die Regel schon.

## Testkauf (optional, 3 Minuten, nur der Betreiber kann ihn machen)

Nicht mehr dringend. Wer es trotzdem prüfen will: ChatGPT-App auf dem Handy → «Rizinusöl Wickel Schweiz kaufen» fragen → den Link zu luxestyle.ch antippen → Artikel in
den Warenkorb → zur Kasse → notieren, WO es hakt (Seite lädt nicht, Zahlart fehlt, TWINT öffnet die App nicht, Preis überrascht). Danach dieselbe Kette in Safari/Chrome.

## Nachmessen

Verlauf: `dropship/_chatgpt_kanal_verlauf.tsv` (je Tag eine Zeile; Spalten Datum · ChatGPT S/W/K/B · mobil K/B · übrige mobil K/B). Am 18.12. den Klaviyo-Join
(Rezept oben) wiederholen und «Kassen mit E-Mail / ShopifyQL-Kassen» der ChatGPT-Besucher notieren; nach einer Änderung an der Kasse (Theme) 14 Tage warten.

## Nachmessung 18.12.2026 (Klaviyo-Join, 04.–17.12., Task #81)
Gleiches Rezept wie oben; **Zahlen aus 23 «Checkout Started» mit E-Mail** (Token-Join auf «Placed Order»):
- **ChatGPT: 7 Kassen mit E-Mail → 3 Käufe (43 %)** (Basis 04.10.–03.12.: 15 → 8 = 53 %). Einer der drei Käufe ist #1060 (später erstattet, Ersatz über #1066/#1061 → #1066 storniert).
- Google: 2 → 2. Direkt/übrige: 14 → 11 (79 %; darunter Eigenbestellungen des Betreibers #1064/#1066/#1067).
- Alle 23 zusammen: 16 Käufe (70 %). ChatGPT liegt damit **unter dem Durchschnitt**, bleibt aber im Rauschen (n = 7).
- Vier ChatGPT-Kassen ohne Kauf: CHF 21.90, 30.22, 60.90, 83.90 (die 83.90-Kasse gehört zur Drohnen-Kundin #1061, dort später gekauft) → bleiben Fälle für die Abbruch-Mail-Nachmessung (30.12.).
- Keine Änderung an Shop oder Kasse; keine Kundenmail. Eine Aussage über «Kassen ohne E-Mail» gibt Klaviyo nicht her (ShopifyQL zählt sie).
