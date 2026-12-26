/* Prisma Rallye · Kampagne: Online-Raum für zwei bis vier, jeder am eigenen Gerät.
   Jedes Gerät rechnet nur das eigene Kart, der Gastgeber dazu die Gegner. Fremde Karts werden aus der letzten Meldung weitergerechnet.
   Ob ein Funkenball trifft, entscheidet immer das Gerät des Getroffenen. Verlässt jemand das Rennen, übernimmt ein Computerfahrer. */
(function (root) {
  "use strict";
  var R = root.RallyeKern, L = root.RallyeLaeufe, ST = root.RallyeStrecken, DT = R.DT, M = Math, MAX = 4, FARBE = ["#ffd84a", "#4fd8ff", "#a2ee4a", "#ff8fd0"], PUNKTE = [15, 12, 10, 8, 6, 4, 2, 1];
  var MELDET = /^(hopp|drift|stufe|turbo|pol|benutzt|schildweg|panzer|panzeraus|dreher|sturz|zurueck|trick|trickland|land|wand|runde|ziel|richtig|falsch|pad|rampe|wind|blitzstart|welle|kette|hupe|getroffen|cheflade|chefschlag|umpolen|ramme|ring|wappen|kombo)$/;
  function klemm(x, a, b) { return x < a ? a : x > b ? b : x; } function zahl(x) { return typeof x === "number" && isFinite(x); } function ganz(x, a, b) { return zahl(x) && x === M.floor(x) && x >= a && x <= b; } function r2(x) { return M.round(x * 100) / 100; } function r3(x) { return M.round(x * 1000) / 1000; }
  function text(x, v) { return typeof x === "string" && x.trim() ? x.replace(/[\u0000-\u001f<>]/g, "").trim().slice(0, 14) : v; }
  function kennung() { var k = ""; try { k = root.sessionStorage.getItem("pr_wer") || ""; } catch (e) {} if (!k) { k = M.random().toString(36).slice(2, 10) + Date.now().toString(36); try { root.sessionStorage.setItem("pr_wer", k); } catch (e) {} } return k; }
  function person(o, k) { o = o || {}; return { k: k, w: String(o.w || "").slice(0, 24), n: text(o.n, "Spieler"), a: ganz(o.a, 0, 3) ? o.a : 0, kart: R.KARTS[o.kart] ? o.kart : "funke", lack: root.RallyeLacke[o.lack] ? o.lack : "feuer", s: /^(funke|zucker|wald|frost|nacht|gold)$/.test(o.s) ? o.s : "funke", h: ganz(o.h, 0, 2) ? o.h : 1 }; }
  function wahl(o) { o = o || {}; var art = /^(rennen|chef|jagd|drift)$/.test(o.art) ? o.art : "rennen"; return { art: art, s: ST[o.s] && ST[o.s].punkte ? o.s : "bucht", w: ganz(o.w, 1, 6) ? o.w : 1, st: ganz(o.st, 0, 3) ? o.st : 1 }; }
  /* die Wahl als Lauf; gibt es ihn in der Kampagne, zählen dort auch die Missionen */
  function lauf(q) { if (q.art === "chef") return L.nach[q.w + "-6"]; var l = L.liste.filter(function (x) { return x.strecke === q.s && x.art === q.art && !x.spiegel; })[0]; return l || L.frei(q.s, false, q.art); }

  root.RallyeNetz = function (N) {
    var X = N.netz = { phase: "", code: "", fehler: "", leute: [], ich: kennung(), male: null, wahl: wahl({}), punkte: {}, FARBE: FARBE }, s = null, gast = false, rl = null, nr = 0, rtt = 0.08, pingT = 0, diff = 0, tick = 0, lage = "", verborgen = 0, offen = null;
    function M_() { return N.menue; } function male() { if (X.male) X.male(); } function ton(n) { if (root.RallyeKlang) root.RallyeKlang.spiel(n, { laut: 0.8 }); } function melde(a, b) { N.A.meldung(a, b || "", "zwei"); }
    X.aktiv = function () { return !!rl; }; X.gast = function () { return gast; }; X.chef = function () { return X.leute[0] ? X.leute[0].n : "Der Gastgeber"; }; X.lauf = function () { return rl; };
    function ichDaten() { var p = N.P.aktiv(); return { w: X.ich, n: p.name, a: p.art, kart: p.kart, lack: p.lack, s: p.anzug, h: N.P.G.einst.hilfe }; }

    /* ---------- Raum auf und zu ---------- */
    X.oeffne = function () { schluss(); gast = false; X.fehler = ""; X.punkte = {}; X.leute = [person(ichDaten(), 0)]; X.phase = "verbinde"; binde(root.MP.mehrHost(root.MP.host("rallye"), "rallye", MAX)); male(); };
    X.betrete = function (code, server) { code = String(code || "").toUpperCase().replace(/[^A-Z]/g, "").slice(0, 4); if (code.length < 4) { X.fehler = "Der Code hat vier Buchstaben."; male(); return; } schluss(); gast = true; X.fehler = ""; X.punkte = {}; X.leute = []; X.code = code; X.phase = "verbinde"; binde(root.MP.joinMehr("rallye", code, MAX, server === undefined || server === "" ? undefined : +server)); male(); };
    function binde(neu) {
      s = neu; s.onMessage(function (m) { if (s === neu && m && typeof m === "object") try { post(m); } catch (e) { if (root.console) root.console.warn("Prisma Rallye, Netz", m.t, e); } }); s.onStatus(function (z) { if (s === neu) status(z); });
      s.ready.then(function () { if (s !== neu) return; X.code = s.code || X.code; if (gast) s.send(hallo()); else if (X.phase === "verbinde") X.phase = "lobby"; male(); }, function (e) { if (s !== neu) return; ende(/voll/.test(e && e.message) ? "Der Raum ist voll. Es passen vier hinein." : gast ? "Kein Raum mit diesem Code. Stimmt er noch?" : "Der Raum liess sich nicht öffnen. Bist du online?"); });
      if (!gast && s.code) X.code = s.code;
    }
    function hallo() { var h = ichDaten(); h.t = "hallo"; h.nr = rl ? rl.nr : 0; return h; }
    function status(z) {
      X.sucht = z === "suche" ? "Ich suche den Raum. Der Gastgeber muss das Spiel offen haben." : "";
      var vor = lage; lage = z; if (!gast) { if ((z === "waiting" || z === "connected") && X.phase === "verbinde") { X.code = s.code; X.phase = "lobby"; } if (z === "closed") ende("Der Raum ist zu."); male(); return; }
      if (z === "lost") { if (rl) N.A.hinweis("Verbindung weg. Ich suche weiter …", 9); } else if (z === "connected") { if (vor === "lost") { if (rl) N.A.hinweis(""); s.send(hallo()); } } else if (z === "closed") ende(X.phase === "verbinde" ? X.fehler || s.grund || "Kein Raum mit diesem Code. Stimmt er noch?" : X.chef() + " hat den Raum geschlossen."); male();
    }
    function schluss() { var a = s; s = null; if (a) try { a.close(); } catch (e) {} X.phase = ""; X.code = ""; X.leute = []; lage = ""; offen = null; rtt = 0.08; diff = 0; }
    /* der Raum endet mitten im Rennen: allein zu Ende fahren, alle anderen lenkt jetzt der Computer */
    function ende(t) { var war = rl; schluss(); X.fehler = t; if (war) { allein(); melde("Raum zu Ende", t); if (M_().offen === "netzergebnis") M_().zeige("netzergebnis", {}, { ersetzt: 1 }); } male(); }
    function allein() { if (!rl) return; var z = N.spiel.z; if (z && rl.z === z) z.karts.forEach(function (k) { if (k.fern) uebernimm(k); }); rl.los = 1; rl.solo = 1; }
    function uebernimm(k) { k.fern = false; if (!k.ki) k.ki = { klug: 0.6, lage: 0, grund: 0.94, ersatz: 1 }; }
    X.gehen = function () { schluss(); rl = null; }; X.schliesse = function () { schluss(); rl = null; };

    /* ---------- Lobby ---------- */
    function sagRaum() { if (gast || !s) return; s.send({ t: "raum", l: X.leute, w: X.wahl, p: X.punkte }); male(); }
    X.nimm = function (o) { if (gast) return; X.wahl = wahl(Object.assign({}, X.wahl, o)); sagRaum(); };
    X.neuesKart = function () { if (X.phase !== "lobby") return; if (gast) { var h = ichDaten(); h.t = "wechsel"; s.send(h); } else { X.leute[0] = person(ichDaten(), 0); sagRaum(); } };
    X.los = function () {
      if (gast || X.phase !== "lobby" || X.leute.length < 2) return; var da = s.gaeste(), l = X.leute.filter(function (q) { return !q.k || da.indexOf(q.k) >= 0; }).map(function (q) { return person(q, q.k); }); if (l.length < 2) return;
      l.forEach(function (q, i) { while (l.some(function (o, j) { return j < i && o.n.toLowerCase() === q.n.toLowerCase(); })) q.n = q.n.slice(0, 12) + " " + (i + 1); }); zaehle(); var m = { t: "lauf", nr: ++nr, l: l, w: X.wahl, saat: 3 + M.floor(M.random() * 9000), p: X.punkte }; s.send(m); starte(m);
    };
    function starte(m) {
      var l = m.l.map(function (q) { return person(q, q.k | 0); }), q = wahl(m.w), eigen = -1, lf = lauf(q); l.forEach(function (o, i) { if (o.w === X.ich) eigen = i; }); if (eigen < 0 || l.length < 2) return; X.wahl = q; if (m.p && gast) X.punkte = punkte(m.p); X.phase = "rennen";
      rl = { nr: m.nr, team: l, eigen: eigen, l: lf, da: {}, los: 0, t: 0, warte: 0, meld: 0, z: null, pk: {}, weg: {}, voll: 0 }; diff = 0; N.menue.schauWeg();
      N.spiel.starte(lf, { stufe: q.st, saat: m.saat, danach: function () { N.menue.zeige("netzergebnis", {}); }, vor: richte, leute: l.map(function (o, i) { return { name: o.n, kart: o.kart, lack: o.lack, art: o.a, anzug: o.s, hilfe: o.h, ich: i === eigen ? 1 : 0, farbe: FARBE[i] }; }) });
    }
    /* das frische Rennen: wer rechnet was */
    function richte(z) { rl.z = z; rl.basis = z.karts.length - rl.team.length; rl.ich = rl.basis + rl.eigen; z.mein = rl.ich; z.nachZeit = true; z.nid = 1 + rl.eigen * 100000; z.karts.forEach(function (k, i) { k.fern = i < rl.basis ? gast : i !== rl.ich; }); rl.nid = z.nid; }
    function punkte(p) { var o = {}; Object.keys(p || {}).slice(0, 12).forEach(function (k) { if (ganz(p[k], 0, 1e5)) o[String(k).slice(0, 24)] = p[k]; }); return o; }
    /* Rangliste des Laufs, auf jedem Gerät gleich gerechnet */
    X.tabelle = function () {
      if (!rl || !rl.z) return []; var z = rl.z, a = rl.l.art, wert = function (k) { return a === "drift" ? k.punkte : a === "jagd" ? k.zahl.kr : 0; }; return z.karts.map(function (k, i) { var t = i >= rl.basis ? rl.team[i - rl.basis] : null, f = N.spiel.f[i]; return { i: i, k: k, name: f.name, art: f.bild.fahrer, anzug: f.bild.anzug, ich: i === rl.ich, mensch: !!t, w: t && t.w, farbe: t ? FARBE[i - rl.basis] : "", weg: t && rl.weg[i], wert: wert(k), fertig: k.fertig || (a === "jagd" && z.aus ? 1 : 0) }; })
        .sort(function (x, y) { return a === "drift" || a === "jagd" ? y.wert - x.wert || x.i - y.i : x.k.platz - y.k.platz; }).map(function (x, i) { x.platz = i + 1; x.p = PUNKTE[i] || 0; return x; });
    };
    X.fertig = function () { return X.tabelle().every(function (x) { return !x.mensch || x.weg || x.fertig; }); };
    function zaehle() { if (!rl || !rl.z || rl.gezaehlt || !rl.z.los) return; rl.gezaehlt = 1; X.tabelle().forEach(function (x) { if (x.mensch) X.punkte[x.w] = (X.punkte[x.w] || 0) + x.p; }); }
    X.stand = function () { var plus = {}; if (rl && !rl.gezaehlt) X.tabelle().forEach(function (x) { if (x.mensch) plus[x.w] = x.p; }); return (rl ? rl.team : X.leute).map(function (q, i) { return { n: q.n, farbe: FARBE[i], p: (X.punkte[q.w] || 0) + (plus[q.w] || 0) }; }).sort(function (a, b) { return b.p - a.p; }); };
    /* zurück in den Raum: der Gastgeber holt alle */
    X.zurueck = function () { if (!s) { rl = null; N.spiel.raus(); return; } if (!gast) { zaehle(); s.send({ t: "auf", p: X.punkte }); } raumAuf(); };
    function raumAuf() { zaehle(); rl = null; X.phase = "lobby"; if (N.F && N.F.an) N.F.ende(1); N.spiel.raus(function () { N.menue.stapelLeer(); N.menue.zeige("titel", {}, { still: 1 }); N.menue.zeige("raum", { drin: 1 }); if (!gast) sagRaum(); }); }

    /* ---------- Post ---------- */
    function post(m) {
      var k = m._von, q, i; if (gast) { postGast(m); return; }
      switch (m.t) {
        case "__da": return; case "__weg": X.leute = X.leute.filter(function (o) { return o.k !== k; }); if (rl) rl.team.forEach(function (o, i) { if (o.k === k && k) weg(i); }); sagRaum(); return;
        case "hallo": q = person(m, k); X.leute = X.leute.filter(function (o) { return o.k !== k && o.w !== q.w; }); if (X.leute.length < MAX) X.leute.push(q); ton("beitritt"); if (rl) { rl.team.forEach(function (o, i) { if (o.w === q.w) { o.k = k; if (m.nr === rl.nr) wieder(i); } }); if (m.nr !== rl.nr) melde(q.n + " ist da", "Fährt beim nächsten Rennen mit"); } sagRaum(); if (rl && m.nr !== rl.nr) s.sendAn(k, { t: "laeuft" }); return;
        case "wechsel": X.leute.forEach(function (o, i) { if (o.k === k) X.leute[i] = person(m, k); }); sagRaum(); return;
        case "p": s.sendFastAn(k, { t: "q", a: m.a }); return;
      }
      if (!rl || m.nr !== rl.nr) return; i = -1; rl.team.forEach(function (o, j) { if (o.k === k && k) i = j; }); if (i < 1) return; if (m.t === "bereit") { rl.da[i] = 1; pruefe(); return; }
      delete m._von; if (m.t === "h") s.sendFastAusser(k, m); else if (/^[eo]$/.test(m.t)) s.sendAusser(k, m); spielpost(m, i + rl.basis);
    }
    function postGast(m) {
      switch (m.t) {
        case "raum": if (!Array.isArray(m.l)) return; X.leute = m.l.slice(0, MAX).map(function (q) { return person(q, q && q.k | 0); }); X.wahl = wahl(m.w); if (!rl) X.punkte = punkte(m.p); if (X.phase === "verbinde") { X.phase = "lobby"; ton("beitritt"); } male(); return;
        case "laeuft": X.phase = "wartet"; male(); return; case "auf": X.punkte = punkte(m.p); if (rl) rl.gezaehlt = 1; offen = raumAuf; return;
        case "lauf": if (Array.isArray(m.l) && ganz(m.nr, 1, 1e6)) offen = function () { starte(m); }; return; case "q": if (zahl(m.a)) rtt += (klemm((performance.now() - m.a) / 1000, 0, 2) - rtt) * 0.3; return;
      }
      if (!rl || m.nr !== rl.nr) return; if (m.t === "los") { rl.los = 1; return; } if (m.t === "weg") { if (ganz(m.i, 0, 3) && m.i !== rl.eigen) { rl.weg[m.i + rl.basis] = 1; melde(rl.team[m.i].n + " ist weg", "Ein Computerfahrer übernimmt."); } return; } if (m.t === "wieder") { delete rl.weg[m.i + rl.basis]; return; } spielpost(m, -1);
    }
    function weg(i) { var j = i + rl.basis; if (rl.weg[j]) return; rl.weg[j] = 1; if (rl.z && rl.z.karts[j]) uebernimm(rl.z.karts[j]); s.send({ t: "weg", nr: rl.nr, i: i }); melde(rl.team[i].n + " ist weg", "Ein Computerfahrer übernimmt."); pruefe(); }
    function wieder(i) { var j = i + rl.basis, k = rl.z && rl.z.karts[j]; if (!rl.weg[j]) return; delete rl.weg[j]; if (k) { k.fern = true; if (k.ki && k.ki.ersatz) k.ki = undefined; } s.send({ t: "wieder", nr: rl.nr, i: i }); melde(rl.team[i].n + " ist wieder da"); }

    /* ---------- gemeinsam starten ---------- */
    /* Rundblick vorbei: warten, bis alle geladen haben. true = noch nicht */
    X.halt = function () { if (!rl || rl.los || rl.solo) return false; if (!rl.meld) { rl.meld = 1; if (gast) s.send({ t: "bereit", nr: rl.nr }); else { rl.da[0] = 1; pruefe(); } } if (rl.los) return false; if (!rl.warte && rl.t > 0.6) { rl.warte = 1; N.A.zeige(true); N.A.hinweis("Warte auf die anderen …", 30); } return true; };
    function pruefe() { if (gast || !rl || rl.los || !rl.da[0]) return; if (rl.t > 25 || rl.team.every(function (_, i) { return rl.da[i] || rl.weg[i + rl.basis]; })) { rl.los = 1; s.send({ t: "los", nr: rl.nr }); } }

    /* ---------- im Rennen ---------- */
    function packe(z, i) { var k = z.karts[i], f = (k.luft ? 1 : 0) | (k.pol ? 2 : 0) | (k.schild ? 4 : 0) | (k.unver > 0 ? 8 : 0) | (k.wiese ? 16 : 0) | (k.trick ? 32 : 0) | (k.magnet > 0 ? 64 : 0) | (k.hopp ? 128 : 0); return [i, r3(z.t), r2(k.s), r2(k.q), r2(k.z), r3(k.psi), r2(k.v), r2(k.lenk), f, k.drift, k.stufe, r2(k.turbo), r2(k.plus), r2(k.dreh), r2(k.fall), k.runde, k.kr, k.punkte, k.zahl.kr, k.chef ? k.chef.leben : 0, k.chef ? r2(k.chef.lade) : 0, r3(k.fertig), r2(k.vz)]; }
    function nehme(z, d, von) {
      if (!Array.isArray(d) || d.length < 23 || !d.every(zahl)) return; var k = z.karts[d[0]], p = rl.pk[d[0]]; if (!k || !k.fern || von >= 0 && d[0] !== von || p && p[1] >= d[1] && z.t > 0 && p[1] - d[1] < 5) return; rl.pk[d[0]] = d;
      k.pol = d[8] & 2 ? 1 : 0; k.schild = d[8] & 4 ? 1 : 0; k.unver = d[8] & 8 ? 0.3 : 0; k.wiese = !!(d[8] & 16); k.trick = d[8] & 32 ? 1 : 0; k.magnet = d[8] & 64 ? 0.3 : 0; k.hopp = d[8] & 128 ? 1 : 0; k.luft = !!(d[8] & 1); k.drift = klemm(M.round(d[9]), -1, 1); k.stufe = klemm(M.round(d[10]), 0, 3); k.turbo = klemm(d[11], 0, 3); k.plus = klemm(d[12], 1, 2); k.dreh = klemm(d[13], 0, 2); k.fall = klemm(d[14], 0, 2); k.runde = d[15]; k.kr = klemm(d[16], 0, 10); k.punkte = d[17]; k.zahl.kr = d[18]; if (k.chef) { k.chef.leben = klemm(M.round(d[19]), 0, 3); k.chef.lade = klemm(d[20], 0, 2); } if (d[21] > 0 && !k.fertig) { k.fertig = d[21]; k.ziel = ++z.platz; }
    }
    function spielpost(m, von) {
      var z = rl.z; if (!z) return; if (m.t === "h") { if (von < 0 && zahl(m.z)) uhr(z, m.z); if (Array.isArray(m.d)) m.d.slice(0, 9).forEach(function (d) { nehme(z, d, von); }); }
      else if (m.t === "e" && Array.isArray(m.l)) m.l.slice(0, 40).forEach(function (e) { if (Array.isArray(e) && MELDET.test(e[0]) && z.karts[e[1]] && z.karts[e[1]].fern && (von < 0 || e[1] === von)) rl.post = (rl.post || []).concat([{ a: e[0], i: e[1], x: e[2], g: e[3], fern: 1 }]); });
      else if (m.t === "o" && Array.isArray(m.l)) m.l.slice(0, 12).forEach(function (o) { if (!Array.isArray(o) || !o.every(zahl) || !z.karts[o[4]] || !z.karts[o[4]].fern) return; if (o[0]) z.fallen.push({ id: o[1], s: o[2], q: o[3], i: o[4], t: z.t }); else z.geschosse.push({ id: o[1], s: o[2], q: o[3], i: o[4], v: klemm(o[5], -20, 100), t: 0, ziel: o[6], art: o[7] ? 1 : 0 }); });
    }
    /* die Uhr des Gastgebers gilt */
    function uhr(z, t) { var a = t + rtt / 2 - z.t; if (z.t < -0.2 && M.abs(a) < 3 && t < -0.2) { if (M.abs(a) > 0.03) z.t += a * 0.5; diff = 0; } else diff += (a - diff) * 0.15; }
    X.tempo = function () { return rl && gast && s ? 1 + klemm(diff * 0.7, -0.1, 0.1) : 1; };

    /* nach jedem Schritt: Eigenes melden, Fremdes nachführen. Gibt die Ereignisse der anderen zurück */
    X.nach = function (z, ev) {
      if (!rl || rl.z !== z) return ev; var aus = [], i, k; if (s && !rl.solo) {
        var l = ev.filter(function (e) { return e.i >= 0 && !z.karts[e.i].fern && MELDET.test(e.a); }).map(function (e) { return [e.a, e.i, e.x === undefined ? 0 : e.x, e.g || 0]; }); if (l.length) s.send({ t: "e", nr: rl.nr, l: l });
        if (z.nid > rl.nid) { l = z.geschosse.filter(function (g) { return g.id >= rl.nid && g.id < z.nid; }).map(function (g) { return [0, g.id, r2(g.s), r2(g.q), g.i, r2(g.v), g.ziel, g.art ? 1 : 0]; }).concat(z.fallen.filter(function (g) { return g.id >= rl.nid && g.id < z.nid; }).map(function (g) { return [1, g.id, r2(g.s), r2(g.q), g.i]; })); rl.nid = z.nid; if (l.length) s.send({ t: "o", nr: rl.nr, l: l }); }
        if (++tick % 4 === 0) { l = []; z.karts.forEach(function (k, i) { if (!k.fern && (i === rl.ich || tick % 8 === 0 || k.chef)) l.push(packe(z, i)); }); var m = { t: "h", nr: rl.nr, d: l }; if (!gast) m.z = r3(z.t); s.sendFast(m); }
      }
      for (i = 0; i < z.karts.length; i++) { k = z.karts[i]; if (k.fern) { folge(z, k, rl.pk[i]); sammle(z, k, aus); } }
      (rl.post || []).forEach(function (e) { wirke(z, e, aus); }); rl.post = null; return ev.concat(aus);
    };
    function folge(z, k, p) {
      if (!p) return; var a = klemm(z.t - p[1], 0, 0.6), v = p[6], f = z.t < 0 ? 0 : 1, zs = p[2] + v * M.cos(p[5]) * a * f, zq = p[3] + v * M.sin(p[5]) * M.min(a, 0.14) * f, x; k.v += (v - k.v) * 0.25; k.s += k.v * M.cos(k.psi) * DT * f; x = zs - k.s; k.s = M.abs(x) > 16 ? zs : k.s + x * 0.12; x = zq - k.q; k.q = M.abs(x) > 9 ? zq : k.q + x * 0.16; k.psi += (p[5] - k.psi) * 0.22; k.lenk += (p[7] - k.lenk) * 0.25;
      x = p[8] & 1 ? M.max(0, p[4] + p[22] * a - 17 * a * a) : k.fall > 0 ? p[4] - 14 * a : 0; k.z += (x - k.z) * 0.35; if (M.abs(k.z) < 0.02 && !(p[8] & 1)) k.z = 0;
    }
    /* was andere einsammeln, sieht jedes Gerät selbst */
    function sammle(z, k, aus) { if (k.fall > 0) return; var f = z.S.fach[M.floor(z.S.mod(k.s) / 24)], j, o; if (f) for (j = 0; j < f.length; j++) { o = f[j]; if (o.a !== "kiste" && o.a !== "kristall" || z.weg[o.id] > z.t || !R.drin(z.S, o, k.s, 1.4)) continue; if (M.abs(k.q - o.q) < (o.a === "kristall" ? k.magnet > 0 ? 7 : 1.9 : 2)) { z.weg[o.id] = z.t + (o.a === "kiste" ? 2.2 : z.art === "jagd" ? 1e9 : 12); aus.push({ a: o.a, i: k.i, x: o.a === "kiste" ? null : o.id }); } } }
    function wirke(z, e, aus) {
      var k = z.karts[e.i], n = z.e.length; switch (e.a) {
        case "getroffen": z.geschosse = z.geschosse.filter(function (g) { return g.id !== e.g; }); z.fallen = z.fallen.filter(function (g) { return g.id !== e.g; }); if (e.x === rl.ich) { z.karts[rl.ich].zahl.treff++; R.kombo(z, z.karts[rl.ich], "treffer"); } break;
        case "welle": z.karts.forEach(function (a) { if (!a.fern && M.abs(a.s - k.s) < (k.chef ? 17 : 22) && R.prall(z, a, 0.7)) { z.e.push({ a: "getroffen", i: a.i, x: k.i, g: 0 }); } }); break;
        case "kette": z.karts.forEach(function (a) { if (!a.fern && a !== k && a.s > k.s && a.s - k.s < 46 && R.prall(z, a, 0.65)) { z.e.push({ a: "getroffen", i: a.i, x: k.i, g: 0 }); } }); break;
        case "umpolen": z.karts.forEach(function (a) { if (!a.ki && !a.fern && a.schild <= 0) { a.pol = 1 - a.pol; a.polT = 0.4; aus.push({ a: "umpol", i: a.i, x: a.pol }); } }); return;
        case "ramme": var c = z.karts[e.x]; if (c && c.chef && !c.fern && R.prall(z, c, 0.6)) z.e.push({ a: "getroffen", i: c.i, x: k.i, g: 0 }); return;
        case "ziel": case "runde": break;
      }
      aus.push(e); if (z.e.length > n) { var neu = z.e.slice(n); neu.forEach(function (q) { aus.push(q); }); if (s) s.send({ t: "e", nr: rl.nr, l: neu.filter(function (q) { return MELDET.test(q.a); }).map(function (q) { return [q.a, q.i, q.x === undefined ? 0 : q.x, q.g || 0]; }) }); }
    }
    X.tick = function (dt) { if (offen && N.spiel.lage !== "laden") { var f = offen; offen = null; f(); } if (rl && !rl.los) { rl.t += dt; pruefe(); } if (s && gast && (pingT -= dt) <= 0) { pingT = 1; s.sendFast({ t: "p", a: performance.now() }); } if (rl && N.menue.offen === "netzergebnis" && X.male && (rl.mal = (rl.mal || 0) + dt) > 0.4) { rl.mal = 0; X.male(); } };
    /* Reiter im Hintergrund: der Browser malt nicht mehr, das Rennen läuft trotzdem weiter */
    setInterval(function () { var t = performance.now(); if (!document.hidden || !s) { verborgen = t; return; } var d = M.min(3, (t - verborgen) / 1000); verborgen = t; while (d > 0) { X.tick(0.1); if (!(N.F && N.F.an)) N.spiel.bild(M.min(0.1, d)); d -= 0.1; } }, 250);
    X.zustand = function () { return { rl: rl, gast: gast, rtt: rtt, diff: diff, s: s }; };
    /* Wer von der Spieleseite kommt, hat dort schon Name und Figur gewählt: nicht noch einmal fragen. */ function vonSpieleseite() { try { var g = JSON.parse(localStorage.getItem("abanProfile")), p = g.liste.filter(function (x) { return x.id === g.aktiv; })[0]; if (p && p.name) N.P.anlegen(String(p.name).slice(0, 14), Math.max(0, Math.min(3, Math.floor(p.bild / 6) || 0))); } catch (e) {} }
    N.nachOeffnen = function () { var c = N.frage.raum, auf = /^[A-HJ-NP-Z]{4}$/.test(N.frage.gastgeber || ""); if (!c && !auf) return; X.einladung = auf ? { auf: 1 } : { code: c, server: N.frage.server }; if (!N.P.aktiv()) vonSpieleseite(); if (N.P.aktiv()) N.menue.zeige("raum", {}); else N.menue.zeige("neu", { danach: "raum" }); };
    blaetter(N, X); return X;
  };

  /* ---------- Blätter: Raum, Streckenwahl, Ergebnis ---------- */
  function blaetter(N, X) {
    var m = N.menue, d = document, E = m.E, knopf = m.knopf, esc = m.esc, ARTEN = [["rennen", "Rennen"], ["chef", "Endgegner"], ["jagd", "Kristalle"], ["drift", "Driften"]], WAS = { rennen: "Acht Karts, drei Runden", chef: "Knackt zusammen die Panzer", jagd: "Wer sammelt mehr?", drift: "Wer driftet schöner?" };
    function was(q) { return q.art === "chef" ? L.GEBIETE[q.w - 1].chef : ST[q.s].name; } function artname(q) { return ARTEN.filter(function (a) { return a[0] === q.art; })[0][1]; }
    function link() { var z = X.zustand().s; return root.location.origin + root.location.pathname + "?raum=" + X.code + (z && z._broker !== undefined && z._broker !== null ? "&server=" + z._broker : ""); }
    m.blatt("raum", function (e, q) {
      m.seite = 1; m.kopf(e, "Zusammen", "Zwei bis vier, jeder am eigenen Gerät."); var li = E("div", "r-raumteil", "", e), stand = "", reihe = "";
      function buehne() { var p = N.P.aktiv(), l = X.leute.length ? X.leute.map(function (o) { return { kart: o.kart, lack: o.lack, art: o.a, anzug: o.s }; }) : [p], k = JSON.stringify(l) + X.wahl.s; if (k === reihe) return; reihe = k; m.schau(X.wahl.art === "chef" ? L.nach[X.wahl.w + "-6"].strecke : X.wahl.s, "kart", l); }
      function male() {
        if (!N.P.aktiv()) return; buehne(); var neu = JSON.stringify([X.phase, X.code, X.leute, X.fehler, X.sucht, X.wahl, X.punkte]); if (neu === stand) return; var ohne = !stand; stand = neu; li.innerHTML = "";
        if (X.phase === "lobby") {
          var host = !X.gast(), l = E("ul", "r-leute", "", li), st = {}; X.stand().forEach(function (o) { st[o.n] = o.p; }); E("p", "r-raumcode", "<small>Code</small>" + X.code.split("").map(function (c) { return "<i>" + esc(c) + "</i>"; }).join(""), li); li.insertBefore(li.lastChild, l);
          for (var i = 0; i < 4; i++) { var o = X.leute[i], z = E("li", o ? "da" : "", o ? m.gesicht(o.a, o.s) + "<b>" + esc(o.n) + (o.w === X.ich ? " <small>du</small>" : "") + "</b>" + (X.punkte[o.w] ? "<em>" + X.punkte[o.w] + "</em>" : "") : "<b>Frei</b>", l); z.style.setProperty("--f", X.FARBE[i]); }
          var r = E("div", "stapel", "", li), hin = E("p", "hinweis", "", li), voll = X.leute.length > 3, u; hin.setAttribute("role", "status");
          if (host) { var los = knopf(r, { t: "Los geht's", s: was(X.wahl) + ", " + artname(X.wahl), z: "spiel", k: "gross", f: function () { X.los(); } }); los.disabled = X.leute.length < 2; u = E("div", "haelfte", "", r); knopf(u, { t: "Strecke", z: "karte", k: "blau", f: function () { m.zeige("raumwahl", {}); } }); knopf(u, { t: "Einladen", z: "teilen", k: voll ? "matt" : "", f: function () { teile(hin); } }); hin.textContent = X.leute.length < 2 ? "Schick den Code. Drei Plätze sind frei." : voll ? "Alle vier sind da." : 4 - X.leute.length === 1 ? "Noch ein Platz frei." : "Noch zwei Plätze frei."; (los.disabled ? u.lastChild : los).focus({ preventScroll: true }); }
          else hin.innerHTML = "<b>" + esc(was(X.wahl)) + "</b>, " + artname(X.wahl) + ". " + esc(X.chef()) + " startet."; u = E("div", "haelfte", "", r); knopf(u, { t: "Garage", z: "hemd", k: "matt", f: function () { m.zeige("garage", {}); } }); if (host) knopf(u, { t: "QR-Code", z: "zwei", k: "matt", f: qr }); else knopf(u, { t: "Verlassen", z: "haus", k: "matt", f: function () { m.zurueck(); } });
        } else if (X.phase === "verbinde" || X.phase === "wartet") E("p", "r-gross", X.phase === "verbinde" ? (X.sucht || "Verbinde …") : "Das Rennen läuft noch. Beim nächsten fährst du mit.", li).setAttribute("role", "status");
        else { r = E("div", "stapel", "", li); knopf(r, { t: "Raum öffnen", s: "Du bekommst einen Code zum Weitergeben", z: "plus", k: "gross", fokus: 1, f: function () { X.oeffne(); } }); var f = E("form", "r-beitritt", '<input type="text" maxlength="4" autocomplete="off" autocapitalize="characters" spellcheck="false" enterkeyhint="go" aria-label="Code aus vier Buchstaben" placeholder="ABCD">', li), i2 = f.firstChild, b = knopf(f, { t: "Beitreten", z: "rechts", k: "blau" }); b.type = "submit"; i2.addEventListener("input", function () { i2.value = i2.value.toUpperCase().replace(/[^A-Z]/g, ""); }); f.addEventListener("submit", function (x) { x.preventDefault(); X.betrete(i2.value); }); if (X.fehler) E("p", "hinweis r-fehler", esc(X.fehler), li).setAttribute("role", "alert"); E("ul", "r-was", ARTEN.map(function (a) { return "<li><b>" + a[1] + "</b><span>" + WAS[a[0]] + "</span></li>"; }).join(""), li); if (!ohne) r.firstChild.focus({ preventScroll: true }); }
      }
      function teile(h) { var t = "Fahr mit mir Prisma Rallye. Der Raum heisst " + X.code + ".", u = link(); if (navigator.share && /Mobi|Android|iPhone|iPad/.test(navigator.userAgent)) navigator.share({ text: t, url: u }).catch(function () {}); else (navigator.clipboard ? navigator.clipboard.writeText(t + " " + u) : Promise.reject()).then(function () { h.textContent = "Der Link ist kopiert. Schick ihn deinen Leuten."; }, function () { h.textContent = u; }); }
      function qr() { function zeig() { if (typeof root.qrcode !== "function" || e.querySelector(".r-qr")) return; var k = E("button", "r-qr", "", e), c = E("canvas", "", "", k), g = root.qrcode(0, "Q"), n, a, b, x; k.type = "button"; k.setAttribute("aria-label", "QR-Code schliessen"); g.addData(link(), "Byte"); g.make(); n = g.getModuleCount(); c.width = c.height = (n + 8) * 6; x = c.getContext("2d"); x.fillStyle = "#fff"; x.fillRect(0, 0, c.width, c.height); x.fillStyle = "#170d2b"; for (a = 0; a < n; a++) for (b = 0; b < n; b++) if (g.isDark(a, b)) x.fillRect((b + 4) * 6, (a + 4) * 6, 6, 6); E("span", "", "Mit der Handykamera scannen", k); k.addEventListener("click", function () { k.remove(); }); k.focus(); } if (root.qrcode) zeig(); else { var c = d.createElement("script"); c.src = "/js/vendor/qrcode-generator.js"; c.onload = zeig; d.head.appendChild(c); } }
      if (X.einladung) { var c = X.einladung; X.einladung = null; if (c.auf) X.oeffne(); else X.betrete(c.code, c.server); } else if (X.phase === "lobby") X.neuesKart(); else if (!X.phase && !q.drin) X.fehler = ""; X.male = male; male();
      return { zu: function () { if (X.male === male) X.male = null; }, zurueck: function () { var z = e.querySelector(".r-qr"); if (z) { z.remove(); return true; } if (X.phase === "lobby" && X.leute.length > 1) { m.frage("Raum verlassen?", "Verlassen", function () { X.schliesse(); m.stapelLeer(); m.zeige("titel", {}, { ersetzt: 1 }); }); return true; } X.schliesse(); return false; } };
    });
    m.blatt("raumwahl", function (e) {
      var q = X.wahl, p = N.P.aktiv(); m.schau(q.art === "chef" ? L.nach[q.w + "-6"].strecke : q.s, "flug"); m.kopf(e, "Strecke", WAS[q.art]); m.teilung(e, ARTEN, q.art, "Art", function (v) { X.nimm({ art: v }); m.neuMalen({}); }); var r = E("div", "rolle r-strecken", "", e);
      function wahl(name, klein, farbe, an, off, f) { var b = E("button", (an ? "an" : "") + (off ? "" : " zu"), (off ? "" : m.Z("schloss")) + "<b>" + name + "</b><small>" + klein + "</small>", r); b.type = "button"; b.disabled = !off; b.style.setProperty("--f", farbe); b.addEventListener("click", function () { f(); m.neuMalen({}); }); }
      if (q.art === "chef") L.GEBIETE.forEach(function (g) { wahl(g.chef, g.name, g.farbe, q.w === g.nr, N.P.gebiet(g.nr, p), function () { X.nimm({ w: g.nr }); }); }); else Object.keys(ST).filter(function (n) { return ST[n] && ST[n].punkte; }).sort(function (a, b) { return ST[a].welt - ST[b].welt; }).forEach(function (n) { var g = L.GEBIETE[ST[n].welt - 1]; wahl(ST[n].name, g.name, g.farbe, q.s === n, N.P.gebiet(ST[n].welt, p), function () { X.nimm({ s: n }); }); });
      if (/rennen|chef/.test(q.art)) m.teilung(e, [[0, "Leicht"], [1, "Mittel"], [2, "Schwer"], [3, "Alptraum"]], q.st, "Stärke der Gegner", function (v) { X.nimm({ st: v }); }); knopf(e, { t: "Fertig", z: "haken", k: "gross", f: function () { m.zurueck(); } });
    });
    m.blatt("netzergebnis", function (e) {
      m.platz(1); var l = N.spiel.lauf, art = l.art; e.style.setProperty("--f", L.GEBIETE[l.welt - 1].farbe); var t = E("div", "e-titel", '<p>' + esc(l.name) + '</p><h2 id="blattname"></h2>', e), ol = E("ol", "r-tabelle", "", e), st = E("p", "r-stand", "", e), r = E("div", "stapel", "", e), alt = "", kn = "";
      function male() {
        var x = X.tabelle(), da = X.fertig(), ich = x.filter(function (o) { return o.ich; })[0], neu = JSON.stringify(x.map(function (o) { return [o.i, o.fertig, o.wert, o.weg]; })) + da; if (!ich) return;
        if (neu !== alt) { var erst = !alt; alt = neu; t.lastChild.textContent = art === "chef" && x.some(function (o) { return o.mensch && o.platz < 9 && !x.some(function (c) { return c.k.chef && c.platz < o.platz; }); }) ? L.GEBIETE[l.welt - 1].chef + " besiegt!" : ich.platz === 1 ? "Gewonnen!" : ich.platz + ". Platz"; ol.className = "r-tabelle" + (erst ? "" : " still"); ol.innerHTML = ""; x.forEach(function (o, i) { var li = E("li", o.ich ? "an" : o.mensch ? "mensch" : "", "<b>" + o.platz + "</b>" + m.gesicht(o.art, o.anzug) + "<span>" + esc(o.name) + "</span><small>" + (o.mensch ? "+" + o.p : "") + "</small><em>" + (art === "drift" || art === "jagd" ? o.wert : o.k.fertig ? L.uhr(o.k.fertig) : "fährt noch") + "</em>", ol); li.style.setProperty("--i", i); if (o.farbe) li.style.setProperty("--f", o.farbe); }); st.innerHTML = "<small>Im Raum</small>" + X.stand().map(function (o) { return '<span style="--f:' + o.farbe + '">' + esc(o.n) + " <b>" + o.p + "</b></span>"; }).join(""); }
        var k = (X.zustand().s ? X.gast() ? "gast" : "host" : "allein") + da; if (k === kn) return; kn = k; r.innerHTML = ""; if (!X.zustand().s) knopf(r, { t: "Zur Karte", z: "karte", k: "gross", fokus: 1, f: function () { X.schliesse(); N.spiel.raus(); } }).focus(); else if (X.gast()) { E("p", "hinweis", esc(X.chef()) + " wählt das nächste Rennen.", r); knopf(r, { t: "Raum verlassen", z: "haus", k: "matt", f: function () { X.schliesse(); N.spiel.raus(); } }); } else { knopf(r, { t: "Nächstes Rennen", s: da ? "Alle zurück in den Raum" : "Es fahren noch nicht alle ins Ziel", z: "spiel", k: da ? "gross" : "", fokus: 1, f: function () { X.zurueck(); } }).focus(); }
      }
      X.male = male; male(); return { zu: function () { if (X.male === male) X.male = null; }, zurueck: function () { return true; } };
    });
  }
})(window);
