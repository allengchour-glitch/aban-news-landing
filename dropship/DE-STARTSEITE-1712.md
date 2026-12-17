# DE-Startseite (17.12.2026, Marke LX-DE-START-1712)

**Fazit:** Startbereich «Jetzt auch in Deutschland» ist im Live-Theme eingebaut, aber nur für Land DE/AT/FR sichtbar. Weil die Märkte DE/AT/FR ENTWURF sind, sieht ihn heute niemand. Er erscheint mit der Live-Schaltung. CH/LI bekommen keinen Byte davon (Bedingung `localization.country.iso_code`, geprüft: Startseite CH ohne `data-lx-de-start`).

## Was
| Teil | Wo | Stand |
|---|---|---|
| Smart-Kollektion «Neu in Deutschland: unsere Auswahl» | `gid://shopify/Collection/762256589191`, Handle `de-auswahl`, Regel Tag = `markt-de-test` | 50 Produkte, Sortierung MANUAL (Mode/Schmuck/Uhr/Accessoire gemischt), auf Online Store publiziert, **`seo.hidden = 1`** (noindex, kein Sitemap-Eintrag, gemessen `noindex,nofollow`) |
| Snippet | `snippets/lx-de-start.liquid` (Live-Theme 214565814663) | Überschrift je Land (DE/AT/FR), 4 Chips, 8 Karten aus `collections['de-auswahl']`, Knopf «Alle 50 ansehen», Trust-Zeile; Französisch bei Locale fr |
| Render-Zeile | `sections/luxe-edit-home.liquid`, direkt nach dem Hero (vor `lx-atelier-start`) | keine neue Section (25er-Limit) |
| Werkzeug | `automation/de_start_1712.py` | Trockenlauf, `SCHARF=1`, `--zurueck [--mit-kollektion]`, `--pruefen`, `--selbsttest` (31/31, auch als Kopie) |

Zurückgelesen: Snippet ✓, Section md5 `bd67387f…` → `6d956483…`, `--pruefen` = «DE-START: aktiv ✓».

## Inhalt (nur belegte Aussagen)
- Preise in Euro inkl. MwSt. (Preisliste DE +19 %, `DE-TEST-1712.md`).
- Versand 5,90 € · gratis ab 60 € (Plan `DE-TEST-1712.md`, `recht/agb_versand_zusatz_de.md`, gleich für AT/FR laut `EU-3-LAENDER-1712.md`).
- 14 Tage Widerrufsrecht (`recht/widerrufsbelehrung_de.md`; keine 30 Tage).
- Sicher zahlen: Karte, PayPal, Klarna (kein TWINT, kein Apple Pay genannt).
- Trust: EU-verantwortliche Person EldrisAi OÜ, Tallinn; Versand direkt aus China, in der Regel 10–20 Werktage, mit Sendungsnummer.
- Kollektionstext: was (50 Stücke aus dem Schweizer Sortiment), Lieferzeit ehrlich, 14 Tage Widerruf, du-Form. Prüfer 17.12.: «in der Schweiz gefragt und gut versendbar» gestrichen (Auswahl hat 1 Kauf/90 T, 13 ohne Signal, Linien teils nur geschätzt); alter Text in `theme_backup/kollektion_de-auswahl.beschreibung.vor-pruefer-1712.html`.

## Design
Theme-Tokens aus `luxe-edit.css` (`--lx-ink #292722`, `--lx-cream`, `--lx-serif`, `--lx-sans`), dunkles Band mit warmem Glanz, Serif-Titel mit kursivem Land, Flaggen-Symbol. Handy: Chips 2×2, Karten-Reihe zum Wischen (Scroll-Snap), Knopf volle Breite. Desktop: Titel links, Chips 2×2 rechts, 4×2 Karten. Bilder 4:5 mit fester Box (keine Layoutverschiebung), erstes Bild eager, Rest lazy, alt = Bild-Alt oder Titel. Keine Fremdbibliothek.

## Sichtprüfung
DE ist live nicht aufrufbar und die Theme-Bibliothek ist voll (20 Themes, keine Kopie möglich). Darum: erzwungene Vorschau-Fassung (`--vorschau-snippet`, Schalter `LX-DE-VORSCHAU-ERZWUNGEN`) als **nicht gespeicherter Entwurf** (theme_bash, nie committed) im unveröffentlichten Theme 214532882823 «Modellvergleich 21.11.2026», Screenshots über `theme_screenshot`, danach Entwurf entfernt (pending = leer). Im Live-Theme gibt es den Schalter nicht (Selbsttest + `--pruefen` prüfen das). Die Vorschau zeigt CHF, weil sie im CH-Kontext rendert; im DE-Kontext rechnet `| money` in EUR.

Screenshots (Scratchpad, flüchtig):
- `/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/de_mobil_v1.png`, `…/de_desktop_v1.png` (erste Fassung)
- `/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/de_mobil_v2.png`, `…/de_desktop_v2.png` (final: Chips 2×2, Glanz statt Streifen, «Alle 50 ansehen»)

## Rückweg
1. `SCHARF=1 python3 automation/de_start_1712.py --zurueck` (Render-Zeile raus, Snippet löschen); mit `--mit-kollektion` auch die Kollektion löschen.
2. Ohne Skript: `theme_backup/sections__luxe-edit-home.liquid.vor-de-start-1712` (md5 `bd67387f2754f86e606af90db359e342`) per `themeFilesUpsert` zurückschreiben, `snippets/lx-de-start.liquid` per `themeFilesDelete`, Kollektion per `collectionDelete(762256589191)`.

## Offen
- Bei Live-Schaltung: `seo.hidden` der Kollektion auf 0 setzen (oder Metafeld löschen), DE-Storefront-Probe: Band sichtbar, Preise EUR, 8 Karten aus dem DE-Katalog (die Produkte müssen in Publikation 412380397959 stehen, sonst bleibt die Reihe leer — das Snippet blendet sich dann ganz aus).
- Lieferzeit: Band/Kollektion sagen 10–20 Werktage, der AGB-Entwurf `recht/agb_versand_zusatz_de.md` sagt 7–12. Vor dem Start angleichen (eher 10–20 lassen).
- Zahlarten erst nennen, wenn sie im DE-Markt freigeschaltet sind (Betreiber-Schritt 11); Text sagt Karte/PayPal/Klarna.
- `--pruefen` ist noch nicht im Aufseher verdrahtet.
- Uhren-Karte 3 (Herren-Uhr mit Automatikwerk) zeigt das Fremdlogo «Dianpai» auf dem Zifferblatt; vor dem DE-Start prüfen, ob das zur Marken-Frage (Elektro/Marken) passt, sonst die Reihenfolge ändern.
- Die Kollektion ist für CH unter `/collections/de-auswahl` erreichbar (CHF-Preise, Text nennt Deutschland), aber nirgends verlinkt und noindex.
