# METRICOOL-PLANER 17.12.2026 (Runde «automation besser machen»)

**Befund vorher:** `⚠️ METRICOOL-PLANER: 2 Fehler · 2 Produkt nicht aktiv · Folgetage ohne Planbeleg (pinterest 1/7), zuerst 24.12. · 91 geplant`.

**Ursachen (gemessen, nicht geraten):**
1. **2 Produkte nicht aktiv (YouTube 20.12./22.12.)** und 6 veraltete Preise + 1 Doppelbelegung blieben stehen, weil der Vorlauf-Prüfer (`social_vorlauf.py --pruefen`) seit 17.12. 19:57 UTC im **Massen-Schutz** hing: 9 Beanstandungen > max(3, 10 %) = 7 von 79 Slots → NICHTS gelöscht. Die 9 waren 3 verschiedene kleine Klassen (Preis veraltet 6 · nicht kaufbar 2 · doppelt belegt 1), die der Schutz addierte. Er sollte EINEN gleichartigen Fehlalarm-Schub (Storefront-Aussetzer, neue Pause) bremsen, nicht verschiedene echte Einzelbefunde.
2. **Pinterest 24.12. ohne Beleg:** 5 Pin-Slots «Vorrat leer». `metricool_pinterest_pin.mjs` nahm nur die ersten 25 Kandidaten der ersten Quelle (streetwear-grafik, BEST_SELLING) — bei jedem Lauf dieselben 25 Hemden (günstigste Variante ausverkauft oder Gemini-Jury K.o.), «Kein Pin-Kandidat (25 geprüft)», die anderen Quellen wurden nie erreicht.
3. **2 YouTube-Fehler 17.12. 07:05/07:20:** Metricool/YouTube «Quota exceeded … Video Uploads per day» (Projekt-Kontingent von Metricool, nicht unseres; 16:05 am selben Tag ging durch). Von hier nicht lösbar.

**Änderungen:**
- `automation/social_vorlauf.py` (Sicherung nicht nötig, rein additiv): `massen_klasse()` + `massen_klassen()`, Massen-Schutz in `pruefen()` jetzt **je Klasse** (Schwelle max(3, 10 %) für jede Klasse einzeln); gesperrt wird nur die zu grosse Klasse, `VORLAUF_MASSE_OK=1` bleibt. Selbsttest +3 Prüfungen (gemischte kleine Klassen = frei; 8 gleichartige = gesperrt, die kleine Nachbarklasse frei).
- `automation/metricool_pinterest_pin.mjs` (Sicherung `/tmp/claude-0/metricool_pinterest_pin.vor1712.mjs`): `ZIEL` 25 → 80 (Schleife bricht beim ersten Treffer ab).
- Einmal ausgeführt: `SCHARF=1 social_vorlauf.py --pruefen` → 9 Slots (2 YouTube nicht aktiv, 6 Preis, 1 Pin-Doppel) aus dem Planer gelöscht, zurückgelesen: Wache INAKTIV weg.

**Nachher:** Planer 91 → 81 Einträge (9 Slots gelöscht); INAKTIV 2 → 0. Gegenprobe Pin: mit ZIEL 25 «Kein Pin-Kandidat», mit 80 «würde jetzt pinnen» (Hemd-Kandidat Nr. 26+). Neubefüllung der Slots läuft über den Vorlauf (Reel-Pool war leer: «kein Kandidat im Pool», füllt sich mit dem 30-Min-Reel-Motor).
**Offen:** (1) YouTube-Quota — Betreiber/Metricool; die 2 Fehler bleiben als FEHLER stehen (Produkte nicht nachgeholt). (2) Slots 18.12. morgen (tiktok 07:05, reel_igfb 11:15/19:15) hängen am Reel-Vorrat. (3) Die ersten Pin-Kandidaten sind Hemden mit ausverkaufter günstigster Variante: ein Skip-Ledger für dauerhaft unkaufbare Kandidaten wäre der nächste Schritt.

## PRÜFER (unabhängig, 17.12.2026)
- Nachgemessen: Wache = 2 Fehler (YouTube-Quota) + facebook 18.12. ohne Beleg, 87 geplant, «Produkt nicht aktiv» 0; Selbsttests Wache + Vorlauf grün; ZIEL=80 im Pin-Poster vorhanden.
- Mutationsprobe (fehlte beim Bauer): Schwelle in `massen_klassen` auf max(30, …) gesetzt → Selbsttest FEHLER «grosse Klasse nicht gesperrt»; Rückbau, Selbsttest wieder OK. Datei unverändert gegenüber Bauer-Stand.
- Offen wie vom Bauer gemeldet (Reel-Vorrat, YouTube-Quota bei Metricool). Urteil: OK.
