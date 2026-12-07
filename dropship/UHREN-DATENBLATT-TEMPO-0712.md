# Uhren-Datenblatt: Zahl sichtbar + Tempo-Wächter (07.12.2026, Folgeaufgabe 3)

**Ziel (Betreiber 06.12.):** aktive Uhren OHNE Faktenblock unter 60 % bis 20.12.2026 (Ausgang 06.12.: 2153 von 2968 = 72.5 %).
**Lücke davor:** `tools/taegliche_pruefungen.py` rechnete die Zahl täglich (✅ im Log), der Aufseher druckt aber nur ⚠️-Zeilen — niemand sah, ob das Ziel
erreicht wird. Nötig sind rund 26 Blöcke je Tag, der Nachtrag schreibt im Tagesfenster 00:00–08:00 UTC bisher rund 18–20.

## Was es jetzt gibt

| Teil | Wo | Was |
|---|---|---|
| Rechnung | `automation/uhren_specs_vorn.py` → `tempo(verlauf, gesamt, ohne, heute, ziel_prozent=60.0, ziel_datum='2026-12-20')` | rein (kein Netz, keine Datei). Status `erreicht` · `im_plan` · `zu_langsam` · `kein_fortschritt` · `zu_kurz`; `pro_tag`, `noetig_pro_tag`, `prognose`, `text` |
| Verlauf | `dropship/_uhren_datenblatt_verlauf.tsv` | je UTC-Tag EINE Zeile: `datum gesamt ohne mit vorrang_gesetzt vorrang_offen` (Tab, Kopfzeile mit `#`); gleicher Tag ersetzt; atomar |
| Ausgabe | `python3 automation/uhren_specs_vorn.py --fortschritt` | 4. Zeile `Tempo: …`; bei zu langsam / kein Fortschritt / Ziel verfehlt `⚠️ TEMPO: …` + Hinweis «Vorrang-Liste und SPECS_ANTEIL_S prüfen (automation/cj_specs_backfill.mjs, dropship/_cj_specs_vorn.txt)» |
| Tageslauf | `tools/taegliche_pruefungen.py` (Eintrag UHREN-DATENBLATT) | gibt dem Lauf `VERLAUF_SCHREIBEN=1` mit; eine Zeile `⚠️ TEMPO` macht das Ergebnis ⚠️ (der Aufseher druckt nur ⚠️-Zeilen); der Log-Text trägt Zahl UND Tempo-Zeile |
| Aufseher | `automation/fixer_keepalive.sh`, Tagesblock «TÄGLICHE PRÜFUNGEN» | genau eine Zeile `HH:MM 📊 UHREN-DATENBLATT: …` je Tag (nur wenn ✅; ⚠️ steht schon im Block darüber). **Wirkt erst nach einem Neustart des Aufsehers** (Bash liest die Schleife aus dem Speicher) |

**Lesen:** `pro_tag` = Uhren ohne Block, die je Tag wegfallen (Steigung vom ältesten Messpunkt der letzten 7 Tage bis heute; «heute» gilt immer der frische
Wert, nie die Datei). `nötig` = (ohne − 60 % von gesamt) ÷ Resttage bis 20.12. Tempo ≥ nötig → im Plan (Gleichstand zählt). Ziel-Datum erreicht/vorbei und
Ziel nicht erreicht → `zu_langsam` mit «Ziel verfehlt». Ein einziger Messpunkt → «Verlauf zu kurz (1 Messpunkt) — ab morgen».
**Unschärfe der ersten Tage:** der Nachtrag liest die Vorrang-Liste erst seit 07.12. ~06:00 UTC; die Zeile vom 07.12. (−20/Tag) misst nur einen Teil des
Tagesfensters. Ein ⚠️ in den ersten Tagen heisst «prüfen», nicht «kaputt»; belastbar wird die Zahl, wenn das 7-Tage-Fenster voll ist (ab ca. 13.12.).
**Näherungen:** `gesamt` gilt als konstant (neue Uhren kommen mit Block, die Rechnung ist eher vorsichtig); Gleichstand mit 60 % zählt als erreicht; nach dem 20.12. meldet der Wächter täglich «Ziel verfehlt», bis das Ziel erreicht ist oder `ZIEL_DATUM`/`ZIEL_PROZENT` in `automation/uhren_specs_vorn.py` neu gesetzt werden.
**«Vorrang aktiv ja/nein»:** keine eigene Zeile; die Spalten `vorrang_gesetzt`/`vorrang_offen` im Verlauf zeigen es — steigt `vorrang_gesetzt` von Tag zu Tag, arbeitet der Nachtrag die Liste ab.

## Befehle

```
python3 automation/uhren_specs_vorn.py --fortschritt                       # nur Lesen (Shopify), schreibt NICHTS
VERLAUF_SCHREIBEN=1 python3 automation/uhren_specs_vorn.py --fortschritt   # zusätzlich die Zeile des UTC-Tages (der Tagesblock setzt das)
UHREN_VERLAUF_DATEI=/pfad/probe.tsv …                                      # Verlaufsdatei umlenken (Proben)
python3 automation/uhren_specs_vorn.py --selbsttest                        # offline, mit Ködern (Fälle a–i, Datei-/Schalter-/Verdrahtungstests)
python3 automation/uhren_specs_vorn.py --mutation                          # Mutationsprobe: Kopie an anderem Pfad zuerst grün, dann 86 Mutanten
python3 tools/taegliche_pruefungen.py --selbsttest | --mutation            # Auswertung «⚠️ TEMPO», Umgebung, Kreuzprobe mit dem echten Erzeuger
```

## Rückweg

- Nichts mehr schreiben: `VERLAUF_SCHREIBEN` aus `UMGEBUNG` in `tools/taegliche_pruefungen.py` nehmen (oder einfach nie setzen) — `--fortschritt` bleibt eine reine Lesung.
- Aufseher-Zeile entfernen: die zwei Zeilen `UD=$(grep -m1 "UHREN-DATENBLATT" "$TP" …)` und `case "$UD" in "✅ "*) echo … 📊 … ;; esac` im Tagesblock löschen.
- Verlaufsdatei löschen: dann meldet `--fortschritt` «Verlauf zu kurz» (kein Fehler). Gesamt: `git revert` der drei geänderten Dateien.

## Belege 07.12.2026

- Echtlauf 09:01 UTC: 2988 aktive Uhren, ohne Block 2133 (71.4 %), mit Block 855, Vorrang gesetzt 19, offen 2127 → `⚠️ TEMPO: −20/Tag (nötig −26/Tag) → Ziel 60 % voraussichtlich am 25.12. — ZU LANGSAM`.
- Verlaufsdatei: Kopf + Anfangszeile 06.12. (`2968 · 2153 · 815`, Vorrang-Felder leer) + die eine Zeile des Echtlaufs.
- Selbsttest `uhren_specs_vorn.py` ALLES OK · Mutationsprobe 55 von 55 (40 neu) · `taegliche_pruefungen.py` Selbsttest 63 Prüfungen, Mutationsprobe 11 von 11.

## Härtung 07.12.2026 (nach dem unabhängigen Prüfbericht `dropship/kunden-0712/pruefung_uhren-tempo.md` und der zweiten Prüfung `pruefung2_uhren-haertung.md`)

- **Plausibilitätsregel:** meldet Shopify 0 aktive Uhren oder weniger als die Hälfte des letzten Verlaufswerts «gesamt» (Einträge aus der Zukunft zählen nicht, genau die Hälfte ist noch plausibel), rechnet `--fortschritt` NICHT («0 Uhren» wäre sonst «Ziel erreicht»), schreibt NICHTS in die Verlaufsdatei und meldet als letzte Zeile `⚠️ TEMPO: Messung unplausibel (n aktive Uhren, zuletzt g) — nichts geschrieben` mit Exit 1; `tools/taegliche_pruefungen.py` macht daraus ⚠️. **Folge:** hält ein echter Einbruch an (z. B. nach massenhaftem Entwerfen), bleibt die Warnung täglich bestehen, bis die letzte Zeile in `dropship/_uhren_datenblatt_verlauf.tsv` (Rechte 600, getrackt) von Hand durch den neuen Wert ersetzt ist.
- **Selbsttest/Mutationsprobe:** Selbsttest 117 Haken (vorher 63/114), Mutationsprobe 86 von 86 (die zwei Weichen-Mutanten und der «heute»-Mutant der zweiten Prüfung eingeschlossen), `taegliche_pruefungen.py` 79 Prüfungen und 19 von 19. Die Verdrahtungs-Mutanten treffen belegt `main()`.
- **Rekursionssperre (Mangel 1 der zweiten Prüfung, ECHTE Ursache des Zwischenfalls 07.12. ~09:50 UTC):** ein Hilfsskript mutierte die Weiche in `main()` zu `if "--mutation" not in a:`; der neue Test `main(['--fortschritt'])` im Selbsttest lenkte damit in `mutation()`, die Mutantendatei startete sich selbst mit `--selbsttest` — eine Kette ohne Ende (1429 Prozesse in 6 Minuten, `subprocess.run(timeout=…)` tötet nur das direkte Kind). Jetzt: (a) `main_offline` ersetzt `selbsttest`/`mutation` durch eine Sperre, die den Mutanten als FEHLER scheitern lässt, ohne einen Prozess zu starten; (b) `mutation()` lehnt ab, wenn `UHREN_MUTATION_EBENE` gesetzt ist (Exit 2), und gibt sie allen Kindern mit; (c) Kinder laufen in eigener Prozessgruppe (`start_new_session`) und sterben bei Zeitüberschreitung mit `os.killpg`; (d) ein statischer Test prüft, dass die Sperre VOR dem ersten `Popen` steht. Dasselbe in `tools/taegliche_pruefungen.py` (`TAEGLICH_MUTATION_EBENE`) und `automation/push_kanal_wache.py` (`PUSH_KANAL_TESTEBENE`).
- **Test «heute» an der Aufrufstelle (Mangel 5):** ein Zukunftseintrag (20.12., gesamt 5000) verschiebt die Schwelle durch `lauf_fortschritt` hindurch nicht (8 Uhren gegen 12 vom 30.11.: rechnet und schreibt).
- **Rückweg:** beide Dateien zusammen `git checkout 33fc6abb58 -- automation/uhren_specs_vorn.py tools/taegliche_pruefungen.py`; nur die Regel entschärfen: `PLAUSIBEL_ANTEIL = 0.0`. Die Verlaufsdatei blieb bitgleich (Prüfsumme `b2a72cc15bff1608…`).

