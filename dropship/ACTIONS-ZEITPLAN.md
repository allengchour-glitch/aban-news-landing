# GitHub-Actions-Zeitpläne auf main — Stand 2026-12-28 21:25 UTC

Erzeugt von `automation/actions_zeitplan_wache.py --wache` (überschreibt diese Datei). origin/main: 2026-12-28T21:50:37+01:00 3d32cf19de.

**Ampel:** ⚠️ ACTIONS: fortura-bestand ≥20× rot seit 03.12. (bekannt: Repo-Secrets FORTURA_FTP_USER/FORTURA_FTP_PW veraltet, Betreiber)

Regel: ⚠️ ab 3 Fehlschlägen in Folge (failure/timed_out/startup_failure; cancelled/skipped übersprungen), Fenster 20 Zeitplan-Läufe auf main.
Bekannte Ursachen: `dropship/_actions_bekannt.tsv`.

| Workflow | Zustand | letzter Lauf | Ergebnis | rot in Folge | letzter Erfolg | Ursache |
|---|---|---|---|---|---|---|
| fortura-bestand.yml | active | 2026-12-28 12:33 | failure | ≥20 ⚠️ | vor dem Fenster | bekannt: Repo-Secrets FORTURA_FTP_USER/FORTURA_FTP_PW veraltet (neue Zugangsdaten seit Geräteersatz Dez. 2026); lokaler Abgleich läuft, Bestand geschützt — Betreiber (GitHub Settings → Secrets) |
| cj-tracking.yml | active | 2026-12-27 20:38 | failure | 1 | 2026-12-26 20:06 |  |
| cj-wache.yml | active | 2026-12-28 12:31 | failure | 1 | 2026-12-27 10:44 |  |
| auswahl-lauf.yml | active | 2026-12-28 01:43 | success | 0 | 2026-12-28 01:43 |  |
| bestseller-refresh.yml | active | 2026-12-28 15:45 | success | 0 | 2026-12-28 15:45 |  |
| cf-deploy-mainsite.yml | active | 2026-12-28 17:14 | success | 0 | 2026-12-28 17:14 |  |
| cj-reviews.yml | active | 2026-12-28 07:29 | success | 0 | 2026-12-28 07:29 |  |
| entwicklerbuero-tests.yml | active | 2026-12-28 14:49 | success | 0 | 2026-12-28 14:49 |  |
| gmc-schaufenster.yml | active | 2026-12-28 13:38 | success | 0 | 2026-12-28 13:38 |  |
| image-audit.yml | active | 2026-12-22 11:56 | success | 0 | 2026-12-22 11:56 |  |
| kaufweg-waechter.yml | active | 2026-12-28 19:29 | success | 0 | 2026-12-28 19:29 |  |
| lager-waechter.yml | active | 2026-12-28 14:31 | success | 0 | 2026-12-28 14:31 |  |
| merchant-versand.yml | active | 2026-12-28 14:40 | success | 0 | 2026-12-28 14:40 |  |
| metricool-freigabe.yml | active | 2026-12-28 14:49 | success | 0 | 2026-12-28 14:49 |  |
| printful-lager.yml | active | 2026-12-28 09:48 | success | 0 | 2026-12-28 09:48 |  |
| printful-sync.yml | active | 2026-12-27 18:35 | success | 0 | 2026-12-27 18:35 |  |
| printful-tracking.yml | active | 2026-12-27 19:53 | success | 0 | 2026-12-27 19:53 |  |
| shop-autopilot.yml | active | 2026-12-28 17:13 | success | 0 | 2026-12-28 17:13 |  |
| shop-guards.yml | active | 2026-12-28 17:20 | success | 0 | 2026-12-28 17:20 |  |
| silber-waechter.yml | active | 2026-12-28 14:38 | success | 0 | 2026-12-28 14:38 |  |
| tages-update.yml | active | 2026-12-28 12:57 | success | 0 | 2026-12-28 12:57 |  |
| youtube-studio.yml | active | 2026-12-28 17:39 | success | 0 | 2026-12-28 17:39 |  |
