# Mega-Menü schlank (Desktop) + Plus-Symbole — 16./17.12.2026 ~23:05–23:35 UTC

Anlass: `dropship/MENUE-SCHLANK-1712.md` «Nächste Stufe» 1+2. Jede Seite trug das Desktop-Mega-Menü (`<header-menu>`) mit 162 KB / 812 Links und 91 inline `icon-plus`-SVGs (je 425 B) in den Akkordeons der Handy-Schublade.
Live-Theme «LuxeStyle – Startseite 21.11.2026» (`gid://shopify/OnlineStoreTheme/214565814663`, MAIN, vor dem Schreiben geprüft). Live-Dateien über die Admin-API gelesen.

## Befund
- Horizon hydratisiert die Kopfleiste ohnehin: `hydrate()` (section-hydration.js) = `onDocumentReady` → `requestIdleCallback` → Section-Rendering-API → Morph in `data-hydration-key="header-menu"`. Gemessen im Browser: Hydrierung fertig **0,9–1,2 s nach DOMContentLoaded** (4 Läufe).
- Wird die 3. Ebene per Hover sofort gebraucht? Nur in diesem ~1-s-Fenster. Risiko gefunden und behoben: `header-menu.js` misst die Panelhöhe beim Hover und setzt `--full-open-header-height` (Clip-Path des Panels) nur dann; sein eigener Beobachter für «nachgeladene Inhalte» läuft 500 ms und setzt nur `--submenu-height`. Erster Test nach dem Schreiben: Hover während des Morphs → Panel blieb bei 500/589 px abgeschnitten (Bild `de-hydr.png`, «Blusenkleider» halb weg).

## Änderung (`automation/megamenue_schlank_1712.py`, Marke `LX-MEGAMENUE-SCHLANK-1712`, 3 Dateien)
1. **`snippets/mega-menu-list.liquid`**: Spalten mit Unterliste rendern im Erst-Render (`section.index` gesetzt, nicht Theme-Editor) nur Spaltenkopf-Link + «Alle ansehen →» / «Tout voir →» auf die Kollektion der 2. Ebene; im Hydrierungs-Render (`section.index` leer) die volle Liste wie bisher. Ohne JS / vor der Hydrierung ist jeder Eintrag über die Kollektion seiner Spalte erreichbar. Die Spalte «lose Links» (2. Ebene ohne Kinder) und «Alles in «X» ansehen» bleiben unverändert.
2. **`blocks/_header-menu.liquid`**: ein Skript (~1 KB) nach `</header-menu>`, nur im Erst-Render: sobald die Kopfleiste `data-hydrated="true"` trägt, und 5 s lang bei jedem Hover im Menü, werden `--submenu-height` und `--full-open-header-height` auf die echte Panelhöhe gesetzt, falls sie abweichen (Überlauf-Menü «Mehr» ausgenommen — dort rechnet Horizon selbst mit der Listenhöhe).
3. **`snippets/header-drawer.liquid`**: `{{ 'icon-plus.svg' | inline_asset_content }}` → `<span class="lx-plus"><i class="vertical"></i><i class="horizontal"></i></span>` + 4 CSS-Zeilen im `{% stylesheet %}` des Snippets (Geometrie wie das SVG: viewBox 14, Strich 1,5, runde Enden). Die bestehenden base.css-Regeln `summary .icon-plus :is(.horizontal,.vertical)` drehen die Striche beim Öffnen wie zuvor die Pfade (Plus → Minus). Kein `<use>`-Symbol: dessen Pfade lägen im Schatten-Baum und die Drehung per CSS ginge verloren.

## Vorher / nachher (curl iPhone-UA, frisch mit `?_=Zeit`, Bytes entpackt)
| Seite | vorher | nachher | `<a>` vorher → nachher |
|---|---|---|---|
| Startseite `/` | 1'246'476 | 1'162'666 (−83,8 KB, −6,7 %) | 1'292 → 836 |
| Kollektion `/collections/uhren` | 1'830'215* | 1'746'404 (−83,8 KB) | 1'236* → 780 |
| Produkt `/products/luxestyle-gutschein` | 889'241* | 804'840 (−84,4 KB, −9,5 %) | 1'108* → 652 |
| `/fr` | 1'206'832* | 1'118'436 (−88,4 KB) | — → 828 |
\* Werte aus `MENUE-SCHLANK-1712.md` (gleicher Stand; Startseite heute nachgemessen 1'246'476 = dort 1'246'477). Nachher-Messung vor der `&nbsp;`-Korrektur des Pfeils (+~0,5 KB). Cloudflare stellte unserer IP zeitweise eine Prüfseite («Verifying your connection», 403) — die Abrufe wurden wiederholt.
- Mega-Menü selbst: **161'910 B / 812 Links → 102'853 B / 356 Links** (91 Rückfall-Links). Plus-Symbole: 91 × 425 B → 91 × 135 B (−26 KB). Zusammen ~−84 KB je Seite; seit dem 16.12. (Schublade) zusammen **−254 KB und −912 Links im ausgelieferten HTML** je Seite.
- **HYPD `lp_audit_instant` desktop `/collections/uhren`** (rendert JS = misst den hydrierten Stand): vorher 23:13 UTC 1'820'842 B / br 177'732 B, onpage 84,53, interne Links 847; nachher 23:26 UTC 1'791'638 B / **br 168'395 B (−5,3 %)**, onpage 84,53, interne Links 847 (gleich, weil nach der Hydrierung). `large_page_size` bleibt (Kollektionsseite trägt das Produktraster).

## Tests (Playwright, Chromium über `tools/browser.mjs`-Start, `?_=Zeit`; Vorher-Mitschnitt 23:07, nachher 23:16 und 23:28 UTC)
- **1280 px DE**: Erst-HTML 378 Links im Mega-Menü, 91 «Alle ansehen»; nach der Hydrierung 834 Links, 0 Rückfall (= vorher 834). Hover Damen 63 Links/4 Köpfe, Herren 31/1, Uhren 16/2 — **identisch mit vorher**. Elektronik liegt bei 1280 px im Überlauf «Mehr» (darum Uhren getestet).
- **1280 px FR**: Femmes/Hommes/Montres gleich; Hover VOR der Hydrierung erwischt (4 «Tout voir →» sichtbar, 36 Links), danach Panel 631 px, `--full-open-header-height` 720 px = voll sichtbar.
- **Frühes Hover, 8 Zeitpunkte 0–2,5 s nach DOMContentLoaded**: 8/8 Panel 631 px und Clip 720 px (= vorher). Ohne das Skript: 500/589 px abgeschnitten.
- **Links der 3. Ebene HTTP 200** (je 9 DE/FR): damen-kleider, damen-sportbekleidung, damen-schuhe, herren-hemden, herren-overalls, herren-uhren, uhren-herren, mechanische-uhren, fitness-tracker-smartbands.
- **Ohne JS 1280 px**: 378 Links, 91 Köpfe, 91 Rückfall-Links (z. B. → `/collections/damen-kleider`).
- **390 px DE/FR**: Schublade nach Hydrierung 708 Links (= vorher), Damen → «Kleider nach Länge & Schnitt» → Minikleider …; FR Femmes → «Robes par longueur & coupe» → Robes courtes …; Plus-Symbol 13,6 × 13,6 px wie vorher, Bildvergleich zu/auf gleich (Plus/Minus); 0 SVG, 91 `.lx-plus`; scrollWidth 390; **0 Konsolenfehler**.
- **Konsole Desktop**: vorher wie nachher nur 2× 403 `shop.app/pay/hop` + CSP «Framing shop.app» (Shop-Pay-Login-Iframe) — keine neuen Fehler.
- Rücklesen aller 3 Dateien ok; `--pruefen` ok; `theme_marken_wache.py` +4 Marken → 85 Marken / 0 Befunde; Rückweg-Trockenlauf «würde zurückspielen» für alle 3.

## Rückweg
- `SCHARF=1 python3 automation/megamenue_schlank_1712.py --zurueck` — spielt `theme_backup/*.vor-megamenue-schlank-1712` (mega-menu-list, _header-menu, header-drawer) zurück, je Datei nur wenn sie noch genau unser Stand ist. **Reihenfolge**: zuerst dieser Rückweg, danach erst `menue_schlank_1712.py --zurueck` (dessen Prüfung erwartet die Schublade ohne `.lx-plus`).
- Danach die 4 Zeilen `LX-MEGAMENUE-SCHLANK-1712` in `automation/theme_marken_wache.py` streichen.

## Offen / nächste Stufe
- 86 inline `icon-caret`-SVGs in der Schublade (Vor/Zurück-Pfeile) — gleiches Muster möglich, kleinere Ersparnis (~20 KB), Pfeil wird per CSS gedreht → vor dem Umbau die Regeln prüfen.
- Überlauf «Mehr» bei 1280 px: frühes Hover dort nicht nachgezogen (Horizon rechnet dort mit der Listenhöhe); Fenster < 1,2 s.

## Prüfung (unabhängiger Prüfer, 16.12.2026 ~23:55 UTC)
- **Diff Live-Theme 214565814663 gegen `theme_backup/*.vor-megamenue-schlank-1712`:** Geändert ist nur das Gewollte. mega-menu-list hat den Kopf-Block plus `if lx_mm_schlank` um die 3. Ebene, _header-menu das Höhen-Skript, header-drawer 2× `.lx-plus` statt Inline-SVG plus 4 CSS-Zeilen. `--pruefen` ist ok.
- **Erst-HTML Startseite (curl):** 1'163'600 B, 836 `<a>`, 91 Rückfall-Links. Deckt sich mit dem Bericht.
- **1280 px DE/FR (Playwright):** Nach der Hydrierung gibt es 0 Rückfall-Links. Hover Damen/Femmes, Herren, Uhren sowie Geschenke/Cadeaux zeigt die volle 3. Ebene; Damen hat 68 Links bis «Capes & Ponchos».
  - Bei 900 px Fensterhöhe kappt Horizon das Panel auf Fensterhöhe minus etwa 269 px (631 statt 682 px). Der Rest ist im Inneren scrollbar (`.menu-list__submenu-inner` overflow auto). Das ist Horizons eigene Grenze und hängt nicht an dieser Änderung: Ab 1000 px Fensterhöhe ist alles sichtbar.
- **3. Ebene:** 6/6 Links liefern HTTP 200 (damen-kleider-mini, -ruesche, damen-jacken-trench, damen-sturmhauben-gesichtsmasken, fr/…-satin, fr/…-blazer).
- **390 px DE/FR:** Die Schublade hat 708 Links und 91 `.lx-plus` (13,6 px). «Kleider nach Länge & Schnitt» bzw. «Robes par longueur & coupe» öffnet sich, das Plus wird zum Minus, und alle 10 Einträge sind sichtbar. scrollWidth 390, keine Seitenfehler.
- **Konsole:** nur die bekannten shop.app-Meldungen (CSP frame-ancestors, 2× 403).
- **Urteil: bestanden, kein Rückweg nötig.**
