# CJ-Tickets/Disputes — erledigt am 30.11.2026 (Betreiber «fix du und mache du», «mach du alles»)

| Fall | Stand |
|---|---|
| **LX1046** Mini-Projektor «Schwarz» (T202611280705577051) | CJ hat den Auftrag selbst geschlossen (CLOSED, Dispute SH2611300332224514400 «Purchase out of stock», USD 35.54, Status 600). Kundin voll erstattet, Shopify-Bestellung storniert. CJ-Wallet 0.00 → Erstattung vermutlich auf die ursprüngliche Zahlart; CJ per Mail um Bestätigung gebeten. |
| **LX1047** Augencreme (T202611271548558321, ohne CJ-Antwort) | Auftrag war UNSHIPPED → **CJ-Dispute per API angelegt: SH2611300542121286200** («Unfulfilled Order Cancellation», USD 9.08, Status 100 offen). Kundin voll erstattet (CHF 22.90: Shop Cash 4.00 sofort, Karte 18.90 pending; Refund 1255737688455), Bestellung storniert, Kundin per Mail informiert (ohne Markennennung: Produktbilder passten nicht zum Produkt). |
| **LX1021** Nibosi-Uhr «Incorrect Product» (SH2610301526061308500) | seit 30.10. Status 100 → CJ per Mail um Status/Entscheid gebeten (30.11.). |
| **#1040** Smartwatch (Paket-Wächter: STILLSTAND seit 20.11.) | Swiss-Post-Scan von hier nicht lesbar (post.ch-URLs 404, JS-App); Wiedervorlage 04.12. bleibt. |

**CJ-Dispute per API (neu gelernt):** `GET /api2.0/v1/disputes/disputeProducts?orderId=SD…` (9060 = nicht disputierbar), `POST /api2.0/v1/disputes/disputeConfirmInfo {orderId, productInfoList}` (liefert `disputeReasonList`: für unverschickte Aufträge nur Id 1 «Unfulfilled Order Cancellation», `expectResultOptionList` ["1"]), `POST /api2.0/v1/disputes/create {orderId, businessDisputeId, disputeReasonId, expectType:1, refundType:1, messageText, productInfoList:[{lineItemId, quantity, price}]}` → `data:true`; Kontrolle `GET …/disputes/getDisputeList`. Skripte: `cj_order_dispute_1047.py`, `cj_order_lesen_*.py` (Dateiname muss mit `cj_order` beginnen, sonst wartet `cj_takt` hinter dem Vorrang). Der Wallet-Stand (`shopping/pay/getBalance`) war 0.00.
