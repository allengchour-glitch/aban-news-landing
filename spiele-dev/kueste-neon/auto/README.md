# Sportwagen für KuesteNeon (Unreal), Stand 27.12.2026: Fassung 2 (flacher, mit Details)

Eigener Entwurf nach der Gemini-Vorlage 01 (Proportionen und Farbe), mit eigenem Gesicht: zwei schmale Lichtstreifen, durchgehendes Rücklicht, keine Marke, kein Logo.

- `form.py` Karosserie als glatte Fläche aus Stützpunkten, Werkzeuge zum Ausschneiden
- `auto.py` Scheiben, Fugen, Lampen, Gitter, Radausschnitte; schreibt `koerper.npz`
- `teile.py` Räder, Bremsen, Anbauteile, Spiegel, Innenraum; rendert mit `seite`, `vorn`, `hinten`, `front`, `licht`
- `szene.py` Stoffe und Studio
- `export.py` sechs FBX für Unreal nach `aus/`, liest jede Datei zur Kontrolle wieder ein

Start (Python 3.13 mit `bpy`, `numpy`, `scipy`): `python -I auto.py`, danach `python -I teile.py vorn`.

Masse für Unreal (vom MSI gemessen): Radmitten X +1,35 / −1,292 m, Radius 0,39 / 0,40 m, Ursprung am Boden in der Mitte.

Gemessen: Länge 4,45 m, Höhe 1,16 m, rund 256 000 Dreiecke (Karosserie 188 000, für Nanite). Offen: Türen und Seite noch weich, Innenraum einfach, Reifenflanke glatt. In Unreal noch nicht geöffnet.

**Falle 28.12.:** Unreal zeigt nur Vorderseiten und kehrt beim FBX-Import die Y-Achse um. `../objekte/richtung.py` richtet alle Flächen, `wie_ue.py` rendert die fertigen Dateien mit durchsichtigen Rückseiten. Vor jeder Übergabe beide laufen lassen. In Unreal fährt Fassung 2 (MSI, 28.12.), Fassung 3 ist dort noch nicht geprüft.
