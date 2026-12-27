// Nur auf Wunsch testen. Weder Raumcode noch Spielstand werden verwendet.
(() => {
  'use strict';
  const button = document.getElementById('netCheck');
  const status = document.getElementById('netResult');
  if (!button || !status || !window.AbanNet) return;
  button.hidden = false;

  // Wie beim Beitritt erst eine temporäre ID holen, dann die Anmeldung prüfen.
  async function probe(host, signal) {
    try {
      const response = await fetch('https://' + host + '/peerjs/id?version=1.5.4&ts=' + Date.now(),
        { signal, redirect: 'error', credentials: 'omit', referrerPolicy: 'no-referrer', cache: 'no-store' });
      if (!response.ok) return false;
      const id = (await response.text()).trim();
      if (!/^[a-z0-9_-]{6,128}$/i.test(id) || signal.aborted) return false;
      return await new Promise(resolve => {
        const token = crypto.getRandomValues(new Uint32Array(2)).join('');
        const socket = new WebSocket('wss://' + host + '/peerjs?key=peerjs&id=' + id + '&token=' + token + '&version=1.5.4');
        function finish(ok = false) {
          socket.onmessage = socket.onclose = socket.onerror = null;
          signal.removeEventListener('abort', failed);
          socket.close();
          resolve(ok);
        }
        const failed = () => finish();
        signal.addEventListener('abort', failed);
        socket.onclose = socket.onerror = failed;
        socket.onmessage = e => {
          try { finish(JSON.parse(e.data).type === 'OPEN'); } catch { failed(); }
        };
      });
    } catch {
      return false;
    }
  }

  // Die Vermittlung kann funktionieren, obwohl WebRTC keine Route findet.
  // Nur die Art prüfen, keine Adressen protokollieren oder weitergeben.
  async function datenweg(signal) {
    let rtc;
    try {
      const r = await fetch('/api/umleitung', {cache:'no-store', signal});
      const server = r.ok ? (await r.json()).iceServers : [];
      rtc = new RTCPeerConnection({iceServers: server || []});
      const weg = new Promise(resolve => {
        rtc.onicecandidate = e => {
          if (e.candidate) resolve(true);
          else resolve(false);
        };
      });
      rtc.createDataChannel('probe');
      await rtc.setLocalDescription(await rtc.createOffer());
      return await Promise.race([weg, new Promise(resolve => setTimeout(() => resolve(null), 2800))]);
    } catch { return null; }
    finally { rtc?.close(); }
  }

  async function check(signal) {
    if (navigator.onLine === false) return 'Du bist offline. Aktiviere WLAN oder mobile Daten.';
    try {
      const rtc = new RTCPeerConnection({ iceServers: [] });
      try { rtc.createDataChannel('test').close(); } finally { rtc.close(); }
    } catch {
      return 'WebRTC fehlt. Öffne das Spiel direkt in einem aktuellen Browser.';
    }
    const sockets = new AbortController();
    const cancel = () => sockets.abort();
    const deadline = setTimeout(cancel, 4500);
    signal.addEventListener('abort', cancel);
    const [main, backup, weg] = await Promise.all([...AbanNet.servers.map(host => probe(host, sockets.signal)), datenweg(sockets.signal)]);
    clearTimeout(deadline);
    signal.removeEventListener('abort', cancel);
    if (signal.aborted) return 'Test unterbrochen. Versuche es erneut.';
    if ((main || backup) && weg === false) return 'Die Lobby ist erreichbar, aber WebRTC findet keinen Datenweg. Versuche ein anderes Netz oder öffne das Spiel direkt im Browser.';
    if (main && backup) return 'Beide Vermittlungsserver sind erreichbar. Die Verbindung zu deinem Mitspieler wird beim Beitritt geprüft.';
    if (main) return 'Der Hauptserver ist erreichbar. Der Ersatzserver antwortet gerade nicht.';
    if (backup) return 'Der Ersatzserver ist erreichbar. Der Beitritt kann etwas länger dauern.';
    try {
      const result = await fetch('/api/spielserver', { signal, cache: 'no-store' });
      const data = await result.json();
      if (data.servers.includes(true))
        return 'Abannews erreicht die Vermittlung. Öffne das Spiel im Browser oder wechsle zwischen WLAN und mobilen Daten.';
    } catch {}
    return 'Beide Server sind für dich gerade unerreichbar. Prüfe dein Netz und versuche es später erneut.';
  }

  button.addEventListener('click', async () => {
    button.disabled = true;
    status.textContent = 'Prüfe WebRTC und beide Vermittlungsserver …';
    const controller = new AbortController();
    const stop = () => controller.abort();
    const timer = setTimeout(stop, 8500);
    window.addEventListener('pagehide', stop);
    try {
      status.textContent = await check(controller.signal);
    } catch {
      status.textContent = 'Test unterbrochen. Versuche es erneut.';
    } finally {
      clearTimeout(timer);
      window.removeEventListener('pagehide', stop);
      button.disabled = false;
      button.textContent = 'Erneut prüfen';
    }
  });
})();
