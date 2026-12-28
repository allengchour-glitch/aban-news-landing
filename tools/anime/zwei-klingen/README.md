# «Zwei Klingen», Fortsetzung von «Ein Schlag»

Besitzer 28.12.2026: «gpt will an amie weiter machen kannst du ein text machen». Auslegung von Claude, nicht bestätigt: ChatGPT malt die
Bilder, Claude bewegt, schneidet und vertont sie. Ihm gefällt «Ein Schlag», «Sturmklinge» nicht; zu «Gegenstrom» (ChatGPTs Film) hat er nichts gesagt.

**Stand 28.12., 08:55 UTC:** Bild 2 ist da (Drive, 08:37 UTC, 1664 × 936), Look sehr gut, Figur getroffen. Ausgebessert, bewegt und als Clip (4,5 Sekunden)
an den Besitzer geschickt. Sein Urteil steht aus. Danach bekommt ChatGPT `auftrag-chatgpt-2.txt` für die übrigen neun Bilder.

## Bild 2 nachbauen
Die Bilder liegen nur im Drive des Besitzers, nie im Repo. Datei nach `$ANIME_ORDNER/roh/bild-02.png` legen, dann:
```bash
python3 ausbessern.py; python3 film.py film stumm.mp4; python3 ton.py ton.wav
ffmpeg -i stumm.mp4 -i ton.wav -c:v copy -c:a aac -b:a 192k clip.mp4
```
Die drei neuen Laternen gehen in Bild 50, 64 und 76 an und leiten zur Pfütze (Bild 3) über. Der Ton wurde nur gemessen, nie gehört.

## Wenn Bilder da sind
1. Drive-Ordner «Sturmklinge – Duell zum Check», Unterordner «Zwei Klingen». Fehlt er, schickt der Besitzer die Bilder in den Chat.
2. Zuerst nur Bild 2 (Sayo). Den Rest malt ChatGPT erst, wenn dem Besitzer das Gesicht gefällt.
3. Jedes Bild gross ansehen: Hände, Schwerter, Personen zählen. Die Narbe des Wanderers darf kein Kreuz sein (in «Ein Schlag» ist sie eines
   und erinnert an Kenshin aus «Rurouni Kenshin»).
4. Beleben nach `.claude/skills/anime-machen/gemalt.md`. Grüner Grund (#00FF00) spart das mühsame Freistellen.

## Regie (erster Plan, 24 Bilder je Sekunde, rund 26 Sekunden)
| Bild | Länge | Was sich bewegt |
|---|---|---|
| 1 Totale | 84 | Nebel und Glühwürmchen, langsame Fahrt hinein |
| 2 Sayo | 60 | Haar im Wind, ein Lidschlag, der Blick geht nach hinten |
| 3 Pfütze | 48 | Blatt fällt als eigene Folie, Ringe laufen, die Spiegelung taucht auf |
| 4 Umringt | 66 | Laternen schwanken, sonst steht alles |
| 5 Schnitt | 54 | oberer Stamm rutscht an der Schnittkante ab, der Mond wird frei |
| 6 Wanderer | 54 | Halm wippt, das Lächeln steht |
| 7 Rücken an Rücken | 72 | lange Stille, nur Umhang und Haar |
| 8 Lauf auf dem Bambus | 36 | Figur auf zweien, der Stamm biegt sich |
| 9 Schlag | 40 | Klingenbogen, Schlagbilder, Laternen fallen in zwei Hälften |
| 10 Ende | 110 | Glut verglimmt, beide gehen, Fahrt zurück |

Ton: nur Geräusche (Grillen, Bambus, Laternen, Klingen). Keine Musik, keine Stimme. Nichts veröffentlichen ohne sein Ja.

## Der Text für ChatGPT
Wörtlich, wie ihn der Besitzer bekommen hat: `auftrag-chatgpt.txt`, die Fortsetzung `auftrag-chatgpt-2.txt`.
