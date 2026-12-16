# Startseite schlank (HYPD-Hebel 5) — 16.12.2026 ~21:50–22:05 UTC

Anlass: `dropship/HYPD-MESSUNG-1612.md` Hebel 5 — GSC Startseite Pos. 8,1 → 14,6; Lab TTFB 1,99 s, LCP 2,73 s, 1,47 MB HTML, 37 H2, 921 interne Links, Bilder ohne alt.
Live-Theme «LuxeStyle – Startseite 21.11.2026» (`gid://shopify/OnlineStoreTheme/214565814663`, role MAIN). Die ganze Startseite ist EINE Section `luxe-edit-home` (+ `luxe-home-reviews`).

## Vorher (gemessen)
- **HYPD `lp_audit_instant` mobil 21:54 UTC:** onpage_score 84,53 · LCP 2,52 s · Warten (TTFB) 1,80 s · TTI 4,81 s · DOM fertig 5,70 s · HTML 1'476'068 B entpackt / 181 KB br · 921 interne Links · 28 blockierende Skripte · failed_checks u. a. `no_image_alt`, `high_waiting_time`, `large_page_size`.
- **curl (iPhone, frisch gerendert: server-timing processing 2'068 ms, db 1'630 ms, render 740 ms):** 1'411'462 B · 158 `<img>` · **138 ohne alt** · 154 lazy · 1 eager · 37 H2 · 1'796 `<a>`.
- **Wo die Bytes liegen (curl):** Kopf `<head>` 293 KB (209 KB Shopify-/App-Skripte, davon 107 KB Web-Pixel-Lader, 36 KB Judge.me-Einstellungen) · **Kopfleiste 598 KB = 42 %** (Handy-Menü-Schublade `header-drawer` 394 KB / 708 Links, Desktop-Mega-Menü 162 KB / 812 Links) · **Startseiten-Section 352 KB = 25 %** · Assistent 109 KB · Fuss ~51 KB.
- **Kartenzahl je Reihe (Live-Liquid + HTML):** Trends 20 (9 Hero-Pins + wechselnde, `limit: 20`), Streetwear 8, Glamour 8, Technik 8 (Betreiber 13.12.), «Mehr entdecken» 8, alle übrigen Bereichs-Reihen 4, Spotlight 2. Auf dem Desktop ist jede Karte sichtbar (`grid-template-columns: repeat(var(--lx-edit-columns))`), am Handy seitlich wischen. Eine Karte ≈ 2,2 KB (davon ~350 B Bewertungs-JSON).
- **Bilder:** Hero-Karte 1 `loading=eager fetchpriority=high` (LCP), alle Reihen-Bilder schon `loading=lazy` mit `widths`/`sizes` — Punkt (2) des Auftrags war bereits erfüllt.

## Geändert (SCHARF 21:57 UTC, zurückgelesen md5 ok)
Skript `automation/startseite_alt_1612.py` (Anker müssen exakt n-mal stehen, sonst wird nichts geschrieben; Marke `LX-STARTSEITE-SCHLANK-1612` oben in jeder Datei).
- `sections/luxe-edit-home.liquid` (13 Ersetzungen): alt = Produkttitel in Trends, Schmuck/Wohnen-Karten, «Mehr entdecken», Spotlight; alt = Kachelname (aus der Übersetzung, auf /fr französisch) in «Was passt zu dir?», Entdecken-Karten, Saison- und Budget-Kacheln.
- `snippets/lx-edit-karte.liquid`: alt = Produkttitel (Pool-Reihen Technik/Saison/Bereiche/Streetwear/Glamour).
- `sections/luxe-home-reviews.liquid`: alt = Produkttitel beim Produktbild unter den Bewertungen.
- Nicht angefasst: Hero-Pins (`home_hero_products`), Trends-Logik/`limit: 20`, `templates/index.json`, Reihenzahl, Lazy-Loading/LCP.

## Nachher (gemessen)
- **curl 21:59 UTC (frisch: processing 1'762 ms):** 1'416'127 B (+4,7 KB durch die alt-Texte) · 158 `<img>` · **2 ohne alt** (beide sind JS-Vorlagen im Text, keine echten Bilder) · 154 lazy · 37 H2.
- **HYPD `lp_audit_instant` mobil 21:59 UTC:** onpage_score **87,46** (vorher 84,53) · `no_image_alt` **weg** aus failed_checks · LCP 2,06 s · Warten 0,79 s · TTI 3,45 s (Zeitwerte schwanken von Lauf zu Lauf stark; die Änderung beeinflusst sie nicht — nur als Laborwert).
- **WebFetch (Besuchersicht):** Bilder tragen alt («Streetwear und Grafik», «Damenmode», «Dreifach LED-Makeup-Spiegel …»), 0 leere alt im gelesenen Teil.
- **Wächter:** `automation/theme_marken_wache.py` +4 Marken (`LX-STARTSEITE-SCHLANK-1612`, Trends-, Karten-, Bewertungs-alt), Lauf 79 Marken / 0 Befunde.

## Bewusst NICHT gemacht (mit Grund)
- **Karten reduzieren (24→12):** keine Reihe rendert mehr Karten als sichtbar — die grösste Reihe nach Trends hat 8, am Desktop alle 8 sichtbar; 8er-Reihen sind Betreiber-Entscheide (Streetwear 04.12., Technik 13.12.). Trends (20) trägt die Hero-Pins. Eine Kürzung 8→6 brächte ~18 KB (1 %). Ohne Nutzungsbeleg (Klicks je Reihe) keine Reihe entfernt.
- **HTML «deutlich kleiner» geht in der Startseiten-Section nicht:** sie ist nur 25 % der Seite. Leerzeilen-Kürzung brächte 21 KB, schlanke Bewertungs-JSON ~17 KB — zusammen < 3 %.

## Vorschläge (nächster Hebel, nicht autonom umgesetzt)
1. **Handy-Menü-Schublade (394 KB, 708 Links, auf JEDER Seite) nachladen statt mitrendern** — Unterebenen erst beim Öffnen per Section-Rendering-API. Spart ~28 % HTML jeder Seite und senkt die internen Links der Startseite von 921 auf grob 300. Globale Kopfleisten-Änderung → eigener Auftrag mit Browser-Test (Menü, /fr, Barrierefreiheit).
2. **TTFB/db-Zeit (db 1,3–1,6 s):** Startseite fragt ~20 Pool-Sammlungen + all_products ab. Messung mit Shopify Theme Inspector nötig, bevor Reihen umgebaut werden.
3. **Web-Pixel-Lader 107 KB im Kopf:** hängt an den zwei Custom-Pixeln (HYPD-Hebel 2, Betreiber-Klick) — ein Pixel weniger macht auch die Seite leichter.
4. HYPD meldet ~100× «closing tag mismatch» an den Produktkarten (vorbestehend, Ursache nicht geklärt) — bei Gelegenheit gegen das Karten-Markup prüfen.

## Rückweg je Datei
- Alle drei Dateien: `SCHARF=1 python3 automation/startseite_alt_1612.py --zurueck` (spielt `theme_backup/<datei>.vor-schlank-1612` nur zurück, wenn die Live-Datei noch genau unser Stand ist; sonst Hand-Abgleich).
  - `theme_backup/sections__luxe-edit-home.liquid.vor-schlank-1612`
  - `theme_backup/snippets__lx-edit-karte.liquid.vor-schlank-1612`
  - `theme_backup/sections__luxe-home-reviews.liquid.vor-schlank-1612`
- Danach die 4 Zeilen `LX-STARTSEITE-SCHLANK-1612`/alt in `automation/theme_marken_wache.py` streichen.
- Prüfen: `python3 automation/startseite_alt_1612.py --pruefen`.

## Nachmessung
GSC-Position der Startseite (Basis 28 T bis 13.12.: Pos. 14,6, 25 Klicks/98 Impr.) frühestens 30.12.2026 zusammen mit der Rizinus-Nachmessung.

## Prüfung (unabhängig, 16.12.2026 ~22:10 UTC) — BESTANDEN
- Live-Theme 214565814663 «LuxeStyle – Startseite 21.11.2026» (MAIN) gegen die drei Sicherungen `*.vor-schlank-1612` gediffed: nur Marken-Kommentar + alt-Änderungen (luxe-edit-home 13 Zeilen, lx-edit-karte 1, luxe-home-reviews 1). Liquid-Blockzahl (if/for/unless/case + end*) vorher = nachher; neue Variablen (`lx_world_alt`, `lx_discover_alt`, `lx_spotlight_product`) sind im Gültigkeitsbereich definiert; rohe `<img>` nutzen `| escape`.
- `templates/index.json`: 2 Sektionen (`luxe_home`, `luxe_reviews`), unverändert; `home_hero_products` 3× in der Section, Hero-Bilder `loading: 'eager'` + `fetchpriority: 'high'` (nicht lazy).
- curl frisch: 1'416'141 B, 158 `<img>`, 2 ohne alt (beide JS-Vorlagen), 154 lazy, das fetchpriority-Bild nicht lazy; 25 Bild-URLs stichprobenweise abgerufen: 25× HTTP 200.
- HYPD lp_audit_instant mobil 22:10 UTC: onpage_score 90,39, `no_image_alt` nicht mehr in failed_checks, broken_resources/broken_links false (LCP 2,72 s, TTFB 1,73 s = Laborrauschen). «closing tag mismatch» unverändert vorhanden (Altlast, s. Vorschlag 4).
