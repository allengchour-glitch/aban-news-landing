# CJ-Bestandsprüfung: Alter nach Risikogruppe (13.12.2026 12:48 UTC)

Quelle: `dropship/_cj_lager.tsv` (nur Ergebnis «ok»), Gruppen: besucht = `dropship/_besuchte_seiten_geprueft.tsv`, bestellt = Bestellungen der letzten 90 Tage, ganzer Katalog = aktive CJ-Ware im Export.
Ampel: **✓** alle Risikogruppen innerhalb SOLL

| Gruppe | Produkte | nie gültig geprüft | Median (T) | 90. Perzentil (T) | älter als |
|---|---:|---:|---:|---:|---|
| besucht | 1065 | 0 | 0.8 | 1.9 | 0 über 7 T |
| bestellt | 34 | 0 | 1.0 | 1.9 | 0 über 3 T |
| ganzer Katalog | 60109 | 9698 | 3.0 | 6.5 | 1661 über 30 T |

Prüfungen in den letzten 7 Tagen: 48764 (≈ 6966 je Tag). Ein 7-Tage-Zyklus über den ganzen Katalog bräuchte ≈ 8587 je Tag (je 10 Punkte).
