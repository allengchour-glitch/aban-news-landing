# CJ-Bestandsprüfung: Alter nach Risikogruppe (18.12.2026 08:21 UTC)

Quelle: `dropship/_cj_lager.tsv` (nur Ergebnis «ok»), Gruppen: besucht = `dropship/_besuchte_seiten_geprueft.tsv`, bestellt = Bestellungen der letzten 90 Tage, ganzer Katalog = aktive CJ-Ware im Export.
Ampel: **✓** alle Risikogruppen innerhalb SOLL

| Gruppe | Produkte | nie gültig geprüft | Median (T) | 90. Perzentil (T) | älter als |
|---|---:|---:|---:|---:|---|
| besucht | 1134 | 0 | 1.5 | 1.8 | 0 über 7 T |
| bestellt | 38 | 0 | 1.5 | 1.9 | 0 über 3 T |
| ganzer Katalog | 62678 | 7569 | 7.0 | 9.0 | 1634 über 30 T |

Prüfungen in den letzten 7 Tagen: 30252 (≈ 4321 je Tag). Ein 7-Tage-Zyklus über den ganzen Katalog bräuchte ≈ 8954 je Tag (je 10 Punkte).
