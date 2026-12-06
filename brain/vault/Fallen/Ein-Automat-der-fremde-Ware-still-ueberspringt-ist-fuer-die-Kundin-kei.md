---
tags: [falle, teuer-gelernt]
quelle: Lieferanten-Plan Rang 5, 06.12.2026
gelernt: 2026-12-06
---
# Ein Automat, der fremde Ware still ueberspringt, ist fuer die Kundin keiner

Der Bestellmotor schrieb bei Ware ohne CJ-Position nur «keine CJ-Artikel (anderer Lieferant)» ins Log; gemessen an 52 Bestellungen gehoerten 10 von 64 Positionen zu keinem Automaten (Mister-DTF, BigBuy, WM-Trikot, SKU leer). Dazu liess die Leerzeichen-SKU «CJY 104734501AZ» (6 aktive Produkte, u. a. Leckmatte) den Motor schweigen, und der Nachlauf nannte TRASH/CANCELLED/CLOSED «wartet auf Versand». Regel: eine Antwort auf «wer bestellt das?» (cj_sku.familie → cj/eigen/ohne), unbekannte Ware meldet nach 45 min LAUT, Endstatus bei offener Shopify-Bestellung sagt, was zu tun ist; erfuellt wird nie automatisch (CLOSED traegt auch Nummern ohne Versand). Tests: Verdrahtung ueber gespielte Shopify-Antwort, Mutationsprobe je Bedingung, taeglicher Kanarienvogel BESTELLKETTE.

Verwandt: [[Hypothese-mit-Datum]]
