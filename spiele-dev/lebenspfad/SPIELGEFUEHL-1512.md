# Lebenspfad: Biografie, Abstand, Karte, Felder, Effekte (15.12.2026)

Aufträge des Besitzers (15.12., wörtlich, in dieser Reihenfolge):
«verbessere das ganze spiel», «keine grafik üverschneidung wie echter physik»,
«bessere map machen mehr details», «die felder viel schöner machen und sehr viel detail»,
«coole effekte und animationen».

Nicht gebaut: der erste Teil des ersten Auftrags («pervese sachen»). Die Figuren sind
kindlich und durchlaufen das Kindesalter; sexuelle Inhalte kommen nicht ins Spiel.

## 1. Was zwei echte Durchläufe zeigten (Handy 390 px und Desktop)

| Befund | Behebung |
|---|---|
| Die Biografie am Ende war eine Kette aus Halbsätzen ohne Subjekt | 654 Kartensätze neu geschrieben (Präteritum, 3. Person, beginnt mit dem Verb); `lpBioSentences` setzt Namen oder «sie/er» ein und gliedert nach Lebensabschnitt (`bioCh`) |
| Werte-Chips brachen am Handy um, das Rundenziel lief über zwei Zeilen | Chips als Raster mit vier Spalten, Ziel einzeilig mit Kürzung |
| Die Auswahl «Wen triffst du?» lag über der Lebensreise | Lebensreise blendet sich aus, solange die Auswahl offen ist |
| Die Kamera hinkte beim Ziehen nach, die Figur lief aus dem Bild | Kamera folgt im Zug schneller (`camK`, `camP` 5.2 statt 2.2 und 2.6) |
| Einführung nannte «8 Kapitel» auch im «Schnellen Leben» | Zahl kommt aus dem gewählten Modus |

Die Karten selbst (Texte, Wirkungen, Risiken) sind unverändert; geändert wurde nur
das Feld `bio`. Geprüft per Skript: kein anderes Feld weicht ab.

## 2. Abstand statt Überschneidung

Neu `lpSeparate(dt,settle)`: jede Figur, jeder Begleiter (Partner, Kinder, Hund) und
jedes Auto ist ein Kreis, dessen Radius aus dem sichtbaren Umriss kommt (`lpBodyR`,
Auto: halbe Diagonale). Je Bild:

- Zug zur Feldmitte, dann harte paarweise Trennung (5 Durchgänge, beim Aufstellen 40).
- Wer zieht, hat Vorrang (Gewicht 0): die anderen weichen seitlich aus dem Laufweg
  und gehen dabei mit Schritten (`pushD`), statt zu rutschen.
- Wer neben der Scheibe steht, steht auf dem Gelände (`fieldSurfaceAt`).

Dazu aus dem Standraum und dem Laufweg geräumt: Start-Schild und Ballone, Fahnen
der Meilensteine (jetzt quer zum Weg), Zielbogen (Öffnung zur Kamera). Münzen über
Meilensteinen heben sich, wenn eine Figur dort steht oder ankommt.

Rein optisch: `G`, Zufall (`srand`) und Zugdauer bleiben unberührt, der Koop-Gleichlauf
rechnet nicht damit.

## 3. Karte: Bodendetails

Neues Modul `js/lebenspfad/ground-detail.js` (`LPGroundDetail`): Blumen- und
Grasinseln, einzelne Halme, Kiesel und je Lebensabschnitt eigene Dinge (Spielzeug,
Bücherstapel, Kisten und Kegel, Zaunstücke, Kürbisse und Laubhaufen, Schneehügel
und Schneemänner). Platzierung aus einem festen Hash je Feld. Einzige Abweichung je
Ladevorgang: die ältere Kapitel-Deko (Häuschen, Schneemänner, `grp()`) wird mit
`Math.random` gesetzt, und die Bodendetails lassen um sie herum Platz (`_lpDekoSpots`). Regeln: Mindestabstand zu Feldmitte und Wegmitte je Art (`RULE`),
dazu eine Sperrliste (Orte, Wasser, bestehende Landschaft, Start und Ziel).
Halme und Blüten wiegen sich im Wind (ein gemeinsames Material, Uniform `lpTime`).
Auf schwachen Geräten 42 % der Dichte.

## 4. Felder

`lpFieldPattern(ty)`: je Feldtyp eine gezeichnete Textur (Strahlen, Glanz, zwei Ringe,
Zeichenkranz), als eigene Scheibe auf dem Feld; `lpStudRing`: Nietenring am Rand.
Beides wird einmal je Typ gebaut und geteilt.

## 5. Effekte

- Landen: das Muster dreht sich kurz, am Rand sprühen Funken in der Feldfarbe (`lpRimBurst`).
- Laufen: kleine Spur in der Spielerfarbe (`lpWalkTrail`), nicht bei Sprüngen.
- Aktives Feld: langsame Drehung des Musters, Nieten funkeln (`updFieldFx`).
- Bestehende Konfetti-Teile können jetzt ausblenden und funkeln (`updConfs`).

Mit «weniger Bewegung» (`OPT.motion` aus) entfallen Funken, Laufspur, Drehung der
Muster, Funkeln und Wind (im Code gelesen, nicht eigens gemessen).

## GEMESSEN (15.12., Chromium mit Software-WebGL im Container)

- `abstand-qa.cjs` (neu): 24 Prüfungen ok, 0 Fehler. Aufstellungen (4 Figuren,
  Familien mit 15 Körpern, 4 Autos), Münze über Köpfen, keine fremde Geometrie im
  Standraum (Radius 1.0) und im Laufweg, Bodendetails halten ihre Regeln und stehen
  nicht in anderer Geometrie, dazu 8 echte Züge mit vier Spielenden: 1 572 Bilder,
  145 davon im Lauf, kleinster Abstand zwischen zwei Körpern 0.02 (keine Berührung).
- Kamera, Figur im Bild während des Zugs (Desktop, Tempo 1.7): vorher 34 von 75
  Stichproben ausserhalb der sicheren Zone, nachher 0.
- Aufwand (1280 × 800, frischer Start, 6 s; die Bildrate schwankt): Dreiecke im Bild
  rund 36 700 → 39 400, Zeichenaufrufe 95–111 → 108–123, Bildrate unverändert im
  Rauschen (22–26 gegen 24.7). Bodendetails kartenweit: 6 403 Instanzen, 89 grössere
  Dinge, 40 Abschnitte.
- Regression: siehe unten «Regression».

## Regression (Stand vor der letzten Zeile Code, siehe Hinweis)

| Prüfung | Ergebnis |
|---|---|
| `solo-qa` (echter Server mit CSP-Kopfzeile, `spiele-dev/neon-flug/server.cjs`) | bestanden, 20 Züge, 8 Karten |
| `lockstep-qa` | bestanden, 26 Kontrollpunkte |
| `layout-qa` | bestanden, 5 Ansichten, 7 Fälle |
| `studio-qa` | 18 Prüfgruppen ok |
| `lobby-qa` | 42 Prüfungen ok |
| `pause-qa` | bestanden |
| `familie-qa` | bestanden |
| `figur-neu-qa` | 71 von 71 |

Hinweis: Nach diesem Lauf kamen noch zwei kleine Änderungen dazu (die Drehung des
Feldmusters beachtet «weniger Bewegung»; Bodendetails weichen der zufällig gesetzten
Kapitel-Deko aus). Danach neu gefahren: `solo-qa`, `lockstep-qa`, `layout-qa`,
`pause-qa`, `abstand-qa`: alle bestanden (`abstand-qa` 24 Prüfungen, 662 Bilder,
198 im Lauf, kleinster Abstand 0.022).

`solo-qa` schlug in einem früheren Lauf einmal mit «Zu wenige echte Karten» fehl
(5 Karten, verlangt mehr als 5), zwei Wiederholungen bestanden: Zufall einer
bestehenden Schwelle, nicht untersucht.

## Nicht gemessen

- Echtes Handy: Bildrate und Aussehen (Software-WebGL ist keine Handy-Bildrate).
- Online mit zwei echten Geräten. Der Abstand wird auf jedem Gerät für sich gerechnet;
  kleine Unterschiede in der Stellung sind möglich und ohne Wirkung auf den Spielstand.
- Kamera am Handy nach der Änderung (nur Desktop ausgewertet).
- Ob die neuen Biografie-Sätze in jeder Kombination gut klingen: alle 654 gelesen,
  aber nur eine zusammengesetzte Biografie am Bild geprüft.
- `charakter-qa`: nicht gefahren (auf `main` 8 vorbestehende Fehler «Alter 0–3»).

## Fallen

- `abstand-qa` schlug in einem von drei Läufen an (Bodending in einem Schneemann oder
  Häuschen): die Kapitel-Deko liegt je Ladevorgang woanders. Eine Prüfung gegen
  zufällig gesetzte Dinge mehrmals laden; nach der Korrektur 8 von 8 Ladevorgängen ohne Treffer.

- three.js r128: `InstancedMesh.frustumCulled` ist `false`. Ohne `true` zeichnete das
  Gras kartenweit mit (+31 600 Dreiecke, +40 Aufrufe).
- `LPInstanceChunks` überspringt Materialien mit eigenem `onBeforeCompile`: das
  Windmaterial braucht eigene Abschnitte.
- Wer `lebenspfad.html` oder `css/lebenspfad.css` ändert, führt `?v=` (erste 12
  Zeichen der sha256) und `FREEZE-FIGUR.sha256` nach.
- Ein Kreis mit halber Länge reicht für ein Auto nicht: beim Drehen berühren sich die
  Ecken. Halbe Diagonale nehmen.
