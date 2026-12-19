# CJ-Bestandsprüfung: Alter nach Risikogruppe (19.12.2026 08:57 UTC)

Quelle: `dropship/_cj_lager.tsv` (nur Ergebnis «ok»), Gruppen: besucht = `dropship/_besuchte_seiten_geprueft.tsv`, bestellt = Bestellungen der letzten 90 Tage, ganzer Katalog = aktive CJ-Ware im Export.
Ampel: **✓** alle Risikogruppen innerhalb SOLL

| Gruppe | Produkte | nie gültig geprüft | Median (T) | 90. Perzentil (T) | älter als |
|---|---:|---:|---:|---:|---|
| besucht | 1216 | 0 | 0.6 | 1.6 | 2 über 7 T |
| bestellt | 38 | 0 | 0.8 | 1.7 | 0 über 3 T |
| ganzer Katalog | 63526 | 7418 | 7.0 | 10.0 | 1633 über 30 T |

Prüfungen in den letzten 7 Tagen: 31686 (≈ 4526 je Tag). Ein 7-Tage-Zyklus über den ganzen Katalog bräuchte ≈ 9075 je Tag (je 10 Punkte).
