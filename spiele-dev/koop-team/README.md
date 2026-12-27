# Zu zweit: ein Link, danach automatisch verbunden

Auftrag des Besitzers (22.12.2026): «spiele, profil, coop spiele verbessern, nicht zu viele knöpfe sollte
automatisch verbunden sein». Auslegung (nicht bestätigt): einmal einen Link schicken, danach finden sich beide
Geräte von selbst, in jedem Spiel, ohne Code.

## So läuft es für die Spieler

1. Auf `/spiele.html` «Zu zweit spielen» antippen und den Link schicken.
2. Der Partner öffnet den Link. Beide sind verbunden.
3. Wer ein Spiel antippt, startet es bei beiden. «‹ Spiele» oder «Zurück» am Handy führt beide in die Auswahl.
4. Am nächsten Tag reicht es, wenn beide die Spieleseite öffnen. «Team lösen» beendet das.

Wer allein spielen will, tippt im Fenster «Lieber allein spielen» an.

## Dateien

| Datei | Aufgabe |
|---|---|
| `js/arcade-team.js` | Feld «Zu zweit» auf der Spieleseite: Einladung, Wiederfinden, Anzeige |
| `js/koop-wechsel.js` | startet und wechselt Spiele über die bestehende Verbindung (Rahmen mit `?duo=1`) |
| `js/mp.js` | Verbindung selbst (PeerJS, zwei Vermittler, Wiederwahl) |
| `js/arcade-presence.js`, `js/arcade.js` | ein Name für alle Spiele, Ereignis `arcade-name` |
| `minispiele/online.html` | alte Adresse, leitet auf `/spiele.html#zu=<spiel>` weiter |

`/spiele.html#zu=<spiel>` öffnet das Feld und startet das Spiel, sobald beide verbunden sind. Gültig sind
`lebenspfad`, `traumhaus`, `flug`, `survivor`, `tempel`, `zusammen`, `minis` und jeder Name aus
`js/minispiele-mix/catalog.js`. Die Startkarten der Spiele verlinken so.

## Profil, Online-Liste und Einladungen

| Datei | Aufgabe |
| --- | --- |
| `js/arcade-hub.js`, `assets/arcade/hub.css` | Anmeldung, Liste, Fenster zum Einladen auf `spiele.html` |
| `js/arcade-presence.js` | meldet das Gerät, holt die Post, zeigt Einladungen in jedem Spiel (`window.AbanOnline`) |
| `functions/api/arcade-online.js` | Liste und Post (3 Minuten); Lebenszeichen im Zwischenspeicher am Standort, KV nur alle zehn Minuten |

- Profile liegen in `abanProfile` nur im Browser. Spielstände wechseln beim Profilwechsel nicht mit.
- `AbanOnline.SPIELE` nennt je Spiel Seite, Höchstzahl und Codelänge. `?gastgeber=CODE` öffnet genau diesen Raum, `?raum=CODE` tritt bei (Rift Rush: `?sofort=1#raum=CODE`). Traumhaus und Minispiele laufen über den Team-Link.
- Privater Textchat nach Annahme einer Anfrage über `js/arcade-chat.js`. Die Freigabe gilt für das Paar und den Kanal für 30 Minuten, das Postfach für 3 Minuten. Die öffentliche Liste enthält keinen Chat.

## Ein neues Spiel aufnehmen

- In `games` in `js/koop-wechsel.js` eintragen: Titel, Knopf «Raum öffnen», Codefeld, Knopf oder Formular
  «Beitreten», Zeichen. Das Modul drückt diese Elemente selbst und reicht dem Spiel die fertige Verbindung.
- Adresse in `path()` prüfen, für Karten auf der Spieleseite auch `SPIELE` in `js/arcade-team.js`.
- Alles, was nur ohne Partner Sinn hat, mit `data-zweit` kennzeichnen: im gemeinsamen Spiel wird es ausgeblendet.
- «Nochmal» nach einer Runde: entweder startet das Spiel selbst neu, oder es ruft
  `parent.postMessage("nochmal", location.origin)`. Dann beginnt die Runde nach rund drei Sekunden bei beiden neu.
  Lädt sich ein Spiel selbst neu, passiert dasselbe (erst ab fünf Sekunden nach dem Start, sonst gehen beide in die
  Auswahl). `"mini-back"` führt beide in die Auswahl.
- Danach `SPIELE=<name> node spiele-dev/koop-team/alle-spiele.cjs`.

- Ausgang: im Menü und auf der Endkarte `<a data-koop-menue href="/spiele.html">‹ Andere Spiele</a>`. Allein ist das
  ein gewöhnlicher Link, zu zweit führt `koop-wechsel.js` beide in die Auswahl. Findet es keinen solchen Link
  (Minispiele, Traumhaus, Kampagne), zeigt es «⇄ Spiel» am Rand.

## Aufbau im Spiel, hochkant und quer

Auftrag des Besitzers (23.12.2026): «zubfest ki bessere layout», «man kann es auch quer halten handy».

- Oben eine schmale Zeile: Ort, Aufgabe, Pause. Unten nur, was man zum Spielen drückt. Die Mitte bleibt frei.
- Ein Knopf oben rechts öffnet das Menü, für beide Spieler. Ton, Einstellungen und Ausgang liegen dort.
- Hinweise erscheinen, wenn sie gebraucht werden. Knöpfe erscheinen, wenn sie etwas bewirken.

`layout.cjs` misst das in vier Handygrössen. Verdeckte Fläche vorher und nachher (GEMESSEN 23.12.2026, Mia, ganzes
Bild / Bildmitte):

| Spiel | 390×844 vorher | nachher | 844×390 vorher | nachher |
|---|---|---|---|---|
| Tempel-Klassiker | 30 % / 22 % | 20 % / 5 % | 27 % / 13 % | 31 % / 9 % |
| Survivor | 37 % / 28 % | 11 % / 0 % | 45 % / 50 % | 14 % / 0 % |
| Lebenspfad | 34 % / 15 % | 27 % / 5 % | 37 % / 27 % | 28 % / 16 % |

Flug war schon ruhig (unter 11 %). Neon Dungeon wurde mit umgebaut und danach archiviert. Minispiele sind für Hochformat gebaut, quer steht das
kleinere Feld in der Mitte mit dem Hinweis «Hochkant ist das Spielfeld grösser».

**Sprechen geht im gemeinsamen Spiel nicht.** Lebenspfad und Traumhaus haben einen Sprachkanal, aber nur in ihrem
eigenen Raum mit Code: er braucht den Peer des Spiels, und den hat hier die Spieleseite. Die Mikrofonknöpfe sind darum
im Rahmen ausgeblendet (`data-zweit`). Ausbau wäre ein Sprachkanal auf der Spieleseite selbst, er gälte dann in allen
Spielen (dafür `microphone=(self)` für `/spiele` in `_headers`).

## Regeln, die leicht kaputtgehen

- **Ein Link gilt einmal.** Nach dem ersten Treffen ziehen beide in einen neuen Raum um (`umziehen`). Sonst käme
  jeder hinein, der den Link sieht.
- **Verbunden ist man erst nach dem Gruss** (`hallo`). Ein belegter Raum nimmt einen Dritten kurz an und legt auf.
- **Jeder Gruss wird beantwortet.** Was ankommt, bevor die andere Seite offen ist, geht verloren (gemessen in
  1 von 24 Läufen, damals 8 s Stillstand).
- **Gastgeber im Spiel ist, wer es antippt.** Gastgeber der Verbindung ist eine andere Rolle.
- **Ein Tab je Browser** hält die Verbindung (`navigator.locks`).
- Lädt sich ein Spiel im Rahmen selbst neu, endet die Runde für beide.
- Nach jeder Änderung an `koop-wechsel.js` die Nummer `?v=` in allen Seiten und in `arcade-team.js` erhöhen.

## Umleitungsserver für strenge Netze

Hinter strengen Netzen, oft im Mobilfunk, finden zwei Geräte keinen direkten Weg. Dann reicht ein Umleitungsserver
(TURN) die Daten weiter. Der frühere Gratisserver `openrelay.metered.ca` ist abgeschaltet (GEMESSEN 23.12.2026: zwei
DNS-Dienste nennen `192.0.2.1`). Ersatz ist **Cloudflare Realtime TURN**, Ja des Besitzers vom 23.12.2026.

- `functions/api/umleitung.js` holt mit dem Schlüssel einen Zugang, der 6 Stunden gilt. Besucher am gleichen
  Cloudflare-Standort teilen ihn 30 Minuten lang. Der Schlüssel selbst verlässt den Server nie.
- `js/arcade-net.js` fragt erst, wenn jemand online spielt, und ergänzt die Liste aller Spiele. Ohne Schlüssel oder
  bei einem Ausfall verbinden sich die Geräte wie bisher nur direkt.
- **Einschalten (Besitzer):** Cloudflare → Realtime → TURN Server → Schlüssel erstellen. Dann Workers & Pages →
  Projekt der Hauptseite → Einstellungen → Variablen und Secrets: `TURN_KEY_ID` und `TURN_KEY_API_TOKEN` als Secret eintragen.
  Wirkt ab dem nächsten Deploy. **Ausschalten:** Schlüssel bei Cloudflare löschen.
- **Nachmessen:** `curl -s -H 'Sec-Fetch-Site: same-origin' https://abannews.com/api/umleitung` und nur `grund` lesen, die Zugänge
  nicht ablegen. `schluessel-fehlt` = im Pages-Projekt fehlt mindestens eines der zwei Secrets, `cloudflare-401`/`-403`/`-404` =
  Kennung und Token passen nicht zusammen, `netz` = keine Antwort. Ein Aufruf ohne diese Kopfzeile bekommt immer 403 (`fremd`).
- **Kosten:** die ersten 1 000 GB im Monat gratis, danach 0,05 Dollar je GB (gelesen 23.12.2026). Eine feste
  Obergrenze gibt es bei uns nicht: Der Zugang geht nur an unsere eigenen Seiten, ein Skript kann das aber vortäuschen.
  Darum den Verbrauch bei Cloudflare ab und zu ansehen.
- **GEMESSEN 23.12.2026** (`umleitung.cjs`, eigener TURN-Server auf dem Rechner, direkter Weg gesperrt): mit Zugang nach
  0,7 s verbunden und ein Spiel gestartet, ohne Zugang keine Verbindung. **Ungemessen:** Cloudflare selbst und zwei echte Handys.

## Prüfen

`node einladung-test.cjs [seite|<spiel>|spaet:<spiel>]` prüft Anmeldung, Liste und Einladungen. Einzeln aufrufen: jedes Spiel braucht 10 bis 50 Sekunden.

```
export PLAYWRIGHT_MODULE=/opt/node-tools/node_modules/playwright   # nur in der Cloud-Sitzung nötig
node spiele-dev/koop-team/team-test.cjs       # 18 Fälle, rund 70 s
node spiele-dev/koop-team/alle-spiele.cjs     # 26 Spiele auf zwei Geräten, rund 90 s
TURN_MODULE=…/node_modules/node-turn node spiele-dev/koop-team/umleitung.cjs   # nur über TURN, Paket node-turn
node spiele-dev/koop-team/layout.cjs          # vier Spiele hochkant und quer: nichts überdeckt sich, der Ausgang geht
FASSUNG=<commit> node spiele-dev/koop-team/layout.cjs   # dieselbe Messung an einer alten Fassung
ECHT=1 BASIS=https://abannews.com FALL=link,neuladen,mittenNeuladen,wiederkommen node spiele-dev/koop-team/team-test.cjs   # live
```

Zwei Browser mit eigenem Speicher, echtes WebRTC, zwei nachgebaute Vermittler (`server.cjs`) mit den echten
Kopfzeilen aus `_headers`. Ohne `ECHT=1` keine Verbindung nach aussen.

Gemessen am 23.12.2026 in der Cloud: 18 von 18 Fällen, 27 von 27 Spielen starten auf beiden Geräten und führen
beide zurück, 0 Seitenfehler. Seite neu geladen: nach 0,3 bis 0,7 s wieder verbunden. Partner öffnet die Seite:
nach 0,5 bis 0,8 s. Neu geladen mitten im Spiel: nach 0,3 bis 0,9 s beide wieder in der Auswahl. Verschwindet der
Partner mitten im Spiel, steht es nach 2,6 s da. Erster Vermittler aus: nach 5 s verbunden. «Nochmal»: nach 3,2 s
in der neuen Runde (Memory). Über den echten Vermittler `0.peerjs.com`: erstes Verbinden 2,1 s, neu geladen 0,8 bis 0,9 s, Partner öffnet die Seite
1,0 bis 1,7 s.

**Nicht gemessen:** zwei echte Handys, Mobilfunk, die echten Vermittler unter Last, der zweite Vermittler
`peerjs.92k.de` (von der Cloud aus nicht erreichbar, Grund unbekannt). Im Test liegen beide Geräte
auf demselben Rechner, die Zeiten sind darum die untere Grenze.
