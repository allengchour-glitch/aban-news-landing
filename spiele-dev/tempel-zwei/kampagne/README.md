# Tempel der Zwei: Kampagne

Seite `tempel-kampagne.html`, Code in `js/tempel-zwei/kampagne/`:

| Datei | Aufgabe |
|---|---|
| `kern.js` | Regeln ohne Grafik (Browser, Löser und Tests benutzen dieselben) |
| `level.js` | 5 Welten, 25 Karten als Text, Dialoge |
| `wege.js` | erzeugt: Richtzeit, dritte Mission, Tipps. Nie von Hand ändern |
| `effekte.js`, `buehne.js` | Teilchen und 3D-Bühne mit den Modellen aus `models/` |
| `klang.js`, `spiel.js` | Effekte und Musik abspielen; Menü, Steuerung, Speicherstand, Koop |

Level ändern: Karte in `level.js` anpassen, `sh alle.sh 2-3` (lösbar?), dann `node wege-bauen.cjs`, dann `node kampagne.test.cjs`.

Browser (Server: `PORT=8120 node spiele-dev/neon-flug/server.cjs`):
`node spielt.cjs 1-1 1-2 …` spielt Level im echten Spiel nach, `--netz` mit zwei Seiten, `--bilder ordner` mit Bildern. `node bilder.cjs ordner 1280x720 menue 1-1:2` macht Bilder.

Online: Der Gastgeber rechnet die Welt, jeder bewegt seine eigene Figur. `h.tp` zählt Versetzungen (Treffer, Wurf), alte Ortsmeldungen werden damit verworfen.
Adresszusätze: `?level=2-3`, `?alles` (alles offen), `?mp=local` (Koop zwischen zwei Tabs).
Speicherstand: `localStorage` `tempel_kampagne_v1`.

## Klang

`ton-bauen.py` baut `audio/tempel/` (Musik je Welt, Wächter, Thema und `effekte.mp3`). Quellen und Lizenzen: `audio/tempel/QUELLEN.md`. Nach `effekte` die gedruckte Tabelle als `PLAN` in `klang.js` einsetzen und dort `V` erhöhen. `ton-bauen.py … pruefe` prüft Melodie gegen Akkorde, `klang-test.cjs` (Server auf 8120) den Klang im Browser.
