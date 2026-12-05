---
tags: [falle, teuer-gelernt]
quelle: Session
gelernt: 2026-12-05
---
# Lieferhinweis-Kasten: Geschenkkarte stand schon drin (Duplikat zurueckgenommen)

Am 05.12.2026 16:12 UTC wollte ich im Anlass-Hinweiskasten (Metafeld luxe.anlass_hinweis, Block lux_anlass_hinweis in templates/product.json) fuer Geschenkwelten ohne CH-Lager-Link «Am schnellsten: Digitale Geschenkkarte» setzen. Die Nachmessung auf der oeffentlichen Seite zeigte ein Duplikat: der Live-Block druckt unter JEDEM Kasten die statische Zeile «Oder die Geschenkkarte» (LX-GESCHENKKARTE-2711, seit 27.11.), dazu der unpassende Zusatz «das genaue Lieferdatum zeigt die Kasse». Zurueckgenommen (git checkout + SCHARF=1 python3 automation/anlass_lieferzeit_wache.py --hinweis, Metafeld zurueckgelesen, Seite mit ?cb= nachgemessen = eine Zeile). Regel: vor Ergaenzungen am Hinweiskasten den GERENDERTEN Live-Block lesen, nicht nur das Metafeld. Pruefung der oeffentlichen Seite mit Cache-Buster ?cb=<zahl>, sonst alter Seiten-Cache.

Verwandt: [[Hypothese-mit-Datum]]
