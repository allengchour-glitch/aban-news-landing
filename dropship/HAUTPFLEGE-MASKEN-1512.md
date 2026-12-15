# Hautpflege-Masken (15.12.2026) — Folgeaufgabe 9, erster Teil

**Befund (gemessen):** 998 aktive Produkte mit Tag `hautpflege`, davon 137 mit «Maske» im Titel; 30 davon sind keine Hautpflege
(Staub-/Atemschutz, Sport/Höhentraining, Velo/Ski/Kälte, Stoffmaske, Gesichtsschild, Halloween/Kostüm, Accessoire). Sie standen in
`hautpflege-tools` (Regel TAG=Hautpflege) und `hautpflege-skincare` (TAG beauty UND hautpflege) sowie über `beauty` in `beauty-pflege`.

**Ursache:** `automation/cat_tags.mjs` Zeile «gesichtsmaske → ['beauty','hautpflege']» ohne Ausnahme.

**Fix:**
- Quelle: `cat_tags.mjs` → `MASKE_NICHT_HAUT` / `istMaskeNichtHaut()` nimmt `hautpflege` (und `beauty`, falls keine andere Beauty-Regel traf)
  wieder weg. Kanarien im `--test` (5 echte Pflegemasken bleiben, 8 Schutz/Kostüm raus); Mutationsprobe auf Kopie: Ausnahme aus → 8 FEHLER.
- Bestand: `SCHARF=1 node automation/hautpflege_masken_wache.mjs` → 30 Produkte, Tags `hautpflege`+`beauty` entfernt, zurückgelesen 0 übrig;
  Ledger `dropship/_hautpflege_masken_entfernt.tsv` (Rückweg: Tags wieder setzen).
- Handliste: `dropship/hautpflege_masken_extra.txt` (8 Titel, die die Regel nicht kennt).
- Wächter: Tagesprüfung `HAUTPFLEGE-MASKEN` in `tools/taegliche_pruefungen.py` (nur melden, ⚠️ bei > 0).

**Vorher/nachher:** 30 → 0 falsch einsortiert (Nachmessung 16:5x UTC).

**Offen:** Titelregeln «Gesichtsmaske» in den Kollektionen `hautpflege` und `beauty-hautpflege` (ODER-Regeln) ziehen Kostüm-/Schutz-
«Gesichtsmasken» weiter per Titel herein (z. B. «Gesichtsmaske Totenkopf Clown») — ODER-Regeln kennen kein «nicht»; Lösung bräuchte
Umbau auf Tag-Regel. Zweiter Teil von Folgeaufgabe 9 (hautpflege-tools ≈ hautpflege-skincare zusammenlegen) bleibt offen.

## Teil 2 (15.12. abends): Typ, Titel und Beauty-Tag
- 41 Masken: Produkttyp «Hautpflege»/«Damenmode» → «Sport & Outdoor» (Schutz/Sport), «Kostüme & Verkleidung» (Halloween/Party), «Accessoires» (Latex-Augenmaske);
  Tag `beauty` bei 11 entfernt; 12 Titel ohne «Gesichtsmaske» (die Titelregeln von `hautpflege`/`beauty-hautpflege` zogen sie sonst herein),
  z. B. «Staubdichte Gesichtsmaske Schwarz» → «Staubschutzmaske Schwarz», «Gesichtsmaske Totenkopf Clown» → «Maske Totenkopf Clown».
  SEO-Titel mitgezogen. Ledger mit allen Altwerten (Rückweg): `dropship/_hautpflege_masken_typ_titel_1512.tsv`.
- Falle: «Halbmaske» ist ein Kostümwort in `google_sperrliste.KOSTUEM_WORT` → Titel «Halbgesichts-Schutzmaske, winddicht und staubdicht» statt «Halbmaske …»
  (sonst wäre eine Staubmaske aus dem Google-Kanal geflogen).
- `google_sperrliste.KOSTUEM_KONTEXT` kennt jetzt «tiermaske», «día de los muertos», «catrina» (3 neue Kanarien, 91/91 richtig).
- Wächter erweitert: prüft Masken mit Tag `hautpflege`/`beauty` ODER Typ «Hautpflege» (4'862 geprüft → 0 nach der Bereinigung).
