# Gitarrenlehrer aus Unreal Engine 5 (für das Gitarrenstudio)

Ziel: ein echt wirkender Lehrer «Daniel» als kurze Videoclips. Die Seite spielt sie statt der 3D-Figur ab, Daniels Stimme (ElevenLabs) läuft wie bisher dazu.

## Was du brauchst

- UE5 (hast du), Grafikkarte ab etwa RTX 3060, rund 100 GB frei.
- Gratis: **MetaHuman** (im Epic Games Launcher unter «Fab» bzw. metahuman.unrealengine.com) für den Menschen.
- Ein Gitarrenmodell: in **Fab** nach «acoustic guitar» suchen (gratis oder günstig, Lizenz «Standard» reicht für Videos).
- Bewegung: entweder
  - **Live Link Face** (gratis, iPhone): filmt dein Gesicht, für Mimik und Lippen, oder
  - fertige Animationen: in Fab nach «guitar playing animation» suchen, oder **Mixamo** (gratis, mixamo.com, «Playing Guitar»).

## Schritte

1. **Projekt anlegen:** UE5 → Games → Blank, Vorlage «Film/Video & Live Events» geht auch. Name `Gitarrenlehrer`.
2. **MetaHuman erstellen:** im MetaHuman Creator einen Lehrer bauen (Bart, kurze Haare wie heute passt), dann über Quixel Bridge/Fab ins Projekt laden.
3. **Gitarre an die Hand:** Gitarrenmodell ins Level ziehen, im Skelett des MetaHuman einen **Socket** an `spine_05` oder `hand_l` anlegen und die Gitarre daran hängen. Sitzend: Stuhl darunter, Pose «sitzend».
4. **Animation:** Mixamo-Animation «Playing Guitar» herunterladen (FBX, «Without Skin»), in UE5 importieren und mit dem **IK Retargeter** auf das MetaHuman-Skelett übertragen.
5. **Raum:** ein Holzstudio wie auf dem heutigen Bild (Fab: «music studio interior»), weiches Licht von vorne links.
6. **Kamera:** Cine Camera, Seitenverhältnis 16:9, Lehrer mittig, Gitarre ganz im Bild.
7. **Sequencer:** pro Clip eine Level Sequence. Länge 10–20 s.
8. **Rendern:** Window → Cinematics → **Movie Render Queue**. Ausgabe **1280 × 720, 30 fps, H.264 (MP4)**, ohne Ton.

## Welche Clips die Seite braucht

Dateinamen genau so, alle MP4, ohne Ton, höchstens 3 MB je Clip:

| Datei | Inhalt |
|---|---|
| `ue5-ruhe.mp4` | Lehrer sitzt, atmet, schaut freundlich (Schleife, 6–10 s) |
| `ue5-spricht.mp4` | Lehrer erklärt, Hände ruhig auf der Gitarre (Schleife, 10 s) |
| `ue5-spielt.mp4` | Lehrer schlägt im Takt (Schleife, 8 s, Tempo egal) |
| `ue5-lob.mp4` | Lehrer nickt, lächelt, Daumen hoch (3 s) |

Mehr braucht es für den Anfang nicht; einzelne Lektionen bekommen später eigene Clips.

## Automatisch: Rendern und Einbauen

1. In Unreal einmal: Edit → Plugins → «Python Editor Script Plugin» und «Movie Render Queue» einschalten, Editor neu starten.
2. Level, Lehrer, Gitarre, Kamera und die vier Animationen anlegen (Schritte oben). Im Outliner den Lehrer `Lehrer` und die Kamera `Kamera` nennen. Animationen unter `/Game/Gitarrenlehrer/Anim/` als `Ruhe`, `Spricht`, `Spielt`, `Lob` speichern (oder oben im Skript die Pfade anpassen).
3. Tools → Execute Python Script… → `tools/ue5/gitarrenlehrer.py` aus dem Repo. Es baut die vier Sequenzen und rendert sie nach `C:\Gitarrenlehrer\render`.
4. `tools/ue5/mp4_machen.bat` doppelklicken (braucht einmal `winget install Gyan.FFmpeg`). Es entstehen vier MP4 in `C:\Gitarrenlehrer\fertig`.
5. Auf GitHub im Ordner `gitarrenstudio-ue5-eingang` «Add file» → «Upload files», die vier MP4 hineinziehen, «Create a new branch» → «Propose changes».
6. Der Workflow «Gitarrenstudio UE5-Clips einbauen» prüft Namen und Länge, rechnet auf 1280 × 720 ohne Ton, höchstens 3 MB, legt sie nach `gitarrenstudio-assets/ue5/` und schreibt `ue5.json`. Pull Request mergen: die Seite zeigt den Lehrer ab dann als Video (Ruhe, spricht, spielt, Lob).

Das Unreal-Skript ist nicht auf einem echten Projekt getestet (in der Cloud gibt es kein Unreal). Gibt es eine Fehlermeldung, den Text aus dem Output Log an Claude geben.

## Ein Klick (automatisch)

1. Aus `tools/ue5/` drei Dateien in denselben Ordner laden: `alles_automatisch.bat`, `beat01_rendern.py`, `mp4_machen.bat`.
2. `alles_automatisch.bat` doppelklicken. Unreal öffnet sich, rendert Beat01 und schliesst sich wieder; danach entsteht `ue5-spielt.mp4`, und die Upload-Seite auf GitHub geht auf.
3. Datei hineinziehen, «Commit changes». Der Workflow baut sie ein und startet den Deploy, auch direkt auf `main`.

Unreal- und Projektpfad stehen oben in der `.bat` (Vorgabe: UE 5.9, GPStudio in Downloads).

## Schnellweg: fertige Sequenz rendern (z. B. «Beat01»)

Für ein Projekt ohne Figur «Lehrer»: `tools/ue5/beat01_rendern.py` nimmt eine vorhandene Level Sequence mit ihren Kameras und rendert sie als einen Clip.

1. Level «Studio» öffnen. Plugins wie oben einschalten.
2. Werkzeuge → Python-Skript ausführen… → `beat01_rendern.py`. Oben im Skript stehen `SEQUENZ = 'Beat01'` und `ZIEL = 'spielt'` (anpassen, wenn nötig).
3. Nach dem Render-Fenster `mp4_machen.bat` doppelklicken, dann `ue5-spielt.mp4` hochladen wie oben (Schritt 5).

## Grenzen

- Echtzeit-UE5 im Browser («Pixel Streaming») braucht je Besucher einen Server mit Grafikkarte: laufende Kosten, lohnt sich hier nicht.
- Lippen passen in den Videos nicht genau zu Daniels Sätzen; darum spricht der Lehrer im Clip «allgemein». Genau passende Lippen hiessen ein Clip je Satz (über 140 Clips).
