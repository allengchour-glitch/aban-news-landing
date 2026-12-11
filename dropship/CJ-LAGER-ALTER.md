# CJ-Bestandsprüfung: Alter nach Risikogruppe (11.12.2026 01:06 UTC)

Quelle: `dropship/_cj_lager.tsv` (nur Ergebnis «ok»), Gruppen: besucht = `dropship/_besuchte_seiten_geprueft.tsv`, bestellt = Bestellungen der letzten 90 Tage, ganzer Katalog = aktive CJ-Ware im Export.
Ampel: **✓** alle Risikogruppen innerhalb SOLL

| Gruppe | Produkte | nie gültig geprüft | Median (T) | 90. Perzentil (T) | älter als |
|---|---:|---:|---:|---:|---|
| besucht | 1068 | 0 | 0.4 | 1.4 | 0 über 7 T |
| bestellt | 33 | 0 | 0.5 | 1.4 | 0 über 3 T |
| ganzer Katalog | 58688 | 9773 | 1.9 | 51.0 | 14886 über 30 T |

Prüfungen in den letzten 7 Tagen: 33912 (≈ 4844 je Tag). Ein 7-Tage-Zyklus über den ganzen Katalog bräuchte ≈ 8384 je Tag (je 10 Punkte).
