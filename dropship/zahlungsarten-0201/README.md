# TWINT fehlt im Shop — gemessen 2.1.2027

**Nichts geändert.** Zahlungsarten kann nur der Besitzer im Shopify-Admin schalten.

## Warum überhaupt gesucht
Der grösste gemessene Verlust steckt **nach** dem Warenkorb: 95 Körbe → 44 erreichen die
Kasse → 14 kaufen. In der Schweiz hängt der letzte Schritt oft an der Zahlungsart.

## GEMESSEN (nur lesend)
| | |
|---|---|
| Währung des Shops | **CHF** |
| Zahlungsanbieter | **Shopify Payments** (alle 52 Bestellungen seit 1.10.) |
| Digitale Wallets | `SHOPIFY_PAY`, `APPLE_PAY`, `GOOGLE_PAY` |
| Zahlungsmittel in 60 Vorgängen | 27× `card`, 33× ohne Angabe, **0× TWINT** |
| Abgebrochene Kassen seit 1.10. | **56**, davon **41 mit Rechnungsadresse: CHF 1 965** |
| davon aus der Schweiz | **37** |

«Mit Rechnungsadresse» heisst: Diese Leute haben die Kasse fast durchlaufen und sind an oder
kurz vor der Zahlung abgesprungen.

## 🚨 Der Befund, mit seiner Einschränkung
**In 52 Bestellungen wurde kein einziges Mal mit TWINT bezahlt.** Bei einem Schweizer Shop
mit Schweizer Kundschaft ist das ein starkes Indiz, dass TWINT an der Kasse gar nicht
angeboten wird.
**Sicher ist es nicht:** Die Admin-API weist lokale Zahlungsmethoden nirgends aus
(`supportedDigitalWallets` führt TWINT nicht, weil es keine Wallet ist), und der Checkout
ist von unserer IP nicht erreichbar (Cloudflare drosselt uns dauerhaft). Der Beweis wäre ein
Blick in den Admin oder ein Testkauf — beides Sache des Besitzers.

## Die Voraussetzungen sind alle erfüllt
Laut Shopify-Hilfe (`help.shopify.com/de/manual/payments/shopify-payments/local-payment-methods/twint`,
gelesen 2.1.2027) braucht TWINT: Shopify Payments eingerichtet · Konto in der Schweiz oder
einem unterstützten EU-Land · zulässiger Geschäftstyp · **Preise in CHF** · physische Ware
in die Schweiz lieferbar · Schweizer MWST an der Kasse. **Das trifft alles zu.**
Die Hilfe hält ausdrücklich fest: **TWINT ist keine Voreinstellung und muss eingeschaltet
werden.** Einschränkungen: Kundschaft muss in der Schweiz sein und CHF wählen; Abo-Produkte
gehen nicht (hat der Shop nicht); keine Zusatz-App und keine Extragebühr über Shopify
Payments.

## Der Weg (drei Klicks, nur der Besitzer)
Shopify-Admin → **Einstellungen → Zahlungen** → bei Shopify Payments auf **Verwalten** →
**Weitere Aktionen → Zahlungsmethoden verwalten** → Abschnitt **Lokale Zahlungsmethoden** →
neben **TWINT** auf **Aktivieren**.
Danach in einem privaten Fenster prüfen: Artikel in den Warenkorb, Schweiz und CHF wählen,
ob TWINT erscheint.

## Was das wert sein kann, und was nicht
TWINT hat in der Schweiz über 6 Millionen Nutzer. Ob die 41 Abbrüche daran lagen, ist
**ungemessen** — es kann auch am Preis, an der Lieferzeit oder an gar nichts liegen. Messbar
wird es erst danach: Wenn TWINT an ist, sollten Zahlungen mit TWINT in den Transaktionen
auftauchen und die Abbruchquote an der Kasse sinken. Vorher ist jede Zahl dazu geraten.
