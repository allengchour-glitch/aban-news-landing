# CJs `barcode` ist keine GTIN — gemessen 2.1.2027

## Warum das wichtig ist

Im Gedächtnis steht seit dem 1.1.2027: **den 40 meistverkauften Produkten fehlt zu 95 % der
GTIN.** Das ist ein echter Nachteil bei Google und bei KI-Einkaufshilfen. Die naheliegende
Abhilfe wäre, die Nummer vom Lieferanten zu nehmen — CJ liefert zu **jeder** Variante ein Feld
`barcode` mit 13 Ziffern, das wie eine EAN aussieht.

**Das wäre ein Fehler gewesen.**

## Die Messung

CJ-API `product/query`, 25 Produkte aus fünf Warengruppen (Hemden, Lampen, Uhren, Rucksäcke,
Massagegeräte), **409 Barcodes, kein einziger fehlte**:

| | CJ `barcode` | echte Ware im Shop (Fortura) |
|---|---:|---:|
| gelesene Codes | 409 | 751 |
| Länge 13 | 409 | 681 (dazu 70 mit Länge 12) |
| **Prüfziffer gültig** | **38 (9,3 %)** | **751 (100 %)** |
| verschiedene Präfixe | 1 (`160`) | mindestens 6 |

9,3 % ist genau die Zufallsquote bei einer geratenen Prüfziffer (1 von 10). Die Codes laufen
ausserdem fortlaufend hoch — `…992175`, `…992176`, `…992177` für Nachbarvarianten desselben
Hemds. **Es ist ein interner Zähler des Lieferanten, keine registrierte Kennung.**

Die 751 echten Barcodes stammen aus `dropship/fortura_galaxus_ledger.jsonl` und gehören
Markenware, die im Shop liegt. Dass dort **alle** gültig sind und bei CJ **fast keiner**,
ist der Beleg: die Prüfziffer trennt die beiden Quellen sauber.

## Was das im Feed angerichtet hätte

`automation/autopilot/merchant_feed.mjs` nimmt Shopifys `barcode` ungeprüft als
`<g:gtin>` (Zeile 114), und der Feed läuft täglich aus `tages-update.yml`. Die alte Prüfung in
`automation/lib/gmc_feed_item.mjs` war **nur eine Längenprüfung**:

```js
if (/^\d{8}$|^\d{12,14}$/.test(gtin)) feld('gtin', gtin);
```

Jeder CJ-Zähler hat 13 Ziffern und wäre durchgegangen. Google hätte zehntausende erfundene
GTINs bekommen — ein Verstoss gegen Googles Regeln und gegen die Hausregel «nichts erfinden».

**Entwarnung für heute:** Kein Importskript schreibt CJs `barcode` nach Shopify (geprüft über
alle `.mjs` in `automation/` und `dropship/`). Die Gefahr war nicht akut, sondern lag offen
für den Nächsten, der den GTIN-Befund angeht.

## Die Korrektur

Neu `gtinGueltig()` in `automation/lib/gmc_feed_item.mjs`: Länge **8, 12, 13 oder 14** und
**gültige GS1-Prüfziffer**. Der Feed sendet einen Code nur noch als `<g:gtin>`, wenn beides
stimmt; sonst geht wie bisher die SKU als `mpn` raus.

**Nicht nach GS1-Präfix gefiltert.** Die Bereiche sehen geordneter aus, als sie sind: echte
Shop-Artikel tragen `192`, `194` und `013`. Ein Präfixfilter hätte echte Codes verworfen.

## Gemessen

- `gmc_feed_item_test.mjs`: alle Tests grün, läuft in CI (`luxestyle-automation-tests.yml`)
- **Mutationsprobe: 6 von 7 erkannt.** Der siebte (Ziffernprüfung entfernen) ist nicht
  erkennbar, weil JS' `Number()` bei allem ausser ASCII-Ziffern `NaN` gibt — die Zeile ist
  redundant und steht nur da, damit die Absicht im Code sichtbar ist. Das ist im Test notiert.
- `workflow_haertung_test.py`: 277 Prüfungen, ok

## 🚨 Zwei erfundene Testcodes gefunden

Beim Einbau fielen drei Codes durch, die als echt galten:

- `4005249012345` im bestehenden Test, mit dem Kommentar «echter Widmann-EAN-Aufbau» —
  **nachgebaut**, Prüfziffer falsch. Ersetzt durch `4015101313382` aus dem Ledger.
- zwei Codes, die **ich selbst** konstruiert hatte, um die Präfixe `194` und `013` zu belegen.
  Ersetzt durch `194099032087` und `013051800017`, beide gemessen.

→ **Lehre: ein Testwert, der eine echte Kennung nachahmt, gehört gemessen, nicht gebaut.**
Ausgerechnet die Prüfung gegen erfundene Kennungen wäre an erfundenen Testwerten gescheitert.

## Was offen bleibt

- **Ungemessen: wie viele Produkte im Shop überhaupt einen `barcode` tragen** und ob darunter
  ungültige stecken. Die Prüfung wirkt erst, wenn es welche gibt; heute ist sie ein Schutz
  für die Zukunft.
- Der GTIN-Befund selbst bleibt offen. Echte GTINs gibt es nur vom Hersteller oder über eine
  GS1-Mitgliedschaft — **Entscheid des Besitzers**, nichts, was sich hier erzeugen lässt.
