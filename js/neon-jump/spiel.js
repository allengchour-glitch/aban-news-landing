/* Neon Jump · Kampagne: Ablauf. Lädt Level, spielt Filme, rechnet in festen Schritten, speichert an Laternen, wertet aus.
   N hält die Teile zusammen: B Bühne, F Film, T Ton, I Eingabe, A Anzeige, P Profile, menue, karte, netz */
(function (root) {
  "use strict";
  var K = root.JumpKern, D = root.JumpLevel, PF = root.JumpProfil, S = root.JumpKlang, LF = root.JumpLaeufe, DREH = root.JumpDrehbuch, DT = K.DT, HH = K.HH;
  function klemm(x, a, b) { return x < a ? a : x > b ? b : x; } function wahl(l) { return l[Math.floor(Math.random() * l.length)]; } function schluessel(o) { return Object.keys(o).map(Number); }
  var FARBE = ["#ff8a4c", "#35d6e6", "#b6f25a", "#ff5f7a"];
  /* Tasten, die ein Level neu verlangt: Kennung aus der Eingabe, Text */
  var NEU = { "1-1": [["l", "r"], "laufen", ["s"], "springen"], "1-2": [["s", "s"], "zweimal springen"], "1-3": [["s"], "löst dich von der Schiene", ["u"], "in der Luft: Stampfer"], "1-4": [["d"], "Dash", ["s"], "löst den Schwung"], "2-4": [["s"], "an der Wand abspringen"], "4-1": [["s"], "im Fallen halten: gleiten"] };

  root.JumpSpiel = function (N) {
    var G = { lage: "leer", lauf: null, FARBE: FARBE }, B = N.B, F = N.F, T = N.T, I = N.I, A = N.A, R = null, L = null, st = null, rest = 0, alt = [], vis = [], pauseT = 0, stern = null, zaehl = 0, warte = [];
    function profil() { return N.P.aktiv(); }
    function nach(t, f) { var q = { t: t, f: f }; warte.push(q); return q; } function warteWeg() { warte.length = 0; }

    /* wer spielt: allein läuft ein Begleiter mit; zusammen kommt die Gruppe aus dem Beitritt oder aus dem Raum */
    G.spieler = function () {
      var p = profil(), g = N.gruppe, a, b; if (g) return { zahl: g.namen.length, namen: g.namen, art: g.art, satz: g.satz, spur: g.spur, eigen: g.eigen, netz: !!g.netz };
      a = p ? p.art : 0; b = a === 1 ? 0 : 1; return { zahl: 1, namen: [p ? p.name : "Spieler"], art: [a, b], satz: [p ? p.satz[a] : "funke", p ? p.satz[b] : "funke"], spur: [p ? p.spur[a] : "licht", p ? p.spur[b] : "licht"] };
    };
    G.stand = function () { return N.gruppe && N.gruppe.stand || profil(); };
    G.offen = function (id) { var s = G.stand(), p = profil(); if (!s) return id === "1-1"; return PF.offen(s, id) || !!p && PF.offen(p, id); };

    /* ---------- Level starten ----------
       w: {id | def, modus kampagne|tag|jagd|bau|probe, halt: Speicherpunkt, film: false = ohne Filme} */
    G.starte = function (w) {
      if (G.lage === "laden") return; var def = w.def || PF.DEF[w.id]; if (N.netz && !N.netz.start(w, def)) return; G.lage = "laden"; if (F.an) F.ende(); warteWeg(); I.stelle("film"); N.menue.weg(); var welt = D.WELT[def.welt - 1]; A.farben([welt.farbe, "#170d2b", "#5ff0ff", "#170d2b", "#ffd84a"]); A.ansageWeg();
      A.vorhang(true, function () { setTimeout(function () { baue(w, def); }, 30); });
    };
    function baue(w, def) {
      var q = G.spieler(), s = G.stand(), i, modus = w.modus || "kampagne", kampagne = modus === "kampagne"; N.karte.weg(); L = D.baue(kampagne && !def.tanz && N.P.G.einst.wild ? Object.assign({}, def, { wild: 1 }) : def); var nr = PF.IDS.indexOf(def.id), alt0 = kampagne && s && s.lv[def.id] || { g: 0 }; L.glimmer = nr < 0 ? 0 : nr * 3;
      L.k.forEach(function (o, j) { o.nr = L.glimmer + j; o.schon = !!(alt0.g >> j & 1); }); var h = w.halt, filme = w.kino ? [[w.kino[0], { welt: w.kino[3], rede: def.rede }, ""]] : w.filme ? w.filme : w.film === false || h ? [] : filmliste(def, s, modus, q); if (filme.length || L.boss) L.film = 1;
      R = G.lauf = { luft: [], luftBest: 0, def: def, L: L, modus: modus, zahl: q.zahl, namen: q.namen, art: q.art, eigen: q.eigen, netz: q.netz, s: s, w: w, frei: !L.tanz && !L.p.some(function (p) { return p.takt !== undefined; }), fluss: 0, flussMax: 0, flussT: 0, takt: 0, taktCk: 0, reihe: 0, reiheMax: 0, kette: [0, 0, 0, 0], kammer: {}, pfad: [], pfadOk: !h, hinter: [0, 0, 0, 0], stuerze: 0, tipp: 0, hilfe: false, schlaf: 0, ende: 0 };
      B.lade(L, { zahl: q.zahl, art: q.art, satz: q.satz, spur: q.spur, eigen: q.netz ? q.eigen : undefined }); st = R.st = K.neu(L, q.zahl); T.eigen = q.netz ? q.eigen : null; T.level(L, st); T.vorladen(L); I.tanz = !!L.tanz; stern = null;
      A.level(L, { boss: def.boss ? D.WELT[def.welt - 1].boss : "", jagd: modus === "jagd" }); A.koepfe(q.art.slice(0, q.zahl).map(function (a, j) { return { html: N.menue.gesicht(a, q.satz && q.satz[j] || "funke"), farbe: FARBE[a] }; })); A.namen(q.zahl > 1 ? q.namen.map(function (n, j) { return { name: n, farbe: FARBE[q.art[j]] }; }) : []);
      if (h) hole(h); if (R.netz) N.netz.level(R, L, st);
      if (N.nachBau) N.nachBau(R); if (w.kino) spieleFilme(filme, function () { G.raus(); }); else if (filme.length) spieleFilme(filme.slice(), function () { dran(true); }); else dran(false);
    }
    /* im Netz beginnt das Level erst, wenn alle so weit sind */
    function dran(nachFilm) { if (!R.netz) return los(nachFilm); B.film = null; B.kamera(null); B.neuStart(); ortet(true); B.schnitt(); G.lage = "warte"; N.netz.bereit(function () { los(nachFilm); }); } G.filmliste = filmliste;
    G.neueWelt = function (def) { return D.WELT[def.welt - 1]; };

    /* welche Filme vor dem Level laufen: jeder einmal, danach im Kino */
    function filmliste(def, s, modus, q) {
      var l = [], n = +def.id[2], w = def.welt, f = s && s.film || {}; if (!N.P.G.einst.filme || modus !== "kampagne") return l; function dazu(name, daten, merk) { if (!f[merk || name]) l.push([name, daten || {}, merk || name]); }
      if (def.id === "1-1") dazu("vorspann"); if (n === 1 && w === 6) dazu("morgen"); else if (n === 1 && w > 1) dazu("gebiet", { welt: w }, "gebiet" + w); if (q.zahl > 1 && !f.duo && !l.length) dazu("duo", { namen: q.namen }); if (n === 5) dazu("boss", { welt: w, rede: def.rede }, "boss" + w); else if (n === 7) dazu("truhe", { rede: def.rede, frist: def.frist }, "truhe" + w); else if (def.rede && def.rede.length) dazu("auftakt", { rede: def.rede, tanz: !!def.tanz, tor: n > 1 }, "rede" + def.id); return l;
    }
    function spieleFilme(l, fertig) {
      var q = l.shift(); if (!q) return fertig(); G.lage = "film"; I.stelle("film"); A.zeige(false); if (R) R.gesehen = q[2]; var dies = R; F.starte(DREH[q[0]], q[1], function () { if (R !== dies || G.lage !== "film") return; var s = G.stand(); if (s && q[2]) s.film[q[2]] = 1; if (F.abgebrochen) while (l.length) { q = l.shift(); if (s && q[2]) s.film[q[2]] = 1; } if (s) N.P.sichere(); spieleFilme(l, fertig); }); if (A.zu) A.vorhang(false);
    }
    /* ein einzelner Film auf der jetzigen Bühne */
    G.film = function (name, daten, merk, fertig) { spieleFilme([[name, daten || {}, merk]], fertig || function () {}); };

    /* ab jetzt läuft die Zeit */
    function los(nachFilm) {
      B.film = null; B.kamera(null); B.neuStart(); rest = 0; G.lage = "spiel"; ortet(true); I.stelle("spiel"); I.leeren(); T.los(st); B.zt = st.t; A.zeige(true); A.zeigeNamen(6); wege(); var d = R.def;
      if (!nachFilm) { B.schnitt(); st.h.forEach(function (h, i) { B.ereignis({ k: "zurueck", i: i, x: h.x, y: h.y }, st); }); if (A.zu) A.vorhang(false); }
      var w = D.WELT[d.welt - 1], k = NEU[d.id] || (L.tanz ? [["s"], "im Takt"] : null); A.ansage({ nr: R.modus === "kampagne" ? w.name + " · " + d.id : { tag: "Heute", jagd: "Endlos", bau: "Baukasten", probe: "Probelauf" }[R.modus] || "", name: d.name, text: I.geraet === "tipp" && d.id === "1-1" ? "Für hohe Sprünge gedrückt halten" : d.ziel, farbe: w.farbe, tasten: k && !R.w.halt && !(I.geraet === "tipp" && d.id === "1-1") ? tasten(k) : "", dauer: k && !R.w.halt ? 6 : 3.4 }); if (N.nachStart) N.nachStart(R);
    }
    function tasten(k) { var h = "", i; for (i = 0; i < k.length; i += 2) h += "<span>" + k[i].map(function (t) { return "<kbd>" + root.JumpEsc(I.taste(t)) + "</kbd>"; }).join("") + (k[i + 1] || "") + "</span>"; return h; } G.tasten = tasten;
    function ortet(neu) { st.h.forEach(function (h, i) { alt[i] = { x: h.x, y: h.y }; if (neu || !vis[i]) vis[i] = { x: h.x, y: h.y }; }); vis.length = st.h.length; }

    /* ---------- Speicherpunkt ---------- */
    function sichere() {
      if (R.modus !== "kampagne" || !R.s) return; R.s.halt = { id: R.def.id, ck: st.ck.slice(), ckn: st.ckn, t: st.t, geh: st.geh, p: st.p, tode: st.tode, kern: st.kern.slice(), muenz: schluessel(st.muenz), weg: schluessel(st.weg), tor: schluessel(st.tor), impuls: schluessel(st.impuls), koen: schluessel(st.koen), hp: st.boss ? st.boss.hp : 0, fluss: R.flussMax, takt: R.takt, zahl: R.zahl }; R.s.zuletzt = Date.now(); if (!N.P.sichere() && N.P.voll && !R.vollGesagt) { R.vollGesagt = 1; A.meldung("korb", "Speicher voll", "Der Spielstand kann hier nicht gesichert werden."); }
    }
    function hole(h) {
      st.ck = h.ck.slice(); st.ckn = Math.min(h.ckn, L.c.length - 1); st.geh = h.geh; st.t = h.t; st.p = h.p; st.tode = h.tode; st.kern = h.kern.filter(function (n) { return L.k[n]; }); h.muenz.forEach(function (n) { if (L.m[n]) st.muenz[n] = 1; }); st.n = Object.keys(st.muenz).length; ["weg", "tor", "impuls", "koen"].forEach(function (k) { h[k].forEach(function (n) { st[k][n] = 1; }); }); if (st.boss) st.boss.hp = klemm(h.hp, 1, st.boss.max); R.flussMax = h.fluss; R.takt = R.taktCk = h.takt; K.alleZurueck(L, st); st.ev = []; B.abgleich(st);
    }

    /* ---------- ein Rechenschritt ---------- */
    function schritt() {
      var e = [], i, h; for (i = 0; i < R.zahl; i++) { alt[i].x = st.h[i].x; alt[i].y = st.h[i].y; }
      if (R.netz) { e[R.eigen] = I.hol(0); if (e[R.eigen].g) gestik(R.eigen); } else for (i = 0; i < R.zahl; i++) { e[i] = I.hol(i); if (e[i].g) gestik(i); } if (N.tester) N.tester(e, st, L);
      var lokal = e[R.eigen || 0];
      if (lokal && (lokal.x || lokal.sn || lokal.d)) A.ansageWeg();
      var runde = st.runde; st.ev = []; if (R.netz) { N.netz.schritt(L, st, e, R); N.netz.nachgereicht(st); } else K.schritt(L, st, e); I.vorrat(st.h[R.eigen || 0]); var ev = st.ev; ev.forEach(ereignis); if (st.runde !== runde) neueRunde();
      for (i = 0; i < R.zahl; i++) { h = st.h[i]; if (h.gr) R.kette[i] = 0; if (Math.abs(h.x - alt[i].x) + Math.abs(h.y - alt[i].y) > 3) { alt[i].x = h.x; alt[i].y = h.y; } }
      if (R.flussT > 0 && (R.flussT -= DT) <= 0) flussEnde(); if (!R.netz && R.zahl > 1 && !st.won) nachzuegler();
      if (++zaehl % 6 === 0) { h = st.h[R.eigen || 0]; if (R.pfadOk && R.pfad.length < 1900) R.pfad.push([h.x - L.start[0], h.y - L.start[1]]); }
      L.v.forEach(function (o, n) { if (!R.kammer[n]) st.h.forEach(function (q) { if (q.x > o.x + 0.5 && q.x < o.x + o.w && q.y < o.y - 0.5 && q.y > o.y - o.h) { R.kammer[n] = 1; zaehle("kammer"); A.spruch("Geheime Kammer!", q.x, q.y + 1.8, "#ffd84a", "gross"); S.spiel("geist", { laut: 0.7 }); } }); });
      if (B.akt[R.eigen || 0] && B.akt[R.eigen || 0].ruhe > 24 && !R.schlaf) { R.schlaf = 1; zaehle("schlaf"); erfolge(); }
    }
    function zaehle(k, n) { var p = profil(); if (p) PF.zaehle(p, k, n); } function meiner(i) { return !R.netz || i === R.eigen; }
    function flussPlus(n) { if (L.tanz || st.won) return; R.fluss += n; R.flussT = 3.6; R.flussMax = Math.max(R.flussMax, R.fluss); } function flussEnde() { if (R.fluss >= 20) { var h = st.h[R.eigen || 0]; A.spruch("Fluss " + R.fluss, h.x, h.y + 1.6, R.fluss >= 60 ? "#ffd84a" : "#5ff0ff"); } R.fluss = 0; R.flussT = 0; }
    function neueRunde() { R.luft = []; B.abgleich(st); R.takt = R.taktCk; R.reihe = 0; if (stern) stern.i = 0; }

    /* zu weit hinten: die Lichtblase trägt nach vorn */
    function nachzuegler() { var b = B.blickfeld(); st.h.forEach(function (h, i) { if (!K.lebt(h) || !st.h.some(function (o, n) { return n !== i && K.lebt(o); })) { R.hinter[i] = 0; return; } var aus = Math.abs(h.x - b.x) > b.b + 0.5 || h.y < b.y - b.h - 1.5; R.hinter[i] = aus ? R.hinter[i] + DT : 0; if (R.hinter[i] > 0.9) { R.hinter[i] = 0; h.blase = 1; h.r = h.hk = -1; h.stp = 0; h.vx = h.vy = 0; ereignis({ k: "blase", i: i, x: h.x, y: h.y }); } }); }

    /* Geste: steht jemand daneben, dann zusammen, sonst allein */
    function gestik(i) { var a = B.akt[i], nah = B.akt.some(function (b, n) { return n !== i && b.da && Math.abs(b.x - a.x) < 3.2 && Math.abs(b.y - a.y) < 0.5; }); if (nah && B.gesteFrei() && B.zusammen()) { if (R.netz) N.netz.geste("*"); return; } var n = wahl(["winken", "tanz", "gitarre", "jubel", "salut", "lachen", "pirouette"]); B.geste(i, n); if (R.netz) N.netz.geste(n); S.ruf(wahl(["hallo", "juhu", "hihi"]), a.art, 0, 0.7); }
    G.geste = gestik;

    /* ---------- was ein Ereignis für den Ablauf heisst ---------- */
    // Ein Trick zählt einmal pro Flug. Erst eine sichere Landung gibt den Bonus.
    function flug(e, i) {
      if (L.tanz || st.won || i >= R.zahl) return;
      var k = e.k, moves = R.luft[i];
      if (k === "land" || k === "stampf") {
        R.luft[i] = null;
        if (!moves || moves.size < 2) return;
        var n = moves.size, bonus = 2 * n + (k === "stampf" ? 2 : 0);
        R.luftBest = Math.max(n, R.luftBest);
        flussPlus(bonus);
        var effekt = { k: "trick", x: e.x, y: e.y, i: i, n: n };
        B.ereignis(effekt, st);
        if (meiner(i)) {
          T.ereignis(effekt, st);
          A.spruch(n + " Tricks  +" + bonus, e.x, e.y + 2, n > 2 ? "#ffe050" : "#69ffff");
        }
      } else if (/^(sprung|tod|blase|zurueck|ziel)$/.test(k)) {
        R.luft[i] = null;
      } else if (/^(doppel|dash|segel|wand|feder|orb|seil|schiene|hopp)$/.test(k)) {
        if (!moves) moves = R.luft[i] = new Set();
        moves.add(k);
      }
    }
    function ereignis(e) {
      B.ereignis(e, st); T.ereignis(e, st); var i = e.i || 0, x = e.x, y = e.y, m = meiner(i), h = st.h[i];
      flug(e, i);
      switch (e.k) {
        case "muenze": flussPlus(1); break;
        case "gegner": R.kette[i]++; flussPlus(3); if (m) { zaehle("gegner"); I.ruettle(0.4, 30, i); var p = profil(); if (p) PF.hoechst(p, "kette", R.kette[i]); } if (R.kette[i] > 1) A.spruch(R.kette[i] + " in Folge", x, y + 1, "#ffd84a"); break;
        case "schiene": case "ende": case "seil": case "feder": flussPlus(2); if (e.k === "seil" && m) zaehle("seil"); break;
        case "orb": case "wand": case "glas": case "luke": flussPlus(1); break;
        case "koenig": flussPlus(5); if (m) zaehle("koenig"); A.spruch("Alles doppelt!", x, y + 1.4, "#ffd84a", "gross"); break;
        case "kern": flussPlus(5); A.spruch(e.n >= 3 ? "Alle Glimmer!" : "Glimmer " + e.n + " von " + L.k.length, x, y + 1.6, "#a2ee4a", "gross"); I.ruettle(0.6, 80, i); break;
        case "stampf": if (m) I.ruettle(0.7, 60, i); break;
        case "land": if (m && e.v < -24) I.ruettle(0.35, 35, i); break;
        case "zusammen": zaehle("zusammen"); flussPlus(8); A.spruch("Doppelwucht!", x, y + 2.4, "#ffd84a", "riesig"); I.ruettle(1, 160, 0); erfolge(); break;
        case "befreit": if (R.zahl > 1) { zaehle("retter"); A.spruch("Danke!", x, y + 1.4, FARBE[R.art[i]]); erfolge(); } break;
        case "hopp": A.spruch("Hopp!", x, y + 1.8, "#5ff0ff"); break;
        case "check": R.taktCk = R.takt; sichere(); R.stuerze = 0; if (R.modus === "kampagne") A.spruch("Gesichert", x, y + 4.4, "#a2ee4a"); break;
        case "boss": A.hinweis("<b>Lauf!</b>"); nach(1.7, function () { A.hinweis(""); }); break;
        case "impuls": I.ruettle(1, 140, i); flussPlus(6); break;
        case "bosstreffer": A.spruch("Treffer!", x + 6, y + 3, "#ffd84a", "riesig"); break;
        case "wut": A.spruch("Er wird wütend!", x + 6, y + 6, "#ff5a3c", "riesig"); I.ruettle(1, 200, 0); break;
        case "bosstot": I.ruettle(1, 260, 0); F.fall(); break;
        case "takt": if (e.g) { R.takt++; R.reihe++; R.reiheMax = Math.max(R.reiheMax, R.reihe); if (m) { if (e.g === 2 && R.reihe % 10 === 0) A.spruch(R.reihe + " im Takt!", x, y + 2, "#ffd84a", "gross"); else A.spruch(e.g === 2 ? "Genau!" : "Gut", x, y + 1.7, e.g === 2 ? "#5ff0ff" : "#fff"); } } else R.reihe = 0; break;
        case "daneben": R.reihe = 0; if (m) A.spruch("Verpasst", x, y + 1.7, "#cbbce8"); break;
        case "tod": if (m) { I.ruettle(0.8, 120, i); R.stuerze++; } if (R.zahl < 2) { R.fluss = 0; R.flussT = 0; } else R.fluss = Math.floor(R.fluss / 2); if (R.modus === "jagd" && !(R.netz && R.eigen) && !st.h.some(function (q) { return K.lebt(q); })) jagdEnde(); else if (R.stuerze === 4 && !R.hilfe && !R.tipp && wegWert()) { R.tipp = 1; nach(1.1, function () { hilfeAn(); A.hinweis("Folge dem goldenen Stern, er kennt den Weg."); nach(5, function () { A.hinweis(""); }); }); } break;
        case "entwischt": A.spruch("Entwischt!", h ? h.x + 5 : st.h[0].x + 5, st.h[0].y + 3, "#ff7a88", "riesig"); if (R.netz) { nach(1.2, function () { A.hinweis("Die Truhe ist weg. Lauft weiter, die Glimmer zählen."); nach(4, function () { A.hinweis(""); }); }); break; } nach(1.3, function () { if (!st.won) entwischt(); }); break;
        case "ziel": if (R.zahl > 1 && m && !st.h.every(function (q) { return q.ziel || q.fort; })) { A.hinweis("Warte auf die anderen …"); } break;
        case "sieg": gewonnen(); break;
      }
    }
    G.ereignis = function (e) { ereignis(e); };
    function erfolge() { var p = profil(); if (!p) return []; var l = PF.pruefe(p); l.forEach(function (q) { A.meldung("pokal", q[1], "+" + q[3] + " Funken", "erfolg"); }); if (l.length) N.P.sichere(); return l; } G.erfolge = erfolge;

    /* ---------- Wegstern: zeigt den Weg (gold) oder den eigenen Rekord (blau) ---------- */
    function wegWert() { return R.modus === "kampagne" && !L.tanz && LF.weg[R.def.id]; }
    function wege() { var l = R.s && R.s.lv[R.def.id]; if (stern) { B.scene.remove(stern.g); stern = null; } if (R.hilfe) { hilfeAn(); return; } if (R.modus === "kampagne" && !R.netz && N.P.G.einst.geist && l && l.w && !L.tanz && !R.w.halt) stern = macheStern("rekord", l.w, "#6fd8ff"); }
    function macheStern(art, w, f) {
      var s = new B.T.Shape(), n, q; for (n = 0; n < 10; n++) { q = n / 5 * Math.PI + Math.PI / 2; s[n ? "lineTo" : "moveTo"](Math.cos(q) * (n % 2 ? 0.17 : 0.4), Math.sin(q) * (n % 2 ? 0.17 : 0.4)); } var geo = new B.T.ExtrudeGeometry(s, { depth: 0.1, bevelEnabled: true, bevelThickness: 0.06, bevelSize: 0.06, bevelSegments: 2 }); geo.translate(0, 0, -0.05); var b = B.W.bau(); b.rein(geo, f, 0, 0, 1, 0.85, "#ffffff"); var g2 = b.fertig(), g = new B.T.Group(), m = new B.T.Mesh(g2, B.Q.stoff), k = new B.T.Mesh(g2, B.Q.kontur), sch = B.Q.schein(f, 2.6, 0.7); g.add(m, k, sch); B.scene.add(g); return { art: art, g: g, m: m, k: k, f: f, p: K.entpacke(w).map(function (q) { return [q[0] + L.start[0], q[1] + L.start[1]]; }), i: 0, x: L.start[0], y: L.start[1] + 2 };
    }
    function hilfeAn() { var w = wegWert(); if (!w) return false; if (stern) B.scene.remove(stern.g); stern = macheStern("weg", w, "#ffd84a"); R.hilfe = true; return true; }
    G.hilfe = function () { return R && !R.hilfe && !!wegWert(); }; G.hilfeAn = hilfeAn;
    function sternTick(dt) {
      if (!stern || st.won) { if (stern) stern.g.visible = false; return; } var p = stern.p, h = st.h[R.eigen || 0], q, i;
      if (stern.art === "rekord") { i = st.geh * 10; q = p[Math.min(p.length - 1, Math.floor(i))]; var q2 = p[Math.min(p.length - 1, Math.floor(i) + 1)], u = i % 1; q = [q[0] + (q2[0] - q[0]) * u, q[1] + (q2[1] - q[1]) * u + 0.2]; }
      else { /* nächster Punkt des Weges, dann 0,9 s voraus; wartet, wenn niemand kommt */ var best = 1e9, bi = stern.i; for (i = Math.max(0, stern.i - 25); i < Math.min(p.length, stern.i + 45); i++) { var a = Math.hypot(p[i][0] - h.x, (p[i][1] - h.y) * 0.7); if (a < best) { best = a; bi = i; } } if (best > 14) for (i = 0; i < p.length; i++) { a = Math.hypot(p[i][0] - h.x, p[i][1] - h.y); if (a < best) { best = a; bi = i; } } stern.i = bi; q = p[Math.min(p.length - 1, bi + 9)]; q = [q[0], q[1] + 0.5]; }
      var k = 1 - Math.exp(-dt * (stern.art === "weg" ? 7 : 24)); if (Math.hypot(q[0] - stern.x, q[1] - stern.y) > 20) k = 1; stern.x += (q[0] - stern.x) * k; stern.y += (q[1] - stern.y) * k; stern.g.visible = true; stern.g.position.set(stern.x, stern.y + Math.sin(B.zeit * 3) * 0.12, 0.5); stern.m.rotation.y = stern.k.rotation.y = B.zeit * 3.2; if (Math.random() < dt * 22) B.E.abfall(stern.x, stern.y, "licht");
    }

    /* ---------- Bild ---------- */
    function zeichneSpiel(echt) {
      var dt = echt, i, n = 0, vor = st.t; if (R.netz || !R.frei) { B.halt = 0; B.lupeT = 0; } if (B.halt > 0) { var h = Math.min(B.halt, dt); B.halt -= h; dt -= h; } if (B.lupeT > 0) { B.lupeT -= echt; dt *= B.lupe; } if (R.netz) dt *= N.netz.tempo();
      rest += dt; while (rest >= DT && n < 7 && G.lage === "spiel") { schritt(); rest -= DT; n++; } if (n >= 7) rest = 0; if (G.lage !== "spiel" && G.lage !== "ergebnis") return; if (R.frei && !L.tanz) T.schub(echt - (st.t - vor));
      var u = klemm(rest / DT, 0, 1); for (i = 0; i < R.zahl; i++) { vis[i].x = alt[i].x + (st.h[i].x - alt[i].x) * u; vis[i].y = alt[i].y + (st.h[i].y - alt[i].y) * u; }
      B.tick(Math.max(dt, 0.0005), st, vis, st.t - DT * (1 - u)); sternTick(dt); T.tick(echt, st, st.geh); A.tick(echt, st, { fluss: R.fluss, flussRest: R.flussT / 3.6, reihe: R.reihe, weite: weite(), eigen: R.eigen });
    }
    function weite() { var x = 0; st.h.forEach(function (h) { x = Math.max(x, h.x - L.start[0]); }); R.weit = Math.max(R.weit || 0, Math.floor(x)); return R.weit; }
    B.takt = function () { var s = T.schlag(); return s === null ? (B.zt || 0) * (L && L.bpm || K.BPM) / 60 : s; };
    G.bild = function (dt) {
      for (var i = warte.length - 1; i >= 0; i--) if (G.lage !== "pause" && (warte[i].t -= dt) <= 0) { var q = warte.splice(i, 1)[0]; q.f(); }
      if (G.lage === "spiel" || G.lage === "ergebnis" && !N.karte.an) { if (pauseT > 0) { pauseT -= dt; var z = Math.ceil(pauseT / 0.42); if (z !== R.zaehl) { R.zaehl = z; A.hinweis(z > 0 ? "<b>" + z + "</b>" : ""); if (z > 0) S.spiel("countdown", { laut: 0.6 }); } if (pauseT > 0) return true; T.pause(false); } zeichneSpiel(dt); return true; }
      if (G.lage === "film") { B.tick(dt); return true; } if (G.lage === "warte") { B.tick(dt, st, vis, st.t); return true; } return false;
    };

    /* ---------- Ende eines Laufs ---------- */
    function gewonnen() { A.hinweis(""); if (R.fluss) flussEnde(); I.ruettle(1, 200, 0); R.ende = 1; nach(R.def.boss ? 2.6 : 2.1, function () { if (R && st.won) ergebnis(); }); }
    function ergebnis() {
      var def = R.def, s = R.s, p = profil(), bits = 0, e, r = null, i; st.kern.forEach(function (n) { bits |= 1 << n; }); G.lage = "ergebnis"; I.stelle("menue"); A.zeige(false);
      e = { da: !st.zu, zeit: st.geh, sturz: st.tode, funken: L.m.length ? Math.round(100 * st.n / L.m.length) : 100, takt: L.tanz ? Math.min(100, Math.round(100 * R.takt / (L.tanz.length * R.zahl))) : 0, rest: L.frist ? L.frist - st.geh : 0, kern: bits, punkte: st.p, fluss: R.flussMax, weg: R.pfadOk && !R.netz && !L.tanz ? K.packe(R.pfad) : "" }; if (e.weg.length >= 4000) e.weg = "";
      if (R.modus === "kampagne") {
        globalThis.Sternpass?.punkt();
        var a = s.lv[def.id]; e.kern |= a ? a.g : 0; if (s !== p && p) { var pw = p.weit, ph = p.halt; r = PF.werte(p, def, e); p.weit = pw; p.halt = ph; } var rs = PF.werte(s, def, e); if (!r) r = rs; else { r.neu = rs.neu; r.b = rs.b; r.alt = rs.alt; r.best = rs.best; r.erst = rs.erst; } if (st.tode === 0) { zaehle("heil"); if (def.boss) zaehle("bossheil"); } if (L.tanz && e.takt === 100) zaehle("taktvoll"); if (R.zahl === 4) zaehle("vier"); if (p) PF.hoechst(p, "fluss", R.flussMax);
      } else if (R.modus === "tag") { r = PF.tag(p, R.w.datum || PF.datum(), st.geh); p.funken += st.p; r.lohn += st.p; }
      else if (R.modus === "bau") { zaehle("bau"); p.funken += Math.min(60, st.p); r = { lohn: Math.min(60, st.p) }; var b = p.bau[R.w.bau]; if (b && (!b.z || st.geh < b.z)) { r.best = !!b.z; b.z = Math.round(st.geh * 100) / 100; } } else r = { lohn: 0 };
      if (p) { p.zuletzt = Date.now(); if (s !== p) s.zuletzt = Date.now(); } var neu = erfolge(); N.P.sichere(); N.menue.zeige("ergebnis", { R: R, e: e, r: r, neu: neu });
    }
    function jagdEnde() { if (!R || R.ende) return; R.ende = 1; if (R.netz) N.netz.jagdende(); nach(1.2, function () { st.h.forEach(function (h) { h.tot = 99; }); var p = profil(), m = weite(), best = m > p.jagd, lohn = Math.floor(m / 10) + st.p; G.lage = "ergebnis"; G.fest = true; p.jagd = Math.max(p.jagd, m); p.funken += lohn; erfolge(); N.P.sichere(); I.stelle("menue"); A.zeige(false); T.aus(); S.musik("karte", { blende: 1.5 }); N.menue.zeige("jagdende", { m: m, best: best, rekord: p.jagd, lohn: lohn, p: st.p }); }); }
    G.jagdEnde = jagdEnde;
    function entwischt() { if (G.lage !== "spiel") return; G.lage = "pause"; I.stelle("menue"); T.pause(true); N.menue.zeige("entwischt", {}); }

    /* was nach dem Ergebnis kommt */
    G.naechstes = function () {
      var d = R.def, s = R.s, id = PF.danach(s, d.id), n = +d.id[2]; function weiter() { if (id) G.starte({ id: id }); else G.raus(); } if (n === 5 && N.P.G.einst.filme) { var name = d.welt < 5 ? "sieg" : d.welt === 6 ? "freund" : "", merk = name + (name === "sieg" ? d.welt : ""); if (name && !s.film[merk]) { N.menue.weg(); B.neuStart(); if (R.netz) N.netz.film([name, { welt: d.welt }, merk]); G.film(name, { welt: d.welt }, merk, function () { if (d.welt === 6) G.raus(); else weiter(); }); return; } } weiter();
    };
    G.nochmal = function () { var w = R.w; G.starte({ id: w.id, def: w.def, modus: w.modus, datum: w.datum, keim: w.keim, bau: w.bau, nach: w.nach, film: false }); };
    /* Tageslauf: heute für alle dieselbe Strecke. Nachtjagd: jedes Mal eine andere. Kino: ein Film auf seiner Bühne, danach zurück */
    G.tageslauf = function () { var d = PF.datum(); G.starte({ def: D.tag(d), modus: "tag", datum: d, nach: "tag" }); }; G.jagd = function () { var k = 1 + Math.floor(Math.random() * 999999999); G.starte({ def: D.jagd(k), keim: k, modus: "jagd", nach: "extras" }); }; G.kino = function (k) { G.starte({ id: k[2], modus: "kino", kino: k, nach: "kino" }); };
    /* zurück zur letzten Laterne, aus der Pause heraus */
    G.zurLaterne = function () { G.weiter(); if (R.netz) { N.netz.runde(); return; } st.ev = []; K.alleZurueck(L, st); var ev = st.ev; neueRunde(); ev.forEach(ereignis); ortet(true); };
    G.raus = function (id) { if (G.lage === "laden") return; var w = R ? R.def : null, k = R && R.modus === "kampagne", nx = id || (k ? PF.danach(R.s, w.id) || w.id : null), nach = R && R.w.nach; if (N.netz) N.netz.raus(nx); G.lage = "laden"; A.hinweis(""); warteWeg(); I.stelle("film"); N.menue.weg(); if (F.an) F.ende(); A.farben(["#ffd84a", "#170d2b", "#ff6fc0", "#170d2b", "#5ff0ff"]); A.vorhang(true, function () { setTimeout(function () { T.aus(); A.zeige(false); A.namen([]); R = G.lauf = null; I.tanz = false; stern = null; N.karte.oeffne(k ? nx : null); if (nach) { if (nach !== "extras") N.menue.unter("extras"); N.menue.zeige(nach, {}, { still: 1 }); } A.vorhang(false); }, 30); }); };

    /* ---------- Pause ---------- */
    G.pause = function (still) { if (G.lage !== "spiel" || st.won || R.ende) return; if (R.netz) { I.stelle("menue"); N.menue.zeige("pause", { netz: 1 }); return; } G.lage = "pause"; I.stelle("menue"); T.pause(true); if (!still) S.spiel("auf", { laut: 0.6 }); N.menue.zeige("pause", {}); };
    G.weiter = function () { N.menue.weg(); I.stelle(G.lage === "spiel" || G.lage === "pause" ? "spiel" : "film"); if (R.netz) return; if (G.lage === "pause") { G.lage = "spiel"; if (L.tanz) { pauseT = 1.26; R.zaehl = 0; T.vor(st.t - pauseT); } else T.pause(false); } };
    document.addEventListener("visibilitychange", function () { if (document.hidden && !(R && R.netz)) G.pause(true); });
    /* für Tests */
    G.zustand = function () { return { lage: G.lage, st: st, L: L, R: R, vis: vis }; };
    return G;
  };
})(window);
