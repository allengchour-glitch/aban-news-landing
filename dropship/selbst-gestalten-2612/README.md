# «Selbst gestalten» überarbeitet und 10 Index-Seiten (26.12.2026)

Besitzer 26.12.: «selbstgestalten und 10 index heute diesmal du machen». Auslegung (meine, nicht bestätigt): den Bereich
«Selbst gestalten» verkaufsfertig machen und die zehn Index-Seiten des Tages selbst wählen und melden, soweit das von hier geht.

## Gemessen vorher (Handy 390 px, live)
- `/collections/selbst-gestalten-1?view=luxe-gestalten` (Ziel aller Startseiten-Links): zuerst ein Filterformular über einen ganzen
  Bildschirm, dann 24 leere Muster ohne Preis; die 16 kaufbaren Artikel mit Druckbeispiel und Preis erst ab rund 4 700 px. Höhe 8 319 px.
- Produktseiten mit Farbwahl öffneten mit dem leeren Muster statt mit dem Druckbeispiel.
- 13 von 16 Texten mit zerhacktem Block «Details auf einen Blick», französische Sätze im deutschen Text (Tasse, Poster, Stoffbeutel,
  iPhone-Hülle), beim T-Shirt kaputtes HTML (`<öl>`), 9 mal «nach Erhält».
- `sg-wohnen` (Poster, Notizbuch, Mauspad) war seit 24.11. nicht im Onlineshop (`autopilot2 hid a collection`) und leitete auf Bestseller.
- Startseite: gestellte Szene mit Cap, Rucksack und Kissen, die es nicht zu kaufen gibt.
- Editor auf dem neuen Theme: Shirt, Tasse, Hoodie bis zum Warenkorb grün (`theme-2212/editor/test.mjs live kurz`, Uploads abgefangen).

## Live geschrieben und zurückgelesen
1. **16 Artikeltexte DE + FR** (`inhalt.py`, `bauen.py` → `neu.json`, `texte_schreiben.mjs`): Einleitung, drei Schritte, echte
   Produktdetails als Tabelle, ein interner Link. Der Gestalter-Block ist Zeichen für Zeichen gleich (geprüft). Neue Suchbeschreibungen.
2. **Reihenfolge und Titelbilder** (`ordnung.mjs`): beide Übersichten von Hand sortiert (Nachfrage zuerst), bei Stoffbeutel, Aufkleber und
   Umhängetasche ein besseres erstes Bild. Alter Stand `sicherung/ordnung.json`.
3. **`sg-wohnen` wieder online** (9 Kanäle), 9 Weiterleitungen für ausgemusterte Gestalten-Artikel (vorher 404) (`pub2.mjs`, `pub3.mjs`).
4. **iPhone-Hülle**: Adresse ohne ® → `/products/iphone-huelle-selbst-gestalten`, alte Adresse 301. Seite «Selbst gestalten» DE + FR ohne Caps,
   Knöpfe zeigen auf die neue Übersicht. Texte von `sg-alle` und `✏️-selbst-gestalten` nennen nur noch, was es gibt (`rest.mjs`).

## Theme (Dateien in `neu/`, Rückweg in `sicherung/`)
- `sections/lx-gestalten.liquid` (neu): Titel, drei Schritte, Kategorien, 16 Artikel mit Bild und Preis, vier Antworten, Beschreibung.
- `sections/luxe-clothing.liquid`: Schalter «zugeklappt», der Modellkatalog steht geschlossen darunter und lädt erst beim Öffnen.
- `snippets/product-media-gallery-content.liquid`: Gestalten-Artikel öffnen ohne Variante in der Adresse mit dem Titelbild.
- `sections/lx-home-hell.liquid`: sechs Kacheln mit echten Druckbeispielen, Links auf die Unterseiten.
- `snippets/luxe-studio-navigation-link.liquid`: Menülink ohne `?view=`.
- `templates/collection.luxe-gestalten.json`: neue Reihenfolge. Danach `templateSuffix` «luxe-gestalten» für die sechs Sammlungen setzen,
  damit die saubere Adresse dieselbe Ansicht zeigt.
- Geprüft im Test-Theme `217062015367`: erster Artikel bei 604 px, Höhe 4 422 px, Farbwechsel wie bisher, DE/FR/IT, 390 und 1280 px, 0 JS-Fehler.
- **LIVE 26.12.2026, 17:05 UTC** (Freigabe des Besitzers für genau diesen Schreiblauf): `live_sg.mjs`, sechs Dateien zurückgelesen GLEICH, danach `suffix.mjs`
  für die sechs Sammlungen. Live geprüft: Startseite → Kachel → Kategorie → Artikel → Gestalter, 390 und 1280 px, DE und FR, 0 JS-Fehler.
- Rückweg: Dateien aus `sicherung/` ins Live-Theme schreiben, `ZURUECK=1 node suffix.mjs`.

## Zehn Index-Seiten (`index-zehn.txt`)
- **Bing, ChatGPT-Suche, DuckDuckGo:** 25 Adressen per IndexNow gemeldet, HTTP 200 (26.12. ca. 15:20 UTC), die sechs Übersichten und die Startseite nach dem Umbau noch einmal.
- **Google:** Der Knopf «Indexierung beantragen» hat keine Schnittstelle. Auftrag für Muse liegt im Drive-Postfach
  (`CLAUDE_2026-12-26_1700_google-indexierung-10-seiten`), Muse braucht dafür das Ja des Besitzers im Hauptchat.
- **Messweg ohne Search Console:** Firecrawl-Suche `site:luxestyle.ch selbst gestalten` zeigt Google-Treffer (Adressen mit `srsltid`).
  Treffer sind verlässlich, «kein Treffer» nicht: Einzelabfragen mit vollem Pfad blieben auch bei indexierten Seiten leer.
  `sg-trinken` und `sg-accessoires` stehen mit alten Titeln im Index.

## Ungemessen
Wirkung auf Käufe und Rang, echtes Handy, Safari. Nachmessen 13.01.2027 (Landungen und Warenkörbe der 16 Artikel).

## Lehren
- Eine Sammlung kann gute Texte haben und trotzdem nicht online sein: vor jeder Index-Liste HTTP-Status und Kanal prüfen.
- `collections['handle'].url` ist bei nicht veröffentlichten Sammlungen leer, der Link zeigt dann ins Nichts.
- Die Umlaut-Automatik hat HTML-Tags (`<öl>`) und Wörter («Erhält», «Wäre») verändert: nach Textläufen darauf prüfen.
