---
tags: [falle, teuer-gelernt]
quelle: Groq-Gegenlesung zweite Welle, 06.12.2026
gelernt: 2026-12-06
---
# Eine Pruefkette die beim ersten Rot stoppt verdeckt alle folgenden Probleme und eine langsame Probe wird nach jeder Antwort geschrieben

Die stuendliche Groq-Vorsorge (16 Selbsttests) brach beim ersten roten Glied ab: spaetere Glieder wurden nie geprueft, die Meldung nannte nur das erste Problem. Richtig ist eine Schleife ueber ALLE Glieder mit gesammelten roten Namen (/tmp/groq_limit_test.rot). Zweite Form derselben Klasse: das Statuswerkzeug schrieb die Konten-Karte erst am Ende des Laufs, ein Abbruch durch das aeussere timeout 40 verlor jede Antwort und die 413-Probe (kostet im bezahlten Tarif Geld) lief beim naechsten Mal von vorn. Regel: nach JEDER langsamen oder teuren Antwort sofort schreiben, bei nicht schreibbarem Speicher gar nicht erst fragen, und zwei verschachtelte Zeitlimits brauchen EINE gemeinsame Frist (PROBE_ZEIT_MS 25 s). Dazu: 403 heisst nicht ungueltig (Schutzdienst), nur 401; und jeder Begriff hat EINE Formel (Schluessel-Kennung, textKiDa()), zwei Zaehlungen driften auseinander. Selbsttests neutralisieren die Umgebung ihres Aufrufers und fassen nie echte /tmp-Dateien an.

Verwandt: [[Hypothese-mit-Datum]]
