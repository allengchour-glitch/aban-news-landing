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
`lebenspfad`, `traumhaus`, `flug`, `dungeon`, `survivor`, `tempel`, `zusammen`, `minis` und jeder Name aus
`js/minispiele-mix/catalog.js`. Die Startkarten der Spiele verlinken so.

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

## Offen: Umleitungsserver für strenge Netze

GEMESSEN 23.12.2026: Der Gratis-Umleitungsserver `openrelay.metered.ca` (TURN), auf den alle Koop-Spiele setzten, ist
abgeschaltet. Zwei DNS-Dienste nennen dafür `192.0.2.1`, eine Adresse, hinter der nichts ist. Die Ersatzserver, die
PeerJS mitbringt (`eu-0.turn.peerjs.com`, `us-0…`), haben gar keine Adresse mehr. Die toten Einträge sind entfernt.

Folge: Im gleichen WLAN und zwischen vielen Heimnetzen klappt es weiter direkt. Zwei Geräte hinter strengen Netzen,
oft im Mobilfunk, finden sich nicht. Wie oft das vorkommt, ist nicht gemessen. Die Spieleseite sagt es dann:
«… ist da, aber eure Netze passen nicht zusammen. Geht beide ins gleiche WLAN» (Testfall `netzwand`).

Geprüfte Wege zu einem neuen Server:

- **Cloudflare Realtime TURN** (Empfehlung): die ersten 1 000 GB im Monat gratis, danach 0,05 Dollar je GB
  ([Preise](https://developers.cloudflare.com/realtime/pricing/), gelesen 23.12.2026). Braucht einen Schlüssel aus
  dem Cloudflare-Konto des Besitzers und eine kleine Funktion, die daraus kurzlebige Zugänge macht. Nicht gebaut,
  Entscheid beim Besitzer.
- **Metered Open Relay** neu nur mit eigenem Konto, 20 GB im Monat gratis. Die
  [Bedingungen](https://www.metered.ca/tools/openrelay/terms-and-conditions) verlangen eine Haftungszusage.
  Darum nicht ohne den Besitzer umgestellt.

## Prüfen

```
export PLAYWRIGHT_MODULE=/opt/node-tools/node_modules/playwright   # nur in der Cloud-Sitzung nötig
node spiele-dev/koop-team/team-test.cjs       # 18 Fälle, rund 70 s
node spiele-dev/koop-team/alle-spiele.cjs     # 27 Spiele auf zwei Geräten, rund 90 s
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
