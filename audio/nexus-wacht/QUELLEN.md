# Ton von «Nexus-Wacht: Kampagne»

Alle Dateien baut `spiele-dev/nexus-wacht/ton-bauen.py` mit der Klangwerkstatt von Neon Jump (`spiele-dev/neon-jump/klangwerk.py`, `geraeusche.py`) und den Klängen aus `wachtklaenge.py` und `spiele-dev/prisma-rallye/klaenge.py`. Es ist keine fremde Musik enthalten.

| Dateien | Inhalt | Herkunft |
|---|---|---|
| `windtal`, `glutsand`, `morchel`, `klirr`, `schmiede`, `feste`, `chef`, `nexus` (je `-a` Melodie, Harmonie, Bass und `-b` Schlagzeug, Antrieb) | sechs Gebiete und zwei Stücke für Endgegner | eigene Komposition, Noten in `ton-bauen.py`; Instrumente aus FluidR3 GM und eigenen Synthesizern |
| `lager`, `triumph`, `vorspann`, `schatten`, `morgen` | Menü, Sieg und Filme | eigene Komposition |
| `effekte` | 343 Geräusche und Stimmen in einer Datei, Plan in `js/nexus-wacht/klangplan.js` | Aufnahmen aus dem Paket `@fastmotion/sfx` 0.7.0 (CC0 1.0), FluidR3 GM, eigene Klänge |

Waffen, Türme und alle Stimmen sind aus Aufnahmen und Berechnung gemischt. Es hat niemand gesprochen.

## Lizenzen
- `@fastmotion/sfx` 0.7.0: CC0 1.0 (gemeinfrei), laut `LICENSE-SOUNDS` im Paket von npm (der Programmcode des Pakets steht unter MIT, er wird nicht benutzt).
- FluidR3 GM (`/usr/share/sounds/sf2/FluidR3_GM.sf2`, Frank Wen und andere): MIT-Lizenz.

## Neu bauen
```
python3 spiele-dev/nexus-wacht/ton-bauen.py <sfx/package/sounds> <FluidR3_GM.sf2> geraeusche
python3 spiele-dev/nexus-wacht/ton-bauen.py <sfx/package/sounds> <FluidR3_GM.sf2> musik windtal chef …
```
