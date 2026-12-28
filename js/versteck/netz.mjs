// Private Gruppen. Der Link enthält nur die zufällige Raumadresse.
export const zufall = () => crypto.randomUUID().replaceAll("-", "");
export function netz(code, host, empfang, abgang, meldung) {
  const adresse = "aban-hide-" + code;
  const peer = new Peer(host ? adresse : undefined, { debug: 0 });
  const gaeste = new Map(),
    anrufe = new Map(),
    ton = new Map();
  let leitung,
    seit = Date.now(),
    versuch = 0,
    stream,
    stumm = true,
    aus = false,
    stimmen = [],
    bereit = false;
  function annehmen(c) {
    if (!host || c.peer === "host" || gaeste.has(c.peer)) {
      c.close();
      return;
    }
    if (gaeste.size >= 11) {
      c.send({ voll: true });
      setTimeout(() => c.close(), 350);
      return;
    }
    gaeste.set(c.peer, c);
    c.on("data", (m) => {
      if (gaeste.get(c.peer) === c) empfang(c.peer, m);
    });
    const weg = () => {
      if (gaeste.get(c.peer) === c) {
        gaeste.delete(c.peer);
        abgang(c.peer);
      }
    };
    c.on("close", weg);
    c.on("error", weg);
  }
  function verbinden() {
    if (host || aus || !peer.open || leitung?.open || Date.now() - versuch < 16000) return;
    versuch = Date.now();
    leitung?.close();
    const c = (leitung = peer.connect(adresse, { reliable: true }));
    c.on("open", () => {
      if (c !== leitung) return;
      seit = Date.now();
      meldung("da");
    });
    c.on("data", (m) => {
      if (c !== leitung) return;
      seit = Date.now();
      empfang("host", m);
    });
    c.on("error", () => c.close());
    c.on("close", () => {
      if (c === leitung && !aus) meldung("Verbinde erneut …");
    });
  }
  peer.on("open", () => {
    bereit = true;
    if (host) meldung("bereit");
    else verbinden();
  });
  peer.on("connection", (c) => c.on("open", () => annehmen(c)));
  peer.on("error", (e) => {
    if (!bereit) meldung("Raum nicht erreichbar. Zurück und erneut öffnen.");
    else if (!host && !leitung?.open) meldung("Warte auf den Gastgeber …");
  });
  function prüfen() {
    if (aus) return;
    if (peer.disconnected && !peer.destroyed) {
      try {
        peer.reconnect();
      } catch {}
    }
    if (!host && leitung?.open && Date.now() - seit > 9000) leitung.close();
    verbinden();
  }
  const timer = setInterval(prüfen, 2200);
  addEventListener("online", prüfen);
  document.addEventListener("visibilitychange", prüfen);
  function an(id, m) {
    const c = gaeste.get(id);
    if (c?.open) c.send(m);
  }
  function senden(m) {
    if (aus) return;
    for (const c of host ? gaeste.values() : [leitung])
      if (c?.open && c.dataChannel?.bufferedAmount < 65536) c.send(m);
  }
  function anruf(c) {
    if (!c) return;
    anrufe.set(c.peer, c);
    const frist = setTimeout(() => {
      if (anrufe.get(c.peer) === c && !ton.has(c.peer)) {
        ende();
        c.close();
      }
    }, 12000);
    c.on("stream", (s) => {
      if (ton.has(c.peer)) return;
      const a = new Audio();
      a.srcObject = s;
      ton.set(c.peer, a);
      a.play().catch(() => meldung("Ton im Sprachmenü erneut aktivieren"));
    });
    const ende = () => {
      clearTimeout(frist);
      if (anrufe.get(c.peer) !== c) return;
      anrufe.delete(c.peer);
      const a = ton.get(c.peer);
      if (a) {
        a.pause();
        a.srcObject = null;
        ton.delete(c.peer);
      }
    };
    c.on("close", ende);
    c.on("error", ende);
  }
  peer.on("call", async (c) => {
    // Die Signalisierung kann vor der Freigabe des anderen Spielers eintreffen.
    for (let i = 0; i < 20 && !stumm && !stimmen.includes(c.peer); i++)
      await new Promise((resolve) => setTimeout(resolve, 100));
    if (aus || stumm || !stimmen.includes(c.peer) || anrufe.has(c.peer)) {
      c.close();
      return;
    }
    anruf(c);
    c.answer(stream);
  });
  function sprechen(liste) {
    stimmen = liste;
    for (const [id, c] of anrufe)
      if (!liste.includes(id) || stumm) {
        c.close();
        anrufe.delete(id);
        const a = ton.get(id);
        if (a) {
          a.pause();
          a.srcObject = null;
          ton.delete(id);
        }
      }
    if (!stumm) for (const id of liste) if (id > peer.id && !anrufe.has(id)) anruf(peer.call(id, stream));
  }
  function stop() {
    stumm = true;
    stream?.getTracks().forEach((t) => t.stop());
    sprechen([]);
  }
  async function mikro() {
    if (!stumm) {
      stop();
      return false;
    }
    stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true }, video: false });
    if (aus || document.hidden) {
      stop();
      return false;
    }
    stumm = false;
    return true;
  }
  function ende() {
    aus = true;
    stop();
    clearInterval(timer);
    removeEventListener("online", prüfen);
    document.removeEventListener("visibilitychange", prüfen);
    peer.destroy();
  }
  return {
    an,
    senden,
    sprechen,
    mikro,
    ende,
    get id() {
      return peer.id;
    },
    get offen() {
      return host ? bereit : leitung?.open;
    },
  };
}
