# DE-Test: Erkundung Shopify (nur gelesen, 17.12.2026)

Nichts geändert. Sicherungen des Ist-Zustands: `sicherung/markets_shop_vorher.json`, `sicherung/deliveryProfiles_alle_vorher.json` (56 Profile, inkl. Methoden).

## 1. Ist-Zustand (gemessen)
- Plan: `shop.plan.displayName` = «Shopify» (= Grow), kein Plus.
- **Genau 1 Markt:** «Switzerland» (`gid://shopify/Market/99383214465`, Handle `ch`, ACTIVE, Typ REGION, Länder CH + LI). Kein «International»-Markt, kein Entwurf. Keine Kataloge (`catalogs(type:MARKET)` leer), keine Preislisten.
- `shop.enabledPresentmentCurrencies` = nur CHF. `shop.taxesIncluded` = true. Shopify Payments aktiv (Land CH, Währung CHF).
- `shop.shipsToCountries` listet ~230 Länder inkl. DE — das kommt nur aus der Versandzone «International» (Rest der Welt) im General-Profil, **nicht** aus einem Markt.
- **Beleg, dass DE heute NICHT kaufen kann** (Storefront-API ohne Token, 17.12.):
  - `@inContext(country: DE) localization` → `availableCountries` = [CH, LI]; Kontext fällt auf CH/CHF zurück.
  - `cartCreate` mit `buyerIdentity.countryCode: DE` + DE-Lieferadresse → Artikel wird auf Menge 0 gesetzt («ausverkauft»), Summe 0, **keine Versandoptionen**. Gleicher Artikel mit CH → CHF 199.90, Option «Kostenloser Versand».
  - (Admin-Feld `marketByGeography(DE)` liefert «Switzerland» — das ist die veraltete Primärmarkt-Rückfalllogik des abgekündigten Felds, kein Kaufbeleg.)
- Folge: **Kaufbar ist ein Land nur, wenn es in einem AKTIVEN Markt steht.** Versandzonen allein öffnen nichts.

## 2. Versandprofile (relevant)
| Profil | Zonen |
|---|---|
| General profile (Standard, Grossteil der Ware) | Domestic [CH] 4.90 bis 49.99 / gratis ab 50 · **International [Rest der Welt] CHF 15.00** · Liechtenstein [LI] 14.90 |
| CH-Lager | Schweiz (CH-Lager) [CH], Liechtenstein (CH-Lager) [LI] — alles 0.00 |
| Druck auf Bestellung | Schweiz (Druck) [CH], Liechtenstein (Druck) [LI] — 0.00 / gratis |
| Zendrop | [CH] Free |
| Printful ×3, Gelato ×~45 (App-Profile) | eigene DE-/EU-/Welt-Zonen der Apps — nicht anfassen |

- DE fällt heute im General-Profil in «International» (CHF 15) — wirkungslos, solange kein Markt DE enthält.
- **Platz für «Deutschland» EUR 5.90 / gratis ab EUR 60:** neue Zone [DE] im **General profile** (gleiche Location-Group `gid://shopify/DeliveryLocationGroup/134126436737`). Eine eigene DE-Zone nimmt DE automatisch aus «International» heraus; CH-/LI-Zonen bleiben unberührt (`deliveryProfileUpdate` mit `locationGroupsToUpdate[].zonesToCreate`, keine `zonesToUpdate` auf CH/LI). CH-Lager- und Druck-Profil bekommen **keine** DE-Zone → deren Ware ist für DE dann automatisch nicht lieferbar (gewollt: CH-Lager/Druck nicht für DE).
- Zonenpreise sind in der Shop-Währung CHF hinterlegt (Profil-Methoden); Umrechnung in EUR übernimmt Shopify im Markt. Für exakt EUR 5.90 / ab EUR 60 gibt es zwei Wege:
  a) **Markt-eigener Versand** (`marketCreate.input.delivery.shipping` mit `flatRate{currency:EUR, price 5.90, freeDeliveryMinimumValue 60 EUR}`) — im Schema vorhanden; ob der Shop das Feature hat, zeigt erst ein Versuch (`ShopFeatures` nennt kein lesbares Flag dafür, das Feld `marketDrivenShipping` gibt es in dieser API-Version nicht).
  b) Zone im General-Profil mit CHF-Beträgen (5.90 EUR ≈ CHF 5.50; Schwelle EUR 60 ≈ CHF 55.96 als `TOTAL_PRICE ≥`-Bedingung). Rundungsabweichung möglich.
- Wirkung ohne aktiven Markt: **keine** (Beleg §1 — DE steht heute in einer Zone und kann trotzdem nicht kaufen).

## 3. Markt als Entwurf — was per API geht
| Punkt | API | Bemerkung |
|---|---|---|
| Markt «Deutschland» anlegen, **inaktiv** | ✅ `marketCreate(input:{name, handle:"de", status:DRAFT, conditions:{regionsCondition:{regions:[{countryCode:DE}]}}})` | `MarketStatus` = ACTIVE/DRAFT. DRAFT = für Käufer nicht wirksam. Nach Anlegen mit Storefront-Probe (`availableCountries`) beweisen, dass DE NICHT erscheint. |
| Währung EUR | ✅ `currencySettings:{baseCurrency:EUR, localCurrencies:false, baseCurrencyManualRate:…, roundingEnabled:…}` | EUR braucht Shopify Payments (aktiv). Fester Kurs möglich: 1 CHF = 1/0.9326 = **1.0723 EUR**. |
| MWST im Preis | ✅ `priceInclusions:{taxPricingStrategy:INCLUDES_TAXES_IN_PRICE}` | DE 19 % — Steuerabrechnung (IOSS-Nummer / Registrierung) nur im Admin unter Steuern und Abgaben, NICHT bauen (Registrierung = Betreiber). |
| Zoll/DDP | Feld vorhanden: `priceInclusions.dutiesPricingStrategy` (ADD_DUTIES_AT_CHECKOUT / INCLUDE_DUTIES_IN_PRICE) | Ob «Zölle und Einfuhrabgaben» auf dem Grow-Plan einschaltbar sind, ist nur im Admin sichtbar; Shopify erhebt sie nur mit Shopify Payments. Für den Test **nicht setzen** — EUR 3+2 sind in der Preisregel schon einkalkuliert. |
| Teilsortiment | ✅ `catalogCreate(input:{title, status:DRAFT/ACTIVE, context:{marketIds:[…]}})` + `publicationCreate(catalogId, defaultState:EMPTY)` + `publicationUpdate(publicationsToAdd/Remove)` | Ohne Publikation am Katalog gilt der Sales-Channel = ALLES. Also Publikation mit `defaultState: EMPTY` anlegen, dann nur die freigegebenen Produkte hinein. |
| Preise ×1.19 | ✅ `priceListCreate(input:{name, currency:EUR, catalogId, parent:{adjustment:{type:PERCENTAGE_INCREASE, value:19}, settings:{compareAtMode:ADJUSTED}}})` | Prozent wirkt auf den CHF-Grundpreis, danach Kurs + Rundung (Doku «catalogs-different-markets»). Mit Kurs 1.0723 ergibt das exakt CH ÷ 0.9326 × 1.19. |
| Rundung auf ,90 | ⚠️ nur Shopify-Standardrundung (`roundingEnabled`, Regel je Währung fest, nicht frei wählbar) | Exakte ,90-Endung nur über **feste Preise je Produkt**: `priceListFixedPricesByProductUpdate` / `priceListFixedPricesAdd`. Feste Preise umgehen Kurs + Rundung (Doku). Ob feste Preise auf «Shopify»/Grow erlaubt sind: per Probe mit EINEM Produkt testen; bei Fehler bleibt die Prozent-Regel. |
| Zahlarten je Markt | ❌ nur Admin (Einstellungen → Zahlungen → «Märkte verwalten») | |
| Rechtstexte DE | Seiten nur `isPublished:false` (separat). Shop-Policies gelten shopweit → NICHT überschreiben. |

## 4. Zahlarten für EUR/DE
- **Shopify Payments** (aktiv, CH-Konto): Karten, Apple Pay, Google Pay in EUR möglich, sobald EUR im DE-Markt; Auszahlung in CHF mit Umrechnungsgebühr (Betreiber-Kosten, im Admin sichtbar).
- **Klarna**: für DE verfügbar (Rechnung/Ratenzahlung ist in DE erwartet); Freischaltung je Land im Admin, evtl. Klarna-Prüfung.
- **PayPal**: EUR unterstützt; PayPal-Konto im Shop prüfen (Admin).
- **TWINT**: nur CH/CHF — im DE-Markt nicht anbieten.
- Kein Zahlweg per API änderbar; nichts davon in diesem Lauf.

## 5. Harte Sicherung «DE bleibt zu»
1. Markt nur `status: DRAFT`, nie `marketUpdate(status:ACTIVE)` ohne Betreiber-Wort.
2. Katalog/Preisliste hängen am DRAFT-Markt → wirken nicht.
3. Nach jedem Schritt Storefront-Probe: `localization.availableCountries` muss [CH, LI] bleiben; `cartCreate` mit DE muss weiter 0 Versandoptionen liefern.
4. CH-Probe gleich danach: CH-Warenkorb unverändert (Preis CHF, 4.90/gratis ab 50).
