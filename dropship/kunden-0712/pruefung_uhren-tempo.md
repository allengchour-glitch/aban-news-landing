# Prüfung «uhren-tempo» (Folgeaufgabe 3, Uhren-Datenblatt + Tempo-Wächter) — unabhängiger Prüfer, 07.12.2026 ~09:30 UTC

**Urteil: «mangel» (klein) — Lieferung vollständig, richtig und ohne Schaden; vor dem Aufseher-Neustart zwei Härtungen empfohlen.**
Kein Rückbau nötig. Alle sechs Tore sind erfüllt, die Zahlen des Berichts stimmen. Die Mängel betreffen nur das, was ein SPÄTERER Eingriff still abschalten könnte
(Lücken in Selbsttest und Mutationsprobe an der Verdrahtung) und einen unwahrscheinlichen Messfehler (leere, aber gültige Antwort aus Shopify).

## Was ich selbst gelesen, gemessen und laufen lassen habe (nichts vom Bericht übernommen)

| Prüfung | Befehl / Weg | Ergebnis |
|---|---|---|
| Selbsttest Uhren | `python3 automation/uhren_specs_vorn.py --selbsttest` (Schalter `VERLAUF_SCHREIBEN`/`UHREN_VERLAUF_DATEI` aus der Umgebung entfernt) | Exit 0, 76 ✓, 0 ✗; Fälle tempo (a), (a2), (b), (c), (d), (e), (f), (g), (h), (i) gedruckt |
| Mutationsprobe Uhren | `--mutation` | Exit 0, 55 von 55 erkannt, unmutierte Kopie an anderem Pfad grün. Aber: die zwei «Verdrahtung»-Mutanten mutieren den TEXT des Tests (Zeile 599) statt `main()` (Zeile 763) — Mangel 1. Stichprobe von 5 Mutanten einzeln gelaufen: 4 fallen an der gemeinten Prüfung, der «Obergrenze»-Mutant fällt am OverflowError, den die Obergrenze verhindern soll |
| Selbsttest Tagesprüfungen | `python3 tools/taegliche_pruefungen.py --selbsttest` | Exit 0, 63 Prüfungen (vorher 44) |
| Mutationsprobe Tagesprüfungen | `--mutation` | Exit 0, 11 von 11 erkannt, Kontrolle grün, darunter der Auftragsmutant «Erkennung entfernt» |
| Aufseher-Syntax | `bash -n automation/fixer_keepalive.sh` | Exit 0 |
| Handaufruf live, nur Lesen | `--fortschritt` ohne Schalter, 1 Shopify-Lesung (~15 s, Eimer-Etikette über `kaufwille_zeile.gql`) | 4 Zeilen: 2988 aktive Uhren, ohne Block 2130 (71.3 %), `⚠️ TEMPO: −23/Tag (nötig −26/Tag) … 22.12. — ZU LANGSAM — Vorrang-Liste und SPECS_ANTEIL_S prüfen (automation/cj_specs_backfill.mjs, dropship/_cj_specs_vorn.txt)`, Exit 0. Die ersten drei Zeilen sind im Code formatgleich zur Basis (676cf303a0). **Verlaufsdatei vorher = nachher** (sha256 `b2a72cc15bff1608…`), kein `.vorn_*`-Rest |
| Ende-zu-Ende wie der Aufseher | `taegliche_pruefungen._start` + `bewerte` gegen eine WEGWERF-KOPIE der Verlaufsdatei | Log-Zeile `⚠️ UHREN-DATENBLATT: …Zahl… · ⚠️ TEMPO: …`; die Kopie bekam genau die Zeile des Tages, die echte Datei blieb bitgleich |
| tempo() gegen den Auftragstext | eigene Referenz aus dem Wortlaut des Auftrags (nicht aus dem Code), 20'000 Zufallsfälle inkl. kaputter Verlaufseinträge | 0 Abstürze, 0 Abweichungen ausser bei Verlaufseinträgen mit GLEICHEM Datum (im Auftrag nicht definiert; die Datei kann so nicht entstehen, der Schreiber hält je Tag eine Zeile). Realfall 07.12.: −20/Tag, nötig 26.17/Tag, Prognose 25.12. = Bericht |
| Aufseher-Zeilen | die zwei neuen Zeilen aus der Datei gezogen und gegen Logs gespielt (Standard-Locale, `LC_ALL=C`, `LC_ALL=POSIX`) | Log mit ✅-Zeile: genau 1 Zeile `HH:MM 📊 UHREN-DATENBLATT: …` ohne «✅ »; ⚠️-Zeile, keine Zeile, leeres, fehlendes Log: 0 Zeilen (die ⚠️-Zeile druckt der Block darüber; UHREN steht an 5. Stelle, `head -5` schneidet sie nie ab). Code points ✅ U+2705 und ⚠️ U+26A0 U+FE0F in `lauf()`, Aufseher und Erzeuger gleich. Kein `set -e`; `UD` und `TP` kommen nirgends sonst im Skript vor |
| Umfang | AST-Vergleich Basis ↔ jetzt | `uhren_specs_vorn.py`: nur `selbsttest`, `mutation`, `main` geändert, alle Altfunktionen (`rangliste`, `fortschritt`, `schreiben_atomar`, `lade_*` …) bitgleich; `taegliche_pruefungen.py`: nur `bewerte` (info-Zweig), `UMGEBUNG`, `selbsttest` + neu `mutation`/`_lade_uhren_modul`; `lauf`, `_start`, `umgebung` unverändert. FOLGEAUFGABEN: genau 1 Zeile (Punkt 3). Aufseher-Prozesse 602/5238/6154 laufen seit 08:38/08:40/08:57 UTC, also seit vor der letzten Änderung (09:08): nicht neu gestartet |
| Öffentliche Daten | Mustersuche über die 650 hinzugefügten Zeilen (Mail, Telefon, IBAN, Schlüssel, Bestellnummern) | keine Treffer; die Verlaufsdatei enthält nur Zahlen |
| Zahlen | Anfangszeile 06.12. gegen `dropship/alle-aufgaben-0612/uhren_datenblatt_tempo_entscheid/vorher.json`; 2988 aktiv gegen meine Live-Lesung | stimmen (2968 / 2153 / 815; 2988 über `status:active`, nicht `productsCount`) |
| Verlaufsdatei | `cat -A`, `git diff`, `git ls-files`, `git check-ignore` | Kopf wie im Auftrag, Zeile 06.12. mit zwei leeren Endfeldern, genau EINE Zeile 07.12. (2988, 2133, 855, 19, 2127); getrackt, nicht ignoriert; `git diff HEAD` leer; keine Testdatei hineingeschrieben |

## Mängel

1. **mittel (Lücke in Selbsttest und Mutationsprobe, kein aktueller Fehler): die Verdrahtung des Wächters ist nicht lückenlos abgesichert** (Regel «Mutationsprobe je Schutzbedingung»).
   Rechnung, Schalter und Datei sind dicht. Ich habe 35 eigene Zusatzmutanten gegen die UNVERÄNDERTEN Selbsttests laufen lassen (Wegwerf-Kopien, `UHREN_VERLAUF_DATEI` umgelenkt); 14 überlebten, 3 davon in `lauf()`, das schon vor dieser Aufgabe ungetestet war:
   - `lauf_fortschritt`: `tempo([], n, …)` statt `tempo(verlauf_lesen(verlauf_datei), n, …)` → der Wächter sagt für immer «Verlauf zu kurz — ab morgen» und schweigt; `tempo(…, zz["ohne"], zz["ohne"], …)` (gesamt = ohne). Grund: der Test prüft die 4. Zeile nur auf den Anfang `Tempo: `.
   - `main()`: `return rc` → `return 0` (ein Schreibfehler des Verlaufs bliebe Exit 0, die Warnzeile «Verlauf NICHT geschrieben» fiele im Aufseher unter den Tisch, weil `bewerte` nur die erste und die `Tempo:`-Zeile übernimmt) und `print("\n".join(zeilen))` gestrichen.
   - **Die Mutationsprobe selbst:** Muster werden nur im Code VOR `MUTATIONEN` gezählt, ersetzt wird aber die erste Fundstelle der ganzen Datei. `main()` steht hinter `MUTATIONEN`; die zwei Mutanten «Verdrahtung: main schreibt immer» / «… ignoriert die Pfad-Umlenkung» treffen deshalb Zeile 599 (den erwarteten Text im Selbsttest), nicht Zeile 763 (`main()`). «Erkannt» ist dort nur «ich habe den Test selbst kaputt gemacht». Dass die Verdrahtung trotzdem geschützt ist, habe ich an echten `main()`-Mutanten gezeigt (3 von 5 fallen an der Quelltext-Prüfung, 2 überleben, s. o.).
   - `verlauf_schreiben(… gesetzt, offen)` vertauscht (Testdaten symmetrisch 1/1); `VERLAUF_KOPF` und `TEMPO_HINWEIS` werden nur gegen die eigenen Konstanten verglichen, nicht gegen das Literal des Auftrags; `abs()` auf das Alter (der Zukunftseintrag im Test ist jünger als der echte Messpunkt).
   - `tools/taegliche_pruefungen.py`: Art des Eintrags UHREN-DATENBLATT `info` → `exit` oder `zeile` (dann würde `⚠️ TEMPO` überhört; kein Test liest `PRUEFUNGEN` auf die Art); `bewerte` prüft nur die LETZTE Ausgabezeile auf `⚠️ TEMPO` (der echte Lauf hängt «Verlauf: Zeile … geschrieben» ans Ende, der Köder hat die Warnzeile zuletzt); `lauf()` (✅/⚠️-Druck, Exit-Code, Zählung) ist ungetestet.
   Heute ist alles richtig verdrahtet (Ende-zu-Ende bestätigt). Ohne die Tests könnte ein späterer Eingriff den Wächter aber bis zum Ziel-Datum still entschärfen.
   **Vorschlag:** (a) `MUTATIONEN` und `mutation()` ans Dateiende vor `if __name__ == "__main__"` schieben, dann liegen `lade_*` und `main` im mutierbaren Code, und die zwei «Verdrahtung»-Mutanten treffen echt `main()`; (b) im Block «Fortschritt-Zeilen» die 4. Zeile EXAKT prüfen: mit den dortigen Daten (3 Uhren, 2 ohne Block, Verlauf 06.12. `10, 8`, heute 07.12.) lautet sie `Tempo: −6/Tag (nötig −0.02/Tag) → Ziel 60 % voraussichtlich am 08.12. — IM PLAN` (von mir mit dem echten `tempo()` gerechnet), und einen dritten Handle offen lassen (gesetzt 1 / offen 2); (c) `main(["--fortschritt"])` offline mit untergeschobenem `lade_uhren` aufrufen und Exit-Code sowie Ausgabe prüfen; (d) Literale für `VERLAUF_KOPF` und `TEMPO_HINWEIS` im Test; (e) im Selbsttest der Tagesprüfungen `[p[2] for p in PRUEFUNGEN if p[0] == "UHREN-DATENBLATT"] == ["info"]` und einen Köder mit der Warnzeile VOR einer «Verlauf: …»-Quittung; (f) die überlebenden Mutanten (Tabelle unten) in `MUTATIONEN` aufnehmen.

2. **niedrig (unwahrscheinlich): eine leere Messung gilt als «Ziel erreicht» und wird in den Verlauf geschrieben.**
   Offline nachgestellt (`lauf_fortschritt([], …, schreiben=True)`): bei 0 aktiven Uhren (gültige, aber leere Shopify-Antwort) druckt der Wächter `Tempo: Ziel erreicht … — ERREICHT` (✅, Exit 0) und schreibt die Zeile `JJJJ-MM-TT 0 0 0`.
   Sobald diese Zeile der älteste Messpunkt im 7-Tage-Fenster ist, erzeugt sie ein falsches «kein Fortschritt»; am Tag selbst meldet der Wächter fälschlich ✅ «Ziel erreicht».
   Abstürze und Fehlerantworten sind laut (Exit ≠ 0 → ⚠️); nur die leere, gültige Antwort rutscht durch. Projektregel: bei Unklarem «unklar», nie «0».
   **Vorschlag:** in `lauf_fortschritt` bei `n == 0` oder `n < 0.5 × letzter Verlaufswert gesamt` die Zeile `⚠️ Messung unplausibel (n aktive Uhren) — nichts geschrieben`, Exit 1, kein Schreiben; dazu ein Test mit Köder `uhren=[]` und eine Mutation «Plausibilitätsprüfung entfernt».

3. **niedrig (Hinweis, kein Fehler): bewusste Abweichungen vom Wortlaut, alle im Bericht und in der Notiz benannt und vertretbar.** `prognose` ist ein ISO-String (wie die Eingaben, JSON-tauglich) statt `date`;
   `text` beginnt mit `Tempo: `; Gleichstand mit 60.0 % zählt als erreicht (folgt aus `max(0, ohne − Ziel)`); die 📊-Zeile erscheint nur im ✅-Fall — im ⚠️-Fall steht die Information in der ⚠️-Zeile des bestehenden Blocks,
   sodass je Tag genau EINE Zeile zu UHREN-DATENBLATT im Aufseher steht (das Tor «genau eine» gilt wörtlich nur im ✅-Fall); das ✅-Log trägt zusätzlich die `Tempo:`-Zeile; ein Ziel-Tag ohne Erreichen gilt schon als «Ziel verfehlt» (keine Division durch 0 Resttage).
   Die Notiz sagt ehrlich, dass «Vorrang aktiv ja/nein» nicht als eigene Zeile gebaut ist.

## Für die Hauptsitzung (Übergabe, kein Mangel des Ausführers)

- Im Arbeitsbaum sind zum Prüfzeitpunkt noch ungesichert: `automation/fixer_keepalive.sh` (case-Fassung) und `automation/uhren_specs_vorn.py` (Prognose-Obergrenze + Test + Mutant). Die Notiz, FOLGEAUFGABEN, `taegliche_pruefungen.py` und die Verlaufsdatei sind bereits eingecheckt. Weitere `M`-Dateien im Baum (Ledger, `_cj_versand_ch_pruef.txt` …) sind Motor-Drift anderer Aufgaben.
- Die 📊-Zeile wirkt erst nach einem Neustart des Aufsehers (drei Aufseher laufen: 602, 5238, 6154); der Verlaufs-Schreiber und die ⚠️-Erkennung wirken ohne Neustart, weil `taegliche_pruefungen.py` bei jedem Lauf neu gelesen wird.
- Erwartung für den ersten Tageslauf (08.12. ~06:20 UTC): `⚠️ TEMPO` mit niedrigem Wert, weil der Lauf mitten im Nachtrag-Fenster (00:00–08:00 UTC) misst und der älteste Messpunkt der 06.12. ist; das ist die dokumentierte Unschärfe der ersten Tage und kein Defekt.

## Überlebende Zusatzmutanten (Muster genau 1× im Code vor `MUTATIONEN`, ausser den `main`-Zeilen; meine Skripte liegen nur im Scratchpad, nicht im Repo)

| Datei | Alt → Neu |
|---|---|
| `uhren_specs_vorn.py` | `tempo(verlauf_lesen(verlauf_datei), n,` → `tempo([], n,` |
| `uhren_specs_vorn.py` | `verlauf_lesen(verlauf_datei), n, zz["ohne"], heute)` → `verlauf_lesen(verlauf_datei), zz["ohne"], zz["ohne"], heute)` |
| `uhren_specs_vorn.py` | `zz["block"], gesetzt, offen)` → `zz["block"], offen, gesetzt)` |
| `uhren_specs_vorn.py` | `VERLAUF_KOPF = "# datum\tgesamt\tohne\tmit\tvorrang_gesetzt\tvorrang_offen"` → ohne `\tvorrang_offen` |
| `uhren_specs_vorn.py` | `TEMPO_HINWEIS = "Vorrang-Liste und SPECS_ANTEIL_S prüfen (automation/cj_specs_backfill.mjs, dropship/_cj_specs_vorn.txt)"` → `"Vorrang-Liste und SPECS_ANTEIL_S prüfen"` |
| `uhren_specs_vorn.py` | `alter = (d_heute - d).days` → `alter = abs((d_heute - d).days)` |
| `uhren_specs_vorn.py` (`main`, letzte Fundstelle) | `print("\n".join(zeilen))` + `return rc` → `return 0` bzw. ohne `print` |
| `taegliche_pruefungen.py` | `["python3", "automation/uhren_specs_vorn.py", "--fortschritt"], "info", …` → `"exit"` bzw. `"zeile"` |
| `taegliche_pruefungen.py` | `warn = [z for z in zeilen if "⚠️ TEMPO" in z]` → `zeilen[-1:]` |
| `taegliche_pruefungen.py` | `lauf()`: `print(f"{'✅' if ok else '⚠️'} …` → immer `✅`; `return 1 if schlecht else 0` → `return 0`; `schlecht += 0 if ok else 1` → `schlecht += 0` (waren schon vorher ungetestet) |

Kontrolle: Während der gesamten Prüfung blieb die echte Verlaufsdatei bitgleich (`b2a72cc15bff1608783df542f7375a130f001be37fb85b97f53a443fb00b9e61`); ich habe nichts im Shop, Theme, Klaviyo oder Metricool geschrieben, nichts committet, den Aufseher nicht angefasst.
