# Kaltfront: Ego-Shooter im Browser

Seite `kaltfront.html`, Code `js/kaltfront/`, Daten `assets/kaltfront/`, Werkzeuge hier.
Fünf gegen fünf in der Bergfestung «Anlage 7». Team-Gefecht (75 Punkte) und Ladung (vier Runden, Angriff und Verteidigung).
Allein gegen Computergegner oder online mit bis zu vier Leuten, jeder am eigenen Gerät. Eigene Welt, eigene Namen, keine echten Marken, Waffennamen oder Flaggen, kein Blut.

## Warum es so aussieht

Der Browser rechnet kaum Licht. Alles Ruhende ist vorher in Blender/Cycles ausgerechnet:

- **Lichtkarte** für Wände, Boden, Container, Fels (`licht.webp`), **Licht je Ecke** für Kisten und Geräte.
- **Lichtraum**: an jedem Meter Licht aus sechs Richtungen (RGB9_E5). Davon leben Figuren, Waffen, Rauch und die Richtung auf rauen Flächen.
- **Spiegelbilder** je Raum, nach Rauheit vorgefiltert, mit Kasten-Korrektur.
- Oberflächen und Modelle sind Fotos und Scans (Poly Haven), der Himmel und die Berge sind gerechnet (`himmel.py`).
- Schnee bleibt im Shader liegen, wo eine Fläche flach genug ist. Fels hat zwei Bilder: den grossen Scan und ein feines für die Nähe.

Im Browser kommen dazu: bis vier bewegte Lichter (Mündungsfeuer, Explosion), Nebel mit Tiefe, Glühen, Filmkurve, Auge, das sich an hell und dunkel gewöhnt.
**Rauch und Explosionen sind Wolken im Raum** (Shader `NEBEL`, 14 Schritte je Wolke, höchstens fünf): Zellrauschen in 3D, Licht aus dem Lichtraum, eigener Schatten, Schüsse reissen kurz einen Tunnel hinein. Auf Stufe 0 (schwache Geräte) bleiben es flache Plättchen.
Die Figur gibt es in drei Fassungen (rund 41 000, 13 500 und 3 200 Dreiecke); die feine lädt nach dem Start nach und gilt nur in der Nähe (`GRENZEN` in `figuren.js`).

## Aufbau

| Datei | Aufgabe |
|---|---|
| `start.js` | Seite starten, Bildlauf, Menü mit Spiel und Netz verbinden |
| `spiel.js` | Ein Spiel: Eingabe, Kamera, Ereignisse in Bild und Ton umsetzen |
| `runde.js` | Regeln ohne Grafik (läuft auch in Node): Schiessen, Schaden, Granaten, Ladung, Punkte |
| `gang.js`, `koerper.js` | Laufen, Rutschen, Springen, Hochziehen; feste Körper der Karte |
| `koepfe.js`, `wege.js` | Computergegner und Wegsuche |
| `waffen.js` | Alle Zahlen zu Waffen und Granaten |
| `bild.js`, `glsl.js`, `laden.js` | Zeichner, Shader, Laden (KTX2, gepackte Netze) |
| `sicht.js`, `figuren.js`, `wirkung.js`, `ladung.js` | Waffe in der Hand, andere Figuren, Funken, Rauch, Einschläge, das Gerät für «Ladung» |
| `anzeige.js`, `steuer.js`, `menue.js`, `stil.css` | Anzeige im Spiel, Maus/Tasten/Finger, Menü |
| `netz.js` | Online: Raum, Runde teilen, Stände und Ereignisse |
| `klang.js`, `tonplan.js` | Ton mit Raumklang; welche Datei zu welchem Namen gehört |

`drei.js` ist ein eigener, kleiner Schnitt aus three.js (`drei-bauen.mjs`).

## Karte bauen

Braucht Blender als Python-Modul (`bpy` 5.3) und die Quellen von Poly Haven (`bau/hol.py`).

```
export KF_QUELLEN=<Ordner mit tex/ modell/ hdri/>  KF_AUS=<Ausgabe>
python bau/himmel.py $KF_AUS/himmel 4096 48        # Bergpanorama, gut zehn Minuten
python bau/karte_kaverne.py foto 14 15             # Vorschaubilder einzelner Ansichten
python bau/karte_kaverne.py backen schnell         # Licht grob, zum Ansehen
python bau/karte_kaverne.py backen                 # Licht fertig
python bau/karte_kaverne.py fest                   # nur feste Körper und Spielangaben tauschen
python bau/dicht.py $KF_AUS/kaverne.bin assets/kaltfront/kaverne/kaverne.bin assets/kaltfront/kaverne/spiegel.webp
cp $KF_AUS/{licht.webp,himmel.webp} assets/kaltfront/kaverne/
python bau/bilder_packen.py $KF_AUS/stoffe.json assets/kaltfront/bild
node wege-bauen.mjs assets/kaltfront/kaverne/kaverne.bin assets/kaltfront/kaverne/wege.bin
node stand.mjs                                     # Prüfzahlen für die Adressen (sonst bleibt beim Spieler die alte Datei)
```

Die Sonne steht in `himmel.py` und in `karte_kaverne_dinge.py`, beide Male gleich. Ändert man sie, `KF_DREH` so wählen, dass `himmel.py` am Schluss zweimal dieselbe Zahl nennt.

Waffen: `bau/waffen_bau.py <name>` (mit `griffe` nur die Handhaltung), Figur: `bau/figur.py`, Hände: `bau/haende.py`, danach `bau/modell_packen.py`.

## Prüfen

```
node runde-probe.mjs gefecht 4 1 11      # Computergegner spielen gegeneinander: Tempo, Waffen, Orte, Abstand
node runde-probe.mjs ladung 6 1 11       # dazu: wer gewinnt, Angriff oder Verteidigung
node ladung-analyse.mjs 5 1 11           # wer fällt wo zuerst
node gang-test.mjs                       # Laufen, Springen, Dichtheit der Karte
node netz-test.cjs                       # Online mit echten Verbindungen (zwei bis vier Browser)
```

## Online

- Das Gerät, das den Raum öffnet, rechnet Computergegner, Leben, Punkte und Regeln. Jedes Gerät rechnet die eigene Figur.
- Wer schiesst, entscheidet über den Treffer; der Gastgeber zieht das Leben ab. Das fühlt sich auch bei langsamer Leitung richtig an.
- Stände laufen 22-mal je Sekunde auf dem schnellen Kanal, Ereignisse (Schuss, Treffer, Granate, Runde) auf dem sicheren.
- Geht jemand, übernimmt der Computer die Figur. Kommt jemand später, übernimmt er einen Computergegner. Ist der Gastgeber weg, spielt jeder mit Computergegnern weiter.
- Verbindung und Code: `js/mp.js`. Einladungen: `js/arcade-presence.js` (`?gastgeber=CODE`, `?raum=CODE`).

## Ton

Vorläufig mit vorhandenen Geräuschen der Arcade. Was noch fehlt, steht in `TON-LISTE.md`; eigene Aufnahmen gehen beim nächsten `ton_buendeln.py` von selbst vor.

## Quellen und Lizenzen

| Was | Woher | Lizenz |
|---|---|---|
| Oberflächen, Modelle, Himmel | Poly Haven | CC0 |
| Körper und Kopf der Figur | MakeHuman / MPFB2 | CC0 |
| Bewegungen | Mesh2Motion | CC0 |
| three.js | mrdoob und Mitwirkende | MIT |
| Basis Universal (Bilder entpacken) | Binomial | Apache 2.0 |
| ktx2-encoder (Bilder packen) | gz65555 | MIT |
| Schriften Barlow Condensed und Titelschrift | siehe `js/kaltfront/schrift/` | OFL 1.1 |
| Vorläufige Geräusche | siehe `audio/*/QUELLEN.md` | CC0 und MIT |

Waffen, Ausrüstung, Karte, Zeichen und Schilder sind selbst gebaut.
