---
tags: [falle, teuer-gelernt]
quelle: Groq-Gegenlesung wf_99ba10a1-a8d, 06.12.2026
gelernt: 2026-12-06
---
# Fehlerbehandlung als Weisse Liste und Sperrdatei ohne Frist (Groq-Gegenlesung)

groq_text.mjs zählte nur ERKANNTE Fehler (429-Tageslimit, 401/403/404/5xx) als Ausfall: ein 400 organization_restricted setzte nie einen Merker, die Importer zahlten weiter CJ-Punkte. Richtig: alles ausser Erfolg und bekanntem Limit ist Fehler, Unbekanntes wird erst durch WIEDERHOLUNG (Folgezähler je Schlüssel) zur Dauerstörung. Zwei Namen für dieselbe Sache (Gruppe g0 gegen org_…) verdoppeln ein Limit. Eine Sperrdatei braucht die Frist VOR jedem Versuch (continue umging sie, der Test mit abgestelltem unlinkSync fand die Endlosschleife). Eine Ampel, die nie wieder fragt, bleibt grün — täglich neu messen. Redundante Schutzschichten verstecken sich vor der Mutationsprobe: jede einzeln testbar machen und prüfen, was die Funktion leisten soll.


**Traegt der Skill `messgeraet-zuerst`** — dort gehoert die Regel hinein, damit sie
sich beim naechsten passenden Auftrag von selbst laedt.

Verwandt: [[Hypothese-mit-Datum]]
