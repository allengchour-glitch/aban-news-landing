# Warenkorb: richtiger Betrag bis zum Gratisversand (27.12.2026)

**Stand: gebaut und in einer Kopie des Shop-Designs geprüft, im echten Design NICHT eingespielt.** Das braucht ein direktes Ja des Besitzers im Claude-Chat (ein weitergereichtes Ja reicht nicht).

## Fehler (gemessen 27.12., 12:44 UTC)
Korb Wickel-Set 22.90 + Lampe 21.90 = CHF 44.80. Leiste, Zeile und Reihe zeigten «noch CHF 14.03», bis CHF 50 fehlen 5.20. Ursache: Die drei Stellen rechneten einen Rabatt von 10 bzw. 15 % auf den ganzen Korb voraus. So einen Rabatt gibt es seit Ende Oktober nicht mehr, der Mengenrabatt gilt nur für einzelne Artikel.

## Änderung
| Datei | vorher | nachher |
| --- | --- | --- |
| `layout/theme.liquid` (Leiste) | 58.83 bzw. 55.56 minus Warenwert | 50 minus Betrag nach Rabatt; Balken höchstens 99 %, solange etwas fehlt |
| `snippets/cart-summary.liquid` (Zeile) | gleiche alte Rechnung | gleiche neue Rechnung |
| `snippets/lx-warenkorb-ergaenzung.liquid` (Reihe) | «Für CHF 14.03 mehr gratis liefern» | «Mit einem dieser Artikel liefern wir gratis» oder «Kleine Artikel zum Dazulegen» |
| `layout/theme.liquid` (Suche) | alle französischen Artikel, Kategorien und Ratgeber für Google gesperrt | frei, wenn das Metafeld `luxestyle.fr_fertig` = `ja` steht |

Schwelle, Versandpreis, Rabatte, Kasse und Sprachen bleiben gleich. Die Marken der bestehenden Wächter bleiben im Code.

## Geprüft
- `patch_test.mjs`: 90 Prüfungen (mit `LIQUIDJS`), 19 von 19 eingebauten Fehlern erkannt.
- Kopie des Designs, Handy, Deutsch: 44.80 → 5.20 (Balken 89 %), 49.90 → 0.10 (99 %), 47.32 nach Rabatt → 2.68, 29.90 → 20.10, 22.90 → 27.10.
- **Ungemessen:** Französisch, Schweizer Lager, Geschenkkarte und «ab CHF 50» im echten Shop (nur im Test); der Shop sperrte die Messung zeitweise.

## Einspielen (nach dem Ja)
```
export SHOPIFY_SHOP=au3j0y-hq.myshopify.com
node dropship/warenkorb-2712/apply.mjs                    # Trockenlauf
LIVE=1 node dropship/warenkorb-2712/apply.mjs             # schreiben und zurücklesen
ZURUECK=1 LIVE=1 node dropship/warenkorb-2712/apply.mjs   # alter Stand
```
Danach im Warenkorb Deutsch und Französisch nachsehen. Die Kopie «LuxeStyle – Warenkorb-Test 27.12.2026» kann danach weg.

Der Wächter `warenkorb_einig.py` im Zweig der anderen Shop-Sitzung vergleicht den Balken mit dem alten Text und wird «Balken-Code ≠ Soll» melden: dort die Soll-Fassung nachziehen, nicht zurücksetzen.

## Französische Seiten freigeben
Erst wenn Titel, Text und Suchtext auf Französisch stehen und aktuell sind: Metafeld `luxestyle.fr_fertig` (einzeiliger Text) = `ja` am Artikel, an der Kategorie oder am Ratgeber setzen. Gemessen 27.12.: 273 Artikel, 179 Kategorien und 17 Ratgeber haben Titel und Text aktuell auf Französisch. Vor dem Freigeben je Seite ansehen: In den Kategorien stehen die Artikelnamen meist noch deutsch.
