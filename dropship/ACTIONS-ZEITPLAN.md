# GitHub-Actions-Zeitpläne auf main — Stand 2026-12-30 17:59 UTC

Erzeugt von `automation/actions_zeitplan_wache.py --wache` (überschreibt diese Datei). origin/main: 2026-12-30T18:51:05+01:00 042db97cc3.

**Ampel:** ⚠️ ACTIONS: fortura-bestand ≥20× rot seit 03.12. (bekannt: Repo-Secrets FORTURA_FTP_USER/FORTURA_FTP_PW veraltet, Betreiber)

Regel: ⚠️ ab 3 Fehlschlägen in Folge (failure/timed_out/startup_failure; cancelled/skipped übersprungen), Fenster 20 Zeitplan-Läufe auf main.
Bekannte Ursachen: `dropship/_actions_bekannt.tsv`.

| Workflow | Zustand | letzter Lauf | Ergebnis | rot in Folge | letzter Erfolg | Ursache |
|---|---|---|---|---|---|---|
| fortura-bestand.yml | active | 2026-12-30 11:21 | failure | ≥20 ⚠️ | vor dem Fenster | bekannt: Repo-Secrets FORTURA_FTP_USER/FORTURA_FTP_PW veraltet (neue Zugangsdaten seit Geräteersatz Dez. 2026); lokaler Abgleich läuft, Bestand geschützt — Betreiber (GitHub Settings → Secrets) |
| gmc-schaufenster.yml | active | 2026-12-30 12:12 | failure | 1 | 2026-12-29 12:59 |  |
| image-audit.yml | active | 2026-12-29 12:55 | failure | 1 | 2026-12-22 11:56 |  |
| printful-lager.yml | active | 2026-12-30 09:19 | failure | 1 | 2026-12-29 09:35 |  |
| tages-update.yml | active | 2026-12-30 11:47 | failure | 1 | 2026-12-28 12:57 |  |
| auswahl-lauf.yml | active | 2026-12-30 02:17 | success | 0 | 2026-12-30 02:17 |  |
| bestseller-refresh.yml | active | 2026-12-30 13:45 | success | 0 | 2026-12-30 13:45 |  |
| cf-deploy-mainsite.yml | active | 2026-12-30 14:42 | success | 0 | 2026-12-30 14:42 |  |
| cj-reviews.yml | active | 2026-12-30 07:22 | success | 0 | 2026-12-30 07:22 |  |
| cj-tracking.yml | active | 2026-12-29 22:12 | success | 0 | 2026-12-29 22:12 |  |
| cj-wache.yml | active | 2026-12-30 11:19 | success | 0 | 2026-12-30 11:19 |  |
| entwicklerbuero-tests.yml | active | 2026-12-30 13:08 | success | 0 | 2026-12-30 13:08 |  |
| kaufweg-waechter.yml | active | 2026-12-30 16:38 | success | 0 | 2026-12-30 16:38 |  |
| lager-waechter.yml | active | 2026-12-30 12:56 | success | 0 | 2026-12-30 12:56 |  |
| merchant-versand.yml | active | 2026-12-30 12:59 | success | 0 | 2026-12-30 12:59 |  |
| metricool-freigabe.yml | active | 2026-12-30 13:09 | success | 0 | 2026-12-30 13:09 |  |
| printful-sync.yml | active | 2026-12-29 20:56 | success | 0 | 2026-12-29 20:56 |  |
| printful-tracking.yml | active | 2026-12-29 21:52 | success | 0 | 2026-12-29 21:52 |  |
| shop-autopilot.yml | active | 2026-12-30 14:41 | success | 0 | 2026-12-30 14:41 |  |
| shop-guards.yml | active | 2026-12-28 17:20 | success | 0 | 2026-12-28 17:20 |  |
| silber-waechter.yml | active | 2026-12-30 12:58 | success | 0 | 2026-12-30 12:58 |  |
| youtube-studio.yml | active | 2026-12-28 17:39 | success | 0 | 2026-12-28 17:39 |  |
