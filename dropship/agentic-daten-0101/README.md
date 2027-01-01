# Datenqualität der meistverkauften Produkte — 1.1.2027

**Nur lesen.** Der Lauf ändert nichts am Shop.

## Warum
ChatGPT/Agentic ist der beste Kanal (dreifach belegt, rund 37 % des Umsatzes bei 0,2 %
der Sitzungen). Agentic-Einkaufshilfen und Google Shopping lesen dieselben Produktfelder:
Marke, Produktart, Google-Kategorie, GTIN, Gewicht, Beschreibung, SEO-Text, Bilder.
Fehlt eines, erscheint das Produkt schlechter oder gar nicht — unabhängig vom Preis.

Statt das für 68 000 Produkte zu raten, misst dieser Lauf, **was genau den Produkten fehlt,
die wirklich verkauft werden**: aus den bezahlten Bestellungen der letzten Monate.

## Befehl
Workflow **«Datenqualitaet der Topseller lesen 01.01.2027»**, Handstart.
Eingaben: `grenze` (wie viele Topseller, Vorgabe 40), `tage` (Zeitraum, Vorgabe 180).
Das Protokoll und `messung.json` liegen 90 Tage als Artefakt.

## Was als Lücke zählt
| Kurzwort | Bedeutung |
|---|---|
| `marke` | `vendor` leer oder «LuxeStyle» (der eigene Name ist keine Marke) |
| `art` | `productType` leer |
| `google-kategorie` | keine Shopify-Standardkategorie gesetzt |
| `text-zu-kurz` | Beschreibung unter 200 Zeichen reiner Text (Auszeichnung zählt nicht) |
| `seo-text` | SEO-Beschreibung leer |
| `gtin` | keine Ausführung hat einen Barcode |
| `sku` | mindestens eine Ausführung ohne Artikelnummer |
| `gewicht` | keine Ausführung hat ein Gewicht über 0 |
| `nicht-kaufbar` | keine Ausführung verkaufbar |
| `wenig-bilder` | unter drei Bildern |

Gemeldet wird nur, was **fehlt** — nie geraten, was richtig wäre.

## Prüfung
`node dropship/agentic-daten-0101/test.mjs` (26 Prüfungen), läuft auch in `deploy-check`.
