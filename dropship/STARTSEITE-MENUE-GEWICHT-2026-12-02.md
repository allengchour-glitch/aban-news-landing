# Menü-Gewicht im Header (gemessen 02.12.2026 06:14 UTC, iPhone-Kennung)

**Befund:** Das Menü im Header ist mit 556 KB und 1'477 Links der grösste Einzelposten JEDER Seite (43 % der Startseite, ~55 % der Elemente).
Die Ampel «STARTSEITE-GEWICHT: links 1680 > 920; ueberschriften 126 > 35» maß seit dem Theme-Wechsel (21.11.) nur noch dieses Menü, nicht die Startseite.

| Seite | HTML | Elemente (grob) | Header | Inhalt (`<main>`) |
|---|---:|---:|---|---|
| Startseite | 1.28 MB | ~8'700 | 556 KB · 1'477 Links | 153 Links · 116 Ü (1 H1, 24 H2, 91 H3 = Produkttitel) |
| Produktseite (Powerbank mit Schminkspiegel) | 1.06 MB | ~7'600 | 556 KB · 1'477 Links | – |

- Vor dem Theme-Wechsel (14.10., Stufe A): 2.46 MB · 833 Links · 30 Ü gesamt. Heute ist die Seite leichter (Fussleiste bei Byte 1.13 MB, weit vor Googlebots 2-MiB-Schnitt),
  aber das Menü ist mit den Kategorie-Bauten vom Oktober/November (Mode, Schmuck, Rucksäcke, Mega-Menü vom 27.10.) gewachsen.
- Aufbau: Desktop-Mega-Menü `lxm__*` (`snippets/mega-menu-list.liquid`, ~770 Links) **und** mobiler Drawer `menu-drawer__menu-item` (`snippets/header-drawer.liquid`, 675 Links).
  747 einzigartige Ziele, 675 davon doppelt. Mobil (77 % des Verkehrs) steht das Desktop-Menü ungenutzt im DOM, am Desktop der Drawer.
- Zum Vergleich: Lighthouse warnt ab ~800 Knoten («Übergrosse DOM-Grösse»), Fehler ab 1'400. Eine echte PageSpeed-Messung war am 02.12. nicht möglich
  (Quota des öffentlichen Google-Kontingents erschöpft) — die Wirkung auf Ladezeit/INP ist also NICHT gemessen, nur die Grösse.

## Optionen (Betreiber-Entscheid, nichts davon wurde geändert)

1. **Desktop-Mega-Menü als `<template>` ausliefern** und erst bei der ersten Mausbewegung/Tastatur/Leerlauf einsetzen, nie auf Touch-Geräten (`(hover:hover) and (pointer:fine)`).
   Mobil ca. −2'000 Elemente je Seite, HTML-Bytes gleich, keine sichtbare Änderung. Risiko: Desktop-Hover-Verhalten von Horizons `header-menu.js`; vorher im Vorschau-Theme testen
   (Duplikat des Live-Themes, Vorschau-Link), nicht im Live-Theme.
2. **Menü per Section-Rendering-API nachladen** (erst bei Desktop-Interaktion): spart auch Bytes, grösserer Umbau.
3. **3. Menü-Ebene im Desktop-Menü kürzen**: sichtbare UX-Änderung, nur mit Betreiber-Ja.

## Messgerät (geändert 02.12.)

`automation/startseite_gewicht.py` trennt jetzt Kopf (Menü) und Inhalt und zählt beides einzeln (Ledger `dropship/_startseite_gewicht.tsv`, vier neue Spalten hinten).
Grenzen = Messwert + Luft: Kopf ≤ 1'700 Links / 650 KB, Inhalt ≤ 200 Links / 140 Ü, Gesamt ≤ 1.6 MB, Fussleiste ≤ Byte 1.4 Mio.
Die alten Gesamtgrenzen (920 Links, 35 Ü) sind gestrichen. Wächst das Menü um mehr als ~15 %, meldet die Ampel wieder.
`startseite_schlank_patch.py` gegen das neue Live-Theme (214565814663) geprüft: 12/12 Bausteine gesetzt (A3 im Stand «lx-varlinks-2026-10-19»).

## Kollektionsseiten und das 2-MiB-Budget (gemessen 02.12. 14:06 UTC, Runde «weiter»)

Das Menü steht auf JEDER Seite, also auch auf den grossen Kollektionen. Googlebot liest nur die ersten 2 MiB (2'097'152 B unkomprimiert); dahinter fehlen Fussleiste,
Rechtstexte-Links und im schlimmsten Fall die letzten Produktkarten. Gemessen mit iPhone-Kennung, frisch gerendert (processing 0.8–1.8 s):

| Kollektion | Gesamt | Fussleiste ab Byte | Luft bis 2 MiB | Luft bis Ziel 1.95 M |
|---|---:|---:|---:|---:|
| schuhe | 1.886 MB | 1'731'591 | 365 KB | 218 KB |
| elektronik-technik | 1.970 MB | 1'815'206 | 281 KB | 135 KB (≈ 178 Menüeinträge) |
| beauty-pflege | 1.933 MB | 1'778'280 | 318 KB | 172 KB |
| damen-mode | 1.582 MB | 1'427'198 | 669 KB | 523 KB |

Je Menüeintrag rund 0.75 KB (zwei Renderings à ~377 B je Link: Desktop-Mega-Menü + Drawer). **Wer das Menü weiter wachsen lässt (Kategorie-Bauten, `menue_unterkat_ordnen.py`,
`kategorien_anlegen.mjs PHASE=menue`), verbraucht dieses Budget:** vor jedem `menuUpdate` die Zeile «KOLLEKTION-GEWICHT» lesen; sie nennt die Zahl der Einträge, die auf der
engsten Seite noch Platz haben, und steht ⚠️, sobald eine Fussleiste hinter Byte 1.95 Mio. beginnt.

**Wichtig für die Optionen oben:** Option 1 (`<template>`) senkt nur die DOM-Elemente, **nicht die HTML-Bytes** — sie hilft beim 2-MiB-Budget nicht. Bytes sparen nur Option 2
(Menü per Section-Rendering-API nachladen) und Option 3 (3. Ebene kürzen). Wird das Budget knapp, ist das der Entscheid für den Betreiber.

Messgerät: `automation/kollektion_gewicht.py` (Selbsttest 21 Fälle, 8/8 Mutanten), täglicher Block im Aufseher, Verlauf `dropship/_kollektion_gewicht.tsv`.
Challenge-Antworten (Cloudflare, ~13 KB) und Cache-Kopien (processing < 100 ms) zählen nicht und lösen keinen Alarm aus.
