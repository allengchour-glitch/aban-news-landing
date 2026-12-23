# Neon Jump: Kampagne

Seite `neon-jump-kampagne.html`, Code in `js/neon-jump/`. Der Klassiker `neon-jump.html` bleibt.

| Datei | Aufgabe |
|---|---|
| `kern.js` | Regeln ohne Grafik, 60 Schritte je Sekunde (Spiel, Löser und Tests benutzen dieselben) |
| `level.js`, `lieder.js`, `konzert.js` | 42 Level, 26 Bausteine, Tageslauf, Nachtjagd; Noten; Schritte der Musiklevel |
| `laeufe.js` | erzeugt: Richtzeiten und Lösungswege. Nie von Hand ändern |
| `buehne.js`, `werk.js`, `dinge.js`, `welten.js`, `landschaft.js`, `requisiten.js`, `effekte.js`, `glanz.js`, `figur.js`, `chefs.js` | 3D-Bühne, alles im Code gebaut |
| `film.js`, `drehbuch.js` | 17 Filmszenen |
| `klang.js`, `ton.js`, `klangplan.js` | Abspieler, Zuordnung, Plan der Geräusche (erzeugt) |
| `profil.js` | Profile, Laternen, Koop-Stände, Missionen, Garderobe |
| `spiel.js`, `karte.js`, `menue.js`, `menue2.js`, `anzeige.js`, `eingabe.js`, `start.js` | Ablauf, Karte, Blätter, Anzeige, Steuerung |
| `bau.js` | Baukasten |
| `netz.js` | Online-Raum für zwei bis vier |

Level ändern: `level.js` anpassen, `node laeufe-bauen.cjs`, dann `sh alle.sh` (läuft auch in `deploy-check`).

## Browser

Server: `PORT=8120 node spiele-dev/neon-flug/server.cjs`. Dann `node browser.cjs tasten`, `node browser.cjs tipp`, `node browser.cjs netz 4 1-5`, `node klang-test.cjs`. Bilder: `bilder-bauen.cjs`, `bilder-packen.py`. Ton: `ton-bauen.py`, Quellen in `audio/neon-jump/QUELLEN.md`.

Adresszusätze: `?raum=CODE`, `?bau=a1b2c3&w=2&n=Name`, `?tag=1`, `?stufe=0..2` (Grafik), `?mp=local` (Online zwischen zwei Tabs). Speicherstand: `localStorage` `neonjump_kampagne_v1`.

## Online

Jedes Gerät rechnet nur den eigenen Helden und schickt ihn zwanzigmal je Sekunde. Die anderen laufen mit 70 bis 400 ms Verzug aus einem Puffer. Funken, Schalter, Glimmer und Laternen gehen als Ereignis und dürfen doppelt ankommen. Der Gastgeber führt Uhr und Endgegner, wählt das Level und meldet den Sieg. Vor dem Start warten alle aufeinander. Wer neu lädt, bekommt seinen Platz wieder.

## Unreal Engine 5: Trailer und Titelbilder

`ue5/paket.cjs <ordner>` nimmt zwölf Filmszenen auf (`aufnehmen.js`: Netze als GLB, je Bild die Bewegungen und die Kamera), `ue5/vorschau.cjs` zeigt das Paket ohne Unreal, `ue5/test_trailer.py` prüft die Umrechnung der Achsen. Für den PC kommen `trailer.bat`, `schneiden.bat`, `neonjump_trailer.py`, `projekt/`, `LIESMICH.txt`, der Ordner `paket`, `musik.mp3` (`welt1-b.mp3`) und `schluss.png` in eine ZIP-Datei (51 MB, nicht im Repo). Das Skript läuft in einem eigenen Projekt unter `C:\NeonJump`. Ungemessen: der Lauf in Unreal selbst.
