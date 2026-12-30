import {mischer} from "./mischer.mjs?v=8c12318a7bbf";
// Gruppenverbindung für alle Spiele.
export const zufall = () => crypto.randomUUID().replaceAll("-", "");
export function netz(code, host, empfang, abgang, meldung, status) {
  const gesperrte=new Set();
  const adresse = "aban-hide-" + code;
  const optionen={debug:0};
  const peer = new Peer(host ? adresse : undefined, globalThis.AbanNet?.options(optionen)||optionen);
  const gaeste = new Map();
  const stimme=sprache(peer,status,()=>host||leitung?.open);
  let geschlossen=false,leitung,
    seit = Date.now(),
    versuch = 0,
    aus = false,
    bereit = false;
  function annehmen(c) {
    if (!host || gesperrte.has(c.peer) || c.peer === "host" || gaeste.has(c.peer)) {
      c.close();
      return;
    }
    if (geschlossen || gaeste.size >= 11) {
      c.send({ voll: true });
      setTimeout(() => c.close(), 350);
      return;
    }
    gaeste.set(c.peer, c);
    c.on("data", (m) => {
      if (gaeste.get(c.peer) !== c)return;
      if(m?.ping===true){if(c.open)c.send({pong:true});return}
      empfang(c.peer, m);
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
      seit = Date.now();probe=0;
      empfang("host", m);
    });
    c.on("error", () => c.close());
    c.on("close", () => {
      if (c === leitung && !aus) {
        stimme.sprechen([]);
        meldung("Verbinde erneut …");
      }
    });
  }
  peer.on("open", () => {
    bereit = true;
    if (host) meldung("bereit");
    else if(globalThis.AbanNet)Promise.race([globalThis.AbanNet.umleitung(),new Promise(r=>setTimeout(r,1800))]).then(verbinden);
    else verbinden();
  });
  peer.on("connection", (c) => c.on("open", () => annehmen(c)));
  peer.on("error", (e) => {
    if (!bereit) meldung("Raum nicht erreichbar. Zurück und erneut öffnen.");
    else if (!host && !leitung?.open) meldung("Warte auf den Gastgeber …");
  });
  // Bei einer langen Bildpause erst den Datenkanal prüfen. Gepufferte
  // Zustände kommen häufig erst nach dem ersten Timer der sichtbaren Seite.
  let probe=0;
  function prüfen() {
    if (aus) return;
    if (peer.disconnected && !peer.destroyed) {
      try {
        peer.reconnect();
      } catch {}
    }
    if(host||document.hidden)return;
    if(leitung?.open&&Date.now()-seit>18000){
      if(!probe){
        probe=Date.now();
        leitung.send({ping:true});
      }else if(Date.now()-probe>6500)leitung.close();
    }else probe=0;
    verbinden();
  }
  function sichtbar(){probe=0;prüfen()}
  const timer = setInterval(prüfen, 2200);
  addEventListener("online", prüfen);
  document.addEventListener("visibilitychange", sichtbar);
  function an(id, m) {
    const c = gaeste.get(id);
    if (c?.open) c.send(m);
  }
  function senden(m) {
    if (aus) return;
    for (const c of host ? gaeste.values() : [leitung])
      if (c?.open && c.dataChannel?.bufferedAmount < 65536) c.send(m);
  }
  function ende() {
    aus = true;
    stimme.ende();
    clearInterval(timer);
    removeEventListener("online", prüfen);
    document.removeEventListener("visibilitychange", sichtbar);
    peer.destroy();
  }
  return {
    an,
    senden,
    ...stimme,
    sperren(){geschlossen=true},
    entfernen(id){
      const c=gaeste.get(id);
      if(!c)return;
      gesperrte.add(id);
      c.send({entfernt:true});
      setTimeout(()=>c.close(),250);
    },
    ende,
    get id() {
      return peer.id;
    },
    get offen() {
      return host ? bereit : leitung?.open;
    },
  };
}

// Der offene Stadtplatz und die Spielgruppen teilen denselben Sprachchat.
export function sprache(peer,status,verbunden=()=>true){
  const mix=mischer(),anrufe=new Map(),ton=new Map();
  let stream,anfrage=0,aus=false,stimmen=[];
  const gesperrt = new Set(), erneut = new Map();
  function berichten() {
    status({ aktiv: !!stream, stumm: !!stream && !stream.getAudioTracks()[0].enabled,
      verbunden: ton.size, blockiert: gesperrt.size > 0, aus });
  }
  async function abspielen(a) {
    try {
      await a.play();
      gesperrt.delete(a);
    } catch {
      if (a.srcObject) gesperrt.add(a);
    }
    berichten();
  }
  function trennen(c) {
    if (anrufe.get(c.peer) !== c) return;
    anrufe.delete(c.peer);
    const a = ton.get(c.peer);
    if (a) {
      mix.weg(c.peer);
      ton.delete(c.peer);
      gesperrt.delete(a);
      a.pause();
      a.srcObject = null;
    }
    c.close();
    berichten();
  }
  function anruf(c) {
    if (!c) return;
    anrufe.set(c.peer, c);
    const frist = setTimeout(() => trennen(c), 12000);
    c.on("stream", (s) => {
      if (anrufe.get(c.peer) !== c || ton.has(c.peer)) return;
      clearTimeout(frist);
      const a = new Audio();
      a.setAttribute("playsinline", "");
      a.srcObject = s;
      ton.set(c.peer, a);
      mix.dazu(c.peer,s,a);
      s.addEventListener("inactive", () => trennen(c), { once: true });
      abspielen(a);
    });
    const weg = () => {
      clearTimeout(frist);
      trennen(c);
    };
    c.on("close", weg);
    c.on("error", weg);
  }
  peer.on("call", async (c) => {
    // Die Signalisierung kann vor der Gruppenliste eintreffen.
    for (let i = 0; i < 20 && stream && !stimmen.includes(c.peer); i++)
      await new Promise((resolve) => setTimeout(resolve, 100));
    if (aus || !stream || !stimmen.includes(c.peer) || anrufe.has(c.peer)) {
      c.close();
      return;
    }
    anruf(c);
    c.answer(stream);
  });
  function sprechen(liste) {
    stimmen = stream && verbunden() ? liste : [];
    for (const [id, c] of anrufe) if (!stimmen.includes(id)) trennen(c);
    for (const id of erneut.keys()) if (!stimmen.includes(id)) erneut.delete(id);
    for (const id of stimmen) {
      if (id > peer.id && !anrufe.has(id) && !(erneut.get(id) > Date.now())) {
        erneut.set(id, Date.now() + 3000);
        anruf(peer.call(id, stream));
      }
    }
  }
  function stop() {
    anfrage++;
    stream?.getTracks().forEach((t) => t.stop());
    mix.weg(peer.id);
    stream = null;
    sprechen([]);
    berichten();
  }
  async function mikro() {
    if (stream) {
      const spur = stream.getAudioTracks()[0];
      spur.enabled = !spur.enabled;
      berichten();
      return;
    }
    mix.an();
    const nr = ++anfrage;
    const neu = await navigator.mediaDevices.getUserMedia({
      audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true }, video: false
    });
    if (aus || document.hidden || nr !== anfrage) {
      neu.getTracks().forEach(t => t.stop());
      return;
    }
    stream = neu;
    mix.dazu(peer.id,neu);
    neu.getAudioTracks()[0].onended = () => { if (stream === neu) stop(); };
    berichten();
  }
  return {
    sprechen,mikro,stop,mix,
    hoeren(){mix.an();gesperrt.forEach(abspielen)},
    ende(){aus=true;stop();mix.ende()},
  };
}
