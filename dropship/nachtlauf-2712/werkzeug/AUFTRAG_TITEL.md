# Auftrag: falsche und holprige Produkttitel finden und neu schreiben (nur Vorschläge, NICHTS in den Shop schreiben)

Shop: LuxeStyle, Schweiz. Viele Titel stammen aus schlechter Maschinenübersetzung. Etwa jeder achte ist falsch (nennt ein anderes Ding, als das Foto zeigt) oder unverständlich.
Arbeitsordner: /tmp/claude-0/s/427061884732/scratchpad/gmc  (vor JEDEM Befehl `cd` dorthin, die Shell springt zurück).

## Schritte
1. Lies deine Liste (JSON, [[handle, titel], …]) ganz. Notiere nur Titel, die falsch wirken, holprig, unklar, halb englisch oder wortwörtlich übersetzt sind. Gute, verständliche Titel NICHT anfassen (die meisten sind gut).
2. Schreibe für diese einen neuen Titel und speichere als JSON [{"h":handle,"alt":alter titel,"t":neuer titel}] unter dem genannten Zielpfad.
3. Fotoprüfung ist Pflicht: `../ocrv/bin/python3 neublatt.py <deine datei> <ziel.png> 150 12 0 96` macht eine Tafel mit Foto, Nummer und neuem Titel (letzte zwei Zahlen: von, bis). Öffne das PNG mit dem Read-Werkzeug und vergleiche JEDES Foto mit dem neuen Titel. Danach die nächsten 96, bis alle durch sind. Stimmt etwas nicht: Titel nach dem Foto berichtigen. Ist ein Foto unklar: `../ocrv/bin/python3 galblatt.py <handles.json> <ziel.png> 130 6 i,i,i` zeigt je Artikel sechs Galeriebilder und die Auswahl (handles.json = Liste der Handles; ändere nie die Produktart nur wegen EINES Bildes).
4. Datei mit den berichtigten Titeln neu speichern.

## Regeln für neue Titel
- Einfaches Deutsch, Schweizer Schreibweise: immer «ss», nie das Eszett. Umlaute richtig. Höchstens rund 60 Zeichen. Satzanfang gross, keine GROSSBUCHSTABEN-Wörter.
- Sagen, WAS es ist, dazu ein bis zwei sichtbare Merkmale (Form, Muster, Zweck, für wen). Keine englischen Modewörter, keine Stilfloskeln («im europäischen Stil», «Personality», «High-End», «Trend»).
- Nichts erfinden: kein Material, keine Zahl, keine Eigenschaft, die nicht im alten Titel steht oder auf dem Foto sichtbar ist. Zahlen und Masse aus dem alten Titel behalten.
- Kein «Diamant», «Smaragd», «Rubin» für Modeschmuck (dann «Strass», «Zirkonia», «grüner Stein»), kein «Swiss/Schweizer», keine Heil- oder Wirkungsversprechen, keine fremden Marken neu nennen.
- Bei Echtleder/Seide/Kaschmir/Wolle: nur schreiben, wenn es im alten Titel steht.
- Kostüm-Artikel (Handle endet auf fga…/fgs…/fgw…) und Titel «BRUDER …» in Ruhe lassen, ausser sie sind klar falsch.

## Zweite Liste
Speichere daneben auffällige Artikel als JSON [{"h":handle,"grund":"…"}]: fremde Marke oder Logo auf dem Foto, Waffe, gefährliches Gerät ohne erkennbaren Nachweis, Heilversprechen, lebende Tiere/Pelz, Kinderschlaf-Kissen, etwas Sexuelles.

## Grenzen
Nur lesen und Dateien in diesem Ordner anlegen. Kein Aufruf mit LIVE=1, kein Schreiben in den Shop, keine git-Befehle, keine Nachrichten, keine weiteren Unteragenten.

## Antwort
Höchstens 12 Zeilen: Anzahl gelesen, Anzahl neue Titel, Zahl der nach dem Foto berichtigten, Pfade der zwei Dateien, fünf auffälligste Funde.
