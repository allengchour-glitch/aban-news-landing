# TURN-Status (Cloudflare Realtime) — Stand 30.12.2026

## Was am 30.12.2026 geändert wurde
- Der bisherige TURN-Schlüssel wurde von Cloudflare mit HTTP 401 abgelehnt
  (Endpunkt `/api/umleitung` lieferte `X-Arcade-Turn: dienst-401`, leere ICE-Liste).
  Code (`functions/api/umleitung.js`, `js/arcade-net.js`) war und ist korrekt —
  der Fehler lag im Schlüsselpaar selbst.
- Neuer TURN-Schlüssel **«abannews-final»** erstellt; die Werte wurden in
  6-Zeichen-Stücken übertragen und vor dem Speichern zeichenweise geprüft
  (Einfügen ist in der genutzten Browser-Sitzung gesperrt, Abtippen ohne
  Stückprüfung war die Fehlerquelle des ersten Versuchs).
- Secrets `TURN_KEY_ID` und `TURN_KEY_API_TOKEN` im Pages-Projekt «abannews»
  (Umgebung Production) ersetzt. Keine Werte stehen in dieser Datei oder im Code.
- Unbrauchbare Zwischenschlüssel («abannews-live-2», «jolly-poetry-70f0»,
  Tokens verloren) wurden gelöscht. Der alte Schlüssel «abannews-live»
  wird nach bestandenem Test ebenfalls gelöscht.
- Dieser Commit löst bewusst ein frisches Deployment aus, damit die neuen
  Secrets greifen (ein Rollback übernimmt geänderte Secrets NICHT).

## Messung am 30.12.2026
- [x] `/api/umleitung` liefert `X-Arcade-Turn: ok` mit TURN-Servern
- [x] Echter TURN-Allocate-Handshake über UDP 3478 (Relay-Adresse erhalten)
- [x] Echter TURN-Allocate-Handshake über TLS 443 (Relay-Adresse erhalten)
- [ ] Zwei echte Spieler, getrennte Netze (WLAN + Mobilnetz), Freundesraum/Sprachchat

[Live-Test mit zwei getrennten Cloud-Rechnern](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/52796840749)
mit verschiedenen öffentlichen Netzpräfixen. Gastgeber nur UDP 3478, Gast nur TLS 443.
Ausgewählte Verbindungen auf beiden Seiten ausschließlich über Cloudflare TURN.
Chat und synthetisches Mikrofonsignal in beiden Richtungen vor und nach dem Wechsel
von Neon Racer zu Neon Jump mit 35 Sekunden simulierter App-Pause bestätigt.
Ein Test mit echten Handys und WhatsApp steht aus.

Wiederholen über GitHub Actions → „Freundesraum über zwei Netze“. Beide Browser
öffnen einen privaten Testraum. Die Antwort des TURN-Dienstes wird im Test
um 1,2 Sekunden verzögert, um einen zu frühen Verbindungsstart zu erkennen.

## Für Codex und Muse
- An der Spiellogik wurde nichts geändert; Profile, Chats und Spielstände unberührt.
- Schlüsselwechsel künftig nur noch: neuer Schlüssel → Secrets ersetzen →
  NEUES Deployment (kein Rollback) → Endpunkt + Allocate testen.
