# Produkte nach Handle lesen (2.1.2027)

Liest beliebige Shop-Produkte und druckt Titel, Status, Produktart, Kategorie, Tags und jede
Ausfuehrung mit SKU, Preis, Bestand, Kaufbarkeit und CJ-Nummer. **Nur lesend** — das Skript
kennt keine Mutation.

## Warum es das gibt
**Der Shop drosselt die Abrufe einer Claude-Sitzung dauerhaft:** `/products/<handle>.js`
antwortet **HTTP 429 `local_rate_limited`**, auch mit Browser-Kennung und nach 30 s Pause
(die Startseite gibt weiter 200). Der fruehere Weg aus `dropship/verkaufshebel-0101/README.md`
(«mit User-Agent und 2–3 s Pause geht es») gilt nicht mehr. Der Admin-Zugang der Sitzung ist
seit dem 1.1.2027 ebenfalls tot (Client-Credentials HTTP 400), **in GitHub Actions aber
gueltig** — deshalb dieses Werkzeug.

## Start
Actions → **«Produkte nach Handle lesen»** → Eingabe `handles` (Komma oder Zeilen) oder `datei`
(eine Zeile je Handle, `#` ist ein Kommentar). Beides zusammen geht auch.
Von Hand: `HANDLES=a,b node dropship/produkt-lesen-0201/lesen.mjs`.
**Kein Zeitplan** — der Lauf passiert nur, wenn jemand ihn startet.

## Fallen, die beim Bauen zugeschlagen haben
- **Die Herkunft einer SKU nicht selbst erraten.** Eine eigene Regel `/^CJ[A-Z]{2}\d{6,}AZ$/`
  erkannte **0 von 40** echten CJ-SKUs: die echten stellen `CJ-` voran und zaehlen auf
  `AZ, BY, CX, DW …` durch, manche sind reine Zahlen (`CJ-2603041232011615700`). Darum nutzt
  das Skript `istCj`, `cjNummer` und `istPid` aus `automation/lib/cj_wache.mjs`. Gegengeprueft:
  40 von 40 erkannt, und `FORT-123`, `PF-99`, leer und `null` werden nicht erkannt.
- **`node --check` findet keinen Laufzeitfehler.** Die erste Fassung rief `require('node:fs')`
  in einem ES-Modul — syntaktisch fehlerlos, beim Lauf tot. Jedes neue Skript einmal wirklich
  starten, und sei es nur bis zur ersten Fehlermeldung.
- `SHOPIFY_CLIENT_SECRET` kommt teils als `shpss_<32 hex>=SHOPIFY_CLIENT_SECRET`; ohne den
  Schnitt auf die ersten 38 Zeichen antwortet der Grant HTTP 400 und es sieht aus wie ein
  fehlender Zugang.

## Grenzen
Der Bestand ist der Wert in Shopify, nicht der des Lieferanten — dafuer ist die CJ-Wache da
(`dropship/cj-wache/README.md`). Ein Handle, den es nicht gibt, wird am Ende ausdruecklich als
`NICHT GEFUNDEN` genannt und nicht stillschweigend uebergangen.
