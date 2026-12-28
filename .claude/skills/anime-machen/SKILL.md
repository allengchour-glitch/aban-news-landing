---
name: anime-machen
description: Nutzen, wenn der Besitzer einen Anime, eine Anime-Szene, einen Schwertkampf oder einen gezeichneten Look will, wenn KI-Bilder oder ein KI-Film nicht wie Anime aussehen (weich, glänzend, alles bewegt sich ständig, Doppelbilder, 60 Bilder je Sekunde), oder wenn ein Anime-Film beurteilt werden soll. Stichworte: Cel-Look, Folie, Belichtungsbogen, Impact Frame, Sturmklinge, Gegenstrom, tools/anime.
---

# Anime machen

**Kern:** Echter Anime ist eine Folge weniger starker Zeichnungen, die verschieden lang stehen. Figuren haben Tuschelinie und flache Farben, der Hintergrund ist gemalt und hat keine Linie. Wucht kommt aus Stillstand vor und nach dem Schlag.

## Vorgaben des Besitzers
- Nur Geräusche: keine Musik (auch kein Trommelschlag), keine Stimme.
- Nichts veröffentlichen und keine bezahlte KI-Erzeugung ohne sein Ja. Film als Datei schicken.
- Eigene Figuren. Weisse Stachelhaare mit Gesichtsmaske sehen aus wie Kakashi aus Naruto: vor jeder Veröffentlichung umzeichnen.
- Seine Bilder und Filme nie ins Repo, es ist öffentlich.

## Welcher Weg

| Lage | Weg |
|---|---|
| Es gibt schon einen Film oder Bilder | `tools/anime/neuschnitt/`: saubere Schlüsselbilder heraussuchen, in Folien umwandeln, neu schneiden |
| Neue Szene | `tools/anime/ein-schlag/` als Muster nehmen, Figuren mit `stift.js` selbst zeichnen |
| Nur beurteilen | Alle Einzelbilder ausgeben, Kontaktbogen ansehen, Liste «Fallen» durchgehen |

```bash
export ANIME_ORDNER=<Ordner im Scratchpad>      # nie ins Repo rendern
cd tools/anime/ein-schlag
python3 film.py folien                          # 159 Zeichnungen, rund 5 Sekunden
python3 film.py probe $ANIME_ORDNER/bogen.jpg 60,206,300,470 2     # danach mit Read ansehen
python3 film.py film $ANIME_ORDNER/stumm-a.mp4 0 330               # zwei Teile im Hintergrund, je rund eine Minute
python3 ton.py $ANIME_ORDNER/ton.wav
```

Eigene Szene: Ordner kopieren, Zeichenfunktionen in `.js` schreiben, `liste()` (welche Folien), `E` (Einstellungen mit Längen) und `bild(n)` (was in Bild n liegt) anpassen. `folie.py` lässt sich auch allein auf einen Ordner mit Bildern anwenden.

`stift.js`: `form(punkte, farbe, {innen, rand})` füllt und schneidet Schatten am Rand ab, `linie(punkte, breite, {an, ab})` zieht mit Druck, `straehne(mittellinie, breite, farbe, {schatten, glanz})` macht Haar. Ein dritter Wert 1 im Punkt heisst Ecke.

## Timing bei 24 Bildern je Sekunde

| Was | Bilder |
|---|---|
| Wind, Haar, Stoff | alle 3 (acht Zeichnungen im Kreis) |
| Schnelle Bewegung | alle 2 oder 3, ohne Zwischenbild |
| Kamera, Bildwackeln, Geschwindigkeitslinien | jedes Bild neu |
| Regen, Funken, Korn | alle 2, als eigene Ebene |
| Pose vor dem Schlag | 10 bis 45 stehen lassen |
| Einschlagbilder (schwarz, weiss, rot) | je 2, zusammen höchstens 6 Zeichnungen, einmal je Szene |
| Pose nach dem Schlag | 12 bis 45 stehen lassen |

Nie Zwischenbilder berechnen lassen und nie überblenden, ausser Anfang und Ende. Höchstens drei Hell-Dunkel-Wechsel je Sekunde, kein rotes Flackern (Regel der japanischen Sender). Der Ton des Schlags liegt auf dem ersten Einschlagbild, davor ist es wirklich still.

## Zeichnung
- Eine Grundfarbe, eine Schattenfarbe mit harter Kante, selten eine zweite. Schatten wird nicht grau: Haut wandert Richtung Rosa-Violett, Grün Richtung Blau.
- Linie dunkelviolett oder dunkelblau statt schwarz, aussen dicker, Enden spitz. Je kleiner die Figur, desto dünner und weniger.
- Gesicht: dickes Oberlid, dünnes Unterlid, Iris oben dunkel und unten hell, zwei Glanzpunkte, Nase ein Haken, Mund ein Strich. Schatten der Ponyfransen auf der Stirn.
- Ein Licht für die ganze Szene. Bei Gegenlicht ein schmaler warmer Rand auf der Sonnenseite.
- Totale: Umriss muss als Schattenbild lesbar sein.

## Ablauf
1. Belichtungsbogen zuerst: Einstellung, Bilder, was steht, was sich bewegt.
2. Schwerste Zeichnung zuerst (Gesicht), ansehen, korrigieren, erst dann der Rest.
3. Kontaktbogen jeder Einstellung, dazu 16 Bilder am Stück um den Schlag.
4. Gesichter vergrössert prüfen und von Hand nachmalen (`neuschnitt/augen.py`).
5. Rendern, Lautheit messen, zeigen. Ton nie als «gehört» melden, nur als gemessen.

## Fallen
| Fehler | Abhilfe |
|---|---|
| Regen ist ins Bild gemalt und friert im Standbild ein | `regenweg()`, Regen als eigene Ebene |
| Tuschestriche in Himmel und Wasser | Linie nur auf der Figurenmaske; Vorgabe erkennt nur blauen Hintergrund, sonst eigene Maske oder `kaesten` |
| Kleine Gesichter laufen zu, Pupillen weg | feine Feder (`nah=False`), Augen nachmalen |
| Haar weht, obwohl der Wind weg ist | Regler `WIND` 0, in drei Zeichnungen fallen lassen |
| Zwei Figuren verdecken sich im Einschlagbild | getrennt setzen, als Umriss prüfen |
| Schwarzer Rand neben dem Hintergrund | Ausschnitt begrenzen wie in `nah_hg` |
| Teil verschwindet, bevor es aus dem Bild ist | Flugweit bis unter den Rand rechnen |

Belege und was offen ist: `quellen.md`.
