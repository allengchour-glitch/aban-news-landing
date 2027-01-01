# «Produktseite nicht verfügbar» bei Google — 1.1.2027

**Nur lesen.** Der Lauf ändert nichts am Shop.

## Der Befund
Merchant-Lauf **53193953110** (Modus `bilder`, 1.1.2027) hat die ganze Sperrliste gelesen —
nicht nur den Ausschnitt von 60 Produkten, den der Modus `aktionen` rendert.
**1 094 gesperrte Angebote**, nach Grund:

| Angebote | Produkte | Grund | Bedeutung |
|---:|---:|---|---|
| 554 | 79 | `personal_hardships_policy_violation` | betrifft nur Remarketing, nicht Shopping |
| 250 | 47 | `image_unwanted_overlays` | Werbetext im Bild → `dropship/gmc-overlay-0101/` |
| **131** | **80** | **`landing_page_error`** | **Google kann die Produktseite nicht laden** |
| 32 | 7 | `live_animals_policy_violation` | teils Fehlurteile (Hundeleinen) |
| 29 | 11 | `tobacco_policy_violation` | |
| 27 | 8 | `sexual_interests_policy_violation` | |
| 27 | 8 | `restricted_nfs_policy_violation` | |
| 27 | 13 | `legal_restrictions_policy_violation` | |
| 25 | 7 | Bildabruf und `image_too_small` | technisch, teils auf Googles Seite |
| 21 | 8 | Alkohol, Drogen, Weltanschauung, Erwachsene | |
| 3 | 1 | `item_missing_required_attribute` | |
| 2 | 1 | `price_mismatch` | |

**Korrektur zur früheren Zahl:** 42 Overlay-Produkte waren der `aktionen`-Ausschnitt,
wirklich sind es **47**.

## Warum `landing_page_error` der Hebel ist
80 Produkte, die Google gar nicht erst zeigen kann. Eine solche Sperre ist **richtig**,
solange das Produkt nicht mehr verkauft wird (Entwurf, archiviert, nicht veröffentlicht) —
dann räumt Google von selbst auf. Sie **kostet Umsatz**, wenn das Produkt aktiv,
veröffentlicht und kaufbar ist. Mehrere Titel der Liste tragen «925 Silber» oder
«18K vergoldet» und dürften aus den Edelmetall-Runden vom 17.11.2026 auf Entwurf stehen.

`urteil()` in `lib.mjs` trennt beides, in dieser Reihenfolge:
`geloescht` · `nicht-aktiv` · `nicht-veroeffentlicht` · `ausverkauft` · `seite-fehler` ·
`befund`. Der Status geht vor dem Seitenfehler: ein Entwurf antwortet immer mit einer
Weiterleitung, das ist kein Seitenfehler.

**HTTP 429 zählt nicht als Seitenfehler:** das ist die Drosselung des Shops gegen unseren
Messabruf, Google bekommt sie nicht. 301 und 302 ebenso wenig — Google folgt ihnen.

## Befehl
Workflow **«Landing-Page-Sperren pruefen 01.01.2027»**, Handstart.
Eingabe `seite` (`1` ruft je Produkt die Storefront ab, `0` nur der Admin-Stand).
Protokoll und `messung.json` liegen 90 Tage als Artefakt.

## Prüfung
`node dropship/landingpage-0101/test.mjs` (26 Prüfungen), läuft auch in `deploy-check`.
Mutationsprobe 14 von 14 erkannt.
