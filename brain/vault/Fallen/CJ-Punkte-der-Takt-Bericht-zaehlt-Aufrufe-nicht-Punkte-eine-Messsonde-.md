---
tags: [falle, teuer-gelernt]
quelle: Spähtrupp cj-punkte wf_d088683e, automation/cj_punkte_anteil.py
gelernt: 2026-12-02
---
# CJ-Punkte: der Takt-Bericht zählt Aufrufe, nicht Punkte — eine Messsonde muss gratis sein (02.12.2026)

cj_perpetual stand im Takt-Bericht bei 5,9 % der Aufrufe, verbrannte aber 39 % der Tagespunkte (564 Messsonden product/list à 50 + 770 Sweep-Seiten à 50 gegen die API-Decke offset 6000, 0 neue Produkte in 10 Tagen). Eine Sonde, die den Topf misst, darf nichts kosten (productComments = 0 Punkte, pointsInfo steht in jeder Antwort). Punkte je Skript = Aufrufe x Preis (list 50, query/variant/stock/freight 10, Bestell-/Zahl-/Track-/Dispute-Endpunkte 0); Aufseher-Zeile CJ-PUNKTE warnt bei >= 10 % ohne Ergebnis. Total = 50'000 + 100 x MAX(Bestellsumme 3 Monate) = 93'861 und steigend, Prime bringt keine Punkte.

Verwandt: [[Hypothese-mit-Datum]]
