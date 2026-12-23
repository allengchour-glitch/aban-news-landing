# Ton von «Neon Jump: Kampagne»

Alle Dateien baut `spiele-dev/neon-jump/ton-bauen.py` (Klangwerkstatt `klangwerk.py`, Geräusche `geraeusche.py`). Es ist keine fremde Musik enthalten.

| Dateien | Inhalt | Herkunft |
|---|---|---|
| `welt1` bis `welt6`, `boss`, `truhe` (je `-a` Melodie, Harmonie, Bass und `-b` Schlagzeug, Antrieb) | acht eigene Stücke, 112 Schläge je Minute, Schleife 68,57 s | Noten in `js/neon-jump/lieder.js` und `ton-bauen.py`, eigene Komposition; Instrumente aus FluidR3 GM und eigenen Synthesizern |
| `konzert1` bis `konzert6` | sechs Musiklevel, 128 Schläge je Minute, 66,35 s | dieselben Themen, Akzente genau auf den Schritten von `konzert.js` |
| `karte`, `vorspann`, `dunkel`, `hoffnung`, `tunnel`, `sieg`, `ende` | Karte und Filme | eigene Komposition |
| `effekte` | 249 Geräusche und Stimmen in einer Datei, Plan in `js/neon-jump/klangplan.js` | Aufnahmen aus dem Paket `@fastmotion/sfx` 0.7.0 (CC0 1.0), FluidR3 GM, eigene Klänge |
| `umwelt1` bis `umwelt6` | Meer, Stadt, Höhle, Wind, Glut mit Uhr, Morgenvögel; Schleife 14 s | berechnet, einzelne Aufnahmen aus `@fastmotion/sfx` |

Die Stimmen der Figuren, der Glimmer und der Nacht sind berechnet (Formanten), es hat niemand gesprochen.

## Lizenzen
- `@fastmotion/sfx` 0.7.0: CC0 1.0 (gemeinfrei), laut `LICENSE-SOUNDS` im Paket von npm (der Programmcode des Pakets steht unter MIT, er wird nicht benutzt).
- FluidR3 GM (`/usr/share/sounds/sf2/FluidR3_GM.sf2`, Frank Wen und andere): MIT-Lizenz.

## Neu bauen
```
python3 spiele-dev/neon-jump/ton-bauen.py <sfx/package/sounds> <FluidR3_GM.sf2> geraeusche
python3 spiele-dev/neon-jump/ton-bauen.py <sfx/package/sounds> <FluidR3_GM.sf2> musik welt1 welt2 …
```
Braucht node, numpy, ffmpeg und fluidsynth. Danach `node spiele-dev/neon-jump/klang-test.cjs` (Browser, Testserver auf Port 8120).
