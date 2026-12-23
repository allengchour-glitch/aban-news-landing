# Prisma Rallye: Kampagne

Seite `prisma-rallye.html`, Code in `js/prisma-rallye/`. Der Klassiker `neon-racer.html` bleibt. Figuren, Werkzeug und Zeichen kommen aus `js/neon-jump/` (`werk`, `dinge`, `glanz`, `figur`, `zeichen`, `stil.css`): wer dort etwas ändert, prüft beide Spiele und erhöht `?v=` in beiden Seiten.

| Datei | Aufgabe |
|---|---|
| `kern.js` | Fahrregeln, Dinge, Gegner, Endgegner ohne Grafik (Spiel und Tests benutzen dieselben) |
| `strecken.js`, `laeufe.js` | 12 Strecken; 36 Läufe mit je drei Missionen, Strecke des Tages |
| `profil.js` | Profile, Prismen, Garage, Pokale, Bestzeiten, Sicherungscode |
| `buehne.js`, `welt.js`, `kart.js`, `werk.js`, `effekte.js` | 3D-Bühne, alles im Code gebaut |
| `filme.js` | Vorspann, Gebiete, Endgegner, Splitter, Schluss, Siegerehrung |
| `klang.js`, `ton.js`, `klangplan.js` | Abspieler, Zuordnung, Plan (erzeugt von `ton-bauen.py`) |
| `spiel.js`, `menue.js`, `anzeige.js`, `eingabe.js`, `start.js` | Ablauf, Blätter, Anzeige, Steuerung |
| `netz.js` | Online-Raum für zwei bis vier |

Prüfen: `sh alle.sh` (läuft in `deploy-check`). Nach Änderungen an Strecken zuerst `zeiten-bauen.cjs`.

Im Browser: `PORT=8120 node spiele-dev/neon-flug/server.cjs`, dann `node spiele-dev/prisma-rallye/netz-test.cjs rennen` (auch `chef`, `gast`, `host`; höchstens zwei zugleich).

Adresszusätze: `?raum=CODE`, `?stufe=0..2` (Grafik), `?mp=local` (Online zwischen zwei Tabs). Speicherstand: `localStorage` `prisma_rallye_v1`.

## Online

Jedes Gerät rechnet das eigene Kart, der Gastgeber dazu die Computerfahrer. Ob ein Kart getroffen ist, entscheidet das getroffene Gerät. Geht jemand, übernimmt der Computer das Kart; geht der Gastgeber, fährt jeder allein weiter. Der Raum läuft über `js/mp.js`, nicht über `js/koop-wechsel.js`.
