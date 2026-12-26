/* Nexus-Wacht · Kampagne: Online-Raum für zwei bis vier, jeder am eigenen Gerät.
   Der Gastgeber rechnet Wellen, Gegner, Türme und den Reaktor. Jedes Gerät rechnet seinen eigenen Helden: Laufen, Schiessen, Einstecken.
   Treffer meldet das Gerät des Schützen, abgezogen werden sie beim Gastgeber. Geht jemand, spielt ein Testspieler für ihn weiter. */
(function (root) {
  "use strict";
  var R = root.WachtKern, L = root.WachtEinsaetze, DT = R.DT, M = Math, MAX = 4, FARBE = ["#ffd84a", "#4fd8ff", "#a2ee4a", "#ff8fd0"], TL = R.TURMLISTE, GL = Object.keys(R.GEGNER);
  var HOST = /^(da|schildab|tot|team|wunschok|cheftot|nesttot|saeule|bauautsch|bauweg|verloren|gewonnen|zelleda|gebaut|ausgebaut|verkauft|arm|welle|frueh|welleweg|zelle|abgabe|brut|kernpuls|rang|matt|krach|grab|auftauch|speit|ruft|holtaus|schildhoch|phase|wirft|heil)$/, EIGEN = /^(schuss|rolle|kraft|autsch|um|auf|karte|gruss|ping|wunsch)$/; /* v2: ping|wunsch laufen wie gruss von Gast zu Gastgeber und weiter */
  function klemm(x, a, b) { return x < a ? a : x > b ? b : x; } function zahl(x) { return typeof x === "number" && isFinite(x); } function ganz(x, a, b) { return zahl(x) && x === M.floor(x) && x >= a && x <= b; } function r1(x) { return M.round(x * 10) / 10; } function r2(x) { return M.round(x * 100) / 100; } function winkel(w) { while (w > M.PI) w -= 2 * M.PI; while (w < -M.PI) w += 2 * M.PI; return w; }
  function text(x, v) { return typeof x === "string" && x.trim() ? x.replace(/[\u0000-\u001f<>]/g, "").trim().slice(0, 14) : v; }
  function kennung() { var k = ""; try { k = root.sessionStorage.getItem("nw_wer") || ""; } catch (e) {} if (!k) { k = M.random().toString(36).slice(2, 10) + Date.now().toString(36); try { root.sessionStorage.setItem("nw_wer", k); } catch (e) {} } return k; }
  function person(o, k) { o = o || {}; var plus = {}; Object.keys(root.WachtProfil.PLUS).forEach(function (n) { plus[n] = o.plus && ganz(o.plus[n], 0, 5) ? o.plus[n] : 0; }); return { k: k, w: String(o.w || "").slice(0, 24), n: text(o.n, "Spieler"), a: ganz(o.a, 0, 3) ? o.a : 0, s: /^(funke|zucker|wald|frost|nacht|gold)$/.test(o.s) ? o.s : "funke", f: R.WAFFEN[o.f] ? o.f : "funke", plus: plus }; }
  function einsatz(id, tag) { return id === "tag" ? L.tag(/^\d{4}-\d\d-\d\d$/.test(tag) ? tag : "2026-01-01") : /^endlos[1-6]$/.test(id) ? L.endlos(+id.slice(6)) : L.nach[id] || L.nach["1-1"]; }
  function wahl(o) { o = o || {}; return { id: typeof o.id === "string" && (o.id === "tag" || /^endlos[1-6]$/.test(o.id) || L.nach[o.id]) ? o.id : "1-1", st: ganz(o.st, 0, 2) ? o.st : 1, tag: typeof o.tag === "string" ? o.tag.slice(0, 10) : "" }; }

  root.WachtNetz = function (N) {
    var X = N.netz = { phase: "", code: "", fehler: "", leute: [], ich: kennung(), male: null, wahl: wahl({}), FARBE: FARBE }, s = null, gast = false, rl = null, nr = 0, rtt = 0.08, pingT = 0, lage = "", verborgen = 0, offen = null, grussT = 0;
    function male() { if (X.male) X.male(); } function ton(n) { if (root.WachtKlang) root.WachtKlang.spiel(n, { laut: 0.8 }); } function melde(a, b) { N.A.meldung(a, b || "", "zwei"); }
    X.aktiv = function () { return !!rl; }; X.gast = function () { return gast && !!s; }; X.chef = function () { return X.leute[0] ? X.leute[0].n : "Der Gastgeber"; }; X.lauf = function () { return rl; }; X.einsatz = function () { return einsatz(X.wahl.id, X.wahl.tag); }; X.tempo = function () { return 1; };
    function ichDaten() { var p = N.P.aktiv(); return { w: X.ich, n: p.name, a: p.art, s: p.anzug, f: p.waffe, plus: p.plus }; }

    /* ---------- Raum auf und zu ---------- */
    X.oeffne = function () { var p = N.P.aktiv(); schluss(); gast = false; X.fehler = ""; X.leute = [person(ichDaten(), 0)]; X.wahl = wahl({ id: X.gewaehlt || N.P.weiter(p), st: p.stufe, tag: N.heute() }); X.phase = "verbinde"; binde(root.MP.mehrHost(root.MP.host("wacht"), "wacht", MAX)); male(); };
    X.betrete = function (code, server) { code = String(code || "").toUpperCase().replace(/[^A-Z]/g, "").slice(0, 4); if (code.length < 4) { X.fehler = "Der Code hat vier Buchstaben."; male(); return; } schluss(); gast = true; X.fehler = ""; X.leute = []; X.code = code; X.phase = "verbinde"; binde(root.MP.joinMehr("wacht", code, MAX, server === undefined || server === "" ? undefined : +server)); male(); };
    function binde(neu) {
      s = neu; s.onMessage(function (m) { if (s === neu && m && typeof m === "object") try { post(m); } catch (e) { if (root.console) root.console.warn("Nexus-Wacht, Netz", m.t, e); } }); s.onStatus(function (z) { if (s === neu) status(z); });
      s.ready.then(function () { if (s !== neu) return; X.code = s.code || X.code; if (gast) s.send(hallo()); else if (X.phase === "verbinde") X.phase = "lobby"; male(); }, function (e) { if (s !== neu) return; ende(/voll/.test(e && e.message) ? "Der Raum ist voll. Es passen vier hinein." : gast ? "Kein Raum mit diesem Code. Stimmt er noch?" : "Der Raum liess sich nicht öffnen. Bist du online?"); });
      if (!gast && s.code) X.code = s.code;
    }
    function hallo() { var h = ichDaten(); h.t = "hallo"; h.nr = rl ? rl.nr : 0; return h; }
    function status(z) {
      X.sucht = z === "suche" ? "Ich suche den Raum. Der Gastgeber muss das Spiel offen haben." : "";
      var vor = lage; lage = z; if (!gast) { if ((z === "waiting" || z === "connected") && X.phase === "verbinde") { X.code = s.code; X.phase = "lobby"; } if (z === "closed") ende("Der Raum ist zu."); male(); return; }
      if (z === "lost") { if (rl) N.A.hinweis("Verbindung weg. Ich suche weiter …", 9); } else if (z === "connected") { if (vor === "lost") { if (rl) N.A.hinweis(""); s.send(hallo()); } } else if (z === "closed") ende(X.phase === "verbinde" ? X.fehler || s.grund || "Kein Raum mit diesem Code. Stimmt er noch?" : X.chef() + " hat den Raum geschlossen."); male();
    }
    function schluss() { var a = s; s = null; if (a) try { a.close(); } catch (e) {} X.phase = ""; X.code = ""; X.leute = []; lage = ""; offen = null; rtt = 0.08; }
    /* der Raum endet mitten im Einsatz: allein weiter, für die anderen spielen Testspieler */
    function ende(t) { var war = rl; schluss(); X.fehler = t; if (war) { allein(); melde("Raum zu Ende", t); if (N.menue.offen === "netzergebnis") N.menue.neuMalen({}); } male(); }
    function allein() {
      if (!rl) return; rl.solo = rl.los = 1; var z = rl.z, c; if (!z || N.spiel.z !== z) return; z.helden.forEach(function (h, i) { if (h.fern) uebernimm(i); }); z.gast = false; z.biss = null; z.nr += 5e6; z.ruf = []; z.gegner.forEach(function (g) { g.an = 1; g.lade = 1; }); c = z.chef;
      if (c) { c.an = 3; if (c.chef.akt === "schild" && !z.pylone) c.chef.panzer = 0; c.chef.akt = null; if (z.pylone) { z.pylone = null; c.chef.panzer = 0; } c.unter = 0; c.chef.folge = 0; }
    }
    function uebernimm(i) { var h = rl.z && rl.z.helden[i]; if (!h) return; h.fern = false; if (h.hp <= 0) h.um = 3; rl.bot[i] = root.WachtHelfer(i, { klug: 0.75, bau: false }); }
    X.gehen = X.schliesse = function () { schluss(); rl = null; };

    /* ---------- Lobby ---------- */
    function sagRaum() { if (gast || !s) return; s.send({ t: "raum", l: X.leute, w: X.wahl }); male(); }
    X.nimm = function (o) { if (gast) return; X.wahl = wahl(Object.assign({}, X.wahl, o)); X.gewaehlt = X.wahl.id; sagRaum(); };
    X.neueSachen = function () { if (X.phase !== "lobby") return; if (gast) { var h = ichDaten(); h.t = "wechsel"; s.send(h); } else { X.leute[0] = person(ichDaten(), 0); sagRaum(); } };
    /* o.stand: ab einem Speicherpunkt weiter */
    X.los = function (o) {
      o = o || {}; if (gast || !s || rl && N.spiel.lage !== "ergebnis") return; var da = s.gaeste(), l = X.leute.filter(function (q) { return !q.k || da.indexOf(q.k) >= 0; }).map(function (q) { return person(q, q.k); }); if (l.length < 2) return; l.forEach(function (q, i) { while (l.some(function (a, j) { return j < i && a.n.toLowerCase() === q.n.toLowerCase(); })) q.n = q.n.slice(0, 12) + " " + (i + 1); });
      var e = X.einsatz(), f = "", w = e.welt; if (!o.stand && L.nach[e.id]) f = e.id === "1-1" ? "vorspann" : e.art === "chef" ? "chef" + w : e.nr === 1 && w > 1 ? "gebiet" + w : ""; if (f && N.F.sah(f)) f = ""; if (!o.stand) N.P.halte(e, null); var m = { t: "lauf", nr: ++nr, l: l, w: X.wahl, saat: 3 + M.floor(M.random() * 9000), stand: o.stand || null, film: f }; s.send(m); starte(m);
    };
    function starte(m) {
      var l = m.l.slice(0, MAX).map(function (q) { return person(q, q && q.k | 0); }), q = wahl(m.w), eigen = -1, lf = einsatz(q.id, q.tag); l.forEach(function (o, i) { if (o.w === X.ich) eigen = i; }); if (eigen < 0 || l.length < 2) return; X.wahl = q; X.phase = "spiel";
      rl = { nr: m.nr, team: l, eigen: eigen, l: lf, da: {}, los: 0, t: 0, warte: 0, meld: 0, z: null, pk: [], weg: {}, bot: {}, hieb: [], aus: [], tote: {}, post: [], n: 0, z0: -1, letzt: 0, biss: {}, bau: {}, pose: {}, film: m.film ? 1 : 0 }; N.menue.schauWeg(); if (N.F.an) N.F.ende(1);
      function los() { if (!rl || rl.nr !== m.nr) return; N.spiel.starte(lf, { stufe: q.st, saat: m.saat, stand: m.stand || null, ohneFlug: !!m.film && lf.art === "chef", danach: danach, vor: richte, leute: l.map(function (o, i) { return { name: o.n, art: o.a, anzug: o.s, waffe: o.f, plus: o.plus, ich: i === eigen ? 1 : 0, farbe: FARBE[i] }; }) }); }
      if (m.film && N.F.LISTE.some(function (f) { return f[0] === m.film; })) N.F.spiele(m.film, function () { N.F.merke(m.film); los(); }, null, L.GEBIETE[lf.welt - 1].farbe); else los();
    }
    function danach(e, r) { if (!rl) { N.menue.zeige("ergebnis", { l: N.spiel.lauf, e: e, r: r }); return; } rl.e = e; rl.r = r; function auf() { N.menue.zeige("netzergebnis", {}); } if (N.filmNach(rl.l, e, r, auf)) return; auf(); }
    /* der frische Einsatz: wer rechnet was */
    function richte(z) {
      rl.z = z; z.gast = gast && !rl.solo; z.nr = 1 + rl.eigen * 1e6; z.helden.forEach(function (h, i) { h.fern = i !== rl.eigen; }); rl.nr0 = z.nr; if (rl.solo) { allein(); return; }
      z.meld = function (g, d, wer, o) { rl.hieb.push([g.nr, r1(d), wer, r2(o.w || 0), r1(o.stoss || 0), r2(o.brems || 0), r1(o.bremsT || 0), o.brand || 0, (o.durch ? 1 : 0) | (o.krit ? 2 : 0)]); };
      z.bau = function (i, art, wer) { if (s) s.send({ t: "b", nr: rl.nr, i: i, a: art }); };
      z.biss = gast ? null : function (h, d, w) { var t = rl.team[h.i]; if (rl.weg[h.i] || rl.biss[h.i] > z.t) return; rl.biss[h.i] = z.t + 0.3; if (s && t) s.sendAn(t.k, { t: "au", nr: rl.nr, d: r1(d), w: r2(w || 0) }); };
    }
    X.ein = function (ein, z) { if (!rl || rl.z !== z) return; for (var i in rl.bot) if (!z.helden[i].fern) ein[i] = rl.bot[i].tick(z); };
    /* zurück in den Raum: der Gastgeber holt alle */
    X.zurueck = function () { if (!s) { rl = null; N.spiel.raus(); return; } if (!gast) s.send({ t: "auf" }); raumAuf(); };
    function raumAuf() { rl = null; X.phase = "lobby"; if (N.F && N.F.an) N.F.ende(1); N.spiel.raus(function () { N.menue.stapelLeer(); N.menue.zeige("titel", {}, { still: 1 }); N.menue.zeige("raum", { drin: 1 }); if (!gast) sagRaum(); }); }

    /* ---------- Post ---------- */
    function post(m) {
      var k = m._von, q, i; if (gast) { postGast(m); return; }
      switch (m.t) {
        case "__da": return; case "__weg": X.leute = X.leute.filter(function (o) { return o.k !== k; }); if (rl) rl.team.forEach(function (o, i) { if (o.k === k && k) weg(i); }); sagRaum(); return;
        case "hallo": q = person(m, k); X.leute = X.leute.filter(function (o) { return o.k !== k && o.w !== q.w; }); if (X.leute.length < MAX) X.leute.push(q); ton("beitritt"); if (rl) { rl.team.forEach(function (o, i) { if (o.w === q.w && i) { o.k = k; if (m.nr === rl.nr) wieder(i); } }); if (m.nr !== rl.nr) melde(q.n + " ist da", "Macht beim nächsten Einsatz mit"); } sagRaum(); if (rl && m.nr !== rl.nr) s.sendAn(k, { t: "laeuft" }); return;
        case "wechsel": X.leute.forEach(function (o, i) { if (o.k === k) X.leute[i] = person(m, k); }); sagRaum(); return;
        case "p": s.sendFastAn(k, { t: "q", a: m.a }); return;
      }
      if (!rl || m.nr !== rl.nr) return; i = -1; rl.team.forEach(function (o, j) { if (o.k === k && k) i = j; }); if (i < 1) return; if (m.t === "bereit") { rl.da[i] = 1; pruefe(); return; } delete m._von; var z = rl.z; if (!z) return;
      if (m.t === "h") { if (Array.isArray(m.d) && m.d[0] === i) nimmHeld(m.d); } else if (m.t === "e") { if (!Array.isArray(m.l)) return; var gut = m.l.slice(0, 40).filter(function (e) { return e && EIGEN.test(e.a) && e.i === i; }); s.sendAusser(k, { t: "e", nr: rl.nr, l: gut }); rl.post = rl.post.concat(gut); }
      else if (m.t === "d" && Array.isArray(m.l)) m.l.slice(0, 120).forEach(function (d) { hieb(z, d, i); }); else if (m.t === "b" && !z.ende) { if (m.i === -1) R.fruehRuf(z); else if (ganz(m.i, 0, z.tuerme.length - 1)) { if (m.a === "") R.verkaufe(z, m.i, i); else if (typeof m.a === "string" || m.a === undefined) R.baue(z, m.i, m.a, i); } }
    }
    function finde(z, n) { if (n === 8000) return z.chef; if (n >= 8100 && n < 8200) return z.pylone && z.pylone[n - 8100]; if (n >= 9000 && n < 9100) return z.nester[n - 9000]; for (var i = 0; i < z.gegner.length; i++) if (z.gegner[i].nr === n) return z.gegner[i]; return null; }
    function hieb(z, d, wer) { if (!Array.isArray(d) || d.length !== 9 || !d.every(zahl) || z.ende) return; var g = finde(z, d[0]); if (!g) return; R.treffe(z, g, klemm(d[1], 0, 900), wer, { netz: 1, w: d[3], stoss: klemm(d[4], 0, 20), brems: klemm(d[5], 0, 0.9), bremsT: klemm(d[6], 0, 3), brand: klemm(d[7], 0, 40), durch: d[8] & 1, krit: d[8] & 2 ? 1 : 0 }); }
    function postGast(m) {
      switch (m.t) {
        case "raum": if (!Array.isArray(m.l)) return; X.leute = m.l.slice(0, MAX).map(function (q) { return person(q, q && q.k | 0); }); X.wahl = wahl(m.w); if (X.phase === "verbinde") { X.phase = "lobby"; ton("beitritt"); } male(); return;
        case "laeuft": X.phase = "wartet"; male(); return; case "auf": offen = raumAuf; return;
        case "lauf": if (Array.isArray(m.l) && ganz(m.nr, 1, 1e6)) offen = function () { starte(m); }; return; case "q": if (zahl(m.a)) rtt += (klemm((performance.now() - m.a) / 1000, 0, 2) - rtt) * 0.3; return;
      }
      if (!rl || m.nr !== rl.nr) return; if (m.t === "los") { rl.los = 1; return; } var z = rl.z, i = m.i;
      if (m.t === "weg") { if (ganz(i, 0, 3) && i !== rl.eigen) { rl.weg[i] = 1; melde(rl.team[i].n + " ist weg", "Ein Testspieler übernimmt."); } return; } if (m.t === "wieder") { delete rl.weg[i]; return; } if (!z) return;
      if (m.t === "h" && Array.isArray(m.d)) nimmHeld(m.d); else if (m.t === "s") { if (rl.stand && rl.stand.a && !m.a) m.a = rl.stand.a; if (rl.stand && rl.stand.z > m.z) return; rl.stand = m; } else if (m.t === "e" && Array.isArray(m.l)) rl.post = rl.post.concat(m.l.slice(0, 200)); else if (m.t === "neu") rl.post.push({ a: "+", m: m }); else if (m.t === "au" && zahl(m.d)) R.schadeHeld(z, z.helden[rl.eigen], klemm(m.d, 0, 80), zahl(m.w) ? m.w : 0);
    }
    function weg(i) { if (rl.weg[i]) return; rl.weg[i] = 1; if (rl.z) uebernimm(i); s.send({ t: "weg", nr: rl.nr, i: i }); melde(rl.team[i].n + " ist weg", "Ein Testspieler übernimmt."); pruefe(); }
    function wieder(i) { if (!rl.weg[i]) return; delete rl.weg[i]; delete rl.bot[i]; if (rl.z) rl.z.helden[i].fern = true; rl.pk[i] = null; s.send({ t: "wieder", nr: rl.nr, i: i }); melde(rl.team[i].n + " ist wieder da"); }

    /* ---------- gemeinsam starten ---------- */
    X.halt = function () { if (!rl || rl.los || rl.solo) return false; if (!rl.meld) { rl.meld = 1; if (gast) s.send({ t: "bereit", nr: rl.nr }); else { rl.da[0] = 1; pruefe(); } } if (rl.los) return false; if (!rl.warte) { rl.warte = rl.t; } else if (rl.t - rl.warte > 0.5 && !rl.sagt) { rl.sagt = 1; N.A.zeige(true); N.A.hinweis("Warte auf die anderen …", 40); } return true; };
    function pruefe() { if (gast || !rl || rl.los || !rl.da[0]) return; if (rl.t > (rl.film ? 75 : 30) || rl.team.every(function (_, i) { return rl.da[i] || rl.weg[i]; })) { rl.los = 1; s.send({ t: "los", nr: rl.nr }); } }

    /* ---------- im Einsatz: packen ---------- */
    function packHeld(z, i) { var h = z.helden[i]; return [i, r2(z.t), r2(h.x), r2(h.y), r2(h.vx), r2(h.vy), r2(h.h), r1(h.hp), r1(h.max), (h.zielt ? 1 : 0) | (h.unver > 0.4 ? 2 : 0), r2(h.kraft), r2(h.rette), h.zahl.schuss]; }
    function nimmHeld(d) { if (!d.every(zahl) || d.length < 13 || !ganz(d[0], 0, rl.team.length - 1)) return; var h = rl.z && rl.z.helden[d[0]], p = rl.pk[d[0]]; if (!h || !h.fern || p && p[1] >= d[1] && p[1] - d[1] < 3) return; rl.pk[d[0]] = d; d.at = rl.z.t; }
    /* Gegner als flache Zahlenreihe: Nummer, Art und Zeichen, x, y, Blick, Leben, Lage in der Luft */
    function packGegner(z, teil, von) { var l = []; z.gegner.forEach(function (g) { if (g.hp <= 0 || von > 1 && g.nr % von !== teil) return; l.push(g.nr, GL.indexOf(g.t) + 32 * ((g.elite ? 1 : 0) | (g.r < g.G.r ? 2 : 0) | (g.brems > 0.05 ? 4 : 0) | (g.brandT > 0 ? 8 : 0) | (g.hieb !== undefined && z.t - g.hieb < 0.2 ? 16 : 0)), M.round(g.x * 10), M.round(g.y * 10), M.round(winkel(g.h) * 20), M.max(1, M.round(g.hp / g.max * 100)), M.round(g.z * 10)); }); return l; }
    function packAlles(z) { var o = { sc: M.round(z.schrott), xp: z.xp, ra: z.rang, we: z.welle, to: z.tot, se: z.serieMax, gb: z.gebaut, tt: z.turmtot, ge: z.geholt, k: z.kerne.map(function (k) { return [M.round(k.hp), M.round(k.schild || 0), k.schildMax || 0]; }), tu: z.tuerme.map(function (t) { return t.art ? [TL.indexOf(t.art), t.st, M.round(t.hp)] : 0; }), ba: z.barr.map(function (b) { return M.round(b.hp); }), ne: z.nester.map(function (n) { return M.round(n.hp); }), za: z.helden.map(function (h) { return [h.zahl.tot, M.round(h.zahl.schaden)]; }) }; if (z.art === "zellen") o.ze = z.zellen.map(function (c) { return [c.nr, r1(c.x), r1(c.y), c.wer]; }); return o; }
    function sendeStand(z, voll, sicher) {
      var viel = z.gegner.length > 55, m = { t: "s", nr: rl.nr, z: r2(z.t), p: r1(z.pause), g: packGegner(z, viel ? rl.n % 2 : 0, viel ? 2 : 1) }, c = z.chef, w = z.wagen; if (viel) m.v = 1; if (c) m.c = [r2(c.x), r2(c.y), r2(c.h), M.round(c.hp), c.chef.akt || "", r2(c.chef.t), r1(M.max(0, c.chef.weich)), c.chef.panzer, c.unter ? 1 : 0, c.chef.ph, r1(c.vx), r1(c.vy), c.rs ? 1 : 0]; if (z.pylone) m.py = z.pylone.map(function (q) { return M.round(q.hp); }); if (w) m.w = [r2(w.s), r2(w.v), M.round(w.hp), M.round(w.schild || 0), w.schildMax || 0]; if (voll) m.a = packAlles(z); if (sicher) s.send(m); else s.sendFast(m);
    }
    function leicht(e) { var o = {}; for (var k in e) { var v = e[k]; if (typeof v === "number") o[k] = r2(v); else if (typeof v === "string" || typeof v === "boolean") o[k] = v; } return o; }

    /* nach jedem Schritt: Eigenes melden, Fremdes nachführen. Gibt die Ereignisse der anderen zurück. sofort: nur melden, nicht nachführen */
    X.nach = function (z, ev, sofort) {
      if (!rl || rl.z !== z) return ev; var i, host = !gast, l;
      if (s && !rl.solo) {
        ev.forEach(function (e) { if (e.i >= 0 && EIGEN.test(e.a) && z.helden[e.i] && !z.helden[e.i].fern) rl.aus.push(leicht(e)); else if (host && (HOST.test(e.a) || e.a === "knall" && (e.wer === undefined || e.wer < 0 || e.netz))) { if (e.a === "bauautsch") { var k = e.was + e.i; if (rl.bau[k] > z.t) return; rl.bau[k] = z.t + 0.25; } if (/gewonnen|verloren/.test(e.a)) sendeStand(z, 1, 1); rl.aus.push(leicht(e)); } });
        if (!sofort) {
          rl.n++; if (host) neues(z); if (rl.n % 3 === 0 && rl.aus.length) { s.send({ t: "e", nr: rl.nr, l: rl.aus }); rl.aus = []; } if (rl.hieb.length && rl.n % 3 === 0) { l = rl.hieb.splice(0, 110); s.send({ t: "d", nr: rl.nr, l: l }); }
          if (rl.n % 4 === 0) { if (host) z.helden.forEach(function (h, i) { if (!h.fern) s.sendFast({ t: "h", nr: rl.nr, d: packHeld(z, i) }); else if (rl.pk[i]) s.sendFastAusser(rl.team[i].k, { t: "h", nr: rl.nr, d: rl.pk[i] }); }); else s.sendFast({ t: "h", nr: rl.nr, d: packHeld(z, rl.eigen) }); } if (host && rl.n % 5 === 0) sendeStand(z, rl.n % 20 === 0);
        }
      }
      if (sofort) return ev; if (gast && !rl.solo && rl.stand) { nimmStand(z, rl.stand); rl.stand = null; } var aus = []; rl.post.splice(0).forEach(function (e) { wirke(z, e, aus); }); z.helden.forEach(function (h, i) { if (h.fern) folge(z, h, rl.pk[i]); }); if (gast && !rl.solo) fuehre(z); l = z.ev.splice(0); return ev.concat(aus, l);
    };
    /* was der Gastgeber neu in die Welt setzt: Geschosse, Gefahren, Flächen, Beute */
    function neues(z) {
      var n = rl.nr0, o = {}, da = 0; function nimm(k, l, f) { var a = l.filter(function (q) { return q.nr >= n && (!f || f(q)); }); if (a.length) { o[k] = a; da = 1; } }
      nimm("k", z.boese); nimm("g", z.gefahr); nimm("z", z.zonen, function (q) { return !(q.wer >= 0); }); nimm("b", z.beute); rl.nr0 = z.nr; if (rl.n % 120 === 0) { o.bl = z.beute.map(function (b) { return b.nr; }); da = 1; } if (!da) return;
      s.send({ t: "neu", nr: rl.nr, k: o.k && o.k.map(function (q) { return [q.nr, r2(q.x), r2(q.y), r2(q.vx), r2(q.vy), q.d, q.r, r1(q.max), q.art, q.bieg || 0]; }), g: o.g && o.g.map(function (q) { var a = leicht(q); if (q.folgt) a.folgt = 1; return a; }), z: o.z && o.z.map(leicht), b: o.b && o.b.map(function (q) { return [q.nr, r1(q.x), r1(q.y), q.a, q.s || 0, q.e || 0]; }), bl: o.bl });
    }
    function setzeNeu(z, m) {
      (m.k || []).slice(0, 80).forEach(function (q) { z.boese.push({ nr: q[0], x: q[1], y: q[2], vx: q[3], vy: q[4], d: q[5], r: q[6], max: q[7], art: q[8], bieg: q[9], t: 0 }); }); (m.g || []).slice(0, 40).forEach(function (q) { if (!/^(kreis|linie|ring|strahl)$/.test(q.a) || !zahl(q.x) || !zahl(q.y) || !zahl(q.nr)) return; if (q.folgt) q.folgt = z.chef; delete q.los; q.t = 0; z.gefahr.push(q); });
      (m.z || []).slice(0, 20).forEach(function (q) { if (/^(sporen|lava|eis)$/.test(q.a) && zahl(q.x) && zahl(q.nr)) z.zonen.push(q); }); (m.b || []).slice(0, 200).forEach(function (q) { z.beute.push({ nr: q[0], x: q[1], y: q[2], a: q[3] === "herz" ? "herz" : "s", s: q[4], e: q[5], t: 0 }); }); if (m.bl) { var da = {}; m.bl.forEach(function (n) { da[n] = 1; }); z.beute = z.beute.filter(function (b) { return da[b.nr] || b.t < 0.6; }); }
    }
    function nimmStand(z, m) {
      if (!zahl(m.z) || m.z < rl.z0 || z.ende) return; rl.z0 = m.z; var a = m.z + rtt / 2 - z.t, i, l = m.g, o, map = {}; z.t += M.abs(a) > 0.5 ? a : a * 0.1; if (zahl(m.p)) z.pause = m.p; z.gegner.forEach(function (g) { map[g.nr] = g; });
      if (Array.isArray(l)) for (i = 0; i + 6 < l.length; i += 7) {
        var n = l[i], b = l[i + 1], g = map[n], x = l[i + 2] / 10, y = l[i + 3] / 10, f = b >> 5, t = GL[b & 31]; if (rl.tote[n] || !t || !zahl(x) || !zahl(y)) continue; if (!g) { var ne = z.ev.length; g = R.gegner(z, t, x, y, { elite: f & 1, klein: f & 2 }); if (f & 2) g.r *= 0.8; g.nr = n; z.ev.length = ne; g.nx = x; g.ny = y; g.gt = m.z; g.h = l[i + 4] / 20; }
        var dt = m.z - g.gt; if (dt > 0.02) { g.vx = klemm((x - g.nx) / dt, -14, 14); g.vy = klemm((y - g.ny) / dt, -14, 14); } g.nx = x; g.ny = y; g.gt = m.z; g.seit = z.t; g.zh = l[i + 4] / 20; var hp = g.max * l[i + 5] / 100; if (hp < g.hp - 1) g.fl = M.max(g.fl || 0, 0.7); g.hp = hp; g.nz = l[i + 6] / 10; g.brems = f & 4 ? 0.5 : 0; g.brandT = f & 8 ? 0.3 : 0; if (f & 16) g.hieb = z.t;
      }
      if (m.c && z.chef) { var c = z.chef, q = m.c; c.nx = q[0]; c.ny = q[1]; if (rl.n < 30 || M.hypot(q[0] - c.x, q[1] - c.y) > 9) { c.x = q[0]; c.y = q[1]; } c.zh = q[2]; c.hp = q[3]; c.chef.akt = R.AKT[q[4]] ? q[4] : null; c.chef.t = q[5]; c.chef.weich = q[6]; c.chef.panzer = q[7]; c.unter = q[8]; c.chef.ph = q[9]; c.vx = q[10]; c.vy = q[11]; c.rs = q[12]; c.an = 3; }
      if (m.py) { if (!z.pylone) z.pylone = z.K.nester.slice(0, 4).map(function (q, i) { return { nr: 8100 + i, py: 1, nest: 0, G: { schwer: 1 }, i: i, x: q.x, y: q.y, r: 0.9, hp: 1, max: 260 * z.hart }; }); z.pylone.forEach(function (p, i) { p.hp = m.py[i] || 0; }); } else z.pylone = null;
      if (m.w && z.wagen) { var w = z.wagen; w.ns = m.w[0]; w.v = m.w[1]; w.hp = m.w[2]; w.schild = m.w[3]; w.schildMax = m.w[4]; } if (m.a) nimmAlles(z, m.a);
    }
    function nimmAlles(z, a) {
      if (a.we !== undefined) { z.schrott = a.sc; z.xp = a.xp; z.rang = a.ra; z.welle = a.we; z.tot = a.to; z.serieMax = a.se; z.gebaut = a.gb; z.turmtot = a.tt; z.geholt = a.ge; } (a.k || []).forEach(function (q, i) { var k = z.kerne[i]; if (k) { k.hp = q[0]; k.schild = q[1]; k.schildMax = q[2]; } });
      (a.tu || []).forEach(function (q, i) { var t = z.tuerme[i]; if (!t) return; if (!q) { t.art = ""; t.st = 0; t.hp = 0; return; } t.art = TL[q[0]] || "bolzen"; t.st = klemm(q[1], 1, 3); t.max = R.TUERME[t.art].hp * (1 + 0.5 * (t.st - 1)); t.hp = q[2]; }); (a.ba || []).forEach(function (h, i) { if (z.barr[i]) z.barr[i].hp = h; }); (a.ne || []).forEach(function (h, i) { if (z.nester[i]) z.nester[i].hp = h; });
      if (a.ze) { z.zellen = a.ze.map(function (q) { return { nr: q[0], x: q[1], y: q[2], wer: q[3] }; }); z.helden.forEach(function (h) { h.zelle = 0; }); z.zellen.forEach(function (c) { if (z.helden[c.wer]) z.helden[c.wer].zelle = c.nr; }); } (a.za || []).forEach(function (q, i) { var h = z.helden[i]; if (h) { h.zahl.tot = q[0]; h.zahl.schaden = q[1]; } });
    }
    /* zwischen zwei Meldungen weiterlaufen lassen */
    function fuehre(z) {
      z.gegner.forEach(function (g) { var a = klemm(z.t - g.seit, 0, 0.35), tx = g.nx + g.vx * a, ty = g.ny + g.vy * a; g.an += DT; if (M.hypot(tx - g.x, ty - g.y) > 5) { g.x = tx; g.y = ty; } else { g.x += (tx - g.x) * 0.2; g.y += (ty - g.y) * 0.2; } g.h += winkel(g.zh - g.h) * 0.2; g.z += ((g.nz || 0) - g.z) * 0.35; if (z.t - g.seit > 1.2) g.hp = 0; });
      var c = z.chef, w = z.wagen, i; if (c && c.nx !== undefined && c.hp > 0) { c.nx += c.vx * DT; c.ny += c.vy * DT; if (c.chef.akt === "ramme" && c.chef.t > 1.05 && !c.rs) { c.nx += M.cos(c.h) * 21 * DT; c.ny += M.sin(c.h) * 21 * DT; } c.x += (c.nx - c.x) * 0.2; c.y += (c.ny - c.y) * 0.2; c.h += winkel(c.zh - c.h) * 0.2; c.chef.t += DT; if (c.chef.weich > 0) c.chef.weich -= DT; }
      if (w && w.ns !== undefined) { w.ns += w.v * DT; w.s += (w.ns - w.s) * 0.15; for (i = 1; i < w.weg.length - 1 && w.weg[i][2] < w.s; i++); var a = w.weg[i - 1], b = w.weg[i], u = klemm((w.s - a[2]) / (b[2] - a[2] || 1), 0, 1); w.x = a[0] + (b[0] - a[0]) * u; w.y = a[1] + (b[1] - a[1]) * u; w.h += winkel(M.atan2(b[1] - a[1], b[0] - a[0]) - w.h) * 0.05; } if (z.pause > 0) z.pause = M.max(0.01, z.pause - DT);
      z.zellen.forEach(function (c) { var h = z.helden[c.wer]; if (h) { c.x = h.x; c.y = h.y; } });
    }
    function folge(z, h, p) {
      if (!p) return; var a = klemm(z.t - p.at + 0.05, 0, 0.35), l = h.sprung > 0 || h.roll > 0 ? 0.04 : 0.16, tx = p[2] + p[4] * a, ty = p[3] + p[5] * a; if (h.roll <= 0) { h.vx = p[4]; h.vy = p[5]; } if (M.hypot(tx - h.x, ty - h.y) > 6) { h.x = tx; h.y = ty; } else { h.x += (tx - h.x) * l; h.y += (ty - h.y) * l; } h.h += winkel(p[6] - h.h) * 0.3; h.max = klemm(p[8], 1, 900); h.hp = klemm(p[7], 0, h.max); h.zielt = !!(p[9] & 1); h.kraft = klemm(p[10], 0, 1); h.rette = klemm(p[11], 0, 1); if (p[9] & 2 && h.unver < 0.35) h.unver = 0.35;
    }
    /* Ereignisse der anderen wirken lassen */
    function wirke(z, e, aus) {
      if (e.a === "+") { setzeNeu(z, e.m); return; } var h = e.i >= 0 && z.helden[e.i], t, x;
      if (EIGEN.test(e.a) && h) {
        if (!h.fern) return; switch (e.a) {
          case "schuss": if (zahl(e.w)) { h.h = e.w; R.schuss(z, h, e.w); } return; case "rolle": h.rx = M.cos(e.w); h.ry = M.sin(e.w); h.roll = 0.24; break; case "kraft": h.x = +e.x || h.x; h.y = +e.y || h.y; R.kraftZone(z, h, { x: 0, y: 0 }); if (e.art === 3 && zahl(e.sx) && zahl(e.sy)) { h.sx = klemm(e.sx, -12, 12); h.sy = klemm(e.sy, -12, 12); } return;
          case "karte": if (!R.KARTEN[e.k]) return; h.k[e.k] = M.min(R.KARTEN[e.k][0], h.k[e.k] + 1); if (e.k === "kern" && !gast) R.schild(z, 60); break; case "um": h.hp = 0; h.zahl.um++; if (rl.pk[e.i]) rl.pk[e.i][7] = 0; if (h.zelle && !gast) { h.zelle = 0; z.zellen.forEach(function (c) { if (c.wer === h.i) c.wer = -1; }); } break; case "auf": h.hp = h.max * 0.6; if (rl.pk[e.i]) rl.pk[e.i][7] = h.hp; paar(z, h, 2.8); break; case "gruss": zeigGruss(z, e.i, e.p); break;
          case "ping": if (zahl(e.x) && zahl(e.y)) { z.pings = z.pings || []; z.pings.push({ i: e.i, x: Math.max(1, Math.min(z.K.w - 1, e.x)), y: Math.max(1, Math.min(z.K.t - 1, e.y)), art: e.art === "gefahr" ? "gefahr" : "hier", t: z.t }); } break; /* v2: Marke des anderen übernehmen, Anzeige läuft über aus */
          case "wunsch": if (ganz(e.platz, 0, z.tuerme.length - 1) && R.TUERME[e.art]) R.wunsch(z, e.i, e.platz, e.art, 1); break; /* v2: Bau-Wunsch des anderen still übernehmen */
        } aus.push(e); return;
      }
      if (!gast || rl.solo || !HOST.test(e.a) && e.a !== "knall") return;
      switch (e.a) {
        case "tot": rl.tote[e.nr] = 1; z.gegner = z.gegner.filter(function (g) { return g.nr !== e.nr; }); x = z.helden[rl.eigen]; if (e.wer === rl.eigen) x.kraft = M.min(1, x.kraft + (e.elite ? 0.12 : 0.016) * (1 + 0.25 * x.k.kraft)); break; case "gebaut": case "ausgebaut": t = z.tuerme[e.i]; if (t && R.TUERME[e.art]) { t.art = e.art; t.st = e.st; t.max = R.TUERME[t.art].hp * (1 + 0.5 * (t.st - 1)); t.hp = t.max; } break; case "verkauft": t = z.tuerme[e.i]; if (t) { t.art = ""; t.st = 0; } break; case "bauweg": if (e.was === "turm" && z.tuerme[e.i]) { z.tuerme[e.i].art = ""; z.tuerme[e.i].st = 0; } if (e.was === "barr" && z.barr[e.i]) z.barr[e.i].hp = 0; break;
        case "rang": z.rang = e.n; R.rang(z); break; case "cheftot": z.gefahr = []; z.boese = []; if (z.chef) z.chef.hp = 0; break; case "nesttot": if (z.nester[e.i]) z.nester[e.i].hp = 0; break; case "gewonnen": case "verloren": if (z.ende) return; z.ende = { sieg: e.a === "gewonnen", t: z.t, x: e.x, y: e.y }; break;
      } if (e.a === "tot") z.serie = e.serie; aus.push(e);
    }

    /* ---------- Zusammenspiel zeigen: winken, abklatschen ---------- */
    function pose(i, p, sek, blick) { var a = N.B.helden[i]; if (!a || !rl) return; rl.pose[i] = { p: p, t: 0, d: sek }; a.pose = p; a.blick = "froh"; a.hzu = blick; }
    function zeigGruss(z, i, j) { var a = z.helden[i], b = z.helden[j]; if (!a) return; if (root.WachtKlang) root.WachtKlang.spiel((b ? "juhu" : "hallo") + a.art, { stimme: 1 }); if (b && j !== i && b.hp > 0) { var w = M.atan2(b.y - a.y, b.x - a.x); pose(i, "klatsch", 0.9, w); pose(j, "klatsch", 0.9, w + M.PI); setTimeout(function () { if (!N.B.E) return; N.B.E.burst((a.x + b.x) / 2, 2.1, (a.y + b.y) / 2, 26, ["#ffe14d", "#ffffff", FARBE[i]], { v: 6, art: 1, gross: 0.5 }); ton("frueh"); }, 330); } else pose(i, "winken", 1.5, M.PI / 2); }
    function nahbei(z, h, d) { var n = null; z.helden.forEach(function (o) { if (o !== h && o.hp > 0) { var e = M.hypot(o.x - h.x, o.y - h.y); if (e < d) { d = e; n = o; } } }); return n; } function paar(z, h, d) { var n = nahbei(z, h, d); if (n) setTimeout(function () { if (rl && rl.z === z && N.spiel.lage === "spiel") zeigGruss(z, h.i, n.i); }, 420); }
    X.gruss = function () { var z = rl && rl.z; if (!z || N.spiel.lage !== "spiel" || z.t < grussT) return; var h = z.helden[rl.eigen], n = nahbei(z, h, 3.2), e = { a: "gruss", i: h.i, p: n ? n.i : -1 }; if (h.hp <= 0) return; grussT = z.t + 1.6; rl.aus.push(e); zeigGruss(z, e.i, e.p); };
    function posen(dt) { for (var i in rl.pose) { var q = rl.pose[i], a = N.B.helden[i], h = rl.z && rl.z.helden[i]; q.t += dt; if (!a || !h || q.t >= q.d || h.hp <= 0 || h.roll > 0 || M.hypot(h.vx, h.vy) > 5) { if (a) { a.pose = a.blick = null; a.hzu = null; a.p = 0; } delete rl.pose[i]; } else a.p = q.t / q.d; } }

    X.tick = function (dt) {
      if (offen && N.spiel.lage !== "laden") { var f = offen; offen = null; f(); } if (rl) { posen(dt); if (!rl.los) { rl.t += dt; pruefe(); } } if (rl && rl.los && rl.warte && N.spiel.lage === "flug") N.spiel.los(); if (s && gast && (pingT -= dt) <= 0) { pingT = 1; s.sendFast({ t: "p", a: performance.now() }); }
      if (rl && s && !rl.solo && N.spiel.lage !== "spiel" && rl.aus.length) { s.send({ t: "e", nr: rl.nr, l: rl.aus }); rl.aus = []; }
    };
    /* Reiter im Hintergrund: der Browser malt nicht mehr, der Einsatz läuft trotzdem weiter */
    setInterval(function () { var t = performance.now(); if (!document.hidden || !s) { verborgen = t; return; } var d = M.min(3, (t - verborgen) / 1000); verborgen = t; while (d > 0) { X.tick(0.1); if (!(N.F && N.F.an)) N.spiel.bild(M.min(0.1, d)); d -= 0.1; } }, 250);
    X.zustand = function () { return { rl: rl, gast: gast, rtt: rtt, s: s }; };
    /* Wer von der Spieleseite kommt, hat dort schon Name und Figur gewählt: nicht noch einmal fragen. */ function vonSpieleseite() { try { var g = JSON.parse(localStorage.getItem("abanProfile")), p = g.liste.filter(function (x) { return x.id === g.aktiv; })[0]; if (p && p.name) N.P.anlegen(String(p.name).slice(0, 14), Math.max(0, Math.min(3, Math.floor(p.bild / 6) || 0))); } catch (e) {} }
    N.nachOeffnen = function () { var c = N.frage.raum, auf = /^[A-HJ-NP-Z]{4}$/.test(N.frage.gastgeber || ""); if (!c && !auf) return; X.einladung = auf ? { auf: 1 } : { code: c, server: N.frage.server }; if (!N.P.aktiv()) vonSpieleseite(); if (N.P.aktiv()) N.menue.zeige("raum", {}); else N.menue.zeige("neu", { danach: "raum" }); };
    blaetter(N, X); return X;
  };

  /* ---------- Blätter: Raum, Einsatzwahl, Ergebnis ---------- */
  function blaetter(N, X) {
    var m = N.menue, d = document, E = m.E, knopf = m.knopf, esc = m.esc, STUFEN = ["Leicht", "Normal", "Schwer", "Alptraum"]; /* v2 */
    function name(l) { return (l.nr ? l.id + " " : "") + l.name; }
    function link() { var z = X.zustand().s; return root.location.origin + root.location.pathname + "?raum=" + X.code + (z && z._broker !== undefined && z._broker !== null ? "&server=" + z._broker : ""); }
    m.blatt("raum", function (e, q) {
      m.seite = 1; m.kopf(e, "Zusammen", "Zwei bis vier, jeder am eigenen Gerät."); var li = E("div", "r-raumteil", "", e), stand = "", reihe = "";
      function buehne() { var p = N.P.aktiv(), l = X.leute.length ? X.leute.map(function (o) { return { waffe: o.f, art: o.a, anzug: o.s, plus: {} }; }) : [p], w = X.einsatz().welt, k = JSON.stringify(l) + w; if (k === reihe) return; reihe = k; m.seite = 1; m.schau(L.liste[(w - 1) * 5], "held", l); }
      function male() {
        if (!N.P.aktiv()) return; buehne(); var neu = JSON.stringify([X.phase, X.code, X.leute, X.fehler, X.sucht, X.wahl]); if (neu === stand) return; var ohne = !stand; stand = neu; li.innerHTML = "";
        if (X.phase === "lobby") {
          var host = !X.gast(), le = X.einsatz(), ha = host && N.P.halt(le), voll = X.leute.length > 3, u, i; E("p", "r-raumcode", "<small>Code</small>" + X.code.split("").map(function (c) { return "<i>" + esc(c) + "</i>"; }).join(""), li); var l = E("ul", "r-leute", "", li);
          for (i = 0; i < 4; i++) { var o = X.leute[i], z = E("li", o ? "da" : "", o ? m.gesicht(o.a, o.s) + "<b>" + esc(o.n) + (o.w === X.ich ? " <small>du</small>" : "") + "</b>" : "<b>Frei</b>", l); z.style.setProperty("--f", X.FARBE[i]); }
          var r = E("div", "stapel", "", li), hin = E("p", "hinweis", "", li); hin.setAttribute("role", "status");
          if (host) { var los = knopf(r, { t: ha ? "Weiter ab Speicherpunkt" : "Los geht's", s: name(le) + (ha ? ", " + N.haltname(le, ha.s) : ", " + STUFEN[X.wahl.st]), z: "spiel", k: "gross", f: function () { X.los(ha ? { stand: ha.s } : {}); } }); los.disabled = X.leute.length < 2; u = E("div", "haelfte", "", r); knopf(u, { t: "Einsatz", z: "karte", k: "blau", f: function () { m.zeige("raumwahl", {}); } }); knopf(u, { t: "Einladen", z: "teilen", k: voll ? "matt" : "", f: function () { teile(hin); } }); if (ha) knopf(r, { t: "Von vorn", z: "wieder", k: "matt", aus: X.leute.length < 2, f: function () { X.los(); } }); hin.textContent = X.leute.length < 2 ? "Schick den Code. Drei Plätze sind frei." : voll ? "Alle vier sind da." : 4 - X.leute.length === 1 ? "Noch ein Platz frei." : "Noch zwei Plätze frei."; (los.disabled ? u.lastChild : los).focus({ preventScroll: true }); }
          else hin.innerHTML = "<b>" + esc(name(le)) + "</b>, " + STUFEN[X.wahl.st] + ". " + esc(X.chef()) + " startet."; u = E("div", "haelfte", "", r); knopf(u, { t: "Werkstatt", z: root.WachtBild.schrott, k: "matt", f: function () { m.zeige("werkstatt", {}); } }); if (host) knopf(u, { t: "QR-Code", z: "zwei", k: "matt", f: qr }); else knopf(u, { t: "Verlassen", z: "haus", k: "matt", f: function () { m.zurueck(); } });
        } else if (X.phase === "verbinde" || X.phase === "wartet" || X.phase === "spiel") { E("p", "hinweis", X.phase === "wartet" ? "Der Einsatz läuft gerade. Beim nächsten bist du dabei." : X.phase === "spiel" ? "Gleich geht es los …" : (X.sucht || "Verbinde …"), li).setAttribute("role", "status"); knopf(E("div", "stapel", "", li), { t: "Abbrechen", z: "kreuz", k: "matt", f: function () { X.schliesse(); male(); } }).focus({ preventScroll: true }); }
        else {
          r = E("div", "stapel", "", li); knopf(r, { t: "Raum öffnen", s: "Du bekommst einen Code zum Weitergeben", z: "zwei", k: "gross", f: function () { X.oeffne(); } }); var f = E("form", "r-beitritt", '<input type="text" maxlength="4" autocomplete="off" autocapitalize="characters" spellcheck="false" enterkeyhint="go" aria-label="Code aus vier Buchstaben" placeholder="ABCD">', li), i2 = f.firstChild, b = knopf(f, { t: "Beitreten", z: "rechts", k: "blau" }); b.type = "submit"; i2.addEventListener("input", function () { i2.value = i2.value.toUpperCase().replace(/[^A-Z]/g, ""); }); f.addEventListener("submit", function (x) { x.preventDefault(); X.betrete(i2.value); }); if (X.fehler) E("p", "hinweis r-fehler", esc(X.fehler), li).setAttribute("role", "alert");
          E("ul", "r-was", [["Alle Einsätze", "Die ganze Kampagne, die endlose Wacht und der Einsatz des Tages"], ["Aufhelfen", "Wer am Boden liegt, steht schneller auf, wenn jemand bei ihm bleibt"], ["Teilen", "Schrott und Türme gehören allen, Karten wählt jeder selbst"]].map(function (a) { return "<li><b>" + a[0] + "</b><span>" + a[1] + "</span></li>"; }).join(""), li); if (!ohne) r.firstChild.focus({ preventScroll: true });
        }
      }
      function teile(h) { var t = "Halte mit mir Wacht in Nexus-Wacht. Der Raum heisst " + X.code + ".", u = link(); if (navigator.share && /Mobi|Android|iPhone|iPad/.test(navigator.userAgent)) navigator.share({ text: t, url: u }).catch(function () {}); else (navigator.clipboard ? navigator.clipboard.writeText(t + " " + u) : Promise.reject()).then(function () { h.textContent = "Der Link ist kopiert. Schick ihn deinen Leuten."; }, function () { h.textContent = u; }); }
      function qr() { function zeig() { if (typeof root.qrcode !== "function" || e.querySelector(".r-qr")) return; var k = E("button", "r-qr", "", e), c = E("canvas", "", "", k), g = root.qrcode(0, "Q"), n, a, b, x; k.type = "button"; k.setAttribute("aria-label", "QR-Code schliessen"); g.addData(link(), "Byte"); g.make(); n = g.getModuleCount(); c.width = c.height = (n + 8) * 6; x = c.getContext("2d"); x.fillStyle = "#fff"; x.fillRect(0, 0, c.width, c.height); x.fillStyle = "#170d2b"; for (a = 0; a < n; a++) for (b = 0; b < n; b++) if (g.isDark(a, b)) x.fillRect((b + 4) * 6, (a + 4) * 6, 6, 6); E("span", "", "Mit der Handykamera scannen", k); k.addEventListener("click", function () { k.remove(); }); k.focus(); } if (root.qrcode) zeig(); else { var c = d.createElement("script"); c.src = "/js/vendor/qrcode-generator.js"; c.onload = zeig; d.head.appendChild(c); } }
      if (X.einladung) { var c = X.einladung; X.einladung = null; if (c.auf) X.oeffne(); else X.betrete(c.code, c.server); } else if (X.phase === "lobby") X.neueSachen(); else if (!X.phase && !q.drin) X.fehler = ""; if (N.T) N.T.titel(); X.male = male; male();
      return { zu: function () { if (X.male === male) X.male = null; }, zurueck: function () { var z = e.querySelector(".r-qr"); if (z) { z.remove(); return true; } if (X.phase === "lobby" && X.leute.length > 1) { m.frage("Raum verlassen?", "Verlassen", function () { X.schliesse(); m.stapelLeer(); m.zeige("titel", {}, { ersetzt: 1 }); }); return true; } X.schliesse(); return false; } };
    });
    m.blatt("raumwahl", function (e, dat) {
      var q = X.wahl, p = N.P.aktiv(), jetzt = X.einsatz(), w = dat.w || jetzt.welt, g = L.GEBIETE[w - 1]; m.schau(jetzt.welt === w ? jetzt : L.liste[(w - 1) * 5 + 1], "gebiet", X.leute.map(function (o) { return { waffe: o.f, art: o.a, anzug: o.s, plus: {} }; }).slice(0, 3)); e.style.setProperty("--f", g.farbe); m.kopf(e, "Einsatz", "Offen ist, was du schon freigespielt hast."); var t = E("div", "w-gebwahl", "", e);
      L.GEBIETE.forEach(function (x) { var off = N.P.gebiet(x.nr, p), b = E("button", x.nr === w ? "an" : "", (off ? "" : m.Z("schloss")) + x.name, t); b.type = "button"; b.disabled = !off; b.style.setProperty("--f", x.farbe); b.addEventListener("click", function () { m.neuMalen({ w: x.nr }); }); }); var r = E("div", "rolle r-strecken", "", e);
      function eintrag(id, titel, klein, off) { var b = E("button", (q.id === id ? "an" : "") + (off ? "" : " zu"), (off ? "" : m.Z("schloss")) + "<b>" + esc(titel) + "</b><small>" + esc(klein) + "</small>", r); b.type = "button"; b.disabled = !off; b.style.setProperty("--f", g.farbe); b.addEventListener("click", function () { X.nimm({ id: id, tag: N.heute() }); m.neuMalen({ w: w }); }); }
      L.liste.filter(function (l) { return l.welt === w; }).forEach(function (l) { eintrag(l.id, l.id + " " + l.name, L.ARTEN[l.art][0], N.P.offen(l.id, p)); }); eintrag("endlos" + w, "Endlose Wacht", p.endlos[w] ? "Rekord: Welle " + p.endlos[w] : "Welle um Welle", true); if (jetzt.welt === w || L.tag(N.heute()).welt === w) eintrag("tag", "Einsatz des Tages", L.tag(N.heute()).name, true);
      m.teilung(e, STUFEN.map(function (t, i) { return [i, t]; }), q.st, "Stärke der Gegner", function (v) { X.nimm({ st: v }); }); knopf(e, { t: "Fertig", z: "haken", k: "gross", f: function () { m.zurueck(); } });
    });
    m.blatt("netzergebnis", function (e) {
      m.platz(1); var rl = X.lauf(), l = N.spiel.lauf, x = rl.e, r = rl.r, z = N.spiel.z || rl.z, p = N.P.aktiv(); e.style.setProperty("--f", L.GEBIETE[l.welt - 1].farbe); E("div", "e-titel", "<p>" + esc(name(l)) + '</p><h2 id="blattname">' + (l.endlos ? (x.welle - 1) + (x.welle === 2 ? " Welle" : " Wellen") + " gehalten" : l.art === "chef" ? (x.sieg ? L.GEBIETE[l.welt - 1].chef + " besiegt!" : "Noch nicht besiegt") : x.sieg ? "Zusammen gehalten!" : "Der Reaktor ist aus") + "</h2>", e);
      if (l.mission.length) { var u = E("ul", "r-ziele", "", e); l.mission.forEach(function (k, i) { E("li", r.ok[i] ? "da" : "", m.STERN(r.ok[i]) + "<span>" + esc(L.text(k)) + "</span>" + (r.neu[i] ? "<em>Neu</em>" : ""), u); }); }
      var ol = E("ol", "r-tabelle w-team", "", e), best = 0; rl.team.forEach(function (o, i) { if (z.helden[i].zahl.schaden > z.helden[best].zahl.schaden) best = i; }); rl.team.forEach(function (o, i) { var h = z.helden[i], li = E("li", i === rl.eigen ? "an" : "mensch", m.gesicht(o.a, o.s) + "<span>" + esc(o.n) + (i === best && h.zahl.schaden > 0 ? "<small>Stärkster Schuss</small>" : "") + "</span><em>" + h.zahl.tot + " besiegt</em>", ol); li.style.setProperty("--i", i); li.style.setProperty("--f", X.FARBE[i]); }); if (r.zr) E("p", "e-lohn", root.WachtBild.schrott + "<b>+" + r.zr + "</b>", e);
      m.spaeter(900, function () { r.erfolge.forEach(function (y) { N.A.meldung(y[1], y[2], "pokal"); }); r.waffen.forEach(function (k) { N.A.meldung("Neue Waffe: " + R.WAFFEN[k].name, "Sie wartet in der Werkstatt", root.WachtBild["w_" + k]); }); });
      var s = E("div", "stapel", "", e), da = X.zustand().s, n = L.nach[l.id] ? L.liste[L.liste.indexOf(L.nach[l.id]) + 1] : null, stand = N.spiel.stand, allein = X.leute.length < 2;
      if (!da) knopf(s, { t: "Zur Karte", z: "karte", k: "gross", fokus: 1, f: function () { X.schliesse(); N.spiel.raus(); } }); else if (X.gast()) { E("p", "hinweis", esc(X.chef()) + " wählt den nächsten Einsatz.", s); knopf(s, { t: "Raum verlassen", z: "haus", k: "matt", f: function () { X.schliesse(); N.spiel.raus(); } }); }
      else { var off = x.sieg && n && N.P.offen(n.id, p) && !allein; if (off) knopf(s, { t: "Weiter", s: name(n), z: "spiel", k: "gross", fokus: 1, f: function () { X.wahl.id = X.gewaehlt = n.id; X.los(); } }); else if (stand && !allein) knopf(s, { t: "Weiter ab Speicherpunkt", s: N.haltname(l, stand), z: "haken", k: "gross", fokus: 1, f: function () { X.los({ stand: stand }); } }); var h = E("div", "haelfte", "", s); if (!allein) knopf(h, { t: off || stand ? "Von vorn" : "Nochmal", z: "wieder", f: function () { X.los(); } }); knopf(h, { t: "Zum Raum", z: "zwei", k: "blau", f: function () { X.zurueck(); } }); }
      var alt = X.leute.length + "/" + !!da; function male() { var k = X.leute.length + "/" + !!X.zustand().s; if (k !== alt) { alt = k; m.neuMalen({}); } } X.male = male; return { zu: function () { if (X.male === male) X.male = null; }, zurueck: function () { return true; } };
    });
  }
})(window);
