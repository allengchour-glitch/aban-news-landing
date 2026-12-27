---
name: motion-design
description: Immer wenn in einem LuxeStyle-Video etwas eingeblendet, animiert oder gestaltet wird - Texttafel, Hook, Preis, Produktbild, Schlusskarte, Titelbild, Logo, Übergang, Kinetic Type, Motion Graphics - und immer wenn eine Einblendung billig, steif oder unruhig wirkt. Legt die EINE Bewegungssprache der Marke fest (Kurven, Zeiten, Schriften, Farben, sichere Zone), nennt die fertigen Bausteine und die gemessenen ffmpeg-Fallen. Ergänzt videoschnitt (Schnitt und Takt) und werbevideo (Hook, Tore).
---

# Motion-Design für LuxeStyle

**Betreiber 27.12.2026:** «motion designer skill, add fontshare», «kannst du auch produktbild ergänzen».
Grundsatz: Erst die Sprache festlegen, dann bewegen. Eine Kurve, ein Grundtempo, ein Übergang, überall gleich. Was keine Aussage trägt, steht still.

## Die Bewegungssprache (fest, nicht je Video neu wählen)

| Eigenschaft | Festlegung | Wo im Code |
|---|---|---|
| Charakter | ruhig und präzise («Premium»), kein Hüpfen, kein Drehen, kein Glitzern | |
| Eintritt | Ease-out kubisch, 0,24–0,34 s | `produktkarte.aus()` |
| Überschwinger | nur das Produktbild, höchstens 3 %, nie Text | `produktkarte.feder()` |
| Austritt | harter Schnitt auf den Kick; kein Ausblenden | `schnitt.py` |
| Übergang | Fläche wischt von unten ein (wächst aus der Leiste heraus) | `Karte` |
| Staffelung | 0,07 s je Element: Bild → Name → Preis → Versand → Adresse | `Karte.bild_bei()` |
| Bewegungsweg | Text höchstens 44 px, Bild 0,86 → 1,00 | |
| Leben im Stand | langsamer Zoom 1,00 → 1,05, nur im Bild | |
| Ruhe danach | alles steht nach 0,6 s; mindestens 1 s Lesezeit | `DAUER_MIN` |

Höchstens ein Drittel der Elemente bewegt sich gleichzeitig. Bild 0 trägt Marke und Hook fertig (es ist das Titelbild, wenn keine Karte da ist), also **keine** Eintritts-Animation auf den Hook.

## Schrift und Farbe

- **Clash Display** (Hook 600, Preis 700) und **General Sans** (Name 600, Kleintext 500), Marke bleibt Serif. Holen mit `schriften.pfad('anzeige', 700)`; ohne Netz springt Inter Display ein.
- **Fontshare-Lizenz (gelesen 27.12.2026, ITF FFL 2.0):** gewerblich, Werbung, Social Media und Video erlaubt. Die Dateien weiterzugeben oder in ein öffentliches Repo zu legen ist **verboten**, ebenso umwandeln oder zuschneiden. Darum nur `/tmp/fontshare`, nie `automation/` oder `social/`. `schriften.py --selbsttest` prüft das.
- Kleinste Schrift 28 px bei 1080 px Breite. Name: nie «…», nie ein halbes Wort; die Schrift wird kleiner oder ein Zusatz fällt weg.
- Farben nur aus `overlay.py`: Sand `#EFE6D8` (Flächen), Tinte `#141414`, Bordeaux `#8E1B2D` (Preis auf Sand), Gold `#F5D67A` (Preis und Hook auf Dunkel).
- **Sichere Zone:** Text zwischen y 250 und 1440; ab y 950 endet er bei x 930 (Knopfleiste der App). Das Profilraster schneidet auf 3:4 (y 240–1680).

## Fertige Bausteine (zuerst benutzen, nicht neu bauen)

| Baustein | Aufruf |
|---|---|
| Leiste + Schlusskarte mit echtem Produktbild auf ein fertiges Reel | `python3 automation/reel/produktkarte.py --reel in.mp4 --bild <url> --titel "…" --preis "CHF 16.90" --out neu.mp4` |
| Wartende Reels nachrüsten | `python3 automation/reel/produktkarte_lauf.py` (Trockenlauf), dann `SCHARF=1` |
| Neue Reels | macht der Motor selbst (`reel/schnitt_motor.mjs` → `karteLegen`), Verlauf `social/_produktkarte.tsv` |
| Titelbild im Profilraster | `metricool_tiktok_post.mjs` setzt `videoCoverMilliseconds` auf die Karte (IG, FB, TikTok-Business; nicht YouTube) |
| Kontaktbogen zum Ansehen | `python3 automation/reel/schnitt.py --kontaktbogen neu.mp4 --bogen-out bogen.jpg` |

Es ist **immer** ein Bild des Shopify-Produkts. Kein erzeugtes, kein fremdes. Welches Shopbild, entscheidet das Bildmodell (`produktkarte.bildurteil`: kein fremder Markenname, kein Text, ganzes Produkt, beste Note); Urteile liegen in `social/_produktbild_urteil.jsonl`. Ohne Urteil keine Karte.

## Zwei Prüfungen, die dazugehören (27.12.2026)

- **Derselbe Film für mehrere Produkte:** `automation/reel/gleicher_film.py` vergleicht das Bild, nicht den Dateinamen (Abdrücke in `social/_film/`, 8 KB je Reel). Anlass: 13 Beiträge im Plan vom 24.12. bis 04.01. zeigten zusammen nur drei Filme.
- **Film zeigt andere Ware als das Shopbild:** `automation/reel/fremdmarke.py <reel> --karte` (Exit 6). Anlass: ein Tiger-Film für ein Set mit Baufahrzeugen.

## Ablauf

1. Aussage in einem Satz festlegen, dann Elemente nach Rang ordnen (ein Held, wenige Helfer, Rest still).
2. Baustein wählen. Nur wenn keiner passt, neu zeichnen, mit den Werten der Tabelle.
3. **Ansehen** (Kontaktbogen und ein Standbild in voller Grösse), nicht nur messen.
4. Tore: `gleicher_film.py`, `meisterwerk_tor.py` mit `PREIS_SOLL`, `fremdmarke.py --karte`, `gemini_jury.py`.
5. Wirkung messen: nach 14 Tagen Aufrufe und Wiedergabezeit der Reels mit Karte gegen die ohne (`social/_produktkarte.tsv` gegen `social/_lernen.json`). Bis dahin keine Behauptung, es wirke besser.

## Fallen, gemessen am 27.12.2026

- **`setpts=PTS+N` auf einer eingespielten Bildspur:** ffmpeg 6.1 meldet ihr Ende ohne den Versatz, die Karte verschwand 5 von 41 Bildern zu früh. Zusammensetzen mit `trim` + `concat`, nicht mit versetztem `overlay`.
- **`overlay=…:format=auto`** rechnet den ganzen Film über RGB und schneidet helle Stellen ab (bis 30 Graustufen). Standardformat lassen.
- **Prüfung nur in der Mitte der Einblendung** übersieht ein zu frühes Ende: Mitte UND letztes Bild messen.
- **Zweizeilige Namen** schoben den Knopf über den Versand-Satz: Textblock zuerst messen, das Bild füllt den Rest; Überlappung ist ein eigener Test.
- **Fontshare-API** hängt an jede Antwort «Satoshi» an, und Clash Display Bold nennt sich in der Datei «false»: nach Familienname im CSS greifen, Zeichen prüfen.
- Die Ausgabetore von `schnitt.py` messen Schnitte und Loop am Film. Einblendungen darum **nach** diesem Tor auflegen. Die Karte steht bis zum **letzten** Bild: zwei freie Loop-Bilder liessen das alte Preisfeld aufblitzen.
- **Texterkennung findet schräge Schrift nicht:** «balenciaga» auf einem Anhänger im Hintergrund las tesseract nicht, das Bildmodell schon. Kontaktbogen ALLER Ergebnisse ansehen, nicht nur eines Beispiels.
- **tesseract ohne `OMP_THREAD_LIMIT=1`** brauchte unter Last über 40 s je Bild statt 0,4 s.

## Herkunft

Kurven, Staffelung, «ein Drittel»-Regel und «erst die Sprache, dann die Bewegung» stammen aus zwei MIT-lizenzierten Skills (iart-ai/motion-skills: animation-principles, motion-art-direction; opensensenova/sensenova-skills: motion-graphics-and-promos), hier neu geschrieben und auf unsere Strecke gekürzt. Das sind QUELLEN, keine eigenen Messungen. Faustregel daraus für Lesezeit: Buchstaben ÷ 15 + 1,5 s; unsere Karte unterschreitet sie bewusst, weil Name und Preis schon in der Leiste standen.
