# CJ-Ticket T202611280705577051 (LX1046, Mini-Projektor «Schwarz») — Stand 30.11.2026

> **ERLEDIGT 30.11. 03:32 UTC — kein Dispute nötig:** CJ hat den Auftrag SD2611240711180655600 selbst geschlossen (Status CLOSED; CJ-Dispute SH2611300332224514400 «Purchase out of stock», Erstattung USD 35.54, Status 600 abgeschlossen). Ein eigener Dispute ist nicht mehr möglich (API 9060 «Order cannot be disputed»). CJ-Wallet zeigt 0.00 → die Erstattung ging vermutlich auf die ursprüngliche Zahlart zurück (wie bei LX1042, USD 9.67 am 24.11.): im Karten-/PayPal-Auszug prüfen. Skripte: `cj_order_dispute_1046.py` (lesen), `cj_order_lesen_1046.py`.
> Offen aus der Dispute-Liste: **LX1021** «Incorrect Product» seit 30.10. auf Status 100 (offen, keine Entscheidung) — im Portal nachfassen.

(Der Text unten ist damit überholt und bleibt nur als Beleg.)

**CJ hat am 30.11. 01:11 UTC geantwortet** (Mail an info@luxestyle.ch):
1. Stornierung + Erstattung aufs CJ-Wallet gehen **nur über einen Dispute im CJ-Portal** («apply for cancellation and refund»), Anleitung: https://cjdropshipping.com/article-details/172 — das kann nur der Betreiber (Login).
2. Farbe: CJ schickt sein Lagerfoto der Variante `CJXFJTTY00142-BLACK-EU` — gezeigt wird ein **weisser** Projektor mit schwarzem Linsenring, kein schwarzer. Die Kundin hatte also recht.

**Stand:** CJ-Auftrag SD2611240711180655600 ist laut API `UNSHIPPED` (Etikett EQKPT8613498314YQ vorhanden, noch nicht abgeholt) → **jetzt öffnen, bevor es verschickt wird.** Kundin ist voll erstattet (CHF 35.71, Shopify-Refund 1255655670151, Zahlungs-Transaktion bei Shopify Payments noch «pending»), die Shopify-Bestellung ist storniert. Die Variante «Schwarz» im Shop ist bereits ausverkauft (Bestand −1, DENY) — niemand kann sie mehr bestellen.

## Text für den Dispute (Englisch, zum Einfügen)
> Order SD2611240711180655600 (our reference LX1046), SKU CJXFJTTY00142-BLACK-EU, paid USD 35.54, status Unshipped.
> Reason: colour variation. Your warehouse photo in ticket T202611280705577051 shows that the actual product is white with a black lens ring, not black as listed. Our customer refuses a different colour and has been refunded in full.
> Request: please cancel this order before shipment and refund USD 35.54 to our CJ wallet. Please do not ship.

Danach: Ticket-Mail «Ticket Replied / Pending Support Ticket Response Needed» (29.11.) erledigt sich, sobald der Dispute offen ist.

## Zweites offenes Ticket: #1047 (Anti-Aging Augencreme, Paula's-Choice-Bilder)
CJ-Ticket **T202611271548558321** (27.11. 16:48, Betreiber eröffnet) — bis jetzt **keine Antwort** in der Mailbox; CJ-Auftrag LX1047 ist `UNSHIPPED` mit Etikett EQKPT8613518515YQ. Im Portal unter «Ticket» nachsehen, ob CJ geantwortet hat, ob die Creme ohne Marke geliefert wird; sonst Storno + Erstattung wie bei LX1046 (Dispute).
