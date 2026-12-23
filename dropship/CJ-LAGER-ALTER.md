# CJ-Bestandsprüfung: Alter nach Risikogruppe (23.12.2026 02:36 UTC)

Quelle: `dropship/_cj_lager.tsv` (nur Ergebnis «ok»), Gruppen: besucht = `dropship/_besuchte_seiten_geprueft.tsv`, bestellt = Bestellungen der letzten 90 Tage, ganzer Katalog = aktive CJ-Ware im Export.
Ampel: **✓** alle Risikogruppen innerhalb SOLL

| Gruppe | Produkte | nie gültig geprüft | Median (T) | 90. Perzentil (T) | älter als |
|---|---:|---:|---:|---:|---|
| besucht | 1694 | 0 | 1.0 | 1.9 | 2 über 7 T |
| bestellt | 38 | 0 | 0.5 | 1.6 | 0 über 3 T |
| ganzer Katalog | 65849 | 6153 | 3.9 | 11.8 | 1616 über 30 T |

Prüfungen in den letzten 7 Tagen: 48680 (≈ 6954 je Tag). Ein 7-Tage-Zyklus über den ganzen Katalog bräuchte ≈ 9407 je Tag (je 10 Punkte).
