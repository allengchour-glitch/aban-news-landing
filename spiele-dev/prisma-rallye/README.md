# Prisma Rallye: Kampagne

Seite `prisma-rallye.html`, Code in `js/prisma-rallye/`. Der Klassiker `neon-racer.html` bleibt. Figuren, Werkzeug und Zeichen kommen aus `js/neon-jump/` (`werk`, `dinge`, `glanz`, `figur`, `zeichen`, `stil.css`): wer dort etwas ändert, prüft beide Spiele und erhöht `?v=` in beiden Seiten.

| Datei | Aufgabe |
|---|---|
| `kern.js` | Fahrregeln, Dinge, Gegner, Endgegner ohne Grafik (Spiel und Tests benutzen dieselben) |
| `strecken.js`, `laeufe.js` | 13 Strecken (`kueste` nur in Freier Fahrt und online, muss die letzte bleiben: der Tag rechnet mit den ersten zwölf); 36 Läufe mit je drei Missionen, Strecke des Tages |
| `profil.js` | Profile, Prismen, Garage, Pokale, Bestzeiten, Sicherungscode |
| `buehne.js`, `welt.js`, `kart.js`, `werk.js`, `effekte.js` | 3D-Bühne, alles im Code gebaut |
| `echt.js` | Bildstil «Echt» (Vorgabe): legt sich über `werk.js` und ersetzt dort Licht, Fahrbahn, Gelände, Himmel, Wasser und Nachbearbeitung |
| `filme.js` | Vorspann, Gebiete, Endgegner, Splitter, Schluss, Siegerehrung |
| `klang.js`, `ton.js`, `klangplan.js` | Abspieler, Zuordnung, Plan (erzeugt von `ton-bauen.py`) |
| `spiel.js`, `menue.js`, `anzeige.js`, `eingabe.js`, `start.js` | Ablauf, Blätter, Anzeige, Steuerung |
| `netz.js` | Online-Raum für zwei bis vier |

Prüfen: `sh alle.sh` (läuft in `deploy-check`). Nach Änderungen an Strecken zuerst `zeiten-bauen.cjs`.

Im Browser: `PORT=8120 node spiele-dev/neon-flug/server.cjs`, dann `node spiele-dev/prisma-rallye/netz-test.cjs rennen` (auch `chef`, `gast`, `host`; höchstens zwei zugleich).

Adresszusätze: `?raum=CODE`, `?stufe=0..2` (Grafik), `?mp=local` (Online zwischen zwei Tabs). Speicherstand: `localStorage` `prisma_rallye_v1`.

## Aus Coast Rush übernommen (24.12.2026)

Coast Rush ist weg, `/coast-rush.html` leitet hierher (`spiele-dev/COAST-RUSH-ARCHIV.md`).

- **Gabelung** (`gabel` in `strecken.js`): Insel in der Mitte, grüne Spur mit Schild, violette mit Turbo.
- **Flugring:** entsteht von selbst hinter jeder Rampe und zählt nur in der Luft.
- **Zweites Ding** (`k.res`): rückt nach, sobald das erste benutzt ist.
- **Kombo:** drei verschiedene Kunststücke in acht Sekunden geben einen starken Turbo (`R.kombo`).
- **Sternjäger:** fliegt an allen vorbei zum Ersten.
- **Flitzer:** siebtes Kart, ab 4 Prismen. Prüfer für alles: `regeln-test.cjs`.

## Online

Jedes Gerät rechnet das eigene Kart, der Gastgeber dazu die Computerfahrer. Ob ein Kart getroffen ist, entscheidet das getroffene Gerät. Geht jemand, übernimmt der Computer das Kart; geht der Gastgeber, fährt jeder allein weiter. Der Raum läuft über `js/mp.js`, nicht über `js/koop-wechsel.js`.

## Bildstil «Echt» (27.12.2026)

`echt.js` tauscht Textstellen in den vorhandenen Schattierern aus. Fehlt eine Stelle, meldet die Konsole «Stelle fehlt»: Wer `werk.js`, `welt.js` oder den Baukasten von Neon Jump ändert, prüft beide Bildstile.

| Stufe | Was läuft |
|---|---|
| 0 Einfach | Licht mit Glanz aus dem Himmel, Foto-Oberflächen, Filmfarben |
| 1 Gut (Handy) | dazu Schatten im Umkreis von 40 m |
| 2 Voll | dazu Schatten im Umkreis von 62 m, Spiegelbild der Welt auf nasser Fahrbahn, Kantenglättung |

- Spiegelbild: zweite Kamera unter der Fahrbahn auf Höhe des eigenen Karts; an Hängen blendet es in das Himmelsbild über. Zuschauer und ferne Abschnitte spiegeln sich nicht.
- Umschalten: Einstellungen, Bildstil (lädt neu), oder `?bild=comic`.
- Oberflächen: Poly Haven, CC0 (`asphalt_02`, `aerial_grass_rock`, `rock_face_03`), 512 px, `assets/prisma-rallye/echt/`.
- Prüfen: `bild-test.cjs gebiete1|gebiete2|knopf|film|comic` (Browser, einzeln oder nebeneinander; `STUFE=1` für die Handy-Stufe).
- Gemessen (Gebiet 1, Startfeld): Comic 1,63 Mio. Dreiecke, Echt auf Stufe 2 2,8 Mio. Wird das Bild langsam, schaltet das Spiel von selbst eine Stufe zurück.

### Runde 2 (29.12.2026)

Abgleich mit einer Liste von zwölf Grafik-Begriffen (Rauschen, Normalen, Gras, Rauheit, Fugen, weiche Schatten, Durchscheinen, Spiegelung, Lichtnetze, Strahlen im Dunst, Leuchten, Filmkurve). Neu dazu:

| Was | Wo | Stufe |
|---|---|---|
| Wiese aus einzelnen Halmen, wiegt im Wind, läuft mit der Kamera mit | `W.boden`, Gebiete 1 und 4 | 2: 110 000 Halme, 1: 16 000 |
| Dunkle Fugen und Berührungsstellen aus dem Tiefenbild | `fuge` in `W.glanz` | 2 |
| Strahlen der Sonne, verdeckt von Palmen und Häusern | `strahl` in `W.glanz`, Stärke `W.strahlen`, Gebiete 1, 4, 5 | 2 |
| Flaches Ufer mit Lichtnetz und Schaumkante | `UFER` in `W.wasser`, Gebiet 1 | 1 und 2 |
| Blätter leuchten gegen die Sonne | `LICHT2` | alle |

Das Höhenbild des Geländes (`W.boden`) ist die gemeinsame Quelle für Wiese und Ufer; es braucht WebGL 2.
Falle: Das Fugenbild ist halb so gross wie das Tiefenbild. Ohne Einrasten auf ganze Bildpunkte entstehen Streifen auf der Fahrbahn.
Ungemessen: Bildrate auf echten Geräten.
