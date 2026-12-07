---
tags: [projekt, conversion, gestoppt, erledigt]
quelle: CLAUDE.md
gelernt: 2026-09-07
status: gestoppt
---
# Reviews-Importer — der billigste Conversion-Hebel

**GESTOPPT — Gegenmessung 06.12.: Token da, Import per Betreiber-Stopp A (20.10.) aus.**

Gemessen 06.12.2026 23:55 UTC bis 07.12.2026 00:40 UTC:

1. `JUDGEME_PRIVATE_TOKEN` ist in der Umgebung gesetzt; der Importer hat bis zum Stopp 351 Produkte und 1'848 Posts nach Judge.me geschrieben (`dropship/_bewertungen_stopp.txt`).
2. Stopp-Datei `dropship/_bewertungen_stopp.txt` (12.10.; Betreiber-Entscheid «A» vom 20.10.: Bewertungen kommen nur von echten Käufer:innen des Shops — der Import stellte Lieferanten-Kommentare als «Käufer:in beim Lieferanten» mit Platzhalter-Adresse ein, siehe [[Fake-Reviews]]).
3. PR #3289 «Bewertungs-Import: Betreiber-Stopp … auch auf main» ist am 30.11.2026 07:22:42 UTC gemergt; `origin/main:automation/cj_reviews_import.mjs` beendet sich bei vorhandener Stopp-Datei mit Exit 0 (Zeilen 54–60), und die Datei steht auf main.
4. `cj-reviews.yml` läuft planmässig weiter (74 Läufe, die acht jüngsten success, der neueste 06.12. 20:58Z). Der Regelbetrieb bricht bei leerem Token mit Exit 1 ab — der Token ist also auch in den Actions-Secrets gesetzt — und schreibt wegen des Stopps nichts.
5. Judge.me-Wache (`dropship/JUDGEME-WACHE.md`, 06.12. 10:51 UTC): NACH-STOPP 119 veröffentlicht, 1'191 ausgeblendet, 0 neu seit der letzten Messung («Altbestand sichtbar» — Ausblenden entscheidet der Betreiber).

**Nicht scharf stellen.** Der Satz «Zum Scharfstellen fehlen nur Zugangsdaten» weiter unten ist überholt; den Stopp aufzuheben (Datei löschen) ist ausschliesslich Sache des Betreibers.

## Stand 07.09.2026 (Historie — überholt)

**518 von 529 cj-real-Produkten (98 %) haben keine Sterne und keine Reviews** (gemessen vom
`conversion_radar`, 27.06.). Sterne sind der stärkste bekannte Conversion-Hebel, den man ohne
Werbebudget bewegen kann.

## Das Werkzeug ist fertig und der Bug ist gefunden

`automation/cj_reviews_import.mjs` zieht echte CJ-`productComments` (≥ 4★), übersetzt per Gemini
ins Deutsche und reicht sie an Judge.me durch. Idempotent, Ledger `dropship/cj_reviews_done.txt`.

Der Importer war lange **kaputt** und hat eine falsche Naturkonstante ins Gedächtnis geschrieben —
die ganze Geschichte steht in [[Hypothese-mit-Datum]]. Behoben: beim Token-Holen sendet er jetzt
`password` (mit `apiKey` als Fallback), Token verifiziert, 566 Zeichen.

## Weitere Fixes im selben Durchgang

- Shopify-**Cursor-Pagination** statt hartem `first:LIMIT`
- Defaults `LIMIT` 25 → **250**, `PER` 6 → **8**
- Nicht-CJ-SKUs (`bb-`, `pf-`, `pod-`) werden übersprungen, spart CJ-Quota

## Warum die Reviews gut sind

Echte Käufer-Kommentare mit `score`, `commentDate`, `countryCode` und **Foto-URLs**
(`commentUrls`). Foto-Reviews konvertieren etwa doppelt so gut; der Importer reicht sie durch.

## Zum Scharfstellen fehlen nur Zugangsdaten

`JUDGEME_PRIVATE_TOKEN` (Judge.me → Settings → API), dazu
`SHOPIFY_CLIENT_ID`/`SHOPIFY_CLIENT_SECRET`/`SHOPIFY_SHOP`, `CJ_EMAIL`/`CJ_API_KEY`,
optional `GEMINI_API_KEY`.

Lauf: erst `DRY_RUN=1`, dann scharf. `QUERY` gegebenenfalls auf den grossen Katalog weiten statt
nur `tag:cj-real`.

Grenzen: [[Fake-Reviews]] · [[CJ-AliExpress-Quell-ID]]
