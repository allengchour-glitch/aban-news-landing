# REEL-VORRAT: Fehlalarm bei vollem 7-Tage-Planer (17.12.2026 ~21:40 UTC)

**Befund (vorher):** `⚠️ REEL-VORRAT: ready 0 postbar (cj 0 · bild 0) · Bedarf 12 h 5 → Lücke 5 · 24 h gepostet 37 von 9 · Bild-Vorrat 0 < Tagesbedarf 7 ⚠️`.
**Gemessen:** Planer (`dropship/_vorlauf_plan.json`) hatte alle 49 Video-Slots bis 24.12. 19:15 UTC belegt (tiktok 21 · youtube 14 · reel_igfb 14), offen nur 5 Pins. Reel-Motor 24 h: 11 Läufe, CJ gefragt 88 → mit Video 61 → ready 28 (Ausschuss: schnitt 14, Fremdmarke 9, Meisterwerk 4, Jury 4). Bild-Deckel heute 9/9 ready.

**Ursache:** kein Engpass (nicht CJ-Punkte, nicht Deckel, kein Motorfehler). Der Vorlauf (`social_vorlauf.py`, rollend 7 Tage) frisst jedes fertige Reel sofort in einen Metricool-Termin; «ready 0» ist dort der Sollzustand. Die Wache kannte den Planer nicht und zählte `posted_at` (= Moment des Einplanens) als «gepostet»: 37 statt 9 war die Auffüllung des Fensters, nicht Veröffentlichung. Echte Befunde gingen darin unter: 1 YouTube-Slot (07:20 Zürich) im Planer-Status «fehler» (Metricool «Quota exceeded»).

**Änderung:** `automation/reel_vorrat_wache.py` (Sicherung `/tmp/claude-0/reel_vorrat_wache.vor1712.py`): neue `planer_lage()` liest den Planer (Stand ≤ 6 h, sonst alte Rechnung = fail-open). Mit Planer: Bedarf = OFFENE Video-Slots in 12 h; Ist = belegte Slots mit Termin in den letzten 24 h, Soll = in 24 h fällige Slots; Bild-Mangel zählt nur bei offenen Video-Slots. Neue Warnungen: offener Slot ≤ 24 h, Planer-Horizont < 24 h, Planer-Fehler 24 h (mit Kanal). Kadenz, Poster, Vorlauf unverändert.

**Nachher:** `REEL-VORRAT: ready 0 · Bedarf 12 h 0 gedeckt (Planer) · 24 h gelaufen (Planer) 6 von 7 · Planer 49 Slots belegt bis 24.12. 19:15 UTC · offen 7 T 0 · Planer-Fehler 24 h 1 ⚠️ (youtube 1)` — Warnung jetzt wegen des echten YouTube-Fehlers.
**Gegenprobe:** `--test` 53 → 70 Prüfungen grün; alte Rechnung (planer=None) warnt auf derselben Lage weiter (Köder), neue nicht. Mutationsprobe: 6 Mutanten (Bedarf auf abzug, Bild-Bedingung, 3 Warn-Terme) — alle vom Test erkannt (zwei erst nach Verschärfung).

**Offen:** (1) YouTube «Quota exceeded» (Metricool/YouTube-Tageskontingent, 2 Fehler am 17.12.) — Betreiber/Quota prüfen, nicht von hier lösbar. (2) PRÜFER-SCHUTZ Vorlauf: 9 von 77 Slots beanstandet, nichts gelöscht (wartet auf `--pruefen` DRY + `VORLAUF_MASSE_OK=1`). (3) 5 Pin-Slots offen («Vorrat leer») = andere Klasse.
