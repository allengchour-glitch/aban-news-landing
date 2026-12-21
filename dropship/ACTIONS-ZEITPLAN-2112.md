# Actions-Zeitpläne still rot — Wächter ACTIONS (21.12.2026)

## Befund (gemessen 21.12.2026 ~12:30 UTC, `gh api` REST, origin/main 7f260cc5a8)
- **22 Workflows** auf origin/main haben einen echten Zeitplan (`schedule:` + `- cron:`). `metricool-schedule.yml` trägt nur einen JOB namens `schedule:` und läuft nie per Zeitplan — eine reine `schedule:`-Suche zählt ihn fälschlich mit (23).
- **fortura-bestand.yml: 19 Fehlschläge in Folge**, erster am 03.12. 03:13 UTC (am 02.12. gab es keinen Zeitplan-Lauf), letzter Erfolg 01.12. 21:59 UTC, jüngster Fehlschlag 21.12. 11:15 UTC. Log: «Login von Fortura abgelehnt (API-Fehlercode 400)». Ursache: Die Repo-Secrets `FORTURA_FTP_USER`/`FORTURA_FTP_PW` enthalten noch die alten Zugangsdaten (das Gerät wurde nach dem Angriff ersetzt). Der lokale Abgleich (`automation/fortura_bestand_taeglich.sh`) läuft, der Bestand ist also geschützt.
- **NEU: silber-waechter.yml: 9 Fehlschläge in Folge seit 12.12.** (letzter Erfolg 11.12. 22:10 UTC). Log: «Treffer: 64 — Liste hat 64 Einträge, mehr als die Obergrenze 25 … FEHLER beim Setzen auf Entwurf (Exit 2)». Der Wächter hält absichtlich an, wenn mehr als 25 Produkte mit Silber-Feingehalt aktiv sind. Darum stehen seit dem 12.12. jeden Tag 64 aktive Produkte mit Silber-Feingehaltsangabe, die nach der BAZG-Regel vom 17.11. auf Entwurf gehören. Die Ursache ist noch nicht geprüft: echter Zufluss aus Grind oder Import, oder eine Regeländerung. Darum steht dieser Fall **nicht** in der Tabelle der bekannten Fälle und bleibt laut (⚠️ UNBEKANNT).
- printful-sync.yml: 1 roter Lauf (20.12.). Liegt unter der Schwelle.
- Bisher gab es keinen Wächter für Actions (`ls automation tools | grep -i actions` war leer).

## Regel
Ein Zeitplan-Workflow, der **3-mal in Folge** scheitert (failure, timed_out oder startup_failure), wird gemeldet. cancelled und skipped werden übersprungen und nicht gezählt. Jeder Fall braucht eine Ursache in `dropship/_actions_bekannt.tsv` mit Zuständigem. Fehlt sie, gilt der Fall als «UNBEKANNT» (⚠️). Ein Netzfehler ergibt «unklar» und nie «alle grün». Gemessen wird nur auf origin/main, weil GitHub Zeitpläne nur von main liest.

## Wächter
- `automation/actions_zeitplan_wache.py --wache` druckt eine Ampelzeile und überschreibt `dropship/ACTIONS-ZEITPLAN.md` (Tabelle aller Zeitplan-Workflows). Exit 0 = grün, 1 = nur bekannte rote, 2 = mindestens ein unbekannter roter, 3 = unklar. Läuft in etwa 30 s.
- Je Workflow: `actions/workflows/<datei>/runs?event=schedule&branch=main&per_page=20` (eine Seite). Bei ⚠️ zusätzlich das Log des jüngsten Fehljobs (`actions/jobs/<id>/logs`), davon nur die Zeilen mit ##[error], FEHLER oder abgelehnt, ohne Befehls-Echos. `git fetch -q origin main` läuft nur, wenn FETCH_HEAD älter als 12 h ist. Nie ein checkout.
- Eingehängt in `tools/taegliche_pruefungen.py` als `ACTIONS-ZEITPLAN-TEST` (Art exit) und `ACTIONS-ZEITPLAN` (neue Art «bekannt»: Exit 1 = ✅ «bekannt – …», Exit 2/3 = ⚠️). Nicht in fixer_keepalive.sh.
- Bekannte Ursachen: `dropship/_actions_bekannt.tsv`. Die erste Zeile ist fortura-bestand. Ihr Feld `seit` wurde auf den gemessenen 2026-12-03 gesetzt, weil es am 02.12. keinen Lauf gab.

## Gegenprobe
- Selbsttest: 37 Prüfungen grün (grün, 3 rot, 2 rot, rot-cancelled-rot = 2, leer, laufender Lauf, fremder Zweig/Ereignis, Fenster voll «≥», Job namens schedule, Log-Filter, Muster bekannt/unbekannt/anderer Workflow, Ampeltexte, Netzfehler → unklar auch über wache()).
- Mutationsprobe (Kopien unter /tmp): **16 von 16 Mutanten rot**. Abgedeckt sind Schwelle 2 und 4, cancelled als Erfolg und als rot, timed_out, Zweig- und Ereignis-Filter lokal und im API-Pfad, Netzfehler → grün, verschluckte Ausnahme, Exit unbekannt = 1, Muster- und Workflow-Zuordnung, Befehls-Echos und Zeitplan ohne cron. Die unveränderte Kopie ist grün.
- taegliche_pruefungen: Selbsttest 320 Prüfungen grün, Mutationsprobe 34 von 34 (davon 3 neue für die Art «bekannt»).
- Historisch, mit derselben Zählfunktion und `created=<Datum`: image-audit wäre am 01.12. ⚠️ gewesen (3 rot seit 17.11., wöchentlicher Takt). Stand <25.11. hatte er 2 rot und war grün. fortura-bestand wäre ab dem 05.12. ⚠️ gewesen (Stand <06.12. 3 rot, Stand <04.12. 1 rot).
- Echtlauf 21.12.: `⚠️ ACTIONS: fortura-bestand 19× rot seit 03.12. (bekannt: Repo-Secrets FORTURA_FTP_USER/FORTURA_FTP_PW veraltet, Betreiber) · silber-waechter 9× rot seit 12.12. (UNBEKANNT: …über der Obergrenze…)`, Exit 2.

## Offen
- **Betreiber (fortura-bestand), eine der zwei Möglichkeiten:** (a) Die zwei Secrets in GitHub erneuern: Repo → Settings → Secrets and variables → Actions → `FORTURA_FTP_USER` und `FORTURA_FTP_PW` mit den neuen Fortura-Zugangsdaten (Doku `dropship/FORTURA-ZUGANG-WIEDERHERSTELLEN.md`). (b) Den Workflow per PR nach main stilllegen, weil der lokale Abgleich die Arbeit macht. Nach der Behebung die Zeile aus `_actions_bekannt.tsv` nehmen. Von hier wird nichts nach main gepusht.
- **silber-waechter (UNBEKANNT):** prüfen, woher die 64 Treffer kommen (Neuimporte oder Fehltreffer der Regel `automation/lib/silber_feingehalt.mjs`). Danach von Hand in Tranchen auf Entwurf setzen, wie es die README in `dropship/silber-bazg-1711/` beschreibt, oder Ausnahmen pflegen. Erst wenn die Ursache feststeht, eine Zeile in `_actions_bekannt.tsv` eintragen.
- Nicht abgedeckt: ein Zeitplan, der gar nicht mehr feuert (zum Beispiel weil GitHub ihn nach 60 Tagen ohne Aktivität abschaltet). Der Bericht zeigt den Zustand und den letzten Lauf, die Ampel meldet so einen Fall aber nicht.
