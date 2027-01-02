# Kaltfront: Liste der echten Aufnahmen

Stand 02.01.2027. Das Spiel läuft vorerst mit vorhandenen Geräuschen aus den anderen Arcade-Spielen (`audio/kaltfront/vorlaeufig.mp3`).
Diese Liste nennt, was der Shooter wirklich braucht. Wer die Aufnahmen macht, muss am Code nichts ändern.

## So kommen sie ins Spiel

1. Datei genau so nennen wie in der Tabelle und nach `audio/kaltfront/` legen, zum Beispiel `schuss_grat.mp3`.
2. Mehrere Fassungen mit Zahl: `schritt-1.mp3`, `schritt-2.mp3`, `schritt-3.mp3`. Das Spiel wechselt zufällig ab.
3. Im Hauptordner ausführen: `python3 spiele-dev/kaltfront/bau/ton_buendeln.py .`
4. Jeder Name, für den eine Datei da ist, ersetzt sofort das vorläufige Geräusch. Der Rest bleibt, wie er ist.

## Technisch

- Mono, 44,1 oder 48 kHz, MP3 ab 128 kbit/s (auch OGG, M4A, WAV).
- Trocken aufnehmen, ohne Hall: den Raumklang (Halle, Stollen, draussen) rechnet das Spiel selbst dazu.
- Kein Vorlauf: der Ton beginnt in den ersten 5 Millisekunden.
- Spitze bei etwa -3 dB, nichts übersteuert. Die Lautstärke im Verhältnis regelt das Spiel.
- Nur eigene Aufnahmen oder Quellen, die man frei verwenden darf. Quelle und Lizenz in `audio/kaltfront/QUELLEN.md` eintragen.
- Keine Stimmen, keine Schreie, keine Geräusche aus anderen Spielen.

## Waffen (am wichtigsten)

| Name | Was | Länge | Fassungen |
|---|---|---|---|
| `schuss_grat` | Sturmgewehr Grat 7: harter Knall mit Druck, kurzer Nachschlag vom Verschluss | 0,5 s | 4 |
| `schuss_marder` | Maschinenpistole mit Schalldämpfer: gedämpftes, schnelles Klacken mit Luftstoss | 0,3 s | 4 |
| `schuss_lawine` | Pumpflinte: breiter, tiefer Schlag | 0,8 s | 3 |
| `schuss_firn` | Präzisionsgewehr, grosses Kaliber: scharfer Riss, lange tiefe Fahne | 1,4 s | 3 |
| `schuss_foehn` | Leichtes Maschinengewehr: schwerer, gleichmässiger Schlag mit Metall | 0,5 s | 4 |
| `schuss_kauz` | Pistole: heller, kurzer Knall | 0,4 s | 3 |
| `magRaus` | Magazin lösen und herausziehen | 0,3 s | 2 |
| `magRein` | Magazin einschieben, rastet ein | 0,3 s | 2 |
| `verschluss` | Ladehebel ziehen und vorschnellen lassen | 0,35 s | 2 |
| `patrone` | Eine Schrotpatrone in die Flinte schieben | 0,25 s | 3 |
| `pump` | Vorderschaft zurück und vor | 0,4 s | 2 |
| `kammer` | Kammerstengel hoch, zurück, vor, runter | 0,8 s | 2 |
| `zieh` | Waffe hochnehmen: Stoff und Gurt | 0,35 s | 2 |
| `leer` | Abzug klickt, Magazin leer | 0,1 s | 1 |
| `messer` | Messer schneidet durch die Luft | 0,3 s | 3 |

## Einschläge und Treffer

| Name | Was | Länge | Fassungen |
|---|---|---|---|
| `einMetall` | Kugel trifft Blech oder Stahl, kurzes Singen | 0,35 s | 4 |
| `einStein` | Kugel trifft Beton oder Fels, Splitter rieseln | 0,35 s | 4 |
| `zisch` | Kugel fliegt knapp am Kopf vorbei | 0,25 s | 4 |
| `treffer` | Rückmeldung für den Schützen: trockener kurzer Tick | 0,08 s | 2 |
| `trefferKopf` | Dasselbe, heller und klarer | 0,12 s | 2 |
| `au` | Man wird selbst getroffen: dumpfer Schlag auf die Weste | 0,25 s | 3 |
| `faellt` | Figur mit Ausrüstung sackt zu Boden | 0,7 s | 3 |
| `tot` | Rückmeldung «ausgeschaltet»: kurzer, satter Ton | 0,35 s | 1 |
| `serie` | Mehrfach ausgeschaltet: kurzes Zeichen, etwas grösser | 0,7 s | 1 |

## Bewegung

| Name | Was | Länge | Fassungen |
|---|---|---|---|
| `schritt` | Stiefel auf Beton | 0,2 s | 5 |
| `schrittMetall` | Stiefel auf Gitterrost und Blech | 0,25 s | 5 |
| `schrittSchnee` | Stiefel im festen Schnee, knirscht | 0,3 s | 5 |
| `sprung` | Absprung mit Ausrüstung | 0,25 s | 2 |
| `landung` | Landung mit Ausrüstung | 0,3 s | 2 |
| `rutsch` | Rutschen auf dem Knie über Beton | 0,7 s | 2 |

## Granaten und Ladung

| Name | Was | Länge | Fassungen |
|---|---|---|---|
| `wurf` | Arm schwingt, Stoff | 0,3 s | 2 |
| `abprall` | Granate springt auf Beton, kleines Metallstück | 0,2 s | 3 |
| `explosion` | Splittergranate: Schlag, dann Trümmer | 2,5 s | 3 |
| `blitz` | Blendgranate: sehr kurzer, harter Knall | 0,8 s | 2 |
| `rauch` | Rauchgranate zischt auf | 3 s | 1 |
| `tippen` | Eine Taste am Zünder | 0,1 s | 4 |
| `gelegt` | Ladung ist scharf: zwei kurze elektronische Töne | 0,6 s | 1 |
| `pieps` | Zünder tickt | 0,1 s | 1 |
| `entschaerft` | Ladung entschärft: fallender, ruhiger Ton | 0,6 s | 1 |

## Oberfläche und Runde

| Name | Was | Länge | Fassungen |
|---|---|---|---|
| `klick` | Knopf gedrückt | 0,08 s | 1 |
| `wahl` | Auswahl gewechselt | 0,08 s | 1 |
| `zurueck` | Zurück im Spiel nach dem Ausscheiden | 0,5 s | 1 |
| `los` | Runde beginnt | 0,8 s | 1 |
| `rundeGut` | Runde gewonnen | 1,2 s | 1 |
| `rundeWeh` | Runde verloren | 1,2 s | 1 |
| `sieg` | Spiel gewonnen | 3 s | 1 |
| `niederlage` | Spiel verloren | 3 s | 1 |

## Für später: Umgebung und Musik (noch nicht eingebaut)

- Dauerton Halle: Lüftung, fernes Brummen (30 s, ohne hörbare Naht).
- Dauerton draussen: Wind am Berg, Schnee treibt (30 s, ohne Naht).
- Dauerton Kraftwerk: Turbine, Wasser (30 s, ohne Naht).
- Musik fürs Menü: kalt, ruhig, gespannt (60 bis 90 s, ohne Naht).
