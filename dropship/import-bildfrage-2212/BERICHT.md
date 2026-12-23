# Bildfrage im CJ-Import, vor dem Text (22.12.2026)

## Was jetzt gilt
`automation/lib/bild_frage.mjs` in `cj_category_fill.mjs`, `cj_sku_import.mjs`, `cj_trending_import.mjs`. Je Produkt EINE Gratis-Anfrage, bevor ein Text entsteht:
1. Bild, CJ-Name, Optionen und Packliste → Warenart, sichtbare Merkmale, Teile, fremde Marke, getarnte Kamera, Personen, Sicherheit, Titelvorschlag.
   Es gehen bis zu 4 Bilder mit (nicht 2): «BACARDI» stand erst auf dem dritten Foto. Das kostet keine zusätzliche Anfrage.
2. Das Ergebnis steht als «AM FOTO GEPRÜFT» im Textprompt. Der fertige Titel wird im Code dagegen geprüft: Widerspruch → ein neuer Text; Ware weiter falsch → nicht anlegen.
3. Nicht angelegt und quittiert wird bei hoher Sicherheit: Marke von der Sperrliste (`automation/data/bildmarken_regel.json`), getarnte Kamera/Mikrofon, oder wenn Name UND Packliste dasselbe sagen und das Foto etwas anderes zeigt.

| Tag | Bedeutung |
|---|---|
| `bild-geprueft` | Titel passt zum Foto → `neuimport_bildabgleich.py` überspringt die Ware |
| `bild-pruefen` | Modell unsicher, Merkmal passt nicht, unbekannte Marke → Tageslauf prüft sie zuerst |
| `bild-ungeprueft` | ohne Bildurteil angelegt → Tageslauf prüft sie zuerst |

Jeder Übersprung und jede ungeprüfte Anlage steht in `dropship/_bild_frage.tsv`.

## Abstellen
- Sofort für alle: leere Datei `dropship/_bild_frage_aus.txt` anlegen (löschen = wieder an). Für einen Lauf: `BILD_FRAGE=0`.
- Mehr oder weniger ohne Bildurteil: `BILD_FRAGE_OHNE_MAX` (Vorgabe 20 je Tag, 0 = keines). Modelle und Deckel: `BILD_FRAGE_MODELLE`.
- Code: Commit zurücknehmen; `BILD_FRAGE=0` ist im Test gleichwertig zum Import ohne Bildfrage.

## Gemessen
Grundlage: echte Importe mit bekannter Wahrheit (alter falscher Titel, von Hand berichtigter Titel). Beurteilt habe ich selbst am Bild.

| Probe | Ergebnis |
|---|---|
| 32 Produkte mit CJ-Datensatz, Text heute ohne Bild neu erzeugt | rund 24 von 32 falsch oder unverständlich |
| dieselben 32 mit Bildfrage | 32 von 32 richtige Warenart, 1 ungenau («Kugelschreiber» statt Gelstift) |
| nur die Titelprüfung, 60 alte falsche Titel | 39 gemeldet (Tageslauf bisher: rund die Hälfte) |
| nur die Titelprüfung, 60 richtige Titel | 2 gemeldet (Farbe bei zwei Farben; «Decke oder Kissen») |
| Marken: Too Faced, BT21, Bacardi | 3 von 3 gesperrt |
| getarnte Kamera (Stift, Brille, USB-Stick) | 3 von 3 gesperrt; Rekorder in Uhrform nicht erkannt |
| 22 harmlose Webcams, Dashcams, Uhren, Stifte, Diktiergeräte | 1 falsch gesperrt (Überwachungskamera in Glühbirnenform) |

- Die 32 sind ausgesuchte schlechte Fälle; im Alltag war vorher rund jeder vierte Titel falsch. Regeln und Prompt wurden an denselben Fällen eingestellt: **die Zahlen sind eher zu gut.** Die ehrliche Messung ist eine Stichprobe von 50 Neuimporten nach dem ersten vollen Tag.
- Durch die Regel «Name und Packliste gegen Foto» fällt von den 32 eines weg (Kelch, CJ sagt «cup»).
- Beispiele: `vergleich.tsv`; die Modellantworten zu 63 Fällen: `faelle.json` (Grundlage des Selbsttests).

## Kontingent
Google nennt die Grenze nicht (weder Kopfzeilen noch Doku), gezählt wird je Modell, Zurücksetzen um Mitternacht Pazifikzeit (08:00 UTC).

| Modell | Antwortzeit | heute gemessen | Rolle |
|---|---|---|---|
| gemini-3.1-flash-lite | 2,3 s | 340 Anfragen ohne Grenze | Haupt; nutzt sonst niemand |
| gemma-4-31b-it | 28 s | Minutengrenze nach rund 20 | Reserve |
| gemini-flash-lite-latest | 1,3 s | über 600 ohne Grenze | letzte Reserve, höchstens 100, gehört den Textwächtern |

**Rechnung:** 650 Neuimporte brauchen rund 780 Fragen (jede sechste Ware fällt danach als Dublette weg). Hält das Hauptmodell so viel aus, bleibt die Importzahl wie bisher.
Belegt sind bisher nur 340 Anfragen am Tag = rund 280 Importe; mit Gemma (Deckel 600, langsam) und dem geteilten Modell (100) wären es bis zu rund 860, dazu 20 ungeprüfte.
Die wahre Grenze zeigt der erste volle Import-Tag; sie steht dann in der Zeile BILD-FRAGE («zu: … tageslimit»).

**Kein Bildurteil möglich:** höchstens 20 je Tag mit `bild-ungeprueft`, der Rest wird vertagt (nicht quittiert, die CJ-Seite bleibt stehen). Ist alles leer, halten die Importer VOR der nächsten CJ-Abfrage an und versuchen es später wieder.

## Echte Probe
36 von 40 CJ-Aufrufen. 3 Neuimporte (CJ-Daten vorher geholt, weil die Punkte-Reserve den Import heute anhält):
- 16823523443079 «Wollhalter in Bienenstockform aus Plastik mit Nadelhalterung»: richtig, aktiv.
- 16823537336711 «Dekofigur Maus als Matrose in Tasse mit Segel» (CJ: «Resin Craft Desktop Decorative Ornament»): richtig, aktiv.
- 16823524032903 «Rundes Sitzkissen …»: **falsch**, es ist eine runde Kartentasche. Auf Entwurf gesetzt; daraus entstand die Regel «Name und Packliste gegen Foto», die denselben Datensatz jetzt sperrt.

## Nebenbei an der Quelle behoben
`cj_copy_prompt.mjs` schnitt «und» auch mitten im Wort am Titelende ab: «Bund» → «B», «Hund» → «H». Behoben. Noch aktiv mit abgeschnittenem Titel (nicht geändert): 16776584987015, 16777635299719, 16777643721095, 16785074160007, 16815745204615, 16815756018055.

## Prüfungen
Selbsttest 286/286, Mutation 73/73, Verhaltenstest der drei Importer 9/9 (normal, Kontingent leer, ausgeschaltet), alle 28 Node-Tests rund um die Importer grün, `neuimport_bildabgleich.py` 180/180 und 61/61.
Täglich in `tools/taegliche_pruefungen.py`: BILD-FRAGE (Zahlen, warnt bei Ausfall), -TEST, -MUTATION, -IMPORTER-TEST.

## Offen
- Fünf laufende `cj_category_fill`-Prozesse haben noch den alten Code im Speicher und warten auf CJ-Punkte: bis zu 60 Produkte kommen noch ohne Bildfrage. Danach oder nach einem Neustart gilt der neue Code.
- `cj_gaps_import.mjs`, `cj_perpetual.mjs`, `schulstart_import.mjs` und die Importer auf `main` haben die Bildfrage nicht.
- «Eine Variante, aber mehrere Ausführungen auf den Bildern» wird weiter nicht erkannt.

## Gegenprüfung (22.12.2026, anderer Prüfer, 154 andere Produkte aus gespeicherten CJ-Datensätzen, zufällig gezogen)
**Empfehlung: scharf lassen.** Alle Zahlen am Bild selbst beurteilt.

| Probe | Ergebnis |
|---|---|
| 110 Produkte, vor den Korrekturen | 1 falsche Ware (Kopfband verkauft als «VR-Brille»), 3 Antworten verworfen, 3 zu Unrecht gesperrt, 1 Kamerabrille nicht erkannt |
| dieselben 110, danach | 0 falsche Ware, 2 ungenau, 0 Antworten verworfen, 1 zu Unrecht gesperrt (Übersetzer-Kopfhörer) |
| 44 frische Produkte (nicht zum Einstellen benutzt) | 0 falsche Ware, 1 ungenau (Halstuch statt Schal), 0 zu Unrecht gesperrt, 1 Kamerabrille nicht erkannt (danach fest geregelt) |
| Text-KI, dieselben 50 Produkte ohne/mit Bildfrage | 50/50 Aufrufe, Eingabe 7 % länger |

Gefundene und behobene Fehler:
- **Ein einziges kaputtes Bild hielt den ganzen Import an:** Google antwortet mit HTTP 400, das Modul sperrte darauf alle drei Modelle zwei Stunden. Jetzt neuer Versuch mit einzelnen Bildern, kein Modell wird gesperrt.
- «Wimpernlifting-Set mit Silikonpads» wurde verworfen, obwohl das Foto genau das zeigt (jeder Titel «…-Set mit …»).
- «ferngesteuertes Auto» (klein geschrieben) und «3D-Drucker-Filament» galten als unbrauchbare Antwort.
- Zubehör wurde als Gerät benannt; Kamerabrillen kamen durch; «Lichttherapie» stand im Titelvorschlag (jetzt «LED-Licht»).
- Unbrauchbare Antworten kosten höchstens 2 statt 6 Anfragen; Bilder zusammen unter 14 MB; Wartezeit beim Hauptmodell 30 s statt 60 s.

Durchgespielt: Kontingent leer, Zeitüberschreitung, kaputtes JSON, Bild 404, Inhaltsfilter, kaputtes Bild; fünf Prozesse mit 300 Produkten: Deckel und 20 ungeprüfte Plätze exakt eingehalten.
Alle Verbots-Tore laufen in den drei Importern weiter nach dem endgültigen Titel.
Hauptmodell heute zusammen rund 770 Anfragen (340 Bauer + 430 Gegenprüfung) ohne Grenze; 650 Importe brauchen rund 780.

## Nachprüfung
**Erster Importtag (23.12., 10:20 UTC):** neuer Code läuft, Import steht nicht: 695 Neuimporte seit 00:00 UTC, 1'084 Bildurteile in 2 Tagen, 0 ungeprüft, 0 vertagt, 15 gesperrt, 12 Titel verworfen; Hauptmodell 279 von 1'400.
- **50 zufällige Neuimporte angesehen:** Warenart 50/50 richtig, 3 Hauptbilder unbrauchbar (Grössentabelle, Stoff, Naht), 2 Nachahmungen (Iron Giant, Vans-Streifen).
- **88 mit `bild-pruefen` angesehen (je 4 Fotos), Tag bei allen aufgelöst:** insgesamt 16 auf Entwurf (Bob Marley, TUMI, Zwilling, Le Petit Prince, Anua, Top King, Marlboro-Optik, 2G-Telefon, …), 2 Hauptbilder getauscht, «antibakteriell» aus einem Text. Skript `sichtung_2312.py` (`--zurueck`).
- **An der Quelle:** 14 Marken in `bildmarken_regel.json`; die Bildfrage sagt neu, ob Foto 1 die ganze Ware zeigt, sonst kommt das beste der ersten vier nach vorn (`hauptbildVor`). Probe an denselben 50: 3 Tausche, 0 falsch, 1 schlechtes Hauptbild (Ledernaht) nicht erkannt. Selbsttest 290/290, Mutation 80/80, Importer 9/9.
