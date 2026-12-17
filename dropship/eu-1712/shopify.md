# AT + FR in Shopify: zwei Markt-Entwürfe (17.12.2026), alles INAKTIV

Kurz: Für Österreich und Frankreich gibt es je einen eigenen Markt als Entwurf, nach demselben Muster wie der DE-Entwurf in `../de-test-1712/shopify.md`. Es gibt keinen gemeinsamen EU-Markt. Kaufen kann in AT und FR niemand, das zeigt die Storefront-Probe vor und nach dem Bau. CH/LI-Markt, CH-Tarife (4.90, gratis ab 50), LI 14.90, Lieferprofile, Theme, Google-Kanal und die 9 Verkaufskanäle sind unverändert.

## 1. Warum drei Einzelmärkte und kein EU-Markt
| Frage | Einzelmärkte DE / AT / FR (gebaut) | Ein Markt mit Region [DE, AT, FR] (nicht gebaut) |
|---|---|---|
| Start pro Land | Jedes Land wird für sich aktiviert. DE kommt zuerst, AT danach, FR erst nach REP/mandataire (`fr_pflichten.md`). | Mit einem Klick wären alle drei Länder kaufbar. FR ohne Refashion-IDU wäre damit sofort ein Rechtsverstoss. |
| Sortiment | Pro Land ein eigener Katalog: FR ohne Mode, solange REP Textil offen ist, AT nichts unter CHF 25. | Ein Katalog für alle drei. Die FR- und AT-Regeln aus `markt_de_sortiment.py --land` liessen sich nicht abbilden. |
| Preis | Pro Land eine Preisliste: DE +19 %, AT +20 %, FR +20 %. | Eine Preisliste mit einem Aufschlag für alle drei. Bei 19 % verliert man in AT und FR rund 0.8 % Marge. |
| Bestehendes | Der DE-Entwurf bleibt, wie er ist. | Man müsste den DE-Markt umbauen (Regionen ergänzen). |
| Aufwand | 3 Märkte und 3 Kataloge pflegen. | 1 Markt. |

Fazit: Einzelmärkte. Nur so lässt sich jedes Land einzeln starten und jedes Sortiment einzeln regeln. [belegt: Schema `MarketCreateInput` (regionsCondition), `CatalogCreateInput.context.marketIds`, `PriceListCreateInput.catalogId`, wie beim DE-Bau introspektiert]

## 2. Angelegt (IDs, zurückgelesen am 17.12.2026 ~14:55 UTC)
| Objekt | Österreich | Frankreich |
|---|---|---|
| Markt | «Österreich (Entwurf)», Handle `at-entwurf`, `gid://shopify/Market/129895170439` | «Frankreich (Entwurf)», Handle `fr-entwurf`, `gid://shopify/Market/129895235975` |
| Zustand | **DRAFT**, Region nur AT, EUR, `localCurrencies:false`, Rundung an, Kurs fest 1.0723, `INCLUDES_TAXES_IN_PRICE`, Zölle `ADD_DUTIES_AT_CHECKOUT` (Shopify-Vorgabe) | **DRAFT**, Region nur FR, sonst gleich |
| Katalog | «AT-Entwurf Katalog» `gid://shopify/MarketCatalog/228762812807`, **DRAFT** | «FR-Entwurf Katalog» `gid://shopify/MarketCatalog/228763042183`, **DRAFT** |
| Publikation | `gid://shopify/Publication/412398682503`, `defaultState EMPTY`, `autoPublish false`, **0 Produkte** | `gid://shopify/Publication/412398911879`, gleich, **0 Produkte** |
| Preisliste | «AT-Entwurf EUR» `gid://shopify/PriceList/54021489031`, EUR, `PERCENTAGE_INCREASE` 20 %, `compareAtMode ADJUSTED`, 0 Festpreise | «FR-Entwurf EUR» `gid://shopify/PriceList/54021521799`, gleich |

Daneben unverändert: der DE-Entwurf `gid://shopify/Market/129884422535` (DRAFT, +19 %, 0 Produkte), CH `gid://shopify/Market/99383214465` ACTIVE [CH, LI], `shop.enabledPresentmentCurrencies` = [CHF]. Die beiden neuen Katalog-Publikationen tauchen in `publications(first:50)` nicht auf (weiterhin 9 Kanäle). Skripte, die über alle Publikationen veröffentlichen, schieben also keine Ware hinein. [belegt: `sicherung/zustand_nach_bau.json`, `sicherung/kataloge_nachher.json`]

## 3. Beleg: AT und FR können NICHT kaufen, CH/LI unverändert
Storefront-API ohne Token (`eu_storefront_probe.py`), vor dem Bau, nach AT und am Schluss, mit zwei Artikeln (55732479295873 unter CHF 50 und 55728148054401 über CHF 50):
- DE, AT, FR → `localization.country` = CH, Währung CHF, `availableCountries` = [CH, LI], Markt `ch`. Warenkorb: Menge 0, Warnung `MERCHANDISE_OUT_OF_STOCK`, keine Versandoption.
- CH → «Standard» 4.90 (günstiger Artikel) bzw. «Kostenloser Versand» 0.00 (teurer Artikel).
- LI → «Standard Liechtenstein» 14.90 (beide).
- Lieferprofile: `deliveryProfiles_vorher.json` und `deliveryProfiles_nachher.json` sind byte-gleich (`cmp`).
[belegt: `sicherung/probe_vorher*.json`, `probe_nach_at.json`, `probe_nachher_*.json`]

## 4. Preise
- Prozentregel: AT/FR-Preis = CH-Preis × 1.20 × 1.0723 = CH ÷ 0.9326 × 1.20, gerundet nach Shopify-Standard (nicht garantiert auf ,90).
- Auf ,90 kommt man nur mit Festpreisen. Das geht auf dem Grow-Plan (Probe beim DE-Bau). Formel wie in `markt_de_sortiment.eur_preis(chf, land)`: `ceil(CH / 0.9326 × 1.20 − 0.9) + 0.9`. Der Plan rechnet die Spalte `preis_eur` schon so.
- Festpreise wurden nicht angelegt. Sortiment-Tags wurden nicht gesetzt.

## 5. Nicht gebaut, mit Grund (wie DE)
- **Versandzonen AT/FR (EUR 5.90, gratis ab EUR 60).** `MarketCreateInput` hat kein Feld `delivery`. Eine neue Zone im General profile würde die Versandangaben ändern, die die App «Google & YouTube» übernimmt. Der Google-Kanal gehört dem GMC-Schaufenster. Klickweg beim Start wie in `../de-test-1712/shopify.md` §4, nur mit Zone «Österreich» [AT] bzw. «Frankreich» [FR].
- **Rechtstext-Seiten.** Die Entwürfe bleiben Dateien (`recht_at/`, `recht_fr/`). 44 Skripte lesen Shop-Seiten, mehrere schreiben sie um. Die FR-Übersetzung der Richtlinien sehen auch Kundinnen aus der Westschweiz.
- **Sortiment in den Publikationen.** Es gibt keinen `--tags-setzen` für AT/FR. Die Pläne liegen nur als Datei vor (`sortiment_plan_at.tsv`, `sortiment_plan_fr.tsv`).

## 6. Nur der Betreiber
1. Markt aktivieren: Märkte → Österreich (Entwurf) / Frankreich (Entwurf) → aktiv. Erst nach IOSS, GPSR-Vertretung, Verpackungs-Bevollmächtigtem AT bzw. mandataire FR + Refashion/Citeo-IDU, Médiateur (FR), Versandzone, Zahlarten und Widerrufsfunktion.
2. Zahlungen je Markt: Karten, Apple/Google Pay, Klarna, PayPal. TWINT bleibt nur CH.
3. Steuern und Abgaben → EU: dieselbe IOSS-Nummer wie DE (eine Nummer für die ganze EU).

## 7. Rückweg (alles wieder entfernen)
Je Land in dieser Reihenfolge. Danach zurücklesen und `python3 eu_storefront_probe.py` wiederholen.
```graphql
# Österreich
mutation { priceListDelete(id:"gid://shopify/PriceList/54021489031"){ deletedId userErrors{message} } }
mutation { publicationDelete(id:"gid://shopify/Publication/412398682503"){ deletedId userErrors{message} } }
mutation { catalogDelete(id:"gid://shopify/MarketCatalog/228762812807", deleteDependentResources:true){ deletedId userErrors{message} } }
mutation { marketDelete(id:"gid://shopify/Market/129895170439"){ deletedId userErrors{message} } }
# Frankreich
mutation { priceListDelete(id:"gid://shopify/PriceList/54021521799"){ deletedId userErrors{message} } }
mutation { publicationDelete(id:"gid://shopify/Publication/412398911879"){ deletedId userErrors{message} } }
mutation { catalogDelete(id:"gid://shopify/MarketCatalog/228763042183", deleteDependentResources:true){ deletedId userErrors{message} } }
mutation { marketDelete(id:"gid://shopify/Market/129895235975"){ deletedId userErrors{message} } }
```
Taucht AT oder FR je in `availableCountries` auf, sofort `marketDelete` für diesen Markt ausführen. Der Markt ist die einzige Stelle, über die das Land kaufbar werden kann.
