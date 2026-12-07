---
tags: [referenz, ci, ueberholt]
quelle: SHARED-MEMORY.md
gelernt: 2026-06-27
---
# GitLab-CI als Cron-Ersatz

**ÜBERHOLT — Gegenmessung 06.12.: GitLab zuletzt 27.07., Zeitplan seit 25.11. gelöscht.**

Gemessen 06.12.2026 23:55 UTC bis 07.12.2026 00:40 UTC (`git log -1` auf den Ergebnis-Branches): `origin/brain/intel` zuletzt 27.06.2026, `origin/brain/auto` 26.07., `origin/brain/youtube` 27.07. — danach kam nichts mehr. Den GitLab-Zeitplan hat der Betreiber am 25.11. abgeschaltet und gelöscht (CLAUDE.md; Jobs durch Metricool ersetzt). Zeitgesteuerte Aufgaben laufen als GitHub-Actions-Zeitpläne (21 aktive, siehe [[Actions-Sperre]]) oder im Aufseher. Die Tabelle unten beschreibt nur noch den Stand vom Juni.

## Stand 27.06.2026 (Historie — überholt)

Weil [[Actions-Sperre]] gilt, laufen alle Automationen auf GitLab-CI, Projekt `aban-ci`
(`gitlab.com/allengchour/aban-ci`), Schedule `7 8 * * *` (täglich 08:07 Europe/Zurich).

## Ergebnis-Branches — nie `main`

| Branch | Inhalt |
|---|---|
| `brain/youtube` | `automation/SECOND-BRAIN.md` — gelernte Trends, Hashtags, Hooks |
| `brain/intel` | Produkt-Ideen, Caption-Vorschläge, Tages-Digest, Conversion-Radar, Merchant-Feed |
| `brain/auto` | Seiten-Selbstverbesserung abannews |

⚠️ `brain/intel` liefert seit 27.06. nichts — GitLab prüfen.

Langsame Jobs (`aban-upload`, `pinterest`) laufen **nur manuell**, nicht im Schedule
(Minuten-Budget).

Doku: `docs/GITLAB-SETUP.md`, `automation/autopilot/AUTOPILOT.md`
