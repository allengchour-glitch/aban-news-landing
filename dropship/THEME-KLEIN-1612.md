# Theme klein 16.12.2026 — Knopftext Handy-Kaufleiste + Mega-Menü FR (Folgeaufgaben 5 und 13)

**Kurz:** Der Kaufleisten-Knopf am Handy zeigt jetzt «In den Warenkorb» (FR «Ajouter au panier») statt nur das Warenkorb-Symbol. Das Mega-Menü auf /fr/ war schon seit 07.12. französisch (nur nachgemessen).

## Punkt 5 — Knopf-Beschriftung (Marke `LX-KNOPFTEXT-1612`)

**Ursache (Live-Datei `sections/product-information.liquid`, Theme 214565814663):** Nicht die Titellänge. Horizon versteckt unter 750 px für JEDES Produkt die Beschriftung
(`.sticky-add-to-cart__bar .add-to-cart-text__content` = 1×1 px, clip) und macht den Knopf 52 px quadratisch. Der Titel ist `flex:1; min-width:0; text-overflow: ellipsis`.
LX-KAUFLEISTE-0312 zeigt «Auswählen» nur solange der Tipp zur Auswahl springt; danach, bei Einzelvariante (Kristall-Set) und auf der Rizinus-Seite (`data-lx-leiste="aus"`) blieb das Symbol.

**Änderung:** nur CSS im `{% stylesheet %}`-Block hinter `/* /LX-KAUFLEISTE-0312 */` (23631 → 25754 Zeichen, md5 ebde0dfe… → cb2b3367…, 16.12. ~20:55 UTC, rückgelesen).
Bei lieferbarer Ausführung und solange nicht «Auswählen» gilt: Knopftext DE/FR/EN ohne Symbol, Ausführungszeile einzeilig (Ellipse), unter 390 px kein Vorschaubild. Kein JS, Klickverhalten unverändert.
Werkzeug `automation/knopftext_1612.py` (Trockenlauf · `SCHARF=1` · `--zurueck` · `--pruefen` · `--selbsttest` 11/11). Theme-Marken-Wache: Eintrag ergänzt, 75 Marken, 0 Befunde.

**Messung (Playwright 390/360 × 844, `dropship/knopftext-1612/probe.mjs`; erst mit eingespritztem CSS, dann live):**

| Seite | vorher Knopf | nachher Knopf | Leiste |
|---|---|---|---|
| Kristall-Set (DE, 390) | 52×52, nur Symbol | 149×52 «In den Warenkorb» | 68 px → 68 px, Titel «Kristalls…» |
| Kristall-Set (FR, 390) | nur Symbol | 146×52 «Ajouter au panier» | 68 px |
| Rizinusöl-Wickel (390) | nur Symbol | 149×52 «In den Warenkorb» | 92 px → 74 px (Ausführung einzeilig) |
| Langmantel, Mehrfach-Auswahl | «Auswählen», nach Wahl Symbol | «Auswählen», nach Wahl «In den Warenkorb» | 68 px |
| alle bei 360 px | nur Symbol | Text, Bild aus, kein Seitwärts-Scrollen (scrollW = 360) | |

Rizinus /fr/ leitet auf die deutsche Seite um (darum dort DE-Text). Bilder: `dropship/knopftext-1612/shot_*.png`. Live-Messung 16.12. ~21:00 UTC: alle 10 Fälle zeigen den Text.

**Rückweg:** `SCHARF=1 python3 automation/knopftext_1612.py --zurueck` oder Sicherung `theme_backup/sections__product-information.liquid.vor-knopftext-1612` (md5 ebde0dfe49612364be5398a96fad5453) per themeFilesUpsert.

## Punkt 13 — Mega-Menü «Alles in «X» ansehen →» auf /fr/

Schon erledigt am 07.12. (`automation/theme_satz_fr_0712.py`, Marke `LX-FR-MEGAMENUE-0712`). Gemessen 16.12.: Live-Datei `snippets/mega-menu-list.liquid` Zeile 15 hat den Zweig
`request.locale.iso_code == 'fr'` → «Tout voir dans « X »» (md5 4d0926bd…); WebFetch https://luxestyle.ch/fr/ (Besuchersicht): «Tout voir dans» 11× in den ersten 100k Zeichen, «ansehen» 0×. Keine Änderung nötig.
Rückweg (falls je nötig): `SCHARF=1 python3 automation/theme_satz_fr_0712.py --zurueck`.

## Prüfung (unabhängiger Prüfer, 16.12.2026 ~21:40 UTC)
**Ergebnis: bestanden.**
- Live-Datei `sections/product-information.liquid` (Theme 214565814663, MAIN) über die Admin-API zurückgelesen: 25'754 Zeichen, md5 cb2b3367…, gleich der API-Prüfsumme, geändert 20:55:04 UTC. Der Diff gegen die Sicherung `theme_backup/…vor-knopftext-1612` (md5 ebde0dfe…) zeigt nur den Block LX-KNOPFTEXT-1612 (Zeilen 485–499).
  - Der Block liegt innerhalb `{% stylesheet %}`…`{% endstylesheet %}`. Klammern sind ausgeglichen (11/11), der Block enthält keine Liquid-Tags.
  - Er greift nur bei `data-variant-available='true'` ohne `data-lx-waehlen`. Das Attribut setzt Zeile 126.
- Mega-Menü FR: `snippets/mega-menu-list.liquid` ist unverändert seit 07.12. (md5 4d0926bd…). WebFetch auf https://luxestyle.ch/fr/ findet «Tout voir dans « Femmes » →» usw. und 0× «ansehen».
- Besuchersicht der Kaufleiste: WebFetch liefert nur Text ohne CSS-Wirkung. Der Knopftext ist dort nicht prüfbar, das ist kein Fehler; massgeblich ist die Admin-Datei.
