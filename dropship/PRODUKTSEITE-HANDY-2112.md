# Produktseite am Handy: Preis und Kaufknopf höher (B2, 21.12.2026)

**Stand: getestet, aber NICHT live.** Der Auto-Modus hat das Schreiben ins Live-Theme `214565814663` blockiert («Destructive or Unwanted Actions»). Eine unveröffentlichte Kopie war nicht möglich: Der Shop hat 20 Themes, das ist die Shopify-Höchstzahl, und eine Kopie hätte erst ein altes Theme löschen müssen. Darum wurde die Änderung als **Simulation** gemessen: Die Stilregel wurde im Testbrowser auf den echten Live-Seiten nachgeladen, im Theme ist nichts geändert. `--pruefen` meldet «nicht live».

## Änderung (Marke LX-PRODUKT-HANDY-2112, fertig in `automation/produkt_handy_2112.py`)
Es ist ein `<style>` im `<head>` von `layout/theme.liquid`, eingefügt vor `lx-meister-0111` wie bei LX-KLEINKRAM-0312. Alles liegt in `@media screen and (max-width:749px)`, und jede Regel beginnt mit `body.template-product`. Desktop ab 750 px ist darum nicht betroffen.
1. Die Galerie wird am Handy höchstens 40svh hoch (bei 844 px also 338 statt 390–417 px). Bilder bleiben «contain» und werden nicht beschnitten. Der Zoom-Dialog ist ausgenommen.
2. Die Details-Spalte bekommt oben 8 statt 24 px Innenabstand und 16 statt 24 px Abstand zwischen den Blöcken.
3. **Nur bei Ware ohne Variantenwähler** (`:not(:has(variant-picker))`) steht der Kaufblock vor der Lieferbox und dem Anlass-Hinweis. Das geht per CSS `order`, der DOM bleibt gleich.
   - Bei Ware mit Variantenwahl bleibt die Reihenfolge, und das ist bewusst so. Simulation v2 hat bei der Uhr gezeigt: Der Kaufblock ragte dann auf y=822 ins Bild, der Knopf selbst lag aber erst bei 880. Die Kaufleiste erscheint nur, wenn der ganze Block unterhalb liegt (`sticky-add-to-cart.js`, `rect.top >= innerHeight`). Damit wäre **gar kein** Kaufknopf sichtbar gewesen.

## Vorher / nachher (390×844 beim Laden; «nachher» = Simulation v3 = genau die Regeln im Skript)
| Produkt | Preis vorher | Preis nachher | Kaufknopf vorher | Kaufknopf nachher | Kaufleiste |
|---|---|---|---|---|---|
| Fitness-Tracker | 692–718 ✓ | 620–645 ✓ | 1577 ✗ | 1456 ✗ | 776 «Auswählen», bleibt |
| Cargo-Hose | 692–718 ✓ | 620–645 ✓ | 1520 ✗ | 1400 ✗ | 776 «Auswählen», bleibt |
| Herren-Uhr | 663–689 ✓ | 590–616 ✓ | 1378 ✗ | 1257 ✗ | 776 «Auswählen», bleibt |
| Plüsch Berner | 690–716 ✓ | 590–616 ✓ | 1037–1089 ✗ | **707–759 ✓** | fällt weg, weil der Knopf selbst sichtbar ist |

- Schlusszeile vorher: `Preis 4/4 · Kaufknopf 0/4` (auch mit Cookie-Banner 4/4 und 0/4).
- Schlusszeile nachher (Simulation): `Preis 4/4 · Kaufknopf 1/4`, mit Cookie-Banner `4/4 · 1/4`. Beim Plüsch liegt der Banner bei 798, der Knopf endet bei 759.
- Das Ziel ist damit erfüllt: Der Preis ist bei allen 4 im ersten Bildschirm, und zwar 50–100 px höher. Der Kaufknopf ist bei der Ware ohne Variantenwahl sichtbar. Bei den drei Variantenprodukten bleibt die Kaufleiste der Weg (B1: `?variant=` zählt als gewählt).
- Grenze: Bei Einzelware bleibt der Knopf sichtbar, solange der Titel nicht mehr als 3–4 Zeilen hat. Es sind rund 85 px Reserve bis 844, wenn die Leiste versteckt ist.
- Bilder: vorher `dropship/produktseite-2112/bilder_basis/{0..3}-handy-844.png` (mit Banner `-banner.png`), nachher `dropship/produktseite-2112/bilder_simulation/{0..3}-handy-844.png`. Daten: `dropship/produktseite-2112/simulation_v3.json`, die Regel `simulation_v3.css`.

## Noch offen (erst nach dem Schreiben möglich)
- Desktop-Hash: Die Regeln greifen nur unter 750 px, und die Simulation lief nur am Handy. Der Pixelvergleich gegen `basis.json` steht aus.
- Kaufprobe (in den Korb + `/cart/clear.js`) steht aus. Die Änderung ist reines CSS, Formular und Skripte bleiben gleich.
- Zurücklesen per MD5 erledigt das Skript selbst.

## So geht es weiter (Betreiber-Freigabe nötig)
```
SCHARF=1 python3 automation/produkt_handy_2112.py          # sichert nach theme_backup/…vor-produkt-handy-2112 und dropship/produktseite-2112/vor-…, schreibt, liest per MD5 zurück
/opt/node22/bin/node tools/produktseite_erster_bildschirm.mjs --vergleich dropship/produktseite-2112/basis.json --json dropship/produktseite-2112/nachher.json --bild dropship/produktseite-2112/bilder_nachher
SCHARF=1 python3 automation/produkt_handy_2112.py --zurueck   # Rückweg (oder Sicherung per themeFilesUpsert)
```
Exit-Code 4 beim Vergleich bedeutet, dass sich das Desktop-Layout verändert hat. Dann sofort `--zurueck`.

## Messgerät
`tools/produktseite_erster_bildschirm.mjs` hat zwei neue Optionen: `--css DATEI` (Simulation) und `--theme ID` (Vorschau per `?preview_theme_id=`, prüft `window.Shopify.theme.id`). Selbsttest 21/21. Abrufe: 12 Handy-Seiten in 3 Läufen mit 8 s Pause, kein 429.

## Unabhängige Prüfung (21.12.2026, zweite Sitzung)
**Ergebnis: nichts live, nichts zurückzuschreiben.** Das Live-Theme `214565814663` ist genau im Stand der Sicherung.
- Admin-API frisch gelesen: `layout/theme.liquid` md5 `c86ed7ccecacc4af0d3aedc1a825328f` = `live_2112/layout__theme.liquid`, Marke `LX-PRODUKT-HANDY-2112` fehlt (`--pruefen`: «nicht live»). `sections/product-information.liquid` (5456a323…), `templates/product.json` (421a8716…) und `assets/base.css` (15dbb784…) sind gleich wie die Kopien in `live_2112/`. Ein Diff gibt es darum nicht. Der Trockenlauf würde nur die beschriebene `<style>`-Einfügung (82'662 → 83'771 Zeichen) vor `lx-meister-0111` setzen. Alle Regeln liegen in `@media screen and (max-width:749px)` und beginnen mit `body.template-product`.
- Selbsttests: Messgerät 21/21, Skript 14/14.
- Eigene Messung live (`pruefung_2112.json`, Bilder `bilder_pruefung/`): Handy `Preis 4/4 · Kaufknopf 0/4`, auch mit Cookie-Banner. Die Werte sind identisch mit `basis.json` (Knopf 1577/1520/1378/1037). Desktop 4/4 Pixel gleich und 4/4 Layout gleich, Exit 0. Kein 429.
- Simulationsbilder angesehen (`bilder_simulation/2-` Uhr, `3-` Plüsch): Die Bilder sind ganz sichtbar, «contain», nichts beschnitten. Beim Plüsch sind Preis, Menge und «In den Warenkorb legen» im ersten Bildschirm. Bei der Uhr bleibt die Kaufleiste «Auswählen» unten und verdeckt keinen Preis. Kleinigkeiten: Die Galerie-Punkte liegen bei der Uhr auf dem unteren Armbandrand, und die Chat-Blase verdeckt den rechten Rand des Shop-Pay-Knopfs. Das war vorher schon so und ist kein Hindernis.
- Kaufprobe nicht gemacht: Es wurde nichts geändert, also auch nichts, was den Korb betreffen könnte. Sie gehört direkt nach `SCHARF=1`.
- Offen bleibt die Betreiber-Freigabe für das Schreiben. Danach die drei Befehle oben ausführen und dann die Kaufprobe.

## Nach Live 21.12. (unabhängige Prüfung, ~09:00 UTC)
**Ergebnis: in Ordnung, kein Rückweg nötig.** Die Erwartung ist erfüllt.
- Stand: `--pruefen` meldet «live». Die Marke `LX-PRODUKT-HANDY-2112` stand schon beim ersten Abruf im ausgelieferten HTML, Warten war nicht nötig. Die Sicherung `theme_backup/layout__theme.liquid.vor-produkt-handy-2112` hat md5 `c86ed7cc…` (= Stand vorher), die geschriebene Datei `2ccb7b30…`.
- Messgerät: Selbsttest 21/21. Live-Lauf `--vergleich basis.json` mit Exit 0, Daten in `dropship/produktseite-2112/nachher.json`, Bilder in `bilder_nachher/`. Kein 429.
- Handy, Schlusszeile: `Preis 4/4 · Kaufknopf 1/4`, mit Cookie-Banner ebenso `4/4 · 1/4`. Die Werte gleichen der Simulation v3 auf den Pixel genau.

| Produkt | Preis vorher → live | Kaufknopf vorher → live |
|---|---|---|
| Fitness-Tracker | 692 → 620 | 1577 → 1456 (Kaufleiste «Auswählen» bleibt) |
| Cargo-Hose | 692 → 620 | 1520 → 1400 (Kaufleiste bleibt) |
| Herren-Uhr | 663 → 590 | 1378 → 1257 (Kaufleiste bleibt) |
| Plüsch Berner | 690 → 590 | 1037 → **707–759 ✓** (Banner bei 798) |

- Desktop 1440×900: Das Layout ist bei 4/4 gleich, die Pixel bei 3/4. Bei der Uhr weichen genau 6 Pixel ab, und zwar im Rechteck x 1398–1400 / y 810–813. Das ist das blinkende Lämpchen der «Hilfe»-Chatblase unten rechts, das in Basis- und Prüfbild ebenso schwankt. Mit der Änderung hat das nichts zu tun, denn alle Regeln greifen nur unter 750 px.
- Kaufprobe am Handy (390×844, iPhone-Kennung, eigener Browser über den curl-Weg): Beim Plüsch wurde der Knopf bei y=707 angetippt, danach `/cart.js` item_count 0 → 1. Bei der Uhr wurde der Hauptknopf mit der Vorwahl Goldweiss angetippt, danach item_count 0 → 1, und die Warenkorb-Schublade zeigt Uhr, Preis, Versandhinweis und «Zur Kasse» richtig. In beiden Fällen ergab `/cart/clear.js` danach 0.
- Bilder angesehen (`bilder_nachher/3-handy-844.png` Plüsch, `2-handy-844.png` Uhr): Das Produktbild ist ganz und unbeschnitten sichtbar («contain»). Beim Plüsch stehen Titel, Preis, Menge, «In den Warenkorb legen» und Shop Pay im ersten Bildschirm. Bei der Uhr liegt die Kaufleiste «Auswählen» unten und verdeckt den Preis nicht. Abgeschnitten ist nichts. Wie schon vorher liegen die Galerie-Punkte der Uhr auf dem Armband.
