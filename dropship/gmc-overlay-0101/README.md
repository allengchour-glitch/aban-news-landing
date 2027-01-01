# Von Google gesperrte Produkte: Werbetext im Bild (1.1.2027)

## Warum das Geld kostet
Der Merchant-Leser (`automation/merchant_bildprobleme.py`, Modus `aktionen`, Lauf 53188947871)
meldet **60 gesperrte Produkte**, davon **42 mit `image_unwanted_overlays`**. Google schreibt
dazu «Beschränkt die Sichtbarkeit in Liechtenstein und Schweiz»: Diese Produkte erscheinen
nicht in Google Shopping. Die übrigen 18 sind Richtlinienfälle (8 Tabak, 5 lebende Tiere,
3 Alkohol, 2 technische Bildfehler) und gehören nicht hierher.

## Was dieses Werkzeug tut
`messen.mjs` liest **nur** und holt zu jedem Angebot das Shopify-Produkt samt allen
Bildadressen. Die Angebots-Kennung ist bei LuxeStyle meist die **Varianten**-ID, kann aber
auch eine Produkt-ID sein — `kennungen()` probiert beide Formen, Variante zuerst.
Die Bilder sieht danach ein Mensch an; `cdn.shopify.com` drosselt nicht, die Storefront
(`/products/<handle>.js`) antwortet dagegen mit 429.

Entfernt werden Bilder **nicht hier**, sondern mit dem Workflow «Werbebilder und Heilaussagen
01.01.2027» (`dropship/bilder-0101/`), der eine Sicherung schreibt und zurückliest.

## Befehle
Workflow **«Google-Overlay-Sperren lesen 01.01.2027»**, Handstart, nur lesen.
Eingabe `ziele` für eine andere Liste. Ergebnis als Artefakt (`messung.json`, `protokoll.txt`).

**Gemessen:** Tests 13, Mutationsprobe 5 von 5 erkannt.
