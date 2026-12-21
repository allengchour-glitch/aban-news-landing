// tools/mp_unit.cjs — Mock-Peer-Harness für js/mp.js (peerEngine ist ohne wss nicht
// end-to-end testbar → skriptbare Event-Sequenzen gegen einen Peer-Stub).
// Nutzung: node tools/mp_unit.cjs   → PASS/FAIL je Testfall, Exit-Code != 0 bei FAIL.
"use strict";
const fs = require("fs"), path = require("path"), vm = require("vm");

function freshMP(clock = {}) {
  // Frische mp.js-Instanz je Testfall (eigener window/Peer-Stub-Kontext)
  const code = fs.readFileSync(path.join(__dirname, "..", "js", "mp.js"), "utf8");
  const created = []; // alle erzeugten Peer-Stubs
  function StubConn(peerId, label) {
    const c = {
      peer: peerId || "REMOTE", label: label || "main", open: false, closeCalled: false,
      _h: {}, on(ev, fn) { (c._h[ev] = c._h[ev] || []).push(fn); },
      emit(ev, arg) { (c._h[ev] || []).slice().forEach(fn => { try { fn(arg); } catch (e) {} }); },
      // Bequemlichkeit: open-Event setzt auch das open-Flag (wie PeerJS)
      open_() { c.open = true; c.emit("open"); },
      close() { c.closeCalled = true; },
      send() {}
    };
    return c;
  }
  function StubPeer(id, cfg) {
    const p = {
      id: id, destroyed: false, _h: {}, conns: [],
      on(ev, fn) { (p._h[ev] = p._h[ev] || []).push(fn); },
      emit(ev, arg) { (p._h[ev] || []).slice().forEach(fn => { try { fn(arg); } catch (e) {} }); },
      connect(pid, opts) { const c = StubConn("SELF", (opts && opts.label) || "main"); c.target = pid; p.conns.push(c); return c; },
      destroy() { p.destroyed = true; },
      reconnect() {}
    };
    created.push(p);
    return p;
  }
  const sandbox = {
    window: new EventTarget(), document: Object.assign(new EventTarget(), {hidden:false}), location: { search: "" },
    localStorage: { getItem: () => null, setItem: () => {} },
    setTimeout, clearTimeout, setInterval, clearInterval, Date, Math, JSON, Promise, console, Error, String
  };
  Object.assign(sandbox, clock);
  sandbox.window.Peer = StubPeer;
  vm.createContext(sandbox);
  vm.runInContext(code, sandbox);
  sandbox.MP = sandbox.window.MP; // Browser: window.MP ist global sichtbar — im vm-Kontext nachbilden (quick ruft bare `MP.join`)
  return { MP: sandbox.window.MP, created, StubConn, doc:sandbox.document, win:sandbox.window };
}

const sleep = ms => new Promise(r => setTimeout(r, ms));
const results = [];
function check(name, cond, detail) { results.push({ name, ok: !!cond, detail }); console.log((cond ? "PASS" : "FAIL"), name, detail || ""); }

(async () => {
  // Neue Anmeldung am Vermittler darf laufende Datenkanaele nicht ersetzen.
  for (const host of [true, false]) {
    const { MP, created, StubConn } = freshMP();
    const S = host ? MP.host("t") : MP.join("t", "ABCD");
    const p = created[0];
    p.emit("open");
    const c = host ? StubConn("GAST") : p.conns[0];
    if (host) p.emit("connection", c);
    c.open_();
    p.emit("open");
    check("Erneute Anmeldung " + S.role, S.status === "connected" && p.conns.length === (host ? 0 : 2));
    S.close();
  }
  // Der Browser kann beim Aufwachen noch „open“ melden, obwohl ICE gescheitert ist.
  {
    const { MP, created, doc } = freshMP();
    const s = MP.join("t", "ABCD"), p = created[0];
    p.emit("open");
    const c = p.conns[0], sent = [];
    c.send = d => sent.push(d);
    c.open_();
    c.emit("data", {t:"__ka", ping:true, away:false});
    check("Empfang bestätigt ohne Ping-Schleife", sent.length === 1 && sent[0].away === false && !sent[0].ping);
    doc.hidden = true;
    doc.dispatchEvent(new Event("visibilitychange"));
    c.peerConnection = {connectionState:"failed"};
    doc.hidden = false;
    doc.dispatchEvent(new Event("visibilitychange"));
    check("Defekter ICE-Kanal beim Aufwachen sofort erkannt", s.status === "lost" && c.closeCalled);
    s.close();
  }
  // Nach dem Wechsel kann nur der unzuverlässige Positionskanal weiterlaufen.
  for (const ack of [false, true]) {
    let now = 1000, tick;
    const { MP, created, doc } = freshMP({
      Date: {now: () => now},
      setInterval(fn) { tick = fn; return 1; }, clearInterval() {}
    });
    const s = MP.join("t", "ABCD"), p = created[0];
    p.emit("open");
    const c = p.conns[0];
    c.peerConnection = {connectionState:"connected"};
    c.open_();
    doc.hidden = true;
    doc.dispatchEvent(new Event("visibilitychange"));
    now += 45000;
    tick();
    doc.hidden = false;
    doc.dispatchEvent(new Event("visibilitychange"));
    if (ack) c.emit("data", {t:"__ka",away:false});
    for (let i = 0; i < 5; i++) {
      now += 2000;
      p.conns[1].emit("data", {t:"pos"});
      tick();
    }
    check(ack ? "Bestätigter Hauptkanal bleibt" : "Stummer Hauptkanal trotz Positionen erkannt",
      s.status === (ack ? "connected" : "lost"));
    s.close();
  }
  // App-Wechsel, Kanalverlust im Hintergrund, Rückkehr und bewusstes Beenden.
  {
    const {MP, created, doc, win} = freshMP();
    const s = MP.join("t","ABCD"), p = created[0];
    p.emit("open");
    const c = p.conns[0], sent = [];
    c.send = d => sent.push(d);
    c.open_();
    doc.hidden = true;
    doc.dispatchEvent(new Event("visibilitychange"));
    check("Pause angekündigt", sent.some(d => d.t === "__ka" && d.away));
    c.emit("close");
    s.send({punkt:1});
    await sleep(800);
    check("Im Hintergrund kein Neuversuch", p.conns.length === 2);
    doc.hidden = false;
    doc.dispatchEvent(new Event("visibilitychange"));
    win.dispatchEvent(new Event("pageshow"));
    await sleep(850);
    check("Genau ein neuer Hauptkanal", p.conns.length === 3);
    const next = p.conns[2];
    next.send = d => sent.push(d);
    next.open_();
    check("Punkt einmal nachgeliefert", sent.filter(d => d.punkt === 1).length === 1);
    s.close();
    win.dispatchEvent(new Event("online"));
    check("Kein Wiederbeleben nach Ende", s.status === "closed" && p.conns.length === 4);
  }

  // ---- A1: Stale-close eines Zombie-Kanals darf die neue Verbindung nicht töten ----
  {
    const { MP, created, StubConn } = freshMP();
    const S = MP.host("t");
    const peer = created[0];
    peer.emit("open");                    // Host registriert → waiting
    const connA = StubConn("GUEST1"); peer.emit("connection", connA); connA.open_();  // verbunden
    check("A1.pre connected", S.status === "connected");
    connA.emit("close");                  // echter Abriss → lost, Host wartet (main=null)
    const connB = StubConn("GUEST1"); peer.emit("connection", connB); connB.open_();  // Reconnect
    check("A1.re connected", S.status === "connected");
    connA.emit("close");                  // STALE close des alten Kanals
    check("A1 stale close ignoriert (Status bleibt connected)", S.status === "connected", "ist: " + S.status);
  }

  /* ⚠️ WARUM ES DIESEN HELFER BRAUCHT (drei FAILs lang uebersehen).
     Der Peer-Stub schliesst neu erzeugte Kanaele NICHT von selbst. Wer genau
     EINEN Reconnect-Kanal toetet und danach 50 ms spaeter prueft, sieht immer
     "lost" — und das ist voellig korrektes Verhalten: die Sitzung wartet in dem
     Moment brav auf ihren naechsten Versuch. Geprueft werden sollte aber das
     Szenario "Host ist ENDGUELTIG weg", und das heisst: JEDER Versuch stirbt.
     Genau das macht dieser Helfer. Mit ihm erreichen A2 und B1 den erwarteten
     Endzustand in rund einer Sekunde — die Bibliothek war nie fehlerhaft, der
     Test hat nur zu frueh hingesehen. */
  async function bisAufgabe(S, peer, sekunden = 20) {
    const getoetet = new Set();
    for (let i = 0; i < sekunden * 2 && S.status !== "closed"; i++) {
      await sleep(500);
      const ms = peer.conns.filter(c => c.label === "main");
      const letzte = ms[ms.length - 1];
      if (letzte && !getoetet.has(letzte)) { getoetet.add(letzte); letzte.emit("close"); }
    }
    return S.status;
  }

  // ---- A2: Give-up-Pfade müssen den Peer zerstören (sonst vergifteter Public-Raum) ----
  {
    const { MP, created, StubConn } = freshMP();
    const S = MP.join("t", "ABCD");
    const peer = created[0];
    peer.emit("open");                    // Gast → peer.connect(main)
    const main1 = peer.conns[0]; main1.open_();  // verbunden (+fast = conns[1])
    const mainConns = () => peer.conns.filter(c => c.label === "main");
    main1.emit("close");                  // Abriss → lost, Reconnect in 800ms
    await sleep(1000);
    const main2 = mainConns()[1];
    check("A2.reconnect erzeugt", !!main2);
    if (main2) main2.emit("close");       // Reconnect-Kanal stirbt ungeöffnet
    await bisAufgabe(S, peer);            // ... und jeder weitere ebenso -> Budget erschöpft
    check("A2 Status closed", S.status === "closed", "ist: " + S.status);
    check("A2 peer.destroy() gerufen (kein Zombie im Raum)", peer.destroyed === true);
  }

  // ---- A3a: Der erste offene Kanal gewinnt, ein hängendes Angebot sperrt keinen Platz ----
  {
    const { MP, created, StubConn } = freshMP();
    const S = MP.host("t");
    const peer = created[0];
    peer.emit("open");
    const connA = StubConn("GUEST1"); peer.emit("connection", connA);   // pending (nie geöffnet)
    const connB = StubConn("GUEST2"); peer.emit("connection", connB);   // zweiter Gast
    connB.open_();
    check("A3a erster offener Kanal erhält Platz", S.status === "connected" && !connB.closeCalled);
    let refused = false;
    connA.send = d => { refused = d.t === "__voll"; };
    connA.open_();
    await sleep(750);
    check("A3a verspäteter Gast abgelehnt", refused && connA.closeCalled && !connB.closeCalled);
    S.close();
  }

  // ---- A3b: fast-Kanal von fremder Peer-ID wird abgelehnt ----
  {
    const { MP, created, StubConn } = freshMP();
    const S = MP.host("t");
    const peer = created[0];
    peer.emit("open");
    const connA = StubConn("GUEST1"); peer.emit("connection", connA); connA.open_();
    const evil = StubConn("STRANGER", "fast"); peer.emit("connection", evil);
    check("A3b fremder fast-Kanal abgelehnt", evil.closeCalled === true);
  }

  // ---- A3c: pending Kanal stirbt → Raum wird wieder frei (nächster Gast kommt rein) ----
  {
    const { MP, created, StubConn } = freshMP();
    const S = MP.host("t");
    const peer = created[0];
    peer.emit("open");
    const connA = StubConn("GUEST1"); peer.emit("connection", connA);   // pending
    connA.emit("close");                                                // stirbt ungeöffnet
    const connB = StubConn("GUEST2"); peer.emit("connection", connB); connB.open_();
    check("A3c Raum nach pending-Tod wieder frei", S.status === "connected", "ist: " + S.status);
  }

  // ---- B1 (P1): quick darf nach echter Verbindung NICHT re-matchen ----
  {
    const { MP, created, StubConn } = freshMP();
    const q = MP.quick("t", "PUBA");
    const peer = created[0];              // Phase 0: join
    peer.emit("open");
    const main1 = peer.conns[0]; main1.open_();
    check("B1.pre quick connected", q.status === "connected");
    const before = created.length;
    main1.emit("close");                  // In-Game-Abriss → lost
    const mains = peer.conns.filter(c => c.label === "main");
    if (mains[1]) mains[1].emit("close"); else await sleep(1000);
    const m2 = peer.conns.filter(c => c.label === "main")[1];
    if (m2 && !m2.closeCalled && m2._h.close) m2.emit("close");
    await bisAufgabe(q, peer);            // jeder Reconnect stirbt -> Budget erschöpft
    check("B1 kein Re-Match nach everConnected (keine neuen Peers)", created.length === before,
      "Peers vorher " + before + " nachher " + created.length);
    check("B1 quick endet closed", q.status === "closed", "ist: " + q.status);
  }

  // ---- B2 (P1): outer.close() im Retry-Fenster stoppt die Kette ----
  {
    const { MP, created, StubConn } = freshMP();
    const q = MP.quick("t", "PUBA");
    const peer = created[0];
    peer.emit("open");
    // join scheitert sofort (peer-unavailable) → Retry-Timer läuft (250-750ms)
    peer.emit("error", { type: "peer-unavailable" });
    q.close();                            // User bricht ab, BEVOR der Timer feuert
    const before = created.length;
    await sleep(1200);
    check("B2 close() im Retry-Fenster: keine neuen Peers", created.length === before,
      "Peers vorher " + before + " nachher " + created.length);
  }

  const fails = results.filter(r => !r.ok).length;
  console.log("\n" + (fails ? "❌ " + fails + " FAIL" : "✅ alle " + results.length + " PASS"));
  process.exit(fails ? 1 : 0);
})();
