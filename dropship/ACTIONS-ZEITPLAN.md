# GitHub-Actions-Zeitpläne auf main — Stand 2026-12-21 12:33 UTC

Erzeugt von `automation/actions_zeitplan_wache.py --wache` (überschreibt diese Datei). origin/main: 2026-12-21T12:24:13+00:00 7f260cc5a8.

**Ampel:** ⚠️ ACTIONS: fortura-bestand 19× rot seit 03.12. (bekannt: Repo-Secrets FORTURA_FTP_USER/FORTURA_FTP_PW veraltet, Betreiber) · silber-waechter 9× rot seit 12.12. (UNBEKANNT: Silber-Wächter: FEHLER beim Setzen auf Entwurf (Exit 2; 2 = Liste unplausibel oder über der Obergrenze, 6 = Rücklesen we)

Regel: ⚠️ ab 3 Fehlschlägen in Folge (failure/timed_out/startup_failure; cancelled/skipped übersprungen), Fenster 20 Zeitplan-Läufe auf main.
Bekannte Ursachen: `dropship/_actions_bekannt.tsv`.

| Workflow | Zustand | letzter Lauf | Ergebnis | rot in Folge | letzter Erfolg | Ursache |
|---|---|---|---|---|---|---|
| fortura-bestand.yml | active | 2026-12-21 11:15 | failure | 19 ⚠️ | 2026-12-01 21:59 | bekannt: Repo-Secrets FORTURA_FTP_USER/FORTURA_FTP_PW veraltet (neue Zugangsdaten seit Geräteersatz Dez. 2026); lokaler Abgleich läuft, Bestand geschützt — Betreiber (GitHub Settings → Secrets) |
| silber-waechter.yml | active | 2026-12-20 10:57 | failure | 9 ⚠️ | 2026-12-11 22:10 | UNBEKANNT: Silber-Wächter: FEHLER beim Setzen auf Entwurf (Exit 2; 2 = Liste unplausibel oder über der Obergrenze, 6 = Rücklesen weicht ab). Treffer: 64 (925-sterling-silver-herzformiges-zirkonia-armb-607700, 92 |
| printful-sync.yml | active | 2026-12-20 17:55 | failure | 1 | 2026-12-19 17:52 |  |
| auswahl-lauf.yml | active | 2026-12-21 00:45 | success | 0 | 2026-12-21 00:45 |  |
| bestseller-refresh.yml | active | 2026-12-20 11:43 | success | 0 | 2026-12-20 11:43 |  |
| cf-deploy-mainsite.yml | active | 2026-12-20 12:52 | success | 0 | 2026-12-20 12:52 |  |
| cj-reviews.yml | active | 2026-12-21 06:27 | success | 0 | 2026-12-21 06:27 |  |
| cj-tracking.yml | active | 2026-12-20 20:02 | success | 0 | 2026-12-20 20:02 |  |
| entwicklerbuero-tests.yml | active | 2026-12-20 11:07 | success | 0 | 2026-12-20 11:07 |  |
| gmc-schaufenster.yml | active | 2026-12-21 12:16 | success | 0 | 2026-12-21 12:16 |  |
| image-audit.yml | active | 2026-12-16 00:37 | success | 0 | 2026-12-16 00:37 |  |
| kaufweg-waechter.yml | active | 2026-12-20 14:54 | success | 0 | 2026-12-20 14:54 |  |
| lager-waechter.yml | active | 2026-12-20 10:54 | success | 0 | 2026-12-20 10:54 |  |
| merchant-versand.yml | active | 2026-12-20 10:58 | success | 0 | 2026-12-20 10:58 |  |
| metricool-freigabe.yml | active | 2026-12-20 11:08 | success | 0 | 2026-12-20 11:08 |  |
| printful-lager.yml | active | 2026-12-21 08:53 | success | 0 | 2026-12-21 08:53 |  |
| printful-tracking.yml | active | 2026-12-20 19:24 | success | 0 | 2026-12-20 19:24 |  |
| shop-autopilot.yml | active | 2026-12-20 12:50 | success | 0 | 2026-12-20 12:50 |  |
| shop-guards.yml | active | 2026-12-15 02:57 | success | 0 | 2026-12-15 02:57 |  |
| tages-update.yml | active | 2026-12-21 11:42 | success | 0 | 2026-12-21 11:42 |  |
| youtube-studio.yml | active | 2026-12-15 03:29 | success | 0 | 2026-12-15 03:29 |  |
