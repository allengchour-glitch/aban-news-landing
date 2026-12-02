---
tags: [falle, teuer-gelernt]
quelle: Kaufweg am Handy 02.12.2026
gelernt: 2026-12-02
---
# Lieferdatum der Seite muss die Feiertage der Kasse kennen

Seite zeigte 17.-31. Dez., die Kasse 17. Dez-4. Jan.: Shopify zaehlt gesetzliche Feiertage nicht als Werktag (Hilfe: Holidays don't count), die Theme-Schleife nur Mo-Fr. 25.12. und 1.1. sind 2026 Freitage. Fix automation/lieferdatum_feiertage_0312.py (4 Vorlagen), Waechter in kassen_lieferdatum_wache.py. Eine Python-Replik der Liquid-Schleife, die BEIDE gemessenen Daten trifft, ist der Beleg. Weitere Feiertage erst nach Kassenmessung ergaenzen.

Verwandt: [[Hypothese-mit-Datum]]
