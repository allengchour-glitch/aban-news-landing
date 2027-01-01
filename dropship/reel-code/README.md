# Video ganz aus Code: Pause-Spiel mit der Buchstaben-Kette (27.12.2026)

**Anlass:** Der Besitzer schickte zwei YouTube-Kurzvideos ohne Text dazu («Claude Code makes the whole reel», «First vs Final Prompt»). Auslegung (meine, nicht bestätigt): Ein Video für LuxeStyle ganz in Code bauen und in mehreren Runden verbessern. **Nichts davon ist eingeplant oder veröffentlicht.**

## Idee
Die Buchstaben A bis Z rasen durch, je drei Bilder lang. «Triffst du deinen Buchstaben? Halte das Video an.» Wer anhält, sieht immer genau einen Buchstaben, jeder kommt gleich oft. Am Ende landet die Kette beim M, ein Blitz, und das echte Produktfoto übernimmt an derselben Stelle.

Eingehalten: ohne Stimme (Besitzer 26.12.), ohne Musik (ausgesetzt seit 10.11.), ohne Preis und Lieferzeit, Text zwischen 15 und 73 % der Höhe, erstes Bild mit Text, kein weisses Katalogbild (`dropship/REEL-REGELN.md`).

## Bauen
```
node dropship/reel-code/bauen.mjs <Ordner> <ausgabe.mp4>              # 13 s, 1080 × 1920, rund 22 Sekunden Rechenzeit
node dropship/reel-code/bauen.mjs <Ordner> <Ordner-Proben> --probe 0,2.2,8.2,12.5
```
Der Ordner braucht `schrift/fraunces.woff2` (Kopie aus `assets/menschheit/v1/`) und drei Bildbögen unter `quelle/`:

| Datei | Inhalt |
| --- | --- |
| `teil1.webp` | 24 Goldbuchstaben A bis X, zwei Spalten, je 720 × 654 (Ausschnitt 400/853/880/800 aus dem Foto mit 1920 px) |
| `teil2.webp` | die ersten zwei Felder sind Y und Z |
| `teil3.webp` | Kette A oben 1440 × 720 ab y 1200, echtes Foto 1080 × 1920 ab y 1920 (Ausschnitt 420/0/1080/1920 aus Bild 2) |

Die Fotos liegen nicht im Repo. Geholt sind sie mit einer vorübergehenden Vorlage `templates/product.lxbild….liquid` (nur Bilder, `{% layout none %}`, `image_url` mit `crop: 'region'`) und dem Bildschirmfoto des Theme-Werkzeugs (`?view=lxbild…`, höchstens 8 000 Pixel hoch). Danach Vorlage löschen, nie speichern oder veröffentlichen.

## Was gemessen ist
Jeder Buchstabe genau zweimal, kein Stillstand über 0.4 Sekunden, erstes Bild nicht leer, alle 52 Ausführungen der Kette kaufbar (27.12.2026). **Ungemessen:** Aussehen in den Apps, Wirkung auf Aufrufe und Käufe.

## Lehren
1. Fotos aus derselben Vorlage zuerst übereinanderlegen: Die Kette ist in allen 26 Bildern auf den Pixel gleich, nur darum funktioniert der schnelle Wechsel.
2. Weiche Fotokanten sind vier bis fünf Pixel breit. Ein Freisteller, der nur zwei mitnimmt, hinterlässt einen weissen Zackenrand. Das sieht man erst in voller Grösse.
3. Den Schatten aus der fertigen Form jedes Bildes rechnen, nicht aus Einzelteilen: sonst gibt es Streifen an der Naht.
4. Text in ein V setzen heisst, die Mitte des V zu messen. Sie lag 40 Pixel neben der Bildmitte.
5. Ein schwingender Anhänger wird zeilenweise verschoben, oben gar nicht. Beim Drehen des ganzen Ausschnitts reisst die Kette ab.
