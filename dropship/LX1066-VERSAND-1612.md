# LX1066 / LX1064: Drohnen über equick, Rücklauf-Risiko (16.12.2026)

## Urteil: Risiko HOCH

| Auftrag | CJ-Nr. | Ware | Linie | Spediteur | Stand 16.12. ~21:45 UTC |
|---|---|---|---|---|---|
| LX1061 (Referenz) | SD2612091920100643700 | M22-Drohne, 630 g | CJPacket EQ Sensitive | equick_Standard, EQKPT8613733586YQ | 14.12. «Returned to Original depot» Shanghai, «Unsuccessful Delivery» |
| **LX1066** | SD2612162000260652000 | F8-Drohne 8K, Gimbal, 1100 g | CJPacket Sensitive | **equick_Standard**, EQKPT8613821026YQ | bezahlt, wartet auf Versand |
| **LX1064** | (CJ-Liste: 2612160843130661800) | M22-Drohne, 3 Akkus (gleiche Ware wie LX1061) | CJPacket EQ Sensitive | **equick_Standard**, EQKPT8613814988YQ | bezahlt, wartet auf Versand |

Begründung (gemessen, `getOrderDetail`, `order/list`, `getTrackInfo`):
1. **Der Linienname täuscht.** «CJPacket Sensitive» und «CJPacket EQ Sensitive» laufen nach CH beide über den Spediteur equick (Nummer EQKPT, trackingProvider equick_Standard), genauso «Ordinary VIP». Nur die «YT»-Linien gehen an Yunexpress (LX1057/LX1063: YT…, Yunexpress). LX1066 hat damit denselben Spediteur, dasselbe Abgangslager (gleiche storageId) und dieselbe Ware (Drohne mit Li-Akku) wie das zurückgekommene LX1061.
2. CJ hat bei LX1061 selbst geschrieben, dass der ursprüngliche Spediteur Drohnen als verbotene Artikel abweist, und verlangte «CJPacket Sensitive Z» mit Aufpreis (Ticket T202612160913055881, USD 4.32).
3. `freightCalculate` CN→CH für vid 1519975296387264513 bietet trotzdem an: CJPacket Sensitive 24.45 (5–10 T), YunExpress Sensitive 26.04 (8–17 T), Sensitive Pro 28.73, Liquid Line 25.65, PostNL 32.01, Postal 35.07. **Ein Angebot heisst nicht, dass die Linie Drohnen annimmt** (dieselbe Lehre wie bei #1017).
4. Gegenprobe: equick hat Akku-Ware ohne Drohne geliefert (LX1041–LX1049 zugestellt). Darum gilt die Warnung nur für Drohnen und Akkupacks, nicht für jede Elektronik.

## Betreiber-Schritt (2 Min.)
CJ-Portal → Tickets → neues Ticket zum Auftrag SD2612162000260652000 (für LX1064 dasselbe Ticket oder ein zweites), Text unten einfügen. Einen allfälligen Aufpreis bestätigst du im Ticket.

## Ticket-Text (Englisch, fertig)

```
Subject: Please change shipping line before dispatch – drones (SD2612162000260652000, LX1064)

Hello CJ team,

Please do NOT ship the following orders via equick / CJPacket (EQ) Sensitive:

1) SD2612162000260652000 (LX1066) – F8 8K drone with gimbal and Li-ion battery, to Switzerland, line "CJPacket Sensitive", tracking EQKPT8613821026YQ
2) LX1064 – M22 drone with 3 batteries, to Switzerland, line "CJPacket EQ Sensitive", tracking EQKPT8613814988YQ

Our previous drone order SD2612091920100643700 (LX1061, same M22 drone, CJPacket EQ Sensitive, EQKPT8613733586YQ) was rejected by the carrier and returned to the Shanghai depot on 14.12. as a prohibited item. In ticket T202612160913055881 you then moved it to "CJPacket Sensitive Z".

Please switch both orders to a line that accepts drones with lithium batteries to Switzerland (e.g. CJPacket Sensitive Z or YunExpress Sensitive) and confirm the new line and tracking number before dispatch. If there is a price difference, please create the adjustment in this ticket and we will approve it.

Thank you!
```

## Was die Automatik jetzt tut
`automation/bestell_ampel.py` hängt an jede offene Bestellung mit Drohne/Akkupack und EQKPT-Nummer (Status angelegt bis versandt) «⚠️ Drohne/Akku über equick (LX…): Rücklauf-Risiko → CJ-Ticket: Linie wechseln». Quittieren nach bestätigtem Linienwechsel: LX-Nummer in `dropship/_drohne_equick_quittiert.txt`. Selbsttest 114/114, Mutation (Muster ohne «drohne») rot.

Offen für später: Den Bestellmotor (`cj_order_engine.waehle_versand`) für Drohnen auf eine Nicht-equick-Linie festlegen. Das bleibt bewusst offen, weil der Linienname den Spediteur nicht verrät (erst die Auftragsnummer nach der Anlage zeigt EQKPT oder YT) und YunExpress Sensitive für Drohnen nach CH noch nicht belegt ist.

## Prüfung (unabhängiger Prüfer, 16.12.2026 ~22:30 UTC)
- **A1 bestanden.** Watch-Stand bestätigt: LX1061/1064/1066 tragen EQKPT-Nummern (LX1063 = YT…), LX1064/1066 UNSHIPPED. Urteil und Begründung decken sich mit den Daten; Ticket-Text sachlich, kurz, ohne Personendaten (nur Auftrags-/Sendungsnummern). CJ-Punkte nicht erneut verbraucht.
- **Ampel-Regel: Fehler gefunden und behoben.** Muster `lipo` ohne Wortgrenze traf Beauty-Ware («Lipo-Laser … Lipolyse», «Lipobalm») → jetzt `\blipo\b(?!-?laser)`. 3 neue Kanarien (2 nein, «LiPo Akku 3S» ja), Selbsttest 117/117; Mutation (Muster ohne «drohne») → SELBSTTEST FEHLER. Eigene Kanarien grün: Kinderdrohne, Quadcopter, FPV, Drohnen-Propeller ja; Akku-Bohrschrauber, Smartwatch nein; quittiert/kleingeschriebene Nummer/ohne Nummer korrekt.
- **A2 bestanden.** Live «aktiv ohne Kategorie» = 0 (EXACT; Gegenprobe: aktiv 63'930 = aktiv mit Kategorie 63'930). 7 Stichproben passend: Ladepad-Tischset → Drahtlose Ladegeräte, Fotoalbum → Fotoalben, Spielkarten → Kartenspiele, Aquarellblock → Zeichen- & Malpapier, Dessertteller → Teller, Lifting-Maske → Hautpflege, Ruffle-Kleid → Kleider.
