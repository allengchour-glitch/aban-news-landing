# GitHub-Actions-Zeitpläne auf main — Stand 2026-12-29 21:04 UTC

Erzeugt von `automation/actions_zeitplan_wache.py --wache` (überschreibt diese Datei). origin/main: 2026-12-29T21:45:53+01:00 3f772f485c.

**Ampel:** ⚠️ ACTIONS: fortura-bestand ≥20× rot seit 03.12. (bekannt: Repo-Secrets FORTURA_FTP_USER/FORTURA_FTP_PW veraltet, Betreiber)

Regel: ⚠️ ab 3 Fehlschlägen in Folge (failure/timed_out/startup_failure; cancelled/skipped übersprungen), Fenster 20 Zeitplan-Läufe auf main.
Bekannte Ursachen: `dropship/_actions_bekannt.tsv`.

| Workflow | Zustand | letzter Lauf | Ergebnis | rot in Folge | letzter Erfolg | Ursache |
|---|---|---|---|---|---|---|
| fortura-bestand.yml | active | 2026-12-29 11:44 | failure | ≥20 ⚠️ | vor dem Fenster | bekannt: Repo-Secrets FORTURA_FTP_USER/FORTURA_FTP_PW veraltet (neue Zugangsdaten seit Geräteersatz Dez. 2026); lokaler Abgleich läuft, Bestand geschützt — Betreiber (GitHub Settings → Secrets) |
| image-audit.yml | active | 2026-12-29 12:55 | failure | 1 | 2026-12-22 11:56 |  |
| auswahl-lauf.yml | active | 2026-12-29 04:02 | success | 0 | 2026-12-29 04:02 |  |
| bestseller-refresh.yml | active | 2026-12-29 14:39 | success | 0 | 2026-12-29 14:39 |  |
| cf-deploy-mainsite.yml | active | 2026-12-29 15:27 | success | 0 | 2026-12-29 15:27 |  |
| cj-reviews.yml | active | 2026-12-29 20:29 | success | 0 | 2026-12-29 20:29 |  |
| cj-tracking.yml | active | 2026-12-29 00:37 | success | 0 | 2026-12-29 00:37 |  |
| cj-wache.yml | active | 2026-12-29 11:43 | success | 0 | 2026-12-29 11:43 |  |
| entwicklerbuero-tests.yml | active | 2026-12-29 13:56 | success | 0 | 2026-12-29 13:56 |  |
| gmc-schaufenster.yml | active | 2026-12-29 12:59 | success | 0 | 2026-12-29 12:59 |  |
| kaufweg-waechter.yml | active | 2026-12-29 16:49 | success | 0 | 2026-12-29 16:49 |  |
| lager-waechter.yml | active | 2026-12-29 13:41 | success | 0 | 2026-12-29 13:41 |  |
| merchant-versand.yml | active | 2026-12-29 13:47 | success | 0 | 2026-12-29 13:47 |  |
| metricool-freigabe.yml | active | 2026-12-29 13:57 | success | 0 | 2026-12-29 13:57 |  |
| printful-lager.yml | active | 2026-12-29 09:35 | success | 0 | 2026-12-29 09:35 |  |
| printful-sync.yml | active | 2026-12-29 20:56 | success | 0 | 2026-12-29 20:56 |  |
| printful-tracking.yml | active | 2026-12-29 00:14 | success | 0 | 2026-12-29 00:14 |  |
| shop-autopilot.yml | active | 2026-12-29 15:25 | success | 0 | 2026-12-29 15:25 |  |
| shop-guards.yml | active | 2026-12-28 17:20 | success | 0 | 2026-12-28 17:20 |  |
| silber-waechter.yml | active | 2026-12-29 13:45 | success | 0 | 2026-12-29 13:45 |  |
| tages-update.yml | active | 2026-12-29 12:23 | cancelled | 0 | 2026-12-28 12:57 |  |
| youtube-studio.yml | active | 2026-12-28 17:39 | success | 0 | 2026-12-28 17:39 |  |
