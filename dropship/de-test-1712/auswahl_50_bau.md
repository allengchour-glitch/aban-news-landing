# DE-Test: Bau der 50 Produkte (17.12.2026, 15:48 UTC)

Anlass: Der Betreiber hat Verpackung DE (Eldris LUCID) und die EU-Verantwortliche Person (Eldris GPSR, Tarif «bis 50 SKUs») bezahlt. Deutschland startet darum mit höchstens 50 Produkten aus `auswahl_50.tsv`.
Werkzeug: `auswahl_50_bau.py` (Trockenlauf ohne `SCHARF=1`).

## Ergebnis (zurückgelesen)
| Schritt | Soll | Ist |
|---|---|---|
| Tag `markt-de-test` (tagsAdd, nur dieser Tag) | 50 Produkte, sonst niemand | 50 direkt an den Produkten gelesen; Suche `tag:markt-de-test` = 50, 0 fremde. Direkt nach dem Schreiben zeigte die Suche 39 (Suchindex hinkt nach), 30 s später 50. |
| Katalog-Publikation `412380397959` (publishablesToAdd) | 50 | 50 (`publishedOnPublication` je Produkt), Katalog `228744364423` weiterhin **DRAFT**, `autoPublish:false` |
| Festpreise Preisliste `54021292423` (priceListFixedPricesAdd, 3 Pakete) | 613 Varianten | 613, **0 Abweichungen** zum Soll; EUR 28.90–80.90 |
| compareAtPrice | nur wo CH einen hat | 0. Keine der 613 Varianten hat in CH einen Vergleichspreis. |
| Markt `de-test` | DRAFT, enabled false | DRAFT, enabled false |
| Wächter `markt_de_sortiment.py --wache` | still | «ok 50 getaggt, alle regelkonform» (Exit 0) |

Preisregel je Variante: `EUR = ceil(CH ÷ 0.9326 × 1.19 − 0.9) + 0.9` (`markt_de_sortiment.eur_preis`). Beispiel: CHF 39.90 → EUR 51.90.

## Storefront-Probe: DE weiterhin NICHT kaufbar
`de_storefront_probe.py` vor und nach dem Bau, nachher auch mit einer Variante aus den 50 (`ProductVariant/55747875897729`):
- `@inContext(country: DE)` → Land CH, CHF, `availableCountries` = [CH, LI]. Der DE-Markt erscheint nicht.
- Warenkorb DE (Berliner Adresse) → Menge 0, `MERCHANDISE_OUT_OF_STOCK`, Summe 0, keine Versandoption.
- Warenkorb CH unverändert: CHF 39.90 → «Standard» 4.90; CHF 199.90 → «Kostenloser Versand» 0.00.

Nicht angefasst: CH/LI-Markt, CH-Preise, Versandprofile, Theme, Google-Kanal und die übrigen Publikationen. An den Produkten kam nur der Tag dazu.

## Offen (vor dem Live-Schalten)
- **SKU-Zählung Eldris:** Die 50 Produkte haben **613 Varianten**. Zählt Eldris GPSR jede Variante als SKU, reicht «bis 50 SKUs» nicht. Das muss Eldris schriftlich bestätigen. Sonst müssen Varianten aus dem DE-Katalog raus. Festpreise lassen sich je Variante löschen. Die Sichtbarkeit hängt aber am Produkt.
- CJ-Linie + Lagerstand für 36 der 50 ungeprüft (`freightCalculate` + `queryByVid` nach Punkte-Reset).
- Festpreise laufen **nicht** mit, wenn sich ein CH-Preis ändert. Bis zum Start braucht es einen Nachzieh-Wächter.
- Markt aktivieren, IOSS, Versandzone DE und Zahlarten bleiben Betreiber-Schritte (`shopify.md` §5).

## Sicherungen (`sicherung/`)
- `auswahl50_vorher_20261217T154827Z.json`: Tags, Status, Varianten und Preise der 50, Tag-Träger (0), Festpreise (0), Publikationsstand (0) und Marktzustand vor dem Schreiben. Dazu der Trockenlauf von 15:47.
- `auswahl50_soll_preise_*.json`: Soll-EUR je Variante.
- `auswahl50_schreiblog_20261217T154827Z.json`: userErrors je Mutation (alle leer).
- `auswahl50_nachher_20261217T154827Z.json`: Zurücklesen.
- `auswahl50_probe_vorher.json`, `auswahl50_probe_nachher.json`, `auswahl50_probe_nachher_std.json`: Storefront-Proben.

## Rückweg
Reihenfolge, danach zurücklesen und `de_storefront_probe.py` wiederholen. Die IDs stehen in der Vorher-Sicherung.
```python
# in automation/: from kaufwille_zeile import gql ; ids = 50 Produkt-IDs, vids = 613 Varianten-IDs aus auswahl50_vorher_*.json
# 1 Festpreise weg (Pakete ≤250)
gql('mutation($v:[ID!]!){priceListFixedPricesDelete(priceListId:"gid://shopify/PriceList/54021292423",variantIds:$v){userErrors{message}}}', {"v": vids[i:i+250]})
# 2 aus der Katalog-Publikation
gql('mutation($i:[ID!]!){publicationUpdate(id:"gid://shopify/Publication/412380397959",input:{publishablesToRemove:$i}){userErrors{message}}}', {"i": ids})
# 3 Tag weg (je Produkt)
gql('mutation($id:ID!){tagsRemove(id:$id,tags:["markt-de-test"]){userErrors{message}}}', {"id": pid})
```
Ganz zurück auf null (Markt, Katalog, Preisliste löschen): `shopify.md` §6.

## Prüfer (unabhängig, 17.12.2026 ~16:10 UTC, nur gelesen, nichts geschrieben)
| Prüfung | Ergebnis |
|---|---|
| Tag `markt-de-test` | Suche über alle Seiten: **50**, identisch mit `auswahl_50.tsv` (0 fremd, 0 fehlend), alle ACTIVE |
| Publikation `412380397959` | 50 Produkte, **dieselbe Menge** wie die TSV; Katalog `228744364423` DRAFT, `autoPublish:false` |
| Festpreise `54021292423` | `fixedPricesCount` 613 EUR = alle 613 Varianten der 50, 0 fremde, **0 Abweichungen** zur Formel, kein compareAtPrice. 5 Stichproben von Hand: CHF 34.90 → 43.632 → 44 → **44.90** (Liste 44.90); 25.90 → 33.90 ✓; 34.90 → 44.90 ✓; 29.90 → 37.252 → **38.90** ✓; 44.90 → 56.393 → **57.90** ✓ |
| Ware (Titel, Gewicht, Gruppe) | 25 Mode, 12 Schmuck, 7 Accessoires, 6 Uhren. Gewicht erste Variante 12–445 g, nichts Schweres. Elektro-/Akku-Suchmuster trifft nur «Lederarmband» (Fehltreffer) und die 6 Uhren; alle 6 sind Automatik/mechanisch, Beschreibungen sagen «ohne Batterie» / «keine Batterie» / «kein Batteriewechsel». Keine Batterie, kein Elektro. |
| DE nicht kaufbar | Markt `de-test` DRAFT, enabled false (fr/at-Entwurf ebenso). Storefront-Probe mit Variante aus den 50 (`55747919446401`): DE → Land CH/CHF, `availableCountries` [CH, LI], DE-Warenkorb `MERCHANDISE_OUT_OF_STOCK` |
| CH unverändert | Markt `ch` ACTIVE; CH-Preise aller 613 Varianten = Vorher-Sicherung (0 Abweichungen); Warenkorb CH 39.80 → «Standard» **4.90**, 199.90 → «Kostenloser Versand» 0.00 |

Urteil: **bestätigt**, kein Fehler gefunden, nichts korrigiert. Offen bleiben die drei Punkte oben (Eldris zählt 613 Varianten oder 50 Produkte? · CJ-Linie/Lager für 36 · kein Nachzieh-Wächter für Festpreise).
