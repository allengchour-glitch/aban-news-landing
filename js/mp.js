// js/mp.js — aban Arcade Online-Koop (Masterplan Phase 3)
// ---------------------------------------------------------------------------
// Schlanke, wiederverwendbare Multiplayer-API: 4-Zeichen-Raum-Codes, 1 Host +
// 1 Gast, JSON-Nachrichten über WebRTC-DataChannels.
//
// Engine A (Default, Produktion): PeerJS (vendored: /js/vendor/peerjs.min.js)
//   + gratis PeerJS-Cloud-Signaling (0.peerjs.com). Nach dem Handshake läuft
//   ALLES P2P zwischen den Geräten (DSGVO-freundlich, kein eigener Server).
// Engine B (?mp=local in der URL): rohes RTCPeerConnection, Signaling über
//   BroadcastChannel — NUR für automatisierte Tests in EINER Browser-Instanz
//   (Sandbox ohne wss-Ausgang). Die DataChannel-Logik ist dieselbe/echt.
//
// API (beide Engines identisch):
//   var s = MP.host("duo");        // s.code SOFORT verfügbar (Anzeige!),
//                                  // s.ready = Promise, erfüllt bei Verbindung
//   var s = MP.join("duo","XKPT"); // 15s-Timeout mit klarer Fehlermeldung
//   s.send(obj)      — zuverlässig/geordnet (Events: Wellen, Revive, GameOver)
//   s.sendFast(obj)  — unzuverlässig (Positions-Spam); Fallback auf send()
//   s.onMessage(fn)  — eingehende Objekte (beide Kanäle)
//   s.onStatus(fn)   — "waiting" | "connected" | "lost" (Reconnect läuft,
//                       1 Versuch) | "closed" (endgültig)
//   s.close()        — sauberes Cleanup
(function () {
  /* 🌐 Broker-Ersatz: PeerJS-Cloud zeitweise down -> nach Server-Fehler naechsten Broker merken */
  /* Mehrere Vermittlungs-Server: faellt einer aus, wird der naechste probiert.
     null = PeerJS-Cloud (Standard). Reihenfolge = Versuchsreihenfolge. */
  /* ⚠️ Der dritte Eintrag war WIRKUNGSLOS: 0.peerjs.com ist genau der Default
     (null), und mpPeerCfg kopierte das einzige unterscheidende Feld `path` gar
     nicht mit. Ein „dritter Server" der in Wahrheit der erste ist, kostet beim
     Failover nur Zeit. Jetzt zwei echte Server — und path wird mitkopiert. */
  var MP_BROKERS = [
    null,
    { host: "peerjs.92k.de", port: 443, secure: true }
  ];
  /* 🌐 ICE: STUN findet den direkten Weg zwischen zwei Geraeten. Den Umleitungsserver (TURN) fuer strenge
     Netze, oft im Mobilfunk, ergaenzt js/arcade-net.js. Fehlt er, sagt es der Text NETZ. */
  var MP_ICE = [
    { urls: "stun:stun.l.google.com:19302" },
    { urls: "stun:global.stun.twilio.com:3478" },
    // Umleitung des PeerJS-Dienstes, dieselbe wie in der Bibliothek selbst (Rift Rush nutzt sie schon).
    { urls: ["turn:eu-0.turn.peerjs.com:3478", "turn:us-0.turn.peerjs.com:3478"], username: "peerjs", credential: "peerjsp" }
  ];
  /* Wer den Code verschickt, ist meist kurz in WhatsApp: sein Raum ist dann für ein paar Sekunden nicht erreichbar.
     So lange sucht der Gast weiter, statt gleich aufzugeben. */
  var GEDULD = 60000;
  var NETZ = "Dein Mitspieler ist da, aber eure Netze lassen keine direkte Verbindung zu. Versucht es über ein anderes Netz oder im selben WLAN.";
  function startBroker() {
    try { return Number(localStorage.getItem("aban_broker")) === 1 ? 1 : 0; } catch (e) { return 0; }
  }
  function mpPeerCfg(i) {
    if (i == null) i = startBroker();
    var b = MP_BROKERS[i], o = { debug: 0, config: { iceServers: MP_ICE, sdpSemantics: "unified-plan" } };
    if (b) { o.host = b.host; o.port = b.port; o.secure = b.secure; if (b.path) o.path = b.path; }
    return window.AbanNet ? window.AbanNet.options(o) : o;
  }

  /* Seiten ohne arcade-net.js (Tempel-Kampagne) bekommen die Umleitung auch. */
  window.addEventListener("load", function () {
    if (window.AbanNet) return;
    var el = document.createElement("script"); el.src = "/js/arcade-net.js?v=2"; document.head.appendChild(el);
  });

  "use strict";
  var ALPHA = "ABCDEFGHJKLMNPQRSTUVWXYZ"; // A–Z ohne I/O (Verwechslungsgefahr)
  /* 15 s pro Server x 3 Server = 45 s stilles Warten. 9 s reichen: wer erreichbar ist,
     antwortet in unter 3 s. */
  var JOIN_TIMEOUT = 9000;

  /* Einladung von der Spieleseite: …?gastgeber=ABCD öffnet den ersten Raum mit genau diesem Code. */
  var vorgabe = (/[?&]gastgeber=([A-HJ-NP-Z]{4})(?:&|$)/.exec(location.search) || [])[1] || "";
  function makeCode() {
    if (vorgabe) { var v = vorgabe; vorgabe = ""; return v; }
    var s = "";
    for (var i = 0; i < 4; i++) s += ALPHA[(Math.random() * ALPHA.length) | 0];
    return s;
  }
  function pid(gameId, code) { return "aban-" + gameId + "-" + code; }

  function mkSession(role, code) {
    var S = {
      role: role, code: code, status: "connecting",
      _msg: [], _st: [],
      onMessage: function (f) { S._msg.push(f); },
      onStatus: function (f) { S._st.push(f); },
      send: function () {}, sendFast: function () {}, close: function () {},
      info: null /* {n:Hostname,p:Spielerzahl} — fuer die Antwort an Raum-Browser-Proben */
    };
    S._emit = function (d) {
      for (var i = 0; i < S._msg.length; i++) { try { S._msg[i](d); } catch (e) {} }
    };
    S._setStatus = function (st) {
      if (S.status === st || S.status === "closed") return;
      S.status = st;
      for (var i = 0; i < S._st.length; i++) { try { S._st[i](st); } catch (e) {} }
    };
    S.ready = new Promise(function (res, rej) { S._res = res; S._rej = rej; });
    S.ready.catch(function () {}); // Manche Spiele nutzen nur onStatus.
    return S;
  }

  // ===== Engine A: PeerJS + Cloud-Signaling ================================
  // noRegen=true (feste Public-Room-IDs für Quick-Match): bei unavailable-id NICHT neuen
  // Code würfeln, sondern scheitern -> MP.quick wechselt dann auf Beitreten.
  function peerEngine(S, gameId, isHost, noRegen, broker) {
    // Nach der Raumwahl bleiben alle weiteren Plätze auf demselben Server.
    var pinned = broker === 0 || broker === 1;
    // Bei gleichzeitiger Schnellsuche denselben öffentlichen Raum beanspruchen,
    // auch wenn die Geräte zuletzt unterschiedliche Vermittler genutzt haben.
    // Auch bei Einladungen gemeinsam starten. Bei Ausfall bleibt der Ersatzserver verfügbar.
    var paar = S.code === "DUEL" && /^abanpaar-(?:[0-9a-f]{20}|[0-9a-f]{32})$/.test(gameId);
    var publikum = isHost && noRegen && (S.code === "OFEN" || /^PUB[A-F]$/.test(S.code));
    S._broker = pinned ? broker : (paar || publikum) ? 0 : startBroker();
    if (!window.Peer) { S._setStatus("closed"); S._rej(new Error("PeerJS nicht geladen (js/vendor/peerjs.min.js)")); return; }
    var peer = null, main = null, fast = null, ever = false, byUs = false, dying = false /* absichtliches Zerstoeren — unterdrueckt den Reconnect-Handler */, tmo = null, tries = 0, brokerVersuche = 0;
    var lastRecv = 0, wd = null, reconns = 0, MAX_RECONN = 5;
    // App-Wechsel ankündigen. Der andere Spieler hält den Platz bis zu zwei Minuten frei.
    var awayUntil = 0, hidden = false, checkingReturn = false;
    function resume() {
      if (byUs || dying || S.status === "closed") return;
      var wasHidden = hidden;
      hidden = !!document.hidden;
      if (main && main.open) {
        try { main.send({t:"__ka", away:hidden, ping:!hidden}); } catch (e) {}
      }
      if (hidden) return;
      if (!window.AbanNet && peer && peer.disconnected && !peer.destroyed) {
        try { peer.reconnect(); } catch (e) {}
      }
      if (S.status === "lost" && !main) { reconns = 0; lost(); }
      else if (S.status === "connected") {
        // Nach dem Aufwachen kann WebRTC trotz Netzwechsel noch „connected“ melden.
        // Ein Lebenszeichen vom Hauptkanal beendet die kurze Empfangsprüfung.
        var pc = main && main.peerConnection;
        if (!main || !main.open || (pc && /^(failed|closed)$/.test(pc.connectionState))) {
          lost();
          return;
        }
        if (wasHidden || !checkingReturn) lastRecv = Date.now();
        checkingReturn = true;
      }
    }
    if (typeof document !== "undefined" && window.addEventListener) {
      document.addEventListener("visibilitychange", resume);
      window.addEventListener("pageshow", resume);
      window.addEventListener("online", resume);
      S.onStatus(function (st) {
        if (st !== "closed") return;
        document.removeEventListener("visibilitychange", resume);
        window.removeEventListener("pageshow", resume);
        window.removeEventListener("online", resume);
      });
    }
    var sendQ = []; /* 🩹 Schwarm4: "zuverlässige" Events während lost/Reconnect puffern statt still verwerfen */
    // Ein App-Wechsel kann beide Spielschleifen anhalten, während WebRTC noch steht.
    function startWd() {
      lastRecv = Date.now();
      if (wd) clearInterval(wd);
      /* ⚠️ STILLE IST NICHT GLEICH ABRISS. Der Wachhund schlaegt nach 6 s ohne
         Nachricht an — er misst aber auch die Zeit, in der die SEITE SELBST
         blockiert war. Genau das passiert beim Spielstart: waehrend die Welt
         gebaut wird, steht der Hauptthread sekundenlang, es geht nichts raus
         und nichts rein — und beide Seiten erklaeren die Verbindung fuer tot,
         obwohl sie steht. Im Zwei-Seiten-Test starb die Sitzung reproduzierbar
         genau beim Start; auf einem langsamen Handy ist das der Normalfall.
         Der eigene Takt verraet die Blockade: kommt der 2-s-Intervall stark
         verspaetet, war die Seite eingefroren — diese Zeit zaehlt nicht als
         Funkstille. */
      var takt = Date.now();
      wd = setInterval(function () {
        var jetzt = Date.now(), spaet = jetzt - takt - 2000; takt = jetzt;
        if (spaet > 800) lastRecv = Math.min(jetzt, lastRecv + spaet);
        if (S.status === "closed") { clearInterval(wd); return; }
        if (hidden || jetzt < awayUntil) return;
        var pc = main && main.peerConnection;
        var lebendig = main && main.open && pc &&
          (pc.connectionState === "connected" || (!pc.connectionState && /^(connected|completed)$/.test(pc.iceConnectionState)));
        if (S.status === "connected" && jetzt - lastRecv > (checkingReturn ? 8000 : lebendig ? 90000 : 12000)) { lost(); return; }
        /* 🩹 Schwarm4: eigener Transport-Keepalive — in der Lobby sendet das Spiel oft
           nichts (hb läuft erst im Match), ohne Keepalive feuerte der 6s-Watchdog dann
           beidseitig mitten im Warten und riss die Verbindung im Sekundentakt ab. */
        try { if (S.status === "connected" && main && main.open) main.send({ t: "__ka" }); } catch (e) {}
      }, 2000);
    }
    function fail(msg) {
      if (byUs) return;
      S.grund = msg; // für Spiele, die nur auf den Status hören
      clearTimeout(tmo); clearTimeout(rt);
      if (wd) { clearInterval(wd); wd = null; }
      S._setStatus("closed");
      try { if (peer) { dying = true; peer.destroy(); try { peer.socket && peer.socket.close(); } catch (e2) {} } } catch (e) {}
      S._rej(new Error(msg));
    }
    /* A2 (Rest-Audit): endgültiges Aufgeben MUSS den Peer zerstören — sonst hält ein
       Zombie-Peer die feste Raum-ID (PUBA/OFEN/wildnis/tempel2) site-weit besetzt. */
    function giveUp() {
      clearTimeout(tmo); clearTimeout(rt);
      if (wd) { clearInterval(wd); wd = null; }
      S._setStatus("closed");
      try { if (peer) { dying = true; peer.destroy(); try { peer.socket && peer.socket.close(); } catch (e2) {} } } catch (e) {}
    }
    var gotData = false;
    function recv(d, fromFast) {
      if (!fromFast) checkingReturn = false;
      if (!checkingReturn) lastRecv = Date.now();
      /* Mehrspieler: ein belegter Platz sagt "__voll", statt nur aufzulegen. Nur vor dem
         ersten echten Datenpaket gueltig, damit ein Reconnect des eigenen Gasts nie daran stirbt. */
      if (d && d.t === "__voll") { if (!isHost && !gotData) { S._voll = true; fail("Raum ist voll."); } return; }
      if (d && d.t !== "__ka") gotData = true;
      if (d && d.t === "__ka") {
        if (d.ping === true && !fromFast && main && main.open) {
          try { main.send({t:"__ka", away:hidden}); } catch (e) {}
        }
        if (typeof d.away === "boolean") awayUntil = d.away ? Date.now() + 120000 : 0;
        return;
      } /* Transport-Keepalive zählt nur für lastRecv, geht NICHT ans Spiel */ S._emit(d); }
    // Der andere hat geantwortet: der Raum stimmt, es fehlt nur der direkte Weg.
    function beantwortet(c) { var pc = c && c.peerConnection; return !isHost && !!(pc && pc.remoteDescription); }
    function wireFast(c) { c.on("data", function (d) { if (c !== fast) return; recv(d, true); }); } /* A1: Zombie-Kanal füttert lastRecv nicht */
    function wireMain(c, platzNehmen) {
      /* A1 (Rest-Audit): Identitäts-Guards — Events eines ERSETZTEN Kanals (ICE-Timeout
         feuert close oft erst nach dem erfolgreichen Reconnect) dürfen die neue Verbindung nicht töten. */
      c.on("open", function () {
        if (platzNehmen) platzNehmen();
        if (c !== main) return; // Identitaets-Guard (Audit A1)
        ever = true; checkingReturn = false; awayUntil = 0; clearTimeout(tmo); clearTimeout(rt); reconns = 0; // erfolgreicher (Re)Connect -> Reconnect-Budget erneuern + Kettentimer stoppen
        try { localStorage.setItem("aban_broker", String(S._broker)); } catch (e) {}
        S._setStatus("connected"); startWd();
        if (hidden) { try { c.send({t:"__ka", away:true}); } catch (e) {} }
        while (sendQ.length) { try { c.send(sendQ.shift()); } catch (e) { break; } } /* 🩹 Schwarm4: gepufferte Events in Reihenfolge nachliefern */
        if (!isHost) { // 2. Kanal: unreliable für Positions-Spam
          try { fast = peer.connect(pid(gameId, S.code), { label: "fast", reliable: false }); wireFast(fast); } catch (e) {}
        }
        S._res(S);
      });
      c.on("data", function (d) { if (c !== main && c !== fast) return; recv(d); });
      c.on("close", function () {
        if (c !== main) return;
        if (isHost && S.status !== "connected") { main = null; return; } /* A3: pending Kanal starb → Raum wieder frei */
        if (!byUs && S.status !== "closed") lost();
      });
      c.on("error", function () {
        if (c !== main) return;
        if (isHost && S.status !== "connected") { main = null; return; }
        if (ever) lost();
        else if (beantwortet(c)) netzFehler();
        else fail("Verbindung fehlgeschlagen — Code prüfen und nochmal versuchen.");
      });
    }
    var rt = null; /* 🩹 Schwarm-P2: Backoff-Kettentimer tracken — alter Timer feuerte nach erfolgreichem Reconnect erneut lost() */
    function lost() { // mehrere Reconnect-Versuche mit Backoff bei Abriss
      clearTimeout(rt);
      if (wd) { clearInterval(wd); wd = null; }
      // close kann synchron weitere close-Ereignisse auslösen.
      var oldMain = main, oldFast = fast;
      main = fast = null;
      gotData = false;
      try { if (oldMain) oldMain.close(); } catch (e) {}
      try { if (oldFast) oldFast.close(); } catch (e) {}
      S._setStatus("lost");
      if (byUs || dying) return;
      if (hidden) { rt = setTimeout(lost, 3000); return; }
      if (Date.now() < awayUntil) reconns = Math.min(reconns, 2);
      if (reconns >= MAX_RECONN) { giveUp(); return; }
      var backoff = Math.min(6000, 600 * Math.pow(1.7, reconns++));
      if (isHost) {
        rt = setTimeout(function () { if (S.status === "lost") lost(); }, backoff + 9000);
      } else {
        rt = setTimeout(function () {
          if (S.status !== "lost") return;
          rt = setTimeout(function () { if (S.status === "lost") lost(); }, backoff + 7000);
          if (hidden || peer.disconnected) return;
          try {
            main = peer.connect(pid(gameId, S.code), { reliable: true });
            if (main) wireMain(main);
          } catch (e) { /* Der nächste Versuch bleibt geplant. */ }
        }, backoff);
      }
    }
    function andererServer() {
      if (pinned || brokerVersuche >= MP_BROKERS.length - 1) return false;
      brokerVersuche++;
      clearTimeout(tmo);
      dying = true;
      main = fast = null;
      try { peer.destroy(); } catch (e) {}
      S._broker = (S._broker + 1) % MP_BROKERS.length;
      S._serverNr = brokerVersuche + 1; S._serverAnzahl = MP_BROKERS.length;
      S._setStatus("suche");
      if (!byUs) boot();
      return true;
    }
    /* Gast: Raum noch nicht da. Nach kurzer Pause nochmals versuchen, abwechselnd bei beiden Vermittlern.
       Ein Vermittler, der selbst nicht antwortet, fällt dabei weg. */
    var stumm = [];
    // Die Gegenstelle hat geantwortet. Nur den Datenkanal neu aushandeln,
    // auf demselben Vermittler und mit inzwischen geladenen TURN-Zugängen.
    var netzNeu = false;
    function netzFehler() {
      if (!netzNeu) {
        netzNeu = true; S._andererWeg = true;
        if (weiterSuchen(false, true)) return;
      }
      S._netz = true;
      fail(NETZ);
    }
    function weiterSuchen(vermittlerStumm, gleicherServer) {
      if (isHost || byUs || ever || !S._bis || Date.now() > S._bis) return false;
      if (vermittlerStumm) stumm[S._broker] = true;
      var naechster = pinned || gleicherServer ? S._broker : (S._broker + 1) % MP_BROKERS.length;
      if (stumm[naechster]) naechster = S._broker;
      if (stumm[naechster]) return false;
      clearTimeout(tmo);
      dying = true;
      main = fast = null;
      try { peer.destroy(); } catch (e) {}
      S._broker = naechster;
      S._setStatus("suche");
      tmo = setTimeout(function () { if (!byUs) boot(); }, 900);
      return true;
    }
    function boot() {
      dying = false;   /* neuer Peer darf wieder reconnecten */
      peer = new window.Peer(isHost ? pid(gameId, S.code) : undefined, mpPeerCfg(S._broker));
      var pInst = peer, angemeldet = false;
      function aktiv() { return !byUs && !dying && peer === pInst; }
      S._peer = peer;
      clearTimeout(tmo);
      var verlaengert = false;
      tmo = setTimeout(function frist() {
        if (!aktiv() || S.status === "connected") return;
        if (beantwortet(main)) {
          if (!verlaengert) { verlaengert = true; tmo = setTimeout(frist, 6000); return; }
          netzFehler(); return;
        }
        if (weiterSuchen(!angemeldet)) return;
        if (andererServer()) return;
        fail(isHost ? "Vermittlungs-Server antwortet nicht (" + MP_BROKERS.length + " versucht). Meist hilft: ~1 Minute warten und nochmal versuchen — der Gratis-Server bremst bei vielen Versuchen kurz hintereinander."
                    : "Raum " + S.code + " antwortet nicht — Code prüfen, dann nochmal.");
      }, JOIN_TIMEOUT);
      peer.on("open", function () {
        // Eine erneute Anmeldung verändert weder Sitzplatz noch laufende Datenkanäle.
        if (!aktiv() || angemeldet) return;
        angemeldet = true;
        if (isHost) { clearTimeout(tmo); S._setStatus("waiting"); }
        else { main = peer.connect(pid(gameId, S.code), { reliable: true }); wireMain(main); }
      });
      peer.on("connection", function (conn) {
        if (!isHost || !aktiv()) return;
        /* 🔎 Raum-Browser-Probe: antwortet mit Rauminfo und belegt NIE den Gast-Slot.
           Ohne diese Weiche wurde die Probe als Gast angenommen (main=conn) — der Raum
           galt als voll, und ihr Trennen liess den Host "Verbindung verloren" melden. */
        if (conn.label === "probe") {
          conn.on("data", function (d) {
            var m; try { m = JSON.parse(d); } catch (e) { return; }
            if (m && m.t === "__lobby?") {
              try { conn.send(JSON.stringify({ t: "__lobby",
                n: (S.info && S.info.n) || "Host",
                p: (S.info && S.info.p) || 1,
                // Die Suche fragt Platz 1 ab. Weitere Gäste können auf anderen Plätzen sitzen.
                voll: S.info && S.info.max > 2 ? S.info.p >= S.info.max : !!(main && main.open) })); } catch (e) {}
            }
          });
          setTimeout(function () { try { conn.close(); } catch (e) {} }, 12000);
          return;
        }
        if (conn.label === "fast") { /* A3: fast nur vom verbundenen Gast, kein Hijack durch Fremde/Doppelte */
          if (!main || !main.open || conn.peer !== main.peer) { try { conn.close(); } catch (e) {} return; }
          if (fast && fast !== conn) { try { fast.close(); } catch (e) {} } /* 🩹 Schwarm-P3: Zombie-fast vom selben Gast ersetzen — nach Reconnect blieb der Spam-Kanal sonst tot */
          fast = conn; wireFast(conn); return;
        }
        // Ein abgebrochener Verbindungsaufbau darf keinen Platz sperren.
        // Es zählt der erste offene Kanal, nicht das erste Verbindungsangebot.
        function schliessen() { try { conn.close(); } catch (e) {} }
        // Laenger als der Gast selbst wartet. Zaehlt mit, wie viele Versuche am Netz scheiterten.
        var frist = setTimeout(function () { S._netzFehler = (S._netzFehler || 0) + 1; schliessen(); }, JOIN_TIMEOUT + 7000);
        conn.on("close", function () { clearTimeout(frist); });
        wireMain(conn, function () {
          clearTimeout(frist); S._netzFehler = 0;
          if (!aktiv()) { schliessen(); return; }
          // Derselbe Gast ist zurück, bevor ICE den alten Kanal freigegeben hat.
          if (main && main.peer === conn.peer && S.status === "connected") lost();
          if (!main) { main = conn; return; }
          try { conn.send({ t: "__voll" }); } catch (e) {}
          setTimeout(schliessen, 600);
        });
      });
      if (window.AbanNet) window.AbanNet.watch(pInst, { active: aktiv });
      else pInst.on("disconnected", function () {
        if (aktiv()) try { pInst.reconnect(); } catch (e) {}
      });
      peer.on("error", function (err) {
        if (!aktiv()) return;
        var t = err && err.type;
        // EXPIRE eines einzelnen Gasts und kurze Signalausfälle ändern keine Raum-ID.
        if (ever || (isHost && angemeldet)) return;
        if (isHost && t === "unavailable-id") {
          if (noRegen) { fail("Public-Raum bereits belegt"); return; } // Quick-Match: auf Beitreten wechseln
          if (tries < 3) { tries++; try { dying = true; peer.destroy(); try { peer.socket && peer.socket.close(); } catch (e2) {} } catch (e) {} S.code = makeCode(); boot(); return; } // Code-Kollision → neuer Code
          fail("Raum-Code-Kollision — bitte nochmal versuchen."); return; /* 🩹 Schwarm-P3: nie still hängen bleiben */
        }
        if (t === "peer-unavailable") {
          if (!isHost && !weiterSuchen(false) && !andererServer()) {
            S._nichtDa = true;
            fail("Raum " + S.code + " ist nicht offen. Stimmt der Code? Der Gastgeber muss das Spiel offen haben.");
          }
        }
        else if (t === "network" || t === "server-error" || t === "socket-error" || t === "socket-closed") {
          if (weiterSuchen(true)) return;
          if (andererServer()) return;
          fail("Kein Kontakt zum Vermittlungs-Server — Internet prüfen.");
        }
      });
    }
    S.send = function (o) { try { if (main && main.open) main.send(o); else if (S.status !== "closed" && sendQ.length < 200) sendQ.push(o); } catch (e) {} }; /* 🩹 Schwarm4: puffern statt verwerfen — sonst gehen Boss-Treffer/GameOver im Reconnect-Fenster für immer verloren */
    S.sendFast = function (o) { try { if (fast && fast.open) fast.send(o); else if (main && main.open) main.send(o); } catch (e) {} };
    S.close = function () { byUs = true; clearTimeout(tmo); clearTimeout(rt); if (wd) clearInterval(wd); S._setStatus("closed"); try { if (peer) { dying = true; peer.destroy(); try { peer.socket && peer.socket.close(); } catch (e2) {} } } catch (e) {} };
    // Beim Direktlink startet der Gast oft vor der Antwort mit den TURN-Zugängen.
    // Kurze Obergrenze, damit ein langsamer Dienst den Raum nicht blockiert.
    if ((paar || gameId === "abanabend2" || gameId === "tempelk1") && window.AbanNet && window.AbanNet.umleitung) {
      var fristStart = setTimeout(beginnen, 1800);
      function beginnen() {
        if (!fristStart) return;
        clearTimeout(fristStart); fristStart = null;
        if (!byUs) boot();
      }
      window.AbanNet.umleitung().then(beginnen, beginnen);
    } else boot();
  }

  // ===== Engine B: rohes WebRTC + BroadcastChannel-Signaling (nur Test) ====
  function localEngine(S, gameId, isHost) {
    var bc = new BroadcastChannel("aban-mp-" + gameId + "-" + S.code);
    var pc = new RTCPeerConnection({ iceServers: [] }); // Loopback braucht kein STUN
    var main = null, fast = null, me = isHost ? "h" : "j", pend = [], lastRecv = 0, wd = null;
    var eigen = Math.random().toString(36).slice(2), gast = null; /* Mehrspieler: wer spricht mit wem auf dem Kanal */
    /* 🔎 Warum die Sitzung endete — ohne das ist ein fehlgeschlagener Beitritt
       nicht zu unterscheiden von "Raum gibt es nicht". Kostet ein Feld. */
    function gone(grund) { if (S.status === "closed") return; S._why = grund || ("pc:" + pc.connectionState + "/" + pc.iceConnectionState); S._setStatus("lost"); S._setStatus("closed");
      /* Kanal und Verbindung wirklich schliessen: sonst antwortet diese tote Sitzung auf dem
         BroadcastChannel weiter mit "voll" und der Platz ist fuer Nachruecker gesperrt. */
      if (wd) clearInterval(wd); try { pc.close(); } catch (e) {} try { bc.close(); } catch (e) {} }
    function startWd() {
      lastRecv = Date.now();
      if (wd) clearInterval(wd);
      var takt = Date.now();   /* Blockade der eigenen Seite zaehlt nicht als Funkstille — siehe Engine A */
      wd = setInterval(function () {
        var jetzt = Date.now(), spaet = jetzt - takt - 2000; takt = jetzt;
        if (spaet > 800) lastRecv = Math.min(jetzt, lastRecv + spaet);
        if (S.status === "closed") { clearInterval(wd); return; }
        /* 🤝 EIN BESCHAEFTIGTER PARTNER IST KEIN VERLORENER PARTNER.
           Bis hierher galt: 6 s ohne Nachricht = Verbindung verloren. Die Zeile
           darueber verzeiht schon die Blockade der EIGENEN Seite — nur hilft das
           nichts, wenn die ANDERE Seite blockiert: der Keepalive haengt an einem
           setInterval auf deren Hauptthread, und genau der steht, waehrend sie ihre
           Welt baut. Auf schneller Hardware faellt das nicht auf; auf langsamer
           schon.
           GEMESSEN (th-koop, fuenf Laeufe): zwei kamen durch, drei starben mit
           "lost:stille" beim Start. Die Systemlast trennt die Faelle NICHT
           (3,51 kam durch, 1,85 starb) — es haengt daran, wie lange der Weltbau
           zufaellig braucht.
           Darum zaehlt jetzt der Zustand der Verbindung mit: solange die
           Peer-Verbindung nachweislich steht, heisst Stille "der andere ist
           beschaeftigt" und nicht "weg". Erst nach 25 s wird aufgegeben. Eine
           WIRKLICH tote Verbindung faengt `onconnectionstatechange` weiterhin in
           Sekunden ab — dort aendert sich nichts. */
        var _pcLebt = (pc.connectionState === "connected" || pc.connectionState === "connecting" ||
                       pc.iceConnectionState === "connected" || pc.iceConnectionState === "completed");
        if (S.status === "connected" && Date.now() - lastRecv > (_pcLebt ? 25000 : 6000)) { clearInterval(wd); gone("stille"); }
        /* ⚠️ DER KEEPALIVE HAT HIER GEFEHLT. Engine A sendet alle 2 s ein
           `__ka`; Engine B hat nur GELAUSCHT. Damit starb jede Testsitzung,
           sobald das Spiel selbst 6 s nichts schickte — reproduzierbar GENAU
           beim Spielstart, wenn die Gegenseite ihre Welt baut und dabei nichts
           senden kann. Gemessen auf beiden Seiten: `lost:stille` nach 2 s.
           Ohne den Keepalive misst der Zwei-Seiten-Test nur sich selbst. */
        try { if (S.status === "connected" && main && main.readyState === "open") main.send(JSON.stringify({ t: "__ka" })); } catch (e) {}
      }, 2000);
    }
    pc.onconnectionstatechange = function () {
      var st = pc.connectionState;
      if (st === "failed" || st === "closed" || st === "disconnected") gone("pcstate:" + st);
    };
    function post(t, d, an) { bc.postMessage({ t: t, from: me, d: d, id: eigen, to: an || (isHost ? gast : null) }); }
    function addIce(d) {
      var c = JSON.parse(d);
      if (pc.remoteDescription) pc.addIceCandidate(c).catch(function () {});
      else pend.push(c);
    }
    function flushIce() { pend.forEach(function (c) { pc.addIceCandidate(c).catch(function () {}); }); pend = []; }
    pc.onicecandidate = function (e) { if (e.candidate) post("ice", JSON.stringify(e.candidate)); };
    /* ⚠️ NICHT NUR AUF `onopen` VERLASSEN. Gemessen im Zwei-Seiten-Test: der
       Hauptkanal des Gasts stand nachweislich auf readyState "open" (Sonde
       `_diag`), das `open`-EREIGNIS kam aber nie an — die Sitzung wartete
       weiter und lief nach 9 s in den Beitritts-Timeout, obwohl die Verbindung
       stand. Ein Zustand ist verlaesslicher als ein Ereignis: `oeffnen()` ist
       idempotent und wird ausserdem kurz gepollt. */
    var offen = false;
    function oeffnen() {
      if (offen || S.status === "closed") return;
      offen = true;
      if (pollT) { clearInterval(pollT); pollT = null; }
      S._setStatus("connected"); startWd(); S._res(S);
    }
    var pollT = null;
    function pollOffen() {
      if (pollT) return;
      pollT = setInterval(function () {
        if (S.status === "closed" || offen) { clearInterval(pollT); pollT = null; return; }
        if (main && main.readyState === "open") oeffnen();
      }, 150);
    }
    function wired(c, isFast) {
      c.onmessage = function (ev) { lastRecv = Date.now();
        try { var d = JSON.parse(ev.data); if (d && d.t === "__ka") return; /* Transport-Keepalive geht NICHT ans Spiel */ S._emit(d); } catch (e) {} };
      c.onopen = function () { if (!isFast) oeffnen(); };
      c.onclose = function () { if (!isFast) gone("kanal-zu"); };
      if (!isFast) { if (c.readyState === "open") oeffnen(); else pollOffen(); }
    }
    if (isHost) {
      S._setStatus("waiting");
      pc.ondatachannel = function (e) {
        if (e.channel.label === "fast") { fast = e.channel; wired(fast, true); }
        else { main = e.channel; wired(main, false); }
      };
      bc.onmessage = function (ev) {
        var m = ev.data; if (!m || m.from === me) return;
        if (gast && m.id && m.id !== gast) { if (m.t === "offer") post("voll", "", m.id); return; } /* Platz belegt */
        if (m.t === "offer") {
          gast = m.id || null;
          pc.setRemoteDescription(JSON.parse(m.d))
            .then(function () { flushIce(); return pc.createAnswer(); })
            .then(function (a) { return pc.setLocalDescription(a); })
            .then(function () { post("answer", JSON.stringify(pc.localDescription)); });
        } else if (m.t === "ice") addIce(m.d);
      };
    } else {
      main = pc.createDataChannel("main"); wired(main, false);
      fast = pc.createDataChannel("fast", { ordered: false, maxRetransmits: 0 }); wired(fast, true);
      bc.onmessage = function (ev) {
        var m = ev.data; if (!m || m.from === me) return;
        if (m.to && m.to !== eigen) return; /* Antwort an einen anderen Gast */
        if (m.t === "voll") { if (S.status !== "connected") { S._voll = true; S._why = "voll"; S._setStatus("closed"); S._rej(new Error("Raum ist voll.")); try { pc.close(); bc.close(); } catch (e) {} } return; }
        if (m.t === "answer") pc.setRemoteDescription(JSON.parse(m.d)).then(flushIce);
        else if (m.t === "ice") addIce(m.d);
      };
      pc.createOffer().then(function (o) { return pc.setLocalDescription(o); })
        .then(function () { post("offer", JSON.stringify(pc.localDescription)); });
      setTimeout(function () {
        if (S.status !== "connected") { S._why = S._why || "timeout"; S._setStatus("closed"); S._rej(new Error("Raum " + S.code + " nicht gefunden (lokaler Test-Modus, Grund: " + S._why + ").")); }
      }, JOIN_TIMEOUT);
    }
    /* 🔎 Zustand der Testverbindung von aussen lesbar — sonst ist ein
       fehlgeschlagener Beitritt im lokalen Modus nicht zu diagnostizieren. */
    S._diag = function () { return { conn: pc.connectionState, ice: pc.iceConnectionState,
      sig: pc.signalingState, gather: pc.iceGatheringState,
      main: main && main.readyState, fast: fast && fast.readyState }; };
    S.send = function (o) { try { if (main && main.readyState === "open") main.send(JSON.stringify(o)); } catch (e) {} };
    S.sendFast = function (o) { try { if (fast && fast.readyState === "open") fast.send(JSON.stringify(o)); else S.send(o); } catch (e) {} };
    S.close = function () { if (wd) clearInterval(wd); if (pollT) clearInterval(pollT); S._setStatus("closed"); try { pc.close(); } catch (e) {} try { bc.close(); } catch (e) {} };
  }

  var FORCE_LOCAL = /[?&]mp=local\b/.test(location.search);

  var MP = window.MP = {
    localMode: FORCE_LOCAL,
    audioConfig: () => FORCE_LOCAL ? {iceServers:[]} : mpPeerCfg().config,
    makeCode: makeCode,
    host: function (gameId) {
      var S = mkSession("host", makeCode());
      if (FORCE_LOCAL) localEngine(S, gameId, true); else peerEngine(S, gameId, true);
      return S;
    },
    /* geduld: so viele Millisekunden weitersuchen, wenn der Raum noch nicht da ist. 0 = ein Versuch je Vermittler. */
    join: function (gameId, code, broker, geduld) {
      code = String(code || "").toUpperCase().replace(/[^A-Z]/g, "");
      var S = mkSession("join", code);
      if (code.length !== 4) {
        S._setStatus("closed");
        S.ready.catch(function () {}); // unhandled-rejection vermeiden, Caller catcht selbst
        S._rej(new Error("Der Code hat 4 Buchstaben — bitte prüfen."));
        return S;
      }
      if (geduld === undefined) geduld = GEDULD;
      S._bis = geduld ? Date.now() + geduld : 0;
      if (FORCE_LOCAL) localEngine(S, gameId, false); else peerEngine(S, gameId, false, false, broker);
      return S;
    },
    // Host mit FESTEM Code (Public-Room), scheitert bei Kollision statt neu zu würfeln.
    _hostFixed: function (gameId, code, broker) {
      var S = mkSession("host", code);
      if (FORCE_LOCAL) localEngine(S, gameId, true); else peerEngine(S, gameId, true, true, broker);
      return S;
    },
    /* 🔎 RAUM-SUCHE (User: „mit koop server suchen und joinen so dass man namen sieht").
       PeerJS hat KEINE Raumliste — der Vermittlungs-Server kennt nur IDs, die man
       schon kennt. Ein Server-Browser geht deshalb nur ueber einen FESTEN Vorrat
       oeffentlicher Raum-Codes, den alle Clients kennen: MP.PUBLIC. Gesucht wird,
       indem jeder Code kurz angewaehlt wird. Kommt eine Verbindung zustande, sitzt
       dort ein Host und wartet; die Probe fragt „__lobby?" und bekommt Name und
       Spielerzahl zurueck, dann trennt sie sofort wieder.
       Die Probe belegt keinen Platz. Die Verbindungsschicht meldet auch volle Räume. */
    PUBLIC: ["PUBA", "PUBB", "PUBC", "PUBD", "PUBE", "PUBF"],
    suche: function (gameId, opt) {
      /* ⚠️ EIN einziger Peer fuer ALLE Proben. Die erste Fassung oeffnete pro Code
         eine eigene Peer-Verbindung (6 gleichzeitig von einer IP) — die Gratis-
         Cloud drosselt genau das, und danach lief sogar das normale „Raum
         erstellen" in den Timeout („Kein Vermittlungs-Server erreichbar",
         User-Screenshot). Ein Peer darf beliebig viele fremde IDs anwaehlen. */
      opt = opt || {};
      // Die Geräte können unterschiedliche Vermittler gespeichert haben.
      // Pro Vermittler genügt eine Anmeldung für alle öffentlichen Räume.
      if (opt.broker == null && MP_BROKERS.length > 1) {
        var treffer = [], fertigAnzahl = 0, beendet = false, teil = [];
        function ende() {
          if (beendet) return;
          beendet = true;
          teil.forEach(function (lauf) { lauf.abbrechen(); });
          if (opt.fertig) opt.fertig(treffer);
        }
        MP_BROKERS.forEach(function (_, i) {
          if (beendet) return;
          teil.push(MP.suche(gameId, {
            codes: opt.codes, frist: opt.frist, broker: i, raumId: opt.raumId,
            fund: function (raum) {
              if (beendet) return;
              treffer.push(raum);
              if (opt.fund) opt.fund(raum);
            },
            fertig: function () { if (++fertigAnzahl === MP_BROKERS.length) ende(); }
          }));
        });
        return { abbrechen: ende };
      }
      var codes = opt.codes || MP.PUBLIC, gefunden = [], tot = false;
      var frist = opt.frist || 7000, offen = codes.length;
      var peer = null, gesamtT = null;
      function fertig() {
        if (tot) return; tot = true;
        if (gesamtT) clearTimeout(gesamtT);
        try { if (peer) peer.destroy(); } catch (e) {}
        if (opt.fertig) try { opt.fertig(gefunden); } catch (e) {}
      }
      if (!window.Peer || !codes.length) { setTimeout(fertig, 0); return { abbrechen: fertig }; }
      gesamtT = setTimeout(fertig, frist + 4000);
      try { peer = new Peer(undefined, mpPeerCfg(opt.broker)); } catch (e) { fertig(); return { abbrechen: fertig }; }
      peer.on("error", function (e) {
        /* peer-unavailable = dieser eine Raum ist leer — normal, NICHT der Peer kaputt */
        if (e && e.type === "peer-unavailable") return;
        fertig();
      });
      peer.on("open", function () {
        codes.forEach(function (code) {
          var erledigt = false, t = null, c = null;
          function schluss(info) {
            if (erledigt) return; erledigt = true;
            if (t) clearTimeout(t);
            try { if (c) c.close(); } catch (e) {}
            if (info) { gefunden.push(info); if (opt.fund) try { opt.fund(info); } catch (e) {} }
            if (--offen <= 0) fertig();
          }
          t = setTimeout(function () { schluss(null); }, frist);
          try { c = peer.connect(opt.raumId ? opt.raumId(code) : pid(gameId, code), { reliable: true, label: "probe" }); } catch (e) { schluss(null); return; }
          if (!c) { schluss(null); return; }
          c.on("open", function () { try { c.send(JSON.stringify({ t: "__lobby?" })); } catch (e) {} });
          c.on("data", function (d) {
            var m; try { m = JSON.parse(d); } catch (e) { return; }
            if (m && m.t === "__lobby") schluss({ code: code, broker: opt.broker, name: String(m.n || "?").slice(0, 24), spieler: Math.max(1, Math.min(8, m.p | 0)), voll: !!m.voll });
          });
          c.on("close", function () { schluss(null); });
          c.on("error", function () { schluss(null); });
        });
      });
      return { abbrechen: fertig };
    },
    /* Ersten freien oeffentlichen Raum belegen. Reihenfolge = MP.PUBLIC, damit
       Suchende zuverlaessig von vorne fuendig werden.
       🩹 Schwarm4: Kette statt Einmal-Versuch — belegt eine volle Partie die feste ID
       (unavailable-id -> fail "Public-Raum bereits belegt"), wird automatisch der
       naechste Code aus MP.PUBLIC probiert statt hart zu scheitern, obwohl 5 von 6
       Raeumen frei sind. Aussen-Session spiegelt die Kette (analog MP.quick). */
    hostPublic: function (gameId, belegt) {
      belegt = belegt || [];
      var codes = [], i;
      for (i = 0; i < MP.PUBLIC.length; i++)
        if (belegt.indexOf(MP.PUBLIC[i]) < 0) codes.push(MP.PUBLIC[i]);
      if (!codes.length) codes = MP.PUBLIC.slice();
      var outer = mkSession("host", codes[0]), inner = null, idx = 0, closedByUs = false, everConnected = false, _info = null;
      /* info/_peer muessen an die INNERE Session durchgereicht werden (Raum-Browser-Antwort + Voice) */
      try {
        Object.defineProperty(outer, "info", { get: function () { return _info; }, set: function (v) { _info = v; if (inner) inner.info = v; } });
        Object.defineProperty(outer, "_peer", { get: function () { return inner && inner._peer; } });
        Object.defineProperty(outer, "_broker", { get: function () { return inner && inner._broker; } });
      } catch (e) {}
      function settle() { outer.ready.catch(function () {}); try { outer._rej(new Error("Alle öffentlichen Räume belegt — gleich nochmal versuchen.")); } catch (e) {} }
      function wire(sess) {
        if (closedByUs) { try { sess.close(); } catch (e) {} return; }
        inner = sess; outer.code = sess.code; sess.info = _info;
        sess.onMessage(function (d) { outer._emit(d); });
        outer.send = function (o) { sess.send(o); };
        outer.sendFast = function (o) { sess.sendFast(o); };
        sess.onStatus(function (st) {
          outer._serverNr = sess._serverNr; outer._serverAnzahl = sess._serverAnzahl;
          if (st === "connected") everConnected = true;
          if (st === "closed" && !closedByUs && !everConnected && idx + 1 < codes.length) { idx++; wire(MP._hostFixed(gameId, codes[idx])); return; }
          if (st === "closed") settle();
          outer._setStatus(st);
        });
        sess.ready.then(function () { outer._res(outer); }).catch(function () {});
        if (sess.status === "closed") { /* Session starb SYNCHRON (z.B. PeerJS fehlt) — onStatus feuert nie mehr */
          setTimeout(function () {
            if (closedByUs) return;
            if (!everConnected && idx + 1 < codes.length) { idx++; wire(MP._hostFixed(gameId, codes[idx])); }
            else { settle(); outer._setStatus("closed"); }
          }, 0);
        }
      }
      wire(MP._hostFixed(gameId, codes[0]));
      outer.close = function () { closedByUs = true; if (inner) inner.close(); settle(); outer._setStatus("closed"); };
      return outer;
    },
    // ⚡ 1-Tipp Schnell-Koop OHNE Code: erst versuchen einem Public-Raum beizutreten,
    // ist er leer -> selbst Host des Public-Raums werden. Kein Code-Austausch nötig.
    // Läuft eine Session-Kette (join → hostFixed → join …) und spiegelt sie in EINE Außen-Session.
    quick: function (gameId, room, broker) {
      // Public-Raum-Code: GENAU 4 Buchstaben aus dem erlaubten Alphabet (A–Z ohne I/O), keine Ziffern!
      room = String(room || "PUBA").toUpperCase().replace(/[^A-Z]/g, "").slice(0, 4);
      if (room.length !== 4) room = "PUBA";
      var outer = mkSession("quick", room);
      outer.code = room;
      var inner = null, phase = 0, closedByUs = false, maxPhase = 4, everConnected = false, retryT = null;
      function goNext() { /* abwechselnd: Host des Public-Raums werden ↔ erneut beitreten (kleiner Zufalls-Delay gegen Race) */
        phase++;
        var next = (phase % 2 === 1) ? function () { wire(MP._hostFixed(gameId, room)); }
                                     : function () { wire(MP.join(gameId, room, broker, 0)); };
        retryT = setTimeout(function () { if (!closedByUs) next(); }, 250 + ((Math.random() * 500) | 0)); /* B2: stornierbar */
      }
      function settle() { /* B3: ready-Promise endgültig settlen (idempotent — _rej nach _res ist no-op) */
        outer.ready.catch(function () {});
        try { outer._rej(new Error("Kein Mitspieler gefunden")); } catch (e) {}
      }
      function wire(sess) {
        if (closedByUs) { try { sess.close(); } catch (e) {} return; } /* B2: Kette nach close() tot */
        inner = sess; outer.code = sess.code; outer.role = sess.role;
        sess.onMessage(function (d) { outer._emit(d); });
        outer.send = function (o) { sess.send(o); };
        outer.sendFast = function (o) { sess.sendFast(o); };
        sess.onStatus(function (st) {
          if (st === "connected") everConnected = true; /* B1: nach echter Verbindung NIE re-matchen (sonst joint ein Fremder ins laufende Spiel / Rollen-Kipp) */
          if (st === "closed" && !closedByUs && !everConnected && phase < maxPhase) { goNext(); return; }
          outer.role = inner ? inner.role : outer.role;
          if (st === "closed") settle();
          outer._setStatus(st);
        });
        sess.ready.then(function () { outer.role = sess.role; outer._res(outer); }).catch(function () {});
        if (sess.status === "closed") { /* B4: Session war schon SYNCHRON closed (z.B. PeerJS fehlt) — onStatus feuert nie mehr */
          setTimeout(function () {
            if (closedByUs) return;
            if (!everConnected && phase < maxPhase) goNext();
            else { settle(); outer._setStatus("closed"); }
          }, 0);
        }
      }
      wire(MP.join(gameId, room, broker, 0)); // Phase 0: zuerst Beitreten versuchen
      outer.close = function () { closedByUs = true; if (retryT) clearTimeout(retryT); if (inner) inner.close(); settle(); outer._setStatus("closed"); };
      return outer;
    }
  };
  /* ===== MEHRSPIELER (bis `max` Spieler, Stern um den Host) =================
     Die beiden Engines koennen genau EINE Gegenstelle. Statt sie umzubauen, haelt der
     Host je Gast eine eigene 1:1-Sitzung ("Platz"): Platz 1 ist der normale Raum
     (gameId, Code), Platz k>1 liegt unter gameId+"-slot"+k mit demselben Code. Ein Gast
     probiert die Plaetze der Reihe nach; ein belegter Platz antwortet "__voll".
     Fuer das Spiel sieht es aus wie EINE Sitzung:
       - jede empfangene Nachricht traegt `_von` = Platznummer des Absenders (1..max-1),
       - send/sendFast gehen an alle, sendAn(k,o) an einen, sendAusser(k,o) an die anderen,
       - {t:"__da",_von:k} / {t:"__weg",_von:k} melden Kommen und Gehen.
     Verlaesst ein Gast den Raum, wird sein Platz neu geoeffnet (Nachruecken moeglich). */
  // PeerJS erlaubt in IDs nur Buchstaben, Ziffern und bestimmte Trennzeichen.
  function slotGameId(gameId, k) { return k === 1 ? gameId : gameId + "-slot" + k; }
  window.MP.mehrHost = function (basis, gameId, max) {
    max = Math.max(2, Math.min(8, max || 4));
    var outer = mkSession("host", basis.code), slots = [], zu = false, _info = null, bereit = false, da = {}, pause = {};
    outer.multi = true; outer.max = max;
    var fixedSlot = 0;
    outer.lockPair = function () {
      fixedSlot = outer.gaeste()[0];
      if (!fixedSlot) return;
      for (var k=1;k<max;k++) if(k!==fixedSlot && slots[k]) {
        var old=slots[k]; slots[k]=null; old.close();
      }
    };
    try {
      Object.defineProperty(outer, "info", {
        get: function () { return _info; },
        set: function (v) {
          _info = v && Object.assign({}, v, { max: max });
          for (var i = 1; i < max; i++) if (slots[i]) slots[i].info = _info;
        }
      });
      Object.defineProperty(outer, "_peer", { get: function () { return slots[1] && slots[1]._peer; } });
    } catch (e) {}
    function offen(k) { return !!(slots[k] && da[k] && slots[k].status === "connected"); }
    function lage() { if (zu || !bereit) return; var n = 0; for (var i = 1; i < max; i++) if (offen(i)) n++; outer._setStatus(n ? "connected" : "waiting"); }
    function neuAuf(k) {
      if (zu) return;
      pause[k] = Math.min(10000, (pause[k] || 600) * 1.6);
      setTimeout(function () { if (!zu && (!fixedSlot||fixedSlot===k) && !slots[k]) haenge(k, MP._hostFixed(slotGameId(gameId, k), outer.code, outer._broker)); }, pause[k]);
    }
    function haenge(k, sess) {
      slots[k] = sess; sess.info = _info;
      sess.ready.catch(function () {}); // Fehlende Plätze werden über neuAuf erneut geöffnet.
      sess.onMessage(function (d) { if (slots[k] !== sess) return; if (d && typeof d === "object") d._von = k; outer._emit(d); });
      function st(s) {
        if (slots[k] !== sess) return;
        if (k === 1 && !bereit) {
          outer._serverNr = sess._serverNr; outer._serverAnzahl = sess._serverAnzahl;
          if (s === "waiting" || s === "connected") {
            bereit = true; outer.code = sess.code; outer._broker = sess._broker;
            for (var i = 2; i < max; i++) if (!slots[i]) haenge(i, MP._hostFixed(slotGameId(gameId, i), outer.code, outer._broker));
          } else if (s === "closed") { zu = true; outer._setStatus("closed"); return; }
          else { outer._setStatus(s); return; }
        }
        if (s === "connected") {
          pause[k] = 0; da[k] = true;
          try { sess.send({ t: "__platz", k: k, max: max }); } catch (e) {}
          outer._emit({ t: "__da", _von: k }); lage(); outer._res(outer);
        } else if (s === "closed" || s === "lost") {
          var war = da[k]; da[k] = false;
          if (war && !zu) outer._emit({ t: "__weg", _von: k });
          lage();
          if (s === "closed") { slots[k] = null; neuAuf(k); }
        } else if (s === "waiting") lage();
      }
      sess.onStatus(st);
      if (sess.status !== "connecting") setTimeout(function () { st(sess.status); }, 0);
    }
    basis.ready.catch(function (e) { if (!bereit) { outer.ready.catch(function () {}); outer._rej(e); } });
    haenge(1, basis);
    function jeder(f, ausser) { for (var i = 1; i < max; i++) if (i !== ausser && offen(i)) { try { f(slots[i]); } catch (e) {} } }
    outer.send = function (o) { jeder(function (s) { s.send(o); }); };
    outer.sendFast = function (o) { jeder(function (s) { s.sendFast(o); }); };
    outer.sendAn = function (k, o) { if (offen(k)) { try { slots[k].send(o); } catch (e) {} } };
    outer.sendFastAn = function (k, o) { if (offen(k)) { try { slots[k].sendFast(o); } catch (e) {} } };
    outer.sendAusser = function (k, o) { jeder(function (s) { s.send(o); }, k); };
    outer.sendFastAusser = function (k, o) { jeder(function (s) { s.sendFast(o); }, k); };
    outer.gaeste = function () { var a = []; for (var i = 1; i < max; i++) if (offen(i)) a.push(i); return a; };
    outer.close = function () { zu = true; for (var i = 1; i < max; i++) if (slots[i]) { try { slots[i].close(); } catch (e) {} } outer.ready.catch(function () {}); try { outer._rej(new Error("geschlossen")); } catch (e) {} outer._setStatus("closed"); };
    return outer;
  };
  window.MP.joinMehr = function (gameId, code, max, broker) {
    max = Math.max(2, Math.min(8, max || 4));
    code = String(code || "").toUpperCase().replace(/[^A-Z]/g, "");
    var outer = mkSession("join", code), k = 1, inner = null, zu = false, ok = false, alt = null;
    // Beim Teilen kann das Handy des Hosts noch in WhatsApp sein.
    var warten = null, versuche = 0, frist = Date.now() + 30000;
    outer.multi = true; outer.platz = 0;
    try { Object.defineProperty(outer, "_peer", { get: function () { return inner && inner._peer; } }); } catch (e) {}
    function drin(platz, mx) { ok = true; if (alt) { clearTimeout(alt); alt = null; } outer.platz = platz; if (mx) outer.max = mx; outer._setStatus("connected"); outer._res(outer); }
    function versuch() {
      var sess = MP.join(slotGameId(gameId, k), code, broker, k === 1 ? undefined : 9000); inner = sess;
      sess.onMessage(function (d) {
        if (inner !== sess) return;
        if (d && d.t === "__platz") { drin(k, d.max | 0); return; }
        if (ok) outer._emit(d);
      });
      function st(s) {
        if (inner !== sess || zu) return;
        if (s !== "connected" && alt) { clearTimeout(alt); alt = null; }
        if (s === "closed") {
          if (!ok && sess._voll && k < max - 1) { broker = sess._broker; k++; versuch(); return; }
          if (!ok && sess._nichtDa && (broker === 0 || broker === 1) && versuche < 5 && Date.now() < frist) {
            warten = setTimeout(versuch, Math.min(8000, 1500 * Math.pow(2, versuche++)));
            outer._setStatus("suche");
            return;
          }
          outer.ready.catch(function () {});
          outer.grund = sess._voll ? "Der Raum ist voll (" + max + " Spieler)." : sess.grund;
          if (sess._voll) outer._rej(new Error("Der Raum ist voll (" + max + " Spieler)."));
          else sess.ready.then(function () { outer._rej(new Error("Verbindung beendet")); }, outer._rej);
          outer._setStatus("closed");
        } else if (s === "connected") {
          if (ok && (FORCE_LOCAL || outer.max === 2)) outer._setStatus("connected");
          /* PeerJS öffnet auch bei belegten Plätzen den Kanal, um "__voll" zu senden.
             Erst "__platz" bestätigt die Aufnahme. Lokal werden belegte Plätze schon
             vor dem Öffnen abgewiesen. Nur Platz 1 kann ein alter Zweier-Host sein. */
          else if (k > 1 && FORCE_LOCAL) drin(k, max);
          else if (!alt) alt = setTimeout(function () {
            if (zu || inner !== sess || sess.status !== "connected" || outer.status === "connected") return;
            if (!ok && k === 1) drin(1, 2);
            else sess.close();
          }, 6000);
        } else if (s === "suche") { if (!ok) outer._setStatus("suche"); }
        else if (s === "lost") { if (ok) outer._setStatus("lost"); }
      }
      sess.onStatus(st);
      sess.ready.catch(function () {});
      if (sess.status === "closed") setTimeout(function () { st("closed"); }, 0);
    }
    outer.send = function (o) { if (inner && ok) inner.send(o); };
    outer.sendFast = function (o) { if (inner && ok) inner.sendFast(o); };
    outer.close = function () { zu = true; clearTimeout(warten); if (alt) clearTimeout(alt); if (inner) { try { inner.close(); } catch (e) {} } outer.ready.catch(function () {}); try { outer._rej(new Error("geschlossen")); } catch (e) {} outer._setStatus("closed"); };
    versuch();
    return outer;
  };
})();
