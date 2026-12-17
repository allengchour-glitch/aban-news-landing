# DE-Test: Shopify-Gebühren für EUR-Verkäufe (17.12.2026)

Nur recherchiert und gelesen. Nichts geändert, nichts registriert, kein Commit.
Kennzeichnung: **[belegt]** = offizielle Shopify-Hilfe oder Shopify-Preisseite bzw. eigene API-Messung, **[Anbieter]** = Preisseite eines Zahlungsanbieters, **[Drittquelle]**, **[unsicher]**.
Alle Abrufe am 17.12.2026.

## Fazit
- Eine EUR-Bestellung über Shopify Payments kostet auf Grow **rund CHF 0.85–0.95 mehr** als eine gleich grosse CH-Bestellung. Davon sind **2 % Umrechnungsgebühr** auf den Bruttobetrag fest, dazu kommen **0,20 Prozentpunkte** Zuschlag für ausländische Karten.
- Bei EUR 45 (= CHF 41.97) kostet die Zahlung insgesamt rund **CHF 2.38 statt CHF 1.45**.
- PayPal ist teurer: rund CHF 3.50 je Bestellung, also etwa **CHF 2.00 mehr**. Klarna liegt bei rund **CHF 1.00 mehr**.
- Bei 20 Bestellungen im Monat sind das rund **CHF 18–23 pro Monat** (CHF 220–280 pro Jahr) zusätzlich. Mit einem gemischten Zahlarten-Anteil kostet es etwa **CHF 1.15 je Bestellung**.
- **Gratis bleiben:** Shopify Tax (unter USD 100'000 Umsatz), Managed Markets (für CH gar nicht verfügbar) und «Zölle und Steuern erheben», solange die Funktion aus bleibt.
- Die 2 % lassen sich auf Grow nicht vermeiden. Dafür bräuchte es Auszahlungen in EUR **und** CHF, und das gibt es erst ab Advanced. Eine Umstellung der ganzen Auszahlung auf EUR würde die 2 % auf alle CH-Bestellungen verschieben.

## 1. Gemessen im Shop (Admin-API, nur gelesen, 17.12.2026) [belegt]
| Feld | Wert |
|---|---|
| `shop.plan.displayName` | «Shopify» (= Grow), kein Plus, keine Entwicklungs-Shop |
| `shop.currencyCode` | CHF |
| `shop.enabledPresentmentCurrencies` | nur CHF (der DE-Markt ist DRAFT) |
| `shop.currencySettings` EUR | `enabled: true`, `manualRate: 1.0723` (gesetzt 17.12. 13:40 UTC für den DE-Test-Markt) |
| `shopifyPaymentsAccount` | `activated: true`, `country: CH`, `defaultCurrency: CHF`, `onboardable: false` |
| Bankkonten in Shopify Payments | **1 Konto, Währung CHF, Land CH, Status VALIDATED**; kein EUR-Konto |
| `payoutSchedule` | per API nicht lesbar («not available for this account»), nur im Admin |

Folge: Jede EUR-Zahlung wird bei der Auszahlung in CHF umgerechnet → Umrechnungsgebühr.

## 2. Gebühren einzeln

### 2.1 Währungsumrechnung (Shopify Payments) [belegt]
- Satz: **2 %** für «All other Shopify Payments regions» (USA 1,5 %, Frankreich 2 %). Massgeblich ist das Hauptland des Shops (= CH).
  https://help.shopify.com/en/manual/markets/pricing/fees
- Wann: «A currency conversion fee applies when an order is converted to a different payout currency.» Ohne Gebühr nur mit passendem Bankkonto in der Bestellwährung.
  https://help.shopify.com/en/manual/payments/shopify-payments/supported-countries/switzerland/payouts
- Berechnung seit **06.04.2026** auf dem **Bruttobetrag** der Bestellung, ohne vorherigen Abzug der Shopify-Payments-Gebühren.
  https://help.shopify.com/en/manual/payments/shopify-payments/store-currency/currency-conversion-calculation
- Wechselkurs der Umrechnung (Shopify-Tageskurs): auf der Seite nicht genannt → **[unsicher]**. Hier wird mit 0.9326 CHF/EUR gerechnet (wie in `DE-TEST-1712.md`).
- Ob die Gebühr bei einer Rückerstattung zurückkommt, steht nicht auf der Seite → **[unsicher]**.

### 2.2 Auszahlung in EUR statt CHF [belegt]
- CH-Shops können Auszahlungen «in EUR or CHF on all subscription plans» erhalten. EUR gilt für CH als Inlandswährung, deshalb fällt **keine Multi-Currency-Payout-Gebühr** an.
  https://help.shopify.com/en/manual/payments/shopify-payments/supported-countries/switzerland/payouts
- **Beide Währungen gleichzeitig** (je ein Bankkonto pro Währung) gibt es nur auf **Advanced und Plus**. Auf Grow gibt es genau eine Auszahlungswährung.
  https://help.shopify.com/en/manual/payments/shopify-payments/store-currency/payouts-in-multiple-currencies
- Folgen für Grow:
  - Bleibt die Auszahlung in CHF (heute), kosten nur die DE-Bestellungen 2 %.
  - Wird alles auf EUR umgestellt (EUR-Konto nötig), kosten alle CH-Bestellungen 2 %. Das wäre schlechter.
  - Advanced kostet CHF 269 statt 59 pro Monat bei Jahreszahlung. Das sind CHF 2'520 pro Jahr mehr und lohnt sich bei 20 Bestellungen nie.

### 2.3 Karten (Shopify Payments, Tarif Grow, CH) [belegt]
Quelle: https://www.shopify.com/ch/pricing
| Posten | Basic | **Grow** | Advanced |
|---|---|---|---|
| Abo pro Monat bei Jahreszahlung / Monatszahlung | 21 / 29 | **59 / 79** | 269 / 359 |
| Online-Standard-Karten | 2,95 % + 0.30 | **2,75 % + CHF 0.30** | 2,55 % + 0.30 |
| Internationale Online-Gebühren | 3,15 % + 0.30 | **2,95 % + CHF 0.30** | 2,85 % + 0.30 |
| Amex | 3,15 % + 0.30 | **2,95 % + CHF 0.30** | 2,85 % + 0.30 |
| Klarna | 2,99 % + 0.35 | **2,99 % + CHF 0.35** | 2,99 % + 0.35 |
| TWINT (nur CH, CHF) | 1,75 % + 0.30 | 1,65 % + 0.30 | 1,45 % + 0.30 |
| Transaktionsgebühr für externe Anbieter | 2 % | **1 %** | 0,6 % |

- Wann eine Karte als «international» gilt, steht für CH nicht auf der Seite. Laut Shopify-Hilfe sind es Karten aus einem anderen Land als dem Shop, die genauen Werte stehen in den Nutzungsbedingungen. Ob eine deutsche Karte für einen CH-Shop als «international» zählt, ist **[unsicher]**. Gerechnet wird vorsichtig mit «international» (+0,20 Prozentpunkte).
  https://help.shopify.com/en/manual/markets/pricing/fees
- Ob die Festgebühr bei einer EUR-Zahlung CHF 0.30 oder EUR 0.30 beträgt, ist **[unsicher]**. Der Unterschied liegt bei etwa CHF 0.02.
- Apple Pay, Google Pay und Shop Pay laufen über die Kartengebühren (CH-Zahlarten-Seite: automatisch aktiv).
  https://help.shopify.com/en/manual/payments/shopify-payments/supported-countries/switzerland/payment-methods

### 2.4 Klarna (über Shopify Payments) [belegt]
- Satz auf Grow: **2,99 % + CHF 0.35** (Preisseite CH, s. oben).
- Klarna ist für CH-Shops aktivierbar und wird Kundinnen in DE angezeigt. Gezahlt wird nur in der Landeswährung, für DE also EUR. Der DE-Markt muss deshalb EUR führen (ist so gebaut).
  https://help.shopify.com/en/manual/payments/shopify-payments/local-payment-methods/klarna
- Die Klarna-Gelder kommen mit der Shopify-Payments-Auszahlung. Dass dabei die 2 % Umrechnung anfällt, folgt aus §2.1, steht aber auf der Klarna-Seite nicht ausdrücklich → **[unsicher]**, hier mitgerechnet.

### 2.5 PayPal (eigenes PayPal-Geschäftskonto)
- Shopify-Transaktionsgebühr für externe Anbieter (1 % auf Grow): **entfällt für PayPal**, solange Shopify Payments aktiv ist. **[belegt]**
  https://help.shopify.com/en/manual/payments/paypal/supported-providers
- PayPal-Gebühr für CH-Händler: **3,4 % + EUR 0.35** (bei Eingang in EUR), dazu **+1,29 %** für Zahlungen aus dem EWR (DE) = **4,69 % + EUR 0.35**. **[Anbieter]**, aber die Seite trägt «Zuletzt aktualisiert: 16. März 2022» → Stand **[unsicher]**, im PayPal-Konto prüfen.
  https://www.paypal.com/ch/webapps/mpp/merchant-fees
- Umrechnung im PayPal-Konto: **3,00 % über dem Basiskurs** für Geld, das in einer anderen Währung empfangen wird. Gleiche Quelle mit Stand 2022 → **[Anbieter]/[unsicher]**. Bleiben die EUR im PayPal-Konto (EUR-Saldo, später für CJ-Zahlungen), fällt diese Umrechnung weg.
- Die Shopify-Umrechnung von 2 % betrifft PayPal nicht, es sei denn, PayPal läuft über Shopify Payments («PayPal Wallet»). Das gibt es für CH nicht («Not available», Gebührenseite §2.1). **[belegt]**

### 2.6 Shopify Markets / Managed Markets [belegt]
- Shopify Markets selbst (Markt, EUR-Preise, Katalog) kostet keine eigene Gebühr. Auf der Preisseite CH ist «Preise in lokalen Währungen anzeigen» enthalten und setzt Shopify Payments voraus.
  https://www.shopify.com/ch/pricing
- **Managed Markets** (Händler-of-Record, 3,5 % auf Grow): nur für Firmen mit Sitz im US-Festland sowie für einzelne Shops in Kanada und Grossbritannien. **Für CH nicht verfügbar und nicht nötig.**
  https://help.shopify.com/en/manual/international/managed-markets/overview

### 2.7 «Zölle und Einfuhrabgaben» an der Kasse [belegt]
- Laut Preisseite CH auf Grow enthalten («Zollgebühren und Steuern schätzen und erheben», «Inbegriffen»).
- Gebühr: **0,85 %** je Bestellung mit Zollberechnung (Shopify Payments als Hauptweg), sonst 1,5 %. **Vorübergehend 0,5 %** seit 02.02.2025. Die Gebühr fällt auch an, wenn der berechnete Zoll 0 ist.
  https://help.shopify.com/en/manual/international/duties-and-import-taxes/charging-duties.md
- Für den Test **nicht nötig**: Die MWST läuft über IOSS (im Preis), Pauschalzoll EUR 3 + Gebühr EUR 2 sind in der Preisregel eingerechnet. Im DE-Markt steht `ADD_DUTIES_AT_CHECKOUT` als Shopify-Vorgabe (`shopify.md`). Die Funktion selbst muss aus bleiben, sonst kostet jede DE-Bestellung 0,5–0,85 % (CHF 0.21–0.36 bei EUR 45). Vor dem Start im Admin prüfen (Einstellungen → Zölle und Einfuhrsteuern).

### 2.8 Shopify Tax (EU-MWST-Berechnung) [belegt]
- Gebühr für EU: **0,25 %** je Bestellung auf Basic/Grow/Advanced, höchstens USD 0.99.
- **Voll erlassen bis USD 100'000 Umsatz.** Für ältere Shops gilt die Schwelle bis 31.12.2026 pro Kalenderjahr, **ab 01.01.2027 auf den Umsatz seit Eröffnung**. Bei EUR 100'000 gilt die EU-Schwelle in EUR.
  https://help.shopify.com/en/manual/taxes/shopify-tax/pricing
- LuxeStyle liegt weit darunter → **CHF 0**. Ob Shopify Tax für einen CH-Shop mit EU-Verkauf überhaupt die MWST-Berechnung übernimmt (die Hilfe nennt «merchants who sell to customers in … European Union»), ist **[unsicher]**. Für die Kosten spielt das keine Rolle.

## 3. Rechnung: eine Bestellung über EUR 45 (Median)
Annahmen: EUR 45 brutto inkl. MWST = **CHF 41.97** (0.9326 CHF/EUR). Vergleich mit einer CH-Bestellung über CHF 41.97 mit Schweizer Karte (2,75 % + 0.30 = **CHF 1.45**).

| Zahlart DE | Zahlungsgebühr | Umrechnung | **Total CHF** | **Mehr als CH** | Status |
|---|---|---|---|---|---|
| Karte, als international gerechnet (2,95 % + 0.30) | 1.54 | 0.84 (2 %) | **2.38** | **+0.92** | belegt (international: unsicher) |
| Karte, falls als Inland gezählt (2,75 % + 0.30) | 1.45 | 0.84 | 2.29 | +0.84 | unsicher |
| Klarna (2,99 % + 0.35) | 1.60 | 0.84 | **2.44** | **+0.99** | belegt / Umrechnung unsicher |
| PayPal, EUR bleibt im PayPal-Konto (4,69 % + EUR 0.35) | 2.29 | 0 | 2.29 | +0.84 | Anbieter, Stand 2022 |
| PayPal, Umrechnung in CHF (+3 % auf EUR 42.54) | 2.29 | 1.19 | **3.49** | **+2.03** | Anbieter, Stand 2022 |
| Zölle-Funktion versehentlich an | +0.21–0.36 | – | – | +0.21–0.36 | belegt |
| Shopify Tax, Managed Markets | 0 | 0 | 0 | 0 | belegt |

**Gemischt** (Annahme 70 % Karte/Wallet, 20 % PayPal mit Umrechnung, 10 % Klarna): rund **CHF 1.15 mehr je Bestellung** als CH.

### Je Monat und Jahr bei 20 Bestellungen à EUR 45
| Fall | je Bestellung | je Monat | je Jahr |
|---|---|---|---|
| Nur Karten (Zusatz gegenüber CH) | CHF 0.92 | CHF 18.40 | CHF 221 |
| Mix 70/20/10 (Zusatz) | CHF 1.15 | CHF 23 | CHF 276 |
| Zahlungskosten DE gesamt, nur Karten | CHF 2.38 | CHF 47.50 | CHF 570 |
| davon nur die 2 % Umrechnung | CHF 0.84 | CHF 16.80 | CHF 201 |

Zum Vergleich: `AUSLAND-DE-AT-1712.md` hatte «+2 % ≈ CHF 0.80 je Bestellung» als offenen Posten geschätzt. Gemessen sind es mit dem Kartenzuschlag CHF 0.92. Der DE-Median aus `DE-TEST-1712.md` (rund CHF 8.00) sinkt damit auf etwa **CHF 7.10**, mit gemischten Zahlarten auf etwa **CHF 6.85**. Damit liegt er unter dem Ziel von CHF 8 aus §6 Punkt 14. (PRÜFER 17.12.: Zusammen mit dem Verpackungs-Bevollmächtigten aus `kosten_verpackung.md` sinkt er auf rund **CHF 5.70–6.30**; die beiden Dateien rechnen je nur ihren eigenen Abzug.)

## 4. Was die Kosten senkt (Betreiber-Entscheide, nichts umgesetzt)
1. **PayPal-EUR im PayPal-Konto lassen** und damit CJ bezahlen, falls CJ PayPal nimmt. Das spart die 3 % Umrechnung (rund CHF 1.19 je PayPal-Bestellung).
2. **«Zölle und Einfuhrsteuern» aus** lassen, im Admin vor dem Start prüfen.
3. Auf Grow bleiben: Advanced spart nur die 2 % (rund CHF 200 pro Jahr), kostet aber CHF 2'520 pro Jahr mehr.

## 5. Offen
- Wann eine Karte für CH-Shops als «international» gilt (DE-Karte = international oder Inland): steht in den Shopify-Payments-Bedingungen bzw. in der Gebührenübersicht im Admin (Einstellungen → Zahlungen → Shopify Payments → Gebühren). **[unsicher]**
- Festgebühr bei EUR-Zahlungen: CHF 0.30 oder EUR 0.30. **[unsicher]**
- Umrechnungskurs und ob Shopify die 2 % bei Rückerstattung zurückgibt. **[unsicher]**
- Aktuelle PayPal-Sätze für CH-Konten (Seite von 2022): im PayPal-Konto unter Gebühren prüfen. **[unsicher]**
- Auszahlungsrhythmus (`payoutSchedule` per API gesperrt): nur im Admin sichtbar. Mindestfrist CH 3 Werktage **[belegt]**, Seite Auszahlungen CH.

## PRÜFER 17.12. (unabhängige Gegenprüfung, Quellen selbst geöffnet am 17.12.2026)
- **Bestätigt [belegt]:** Preisseite CH (Grow 59/79, Karte 2,75 % + 0.30, international 2,95 % + 0.30, Klarna 2,99 % + 0.35, extern 1 %, Advanced 269/359); Umrechnung 2 % «All other Shopify Payments regions», abhängig vom Hauptland; seit 06.04.2026 auf dem Bruttobetrag. Rechenwege §3 nachgerechnet: stimmen (0.92 / 0.99 / 2.03; Mix 1.149). Kleinkorrektur: 0.92 × 20 = 18.40 (nicht 18.50), × 12 = CHF 221.
- **Fehlende Kostenpunkte (ergänzt):**
  - **Rückbuchung (Chargeback):** Schweiz «€15 EUR or 15 CHF» je Fall, zurück nur wenn gewonnen. https://help.shopify.com/en/manual/payments/chargebacks/chargeback-process **[belegt]**. Ware ist bei Chargeback meist auch weg → Verlust = Warenkosten + 15.
  - **Rückerstattung (Widerruf DE, 14 Tage):** «If the order was processed through Shopify Payments, then you don't get any credit card fees refunded.» https://help.shopify.com/en/manual/fulfillment/managing-orders/refunding-orders **[belegt]** → bei Widerruf einer EUR-45-Bestellung bleiben ~CHF 1.54 Kartengebühr weg. Zur Umrechnung: «you're not charged additional conversion fees when you issue a refund» (Gebührenseite) – ob die ursprünglichen 2 % zurückkommen, steht nicht da, **[unsicher]**, vorsichtig als verloren rechnen (CHF 0.84). Bei angenommen 5 % Widerrufen: ~CHF 0.12 je Bestellung.
  - Rücksendeporto DE → Lager ist nicht Teil dieser Datei (eigener Posten).
- **Präzisierung:** Die Gebührenseite sagt zu «International transaction fees», dass Banken sie den Kundinnen belasten; der Händler-Zuschlag «Internationale Online-Gebühren 2,95 %» steht nur auf der CH-Preisseite. Ob eine DE-Karte darunter fällt, bleibt **[unsicher]** (Admin-Gebührenübersicht).
