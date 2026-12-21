# CJ-Bestandsprüfung: Alter nach Risikogruppe (21.12.2026 00:31 UTC)

Quelle: `dropship/_cj_lager.tsv` (nur Ergebnis «ok»), Gruppen: besucht = `dropship/_besuchte_seiten_geprueft.tsv`, bestellt = Bestellungen der letzten 90 Tage, ganzer Katalog = aktive CJ-Ware im Export.
Ampel: **✓** alle Risikogruppen innerhalb SOLL

| Gruppe | Produkte | nie gültig geprüft | Median (T) | 90. Perzentil (T) | älter als |
|---|---:|---:|---:|---:|---|
| besucht | 1265 | 0 | 0.6 | 1.8 | 1 über 7 T |
| bestellt | 38 | 0 | 0.6 | 1.6 | 0 über 3 T |
| ganzer Katalog | 64828 | 6847 | 4.7 | 11.2 | 1630 über 30 T |

Prüfungen in den letzten 7 Tagen: 36611 (≈ 5230 je Tag). Ein 7-Tage-Zyklus über den ganzen Katalog bräuchte ≈ 9261 je Tag (je 10 Punkte).
