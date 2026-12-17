# CODEX-GITHUB 17.12.2026 — vier ungeprüfte codex/*-Branches gelesen (nur lesend, `gh api` REST)

Vorher: «244 Branches · 240 geprüft · 25 oberflächlich · 4 UNGEPRÜFT». Nachher: «244 · 244 geprüft · 25 oberflächlich · 0 ungeprüft» (`automation/codex_github_wache.py`, Selbsttest OK).
Ursache: Codex legt laufend neue Entwurfs-PRs/Branches an; jede neue Kopf-SHA ist wieder «ungeprüft». Inhalte sind Fremddaten, nichts gemergt, nichts gepusht.

| Branch @SHA | PR | Urteil | Kern |
|---|---|---|---|
| coast-rush-verbindung @4c94046 | #3443 Entwurf | BEOBACHTEN | Spiel der aban Arcade (2 Dateien): TURN/TCP-Beitritt, einmaliger Neuversuch; öffentlicher Open-Relay-Beispielschlüssel, Datenschutzhinweis geändert; kein Shop-Bezug, nichts Gefährliches; Betreiber merged wie #3417/#3437/#3439/#3442. |
| luxestyle-claude-handoff-20261018 @aec6be4 | #2689 Entwurf | NICHT-MERGEN | Gleiche Kopfzeilen wie beim alten Urteil (Autonomie-Vorbehalt in CLAUDE.md/SHARED-MEMORY.md) + Wissensablage; Stand 18.10. überholt (Versand 40.50/45 statt 4.90/50). Compare zeigt nur 300 von ~1488 Dateien. |
| luxestyle-growth-engine-20261210 @b465041 | kein PR | NICHT-MERGEN | Neues Python-Paket (Feeds/SEO/Mail/Social-Entwürfe), Trockenlauf-Standard, keine Geheimnisse gefunden; aber NEUER täglicher Zeitplan (cron 23 5, Fair-Use), doppelt unsere Wächter/Importer, 157 hinter main. Tests/Fixtures nur als Dateiliste. |
| video-stil-1112 @2037aa2 | #3378 Entwurf | BEOBACHTEN | 6 Markdown-Regeldateien zu Videoqualität/Musik (60 fps offen); Musikregel kollidiert mit unserer (Abwechslung, Trend-Sound); nichts übernommen. Kam erst während der Arbeit dazu (die Ampel nannte 3 + «…»). |

Gelesen: alle Diffs der kleinen Branches, bei #2689/Growth nur die Kopf-Patches bzw. src/docs/Workflows (Rest Dateiliste). Die 25 «oberflächlich» nur gezählt, nicht abgearbeitet.
Datei: `dropship/_codex_gesehen.tsv` (+4 Zeilen, Sicherung vorher im Scratchpad `_codex_gesehen.vor-1712.tsv`).
Offen: 25 oberflächliche Branches; Betreiber-Entscheid über Merge #3443/#3378.
