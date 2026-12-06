---
tags: [falle, teuer-gelernt]
quelle: Kimi-Reserve groq_text.mjs 06.12.2026
gelernt: 2026-12-06
---
# Mutationsprobe und Standardpfade: ein Test, der Schutz ausbaut, darf nie in die echten /tmp-Dateien schreiben

Die Mutationsprobe «Attrappen-Schutz ausgebaut» (Test-Kopie mit entferntem Schutz) schrieb zwei Mock-Zeilen in das ECHTE /tmp/kimi_text_log.tsv und ein Mock-Guthaben 15.8 in die echte Sperrdatei: Standardpfade waren hartkodiert, und gerade der Fall «ohne umgelenkte Datei» lässt sie ungesetzt. Folge: Der Standardpfad ist per Umgebungsvariable (KIMI_TMP_DIR) in einen Wegwerf-Ordner umlenkbar, JEDER Testfall setzt sie, und der Ohne-Umleitung-Fall prüft zusätzlich, dass dort nichts entsteht. Dazu: Ein Guthaben-Endpunkt, der hinkt (zehn Aufrufe, sofort danach keine Änderung), ist kein Kostenzähler — Ausgaben aus der usage-Angabe jedes Aufrufs lokal summieren (Tagesdeckel), das Guthaben nur als zweite Sicherung (Boden). Und: Quell-Regex-Tests, die nur Muster im Code prüfen, brechen still, wenn jemand den Code umformt (zwei Tests der Textkette waren seit dem 04.12. rot und liefen nirgends regelmässig).


**Traegt der Skill `messgeraet-zuerst`** — dort gehoert die Regel hinein, damit sie
sich beim naechsten passenden Auftrag von selbst laedt.

Verwandt: [[Hypothese-mit-Datum]]
