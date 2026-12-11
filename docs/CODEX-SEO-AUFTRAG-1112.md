# SEO-Auftrag für Codex · 11.12.2026

Betreiber 11.12.: «kannst du codex verbesserungen für seo geben». Regeln und Zugänge: `AGENTS.md` und `docs/UEBERGABE-CODEX-0812.md` (§2 Arbeitsweise, Shop-Schreiben nur mit Trockenlauf, Sicherung, Rücklesen).

## Gemessener Stand (nicht neu behaupten, nur nachmessen)
- Google-Treffer: fast alle sind Produktseiten auf Position 41–100. Kollektionen fehlen bei den grossen Suchbegriffen (`dropship/OPENSEO-START-2026-10-10.md`).
- 85 Kollektionstexte (Zufallsversuch 80 behandelt / 86 Kontrolle, 07.12.): Basis 3 Monate bis 02.12. = 2'171 Impressionen, 41 Seiten, 1 Klick. Messungen 19.12., 21.12., 28.12. liegen bei Claude (Erinnerungen); NICHT vorher die Kontrollgruppe anfassen.
- Index-Anträge wirken: Runde 10 (08.12.) = 9 von 10 indexiert, Crawl nach ~1 Tag. Offen: `collections/smartwatches-anruf` («unknown», in 3 Tagen prüfen, nicht erneut anbieten).
- Index-Runden macht der Betreiber per Klick (Search Console «Indexierung beantragen», nur eingeloggt); Ablauf Skill `betreiber-seite` Abschnitt A, Werkzeug `tools/index_runde.py`.

## Aufgaben (nach Nutzen sortiert)
1. **Interne Verlinkung stärken:** Kollektionen und Ratgeber auf der Startseite und in den Fusszeilen-Menüs höher gewichten; jeder Ratgeber verlinkt auf seine Kollektion und 3–5 Produkte, jede Kollektion auf 1–2 Ratgeber. Zuerst messen (Anzahl eingehender interner Links je Ziel), dann ändern, dann nachmessen.
2. **Ratgeber ausbauen statt Einzelprodukte:** pro Woche 2–3 Ratgeber zu Begriffen mit Nachfrage (OpenSEO `research_keywords`, CH/de; ab 2'000 Credits Betreiber fragen). Themen vor Weihnachten: Geschenke, Winter, Smartwatch, Drohne, Beamer. Keine Heilversprechen, keine erfundenen Tests.
3. **Produktseiten mit Position 41–100 anheben:** Top-30 nach Impressionen (GSC über OpenSEO `get_search_console_performance`) — Titel mit Suchbegriff vorne, Meta-Beschreibung mit Nutzen, Textblock ≥ 150 Wörter. Zuerst 5 als Versuch mit Kontrollgruppe.
4. **Strukturierte Daten:** Product-Snippets melden «Missing aggregateRating/review» (z. B. `products/tasse-zum-selbstgestalten`); nur echte Bewertungen (Judge.me), nichts erfinden. Merchant-Listings: shippingDetails/hasMerchantReturnPolicy prüfen (Google liest sie teils aus dem Merchant Center, nicht aus dem Theme).
5. **Indexierung ohne Betreiber-Klick:** Sitemap-Einreichung und IndexNow (`submit_indexnow_urls`) für neue/geänderte Seiten nutzen; «Discovered – currently not indexed» heisst meist zu wenig interne Links/Gewicht (Punkt 1).
6. **Hygiene:** doppelte/dünne Kollektionen (< 15 Produkte, < 400 Zeichen Text) auf noindex oder zusammenlegen; Canonical- und Redirect-Ketten prüfen; Audit-Crawler-Signatur läuft am 08.01.2027 ab.

## Regeln
- Messgerät zuerst (Skill `messgeraet-zuerst`): Vorher-/Nachher-Zahl, Selbsttest mit Gegenprobe.
- Öffentliche Seite mit WebFetch prüfen, nicht mit eigenem curl (Cache-Falle, siehe CLAUDE.md).
- Nach jeder Massenänderung: Wächter im Aufseher, der auch neue Importe erfasst.
- Ergebnis ins Tagesprotokoll `dropship/codex-social/antwort/CODEX-LUXESTYLE-<JJJJMMTT>.md`; dem Betreiber höchstens 3 Zeilen.
