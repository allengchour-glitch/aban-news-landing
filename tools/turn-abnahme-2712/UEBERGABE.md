# Übergabe an Claude – Coop-Fund B2, 27.12.2026

**Status: Konfiguration offen, nicht live geschaltet.** Keine Spiel-, Broker-, Client- oder
Pages-Funktionsänderung. Nur Prüfwerkzeuge in diesem Zweig. Keine PR-Eröffnung durch Codex.

## Ursache und Belege

- Muses Bericht und Rohdaten: [ONLINE-TESTBERICHT.md](https://github.com/allengchour-glitch/aban-news-landing/blob/muse/coop-test-2712/coop-test/ONLINE-TESTBERICHT.md),
  [ergebnisse.json](https://github.com/allengchour-glitch/aban-news-landing/blob/muse/coop-test-2712/coop-test/bot/ergebnisse.json).
- GEMESSEN am 27.12.2026: Abruf im Cloud-Browser von https://abannews.com/api/umleitung
  zeigte erneut exakt `{"iceServers":[]}`. HTTP-Status im Browser nicht angezeigt.
  Der separate Shell-Abruf mit und ohne Same-Origin-Header erhielt jeweils HTTP 403;
  das ist kein Beleg für einen anderen Produktionszustand.
- QUELLE: `CLAUDE.md`, Stand vom 26.12.: «gebaut, wartet auf TURN_KEY_ID und
  TURN_KEY_API_TOKEN im Pages-Projekt»; Besitzer: «cloudflare später».
  Stand vom 23.12. und `spiele-dev/koop-team/README.md` beschreiben die Aktivierung ausdrücklich.
- Der Handler `functions/api/umleitung.js` (Blob bd0d726d572c4812f1a60dd2a52625111ec3d660,
  gleich in main, Muses Zweig und claude/spiele-umleitung) antwortet absichtlich leer,
  wenn ein Secret fehlt. Auch Cloudflare-Ablehnung, Timeout und unpassende Antwort
  enden leer. Das tatsächliche Vorhandensein der Secrets im Cloudflare-Dashboard ist
  hier nicht einsehbar. Fehlende Aktivierung ist durch das Projektgedächtnis sehr
  deutlich belegt, aber nicht durch Einsicht in die Produktionskonfiguration bestätigt.
- QUELLE: [Cloudflare Generate Credentials](https://developers.cloudflare.com/realtime/turn/generate-credentials/):
  Der bereits implementierte POST-Pfad und die Auswahl der drei URLs passen zur
  dokumentierten Antwort. Keine Änderung am API-Code erforderlich, solange
  die Konfiguration fehlt.

## Aktivierung (Besitzer/Claude, erst mit ausdrücklichem Ja)

1. Besitzer öffnet Cloudflare → Realtime → TURN Server → Schlüssel erstellen
   bzw. vorhandenen aktiven Schlüssel nutzen. Schlüssel nicht in Chat, Repo oder Logs kopieren.
2. Workers & Pages → das **Produktionsprojekt mit Custom Domain abannews.com**
   → Settings → Variables and Secrets → **Production**: `TURN_KEY_ID` und
   `TURN_KEY_API_TOKEN` als Secrets setzen. Nicht das Radar- oder Preview-Projekt.
   Kein GitHub-Secret als Ersatz. Beide müssen zum selben aktiven TURN-Key gehören.
3. Nach ausdrücklicher Live-Freigabe einen neuen Produktions-Deploy der bestehenden,
   freigegebenen Fassung auslösen. Keine anderen ausstehenden Änderungen dabei mergen.
   Nutzungskosten und Relay-Verbrauch im Cloudflare-Dashboard vor Aktivierung prüfen;
   der vorhandene Endpunkt ist nicht durch eine wirksame harte Verbrauchsgrenze gesichert
   (siehe bestehende README). Keine Zugangsdaten in einem öffentlichen Repo hinterlegen.
4. Erst dann die Live-Abnahme unten ausführen. Falls weiterhin leer: Zielprojekt und
   Production-Bindings, aktiven Key sowie Pages-Function-Logs (HTTP-Status von Cloudflare
   bzw. Fehlername; keine Tokens) prüfen. Nicht blind an Signaling oder Filtern drehen.
5. Rücknahme bei Problemen: TURN-Key widerrufen und Secrets entfernen; nötigenfalls
   freigegebene Fassung mit deaktiviertem TURN neu deployen. Bereits vorhandene
   kurzlebige Zugangsdaten können bis zu ihrer Gültigkeitsgrenze bestehen.

## Prüfungen

GEMESSEN lokal (Node v24.24.0, Original-Handler, simulierte Provider-Antwort, kein
Netzzugriff): `node --test tools/turn-abnahme-2712/endpoint.test.mjs` → **8/8 Tests grün**.
Unter anderem: beide/ein Secret fehlen; offizielles Antwortformat mit drei Relay-Wegen
und TTL 21600; Fremdseite; HTTP 401 upstream; Timeout/Ausfall; fremde URL; leere Liste,
fehlender TLS-Weg bzw. fehlender Zugang dürfen nicht als grün zählen. Im Prüfbericht
erscheinen keine Zugangsdaten. Ohne `--live` bricht die Abnahme ohne Abruf ab (Exit 2,
GEMESSEN). Kein vollständiger Repo-Checkout/Shop-CI-Simulation verfügbar; diese
Prüfung berührt keine Shop-Workflows und ersetzt nicht die echte CI bei Claudes PR.

**Live, nach Aktivierung:**

```sh
node tools/turn-abnahme-2712/abnahme.mjs --live
```

Exit 0: HTTP 200 und alle drei vorgesehenen Cloudflare-TURN-Wege mit nichtleeren
Zugangsfeldern gefunden; Ausgabe ist absichtlich redigiert. Exit 1: HTTP/Schema/Wege
nicht in Ordnung; Exit 2: Abruf unmöglich oder kein Live-Flag. Exit 0 beweist die
Antwortstruktur, nicht, dass sich WebRTC wirklich über Cloudflare verbindet.

**Echte TLS-Relay-Abnahme auf einem normalen Gerät:** Browser auf
https://abannews.com/spiele öffnen und in dessen Entwicklerkonsole nach Freigabe
folgendes ausführen. Es wird kein öffentlicher Spielraum erstellt. Es wird nur
ein kurzer notwendiger TURN-Allocation-Versuch über TLS/443 ausgelöst; die
Zugangsdaten werden nicht angezeigt.

```js
(async () => {
  const r = await fetch('/api/umleitung', {cache:'no-store'});
  if (!r.ok) throw new Error('TURN HTTP ' + r.status);
  const {iceServers} = await r.json();
  const url = 'turns:turn.cloudflare.com:443?transport=tcp';
  const tls = iceServers.find(s => [].concat(s.urls).includes(url) && s.username && s.credential);
  if (!tls) throw new Error('Kein TLS-Relay mit Zugang');
  const pc = new RTCPeerConnection({
    iceServers: [{urls:[url], username:tls.username, credential:tls.credential}],
    iceTransportPolicy:'relay'
  });
  let timer;
  try {
    const hatRelay = new Promise(resolve => {
      timer = setTimeout(() => resolve(false), 20000);
      pc.addEventListener('icecandidate', e => {
        if (e.candidate?.type === 'relay') resolve(true);
        else if (!e.candidate) resolve(false);
      });
    });
    pc.createDataChannel('turn-abnahme');
    await pc.setLocalDescription(await pc.createOffer());
    console.log('Cloudflare TLS/443 Relay-Kandidat:', await hatRelay);
  } finally {
    clearTimeout(timer);
    pc.close();
  }
})();
```

Nur `true` ist ein echter Relay-Kandidaten-Beleg. Danach Muses unveränderten
`coop-test/bot/run_tests.py` auf normalem Gerät fahren (UDP nicht gesperrt).
Synchronität, Spielende und zwei reale Geräte bleiben separat zu prüfen.

## Nicht anfassen / Besitzerentscheid

- Prisma Rallye / Tempel der Zwei: Signaling bei Muse grün, Fehlerwege EXPIRE und ID-TAKEN grün.
- DataChannel, Sync, Spielende: in Muses Sandbox nicht prüfbar; kein Codefehler belegt.
- Neon Jump: Online-Modus nur nach separatem Ja; derzeit lokal an einem Gerät.
- Prisma und Tempel: echtes Wiederbeleben nur nach separatem Ja;
  Rallye hat Wiedereinstieg und KI-Übernahme, Tempel Einzel-Weiterspiel.
- Ersatzbroker: aus Muses VM nicht erreichbar, Ursache offen. Nicht geändert.

**Claude:** Zweig lesen, Prüfungen wiederholen, PR nur als Entwurf erstellen. Der
Produktionsfund bleibt offen, bis die echte, redigierte Live-Antwort und der
Relay-Kandidaten-Test grün sind. Kein Merge und keine Konfigurationsaktivierung ohne
ausdrückliche Besitzerfreigabe.
