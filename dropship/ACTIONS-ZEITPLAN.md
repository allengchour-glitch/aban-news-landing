# GitHub-Actions-Zeitpläne auf main — Stand 2026-12-21 19:31 UTC

Erzeugt von `automation/actions_zeitplan_wache.py --wache` (überschreibt diese Datei). origin/main: 2026-12-21T20:21:56+01:00 64ed82beff.

**Ampel:** ⚠️ ACTIONS: fortura-bestand 19× rot seit 03.12. (bekannt: Repo-Secrets FORTURA_FTP_USER/FORTURA_FTP_PW veraltet, Betreiber) · silber-waechter 10× rot seit 12.12. (UNBEKANNT: Silber-Wächter: FEHLER beim Setzen auf Entwurf (Exit 2; 2 = Liste unplausibel oder über der Obergrenze, 6 = Rücklesen we)

Regel: ⚠️ ab 3 Fehlschlägen in Folge (failure/timed_out/startup_failure; cancelled/skipped übersprungen), Fenster 20 Zeitplan-Läufe auf main.
Bekannte Ursachen: `dropship/_actions_bekannt.tsv`.

| Workflow | Zustand | letzter Lauf | Ergebnis | rot in Folge | letzter Erfolg | Ursache |
|---|---|---|---|---|---|---|
| fortura-bestand.yml | active | 2026-12-21 11:15 | failure | 19 ⚠️ | 2026-12-01 21:59 | bekannt: Repo-Secrets FORTURA_FTP_USER/FORTURA_FTP_PW veraltet (neue Zugangsdaten seit Geräteersatz Dez. 2026); lokaler Abgleich läuft, Bestand geschützt — Betreiber (GitHub Settings → Secrets) |
| silber-waechter.yml | active | 2026-12-21 13:19 | failure | 10 ⚠️ | 2026-12-11 22:10 | UNBEKANNT: Silber-Wächter: FEHLER beim Setzen auf Entwurf (Exit 2; 2 = Liste unplausibel oder über der Obergrenze, 6 = Rücklesen weicht ab). Treffer: 67 (925-sterling-silver-herzformiges-zirkonia-armb-607700, 92 |
| printful-sync.yml | active | 2026-12-20 17:55 | failure | 1 | 2026-12-19 17:52 |  |
| auswahl-lauf.yml | active | 2026-12-21 00:45 | success | 0 | 2026-12-21 00:45 |  |
| bestseller-refresh.yml | active | 2026-12-21 14:27 | success | 0 | 2026-12-21 14:27 |  |
| cf-deploy-mainsite.yml | active | 2026-12-21 16:13 | success | 0 | 2026-12-21 16:13 |  |
| cj-reviews.yml | active | 2026-12-21 16:18 | success | 0 | 2026-12-21 16:18 |  |
| cj-tracking.yml | active | 2026-12-20 20:02 | success | 0 | 2026-12-20 20:02 |  |
| entwicklerbuero-tests.yml | active | 2026-12-21 13:30 | success | 0 | 2026-12-21 13:30 |  |
| gmc-schaufenster.yml | active | 2026-12-21 12:16 | success | 0 | 2026-12-21 12:16 |  |
| image-audit.yml | active | 2026-12-16 00:37 | success | 0 | 2026-12-16 00:37 |  |
| kaufweg-waechter.yml | active | 2026-12-21 18:16 | success | 0 | 2026-12-21 18:16 |  |
| lager-waechter.yml | active | 2026-12-21 13:11 | success | 0 | 2026-12-21 13:11 |  |
| merchant-versand.yml | active | 2026-12-21 13:22 | success | 0 | 2026-12-21 13:22 |  |
| metricool-freigabe.yml | active | 2026-12-21 13:31 | success | 0 | 2026-12-21 13:31 |  |
| printful-lager.yml | active | 2026-12-21 08:53 | success | 0 | 2026-12-21 08:53 |  |
| printful-tracking.yml | active | 2026-12-20 19:24 | success | 0 | 2026-12-20 19:24 |  |
| shop-autopilot.yml | active | 2026-12-21 16:10 | success | 0 | 2026-12-21 16:10 |  |
| shop-guards.yml | active | 2026-12-21 16:24 | success | 0 | 2026-12-21 16:24 |  |
| tages-update.yml | active | 2026-12-21 11:42 | success | 0 | 2026-12-21 11:42 |  |
| youtube-studio.yml | active | 2026-12-21 16:47 | success | 0 | 2026-12-21 16:47 |  |
