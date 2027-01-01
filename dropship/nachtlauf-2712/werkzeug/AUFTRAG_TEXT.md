# Auftrag: Beschreibungen berichtigen, die vom falschen Ding reden (nur Vorschläge, NICHTS in den Shop schreiben)

Shop: LuxeStyle, Schweiz. Bei diesen Artikeln war der Name falsch übersetzt; der Titel ist berichtigt, die Beschreibung spricht noch vom alten, falschen Ding.
Arbeitsordner: /tmp/claude-0/s/427061884732/scratchpad/gmc (vor JEDEM Befehl `cd` dorthin).

## Eingabe
Deine Datei: JSON-Liste [{h, titel, alt, einleitung, punkte:[…], opt}] . «titel» ist der richtige, am Foto geprüfte Name. «einleitung» und «punkte» sind der heutige Text.

## Aufgabe je Artikel
Schreibe die Einleitung neu (2 bis 4 kurze Sätze, 180 bis 420 Zeichen) und berichtige die Punkte (gleiche Anzahl oder weniger, jeder höchstens 70 Zeichen).
- Das Ding heisst wie im Titel. Das falsche alte Wort kommt nicht mehr vor.
- Nur Tatsachen, die im heutigen Text oder in «opt» stehen oder die sich aus dem Titel ergeben. Nichts erfinden: keine Masse, kein Material, keine Eigenschaft dazu. Aussagen, die nur zum falschen Ding passen (z. B. «schützt deine Ausrüstung vor Feuchtigkeit» bei einem Trinkrucksack), weglassen.
- Masse, Mengen, Materialien, Leistung und Auswahl aus dem alten Text behalten, wenn sie zum Ding passen.
- Einfaches Deutsch mit «du», Schweizer Schreibweise (immer «ss», nie das Eszett), aktive Sätze. Keine Floskeln («Must-have», «stilvoller Begleiter», «Hauch von Luxus», «vereint Stil und Funktion», «ideal für alle, die»), keine Gedankenstriche, keine Heil- oder Wirkungsversprechen, kein «Diamant» für Strass, keine Marken neu, keine Preise, keine Lieferzeiten.
- Sagt der heutige Text zu wenig, um ehrlich etwas zu schreiben: zwei kurze Sätze reichen.

## Ausgabe
JSON [{"h":…,"einleitung":"…","punkte":["…"]}] unter dem genannten Zielpfad, für ALLE Artikel der Liste. Arbeite in Blöcken von etwa 40 Artikeln: lesen, schreiben, an eine Teildatei anhängen, am Schluss zusammenführen. Danach ein Prüflauf mit python3: kein Eszett, Einleitung 80 bis 450 Zeichen, keine leeren Punkte, Anzahl gleich Eingabe, das alte Hauptwort kommt nicht mehr vor (ausser es steht auch im neuen Titel).

## Grenzen
Nur lesen und Dateien in diesem Ordner anlegen. Kein LIVE=1, kein Schreiben in den Shop, kein git, keine weiteren Unteragenten.

## Antwort
Höchstens 8 Zeilen: Anzahl, Pfad, wie viele nur zwei Sätze bekamen, Artikel, bei denen Titel und Text sich widersprechen (Handle).
