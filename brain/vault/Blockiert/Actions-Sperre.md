---
tags: [erledigt, ci]
quelle: CLAUDE.md
gelernt: 2026-06-13
---
# GitHub Actions ist kontoweit gesperrt

**ERLEDIGT — Gegenmessung 06.12.: 1'102 Schedule-Läufe, neuester 06.12. 22:46 UTC.**

Gemessen 06.12.2026 23:55 UTC bis 07.12.2026 00:40 UTC mit `gh api 'repos/allengchour-glitch/aban-news-landing/actions/runs?event=schedule&per_page=1'`: total_count 1'102, neuester Lauf «CJ-Rückmeldung (Sendungen → Shopify)» (`cj-tracking.yml`) am 06.12. 22:46:17Z, success. Die Sperre besteht nicht mehr; «nur der User» trifft nicht mehr zu, es gibt nichts zu entsperren.

- Auf `origin/main` tragen **22 von 217** Workflow-Dateien einen aktiven `schedule:`-Block mit `cron:` (nicht 0; im Arbeitsbaum des Sitzungszweigs zeigt derselbe Messbefehl noch «4 von 167» — GitHub liest Zeitpläne nur von `main`). Mit Läufen belegt: `gmc-schaufenster` 38 (neuester 06.12. 13:54Z), `bestseller-refresh` 73, `shop-autopilot` 73, `shop-guards` 10, `image-audit` 10 — Einzelheiten in [[Vier-Crons-sind-wieder-aktiv-trotz-Nulldiaet]].
- Was weiter gilt: die Fair-Use-Vorsicht. Neue Zeitpläne nur einzeln und höchstens einmal pro Tag (CLAUDE.md: «Nulldiät bleibt»); sie betrifft NEUE Crons, nicht die 21 laufenden.
- Die Ursache war die [[GitHub-Spam-Markierung]]; auch deren Folgen sind weg.

## Stand 13.06.2026 (Historie — überholt)

> ⚠️ **TEILWEISE WIDERLEGT am 2026-09-12.** `push`- und `pull_request`-Workflows laufen wieder,
> gemessen an echten Laeufen auf PR #2514 (Voice Linter 90 s bis `success`, Quality Check 110 s).
> `schedule` und `workflow_dispatch` sind **nicht** geprueft. Details und Zahlen:
> [[Actions-Sperre-gilt-nicht-mehr-fuer-push-und-pull-request]]. Der Rest dieser Notiz
> beschreibt den Stand von 2026-06-13 und die Fair-Use-Vorsicht, die weiter gilt.

Grund war Fair-Use: **158 Workflows, rund 60 Crons**. Die Sperre ist eine Folge der
[[GitHub-Spam-Markierung]].

## Cron-Nulldiät

Auf `main` sind **alle `schedule:`-Blöcke auskommentiert** (0 aktive Crons), `workflow_dispatch`
bleibt überall manuell startbar.

**Regel: Crons nicht massenhaft reaktivieren** — sonst erneute Sperre. Nur einzeln, höchstens
einmal pro Tag, und erst wenn Actions stabil zurück ist.

## Was trotzdem autonom geht

1. **Shopify-Arbeit** vollständig über die Shopify-Werkzeuge — kein Actions nötig. Das ist der
   einzige echte autonome Hebel am Shop.
2. **PRs mergen** per GitHub-API `merge_pull_request`.
3. **Cron-Ersatz auf GitLab-CI:** siehe [[GitLab-Ersatz]].

Verwandt: [[Workflow-Name-Doppelpunkt]]
