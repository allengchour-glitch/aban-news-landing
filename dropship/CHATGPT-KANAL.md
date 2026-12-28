# ChatGPT-Kanal — Trichter und Lücke (Messgerät `automation/chatgpt_kanal_messen.py`)

Stand 2026-12-28 21:47 UTC. ShopifyQL `sessions`, nur Menschen (`human_or_bot_session = 'human'`), Länder: CH+LI, Quelle `utm_source = 'chatgpt.com'` gegen alle übrigen (NULL zählt zu «übrige»).

Lesart: ChatGPT bringt rund die Hälfte der echten Besucher und legt doppelt so oft in den Warenkorb wie alle anderen. Dass nur etwa jede fünfte mobile Kasse mit einem
Kauf endet (übrige: jede zweite), ist laut Einzelmessung (Klaviyo, Abschnitt unten) KEIN Zahlungsfehler: ChatGPT-Besucher, die ihre E-Mail eingeben, kaufen so oft wie alle
(8 von 15). Der Verlust liegt vor der E-Mail-Eingabe. Kleine Zahlen (Kassen im Bereich 20–30): ein Hinweis, kein Beweis.

### 30 Tage

| Gruppe | Gerät | Sitzungen | Warenkorb | Kasse erreicht | Kauf | Warenkorb/Sitzung | Kasse/Warenkorb | Kauf/Kasse |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ChatGPT | mobile | 557 | 29 | 16 | 6 | 5,2 % | 55 % | 38 % |
| ChatGPT | desktop | 100 | 6 | 2 | 1 | 6,0 % | 33 % | 50 % |
| ChatGPT | tablet | 2 | 0 | 0 | 0 | 0,0 % | – | – |
| übrige | mobile | 16893 | 28 | 16 | 7 | 0,2 % | 57 % | 44 % |
| übrige | desktop | 166 | 10 | 10 | 4 | 6,0 % | 100 % | 40 % |
| übrige | tablet | 11 | 0 | 0 | 0 | 0,0 % | – | – |

### 60 Tage

| Gruppe | Gerät | Sitzungen | Warenkorb | Kasse erreicht | Kauf | Warenkorb/Sitzung | Kasse/Warenkorb | Kauf/Kasse |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ChatGPT | mobile | 1055 | 71 | 37 | 9 | 6,7 % | 52 % | 24 % |
| ChatGPT | desktop | 178 | 10 | 3 | 2 | 5,6 % | 30 % | 67 % |
| ChatGPT | tablet | 2 | 0 | 0 | 0 | 0,0 % | – | – |
| übrige | mobile | 17273 | 40 | 26 | 13 | 0,2 % | 65 % | 50 % |
| übrige | desktop | 303 | 18 | 13 | 6 | 5,9 % | 72 % | 46 % |
| übrige | tablet | 12 | 0 | 0 | 0 | 0,0 % | – | – |

### Wochen (Sitzungen ChatGPT, letzte = laufende Woche)

`152 / 149 / 180 / 161 / 92 / 17`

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
