# Zahlungsarten an der Kasse — gemessen 2.1.2027

**Nichts geändert.** Und: **der erste Befund dieses Berichts war falsch**, siehe unten.

## ✅ Das Ergebnis: TWINT ist aktiv und wird stark benutzt
Alle 60 Zahlungsvorgänge der 52 Bestellungen seit 1.10.2026, mit **allen vier Typen** des
Union-Feldes `PaymentDetails` abgefragt:

| Zahlungsmittel | Vorgänge |
|---|---:|
| `card` | 27 |
| **`twint`** | **19** |
| `klarna` | 7 |
| ohne Angabe (alle über *Shop Cash*) | 7 |

TWINT ist damit nach der Karte die **zweithäufigste** Zahlungsart — fast ein Drittel.
Klarna ist ebenfalls aktiv. Die sieben ohne Angabe laufen über *Shop Cash* (ein
Guthaben-Mechanismus von Shop Pay, kein eigenes Zahlungsmittel).
Gateway: 53× Shopify Payments, 7× Shop Cash. Währung CHF.
Wallets: `SHOPIFY_PAY`, `APPLE_PAY`, `GOOGLE_PAY`.

## 🚨 Mein Messfehler, und warum er durchging
Die erste Messung meldete **«0× TWINT»** und empfahl dem Besitzer, TWINT im Shopify-Admin
einzuschalten. **Das war falsch.** `PaymentDetails` ist eine **Union**, und ich hatte nur
ein einziges Inline-Fragment abgefragt:

```graphql
paymentDetails{ ... on CardPaymentDetails{ wallet paymentMethodName } }
```

Alles, was keine Karte war, lieferte damit `null` — und ich las `null` als «keine Angabe»
statt als «anderer Typ». TWINT läuft unter **`LocalPaymentMethodsPaymentDetails`**, Klarna
ebenso. Die vier Typen sind `CardPaymentDetails`, `LocalPaymentMethodsPaymentDetails`,
`PaypalWalletPaymentDetails`, `ShopPayInstallmentsPaymentDetails`.

**Das Warnsignal stand in meiner eigenen Ausgabe:** 33 von 60 Vorgängen «ohne Angabe». Ein
Shop, bei dem über die Hälfte der Zahlungen unbekannt ist, hat kein Geheimnis, sondern ein
kaputtes Messgerät. Dieselbe Klasse wie die 764 vermeintlichen Doppelbilder und der
still ignorierte `status:active`-Filter.
→ **Lehre: Ein hoher Anteil «unbekannt» ist ein Befund über das Messgerät, nicht über die
Sache.** Und: **bei einem Union-Feld zuerst `__type{possibleTypes}` lesen**, bevor man ein
einzelnes Fragment abfragt.

Gefunden hat den Fehler nicht ich, sondern die Rückfrage, ob «kein einziger» bei 25
unbekannten Bestellungen überhaupt belegt sei. Die Frage war berechtigt, die Antwort ist
diese Seite.

## Was vom ursprünglichen Befund bleibt
Die Zahlen zu den Abbrüchen stimmen und sind unabhängig gemessen:

| | |
|---|---|
| abgebrochene Kassen seit 1.10. | **56** |
| davon mit Rechnungsadresse (also fast durch die Kasse) | **41**, zusammen **CHF 1 965** |
| davon aus der Schweiz | **37** |

**Woran es liegt, ist weiterhin offen — an der Zahlungsart jedenfalls nicht.** Die drei
gängigsten Schweizer Wege (Karte, TWINT, Klarna) sind alle da und werden benutzt.
Damit fällt eine naheliegende Erklärung für den Trichter-Verlust (95 Körbe → 44 Kasse →
14 Kauf) weg, und das ist für sich ein nützlicher Null-Befund.
