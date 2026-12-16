# Menü schlank (Handy-Schublade) — 16./17.12.2026 ~22:15–22:45 UTC

Anlass: `dropship/STARTSEITE-SCHLANK-1612.md` Vorschlag 1 — jede Seite trug die Handy-Menü-Schublade (`<header-drawer>`) mit 394 KB / 708 Links, dazu das Desktop-Mega-Menü 162 KB / 812 Links.
Live-Theme «LuxeStyle – Startseite 21.11.2026» (`gid://shopify/OnlineStoreTheme/214565814663`, role MAIN, vor dem Schreiben geprüft).

## Befund (Live-Dateien gelesen)
- Hauptmenü `main-menu`: 21 Punkte Ebene 1, 249 Ebene 2, davon 91 mit Unterliste, 547 Links Ebene 3. Alle 91 Eltern der 3. Ebene haben eine echte `/collections/…`-URL (58 COLLECTION, 33 HTTP auf /collections/).
- Die 91 Unterlisten der 3. Ebene = **208 KB / 547 Links** der 394 KB Schublade (Akkordeon-Modus, `drawer_accordion: true`).
- **Horizon rendert die Kopfleiste nach dem Laden ohnehin ein zweites Mal**: `sections/header.liquid` ruft `hydrate()` (section-hydration.js) → Section-Rendering-API → Morph nur in Elemente mit `data-hydration-key` (Schublade: `header-drawer-mobile`, Mega-Menü: `header-menu`). Gemessen: diese Antwort ist 678 KB und enthält die volle Schublade. In diesem zweiten Render ist `section.index` leer → das Snippet setzt `eager_loading = true` (Shopify-Doku: index ist nil bei Section-Rendering-API, im Editor und bei statischen Sections; in der Header-Gruppe beim Erst-Render gesetzt).

## Gewählte Lösung (Variante 1+2 kombiniert, ohne neues JS)
Nur `snippets/header-drawer.liquid`, nur der Akkordeon-Zweig der 3-Ebenen-Menüs (`automation/menue_schlank_1712.py`, Marke `LX-MENUE-SCHLANK-1712`):
- **Erst-Render** (eager_loading false): statt der Unterliste EIN Eintrag «Alles in «X» ansehen» (FR «Tout voir dans « X »», wie das Mega-Menü) → Link auf die Kollektion der 2. Ebene. Ohne JS bleibt so jede Ebene erreichbar.
- **Hydrierungs-Render** (eager_loading true) und Theme-Editor: volle Liste wie bisher → nach dem Morph ist das Menü **identisch mit vorher** (708 Links, gleiche Klassen/IDs).
- Voll gerendert bleibt eine Unterliste ausserdem, wenn darin ein Eintrag aktiv ist (`child_active`), bei Bilder-Menü (`render_link_image`) und für jedes andere Menü als `main-menu`.
- Abgewogen und verworfen: eigener Nachlade-Abschnitt per fetch (doppelter Mechanismus neben Horizons Hydrierung, Morph würde eingefügte Einträge wieder entfernen); nur Ebene 2 ohne Nachladen (Menü für Menschen schlechter); Desktop-Mega-Menü ebenfalls kürzen (würde Hover in den ersten ~1–2 s nach dem Laden ohne 3. Ebene zeigen — Auftrag verlangt Desktop unverändert, siehe «Nächste Stufe»).

## Vorher / nachher (curl iPhone, frisch gerendert mit `?_=Zeit`, Bytes entpackt)
| Seite | vorher | nachher | `<a>` vorher → nachher |
|---|---|---|---|
| Startseite `/` | 1'416'141 | 1'246'477 (−169,7 KB, −12 %) | 1'748 → 1'292 |
| Kollektion `/collections/uhren` | 1'999'879 | 1'830'215 (−169,7 KB) | 1'692 → 1'236 |
| Produkt `/products/luxestyle-gutschein` | 1'058'905 | 889'241 (−169,7 KB, −16 %) | 1'564 → 1'108 |
| `/fr` | — | 1'206'832 | — |
- Schublade selbst: 393'166 B / 708 Links → **223'556 B / 252 Links** (91 Rückfall-Links); FR 226'223 B, Texte französisch, Links `/fr/collections/…`.
- Hydrierungs-Antwort `?section_id=…header_section`: unverändert 393'166 B / 708 Links in der Schublade (gewollt: sie füllt die 3. Ebene).
- **HYPD `lp_audit_instant` mobil** (rendert JS, misst also den hydrierten Zustand): vorher 22:17 UTC onpage 87,46 · 182'802 B br · interne Links 921 · failed u. a. `large_page_size`; nachher 22:23 UTC onpage 90,39 · **170'961 B br (−6,5 %)** · interne Links 921 (gleich, weil nach der Hydrierung gemessen) · `large_page_size` nicht mehr in failed_checks. Neu in failed `canonical`/`seo_friendly_url` = nur mein Cache-Parameter `?_=` in der Prüf-URL. LCP/TTFB = Laborrauschen.
- Ehrlich: Für Menschen und für JS-rendernde Crawler bleibt die Linkzahl nach der Hydrierung gleich; gesenkt sind die Links im **ausgelieferten HTML** (−456 je Seite) und das Seitengewicht jeder Seite.

## Tests (Playwright, Chromium über tools/browser.mjs-Start, frisch mit `?_=`)
- **390 px, JS an:** Schublade öffnen → «Damen» → Akkordeon «Kleider nach Länge & Schnitt» → «Minikleider» sichtbar, Klick führt auf `/collections/damen-kleider-mini`; Schublade nach Hydrierung 708 Links, 0 Rückfall-Einträge; `scrollWidth 390 = innerWidth` (kein Seitwärts-Scroll); **0 Konsolen-/Seitenfehler**. Bild: Menü mit 3. Ebene offen, wie vorher.
- **390 px, ohne JS:** 252 Links, 91× «Alles in «…» ansehen» → z. B. `/collections/damen-kleider`.
- **390 px, Hydrierung blockiert** (`section_id` abgebrochen): Akkordeon öffnet, Rückfall-Link sichtbar und erreichbar (einziger Fehler «Failed to fetch» = der absichtlich blockierte Abruf).
- **1280 px:** Hover «Damen» → Mega-Menü offen, 63 Links + 4 Spaltenköpfe sichtbar, erster Link «Kleider» → `/collections/damen-kleider`; `scrollWidth 1280 = innerWidth`. Konsole: 2× 403 + CSP «Framing shop.app» = Shop-Login-Iframe von Shopify, nicht menübezogen (Menü-Dateien nicht beteiligt).
- **Besuchersicht (WebFetch /collections/uhren):** «Alles in «Kleider nach Länge & Schnitt» ansehen» u. a. ausgeliefert, «Minikleider» im (Desktop-)Menü vorhanden.
- Admin-Datei zurückgelesen (md5 2b176107a6), `--pruefen` ok, `theme_marken_wache.py` +2 Marken → 81 Marken / 0 Befunde.

## Rückweg
- `SCHARF=1 python3 automation/menue_schlank_1712.py --zurueck` — spielt `theme_backup/snippets__header-drawer.liquid.vor-menue-schlank-1712` zurück, nur wenn die Live-Datei noch genau unser Stand ist (sonst Hand-Abgleich mit der Sicherung).
- Danach die 2 Zeilen `LX-MENUE-SCHLANK-1712` / `{%- endfor -%}{%- endif -%}` in `automation/theme_marken_wache.py` streichen.

## Nächste Stufe (nicht umgesetzt, eigener Auftrag)
1. **Desktop-Mega-Menü (162 KB / 812 Links)** nach demselben Muster: `snippets/mega-menu-list.liquid` rendert die Spalten-Links (3. Ebene) nur, wenn `section.index == blank`; `header-menu.js` beobachtet Hydrierungs-Einfügungen bereits (MutationObserver für `--submenu-height`). Risiko: Hover in den ersten 1–2 s nach dem Laden zeigt nur «Alles in … ansehen» + Spaltenköpfe. Spart grob weitere ~110 KB je Seite. Test: Hover sofort nach `domcontentloaded` und nach Hydrierung, Höhe des Panels.
2. Die 91 inline `icon-plus`-SVGs der Akkordeons (~41 KB) durch eine CSS-Maske ersetzen — ändert die Optik nicht, aber Snippet-Eingriff an 2 Stellen.
3. Die Hydrierungs-Antwort (678 KB, auf jeder Seite einmal) bleibt; sie ist Horizon-Standard.

## Prüfung (unabhängig, 17.12.2026) — BESTANDEN
- Live-Theme 214565814663 «LuxeStyle – Startseite 21.11.2026» ist weiter MAIN. Diff Live-Datei ↔ Sicherung `theme_backup/snippets__header-drawer.liquid.vor-menue-schlank-1712`: nur die Marke, die 4 Schalter-Zeilen, der Ersatz-Link vor der `for`-Schleife und `{%- endif -%}` danach; Live == `anwenden(Sicherung)`. `--pruefen` ok.
- Browser (Chromium aus tools/browser.mjs, `?_=Zeit`), 390 px iPhone, DE und /fr: im Erst-HTML 91 Ersatz-Links, nach der Hydrierung 0 Ersatz-Links und 547 Links der 3. Ebene. Damen → «Kleider nach Länge & Schnitt» → 10 Links (Minikleider …); Klick auf «A-Linien-Kleider» → /collections/damen-kleider-aline. FR gleich: Femmes → «Robes par longueur & coupe» → «Robes trapèze» → /fr/collections/damen-kleider-aline. scrollWidth 390, Konsole 0 Fehler, 0 Antworten ≥ 400.
- Zufällige Links der 3. Ebene, HTTP 200: kleiderbuegel-schuhregale, zirkonia-strassringe, gesichtsreinigungsgeraete, /fr/ velotaschen-rucksaecke, haarschneider-trimmer, kinder-freizeitschuhe.
- 1280 px DE und FR: Hover «Damen» öffnet das Mega-Menü (Minikleider sichtbar), scrollWidth 1280. Konsole: 2× 403 = `shop.app/pay/hop` (Shop-Pay-Login-Iframe) + CSP «Framing shop.app» — gehört zu Shop Pay, nicht zum Menü.
