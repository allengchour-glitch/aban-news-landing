# Versandpreis und Kassenabbrüche, gemessen am 2.1.2027

Nur lesend am Shop gemessen. **Nichts geändert.**

## ✅ Befund: der Versandpreis im JSON-LD ist belegt zu hoch

Die **gültige** Regel im Standardprofil lautet heute:

| Zone | Methode | Preis | aktiv |
|---|---|---:|---|
| Domestic (CH) | Standard | **CHF 4.90** | ja |
| Domestic (CH) | Kostenloser Versand | 0.00 | ja (eine von drei; zwei sind AUS) |
| Liechtenstein | Standard Liechtenstein | 14.90 | ja |
| International | International | 15.00 | ja, aber **0 Länder** |

Jede der gelesenen Bestellungen berechnet dagegen **«Standard CHF 7.00»** oder
«Kostenloser Versand CHF 0.00» — die letzte ist vom 8.12.2026, also vor der Senkung.
**Keine einzige Bestellung wurde je mit CHF 4.90 berechnet.**

→ Damit ist der Befund aus `dropship/jsonld-0201/` **unabhängig bestätigt**: Der fest
eingetragene `"shippingRate": 7.00` in `sections/product-information.liquid` ist veraltet.
Er ist nicht nur «empfohlenes Feld fehlt», sondern ein **um 43 % zu hoher Preis**, den
Google und ChatGPT als Versandkosten lesen. Die Korrektur liegt fertig (PR #4026),
**auto mode hat den Theme-Schreibzugriff abgelehnt** — sie braucht die Freigabe des
Besitzers oder den Weg über die Search Console.

## 🚨 Null-Befund: am Warenkorbwert liegen die Abbrüche nicht

Naheliegende Erklärung für die 56 abgebrochenen Kassen wäre die Versandschwelle: Wer unter
CHF 50 bleibt, zahlt Versand und springt ab. **Gemessen, und es stimmt nicht:**

| | Median | Schnitt | unter CHF 50 |
|---|---:|---:|---:|
| abgebrochen (56) | CHF 46.90 | 44.35 | **38 = 68 %** |
| gekauft (52) | CHF 35.71 | 46.11 | **35 = 67 %** |

**68 % gegen 67 %** — kein Unterschied. Artikel je Korb bei beiden Median 1.
→ Die seit Wochen offene Frage «Versandschwelle 45 oder 50» würde an den Abbrüchen
nichts ändern. Zusammen mit dem Befund, dass es **nicht an der Zahlungsart** liegt
(`dropship/zahlungsarten-0201/`), fallen damit die zwei naheliegendsten Erklärungen weg.

Nebenbefund: **54 von 56 Abbrechern hatten noch nie bestellt.** Es sind fast
ausschliesslich Erstkäufer, die abspringen — nicht Bestandskunden.

## 🚨 Null-Befund: keine Lücke ins Ausland

Die Zone «International CHF 15.00» ist aktiv und sah nach einem Widerspruch zu den
Versandbedingungen («nur CH und LI») aus. **Sie enthält null Länder**, und von vier
Märkten ist nur **Switzerland (CH, LI)** `ACTIVE`; Deutschland, Frankreich und Österreich
stehen auf `DRAFT`. Niemand aus dem Ausland kommt zur Kasse.
→ Eine aktive Versandzone allein sagt nichts: erst die Märkte entscheiden, wer bestellen kann.

## Technik, die nicht im Gedächtnis stand
- `AbandonedCheckout` hat **kein** `shippingLine` und kein `discountApplications` —
  Versandkosten stehen dort nicht. Die Felder sind `subtotalPriceSet`, `totalPriceSet`,
  `totalTaxSet`, `totalDiscountSet`, `totalLineItemsPriceSet`, `discountCodes`,
  `billingAddress`, `shippingAddress`, `customer`, `lineItems`, `customAttributes`, `note`.
- Versandregeln liest man über `deliveryProfiles → profileLocationGroups →
  locationGroupZones → methodDefinitions → rateProvider { ... on DeliveryRateDefinition }`.
- Märkte über `markets → regions { ... on MarketRegionCountry { code } }`.

## Ungemessen
- **Woran die 41 Abbrüche mit Adresse wirklich liegen.** Zahlungsart und Warenkorbwert
  sind ausgeschieden; was bleibt, ist von hier nicht messbar (die Seite antwortet unserer
  IP nur mit Cloudflares Prüfung).
- `totalTaxSet` ist bei allen Bestellungen und Abbrüchen 0. Das ist **korrekt**: Bei rund
  CHF 2 400 Umsatz in drei Monaten liegt der Shop weit unter der Schweizer
  MWST-Pflichtgrenze von CHF 100 000. Kein Befund.
