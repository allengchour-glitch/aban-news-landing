---
tags: [falle, teuer-gelernt]
quelle: Verbesserungsrunde 05.12.2026 08:25 UTC
gelernt: 2026-12-05
---
# Neuer Tageswächter im Aufseher: START/FERTIG-Marken und Nachhol-Helfer von Anfang an

Der Elektronik-SEO-Wächter hinterliess im Aufseher ein leeres Log (touch vor dem Start, Python puffert, Lauf von timeout/Neustart beendet): der Tag galt als erledigt, obwohl nichts lief. Regel: jeder neue Tageswächter druckt START zuerst (flush), am Ende FERTIG oder PAUSE, das Tor lautet [ ALTER > 86400 ] || absturz_nachholen LOG || still_gestorben LOG, die Warnung kommt aus letzter_lauf LOG, python3 -u. Ein leeres Log ist ein Befund, kein Erfolg.

Verwandt: [[Hypothese-mit-Datum]]
