# GitHub-Actions-Zeitpläne auf main — Stand 2026-12-23 02:51 UTC

Erzeugt von `automation/actions_zeitplan_wache.py --wache` (überschreibt diese Datei). origin/main: 2026-12-22T23:09:04+00:00 eda4f89d7b.

**Ampel:** ⚠️ ACTIONS: fortura-bestand ≥20× rot seit 03.12. (bekannt: Repo-Secrets FORTURA_FTP_USER/FORTURA_FTP_PW veraltet, Betreiber)

Regel: ⚠️ ab 3 Fehlschlägen in Folge (failure/timed_out/startup_failure; cancelled/skipped übersprungen), Fenster 20 Zeitplan-Läufe auf main.
Bekannte Ursachen: `dropship/_actions_bekannt.tsv`.

| Workflow | Zustand | letzter Lauf | Ergebnis | rot in Folge | letzter Erfolg | Ursache |
|---|---|---|---|---|---|---|
| fortura-bestand.yml | active | 2026-12-22 10:52 | failure | ≥20 ⚠️ | vor dem Fenster | bekannt: Repo-Secrets FORTURA_FTP_USER/FORTURA_FTP_PW veraltet (neue Zugangsdaten seit Geräteersatz Dez. 2026); lokaler Abgleich läuft, Bestand geschützt — Betreiber (GitHub Settings → Secrets) |
| auswahl-lauf.yml | active | 2026-12-23 01:48 | failure | 1 | 2026-12-22 02:53 |  |
| bestseller-refresh.yml | active | 2026-12-22 13:36 | success | 0 | 2026-12-22 13:36 |  |
| cf-deploy-mainsite.yml | active | 2026-12-22 14:37 | success | 0 | 2026-12-22 14:37 |  |
| cj-reviews.yml | active | 2026-12-22 23:35 | success | 0 | 2026-12-22 23:35 |  |
| cj-tracking.yml | active | 2026-12-22 21:26 | success | 0 | 2026-12-22 21:26 |  |
| entwicklerbuero-tests.yml | active | 2026-12-22 12:57 | success | 0 | 2026-12-22 12:57 |  |
| gmc-schaufenster.yml | active | 2026-12-22 12:01 | success | 0 | 2026-12-22 12:01 |  |
| image-audit.yml | active | 2026-12-22 11:56 | success | 0 | 2026-12-22 11:56 |  |
| kaufweg-waechter.yml | active | 2026-12-22 16:14 | success | 0 | 2026-12-22 16:14 |  |
| lager-waechter.yml | active | 2026-12-22 12:48 | success | 0 | 2026-12-22 12:48 |  |
| merchant-versand.yml | active | 2026-12-22 12:52 | success | 0 | 2026-12-22 12:52 |  |
| metricool-freigabe.yml | active | 2026-12-22 12:57 | success | 0 | 2026-12-22 12:57 |  |
| printful-lager.yml | active | 2026-12-22 08:53 | success | 0 | 2026-12-22 08:53 |  |
| printful-sync.yml | active | 2026-12-22 20:00 | success | 0 | 2026-12-22 20:00 |  |
| printful-tracking.yml | active | 2026-12-22 20:53 | success | 0 | 2026-12-22 20:53 |  |
| shop-autopilot.yml | active | 2026-12-22 14:36 | success | 0 | 2026-12-22 14:36 |  |
| shop-guards.yml | active | 2026-12-21 16:24 | success | 0 | 2026-12-21 16:24 |  |
| silber-waechter.yml | active | 2026-12-22 12:51 | success | 0 | 2026-12-22 12:51 |  |
| tages-update.yml | active | 2026-12-22 11:26 | success | 0 | 2026-12-22 11:26 |  |
| youtube-studio.yml | active | 2026-12-21 16:47 | success | 0 | 2026-12-21 16:47 |  |
