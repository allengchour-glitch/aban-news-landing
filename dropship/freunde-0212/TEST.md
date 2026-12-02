# Warenkorb-Test FREUND5 (02.12.2026, Storefront-cartCreate, keine Bestellung, keine Zahlung)

| Fall | Beschreibung | Zwischensumme | Rabatt | Versand | Total mit Code | Total ohne Code | Urteil | Codes |
|---|---|---|---|---|---|---|---|---|
| A | ein Artikel CHF 39.90 | 39.90 | 5.00 | 7.0 | 41.90 | 46.90 | ok | [('FREUND5', True)] |
| B | ENTSCHEIDUNGSFALL: ein Artikel CHF 54.90 (Gratisversand-Schwelle 50) | 54.90 | 5.00 | 7.0 | 56.90 | 54.90 | TEURER | [('FREUND5', True)] |
| C | ein Artikel CHF 69.90 | 69.90 | 5.00 | 0.0 | 64.90 | 69.90 | ok | [('FREUND5', True)] |
| D | drei Stück Fall A (Mengenrabatt ab 3 Stück) | 119.70 | 5.00 | 0.0 | 114.70 | 119.70 | ok | [('FREUND5', True)] |
| E | Geschenkkarte CHF 50: der Code darf nichts abziehen | 50.00 | 0.00 | None | 50.00 | 50.00 | ok | [('FREUND5', False)] |
| F | Fall A mit beiden Codes: nie beide | 39.90 | 5.00 | 7.0 | 41.90 | 46.90 | ok | [('WELCOME10', False), ('FREUND5', True)] |

Bestanden (in keinem Fall teurer mit Code, Geschenkkarte ohne Abzug): NEIN

Fall B: Versand mit Code 7.0 gegen ohne Code 0.0 → RÜCKFALL: Mindestwert 55
