---
name: anime-machen
description: Nutzen, wenn der Besitzer einen Anime, eine Anime-Szene, einen Schwertkampf oder einen gezeichneten Look will, wenn KI-Bilder oder ein KI-Film nicht wie Anime aussehen (weich, glänzend, alles bewegt sich ständig, Doppelbilder, 60 Bilder je Sekunde), oder wenn ein Anime-Film beurteilt werden soll. Stichworte: Cel-Look, Folie, Belichtungsbogen, Impact Frame, Schlüsselbild, gemalt, Ein Schlag, Sturmklinge, Gegenstrom, tools/anime.
---

# Anime machen

**Kern:** Echter Anime ist eine Folge weniger starker Zeichnungen, die verschieden lang stehen. Figuren haben Tuschelinie und flache Farben, der Hintergrund ist gemalt und hat keine Linie. Wucht kommt aus Stillstand vor und nach dem Schlag.

## Vorgaben des Besitzers
- Urteil am 28.12.2026: «Sturmklinge ist doof», «Ein Schlag» gefällt («schon ein Film»), aber «mehr bessere Grafik».
- Nur Geräusche: keine Musik (auch kein Trommelschlag), keine Stimme.
- Nichts veröffentlichen und keine bezahlte KI-Erzeugung ohne sein Ja. Film als Datei schicken.
- Eigene Figuren. Weisse Stachelhaare mit Gesichtsmaske sehen aus wie Kakashi aus Naruto: vor jeder Veröffentlichung umzeichnen.
- Seine Bilder und Filme nie ins Repo, es ist öffentlich.

## Welcher Weg

| Lage | Weg |
|---|---|
| Es gibt schon einen Film oder Bilder | `tools/anime/neuschnitt/`: saubere Schlüsselbilder heraussuchen, in Folien umwandeln, neu schneiden |
| Neue Szene, beste Grafik (das will der Besitzer) | Gemalte Schlüsselbilder beleben: erst `gemalt.md` lesen, Muster `tools/anime/ein-schlag-gemalt/` |
| Neue Szene ganz ohne Bildmodell | `tools/anime/fuchs/` kopieren (kleinstes Beispiel, 48 Bilder), Figuren mit `stift.js` selbst zeichnen. Grosses Beispiel: `ein-schlag/` |
| Nur beurteilen | Alle Einzelbilder ausgeben, Kontaktbogen ansehen, Liste «Fallen» durchgehen |

```bash
export ANIME_ORDNER=<Ordner im Scratchpad>      # nie ins Repo rendern
cd tools/anime/fuchs
python3 film.py folien                          # Zeichnungen und Himmel, wenige Sekunden
python3 film.py probe $ANIME_ORDNER/bogen.jpg 0,23,26,47 2      # danach mit Read ansehen
python3 film.py film $ANIME_ORDNER/stumm.mp4    # rund 6 Bilder je Sekunde; über 300 Bilder in Teilen: ... stumm-a.mp4 0 330
```

**Neue Szene in drei Teilen** (`film.py`, Vorlage `fuchs/`):
- `E`: Einstellungen mit Länge in Bildern.
- `liste()`: welche Folien gerendert werden. `f` = Zeichenfunktion, `p` = ihr Parameter, `setze: [x, y, höhe]` = Fusspunkt und Grösse. Figuren werden in einem Raster mit Höhe 1000 gezeichnet, Ursprung zwischen den Füssen, nach oben negativ. Grosse Folien (Totale) haben 2304 × 1296, Nahaufnahmen 1920 × 1080. `fenster` setzt Regler wie `W` (Windphase 0 bis 1), `WIND`, `STILL`.
- `bild(n)`: was in Bild n liegt. Bausteine in `tools/anime/szene.py`: `totale` (Himmel, drei Lagen Gras aus `ein-schlag/weit.js`, Figuren), `nah_hg`, `blick` (Kamera), `staub`, `linien`, `strahlen`, `nachher` (Licht und Korn). Die Sonne steht im Himmel bei 1152 / 800.

**Zeichnen** mit `stift.js`, die Leinwand heisst `C`: `form(punkte, farbe, {innen, rand})` füllt und schneidet Schatten am Rand ab, `fl(punkte, farbe)` ist eine Fläche ohne Rand, `linie(punkte, breite, {an, ab})` zieht mit Druck, `straehne(mittellinie, breite, farbe, {schatten, glanz})` macht Haar. Ein dritter Wert 1 im Punkt heisst Ecke. Lichtrand: Form in der Randfarbe füllen, dieselbe Form in Dunkel um 10 bis 18 Punkte versetzt darüber (`fsil` in `fuchs.js`). Kopf mit Ohren oder Haar als einen Umriss zeichnen, sonst entsteht eine Naht.

`folie.py` lässt sich auch allein auf einen Ordner mit Bildern anwenden.

## Timing bei 24 Bildern je Sekunde

| Was | Bilder |
|---|---|
| Wind, Haar, Stoff | alle 3 (acht Zeichnungen im Kreis) |
| Ruhige Geste (Kopf drehen) | halten, dann je 3: ausholen, Mitte, überschwingen; wieder halten |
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
| Teil verschwindet, bevor es aus dem Bild ist | Flugbahn bis unter den Rand rechnen |
| Staubpunkte sitzen im Gesicht | Kopf nach `staub` noch einmal auflegen |

Belege und was offen ist: `quellen.md`.

**Zweitmeinung:** `.github/workflows/anime-kritik.yml` (Handstart) rendert Standbilder und fragt Gemini. Am 28.12.2026 scheiterte es am leeren Guthaben des ersten und am ungültigen zweiten Schlüssel.
