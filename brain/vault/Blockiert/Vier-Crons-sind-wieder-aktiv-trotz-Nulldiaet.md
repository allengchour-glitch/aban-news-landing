---
tags: [erledigt, ci]
quelle: Session 2026-09-12, Messung an .github/workflows/
gelernt: 2026-09-12
---
# Vier Crons sind wieder aktiv trotz Nulldiaet

**ERLEDIGT — Gegenmessung 06.12.: alle vier laufen seit 24.–29.09. (73/73/10/10 Läufe).**

Gemessen 06.12.2026 23:55 UTC bis 07.12.2026 00:40 UTC mit `gh api 'repos/allengchour-glitch/aban-news-landing/actions/workflows/<datei>/runs?event=schedule&per_page=1'` (total_count, neuester Lauf; erster Lauf über `page=<total_count>`):

| Workflow | Schedule-Läufe | erster | neuester |
|---|---|---|---|
| `bestseller-refresh.yml` | 73 | 24.09. 11:15Z | 06.12. 15:20Z success |
| `shop-autopilot.yml` | 73 | 24.09. 12:10Z | 06.12. 15:56Z success |
| `shop-guards.yml` | 10 | 28.09. 14:40Z | 30.11. 19:47Z success |
| `image-audit.yml` | 10 | 29.09. 10:50Z | 01.12. 22:58Z **failure** |

Die Prognose von unten («in der Sekunde, in der die Sperre fällt, starten sie von selbst») ist eingetreten; die Zahl «0 aktive Crons» stimmt seit dem 24.09. nicht mehr — auf `origin/main` sind es **21 von 217** Workflow-Dateien. **Falle:** GitHub führt Zeitpläne nur vom Standardzweig `main` aus; der Messbefehl unten liefert im Arbeitsbaum des Sitzungszweigs `claude/luxestyle-status-tztnn1` weiterhin «4 von 167» (Nulldiät-Stand) — wer dort misst, glaubt «die vier feuern nicht». Richtig gelesen (`origin/main`, vorher `git fetch origin main`):

```bash
for f in $(git ls-tree -r --name-only origin/main .github/workflows | grep -E '\.ya?ml$'); do
  t=$(git show "origin/main:$f"); echo "$t" | grep -qE '^\s*schedule:\s*$' && echo "$t" | grep -qE '^\s*-\s*cron:' && echo "$f"
done | wc -l      # 06.12.2026: 21
```

Für `gmc-schaufenster` liegt die Betreiber-Freigabe «dauerfreigabe ja» vor (CLAUDE.md). Nebenbefund: die letzten drei Läufe von `image-audit.yml` (17.11., 24.11., 01.12.) stehen auf failure, beim jüngsten scheitert der Schritt «Vision-Audit»; davor liefen 27.10., 03.11. und 10.11. durch. Siehe auch [[Actions-Sperre]].

## Stand 12.09.2026 (Historie — überholt)

Das Gedaechtnis sagt seit 2026-06-13 (Cron-Nulldiaet, PR #828): **„ALLE ~60 `schedule:`-Blöcke
auskommentiert, 0 aktive Crons"**. Gemessen am 2026-09-12 stimmt das nicht mehr.

Von 167 Workflow-Dateien haben **vier** einen aktiven `schedule:`-Block mit `cron:`:

| Workflow | Cron |
|---|---|
| `bestseller-refresh.yml` | `0 6 * * *` (taeglich) |
| `shop-autopilot.yml` | `45 6 * * *` (taeglich) |
| `image-audit.yml` | `30 4 * * 2` (Di) |
| `shop-guards.yml` | `0 7 * * 1` (Mo) |

Messbefehl:

```bash
for f in .github/workflows/*.yml; do
  grep -qE "^\s*schedule:\s*$" "$f" && grep -qE "^\s*-\s*cron:" "$f" && echo "$f"
done
```

**Warum das zaehlt:** die Fair-Use-Sperre kam von zu vielen Laeufen. Solange Actions gesperrt ist,
laufen diese vier nicht — aber **in der Sekunde, in der die Sperre faellt, starten sie von selbst**.
Zwei davon taeglich. Wer dann noch weitere reaktiviert, geht von einer falschen Basis (0) aus.

**Bewusst nicht geaendert:** die vier gehoeren zum Shop-Autopilot und koennen absichtlich so
stehen. Das zu entscheiden ist Sache des Users beziehungsweise der Dropship-Session, nicht eines
Nebenbefunds. Festgehalten, damit die Zahl „0" nicht weiter als Tatsache gilt.

Verwandt: [[Hypothese-mit-Datum]]
