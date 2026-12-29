# CJ-Bestandsprüfung: Alter nach Risikogruppe (29.12.2026 04:37 UTC)

Quelle: `dropship/_cj_lager.tsv` (nur Ergebnis «ok»), Gruppen: besucht = `dropship/_besuchte_seiten_geprueft.tsv`, bestellt = Bestellungen der letzten 90 Tage, ganzer Katalog = aktive CJ-Ware im Export.
Ampel: **✓** alle Risikogruppen innerhalb SOLL

| Gruppe | Produkte | nie gültig geprüft | Median (T) | 90. Perzentil (T) | älter als |
|---|---:|---:|---:|---:|---|
| besucht | 1780 | 0 | 1.4 | 1.4 | 0 über 7 T |
| bestellt | 39 | 0 | 1.4 | 1.4 | 1 über 3 T |
| ganzer Katalog | 64402 | 5159 | 7.9 | 11.3 | 1372 über 30 T |

Prüfungen in den letzten 7 Tagen: 28450 (≈ 4064 je Tag). Ein 7-Tage-Zyklus über den ganzen Katalog bräuchte ≈ 9200 je Tag (je 10 Punkte).
