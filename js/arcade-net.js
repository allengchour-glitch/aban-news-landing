// Gemeinsame WebRTC-Einstellungen und Wiederanmeldung für die vier Online-Spiele.
(() => {
  'use strict';
  const servers = Object.freeze(['0.peerjs.com', 'peerjs.92k.de']);

  // Wenn UDP nicht durchkommt, darf ICE auch den TCP-Zugang derselben Relays
  // versuchen. Niemals PeerJS-Vorgaben oder bestehende Listen verändern.
  function options(input) {
    const config = input.config || window.peerjs?.util?.defaultConfig;
    if (!Array.isArray(config?.iceServers)) return input;
    let extended = false;
    const iceServers = config.iceServers.map(server => {
      const urls = new Set([].concat(server.urls));
      const size = urls.size;
      for (const url of urls) {
        if (typeof url === 'string' && /^turn:[^?]+$/i.test(url)) urls.add(url + '?transport=tcp');
      }
      if (size === urls.size) return server;
      extended = true;
      return { ...server, urls: Array.from(urls) };
    });
    if (!extended) return input;
    const candidate = { ...config, iceServers };
    // Ältere WebKit-Versionen lehnen einzelne URL-Parameter ab.
    try {
      const probe = new RTCPeerConnection(candidate);
      probe.close();
      return { ...input, config: candidate };
    } catch {
      return input;
    }
  }

  // Ein Verlust der Vermittlung lässt offene Datenkanäle intakt. Ein einziger
  // Zeitgeber je Peer, auch wenn Online- und Sichtbarkeitswechsel zusammenfallen.
  function watch(peer, { active = () => true, status } = {}) {
    let closed = false, down = false, opened = !!peer.open, timer, delay = 450;
    function dispose() {
      if (closed) return;
      closed = true;
      clearTimeout(timer);
      window.removeEventListener('online', wake);
      window.removeEventListener('pageshow', wake);
      document.removeEventListener('visibilitychange', wake);
      peer.off?.('open', ready);
      peer.off?.('disconnected', lost);
      peer.off?.('close', dispose);
    }
    function current() {
      return !closed && !peer.destroyed && active();
    }
    function wake() {
      clearTimeout(timer);
      if (!current()) return dispose();
      if (!opened || !peer.disconnected || document.hidden || navigator.onLine === false) return;
      try {
        peer.reconnect();
      } catch {
        lost();
      }
    }
    function lost() {
      if (!current()) return dispose();
      if (!opened) return;
      clearTimeout(timer);
      if (!down) status?.(false);
      down = true;
      timer = setTimeout(wake, delay + Math.random() * 250);
      delay = Math.min(8000, 2 * delay);
    }
    function ready() {
      if (!current()) return dispose();
      clearTimeout(timer);
      delay = 450;
      opened = true;
      if (down) status?.(true);
      down = false;
    }
    peer.on('disconnected', lost);
    peer.on('open', ready);
    peer.on('close', dispose);
    window.addEventListener('online', wake);
    window.addEventListener('pageshow', wake);
    document.addEventListener('visibilitychange', wake);
    return dispose;
  }

  window.AbanNet = Object.freeze({ servers, options, watch });
})();
