/* Neon Jump · Kampagne: Online-Raum für zwei bis vier. Jedes Gerät rechnet nur den eigenen Helden und schickt ihn zwanzigmal je Sekunde.
   Die anderen laufen mit kleinem Verzug aus dem Puffer. Was die Welt ändert (Funken, Schalter, Glimmer), geht als Ereignis und darf doppelt kommen.
   Der Gastgeber führt Uhr und Endgegner und entscheidet, welches Level kommt und wann alle im Ziel sind. */
(function (root) {
  "use strict";
  var K = root.JumpKern, D = root.JumpLevel, PF = root.JumpProfil, S = root.JumpKlang, FN = root.JumpFigurNamen, MAX = 4, GENAU = 100;
  var EIGEN = /^(sprung|doppel|wand|dash|segel|land|feder|ab|ende|schiene|stampf|runter|seil|los|hopp|muenze|koenig|kern|orb|schalter|check|glas|luke|wackelt|gegner|warnung|impuls|tod|ziel|befreit|blase|zurueck|takt|daneben)$/;
  function klemm(x, a, b) { return x < a ? a : x > b ? b : x; } function rund(x) { return Math.round(x * GENAU) / GENAU; } function zahl(x) { return typeof x === "number" && isFinite(x); }
  function text(x, v) { return typeof x === "string" && x.trim() ? x.replace(/[\u0000-\u001f<>]/g, "").trim().slice(0, 14) : v; } function ganz(x, a, b) { return zahl(x) && x === Math.floor(x) && x >= a && x <= b; }
  function kennung() { var k = ""; try { k = root.sessionStorage.getItem("nj_wer") || ""; } catch (e) {} if (!k) { k = Math.random().toString(36).slice(2, 10) + Date.now().toString(36); try { root.sessionStorage.setItem("nj_wer", k); } catch (e) {} } return k; }
  /* wer mitmacht, als geprüfter Eintrag */
  function person(o, k) { o = o || {}; return { k: k, w: String(o.w || "").slice(0, 24), n: text(o.n, "Spieler"), a: ganz(o.a, 0, 3) ? o.a : 0, s: PF.ANZUG[o.s] !== undefined ? o.s : "funke", u: PF.SPUR[o.u] !== undefined ? o.u : "licht" }; }

  root.JumpNetz = function (N) {
    var X = { phase: "", code: "", fehler: "", leute: [], ich: kennung(), male: null }, s = null, gast = false, team = null, platz = [], weg = [], eigen = 0, lauf = null, nr = 0, rtt = 0.08, pingT = 0, diff = 0, offenF = null, zielOrt = "", staende = null, standT = 0, lage = "", verborgen = 0;
    function an() { return X.phase === "team"; } X.aktiv = an; X.gast = function () { return an() && gast; }; X.host = function () { return an() && !gast; };
    function male() { if (X.male) X.male(); } function name(i) { return team && team[i] ? team[i].n : "Mitspieler"; } X.chef = function () { return team ? name(0) : X.leute[0] ? X.leute[0].n : "der Gastgeber"; };
    function ichDaten() { var p = N.P.aktiv(), a = X.art === undefined ? p.art : X.art; return { w: X.ich, n: p.name, a: a, s: p.satz[a], u: p.spur[a] }; }
    function melde(z, t, u) { N.A.meldung(z, t, u || "", "beitritt"); }

    /* ---------- Raum auf und zu ---------- */
    X.oeffne = function () { schluss(); gast = false; X.art = undefined; X.fehler = ""; X.leute = [person(ichDaten(), 0)]; X.phase = "verbinde"; binde(root.MP.mehrHost(root.MP.host("jump"), "jump", MAX)); male(); };
    X.betrete = function (code, server) { code = String(code || "").toUpperCase().replace(/[^A-Z]/g, "").slice(0, 4); if (code.length < 4) { X.fehler = "Der Code hat vier Buchstaben."; male(); return; } schluss(); gast = true; X.art = undefined; X.fehler = ""; X.leute = []; X.code = code; X.phase = "verbinde"; binde(root.MP.joinMehr("jump", code, MAX, server === undefined || server === "" ? undefined : +server)); male(); };
    function binde(neu) {
      s = neu; s.onMessage(function (m) { if (s === neu && m && typeof m === "object") try { post(m); } catch (e) { if (root.console) root.console.warn("Neon Jump, Netz", m.t, e); } }); s.onStatus(function (z) { if (s === neu) status(z); });
      s.ready.then(function () { if (s !== neu) return; X.code = s.code || X.code; if (gast) s.send(hallo()); else if (X.phase === "verbinde") X.phase = "lobby"; male(); }, function (e) { if (s !== neu) return; ende(/voll/.test(e && e.message) ? "Der Raum ist voll. Es passen vier hinein." : gast ? "Kein Raum mit diesem Code. Stimmt er noch?" : "Der Raum liess sich nicht öffnen. Bist du online?"); });
      if (!gast && s.code) { X.code = s.code; }
    }
    function hallo() { var h = ichDaten(); h.t = "hallo"; h.nr = lauf && N.spiel.lage !== "karte" ? lauf.nr : 0; return h; }
    function status(z) { X.sucht = z === "suche" ? "Ich suche den Raum. Der Gastgeber muss das Spiel offen haben." : "";
      var vor = lage; lage = z; if (!gast) { if ((z === "waiting" || z === "connected") && X.phase === "verbinde") { X.code = s.code; X.phase = "lobby"; } if (z === "closed") ende("Der Raum ist zu."); male(); return; }
      if (z === "lost") { if (an()) N.A.hinweis("Verbindung weg. Ich suche weiter …"); } else if (z === "connected") { if (vor === "lost") { if (an()) N.A.hinweis(""); s.send(hallo()); } } else if (z === "closed") ende(X.phase === "verbinde" ? X.fehler || s.grund || "Kein Raum mit diesem Code. Stimmt er noch?" : X.chef() + " hat den Raum geschlossen."); male();
    }
    function schluss() { var a = s; s = null; if (a) try { a.close(); } catch (e) {} X.phase = ""; X.code = ""; team = null; platz = []; weg = []; lauf = null; offenF = null; zielOrt = ""; staende = null; lage = ""; }
    X.schliesse = function () { if (s || X.phase) schluss(); };
    /* der Raum endet von aussen: zurück auf die eigene Karte */
    function ende(t) { var war = an(), G = N.spiel; schluss(); X.fehler = t; if (war) { melde("netz", "Raum zu Ende", t); heim(); } male(); }
    function heim() { var G = N.spiel; N.allein(); N.A.hinweis(""); var p = N.P.aktiv(), id = p && (p.halt && p.halt.id || p.weit) || "1-1"; if (G.lage === "karte" || N.karte.an) { N.menue.weg(); N.karte.oeffne(id); } else if (G.lage === "laden") offenF = function () { G.raus(id); }; else G.raus(id); }
    X.verlasse = function () { schluss(); heim(); };

    /* ---------- Lobby ---------- */
    function frei(a, k) { return !X.leute.some(function (q) { return q.a === a && q.k !== k; }); }
    function sagRaum() { if (gast) return; s.send({ t: "raum", l: X.leute }); male(); }
    X.nimm = function (a) { if (X.phase !== "lobby") return false; if (gast) { X.art = a; var d = ichDaten(); d.t = "wahl"; s.send(d); return true; } if (!frei(a, 0)) return false; X.art = a; X.leute[0] = person(ichDaten(), 0); sagRaum(); return true; };
    X.lobbyAuf = function () { if (!X.host()) return; X.leute = [person(ichDaten(), 0)].concat(X.leute.filter(function (q) { return q.k; })); X.phase = "lobby"; N.gruppe = null; team = null; s.send({ t: "lobby" }); sagRaum(); };
    X.los = function () {
      if (gast || X.phase !== "lobby" || X.leute.length < 2) return; var l = X.leute.map(function (q) { return person(q, q.k); }); l.forEach(function (q, i) { while (l.some(function (o, j) { return j < i && o.n.toLowerCase() === q.n.toLowerCase(); })) q.n = q.n.slice(0, 12) + " " + (i + 1); });
      platz = l.map(function (q) { return q.k; }); s.send({ t: "team", l: l }); macheTeam(l); staende = [meinStand()]; standT = 2.6; N.A.hinweis("");
    };
    function schluessel(l) { return l.map(function (x) { return x.toLowerCase(); }).sort().join("|"); }
    function meineGruppe() { var k = schluessel(team.map(function (q) { return q.n; })); return N.P.gruppen().filter(function (g) { return schluessel(g.namen) === k; })[0]; }
    function meinStand() { var g = meineGruppe(); return g ? JSON.parse(JSON.stringify(ohneWege(g))) : null; } function ohneWege(g) { var o = JSON.parse(JSON.stringify(g)); Object.keys(o.lv).forEach(function (k) { delete o.lv[k].w; }); return o; }
    function macheTeam(l) { team = l; weg = l.map(function () { return 0; }); eigen = 0; l.forEach(function (q, i) { if (q.w === X.ich) eigen = i; }); X.phase = "team"; X.male = null; }
    /* alle spielen mit demselben Stand weiter, jedes Gerät hebt ihn auf */
    function stelleStand(roh) { var g = meineGruppe(), namen = team.map(function (q) { return q.n; }), art = team.map(function (q) { return q.a; }); g = N.P.gruppe(namen, art, g && g.id); if (roh) { var m = PF.mische(g, PF.liesGruppe(roh)); ["lv", "halt", "weit", "film", "z"].forEach(function (k) { g[k] = m[k]; }); } g.netz = 1; N.gruppe = { namen: namen, art: art, satz: team.map(function (q) { return q.s; }), spur: team.map(function (q) { return q.u; }), stand: g, eigen: eigen, netz: 1 }; N.I.plaetze = ["alle"]; N.karteFremd = 0; N.karte.wahlen = null; N.P.sichere(); return g; }
    function fange() { var m = null; staende.forEach(function (x) { if (x) { x = PF.liesGruppe(x); m = m ? PF.mische(m, x) : x; } }); staende = null; var g = stelleStand(m); s.send({ t: "an", s: ohneWege(g) }); aufKarte(g.halt && g.halt.id || g.weit); }
    function aufKarte(id) { N.menue.weg(); S.spiel("los", { laut: 0.8 }); N.karte.oeffne(id); setTimeout(function () { if (N.karte.an && !N.karte.fahrt()) { if (team && team.length > 2) N.B.gruppe("rein", undefined, 1); else N.B.paar("klatsch", N.B.akt[0], N.B.akt[1], 1); } }, 900); }

    /* ---------- Post ---------- */
    function index(k) { for (var i = 1; i < platz.length; i++) if (platz[i] === k) return i; return -1; }
    function post(m) {
      var k = m._von, i, q; if (gast) { postGast(m); return; }
      switch (m.t) {
        case "__da": return;
        case "__weg": if (team) { i = index(k); if (i > 0 && !weg[i]) { gegangen(i); s.send({ t: "weg", i: i }); pruefe(); } } X.leute = X.leute.filter(function (q) { return q.k !== k; }); sagRaum(); return;
        case "hallo": q = person(m, k); X.leute = X.leute.filter(function (o) { return o.k !== k && o.w !== q.w; }); for (i = 0; i < 4 && !frei(q.a, k); i++) q.a = (q.a + 1) % 4; if (X.leute.length < MAX) X.leute.push(q); S.spiel("beitritt", { laut: 0.8 });
          if (team) { for (i = 1; i < team.length; i++) if (team[i].w === q.w) { kommtWieder(i, k, m.nr); return; } s.sendAn(k, { t: "laeuft", n: team.map(function (o) { return o.n; }) }); melde("netz", q.n + " möchte mitspielen", "Hol alle unter Zusammen in den Raum."); } sagRaum(); return;
        case "wahl": q = X.leute.filter(function (o) { return o.k === k; })[0]; if (q && ganz(m.a, 0, 3) && X.phase === "lobby") { if (frei(m.a, k)) { var o = person(m, k); q.a = o.a; q.s = o.s; q.u = o.u; } sagRaum(); } return;
        case "stand": if (staende) { staende.push(m.s && typeof m.s === "object" ? m.s : null); if (staende.length >= team.length) fange(); } return;
        case "p": s.sendFastAn(k, { t: "q", a: m.a }); return;
      }
      i = index(k); if (i < 1) return; if (m.t === "wunsch") { wunsch(i, m); return; } if (m.t === "bereit") { if (lauf && m.nr === lauf.nr) { lauf.da[i] = 1; pruefe(); } return; }
      if (m.t === "h") { m.i = i; s.sendFastAusser(k, { t: "h", i: i, nr: m.nr, d: m.d }); } else if (m.t === "e" || m.t === "runde" || m.t === "g") { m.i = i; delete m._von; s.sendAusser(k, m); } spielpost(m);
    }
    function postGast(m) {
      switch (m.t) {
        case "raum": if (!Array.isArray(m.l) || team) return; X.leute = m.l.slice(0, 4).map(function (q) { return person(q, q && q.k | 0); }); X.leute.forEach(function (q) { if (q.w === X.ich) X.art = q.a; }); X.phase = "lobby"; male(); return;
        case "laeuft": X.phase = "wartet"; male(); return;
        case "lobby": team = null; lauf = null; N.gruppe = null; X.phase = "lobby"; if (N.karte.an) N.menue.zeige("raum", { drin: 1 }); return;
        case "team": if (!Array.isArray(m.l) || m.l.length < 2) return; macheTeam(m.l.slice(0, 4).map(function (q) { return person(q, q && q.k | 0); })); if (m.fern) { stelleStand(m.s); if (Array.isArray(m.weg)) weg = m.weg.map(function (x) { return x ? 1 : 0; }); if (!m.nr && !lauf) aufKarte(PF.DEF[m.ort] ? m.ort : null); else if (m.nr && !lauf) N.menue.zeige("raum", { laeuft: 1 }); } else s.send({ t: "stand", s: meinStand() }); return;
        case "an": if (!team) return; var g = stelleStand(m.s); aufKarte(g.halt && g.halt.id || g.weit); return;
        case "q": if (zahl(m.a)) rtt += (klemm((performance.now() - m.a) / 1000, 0, 2) - rtt) * 0.3; return;
      }
      if (!team) return; switch (m.t) {
        case "weg": if (ganz(m.i, 0, 3)) gegangen(m.i); return; case "wieder": if (ganz(m.i, 0, 3) && m.i !== eigen) { weg[m.i] = 0; if (lauf && m.nr === lauf.nr && lauf.st) lauf.st.h[m.i].fort = 0; melde("netz", name(m.i) + " ist wieder da"); } return;
        case "ort": if (PF.DEF[m.id]) zielOrt = m.id; return; case "level": offenF = function () { fernLevel(m); }; return;
        case "karte": offenF = function () { lauf = null; if (m.s && N.gruppe) { stelleStand(m.s); } var id = PF.DEF[m.id] ? m.id : null; if (N.karte.an) { if (N.menue.offen === "raum") N.menue.weg(); zielOrt = id || ""; } else N.spiel.raus(id, true); }; return;
        case "film": if (Array.isArray(m.f) && root.JumpDrehbuch[m.f[0]]) offenF = function () { N.menue.weg(); N.B.neuStart(); N.spiel.film(m.f[0], m.f[1] || {}, String(m.f[2]), function () { N.A.zeige(true); N.A.hinweis("Warte auf " + root.JumpEsc(X.chef()) + " …"); }); }; return;
        case "los": if (lauf && m.nr === lauf.nr) { lauf.los = 1; if (lauf.f) gehLos(); } return; case "w": uhr(m); return; case "jagdende": if (lauf && m.nr === lauf.nr) N.spiel.jagdEnde(); return; case "voll": voll(m); return;
      }
      if (m.t !== "sieg" && !ganz(m.i, 0, 3) || m.i === eigen) return; spielpost(m);
    }
    function gegangen(i) { if (!team || !team[i] || weg[i]) return; weg[i] = 1; melde("netz", name(i) + " ist weg", "Der Platz bleibt frei."); if (lauf && lauf.st) lauf.st.h[i].fort = 1; if (staende) { staende.push(null); if (staende.length >= team.length) fange(); } }
    function kommtWieder(i, k, n) {
      platz[i] = k; weg[i] = 0; var gl = lauf && n === lauf.nr && lauf.st && N.spiel.lage !== "karte", G = N.spiel; s.sendAn(k, { t: "team", l: team, fern: 1, s: ohneWege(N.gruppe.stand), nr: lauf && G.lage !== "karte" ? lauf.nr : 0, ort: N.karte.ort, weg: weg }); if (gl) { lauf.st.h[i].fort = 0; s.sendAn(k, vollPost()); } else if (lauf) weg[i] = 1; s.sendAusser(k, { t: "wieder", i: i, nr: gl ? lauf.nr : 0 }); melde("netz", name(i) + " ist wieder da"); sagRaum();
    }
    function wunsch(i, m) { if (m.was === "weiter") melde("zwei", name(i), "möchte weiter"); else if (PF.DEF[m.id]) melde("zwei", name(i), "schlägt " + m.id + " " + PF.DEF[m.id].name + " vor"); }
    X.frage = function (id, was) { if (!X.gast()) return false; if (id || was) { s.send({ t: "wunsch", id: id || "", was: was || "" }); melde("zwei", "Vorgeschlagen", X.chef() + " entscheidet."); } return true; };
    X.ort = function (id) { if (X.host() && !staende && N.gruppe) s.send({ t: "ort", id: id }); };

    /* ---------- Level gemeinsam starten ---------- */
    X.start = function (w, def) {
      if (!an() || w.fern) return true; if (w.modus === "kino" || w.modus === "probe") { melde("netz", "Nicht im Raum", "Verlasst zuerst den Raum."); return false; } if (gast) { X.frage(w.id, w.id ? "" : "weiter"); return false; }
      w.nr = ++nr; w.filme = w.film === false || w.halt ? [] : N.spiel.filmliste(def, N.gruppe.stand, w.modus || "kampagne", N.spiel.spieler()); weg = weg.map(function (x, i) { return i && s.gaeste().indexOf(platz[i]) < 0 ? 1 : 0; });
      s.send({ t: "level", nr: w.nr, id: w.id, jagd: w.keim, tag: w.datum, bau: w.modus === "bau" ? { plan: def.plan, welt: def.welt, name: def.name } : null, halt: w.halt || null, filme: w.filme, weg: weg }); return true;
    };
    function fernLevel(m) {
      var w = { fern: 1, nr: m.nr, filme: Array.isArray(m.filme) ? m.filme.filter(function (f) { return f && root.JumpDrehbuch[f[0]]; }).slice(0, 4) : [], halt: PF.halt(m.halt) }; if (Array.isArray(m.weg)) weg = team.map(function (_, i) { return m.weg[i] ? 1 : 0; });
      if (PF.DEF[m.id]) w.id = m.id; else if (ganz(m.jagd, 1, 1e9)) { w.def = D.jagd(m.jagd); w.modus = "jagd"; } else if (/^\d{4}-\d\d-\d\d$/.test(m.tag)) { w.def = D.tag(m.tag); w.modus = "tag"; w.datum = m.tag; } else if (m.bau && D.gueltig(m.bau.plan)) { w.def = D.eigen(m.bau.plan, ganz(m.bau.welt, 1, 6) ? m.bau.welt : 1); w.def.name = text(m.bau.name, "Eigene Strecke"); w.modus = "bau"; } else return; N.spiel.starte(w);
    }
    X.level = function (R, L, st) { lauf = { nr: R.w.nr, R: R, L: L, st: st, da: [], los: 0, f: null, t: 0, n: 0, post: [], buf: [], ver: [], q: [] }; diff = 0; st.h.forEach(function (h, i) { lauf.buf[i] = []; lauf.q[i] = []; lauf.ver[i] = 0.1; if (weg[i]) h.fort = 1; }); lauf.frist = R.w.filme && R.w.filme.length ? 80 : 25; };
    /* aufgebaut und Filme gesehen: warten, bis alle so weit sind */
    X.bereit = function (f) { lauf.f = f; lauf.t = 0; if (gast) { s.send({ t: "bereit", nr: lauf.nr }); if (lauf.los) gehLos(); } else { lauf.da[0] = 1; pruefe(); } };
    function fehlen() { return team.filter(function (_, i) { return !weg[i] && !lauf.da[i]; }).map(function (q) { return q.n; }); } function pruefe() { if (gast || !lauf || !lauf.f) return; if (!fehlen().length || lauf.t > lauf.frist) { s.send({ t: "los", nr: lauf.nr }); lauf.los = 1; gehLos(); } }
    function gehLos() { var f = lauf.f; lauf.f = null; N.A.hinweis(""); f(); }

    /* ---------- im Level ---------- */
    function spielpost(m) { if (!lauf || m.nr !== lauf.nr) return; if (m.t === "h") probe(m.i, m.d); else if (m.t === "g") { if (m.n === "*") N.B.zusammen(); else if (typeof m.n === "string" && root.JumpGesten && N.B.akt[m.i]) try { N.B.geste(m.i, m.n); } catch (e) {} } else lauf.post.push(m); }
    function probe(i, d) {
      if (!Array.isArray(d) || d.length < 17 || !d.every(zahl)) return; var b = lauf.buf[i], st = lauf.st; if (d[1] < st.runde) return; var z = b[b.length - 1]; if (z && z[1] === d[1] && d[0] <= z[0]) return; if (z && z[1] < d[1]) b.length = 0; b.push(d); if (b.length > 40) b.shift();
      if (d[1] === st.runde) { var v = klemm(st.t - d[0], -0.1, 1); lauf.ver[i] += (v - lauf.ver[i]) * (v > lauf.ver[i] ? 0.3 : 0.02); }
    }
    function meine(st) { var h = st.h[eigen], f = (h.gr ? 1 : 0) | (h.gl ? 2 : 0) | (h.stp ? 4 : 0) | (h.dash > 0 ? 8 : 0) | (h.blase ? 16 : 0) | (h.tot > 0 ? 32 : 0) | (h.ziel ? 64 : 0) | (h.frei > 0 ? 128 : 0); return [Math.round(st.t * 1e4) / 1e4, st.runde, rund(h.x), rund(h.y), rund(h.vx), rund(h.vy), h.dir, f, h.r, Math.round(h.rt * 1e4) / 1e4, h.hk, rund(h.ha), rund(h.hw), rund(h.hs), h.auf, h.wand, h.tode]; }
    function verzug(i) { return klemm(lauf.ver[i] + 0.06, 0.07, 0.4); }
    /* ein Mitspieler zur Zeit z: zwischen zwei Proben, kurz auch darüber hinaus */
    function stelle(L, st, i) {
      var b = lauf.buf[i], h = st.h[i], z = st.t - verzug(i); if (h.fort) return; while (b.length && b[0][1] < st.runde) b.shift(); while (b.length > 1 && b[1][0] <= z && b[1][1] === st.runde) b.shift(); var a = b[0], c = b[1], x, y, u; if (!a || a[1] !== st.runde) return; x = a[2]; y = a[3];
      if (c && c[1] === a[1] && z > a[0]) { u = (z - a[0]) / (c[0] - a[0]); if (Math.abs(c[2] - x) + Math.abs(c[3] - y) < 6) { x += (c[2] - x) * u; y += (c[3] - y) * u; h.rt = a[8] === c[8] ? a[9] + (c[9] - a[9]) * u : a[9]; h.ha = a[11] + (a[10] === c[10] ? (c[11] - a[11]) * u : 0); } } else { h.rt = a[9]; h.ha = a[11]; if (z > a[0] && !(a[7] & 112)) { u = Math.min(0.15, z - a[0]); x += a[4] * u; if (!(a[7] & 1)) y += a[5] * u; } }
      var f = a[7], p = L.p[a[14]]; if (f & 1 && p && p.mv) { var n = K.lage(p, st.t), v = K.lage(p, Math.min(z, a[0] + 0.15)); x += n[0] - v[0]; y += n[1] - v[1]; } h.x = x; h.y = y; h.vx = a[4]; h.vy = a[5]; h.dir = a[6] < 0 ? -1 : 1; h.gr = f & 1; h.gl = f & 2 ? 1 : 0; h.stp = f & 4 ? 1 : 0; h.dash = f & 8 ? 0.1 : 0; h.blase = f & 16 ? 1 : 0; h.tot = f & 32 ? 0.3 : 0; if (f & 64) h.ziel = 1; h.frei = f & 128 ? 0.3 : 0; h.r = L.r[a[8]] ? a[8] : -1; h.hk = L.h[a[10]] ? a[10] : -1; h.hw = a[12]; h.hs = a[13]; h.auf = p ? a[14] : -1; h.wand = a[15]; h.tode = a[16];
    }
    /* fremde Ereignisse: jedes darf zu spät oder doppelt kommen */
    function wirke(L, st, i, e, r) {
      if (!e || !EIGEN.test(e.k) || !zahl(e.x) || !zahl(e.y)) return; var o = e.o, h = st.h[i], alt = r < st.runde; e.i = i;
      switch (e.k) {
        case "muenze": if (!L.m[o] || st.muenz[o]) return; st.muenz[o] = 1; st.n++; st.p += e.w === 2 ? 2 : 1; break;
        case "koenig": if (!L.q[o] || st.koen[o]) return; st.koen[o] = 1; st.kg = 5; st.p += 5; break;
        case "kern": if (!L.k[o] || st.kern.indexOf(o) >= 0) return; st.kern.push(o); e.n = st.kern.length; break;
        case "schalter": if (!L.s[o] || st.tor[L.s[o].id]) return; st.tor[L.s[o].id] = 1; break;
        case "check": if (!L.c[o] || o <= st.ckn) return; st.ckn = o; st.ck = [L.c[o][0], L.c[o][1]]; break;
        case "glas": case "luke": if (!L.p[o] || st.weg[o]) return; st.weg[o] = 1; break;
        case "impuls": if (!L.r[o] || st.impuls[o]) return; K.impuls(L, st, i, o); return;
        case "orb": if (alt || !L.o[o]) return; st.orb[o] = 2.5; break; case "wackelt": if (alt || !L.p[o] || st.br[o]) return; st.br[o] = 0.55; break;
        case "gegner": if (alt || !L.g[o] || st.geg[o]) return; st.geg[o] = L.g[o].mv || L.g[o].zeit !== undefined ? 2.5 : 99; break; case "warnung": if (alt || !L.f[o] || st.met[o] !== undefined) return; st.met[o] = 0; break;
        case "tod": st.tode++; h.tot = 0.3; h.r = h.hk = -1; break; case "ziel": h.ziel = 1; break;
        case "stampf": st.ev.push(e); if (!alt) K.gemeinsam(L, st, i, e.x, e.y, zahl(e.g) ? e.g : st.geh); return;
        case "feder": if (!L.p[o]) return; break; case "seil": if (!L.h[o]) return; break; case "schiene": if (!L.r[o]) return; break; case "hopp": if (!st.h[o]) return; break;
      } st.ev.push(e);
    }
    function neueRunde(L, st, m) { if (!ganz(m.r, 1, 1e6) || m.r <= st.runde) return; var h = st.h[eigen]; K.allesZurueck(L, st); st.runde = m.r; if (L.auto && zahl(m.z)) { st.t = m.z + rtt / 2; st.ev.push({ k: "zeit", t: st.t }); } if (!h.ziel && (L.auto || h.tot > 0 || h.blase)) K.zurueck(L, st, eigen); }
    X.schritt = function (L, st, e, R) {
      var r = st.runde, i, m, l; K.schritt(L, st, e, eigen); l = st.ev.filter(function (q) { return (q.i === undefined || q.i === eigen) && EIGEN.test(q.k); });
      if (l.length) s.send({ t: "e", nr: lauf.nr, i: 0, z: rund(st.t), r: st.runde, l: l.map(function (q) { var o = {}; for (var k in q) o[k] = typeof q[k] === "number" ? rund(q[k]) : q[k]; if (q.k === "stampf") o.g = rund(st.geh); return o; }) });
      if (st.runde !== r) s.send({ t: "runde", nr: lauf.nr, i: 0, r: st.runde, z: st.t }); if (!gast) st.ev.forEach(function (q) { if (q.k === "sieg") s.send({ t: "sieg", nr: lauf.nr, geh: st.geh, tode: st.tode, kern: st.kern, p: st.p, n: st.n, takt: R.takt, fl: R.flussMax, zu: st.zu }); });
      if (++lauf.n % 3 === 0) s.sendFast({ t: "h", nr: lauf.nr, i: 0, d: meine(st) }); if (!gast && lauf.n % 6 === 0) s.sendFast({ t: "w", nr: lauf.nr, r: st.runde, z: st.t, g: st.geh, kg: st.kg, zu: st.zu, b: st.boss ? [rund(st.boss.x), st.boss.hp, st.boss.st, st.boss.an] : 0 });
      while ((m = lauf.post.shift())) { if (m.t === "e") { if (Array.isArray(m.l)) lauf.q[m.i].push(m); } else if (m.t === "runde") neueRunde(L, st, m); else if (m.t === "sieg" && gast) { for (i = 0; i < st.h.length; i++) leere(L, st, i, true); sieg(L, st, R, m); } }
      for (i = 0; i < st.h.length; i++) if (i !== eigen) { stelle(L, st, i); leere(L, st, i); }
    };
    function leere(L, st, i, alles) { var q = lauf.q[i], z = st.t - verzug(i); while (q.length && (alles || q[0].r !== st.runde || q[0].z <= z || q[0].z > st.t + 2)) { var m = q.shift(); m.l.slice(0, 60).forEach(function (e) { wirke(L, st, i, e, m.r); }); } }
    function sieg(L, st, R, m) { if (st.won) return; ["geh", "tode", "p", "n"].forEach(function (k) { if (zahl(m[k])) st[k] = m[k]; }); if (Array.isArray(m.kern)) st.kern = m.kern.filter(function (n) { return !!L.k[n]; }); if (zahl(m.takt)) R.takt = m.takt; if (zahl(m.fl)) R.flussMax = m.fl; st.zu = m.zu ? 1 : 0; st.won = true; st.h.forEach(function (h) { if (!h.fort) { h.ziel = 1; h.blase = h.tot = 0; } }); st.ev.push({ k: "sieg", x: L.ziel[0], y: L.ziel[1] }); }
    /* die Uhr des Gastgebers gilt; kleine Abweichungen holt das Tempo auf */
    function uhr(m) {
      if (!lauf || m.nr !== lauf.nr || !zahl(m.z) || !zahl(m.g)) return; var st = lauf.st, v = rtt / 2, b = st.boss; if (m.r !== st.runde || st.won || N.spiel.lage !== "spiel") return; var a = m.z + v - st.t; if (Math.abs(a) > 0.4) { st.t += a; st.geh = m.g + v; diff = 0; } else { diff += (a - diff) * 0.2; if (Math.abs(m.g + v - st.geh) > 0.6) st.geh = m.g + v; }
      if (m.zu && !st.zu) { st.zu = 1; lauf.entwischt = 1; } if (b && Array.isArray(m.b) && !b.tot) { if (m.b[3] && !b.an) { b.an = 1; lauf.boss = 1; } if (m.b[1] === b.hp && zahl(m.b[0])) { var d = m.b[0] - b.x; b.x += Math.abs(d) > 5 ? d : d * 0.15; } }
    }
    X.tempo = function () { return gast ? 1 + klemm(diff * 0.6, -0.08, 0.08) : 1; };
    /* Ereignisse, die nur der Gastgeber auslöst und die Uhr mitbringt */
    X.nachgereicht = function (st) { if (!lauf) return; if (lauf.boss) { lauf.boss = 0; st.ev.push({ k: "boss", x: st.boss.x, y: 0 }); } if (lauf.entwischt) { lauf.entwischt = 0; st.ev.push({ k: "entwischt" }); } };
    function liste(o) { return Object.keys(o).map(Number); } function vollPost() { var st = lauf.st; return { t: "voll", nr: lauf.nr, r: st.runde, z: st.t, m: liste(st.muenz), w: liste(st.weg), tor: Object.keys(st.tor), im: liste(st.impuls), ko: liste(st.koen), kern: st.kern, ckn: st.ckn, p: st.p, tode: st.tode, hp: st.boss ? st.boss.hp : 0, fort: st.h.map(function (h) { return h.fort; }) }; }
    function voll(m) {
      if (!lauf || m.nr !== lauf.nr) return; var L = lauf.L, st = lauf.st; [["m", "muenz", L.m], ["w", "weg", L.p], ["im", "impuls", L.r], ["ko", "koen", L.q]].forEach(function (q) { if (Array.isArray(m[q[0]])) m[q[0]].forEach(function (n) { if (q[2][n]) st[q[1]][n] = 1; }); }); if (Array.isArray(m.tor)) m.tor.forEach(function (n) { st.tor[n] = 1; }); if (Array.isArray(m.kern)) m.kern.forEach(function (n) { if (L.k[n] && st.kern.indexOf(n) < 0) st.kern.push(n); }); st.n = Object.keys(st.muenz).length; if (zahl(m.p)) st.p = Math.max(st.p, m.p); if (zahl(m.tode)) st.tode = Math.max(st.tode, m.tode); if (L.c[m.ckn] && m.ckn > st.ckn) { st.ckn = m.ckn; st.ck = L.c[m.ckn].slice(0, 2); }
      if (st.boss && zahl(m.hp)) st.boss.hp = Math.min(st.boss.hp, m.hp); if (Array.isArray(m.fort)) st.h.forEach(function (h, i) { if (i !== eigen) h.fort = m.fort[i] ? 1 : 0; }); if (m.r > st.runde) lauf.post.push({ t: "runde", i: 0, r: m.r, z: m.z, nr: lauf.nr }); N.B.abgleich(st);
    }
    /* aus der Pause zur Laterne: der eigene Held wird zur Lichtblase, niemand sonst muss zurück */
    X.runde = function () { var h = lauf.st.h[eigen]; if (h.tot > 0 || h.blase || h.ziel) return; h.r = h.hk = -1; h.stp = 0; h.vx = h.vy = 0; h.tot = 0.02; };
    X.geste = function (n) { if (lauf) s.send({ t: "g", nr: lauf.nr, i: 0, n: n }); };
    X.jagdende = function () { if (X.host()) s.send({ t: "jagdende", nr: lauf.nr }); };
    X.film = function (f) { if (X.host()) s.send({ t: "film", f: f }); };
    /* Gastgeber holt alle auf die Karte; ein Gast geht nur mit */
    X.raus = function (id) { if (!an()) return; if (!gast) s.send({ t: "karte", id: id, s: ohneWege(N.gruppe.stand) }); lauf = null; };

    /* ---------- jedes Bild ---------- */
    X.tick = function (dt) {
      if (!s) return; var G = N.spiel; if (offenF && G.lage !== "laden") { var f = offenF; offenF = null; f(); } if (staende && (standT -= dt) <= 0) fange(); if (gast && (pingT -= dt) <= 0) { pingT = 1; s.sendFast({ t: "p", a: performance.now() }); }
      if (zielOrt && X.gast() && N.karte.an && N.karte.art === "karte" && !N.menue.offen && !N.karte.wechsel) { var z = zielOrt; zielOrt = ""; if (z !== N.karte.ort) { if (+z[0] === N.karte.welt) N.karte.waehle(z, 1); else N.karte.oeffne(z); } }
      if (lauf && lauf.f) { var vor = lauf.t; lauf.t += dt; if (vor < 1.2 && lauf.t >= 1.2) { if (N.A.zu) N.A.vorhang(false); N.A.zeige(true); var l = gast ? [] : fehlen(); N.A.hinweis("Warte auf " + (l.length ? l.map(root.JumpEsc).join(", ") : "die anderen") + " …"); } if (!gast && lauf.t > lauf.frist) pruefe(); }
    };
    /* Reiter im Hintergrund: der Browser malt nicht mehr, die Welt läuft trotzdem weiter */
    setInterval(function () { var t = performance.now(); if (!document.hidden || !an()) { verborgen = t; return; } var d = Math.min(3, (t - verborgen) / 1000); verborgen = t; while (d > 0) { X.tick(0.1); N.spiel.bild(Math.min(0.1, d)); d -= 0.1; } }, 250);
    X.zustand = function () { return { lauf: lauf, team: team, eigen: eigen, gast: gast, rtt: rtt, diff: diff, weg: weg, s: s }; };
    /* Wer von der Spieleseite kommt, hat dort schon Name und Figur gewählt: nicht noch einmal fragen. */ function vonSpieleseite() { try { var g = JSON.parse(localStorage.getItem("abanProfile")), p = g.liste.filter(function (x) { return x.id === g.aktiv; })[0]; if (p && p.name) N.P.neu(String(p.name).slice(0, 14), Math.max(0, Math.min(3, Math.floor(p.bild / 6) || 0))); } catch (e) {} }
    N.nachOeffnen = (function (alt) { return function () { if (alt) alt(); var c = N.frage.raum, auf = /^[A-HJ-NP-Z]{4}$/.test(N.frage.gastgeber || ""); if (c || auf) { var q = auf ? { auf: 1 } : { code: c, server: N.frage.server }; if (!N.P.aktiv()) vonSpieleseite(); if (N.P.aktiv()) N.menue.zeige("raum", q); else N.menue.zeige("neu", { danach: "raum", daten: q }); } }; })(N.nachOeffnen);
    return X;
  };

  /* ---------- Blatt "raum": vier Figuren auf der Bühne, darunter Code und Einladung ---------- */
  root.JumpRaum = function (N) {
    var M = N.menue, d = document, Z = root.JumpZeichen, esc = root.JumpEsc;
    M.blatt("raum", function (e, q) {
      var X = N.netz, p = N.P.aktiv(), S4 = [0, 1, 2, 3], vorher = N.karte.art === "karte" ? "karte" : "titel", kleid = {}, stand = ""; M.kopf(e, "Online zusammen"); N.karte.ansicht("wahl", { neu: { zahl: 4, art: S4, satz: p.satz.slice(), spur: p.spur.slice() }, wer: 0 }); N.karteFremd = 1; N.karte.wahlen = {};
      var felder = S4.map(function (k) { var b = M.E("div", "sitz", '<button type="button" class="s-knopf"></button>', e), kn = b.firstChild; kn.dataset.still = 1; kn.addEventListener("click", function () { if (X.phase === "lobby" && X.nimm(k)) { S.ruf("hallo", k, 0, 0.7); N.karte.freude(k); } }); return { e: b, b: kn }; }), li = M.E("div", "s-leiste r-leiste", "", e);
      function wer(k) { return X.phase === "lobby" ? X.leute.filter(function (o) { return o.a === k; })[0] : null; }
      function male() {
        var w = {}; felder.forEach(function (f, k) { var o = wer(k), ich = o && o.w === X.ich; w[k] = o ? ich ? 2 : 1 : 0; f.e.className = "sitz" + (o ? " da" : "") + (ich ? " ok" : ""); f.e.style.setProperty("--f", N.spiel.FARBE[k]); f.b.innerHTML = "<b>" + (o ? esc(o.n) : FN[k]) + "</b><small>" + (o ? ich ? "du" : FN[k] : X.phase === "lobby" ? "frei" : "") + "</small>"; f.b.disabled = !!o && !ich; if (o) { var c = o.s + "|" + o.u; if (kleid[k] !== c) { if (kleid[k] === undefined || k in kleid) N.B.umziehen(k, o.s, o.u); if (kleid[k] === undefined && !ich) { N.karte.freude(k); S.ruf("hallo", k, 0, 0.8); } kleid[k] = c; } } else delete kleid[k]; }); N.karte.wahlen = w; e.classList.toggle("still", X.phase === "team" || X.phase === "wartet");
        var neu = X.phase + "|" + X.code + "|" + X.leute.length + "|" + (X.sucht || "") + X.fehler + "|" + X.gastModus; if (neu === stand) return; stand = neu; li.innerHTML = ""; var r;
        if (X.phase === "lobby") {
          var ich = X.leute.filter(function (o) { return o.w === X.ich; })[0], host = ich && ich.k === 0; M.E("p", "r-code", "<small>Code</small><b>" + X.code.split("").map(function (c) { return "<i>" + esc(c) + "</i>"; }).join("") + "</b>", li); r = M.E("div", "reihe", "", li);
          if (host) { M.knopf(r, { t: "Einladen", z: "teilen", k: X.leute.length < 2 ? "gelb" : "", fokus: X.leute.length < 2, f: function () { N.teile("Spiel mit mir Neon Jump. Der Raum heisst " + X.code + ".", link(), function (t) { hin.textContent = t; }); } }); M.knopf(r, { t: "QR-Code", z: "karte", k: "matt", f: qr }); var lo = M.knopf(r, { t: "Los geht's", z: "spiel", k: "gross", f: function () { X.los(); } }); lo.disabled = X.leute.length < 2; if (!lo.disabled) lo.focus(); }
          var hin = M.E("p", "r-hin", host ? X.leute.length < 2 ? "Schick den Code. Drei Plätze sind frei." : X.leute.length < 4 ? "Noch " + (4 - X.leute.length === 1 ? "ein Platz" : 4 - X.leute.length + " Plätze") + " frei. Tippe auf eine Figur, um zu wechseln." : "Alle vier sind da." : esc(X.chef()) + " startet. Tippe auf eine freie Figur, um zu wechseln.", li); hin.setAttribute("role", "status");
        } else if (X.phase === "verbinde" || X.phase === "wartet" || X.phase === "team") M.E("p", "r-hin gross", X.phase === "verbinde" ? X.sucht || "Verbinde …" : X.phase === "wartet" ? "Die anderen spielen schon. " + esc(X.chef()) + " kann dich in den Raum holen." : q.laeuft ? "Das Level läuft noch. Beim nächsten bist du wieder dabei." : "Gleich geht es los …", li).setAttribute("role", "status");
        else { r = M.E("div", "r-wahl", "", li); M.knopf(r, { t: "Raum öffnen", s: "Du bekommst einen Code", z: "plus", k: "gelb breit", fokus: 1, f: function () { X.oeffne(); } }); var f = M.E("form", "r-form", '<label><span>Code</span><input type="text" maxlength="4" autocomplete="off" autocapitalize="characters" spellcheck="false" enterkeyhint="go" aria-label="Code aus vier Buchstaben" placeholder="ABCD"></label>', r), i = f.querySelector("input"); var b = M.knopf(f, { t: "Beitreten", z: "rechts", k: "blau" }); b.type = "submit"; i.addEventListener("input", function () { i.value = i.value.toUpperCase().replace(/[^A-Z]/g, ""); }); f.addEventListener("submit", function (x) { x.preventDefault(); X.betrete(i.value); }); if (X.fehler) M.E("p", "r-hin fehler", esc(X.fehler), li).setAttribute("role", "alert"); }
      }
      function link() { var z = X.zustand().s; return root.location.origin + root.location.pathname + "?raum=" + X.code + (z && z._broker !== undefined && z._broker !== null ? "&server=" + z._broker : ""); }
      function qr() { function male() { if (typeof root.qrcode !== "function" || e.querySelector(".r-qr")) return; var k = M.E("button", "r-qr", "", e), c = M.E("canvas", "", "", k), g = root.qrcode(0, "Q"), n, a, b, x; k.type = "button"; k.setAttribute("aria-label", "QR-Code schliessen"); g.addData(link(), "Byte"); g.make(); n = g.getModuleCount(); c.width = c.height = (n + 8) * 6; x = c.getContext("2d"); x.fillStyle = "#fff"; x.fillRect(0, 0, c.width, c.height); x.fillStyle = "#170d2b"; for (a = 0; a < n; a++) for (b = 0; b < n; b++) if (g.isDark(a, b)) x.fillRect((b + 4) * 6, (a + 4) * 6, 6, 6); M.E("span", "", "Mit der Handykamera scannen", k); k.addEventListener("click", function () { k.remove(); }); k.focus(); } if (root.qrcode) male(); else { var c = d.createElement("script"); c.src = "/js/vendor/qrcode-generator.js"; c.onload = male; d.head.appendChild(c); } }
      if (q.auf) { delete q.auf; X.oeffne(); } else if (q.code) { var c = q.code, sv = q.server; delete q.code; X.betrete(c, sv); } else if (!q.drin && !X.phase) X.fehler = ""; X.male = male; male();
      return { zu: function () { if (X.male === male) X.male = null; N.karte.wahlen = null; }, tick: function () { var h0 = N.karte.held(0), h1 = N.karte.held(1); if (!h1) return; var br = Math.abs(N.B.bild(h1.x, 0, 0)[0] - N.B.bild(h0.x, 0, 0)[0]); felder.forEach(function (f, k) { var h = N.karte.held(k); if (!h) return; var x = N.B.bild(h.x, h.y - 0.95, 0.3); f.e.style.width = klemm(br - 8, 76, 190).toFixed(0) + "px"; f.e.style.transform = "translate(" + x[0].toFixed(1) + "px," + x[1].toFixed(1) + "px) translateX(-50%)"; }); }, zurueck: function () { var z = e.querySelector(".r-qr"); if (z) { z.remove(); return true; } X.schliesse(); N.gruppe = null; N.karte.ansicht(vorher, { zurueck: 1 }); N.karteFremd = 0; return false; } };
    });
  };
})(window);
