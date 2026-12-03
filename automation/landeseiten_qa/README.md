# Landeseiten-QA im echten Browser (03.12.2026)

Prüft die wichtigsten Landeseiten von luxestyle.ch wie eine Kundin: Chromium (`tools/browser.mjs`), Handy 390 px + Desktop 1280 px, Kontaktbogen, Kaufweg bis zum Kassenknopf (**es wird nichts bestellt**),
Analytik geblockt (keine Sitzungen in der Shop-Statistik). Danach lesen Prüf-Agenten die Messwerte und Bilder, Befunde werden gebündelt, unabhängig nachgestellt und zu einem Bericht verdichtet.

**Nie im Repo-Ordner laufen lassen** (schreibt `out/`): `mkdir -p /tmp/qa && cp automation/landeseiten_qa/* /tmp/qa/ && cd /tmp/qa`

1. Messen: `nohup /opt/node22/bin/node runner.mjs > runner.log 2>&1 &` (arbeitet `seiten.json` ab, höchstens 2 Browser, wiederaufnehmbar, bei 403/429 Pause). Einzelseite: `node seite_qa.mjs <url> <ordner> [--kaufweg]`.
2. Maschineller Zweitblick: `python3 vorab_scan.py` (zählt objektiv messbare Auffälligkeiten).
3. Sichtung (Workflow-Tool, `nurSichtung: true`): `workflow.mjs` mit `args = {basis:'/tmp/qa', chunks:[…aus chunks.json…], nurSichtung:true}`. Die Grenze liegt bei 2 gleichzeitigen Agenten je Workflow → mehrere Workflows nebeneinander starten.
4. `python3 extrahieren.py sichtung <runid> [<runid>…]` → `befunde_alle.json`, `seiten_urteile.json`.
5. Stufe 2 (`stufe2.mjs`, `args.modus`): `buendeln` → `extrahieren.py buendel <runid>` → `repro` und `ursache` (je ≤ 24 Bündel, parallel) → `extrahieren.py verdikte <run_repro> <run_ursache>` → `bericht` → `BERICHT.md`.
6. Fixes: jede Änderung nur mit Skript (Selbsttest, Sicherung, Rückweg), Echtprobe im Browser, Eintrag in `dropship/LANDESEITEN-QA-0312.md`.

`AGENT_KONTEXT.md` ist der Auftragstext der Prüfer (Hausregeln, Ehrlichkeit, was bewusst so ist). Pfade in `extrahieren.py` (`WFDIR`) zeigen auf die Workflow-Journale der Sitzung — bei neuer Sitzung anpassen.
