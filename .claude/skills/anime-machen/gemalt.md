# Gemalte Schlüsselbilder beleben (beste Grafik)

Ein Bildmodell malt 10 bis 15 Schlüsselbilder, alles andere macht Code. Muster: `tools/anime/ein-schlag-gemalt/` (14 Bilder → 33 Sekunden). Werkzeug: `tools/anime/gemaelde.py`.

## 1. Malen lassen
- Zuerst EIN Porträt der Hauptfigur (Stil, Gesicht, Licht). Danach ein Bogen 3 × 3 in 4K mit dem Porträt als Vorlage: neun Bilder fast in Full HD, gleiche Gesichter, ein Preis.
- Im Auftrag jede Requisite festnageln: «genau EIN Schwert, Scheide leer, sobald es gezogen ist, ihre Scheide dunkelrot, seine schwarz», «keine weiteren Personen», «keine Schrift». Was offen bleibt, wechselt von Bild zu Bild.
- Bildfolge vorher als Regie planen: wer steht links, wer rechts, wer schaut wohin. Ein falsch herum gemaltes Bild lässt sich spiegeln.
- **Cloudinary (Konto des Besitzers):** 50 Gratis-Credits: 2K-Bild 8, 4K-Bogen 17 bis 18 (`nano-banana-3-edit`), 2K-Bogen 7 (`nano-banana-2.1-edit`). Am 28.12.2026 aufgebraucht, Erneuerung unbekannt. Mehr nur mit seinem Ja.
- **Immer `async: true`** und mit `get-generation-task` abholen. Ohne das lief ein fertiger 4K-Bogen in die Zeitgrenze: bezahlt und verloren. Temporäre Links laufen nach einem Tag ab: sofort laden und als WebP in `gemalt/` legen.

## 2. Ausbessern (`ausbessern.py`, einmalig)
Jedes Bild gross ansehen. Übliche Malfehler: fremde Gestalten im Hintergrund, zweiter Schwertgriff, wechselnde Farben, Striche im Gesicht. Orte mit `raster(...)` ablesen.

| Aufgabe | Funktion |
|---|---|
| Stelle mit Umgebung überdecken | `flicken(im, vieleck, versatz, gleich=True)` |
| Himmel oder Sonne hinter einem Teil | `verlauf(im, maske, quelle)`; `fuellen` nur bei kleinen Stellen, sonst bleibt ein Geisterbild |
| Lider, Haar, Kanten zeichnen | `flaeche`, `strich` mit Druck |
| Figur vom Hintergrund lösen | `fluten(im, startpunkte)` + `figur`: Tuschelinie hält die Flut auf; Startpunkte nie auf die Figur setzen |
| Teil ausschneiden (Hut, Schwert) | `ausschnitt(im, vieleck)`, über den Bildrand hinaus ergänzen, bevor es sich bewegt |

## 3. Beleben (`film.py`)
- `zeige(name, windphase, (wedel(...), wiese(...)), x=, y=, z=, tiefe=, zug=)`: Kamera, Tiefe und Wind in EINER Umrechnung, darum bleibt es scharf. `wedel(wurzel, spitze, breite, hub)` je Strähne oder Stoffzipfel, Hub 5 bis 30 Punkte. Ruhig alle 3 Bilder, im Kampf alle 2.
- Zoom höchstens 1,1 bei gemalten 1800 Punkten Breite, Nahaufnahme aus dem 2,7K-Porträt bis 2,5.
- Rennen: Figur auf zweien, Streifenbahn auf einsen (`renner`). Wucht: `wucht` (Zoom-Mittel) nur in den ersten drei Bildern.
- Schlagbilder direkt aus dem Gemälde: `stempel(g, schwelle, dunkel, hell)`.
- 800 Bilder brauchen auf vier Kernen rund zwei Minuten; als Hintergrundauftrag in zwei Hälften starten.

## 4. Prüfen
Kontaktbogen jeder Einstellung. Besonders: Bildränder (schwarze Ecken bei Verschiebung), Teile, die beim Bildwechsel verschwinden statt zu fallen (Kinnriemen, Halm im Mund), Klingen, die am Rand abgeschnitten sind.
