# CJ-Bestandsprüfung: Alter nach Risikogruppe (07.12.2026 05:15 UTC)

Quelle: `dropship/_cj_lager.tsv` (nur Ergebnis «ok»), Gruppen: besucht = `dropship/_besuchte_seiten_geprueft.tsv`, bestellt = Bestellungen der letzten 90 Tage, ganzer Katalog = aktive CJ-Ware im Export.
Ampel: **✓** alle Risikogruppen innerhalb SOLL

| Gruppe | Produkte | nie gültig geprüft | Median (T) | 90. Perzentil (T) | älter als |
|---|---:|---:|---:|---:|---|
| besucht | 1005 | 0 | 0.7 | 1.8 | 0 über 7 T |
| bestellt | 28 | 0 | 0.9 | 1.8 | 0 über 3 T |
| ganzer Katalog | 55979 | 19252 | 47.2 | 49.3 | 28145 über 30 T |

Prüfungen in den letzten 7 Tagen: 7284 (≈ 1040 je Tag). Ein 7-Tage-Zyklus über den ganzen Katalog bräuchte ≈ 7997 je Tag (je 10 Punkte).
