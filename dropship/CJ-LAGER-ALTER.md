# CJ-Bestandsprüfung: Alter nach Risikogruppe (31.12.2026 02:09 UTC)

Quelle: `dropship/_cj_lager.tsv` (nur Ergebnis «ok»), Gruppen: besucht = `dropship/_besuchte_seiten_geprueft.tsv`, bestellt = Bestellungen der letzten 90 Tage, ganzer Katalog = aktive CJ-Ware im Export.
Ampel: **✓** alle Risikogruppen innerhalb SOLL

| Gruppe | Produkte | nie gültig geprüft | Median (T) | 90. Perzentil (T) | älter als |
|---|---:|---:|---:|---:|---|
| besucht | 2030 | 0 | 1.2 | 1.7 | 15 über 7 T |
| bestellt | 37 | 0 | 1.2 | 2.0 | 0 über 3 T |
| ganzer Katalog | 64295 | 5122 | 8.1 | 11.6 | 1347 über 30 T |

Prüfungen in den letzten 7 Tagen: 27586 (≈ 3940 je Tag). Ein 7-Tage-Zyklus über den ganzen Katalog bräuchte ≈ 9185 je Tag (je 10 Punkte).
