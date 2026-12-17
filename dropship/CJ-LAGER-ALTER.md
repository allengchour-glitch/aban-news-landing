# CJ-Bestandsprüfung: Alter nach Risikogruppe (17.12.2026 10:15 UTC)

Quelle: `dropship/_cj_lager.tsv` (nur Ergebnis «ok»), Gruppen: besucht = `dropship/_besuchte_seiten_geprueft.tsv`, bestellt = Bestellungen der letzten 90 Tage, ganzer Katalog = aktive CJ-Ware im Export.
Ampel: **✓** alle Risikogruppen innerhalb SOLL

| Gruppe | Produkte | nie gültig geprüft | Median (T) | 90. Perzentil (T) | älter als |
|---|---:|---:|---:|---:|---|
| besucht | 1122 | 0 | 0.7 | 1.7 | 0 über 7 T |
| bestellt | 36 | 0 | 0.9 | 1.7 | 1 über 3 T |
| ganzer Katalog | 61871 | 7827 | 6.4 | 8.2 | 1640 über 30 T |

Prüfungen in den letzten 7 Tagen: 39092 (≈ 5584 je Tag). Ein 7-Tage-Zyklus über den ganzen Katalog bräuchte ≈ 8838 je Tag (je 10 Punkte).
