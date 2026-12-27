# Nexus-Wacht: Kampagne

Seite `nexus-wacht.html`, Code in `js/nexus-wacht/`. Der Klassiker `neon-survivor.html` bleibt. Figuren, Werkzeug und Zeichen kommen aus `js/neon-jump/`, Baukasten, Effekte und Menüblätter aus `js/prisma-rallye/` (`werk`, `effekte`, `stil.css`): wer dort etwas ändert, prüft alle drei Spiele und erhöht `?v=` in allen Seiten.

| Datei | Aufgabe |
|---|---|
| `kern.js` | Regeln ohne Grafik: Helden, Waffen, Gegner, Türme, Wellen, Endgegner (Spiel und Tests benutzen dieselben) |
| `einsaetze.js` | Karten, 30 Einsätze mit je drei Missionen, endlose Wacht, Einsatz des Tages |
| `helfer.js` | Testspieler; übernimmt online den Platz, wenn jemand geht |
| `profil.js` | Profile, Sterne, Werkstatt, Erfolge, Speicherpunkt, Sicherungscode (`localStorage` `nexus_wacht_v1`) |
| `buehne.js`, `welt.js`, `gegner.js`, `bauten.js` | 3D-Bühne, alles im Code gebaut |
| `filme.js` | Vorspann, Gebiete, Endgegner, Lichtkerne, Schluss |
| `klang.js`, `ton.js`, `klangplan.js` | Abspieler, Zuordnung, Plan (erzeugt von `ton-bauen.py`) |
| `spiel.js`, `menue.js`, `anzeige.js`, `eingabe.js`, `start.js` | Ablauf, Blätter, Anzeige, Steuerung |
| `netz.js` | Online-Raum für zwei bis vier |

Prüfen: `sh alle.sh` (läuft in `deploy-check`). Einzeln: `node einsatz-test.cjs [Gebiet] [klug] [Spieler] [laut]`.

Im Browser: `PORT=8120 node spiele-dev/neon-flug/server.cjs`, dann `node spiele-dev/nexus-wacht/netz-test.cjs wacht` (auch `zellen`, `chef`, `gast`, `host`; höchstens zwei zugleich).

Adresszusätze: `?raum=CODE`, `?stufe=0..2` (Grafik), `?mp=local` (Online zwischen zwei Tabs).

## Online

Der Gastgeber rechnet Wellen, Gegner, Türme, Schrott und den Reaktor. Jedes Gerät rechnet seinen eigenen Helden samt Schüssen und Einstecken und meldet Treffer; abgezogen werden sie beim Gastgeber, der jeden Wert begrenzt. Geht jemand, spielt ein Testspieler weiter; geht der Gastgeber, rechnet jedes Gerät allein weiter. Der Raum läuft über `js/mp.js`.
