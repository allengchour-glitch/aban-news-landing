# STL-Ablage: jedes 3D-Modell auch als STL

Stand 22.12.2026, Auftrag des Besitzers: «speichere alle stl nur».

- **914 Modelle, 914 STL.** Jedes `models/**/*.glb` hat hier seinen Zwilling mit gleichem Namen,
  auch die Modelle der archivierten Spiele Neon Wildnis und Neon-Park.
- Eine STL trägt nur die Form: keine Farben, Texturen oder Bewegungen. Figuren stehen in der
  Grundhaltung ihrer Datei. Farben und Animationen gibt es nur im GLB.
- **Masse:** Meter, Höhe in Z. Druckprogramme lesen STL als Millimeter: ein 2 m grosses Möbel kommt
  dort 2 mm gross an. Für 1:100 im Programm mit 10 malnehmen, für 1:20 mit 50.
- Nicht für den Druck geprüft (Wandstärken, geschlossene Flächen, Stützen).
- Lizenz und Herkunft je Modell: `models/ASSET-CREDITS.md`, `models/TH5-ASSETS.md`.

Nachziehen, wenn neue Modelle dazukommen (überschreibt nie eine vorhandene Datei):

```
python3 tools/assets/glb_zu_stl.py
python3 tools/assets/glb_zu_stl.py --pruefen   # vorhandene STL gegen ihr GLB messen
```

Bekannt: `th_mann`, `th_frau`, `th_auto_flitzer`, `th_auto_kombi` und `th_auto_van` stammen aus einer
früheren, feineren Fassung ihres Modells und weichen darum vom heutigen GLB ab.
