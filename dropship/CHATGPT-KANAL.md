# ChatGPT-Kanal — Trichter und Lücke (Messgerät `automation/chatgpt_kanal_messen.py`)

Stand 2026-12-04 13:41 UTC. ShopifyQL `sessions`, nur Menschen (`human_or_bot_session = 'human'`), Quelle `utm_source = 'chatgpt.com'` gegen alle übrigen (NULL zählt zu «übrige»).

Lesart: ChatGPT bringt rund die Hälfte der echten Besucher und legt doppelt so oft in den Warenkorb wie alle anderen — aber nur etwa jede fünfte mobile Kasse endet
mit einem Kauf (übrige: jede zweite). Kleine Zahlen (Kassen im Bereich 20–30): ein Hinweis, kein Beweis.

### 30 Tage

| Gruppe | Gerät | Sitzungen | Warenkorb | Kasse erreicht | Kauf | Warenkorb/Sitzung | Kasse/Warenkorb | Kauf/Kasse |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ChatGPT | mobile | 557 | 43 | 22 | 4 | 7,7 % | 51 % | 18 % |
| ChatGPT | desktop | 94 | 7 | 2 | 1 | 7,4 % | 29 % | 50 % |
| ChatGPT | tablet | 2 | 0 | 0 | 0 | 0,0 % | – | – |
| übrige | mobile | 477 | 16 | 8 | 4 | 3,4 % | 50 % | 50 % |
| übrige | desktop | 173 | 9 | 4 | 2 | 5,2 % | 44 % | 50 % |
| übrige | tablet | 4 | 1 | 1 | 0 | 25,0 % | 100 % | 0 % |

### 60 Tage

| Gruppe | Gerät | Sitzungen | Warenkorb | Kasse erreicht | Kauf | Warenkorb/Sitzung | Kasse/Warenkorb | Kauf/Kasse |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ChatGPT | mobile | 812 | 61 | 30 | 7 | 7,5 % | 49 % | 23 % |
| ChatGPT | desktop | 133 | 9 | 2 | 1 | 6,8 % | 22 % | 50 % |
| ChatGPT | tablet | 3 | 0 | 0 | 0 | 0,0 % | – | – |
| übrige | mobile | 892 | 26 | 17 | 10 | 2,9 % | 65 % | 59 % |
| übrige | desktop | 390 | 13 | 6 | 4 | 3,3 % | 46 % | 67 % |
| übrige | tablet | 6 | 1 | 1 | 0 | 16,7 % | 100 % | 0 % |

### Wochen (Sitzungen ChatGPT, letzte = laufende Woche)

`42 / 150 / 168 / 118 / 161 / 96`

## Was die Lücke sein kann (nicht belegt)

1. **In-App-Browser der ChatGPT-App:** Shopify beschreibt ChatGPT als Entdeckungskanal; bezahlt wird im Online-Shop, auch im In-App-Browser. Zahlungswege mit
   App-Wechsel (TWINT) oder Weiterleitung (Klarna) könnten dort stocken. Belegt ist nur: Apple Pay und Google Pay gingen bei ChatGPT-Käufen (3 von 9 bezahlten).
2. **Kalte Käuferinnen:** nach der Empfehlung wird noch nach Preis, Lieferzeit, Bewertungen gesucht; der unbekannte Shop verliert gegen bekannte.
3. **Versandzuschlag:** unter CHF 50 kommen CHF 7.00 dazu (5 von 11 abgebrochenen Kassen seit 04.11. mit Kontaktdaten); der Warenkorb zeigt die Regel schon.

## Testkauf (3 Minuten, nur der Betreiber kann ihn machen)

ChatGPT-App auf dem Handy öffnen → «Rizinusöl Wickel Schweiz kaufen» (oder ein anderes Produkt aus dem Shop) fragen → den Link zu luxestyle.ch antippen →
Artikel in den Warenkorb → zur Kasse → bis zum Bezahlschritt gehen und notieren, WO es hakt (Seite lädt nicht, Zahlart fehlt, TWINT öffnet die App nicht, Warenkorb leer,
Preis überrascht). Danach dieselbe Kette in Safari/Chrome. Ein Unterschied zwischen beiden zeigt die Ursache.

## Nachmessen

Verlauf: `dropship/_chatgpt_kanal_verlauf.tsv` (je Tag eine Zeile; Spalten Datum · ChatGPT S/W/K/B · mobil K/B · übrige mobil K/B). Nach jeder Änderung
(Theme, Testkauf-Fund) 14 Tage warten und `Kasse→Kauf mobil` neu lesen; erst ab etwa 40 mobilen Kassen ist der Abstand belastbar.
