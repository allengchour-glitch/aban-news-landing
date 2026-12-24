# Prisma Rallye: Kampagne

Seite `prisma-rallye.html`, Code in `js/prisma-rallye/`. Der Klassiker `neon-racer.html` bleibt. Figuren, Werkzeug und Zeichen kommen aus `js/neon-jump/` (`werk`, `dinge`, `glanz`, `figur`, `zeichen`, `stil.css`): wer dort etwas ändert, prüft beide Spiele und erhöht `?v=` in beiden Seiten.

| Datei | Aufgabe |
|---|---|
| `kern.js` | Fahrregeln, Dinge, Gegner, Endgegner ohne Grafik (Spiel und Tests benutzen dieselben) |
| `strecken.js`, `laeufe.js` | 13 Strecken (`kueste` nur in Freier Fahrt und online, muss die letzte bleiben: der Tag rechnet mit den ersten zwölf); 36 Läufe mit je drei Missionen, Strecke des Tages |
| `profil.js` | Profile, Prismen, Garage, Pokale, Bestzeiten, Sicherungscode |
| `buehne.js`, `welt.js`, `kart.js`, `werk.js`, `effekte.js` | 3D-Bühne, alles im Code gebaut |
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
