---
tags: [falle, teuer-gelernt]
quelle: Routine Verbesserungsrunde 06.12.2026 00:25 UTC, automation/kassen_lieferdatum_wache.py
gelernt: 2026-12-06
---
# Wächter-Zweitmuster ohne Kontext: Gangreserve als Lieferzusage (06.12.2026)

Die Wache kassen_lieferdatum_wache.py meldete ZUSAGE CH-LAGER, weil der eigene Uhren-Kollektionstext «Gangreserve … etwa ein bis zwei Tagen» das ausgeschriebene Muster _ZWORT traf: Dieses Zweitmuster (Sprechertext der Reels) hatte keinen CH-Lager-Kontext, das Ziffern-Muster 4 hatte ihn. Fix: «Werktagen» trifft überall, «Tagen» nur mit CH-Lager-Wort. Regel: Ein Zweitmuster in anderer Schreibweise erbt den Kontextschutz des ersten nicht — je Muster ein Kontext-Kanarienvogel mit dem echten Fehlfall plus Mutationsprobe je Schutzbedingung; Texte, die wir selbst schreiben (SEO-Fachsprache wie Gangreserve, Akkulaufzeit, Garantie), treffen sonst irgendwann die eigene Wache.


**Traegt der Skill `messgeraet-zuerst`** — dort gehoert die Regel hinein, damit sie
sich beim naechsten passenden Auftrag von selbst laedt.

Verwandt: [[Hypothese-mit-Datum]]
