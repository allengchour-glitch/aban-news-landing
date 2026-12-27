# Online-Testbericht: Coop-Teststrecke «Bot als zweiter Spieler»

Datum: 27.12.2026, Lauf 12:47–12:49 UTC (Signaling/Medien), Nachprüfungen bis 12:52 UTC.
Ausführungsumgebung: isolierte VM (Sandbox) des Assistenten. Alle Sitzungen isoliert
(Zufalls-Raumcodes, nur Host-Simulation und Gast-Bot kannten sie; keine Public-Räume,
keine echten Spieler berührt). Rohdaten: `ergebnisse.json` (gleicher Ordner).

## Wie die Spiele online funktionieren (aus dem Code gelesen)

Alle Online-Spiele nutzen dieselbe Schicht `js/mp.js` (Engine A): PeerJS über die
PeerJS-Cloud (`0.peerjs.com`, Ersatz `peerjs.92k.de`), danach echte WebRTC-DataChannels
(Hauptkanal zuverlässig + «fast»-Kanal unzuverlässig). Raum-ID = `aban-<gameId>-<CODE>`,
CODE = 4 Buchstaben (A–Z ohne I/O). Nachrichten sind JSON-Objekte mit Feld `t`,
binär serialisiert (BinaryPack). Keepalive `{t:"__ka"}` alle 2 s; Lobby-Probe über
Kanal-Label `probe` mit `{t:"__lobby?"}` → `{t:"__lobby", n, p, voll}`.

- **Prisma Rallye**: gameId `rallye`, bis 4 Spieler (MP.mehrHost, Slot 1 = Basis-ID).
  Fluss: Gast sendet `hallo` → Host antwortet `raum` (Lobby) → Host startet mit `lauf`
  → Gast meldet `bereit` → Host gibt `los` → Rennen: Positions-Pakete `{t:"h", d:[[23 Zahlen]]}`
  über fast, Ping `{t:"p", a}` → Antwort `{t:"q", a}` (RTT), Ereignisse `{t:"e"}`,
  Ziel über Feld 21 (fertig) des Pakets → Host beendet mit `auf` (zurück in die Lobby).
  Bei Abriss: `weg`/`wieder` + Computerfahrer übernimmt (netz.js).
- **Tempel der Zwei**: gameId `tempel3`, 1:1 (MP.host/join). Nachrichten: `pos` (fast,
  x/z), `act` {slot, what}, `gate` {i}, `gem` {i}, `progress` {state}, `ping`,
  `win` {state, secs} = Spielende (Empfänger ruft winGame).
- **Neon Jump**: **kein Online-Modus vorhanden.** Der Koop ist lokal an einem Gerät
  («2 Spieler an einer Tastatur», Meta-Beschreibung der Seite; im Code nur `coopMode`,
  keinerlei PeerJS-/WebRTC-/MP-Referenz in neon-jump.html).

## Ergebnis je Spiel

Legende: 🟢 wirklich durchgelaufen · 🔴 geprüft, Fehler/Blocker · ⚪ nicht prüfbar (Grund genannt)

### Prisma Rallye (rallye)
| Ablauf | Ergebnis | Beleg |
|---|---|---|
| Verbinden (Signaling) | 🟢 | Host `aban-rallye-RPBX` registriert in 671 ms; Gast registriert 662 ms; OFFER beim Host, ANSWER beim Gast angekommen (echter Broker 0.peerjs.com) |
| Verbinden (DataChannel) | 🔴 BLOCKIERT (Umgebung) | Kanal öffnet nicht: ICE beidseitig dauerhaft `checking`, connectionState `connecting`, Timeout 25 s — Ursache ist die Ausführungsumgebung, siehe Blocker B1 |
| Synchronität (Lobby/Start/Pakete/Ping) | ⚪ | Strecke gebaut und bis zum Kanal gefahren (`hallo/raum/lauf/bereit/los`, `h`-Pakete mit 23 Feldern, `p`→`q`); Round-Trip braucht den DataChannel → B1 |
| Retten/Wiederbeleben | ⚪ / Mechanik teilweise vorhanden | Kein Wiederbeleben im Rennspiel; stattdessen Abriss-Ablauf `weg`/`wieder` + KI-Übernahme (Code-Beleg netz.js). Live nicht fahrbar → B1 |
| Spielende | ⚪ | Ablauf gebaut (Ziel-Feld im Paket → `auf`); braucht DataChannel → B1 |

### Tempel der Zwei (tempel3)
| Ablauf | Ergebnis | Beleg |
|---|---|---|
| Verbinden (Signaling) | 🟢 | Host `aban-tempel3-DTPJ` registriert in 595 ms; Gast 689 ms; OFFER/ANSWER über echten Broker ausgetauscht |
| Verbinden (DataChannel) | 🔴 BLOCKIERT (Umgebung) | ICE beidseitig `checking`, Timeout 25 s → B1 |
| Synchronität (pos/act/gate/gem/progress/ping) | ⚪ | Strecke gebaut, bis zum Kanal gefahren; Round-Trip braucht DataChannel → B1 |
| Retten/Wiederbeleben | — Mechanik nicht vorhanden | Kein Revive-Nachrichtentyp im Protokoll (Typen: act, gate, gem, ping, pos, progress, win). Partnerverlust → «Mit ⇄ spielst du allein weiter» (Code-Beleg neon-zusammen.html) |
| Spielende (win) | ⚪ | Ablauf gebaut (`win` {state, secs}); braucht DataChannel → B1 |

### Neon Jump
| Ablauf | Ergebnis | Beleg |
|---|---|---|
| Verbinden / Synchronität / Spielende (online) | 🔴 Nicht vorhanden | Kein Online-Modus im Code (s. o.). Ein Bot als zweiter Spieler über Online-Verbindung ist für dieses Spiel nicht möglich, weil es die Verbindung nicht gibt. Koop läuft nur lokal an einer Tastatur. |
| Retten/Wiederbeleben | — Mechanik nicht vorhanden | Kein Online-Protokoll vorhanden |

## Fehlerwege, die wirklich durchgelaufen sind (Broker-Ebene) 🟢

1. **Raum fehlt**: Gast baut OFFER an `aban-tempel3-<unbekannt>` → Server antwortet
   `EXPIRE` (mp.js bildet das auf «Raum ist nicht offen» ab). Reproduzierbar mit beliebigem
   unbekanntem Code.
2. **Doppel-Host**: Zweite Registrierung derselben ID `aban-rallye-ZZZQ` → Server antwortet
   `{"type":"ID-TAKEN","payload":{"msg":"ID is taken"}}` (Nachprüfung 12:52 UTC; der Erstlauf
   hatte die Antwort im Testaufbau nicht abgegriffen und meldete fälschlich Timeout).
3. **Seiten live**: prisma-rallye, neon-jump, neon-zusammen je HTTP 200 (Weiterleitung auf
   die endungslose Adresse), 27.12.2026.

## Blocker und Funde

### B1 — WebRTC-Medienweg aus der Ausführungsumgebung unmöglich (Umgebung, kein Spielfehler)
Reproduktion (27.12.2026, diese VM):
- UDP-Senden wird von der Sandbox verweigert (`PermissionError: [Errno 1] Operation not permitted`),
  auch auf 127.0.0.1; UDP-Pakete zwischen zwei lokalen Sockets kommen nicht an (Timeout).
- STUN (stun.l.google.com) liefert dadurch keine srflx-Kandidaten.
- Reiner aiortc↔aiortc-Test auf derselben Maschine: ICE bleibt in `checking` hängen.
- TURN über TCP zu den Gratis-Relays der Spiele (`eu-0.turn.peerjs.com:3478`,
  `us-0.turn.peerjs.com:3478`, Zugang «peerjs»): TCP-Verbindung steht, ALLOCATE wird vom
  Server zurückgesetzt (`Connection reset by peer`), 0 Relay-Kandidaten.
- Folge: DataChannels öffnen nicht; alle Spiel-Flüsse oberhalb des Kanals sind von hier
  aus nicht live fahrbar. Das Signaling (WSS/443) funktioniert vollständig.
- **Nötiger Schritt**: Die fertige Strecke (bot/run_tests.py) in einer Umgebung mit
  UDP- oder TURN-Zugang fahren — z. B. auf einem normalen Gerät/Browser-Kontext.
  Der Code ist unverändert lauffähig; Phase M fährt dann Lobby, Start, Sync und
  Spielende je Spiel durch und schreibt dieselbe ergebnisse.json.

### B2 — `/api/umleitung` liefert leere Relay-Liste (Produktionsfund)
`GET https://abannews.com/api/umleitung` → `{"iceServers":[]}` (27.12.2026, mehrfach).
`js/arcade-net.js` holt dort Cloudflare-TURN-Zugänge für strenge Netze (Mobilfunk);
mit leerer Liste kommt kein Cloudflare-Relay dazu — Spieler in strengen Netzen hängen
allein an den PeerJS-TURN-Servern (UDP). Ob Absicht (nicht konfiguriert) oder Fehler,
entscheidet der Besitzer/Claude. **Keine Änderung vorgenommen.**

### B3 — Ersatz-Broker von hier nicht erreichbar (Umgebungsbeobachtung)
`wss://peerjs.92k.de` — WS-Handshake läuft in den Timeout (12–25 s, mehrfach), während
`0.peerjs.com` in 0,7 s antwortet. Von dieser VM aus ist der Failover-Broker nicht
erreichbar; ob das nur diese Umgebung betrifft, ist von hier nicht entscheidbar.

## Gebaute Teststrecke (Branch muse/coop-test-2712, Ordner coop-test/)

- `bot/peerjs_client.py` — PeerJS-Client (Signaling + WebRTC/aiortc, BinaryPack wie das Original)
- `bot/guest_bots.py` — Gast-Bots (Spieler 2) für Prisma + Tempel, Gastgeber-Simulationen nach netz.js/neon-zusammen.html
- `bot/run_tests.py` — fährt Signaling-, Medien- und Produktionsphase, schreibt `ergebnisse.json`
- `bot/ergebnisse.json` — Rohdaten dieses Laufs
- Bekannte Vereinfachung: ICE-Kandidaten reisen in der SDP mit (kein separates
  CANDIDATE-Trickle); der Relay einzelner CANDIDATE-Nachrichten wurde deshalb nicht
  gesondert belegt (im Lauf: `candidates_relay: false`).

## Nicht angefasst / nicht live

- Keine Änderung an irgendeinem Spiel, keine Änderung an `main`, nichts veröffentlicht.
- Der Lauf lief ausschliesslich in isolierten Zufallsräumen; keine Public-Räume belegt.
