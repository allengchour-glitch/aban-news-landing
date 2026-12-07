# Prüfung 2 «uhren-haertung» (Uhren-Tempo-Wächter härten) — unabhängiger Prüfer, 07.12.2026 ~10:15 UTC

**Urteil: «mangel».** Die gelieferte Härtung ist richtig und wirkt: alle vier Testläufe stimmen mit den Angaben des Ausführers überein (114 / 83 von 83 / 77 / 19 von 19), die Plausibilitätsprüfung
hält meinen eigenen Ködern stand, die Verlaufsdatei blieb bitgleich. Drei Dinge fehlen: (1) die **Ursache des Zwischenfalls ist im gelieferten Stand nicht abgesichert** (Rekursionsfalle, belegt),
(2) der **Doku-Abschnitt «Härtung 07.12.» fehlt ganz** (SOLL 5), (3) das Gedächtnis nennt für den Zwischenfall **die falsche Ursache** (Parallelität statt Rekursion).
Kein Rückbau nötig; Rückweg siehe unten.

Ressourcen-Regeln eingehalten: alle Läufe nacheinander, je `nice -n 15 timeout 120`, Load beim Start 7,8 und fallend, während der Läufe höchstens 1,3, jeder Lauf unter 7 s, danach 0 Reste (ein kurzzeitiger Zähler-Treffer auf «python3 -I» war mein eigener Befehlstext, keine Prozesse).
Eigene Wegwerf-Skripte liegen nur im Scratchpad; in den Proben zur Rekursion waren alle Prozessstarts blockiert.

## Was ich selbst gelesen, gemessen und laufen lassen habe (nichts vom Bericht übernommen)

| Prüfung | Befehl / Weg | Ergebnis |
|---|---|---|
| Selbsttest Uhren | `env -u VERLAUF_SCHREIBEN -u UHREN_VERLAUF_DATEI python3 automation/uhren_specs_vorn.py --selbsttest` | Exit 0, **114 Haken**, 0 Fehler, 0,08 s |
| Mutationsprobe Uhren | `… --mutation` | Exit 0, **83 von 83 erkannt**, Kontrollkopie an anderem Pfad grün, 6,4 s; die 8 «Verdrahtung»-/`main`-Mutanten tragen `[Zeile 1015–1017, main()]` (main steht 1009–1037), nicht mehr den Test-Text |
| Selbsttest Tagesprüfungen | `python3 tools/taegliche_pruefungen.py --selbsttest` | Exit 0, **77 Prüfungen**, 0,09 s |
| Mutationsprobe Tagesprüfungen | `… --mutation` | Exit 0, **19 von 19**, Kontrolle grün, 1,7 s; Orte: `bewerte()`, `lauf()`, `umgebung()`, `_start()`, Modulebene |
| Eigene Köder gegen `main(['--fortschritt'])` | eigenes Skript (Scratchpad), `lade_uhren` untergeschoben, Kopie des echten Verlaufs, Prozessstarts blockiert | `uhren=[]` mit und ohne Schreibschalter: **Exit 1**, letzte Zeile «⚠️ TEMPO: Messung unplausibel (0 aktive Uhren, zuletzt 2988) — nichts geschrieben», Kopie bitgleich; 1493 von 2988: Exit 1, bitgleich; 1494 (genau die Hälfte): rechnet und schreibt; 2988 → 2950: rechnet und schreibt |
| Prüfsumme Verlauf | `sha256sum dropship/_uhren_datenblatt_verlauf.tsv` nach jedem Lauf | `b2a72cc15bff1608783df542f7375a130f001be37fb85b97f53a443fb00b9e61`, gleich wie im Ausgangscommit, Rechte 600, 114 Byte |
| Umfang | AST-Vergleich Ausgangscommit ↔ jetzt, je Funktion | `uhren_specs_vorn.py`: geändert nur `lauf_fortschritt`, `selbsttest`, `mutation`, `MUTATIONEN`, Modul-Docstring; neu `letztes_gesamt`, `messung_plausibel`, `_bereiche`, `PLAUSIBEL_ANTEIL`; **`main`, `tempo`, `tempo_zeile` und alle Konstanten bitgleich**. `taegliche_pruefungen.py`: `bewerte` nur Docstring, sonst `selbsttest`, `mutation`, `MUTATIONEN`, neu `_bereiche` — innerhalb «nur bewerte/Selbsttest/Mutation» |
| 14 überlebende Mutanten | Abgleich der Tabelle des Prüfberichts mit `MUTATIONEN` beider Dateien | alle 14 aufgenommen (6 Uhren-Datei, 2 `main`, 2 Art `exit`/`zeile`, 1 `zeilen[-1:]`, 3 `lauf()`), dazu 2 weitere `lauf()`-Mutanten und 16 zur Plausibilität; Zählung 55 + 28 = 83 und 11 + 8 = 19 stimmt |
| Eigene Zusatzmutanten (10, nacheinander, keiner auf der Weiche in `main()`) | Scratchpad-Skript, je `timeout 60` | **9 erkannt, 1 überlebt** (U4, siehe Mangel 5); erkannt u. a. Schwelle 0.49 und 0.51 (Grenztests 1493/1494 treffen), «kein Wert» in der Warnzeile, Prüfung nur im Schreibmodus, Vorwert = Maximum statt Neuester, `n == 0` nur mit Vorwert |
| Abdeckung | Zeilenabdeckung des Selbsttests (sys.settrace, ein Prozess) | `letztes_gesamt` 13/13, `messung_plausibel` 6/6, `lauf_fortschritt` 31/31, `tempo` 48/48, `tempo_zeile` 4/4 Anweisungen ausgeführt; `main` 7/26 — nie ausgeführt: die zwei Weichen-Rückgaben `selbsttest()`/`mutation()` und der alte Trockenlauf-Zweig |
| 4. Zeile exakt | Handrechnung | 8 Uhren, 5 ohne Block: 5 − 0.6·8 = 0.2; 13 Resttage → 0.0154 = «0.02»; (11 − 5)/1 Tag = 6; 0.2/6 → 1 Tag → 08.12. = Zeile des Tests; mit den Zahlen des Prüfberichts (3 Uhren, 2 ohne) ebenfalls 0.2 → dieselbe Zeile (Test über `tempo()` direkt). Zweite Zeile: 2950/2100: nötig (2100 − 1770)/13 = 25.4, Tempo 33, 10 Tage → 17.12. = Test |
| Öffentliche Daten | Mustersuche über die 396 hinzugefügten Zeilen der drei erlaubten Dateien (Mail, IBAN, Schlüssel, Telefon, Bestellnummer, ntfy-Adresse, Bearer) | 0 Treffer |
| ntfy-Thema im Repo | Treffer-Zählung ohne Ausgabe: HEAD, Arbeitsbaum, ungetrackte Dateien in `dropship/automation/tools` | 0 Treffer (Inhalt der Datei nirgends ausgegeben, Datei nicht verändert) |
| Aufrufer | Suche nach `uhren_specs_vorn` in `*.sh *.py *.mjs *.js *.yml` | einziger Aufrufer von `--fortschritt` ist `tools/taegliche_pruefungen.py`, das Exit ≠ 0 als ⚠️ behandelt; `fixer_keepalive.sh` (unverändert) ruft es nicht selbst auf |

## Die Tore einzeln

- Selbsttest Uhren Exit 0 (114): erfüllt. Mutationsprobe Exit 0, 83 von 83, Verdrahtung trifft belegt `main()`: erfüllt.
- Tagesprüfungen 77 und 19 von 19: erfüllt. Köder `uhren=[]`: Exit 1, Verlauf unverändert: erfüllt (zusätzlich mit eigenem Skript).
- Prüfsumme vor = nach: erfüllt.
- **`git diff 33fc6abb58 --stat` zeigt nur die erlaubten Dateien: wörtlich NICHT erfüllt** (15 Dateien, Stand 09:58). Zuordnung: von den drei erlaubten Dateien sind **zwei** geändert (`uhren_specs_vorn.py`, `taegliche_pruefungen.py`), die Doku **nicht**.
  Die übrigen 13 stammen nicht vom Uhren-Ausführer: `automation/engine_keepalive.sh` (+2 Zeilen) ist die PUSH-KANAL-Zeile des Parallelauftrags (Commit «Workflow-Zwischenstand: Push-Kanal-Wächter …», Inhalt ohne Uhren-Bezug; die Datei steht auf der Verbotsliste dieser Aufgabe, wurde aber nicht von ihr verändert),
  `push_kanal_wache.py` und `PUSH-*.md` gehören zu diesem Parallelauftrag, `CLAUDE.md`, `GEDAECHTNIS-JOURNAL.md` und `kunden-0712/00_synthese.md` zur Hauptsitzung, `_cj_*`, `_eimer_verlauf.tsv`, `_hauptbild_ohne_text.txt`, `_suche_wache.tsv`, `_vorlauf_plan.json` sind Motor-Drift.
  `automation/fixer_keepalive.sh` und die Verlaufsdatei sind unberührt.

## Mängel

1. **hoch — die Ursache des Zwischenfalls ist im gelieferten Stand nicht abgesichert (Rekursionsfalle).** Der neue Test `main_offline` ruft `main(['--fortschritt'])` innerhalb von `selbsttest()` auf. In `main_offline` sind `lade_uhren`, `lade_signale`, `lade_bestellt` ersetzt,
   **`mutation` und `selbsttest` nicht**. Lenkt ein Mutant die Weiche von `main()` falsch (z. B. `if "--mutation" in a:` → `not in`), läuft `main(['--fortschritt'])` in `mutation()`; das schreibt die Mutantendatei als `kontrolle/uhren_specs_vorn.py` und startet sie mit `python3 -I … --selbsttest`,
   die dasselbe tut — eine Kette ohne Ende. `subprocess.run(timeout=…)` tötet nur das direkte Kind; die Enkel bleiben als Waisen (ppid 1) stehen und die Kette wächst weiter. Genau dieser Mutant entsteht mit dem Operator «in → not in» eines zeilenweisen Mutationswerkzeugs,
   und die Aufgabe selbst verlangt Mutanten auf `main()`; jeder weitere Prüfer, der wie der erste Prüfbericht «eigene Zusatzmutanten» auf `main()` setzt, löst sie wieder aus. Die 83 mitgelieferten Mutanten lösen sie NICHT aus (gemessen).
   **Vorschlag:** (a) in `main_offline` `mutation` und `selbsttest` wie `lade_signale` durch `verboten` ersetzen (der Mutant fällt dann als FEHLER, ohne einen Prozess); (b) `mutation()` beider Dateien: Umgebungsvariable `UHREN_MUTATION_EBENE` — gesetzt → «verschachtelter Aufruf abgelehnt», Exit 2; für die Kinder setzen;
   (c) `selbsttest_von`: `Popen(..., start_new_session=True)` + `communicate(timeout)` + `os.killpg` bei Zeitüberschreitung statt `subprocess.run(timeout)`; (d) erst NACH (a)–(c) den Mutanten «Weiche lenkt `--fortschritt` in `mutation()`» (`"--mutation" in a` → `not in`, Ziel `main`) in `MUTATIONEN` aufnehmen — er muss durch den Test fallen, nicht durch Prozesse.
2. **mittel — SOLL 5 nicht erfüllt: `dropship/UHREN-DATENBLATT-TEMPO-0712.md` ist bitgleich zum Ausgangscommit** (letzte Änderung durch einen Ledger-Auto-Commit um 09:12, vor dieser Aufgabe); es gibt keinen Abschnitt «Härtung 07.12.», und die Datei nennt noch die alten Zahlen (55 Mutanten, 63 Prüfungen, 11 von 11).
   Dort gehören hin: die Plausibilitätsregel (0 Uhren oder unter 50 % des letzten Verlaufswerts → «⚠️ TEMPO: Messung unplausibel …», nichts geschrieben, Exit 1); die **Folge** (hält der Einbruch an, bleibt die Warnung täglich, bis die Verlaufsdatei von Hand bereinigt ist — bisher nur im Modul-Docstring, ohne Handgriff);
   die neuen Zahlen 114 / 83 / 77 / 19; der Rückweg; der Verweis auf die Rekursionsfalle (Mangel 1).
3. **mittel — das Gedächtnis nennt die falsche Ursache.** Journal-Abschnitt «Zwischenfall 07.12.2026 ~09:50» und die CLAUDE.md-Einzeile führen den Vorfall auf parallel gestartete Testläufe und «Hilfsskripte mit Parallelität (Pool, `&`, `xargs -P`)» zurück. `zusatzmutanten.py` und `mutanten_detail.py` (Scratchpad) sind strikt sequentiell
   (eine `for`-Schleife, `subprocess.run` mit Zeitgrenze). Die Regel «nacheinander + timeout» hätte den Vorfall nicht verhindert: bei ~250 Stufen je Minute und ~16 MB je Prozess erreicht die Kette in 120 s rund 500 Prozesse (~8 GB; Schätzung aus den Zeitstempeln der Reste und den Journal-Zahlen 899 Prozesse / 14,7 GB), bevor ein `timeout` auf der Prozessgruppe sie beendet.
   **Vorschlag:** Abschnitt und Einzeile berichtigen (Ursache: Selbst-Rekursion eines Mutanten; Beleg: 1426 byteidentische Reste, Unterschied zum heutigen Code eine Zeile) und die Regel ergänzen: «Ein Test, der eine Weiche (`main`) aufruft, sperrt vorher jede Funktion, die dasselbe Programm startet; jede Mutationsprobe trägt eine Tiefenmarke und tötet die Prozessgruppe.»
4. **niedrig — 1429 Reste des Zwischenfalls in `/tmp`** (`/tmp/tmp*/kontrolle`, ~128 MB, angelegt 09:49–09:55). Nichts im Repo; Aufräumen unten.
5. **niedrig — die Aufrufstelle von `heute` in der Plausibilitätsprüfung ist durch keinen Test festgelegt.** Mutant U4 (`messung_plausibel(verlauf_lesen(verlauf_datei), n, "2999-01-01")` statt `heute` in `lauf_fortschritt`) überlebt: die reine Funktion ist gegen Zukunftseinträge geprüft, die Verdrahtung nicht.
   **Vorschlag:** ein Fall durch `lauf_fortschritt` mit einem Zukunftseintrag im Verlauf (z. B. 20.12. gesamt 5000, heute 07.12., n = 2000): muss rechnen und schreiben, nicht warnen.

Kein Mangel, aber festgehalten: die Prüfberichts-Zahlen (3 Uhren, Verlauf 10 / 8) lassen sich nach der neuen Regel nicht mehr durch `lauf_fortschritt` führen (3 von 10 ist unplausibel); der Ausführer hat deshalb eine stimmige Fixture (8 Uhren, Verlauf 12 / 11) und zusätzlich `tempo()` mit den Originalzahlen getestet — beide ergeben dieselbe Zeile, ich habe sie nachgerechnet.

## Ursache des Zwischenfalls (belegt, ohne Last nachgestellt)

- **Reste:** 1429 Verzeichnisse `/tmp/tmp*/kontrolle`, angelegt zwischen 09:49 und 09:55 (257 / 197 / 109 / 388 / 225 / 227 / 26 je Minute); davon enthalten **1426 eine byteidentische Datei** `uhren_specs_vorn.py` (sha256 `e596dedd…`), 2 sind leer (beim Schreiben getötet).
- **Unterschied zum heutigen Code:** `diff` der Vorfall-Kopie gegen die heutige Datei zeigt zwei Dinge: die drei später ergänzten Testzeilen und **eine einzige mutierte Zeile in `main()`: `if "--mutation" not in a:` statt `if "--mutation" in a:`**. Ein einziger Mutant hat die ganze Kette erzeugt.
- **Mechanismus in-process nachgestellt, alle Prozessstarts blockiert** (`subprocess.run` zählt nur): heutige Datei, `selbsttest()` → Rückgabe 0, **0 Startversuche**. Vorfall-Kopie → Rückgabe 1, **336 Startversuche = 4 × 84** (jeder der vier `main_offline`-Aufrufe landet in `mutation()`: 1 Kontrolle + 83 Mutanten),
  der erste ist `python3 -I …/kontrolle/uhren_specs_vorn.py --selbsttest` — die nächste Stufe.
- **Hilfsskript:** `zusatzmutanten.py` mutiert Zeilen mit u. a. dem Operator `\bin\b → not in`; angewandt auf `main()` entsteht genau diese Zeile. Es läuft sequentiell (Zeitgrenze 120 s je Mutant), tötet aber bei Zeitüberschreitung nur das direkte Kind; die Kette dahinter lief weiter, bis der Speicher knapp wurde und die Hauptsitzung sie mit `pkill` beendete.
- **Heutiger Stand, EIN sequentieller Lauf mit Prozesszählung** (`--mutation`, ein Zähler im selben Prozess alle 10 ms): 5,2 s, **höchstens 1 gleichzeitiger Nachkomme**, 84 verschiedene Kind-PIDs nacheinander (1 Kontrolle + 83 Mutanten), **0 Überlebende**, keine neuen `kontrolle`-Reste (1429 vorher und nachher), Verlauf bitgleich.
  Ergebnis: unmutiert **nicht** betroffen; strukturell **anfällig**, solange Mangel 1 offen ist. `tools/taegliche_pruefungen.py` ist nicht betroffen (die Weiche steht im `__main__`-Block, kein Selbsttest erreicht sie; die drei Probe-Prozesse sind `python3 -c`).

## Rückweg

- Beide Dateien zusammen auf den Ausgangsstand: `git checkout 33fc6abb58 -- automation/uhren_specs_vorn.py tools/taegliche_pruefungen.py` (die Kreuzprobe in `taegliche_pruefungen.py` setzt die Plausibilitätsregel voraus, darum nicht nur eine Datei).
- Nur die Plausibilitätsregel entschärfen: `PLAUSIBEL_ANTEIL = 0.0` (dann gilt nur noch «0 Uhren» als unplausibel); den Selbsttest dort mitziehen.
- Unplausible Messung nach echtem Massen-Entwerfen entsperren: die letzte Zeile in `dropship/_uhren_datenblatt_verlauf.tsv` (oder die Zeile mit dem alten `gesamt`) durch den neuen Wert ersetzen. Die Datei hat Rechte 600 und ist getrackt.

## Aufräumvorschlag für die Hauptsitzung (von mir NICHT ausgeführt)

```
find /tmp -maxdepth 2 -type d -name kontrolle -path '/tmp/tmp*' -newermt '2026-12-07 09:45' ! -newermt '2026-12-07 09:58' -printf '%h\n' | sort -u | xargs -r rm -rf
```
(trifft nur die Elternordner der Vorfall-Reste; `xargs` ohne `-P`, also nacheinander; vorher Zahl prüfen: 1429.)

## Nicht geprüft

`push_kanal_wache.py` und seine Tests (anderer Auftrag); ein echter Shopify-Lauf von `--fortschritt` (nicht nötig: `main()` wurde offline durchlaufen, und der Prüfbericht davor hat die Live-Lesung belegt).
