# CJ-Bestandsprüfung: Alter nach Risikogruppe (27.12.2026 22:07 UTC)

Quelle: `dropship/_cj_lager.tsv` (nur Ergebnis «ok»), Gruppen: besucht = `dropship/_besuchte_seiten_geprueft.tsv`, bestellt = Bestellungen der letzten 90 Tage, ganzer Katalog = aktive CJ-Ware im Export.
Ampel: **✓** alle Risikogruppen innerhalb SOLL

| Gruppe | Produkte | nie gültig geprüft | Median (T) | 90. Perzentil (T) | älter als |
|---|---:|---:|---:|---:|---|
| besucht | 1678 | 0 | 0.1 | 1.6 | 0 über 7 T |
| bestellt | 40 | 0 | 0.1 | 1.6 | 1 über 3 T |
| ganzer Katalog | 65217 | 5884 | 7.5 | 13.9 | 1511 über 30 T |

Prüfungen in den letzten 7 Tagen: 29419 (≈ 4202 je Tag). Ein 7-Tage-Zyklus über den ganzen Katalog bräuchte ≈ 9316 je Tag (je 10 Punkte).
