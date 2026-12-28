# GitHub-Actions-Zeitpläne auf main — Stand 2026-12-28 00:07 UTC

Erzeugt von `automation/actions_zeitplan_wache.py --wache` (überschreibt diese Datei). origin/main: 2026-12-28T01:02:03+01:00 007a99b507.

**Ampel:** ⚠️ ACTIONS: fortura-bestand ≥20× rot seit 03.12. (bekannt: Repo-Secrets FORTURA_FTP_USER/FORTURA_FTP_PW veraltet, Betreiber)

Regel: ⚠️ ab 3 Fehlschlägen in Folge (failure/timed_out/startup_failure; cancelled/skipped übersprungen), Fenster 20 Zeitplan-Läufe auf main.
Bekannte Ursachen: `dropship/_actions_bekannt.tsv`.

| Workflow | Zustand | letzter Lauf | Ergebnis | rot in Folge | letzter Erfolg | Ursache |
|---|---|---|---|---|---|---|
| fortura-bestand.yml | active | 2026-12-27 10:44 | failure | ≥20 ⚠️ | vor dem Fenster | bekannt: Repo-Secrets FORTURA_FTP_USER/FORTURA_FTP_PW veraltet (neue Zugangsdaten seit Geräteersatz Dez. 2026); lokaler Abgleich läuft, Bestand geschützt — Betreiber (GitHub Settings → Secrets) |
| cj-tracking.yml | active | 2026-12-27 20:38 | failure | 1 | 2026-12-26 20:06 |  |
| auswahl-lauf.yml | active | 2026-12-27 01:02 | success | 0 | 2026-12-27 01:02 |  |
| bestseller-refresh.yml | active | 2026-12-27 12:46 | success | 0 | 2026-12-27 12:46 |  |
| cf-deploy-mainsite.yml | active | 2026-12-27 13:58 | success | 0 | 2026-12-27 13:58 |  |
| cj-reviews.yml | active | 2026-12-27 22:40 | success | 0 | 2026-12-27 22:40 |  |
| cj-wache.yml | active | 2026-12-27 10:44 | success | 0 | 2026-12-27 10:44 |  |
| entwicklerbuero-tests.yml | active | 2026-12-27 12:03 | success | 0 | 2026-12-27 12:03 |  |
| gmc-schaufenster.yml | active | 2026-12-27 11:24 | success | 0 | 2026-12-27 11:24 |  |
| image-audit.yml | active | 2026-12-22 11:56 | success | 0 | 2026-12-22 11:56 |  |
| kaufweg-waechter.yml | active | 2026-12-27 15:44 | success | 0 | 2026-12-27 15:44 |  |
| lager-waechter.yml | active | 2026-12-27 11:53 | success | 0 | 2026-12-27 11:53 |  |
| merchant-versand.yml | active | 2026-12-27 11:56 | success | 0 | 2026-12-27 11:56 |  |
| metricool-freigabe.yml | active | 2026-12-27 12:04 | success | 0 | 2026-12-27 12:04 |  |
| printful-lager.yml | active | 2026-12-27 08:49 | success | 0 | 2026-12-27 08:49 |  |
| printful-sync.yml | active | 2026-12-27 18:35 | success | 0 | 2026-12-27 18:35 |  |
| printful-tracking.yml | active | 2026-12-27 19:53 | success | 0 | 2026-12-27 19:53 |  |
| shop-autopilot.yml | active | 2026-12-27 13:56 | success | 0 | 2026-12-27 13:56 |  |
| shop-guards.yml | active | 2026-12-21 16:24 | success | 0 | 2026-12-21 16:24 |  |
| silber-waechter.yml | active | 2026-12-27 11:55 | success | 0 | 2026-12-27 11:55 |  |
| tages-update.yml | active | 2026-12-27 11:05 | success | 0 | 2026-12-27 11:05 |  |
| youtube-studio.yml | active | 2026-12-21 16:47 | success | 0 | 2026-12-21 16:47 |  |
