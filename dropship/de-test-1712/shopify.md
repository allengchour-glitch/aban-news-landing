# DE-Test: Bau in Shopify (17.12.2026), alles INAKTIV

Kurz: Markt, Katalog, leere Publikation und EUR-Preisliste sind angelegt, alle als Entwurf. Deutschland kann weiterhin nicht kaufen (Storefront-Probe vor und nach dem Bau). CH/LI-Markt, CH-Tarife (4.90 / gratis ab 50), LI 14.90, Theme, Google-Kanal und Publikationen sind unverändert. Versandzone DE und Rechtstext-Seiten wurden bewusst NICHT angelegt (Gründe unten).

## 1. Angelegt (IDs)
| Objekt | ID | Zustand (zurückgelesen) |
|---|---|---|
| Markt «Deutschland (Test)», Handle `de-test` | `gid://shopify/Market/129884422535` | **DRAFT**, Region nur DE, Basiswährung EUR, `localCurrencies:false`, Rundung an, Kurs fest 1.0723 (= 1 ÷ 0.9326), Preise inkl. MWST (`INCLUDES_TAXES_IN_PRICE`), Zoll `ADD_DUTIES_AT_CHECKOUT` (Shopify-Vorgabe, nicht gesetzt) |
| Katalog «DE-Test Katalog» | `gid://shopify/MarketCatalog/228744364423` | **DRAFT**, nur am DE-Markt |
| Publikation des Katalogs | `gid://shopify/Publication/412380397959` | `defaultState: EMPTY`, `autoPublish: false`, **0 Produkte** |
| Preisliste «DE-Test EUR» | `gid://shopify/PriceList/54021292423` | EUR, `PERCENTAGE_INCREASE` 19 %, `compareAtMode: ADJUSTED`, 0 Festpreise |

Sicherungen und Belege in `sicherung/`: `markets_vor_bau.json`, `kataloge_preislisten_vor_bau.json` (vorher: 0 Markt-Kataloge, 0 Preislisten), `probe_vorher.json`, `markt_de_anlegen.json`, `katalog_publikation_preisliste_anlegen.json`, `festpreis_probe.json`, `admin_nachher.json`, `probe_nachher.json`.

## 2. Beleg: DE kann NICHT kaufen, CH/LI unverändert
Storefront-API ohne Token, vor dem Bau, direkt nach `marketCreate` und am Schluss:
- `@inContext(country: DE)` → Land CH, Währung CHF, `availableCountries` = [CH, LI]. Der DE-Markt erscheint nicht.
- `cartCreate` mit DE und DE-Adresse → Menge 0, Warnung `MERCHANDISE_OUT_OF_STOCK`, Summe 0, **keine Versandoption** (für einen Artikel zu CHF 24.90 und einen zu CHF 199.90).
- CH: CHF 24.90 → «Standard» **4.90**; CHF 199.90 → «Kostenloser Versand» 0.00.
- LI: «Standard Liechtenstein» **14.90** (beide Körbe).
- Admin: CH-Markt `ACTIVE` [CH, LI] wie vorher; `shop.enabledPresentmentCurrencies` weiterhin nur CHF; General profile Domestic (4.90 bis 49.99 / gratis ab 50 aktiv, zwei inaktive ≥45-Methoden wie vorher), International CHF 15, Liechtenstein 14.90 = identisch mit `deliveryProfiles_alle_vorher.json`.
- Die Katalog-Publikation taucht in `publications(first:…)` **nicht** auf (9 Kanäle wie vorher). Die Skripte, die über alle Publikationen veröffentlichen (`publish_guard.mjs`, `cj_gaps_import.mjs`, `create_pod_line.mjs` u. a.), schieben also keine Ware hinein.

## 3. Preise
- Prozentregel: CH-Preis × 1.19 × 1.0723 = CH ÷ 0.9326 × 1.19. Shopify-Standardrundung, die Endung ,90 ist **nicht** garantiert.
- **Festpreise gehen auf dem Grow-Plan.** Probe mit einem Produkt (Tech Hero Geschenkbox, CHF 199.90): rechnerisch EUR 255.07 → Festpreis EUR 255.90 per `priceListFixedPricesByProductUpdate` angelegt, zurückgelesen und sofort wieder gelöscht. Die Preisliste hat jetzt 0 Festpreise.
- Formel für ,90: `ceil(CH / 0.9326 * 1.19 - 0.9) + 0.9`. Festpreise laufen nicht mit, wenn sich der CH-Preis ändert, dafür braucht es später einen Nachzieh-Wächter.
- Sortiment: Tag `markt-de-test` trägt heute **0 Produkte**. Dieser Lauf setzt keine Tags. Nach Trockenlauf und Tagging so in die Publikation (Pakete zu 250):
  `publicationUpdate(id:"gid://shopify/Publication/412380397959", input:{publicationsToAdd:[…Produkt-IDs…]})`, danach Produktzahl zurücklesen.

## 4. Nicht gebaut, mit Grund
**Versand DE (EUR 5.90, gratis ab EUR 60).**
- `MarketCreateInput` hat in dieser API-Version kein Feld `delivery` (Introspektion: name, handle, conditions, catalogs, status, webPresences, currencySettings, priceInclusions). Ein marktinterner Versand per API ist also nicht möglich.
- Eine eigene Zone [DE] im General profile wäre technisch möglich und ohne aktiven Markt für den Checkout wirkungslos (DE steht heute schon in «International» und kann nicht kaufen). Sie würde aber die Versandangaben ändern, die die App «Google & YouTube» automatisch aus Shopify übernimmt (DE war laut Scorecard 30.09. noch Feed-Land). Der Google-Kanal gehört dem GMC-Schaufenster und bleibt unverändert, darum ist die Zone nicht angelegt.
- Klickweg, wenn der Betreiber startet: Admin → Einstellungen → Versand und Zustellung → General profile → «Zone erstellen» «Deutschland» [DE] → Tarif «Standard» CHF 5.50, Bedingung Bestellwert bis 55.95; Tarif «Kostenloser Versand» CHF 0 ab 55.96. CH, LI und International nicht anfassen. Alternativ: Admin → Märkte → Deutschland (Test) → Versand, falls dort ein marktinterner Tarif in EUR angeboten wird (5.90 / gratis ab 60). Vorher den Merchant-Feed abstimmen.

**Rechtstext-Seiten.** Sie bleiben nur Dateien in `recht/`. Gründe: 44 Skripte lesen Shop-Seiten, und mehrere schreiben sie um (z. B. `faq_seiten_wahrheit.py`, `gratis_text_nach_rabatt_seiten.py`, `liechtenstein_raus.py`). Unveröffentlichte Seiten mit EUR-Versand und «keine Kosten an der Tür» würden Fehlalarme oder automatische «Reparaturen» auslösen. Dazu kommt: `agb_versand_zusatz_de.md` darf ohne IOSS nicht online.

## 5. Nur der Betreiber (Admin)
1. Markt aktivieren: Märkte → Deutschland (Test) → Status aktiv. Erst nach IOSS, GPSR-Vertretung, LUCID, Sortiment, Versandzone, Zahlarten und Widerrufsbutton.
2. Einstellungen → Zahlungen → je Markt: DE mit Karten, Apple/Google Pay, Klarna und PayPal; TWINT nur CH.
3. Einstellungen → Steuern und Abgaben → Deutschland/EU: IOSS-Nummer eintragen. «Zölle und Einfuhrabgaben» bleiben aus (EUR 3 + 2 sind im Preis).
4. Rundung: Märkte → Deutschland (Test) → Produkte und Preise. Nur Shopify-Standardrundung; eine exakte ,90-Endung geht nur über Festpreise (s. §3).

## 6. Rückweg (alles wieder entfernen)
Reihenfolge, je danach zurücklesen und Storefront-Probe wiederholen:
```graphql
mutation { priceListDelete(id:"gid://shopify/PriceList/54021292423"){ deletedId userErrors{message} } }
mutation { publicationDelete(id:"gid://shopify/Publication/412380397959"){ deletedId userErrors{message} } }
mutation { catalogDelete(id:"gid://shopify/MarketCatalog/228744364423", deleteDependentResources:true){ deletedId userErrors{message} } }
mutation { marketDelete(id:"gid://shopify/Market/129884422535"){ deletedId userErrors{message} } }
```
Sollte DE je in `availableCountries` auftauchen, sofort `marketDelete` ausführen. Der Markt ist die einzige Stelle, über die DE kaufbar werden kann.
- Probe-Werkzeug: `de_storefront_probe.py` (gleiche Abfragen wie in §2).
