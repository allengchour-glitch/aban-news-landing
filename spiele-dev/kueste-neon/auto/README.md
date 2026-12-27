# Sportwagen für KuesteNeon (Unreal), Stand 27.12.2026: Grundform

Eigener Entwurf nach der Gemini-Vorlage 01 (Proportionen und Farbe), mit eigenem Gesicht: zwei schmale Lichtstreifen, durchgehendes Rücklicht, keine Marke, kein Logo.

- `form.py` Karosserie als glatte Fläche aus Stützpunkten, Werkzeuge zum Ausschneiden
- `auto.py` Scheiben, Fugen, Lampen, Gitter, Radausschnitte; schreibt `koerper.npz`
- `teile.py` Räder, Bremsen, Anbauteile, Spiegel, Innenraum; rendert mit `seite`, `vorn`, `hinten`, `front`, `licht`
- `szene.py` Stoffe und Studio

Start (Python 3.13 mit `bpy`, `numpy`, `scipy`): `python -I auto.py`, danach `python -I teile.py vorn`.

Masse für Unreal (vom MSI gemessen): Radmitten X +1,35 / −1,292 m, Radius 0,39 / 0,40 m, Ursprung am Boden in der Mitte.

Offen: Ränder der Scheinwerfer von nah noch zackig, rund 295 000 Dreiecke (Ziel höchstens 150 000), Seitenfenster und Front näher an die Vorlage, Reifenprofil, Bremsen, Übergabe als FBX. In Unreal noch nicht geöffnet.
