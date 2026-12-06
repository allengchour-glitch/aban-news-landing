---
tags: [falle, teuer-gelernt]
quelle: Routine Verbesserungsrunde 06.12.2026 (CJ-Bestandsprüfung)
gelernt: 2026-12-06
---
# Alter der letzten GÜLTIGEN Prüfung je Risikogruppe messen; ein globaler Stopp sperrt alle dahinter aus

CJ-Bestandsprüfung 06.12.2026: Ein Ledger mit 99'000 Zeilen sah gesund aus, aber nur das Ergebnis «ok» ist eine Prüfung. 21'672 von 55'979 aktiven CJ-Produkten hatten nie ein gültiges Ergebnis, 49 BESUCHTE Seiten (43 pid-Ware) seit der Sperre der Zusatzkonten (06.10.) keines. Neue Wache cj_lager_alter_wache.py misst das Alter der letzten gültigen Prüfung je Risikogruppe (besucht / bestellt / Katalog) statt Prüfungen je Tag. Im DRY-Lauf des neuen Hauptkonto-Wegs stand in der Statistik pid-hauptkonto 0 und pid-gestoppt 37: ein nicht erlaubter Artikel vorn in der Liste setzte den globalen Stopp und sperrte alle dahinter aus — die Statistik lesen, nicht nur «lief durch». Die Arbeitsliste muss besuchte/bestellte Produkte VOR dem Rest führen, SKU und pid gemeinsam, sonst erreicht ein Lauf mit Timeout die hintere Hälfte nie. Der Wächter fand den nächsten Rest selbst: 1 besuchtes Produkt mit unbekannter SKU-Form (CJLT29620500001 → Stamm CJLT2962050, 58 Produkte). Stichprobe 160 live bei CJ: 0 Varianten mit Bestand 0, 1 pid-Produkt von CJ entfernt und kaufbar — 1 von 50 trägt keine Hochrechnung (0,35–10,5 %).


**Traegt der Skill `messgeraet-zuerst`** — dort gehoert die Regel hinein, damit sie
sich beim naechsten passenden Auftrag von selbst laedt.

Verwandt: [[Hypothese-mit-Datum]]
