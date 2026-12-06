# CJ-Bestandsprüfung: Alter nach Risikogruppe (06.12.2026 12:47 UTC)

Quelle: `dropship/_cj_lager.tsv` (nur Ergebnis «ok»), Gruppen: besucht = `dropship/_besuchte_seiten_geprueft.tsv`, bestellt = Bestellungen der letzten 90 Tage, ganzer Katalog = aktive CJ-Ware im Export.
Ampel: **✓** alle Risikogruppen innerhalb SOLL

| Gruppe | Produkte | nie gültig geprüft | Median (T) | 90. Perzentil (T) | älter als |
|---|---:|---:|---:|---:|---|
| besucht | 1005 | 0 | 1.1 | 2.0 | 27 über 7 T |
| bestellt | 29 | 0 | 0.2 | 2.0 | 0 über 3 T |
| ganzer Katalog | 55979 | 21412 | 46.6 | 48.6 | 28172 über 30 T |

Prüfungen in den letzten 7 Tagen: 4887 (≈ 698 je Tag). Ein 7-Tage-Zyklus über den ganzen Katalog bräuchte ≈ 7997 je Tag (je 10 Punkte).
