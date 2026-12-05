# Pinterest-Regal «Glamour & Glitzer» (05.12.2026)

Anlass: Betreiber «printerest sachen auch in unser shop» + «mach du alles» (05.12. abends), Anschluss an das Streetwear-Regal vom 04.12. Trends: Pinterest Predicts 2026 (Glamoratti, Brooched, Extra Celestial, Laced Up, Vamp Romantic),
gezählt gegen den Katalog in `dropship/PINTEREST-TRENDS-0512.md`.

**Auswahl:** `pool_bauen.py` (Selbsttest 14 Fälle) → 240 Kandidaten aus 1'212 eindeutigen Treffern (Schmuck-/Accessoire-Wort + Glamour-Wort im Titel; ohne Kinder, Haustier, Kostüm, Marken, Saison, Edelmetall-Angaben 925/Sterling/Echtgold/Karat,
Sperr-Tags; CHF 12.90–59.90; ≥ 3 Bilder) → Kontaktbögen mit 330 px je Bild, 12 je Bogen → **Bogen 1–12 (144 Kandidaten) einzeln gesichtet, 87 gewählt (45 Stufe A, 42 Stufe B)**. Verworfen (Auswahl-Kriterien):
Schrift/Wasserzeichen/Marke im Hauptbild («Birthstone Styles … 14K Gold», «FAIRY KISS», «ZHUO JIANG», «WEIMIAO.JEWELRY», «@Beautyupdate», «boonee», Etikett «SILVER 925/1000 … JPY5670», Masszeichnungen, chinesische Beschriftung, Rezepttext im Hintergrund),
**Titel ≠ Bild (rund jeder vierte Kandidat: die CJ-Titel gehören oft zu einer anderen Variante)**, KI-Renderings, Heil-/Chakra-Armbänder, Uhren (Armband**uhr** trifft das Schmuckwort), Körperketten am Strand, Cosplay-Schleifen, Gold-/Silber-Versprechen.
Nicht gesichtet: Bögen 13–20 (96 Kandidaten) und die übrigen ~970 des Pools.

**Gebaut** (`anlegen.py`, Trockenlauf Vorgabe, `LIVE=1`): Tags `look-glamour` + `start-geprueft-0512` (87), `look-glamour-start` (40 der Stufe A); Sammlung `glamour-glitzer` («Glamour & Glitzer», MANUAL, 6 Kanäle, FR-Text registriert) und Pool
`startseite-pool-glamour` (nur Onlineshop); Reihenfolge: Stufe A vor B, innerhalb abwechselnd Brosche/Ohrringe/Armband/Kette/Ring/Haar/Tasche. `startseite.py` (Trockenlauf Vorgabe, `LIVE=1`): Snippet `snippets/lx-edit-glamour.liquid`
(Kopie der Streetwear-Reihe, Fenster 16 aus dem Pool, alle vier Stunden ein anderes), Aufruf in `sections/luxe-edit-home.liquid` direkt hinter dem Streetwear-Aufruf, Schlüssel `luxe_home.extra.glamour_{eyebrow,heading,intro}` in de/fr/en.default.
Sicherungen `theme_backup/*.vor-glamour-0512`, Prüfsummen `stand.json`. **Messung vorher:** 0 von 87 durch die Startseiten-Sperrliste (`lx_trend_stops`, `lx-rot-ok`) blockiert.
**Live geprüft** (Firecrawl, `maxAge:0`, 05.12. ~21:00 UTC): `/collections/glamour-glitzer` und `/fr/collections/glamour-glitzer` (Titel, 28 Produktlinks auf der ersten Seite), Startseite: Reihe «Trend-Looks · Glamour & Glitzer» direkt nach der Streetwear-Reihe mit Karten.

**Rückbau:** erst `ZURUECK=1 LIVE=1 python3 dropship/glamour-0512/startseite.py` (spielt Abschnitt + drei Sprachdateien zurück, löscht das Snippet; bricht ab, wenn die Dateien seither verändert wurden), dann `ZURUECK=1 LIVE=1 python3 dropship/glamour-0512/anlegen.py` (löscht beide Sammlungen, nimmt die drei Tags weg).
**Offen:** Pins für das Regal (die Gemini-Jury ist leer: `pin_sichtung.py` aus dem Streetwear-Ordner als Muster, Sichtung in 1000 px); Menü-Eintrag (nicht angefasst, `menuUpdate` ersetzt den ganzen Baum); weitere Stücke: Tag `look-glamour` + `start-geprueft-0512` (Startseite: + `look-glamour-start`);
Nachmessen in 14 Tagen (19.12.): Besuche/Klicks auf `/collections/glamour-glitzer` und Bestellungen daraus.
