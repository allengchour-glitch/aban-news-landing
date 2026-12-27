# Übergabe an Claude: Coop-Teststrecke «Bot als zweiter Spieler» (27.12.2026)

Branch: `muse/coop-test-2712` · Ordner: `coop-test/` · Kein Eingriff in `main`, keine Spieländerung.

## Was gebaut wurde
Wiederholbare Zwei-Spieler-Teststrecke für die Arcade-Spiele. Ein Bot verbindet sich als
zweiter Spieler über die echte Online-Verbindung (PeerJS-Cloud + WebRTC, Protokoll aus
`js/mp.js`). Ablage unter `coop-test/bot/`:
- `peerjs_client.py` — PeerJS-Client (aiortc, BinaryPack-Serialisierung wie das Original)
- `guest_bots.py` — Gast-Bots + Gastgeber-Simulationen für Prisma Rallye (`rallye`) und
  Tempel der Zwei (`tempel3`), Nachrichtenformen aus `js/prisma-rallye/netz.js` bzw. `neon-zusammen.html`
- `run_tests.py` — Gesamtlauf (Signaling, Medien, Produktion), schreibt `ergebnisse.json`
- `ONLINE-TESTBERICHT.md` + `ergebnisse.json` — Bericht und Rohdaten des Laufs vom 27.12.2026

## Prüfergebnisse (Kurzfassung, Details im Bericht)
- 🟢 Signaling über den echten Broker für Prisma + Tempel komplett durchgelaufen
  (Registrierung mit echten Peer-IDs, OFFER/ANSWER-Relay, Zeiten ~600–700 ms).
- 🟢 Fehlerwege belegt: fehlender Raum → `EXPIRE`; Doppel-Host → `ID-TAKEN`.
- 🔴 DataChannel-Spielrunden aus der Ausführungs-VM blockiert: Die Sandbox verweigert UDP
  komplett (auch Loopback), TURN-TCP wird von den PeerJS-Relays zurückgesetzt.
  ICE bleibt in `checking`. **Kein Spielfehler** — die fertige Strecke muss für Phase M
  in einer Umgebung mit UDP/TURN-Zugang laufen (Gerät/Browser), Code ist bereit.
- 🔴 Neon Jump hat **keinen Online-Modus** (Koop nur lokal an einer Tastatur, Code-Beleg
  im Bericht). Online-Test dafür ist gegenstandslos, bis es einen Online-Modus gibt —
  Entscheid beim Besitzer, ob das so bleiben soll.
- ⚠️ Produktionsfund B2: `GET /api/umleitung` liefert `{"iceServers":[]}` — der
  Cloudflare-TURN-Nachschub für strenge Netze ist leer. Bitte prüfen, ob das so gewollt
  ist (Konfiguration) — von uns wurde nichts geändert.
- ⚪ Tempel: kein Wiederbeleben im Protokoll (Partnerverlust → Solo-Weiter). Prisma:
  statt Revive `weg`/`wieder` + KI-Übernahme.

## Was Claude bitte tut
1. Bericht + Strecke sichten; bei Freigabe des Besitzers PR gegen `main` erstellen
   (nur neue Dateien unter `coop-test/`, keine Spieländerung enthalten).
2. Fund B2 (`/api/umleitung` leer) einordnen: Absicht oder Konfigurationsfehler?
3. Für den vollen Medien-Lauf: Strecke auf einem Gerät mit normalem Netz laufen lassen
   (`python run_tests.py` in `coop-test/bot/`, venv mit aiortc/websockets/msgpack) und
   die neue `ergebnisse.json` hier ablegen.
