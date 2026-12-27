# Ton von «Prisma Rallye: Kampagne»

Alle Dateien baut `spiele-dev/prisma-rallye/ton-bauen.py` mit der Klangwerkstatt von Neon Jump (`spiele-dev/neon-jump/klangwerk.py`, `geraeusche.py`) und den Klängen aus `klaenge.py`. Es ist keine fremde Musik enthalten.

| Dateien | Inhalt | Herkunft |
|---|---|---|
| `kueste`, `stadt`, `hoehle`, `zucker`, `sturm`, `sterne`, `boss`, `grau` (je `-a` Melodie, Harmonie, Bass und `-b` Schlagzeug, Antrieb) | acht Rennstücke, 128 bis 172 Schläge je Minute | eigene Komposition, Noten in `ton-bauen.py`; Instrumente aus FluidR3 GM und eigenen Synthesizern |
| `karte`, `sieg`, `vorspann`, `dunkel`, `ende` | Karte, Ergebnis und Filme | eigene Komposition |
| `effekte` | 315 Geräusche und Stimmen in einer Datei, Plan in `js/prisma-rallye/klangplan.js` | Aufnahmen aus dem Paket `@fastmotion/sfx` 0.7.0 (CC0 1.0), FluidR3 GM, eigene Klänge |

Motoren, Reifen, Turbos und alle Stimmen sind berechnet. Es hat niemand gesprochen.

## Lizenzen
- `@fastmotion/sfx` 0.7.0: CC0 1.0 (gemeinfrei), laut `LICENSE-SOUNDS` im Paket von npm (der Programmcode des Pakets steht unter MIT, er wird nicht benutzt).
- FluidR3 GM (`/usr/share/sounds/sf2/FluidR3_GM.sf2`, Frank Wen und andere): MIT-Lizenz.

## Neu bauen
```
python3 spiele-dev/prisma-rallye/ton-bauen.py <sfx/package/sounds> <FluidR3_GM.sf2> geraeusche
python3 spiele-dev/prisma-rallye/ton-bauen.py <sfx/package/sounds> <FluidR3_GM.sf2> musik kueste stadt …
```
