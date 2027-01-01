# Sterne, die Google und ChatGPT nicht sehen (1.1.2027)

**Nur lesend.** Workflow «Bewertungen im strukturierten Block pruefen 01.01.2027»,
Eingaben `grenze` (Stichprobe, 25) und `neu` (Bulk-Abfrage erzwingen).

## Der Befund, der dazu geführt hat
Am 1.1.2027 die Produktseite `led-wasserwellen-projektionsleuchte-677504` im Quelltext
gelesen (über einen Dienst von aussen, weil der Shop unsere eigenen Abrufe mit HTTP 429
drosselt):

- Im HTML steht ein **echtes Judge.me-Badge**:
  `data-average-rating="4.25" data-number-of-reviews="8"`.
- Der strukturierte Datenblock (JSON-LD, Typ `ProductGroup`) führt
  `brand`, `category`, `description`, `hasVariant` mit 18 Ausführungen samt `sku`,
  Preis und Verfügbarkeit — **aber kein `aggregateRating` und kein `review`**.
- Im ganzen Dokument kommt `aggregateRating` **null Mal** vor.

Suchmaschinen und KI-Einkaufshilfen lesen diesen Block. Acht echte Bewertungen mit
4,25 Sternen sind damit für Google und ChatGPT unsichtbar. Der Shop hat seit dem
17.10.2026 **775 echte importierte Bewertungen** — wie viele davon so verpuffen, misst
dieser Lauf.

## Was der Lauf macht
1. Bulk-Abfrage aller aktiven Produkte mit dem Metafeld `judgeme.review_widget_data`
   (`{number_of_reviews, average_rating}`), zählt sie.
2. Ruft für die meistbewerteten Produkte die echte Produktseite ab und prüft je Seite,
   ob ein Badge und ob ein `aggregateRating` dasteht.

Urteile: `in-ordnung` · `befund` (Sterne sichtbar, nicht im Block) · `badge-fehlt` ·
`ohne-bewertung` · `ungemessen`.

## Fallen, die hier verdrahtet sind
- **Das Badge steht auch in einer CSS-Regel** (`.jdgm-prev-badge[data-average-rating="0.00"]`).
  Ein Suchmuster auf `data-average-rating` allein findet diese Regel und meldet ein Badge,
  wo keines ist. Darum zählt nur ein Treffer, dem unmittelbar `data-number-of-reviews` folgt.
- **Ein leeres `aggregateRating: {}`** wäre für Google wertlos — es zählt nur mit einem
  `ratingValue` über 0.
- Ein `aggregateRating` am **Unternehmen** (`Organization`) ist keine Produktbewertung.
- `reviewCount` im Quelltext ist meist nur Klaviyo- oder Okendo-Code, kein strukturiertes
  Rating. Vor einem Urteil den Fundort lesen.

## Geprüft
`test.mjs`: 30 Prüfungen. Mutationsprobe: 14 von 14 wirksame Mutanten erkannt, zwei
gleichwertige Regelteile (Finite-Prüfung, Typtest) wurden gestrichen statt getestet.

## Noch nicht getan
Das Rating **in die Seite zu bringen** ist Theme-Arbeit und steht hier nicht drin. Judge.me
bietet dafür eine eigene Einstellung; ob sie aus ist oder ob das Theme den Block selbst baut
und das Rating auslässt, ist **ungemessen**. Ebenso ungemessen: ob Sterne im Suchergebnis
bei diesem Shop mehr Klicks bringen.
