---
tags: [falle, teuer-gelernt]
quelle: Session
gelernt: 2026-12-05
---
# Roter CI-Check an PR: erst Schritt und origin/main-Worktree messen (Zeitbombe in Test-Fixtures)

PR 3331 (Google-Schaufenster Nachfrage-Stufe) zeigte roten Check tests. Messung 05.12.2026: fehlgeschlagener Schritt = node automation/metricool_checkpoint_test.mjs; derselbe Test auf sauberem origin/main-Worktree (git worktree add --detach) ebenfalls rot (8 von 10), Skriptausgabe Planungszeitpunkt liegt in der Vergangenheit. Ursache: feste Fixture-Daten 2026-12-01T10:00:00 in metricool_checkpoint_test.mjs (4x) und review_safety_test.mjs (1x) liegen seit 01.12.2026 10:00 UTC in der Vergangenheit. Fix: relatives Datum Date.now() plus 2 Tage, beide Tests danach gruen (18/18, 9/9). Nicht gepusht (nur Branch status-tztnn1 erlaubt) sondern als spawn_task-Vorschlag task_4bb23a2f mit komplettem Patch. Regel: feste Kalenderdaten in Tests sind Zeitbomben; rotes CI zuerst am roten Schritt messen, dann auf sauberem main-Worktree gegenpruefen.

Verwandt: [[Hypothese-mit-Datum]]
