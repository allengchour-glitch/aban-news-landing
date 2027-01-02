/* Neon Jump · Kampagne: Bühne. Setzt Landschaft, Requisiten, Helden, Endgegner und Kamera zusammen und macht aus Regel-Ereignissen Bewegung und Effekte.
   Spiel und Film benutzen dieselben Darsteller: im Spiel folgen sie dem Regelzustand, im Film dem Drehbuch. */
(function (root) {
  "use strict";
  var K = root.JumpKern, S = Math.sin, C = Math.cos, PI = Math.PI, HH = K.HH;
  function klemm(x, a, b) { return x < a ? a : x > b ? b : x; } function sanft(u) { u = klemm(u, 0, 1); return u * u * (3 - 2 * u); } function schwung(u) { u = klemm(u, 0, 1); return 1 + 2.7 * Math.pow(u - 1, 3) + 1.7 * Math.pow(u - 1, 2); }
  function winkel(a) { while (a > PI) a -= 2 * PI; while (a < -PI) a += 2 * PI; return a; }
  /* Gesten zu zweit: Haltung, Dauer, Abstand, Blick (1 zueinander, -1 voneinander weg), Augen */
  var PAARE = { klatsch: ["klatsch", 0.75, 0.84, 1], faust: ["faust", 1.25, 1.02, 1], umarmen: ["umarmen", 2, 0.5, 1.3], kreis: ["haende", 2, 1.0, 1.3], huckepack: ["huckepack", 2.6, 0.16, 0], ruecken: ["ruecken", 2.2, 0.44, -1], schnick: ["schnick", 2.6, 1.1, 1], leiter: ["leiter", 1.5, 0.7, 1], tanz: ["tanz", 3.4, 1.5, 0.35] };
  /* Gesten zu dritt oder viert: Dauer */
  var GRUPPEN = { reigen: 3, turm: 3.6, welle: 2.6, rein: 2.1, tanz: 3.6 };
  root.JumpGesten = { paar: PAARE, gruppe: GRUPPEN, solo: { winken: 1.8, tanz: 3.4, gitarre: 2.6, jubel: 1.8, salut: 1.4, lachen: 1.8, denken: 2.4, pirouette: 1.1, zeigen: 1.6 } };

  root.JumpBuehne = function (T, canvas, opt) {
    opt = opt || {}; var B = { halt: 0, lupe: 1, lupeT: 0, zeit: 0, film: null, wackel: 0, solo: true }, handy = opt.handy, soft = false;
    var ren = new T.WebGLRenderer({ canvas: canvas, antialias: !handy, powerPreference: "high-performance", alpha: false, stencil: false }); ren.info.autoReset = false; ren.setClearColor("#120a24", 1);
    try { var gl = ren.getContext(), inf = gl.getExtension("WEBGL_debug_renderer_info"); soft = !!(inf && /swiftshader|llvmpipe|software/i.test(gl.getParameter(inf.UNMASKED_RENDERER_WEBGL))); } catch (e) {}
    var W = root.JumpWerk(T), U = W.U, D = root.JumpDinge(T, W), Q = root.JumpRequisiten(T, W, D), G = root.JumpGlanz(T, ren), kam = new T.PerspectiveCamera(36, 1.78, 0.5, 420), v3 = new T.Vector3();
    var PR = Math.min(root.devicePixelRatio || 1, handy ? 1.75 : 2), stufe = soft ? 0 : handy ? 1 : 2, BW = 1280, BH = 720, klein = !!(handy || soft); if (opt.stufe !== undefined) stufe = opt.stufe; if (soft) PR = Math.min(PR, 1);
    B.ren = ren; B.W = W; B.D = D; B.Q = Q; B.G = G; B.kam = kam; B.T = T; B.soft = soft;
    var scene, L, A, E, P, dyn = [], akt = [], liste = {}, chef = null, truhe = null, geister = [], brocken = [], glimmer = [], zeit = 0, taktwert = 0;

    /* ---------- Darsteller ---------- */
    function segeltuch(f) { var b = W.bau(), i, n = 9, P3 = [], I = [], N = [], F = [], G2 = [], c = new T.Color(f), w = new T.Color("#ffffff"); for (i = 0; i <= n; i++) { var u = i / n * 2 - 1, y = 0.42 * (1 - u * u), st = i % 2 ? c : w; [-0.36, 0, 0.36].forEach(function (z, k) { P3.push(u * 0.86, y - Math.abs(z) * 0.3, z); N.push(u * 0.7, 1, z * 0.8); F.push(st.r, st.g, st.b); G2.push(0.12); if (i < n && k < 2) { var a = i * 3 + k; I.push(a, a + 1, a + 3, a + 1, a + 4, a + 3); } }); } var g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(P3, 3)); g.setAttribute("normal", new T.Float32BufferAttribute(N, 3)); g.setAttribute("farbe", new T.Float32BufferAttribute(F, 3)); g.setAttribute("leucht", new T.Float32BufferAttribute(G2, 1)); g.setIndex(I); return g; }
    var tuchstoff = W.stoff({ rand: 0.5, beide: true });
    function Darsteller(i, satz, spur, art) { art = art === undefined ? i % 4 : art; /* i Platz, art welche der vier Figuren */
      var d = { i: i, art: art, name: root.JumpFigurNamen[art], g: new T.Group(), dreh: i ? 0.4 : 0.6, roll: 0, druck: 0, dv: 0, ph: i, salto: null, skala: 1, ruhe: 0, o: {}, z: {}, da: true, ver: 0, verz: 0, spur: spur || "licht", kraft: 0 }, F = d.F = root.JumpFigur(T, W, scene, art, satz || "funke"); scene.add(d.g); d.g.add(F.g);
      d.farbe = F.farbe.schal; d.band = E.band(); d.band.art(d.spur, d.farbe); d.blase = Q.blase(new T.Color(d.farbe).lerp(new T.Color("#ffffff"), 0.55)); d.blase.visible = false; scene.add(d.blase);
      d.tuch = new T.Mesh(segeltuch(d.farbe), tuchstoff); d.tuchk = new T.Mesh(d.tuch.geometry, Q.kontur); d.tuch.add(d.tuchk); d.tuch.position.set(0, 1.62, 0); d.tuch.rotation.y = PI / 2; d.tuch.scale.setScalar(0.001); F.g.add(d.tuch); d.ts = 0;
      d.schatten = new T.Mesh(new T.CircleGeometry(0.62, 22), Q.licht("#0c0418", "float d=length(v-.5)*2.;c.a=smoothstep(1.,.35,d)*.55;", { normal: 1 })); d.schatten.rotation.x = -PI / 2; d.schatten.renderOrder = 1; scene.add(d.schatten);
      d.sicht = function (v) { d.da = v; F.sicht(v); d.schatten.visible = v; if (!v) { d.blase.visible = false; } };
      d.weg = function () { F.weg(); d.band.weg(); scene.remove(d.g); scene.remove(d.blase); scene.remove(d.schatten); };
      /* o: x, y (Mitte), z, dir, pose, zs, r (Tempo der Übernahme), roll, dreh, blick, boden (y des Bodens darunter), band 0..1, segel 0..1, seil [x,y] */
      d.zeige = function (dt, o) {
        d.dv += (-d.druck * 620 - d.dv * 21) * dt; d.druck = klemm(d.druck + d.dv * dt, -0.3, 0.42); var zs = o.zs || d.z, sal = 0; zs.druck = d.druck + (o.druck || 0); zs.i = o.rolle === undefined ? i % 2 : o.rolle;
        if (d.salto) { d.salto.t += dt; var u = d.salto.t / d.salto.d; if (u >= 1) d.salto = null; else { sal = (1 - Math.pow(1 - u, 1.7)) * d.salto.n * 2 * PI; } } zs.salto = sal;
        var ziel = o.dreh !== undefined ? o.dreh : (o.dir < 0 ? -1 : 1) * (o.flach || 1.05); d.dreh += (ziel - d.dreh) * (1 - Math.exp(-dt * (o.drehr || 15))); var ro = winkel((o.roll || 0) - d.roll); d.roll += ro * (1 - Math.exp(-dt * 26)); d.roll = winkel(d.roll);
        if (d.wirbel) { d.wirbel.t += dt; if (d.wirbel.t > d.wirbel.d) d.wirbel = null; }
        d.x = o.x; d.y = o.y; d.g.position.set(o.x + d.ver, o.y, (o.z || 0) + d.verz); d.g.rotation.z = d.roll; F.g.position.set(0, -HH, 0); F.g.rotation.y = d.dreh + (d.wirbel ? sanft(d.wirbel.t / d.wirbel.d) * d.wirbel.n * 2 * PI : 0); d.g.scale.setScalar(Math.max(0.001, d.skala * (o.skala || 1)));
        F.blick = o.blick || "normal"; F.zieh = o.vx || 0; F.boden = o.boden !== undefined && o.y - HH - o.boden < 0.7 ? o.boden : null; F.seil = o.seil || null; d.ts += ((o.segel || 0) - d.ts) * (1 - Math.exp(-dt * 13)); d.tuch.visible = d.ts > 0.02; d.tuch.scale.set(d.ts, d.ts * (1 + 0.1 * S(zeit * 13)), d.ts); d.tuch.rotation.z = S(zeit * 4.4) * 0.08;
        F.tick(dt, o.pose || "stand", zs, o.r); d.band.tick(dt, o.x + d.ver, o.y - 0.05, o.band || 0, o.breit); d.blase.visible = d.da && !!o.blase; if (o.blase) { d.blase.position.set(o.x, o.y + 0.05, 0.1); var w = 1.28 + 0.05 * S(zeit * 5 + i); d.blase.scale.set(w, 2.56 - w, w); }
        if (o.boden !== undefined && d.da && !o.blase) { d.schatten.visible = true; var a = klemm(1 - (o.y - HH - o.boden) / 9, 0, 1); d.schatten.position.set(o.x + d.ver, o.boden + 0.035, (o.z || 0) + d.verz); d.schatten.scale.setScalar(0.55 + 0.45 * a); d.schatten.material.uniforms.a.value = a * a; } else d.schatten.visible = false;
      };
      d.stoss = function (v) { d.dv += v; }; d.ueberschlag = function (n, dauer) { d.salto = { t: 0, n: n, d: dauer || 0.42 }; }; d.drehen = function (n, dauer) { d.wirbel = { t: 0, n: n, d: dauer || 0.5 }; };
      return d;
    }
    B.Darsteller = Darsteller;

    /* ---------- Level aufbauen ---------- */
    function weg() { if (!scene) return; dyn.length = 0; akt.forEach(function (d) { d.weg(); }); akt.length = 0; geister.forEach(function (x) { x.weg(); }); geister = []; if (chef) { chef.weg(); chef = null; } if (A) A.weg(); if (E) E.weg(); var wg = []; scene.traverse(function (o) { if (o.geometry) wg.push(o.geometry); }); wg.forEach(function (g) { g.dispose(); }); scene = null; }
    function dazu(o, x0, x1, tick) { var q = { o: o, g: o.g || o, x0: x0, x1: x1, tick: tick }; scene.add(q.g); dyn.push(q); return o; }
    var TF = ["#4fd8ff", "#ff6fc0"], RF = { 1: "#5ff0ff", 2: "#ffe14d", 3: "#ff7ad0", 4: "#ff4fa8", 5: "#6ff0ff", 6: "#ff5fae" };
    var funken;
    B.lade = function (lv, o) {
      o = o || {}; weg(); L = lv; scene = new T.Scene();
      // Lichtstaub in der Tiefe, mit langsamer Parallaxe
      var stern=document.createElement("canvas"); stern.width=stern.height=32;
      var ctx=stern.getContext("2d");
      ctx.fillStyle="#fff";ctx.beginPath();ctx.moveTo(16,0);
      ctx.quadraticCurveTo(17,15,30,16);ctx.quadraticCurveTo(17,17,16,32);
      ctx.quadraticCurveTo(15,17,2,16);ctx.quadraticCurveTo(15,15,16,0);ctx.fill();
      var staub=new T.BufferGeometry(), punkte=[];
      for(var n=0;n<(klein?84:160);n++)punkte.push((n*.618034%1-.5)*36,(n*.3711%1-.5)*24,-1.6-n%4);
      staub.setAttribute("position",new T.Float32BufferAttribute(punkte,3));
      funken=new T.Points(staub,new T.PointsMaterial({map:new T.CanvasTexture(stern),size:.44,
        color:RF[lv.def.welt]||0xffefbd,transparent:true,depthWrite:false,blending:T.AdditiveBlending}));
      scene.add(funken);
      if (!opt.ruhig) root.AbanLicht?.(T, scene, "neon-jump-kampagne");
      B.scene = scene; B.L = L; E = root.JumpEffekte(T, W, scene, { klein: klein }); B.E = E; var nr = L.def.welt, i; P = root.JumpWelten.P[nr]; Q.farben(P); B.P = P; B.nr = nr; G.u.kraft.value = P.kraft || 0.6; G.u.ecke.value = P.ecke || 0.75; E.mass = nr === 4 || nr === 6 ? 0.55 : nr === 3 ? 0.85 : 1;
      A = root.JumpLandschaft(T, W, D, scene, nr, L, { klein: klein, asp: BW / BH, schlicht: klein && handy && stufe < 1 }); B.A = A; liste = { p: {}, k: {}, g: {}, c: {}, s: {}, o: {}, q: {}, h: {}, l: {}, r: {}, n: {}, takt: [] }; brocken = []; glimmer = []; truhe = null; B.frei = 0;
      L.p.forEach(function (p, j) {
        if (p.boden || p.mauer || p.rand) return; var m = p.x + p.w / 2, d = p.mv ? Math.max(Math.abs(p.mv.dx || 0), 1) : 0, x; if (p.mv) { x = dazu(Q.lift(p.w, P.neon), p.x - d, p.x + p.w + d, function (t) { var q = K.lage(p, t); x.g.position.set(q[0] + p.w / 2, q[1], 0); x.g.rotation.z = -C((t / p.mv.per + (p.mv.off || 0)) * 6.283) * (p.mv.dx || 0) * 0.02; x.tick(zeit); }); }
        else if (p.br) { x = dazu(Q.broesel(p.w), p.x, p.x + p.w); x.g.position.set(m, p.y, 0); } else if (p.takt !== undefined) { x = dazu(Q.takt(p.w, TF[p.takt]), p.x, p.x + p.w); x.g.position.set(m, p.y, 0); x.p = p; } else if (p.feder) { x = dazu(Q.feder(nr), p.x, p.x + p.w, function (t, dt) { x.tick(t, dt); }); x.g.position.set(m, p.y, 0); x.g.scale.setScalar(p.w / 3); }
        else if (p.glas) { x = dazu(Q.glas(p.h), p.x, p.x + p.w); x.g.position.set(m, p.y, 0); } else if (p.luke) { x = dazu(Q.luke(p.w), p.x, p.x + p.w); x.g.position.set(m, p.y, 0); } else if (p.tor !== undefined) { x = dazu(Q.tor(p.h, "#ffe07a"), p.x, p.x + p.w); x.g.position.set(m, p.y, 0); } else if (p.durch) { x = dazu(Q.durch(p.w, P.neon), p.x, p.x + p.w); x.g.position.set(m, p.y, 0); } else return; x.p = p; liste.p[j] = x;
      });
      L.r.forEach(function (r, j) { var f = r.imp ? "#ffd84a" : RF[nr], x = Q.schiene(r, f), a = 1e9, b = -1e9; for (i = 0; i < r.s.length; i += 2) { a = Math.min(a, r.s[i]); b = Math.max(b, r.s[i]); } x.f = f; liste.r[j] = dazu(x, a, b, function (t, dt) { var m = x.m.uniforms.m.value; m.x = Math.max(0, m.x - dt * 2.4); x.gb.uniforms.m.value.x = m.x; }); });
      L.w.forEach(function (w) { dazu(Q.wind(w, w.ay > 0 ? "#dffaff" : "#ffffff"), w.x, w.x + w.w); });
      (function () { var gr = {}; L.x.forEach(function (o) { var n = Math.floor(o.x / 40); (gr[n] = gr[n] || []).push(o); }); for (var n in gr) { var x = Q.stacheln(gr[n], nr); dazu(x, n * 40, n * 40 + 46); } })();
      L.n.forEach(function (o, j) { var x = Q.mine(o.r), d = o.mv ? (o.mv.kreis || 0) + Math.abs(o.mv.dx || 0) : 0; liste.n[j] = dazu(x, o.x - d, o.x + d, function (t) { var q = K.lage(o, t); x.g.position.set(q[0], q[1], 0); x.tick(zeit); }); });
      L.l.forEach(function (o, j) { var x = Q.laser(o.h); x.g.position.set(o.x, o.y, 0); liste.l[j] = dazu(x, o.x, o.x, function (t) { var f = ((t / o.per + (o.off || 0)) % 1 + 1) % 1, an = f < o.teil, w = an ? 0 : klemm(1 - (1 - f) * o.per / 0.4, 0, 1); x.stellen(an, w * (0.6 + 0.4 * S(zeit * 40))); if (an && Math.random() < 0.25 && Math.abs(o.x - kam.position.x) < 16) E.funken(o.x, o.y + 0.5, "#ff6a7a", 1, { v: 6, w: PI / 2, br: 2 }); }); });
      liste.m = L.m.length ? Q.funken(L.m, P.funke, !!L.tanz) : null; if (liste.m) scene.add(liste.m.g); B.sog = [];
      L.k.forEach(function (o, j) { var x = Q.kaefig(o[0], o[1], (o.nr === undefined ? (L.glimmer || 0) + j : o.nr)); if (o.schon) x.schon = 1; liste.k[j] = dazu(x, o[0], o[0], function (t, dt) { x.tick(zeit, dt); }); });
      L.o.forEach(function (o, j) { var x = Q.orb("#5fe0ff"); x.g.position.set(o[0], o[1], 0); liste.o[j] = dazu(x, o[0], o[0], function () { x.tick(zeit, !x.weg); }); });
      L.s.forEach(function (o, j) { var x = Q.schalter(); x.g.position.set(o.x, o.y, 0); liste.s[j] = dazu(x, o.x, o.x, function (t, dt) { x.tick(zeit, dt, x.an); }); });
      L.c.forEach(function (o, j) { var x = Q.laterne(); x.g.position.set(o[0], o[1], -0.9); liste.c[j] = dazu(x, o[0], o[0], function (t, dt) { x.tick(zeit, dt, x.an); }); });
      L.g.forEach(function (o, j) { var x = Q.dunkeling(o.art, nr === 5 ? "#ff5a3c" : "#ffd24a"), d = o.mv ? 1 : o.w || 0; x.k = 1; liste.g[j] = dazu(x, o.x, o.x + d, function (t, dt) { var q = K.gegner(o, t); if (x.weg) { x.k = Math.max(0, x.k - dt * 9); } else x.k += (1 - x.k) * Math.min(1, dt * 7); x.g.visible = x.k > 0.02; if (!x.g.visible) return; x.g.position.set(q[0], q[1], 0); x.g.scale.set(x.k, x.k, x.k); x.tick(zeit, dt, q[2], j); }); });
      L.h.forEach(function (o, j) { var x = Q.ring(nr); x.g.position.set(o[0], o[1], 0); liste.h[j] = dazu(x, o[0], o[0], function () { x.tick(zeit); }); });
      L.q.forEach(function (o, j) { var x = Q.koenig(o[0], o[1]); liste.q[j] = dazu(x, o[0], o[0], function () { x.tick(zeit); }); });
      var por = Q.portal(nr === 5 ? "#ff8a4a" : nr === 6 ? "#ffd27a" : "#5fe8ff"); por.g.position.set(L.ziel[0], L.ziel[1], -1.5); if (L.boss) por.offen = 0.15; B.portal = dazu(por, L.ziel[0], L.ziel[0], function (t, dt) { por.tick(zeit, dt); });
      if (L.tanz) L.tanz.forEach(function (q, j) { var m = Q.marke(q[1]), i = Math.min(L.weg.length - 1, Math.round(q[2] * 60)), w = L.weg[i]; if (!w) return; m.g.position.set(w[0], w[1], 0.5); m.t = q[2]; liste.takt.push(m); dazu(m, w[0], w[0], function (t) { var u = m.t - t; m.m.x = klemm(1 - u / 0.94, 0, 1); m.m.y = u < 0 ? Math.max(0, 0.9 + u * 5) : 0; m.g.visible = u > -0.2 && u < 3; m.g.scale.setScalar(u < 0 ? 1 - u * 2.4 : 1); }); });
      if (L.frist || L.def.truhe) { truhe = Q.truhe(); scene.add(truhe.g); truhe.x = L.start[0] + 9; truhe.y = 0; truhe.vx = 0; bahnen(); }
      if (L.boss) { chef = root.JumpChef(T, W, D, Q, scene, L.boss.art); B.chef = chef; chef.k = 0; chef.x = L.boss.x; chef.y = L.start[1]; } else B.chef = null;
      /* zahl Spieler, art welche Figur auf welchem Platz; allein läuft auf Platz 1 ein Begleiter mit */
      var n = o.zwei ? 2 : Math.max(1, Math.min(4, o.zahl || 1)), art = o.art || [0, 1, 2, 3], sa = o.satz || [], sp = o.spur || []; B.solo = n < 2; B.zahl = n; for (i = 0; i < Math.max(2, n); i++) akt.push(Darsteller(i, sa[i], sp[i], art[i] === undefined ? i : art[i])); B.akt = akt; B.eigen = o.eigen;
      if (L.schatten) { for (i = 0; i < n; i++) { var ge = root.JumpFigur(T, W, scene, akt[i].art, "schwarz"); ge.sicht(false); ge.ph = i; geister.push(ge); } }
      spur.length = 0; dazuk = null; zeit = 0; K0.x = L.start[0]; K0.y = L.start[1] + 2.6 + HH; K0.schnitt = true; B.halt = 0; B.lupeT = 0; B.wackel = 0; U.nebelz.value.set(23.4, 118); B.dunkel = 0; ren.compile(scene, kam); return B;
    };
    B.umziehen = function (i, satz, sp) { var d = akt[i]; if (!d) return; d.F.umziehen(satz); d.farbe = d.F.farbe.schal; if (sp) d.spur = sp; d.band.art(d.spur, d.farbe); d.tuch.geometry.dispose(); d.tuch.geometry = d.tuchk.geometry = segeltuch(d.farbe); };

    /* Bodenhöhe unter einem Punkt, für Schatten und Schal */
    function bodenUnter(st, x, y) { var l = K.nahe(L, x), b = -1e9, k, p, q; for (k = 0; k < l.length; k++) if (l[k].k === "p") { p = L.p[l[k].i]; if (p.glas || p.tor !== undefined || st && !K.fest(L, st, l[k].i)) continue; q = K.lage(p, st ? st.t : 0); if (x > q[0] - 0.25 && x < q[0] + p.w + 0.25 && q[1] <= y - HH + 0.25 && q[1] > b) b = q[1]; } return b > -1e8 ? b : undefined; }
    B.bodenUnter = bodenUnter;
    /* Weg der Truhe: Böden der Reihe nach, dazwischen ein Bogen */
    var bahn = []; function bahnen() { bahn = A.laeufe.filter(function (q) { return !q.unten; }).sort(function (a, b) { return a.x0 - b.x0; }); }
    function bahnY(x) { var i, a = null, b = null; for (i = 0; i < bahn.length; i++) { if (x >= bahn[i].x0 && x <= bahn[i].x1) return [bahn[i].y, 0]; if (bahn[i].x1 < x && (!a || bahn[i].x1 > a.x1)) a = bahn[i]; if (bahn[i].x0 > x && !b) b = bahn[i]; } if (!a || !b) return [(a || b).y, 0]; var u = (x - a.x1) / (b.x0 - a.x1), w = b.x0 - a.x1; return [a.y + (b.y - a.y) * u + S(u * PI) * Math.min(7, 1.5 + w * 0.2), 1]; }

    /* ---------- Spielzustand in Haltung übersetzen ---------- */
    function ausRegel(d, h, st, dt, vis, o) {
      var z = d.z, vx = h.vx, sp = Math.abs(vx); o.x = vis.x; o.y = vis.y; o.z = 0; o.dir = h.dir; o.pose = "stand"; o.r = 18; o.roll = 0; o.dreh = undefined; o.flach = undefined; o.blick = "normal"; o.segel = 0; o.seil = null; o.blase = 0; o.band = 0; o.vx = vx; o.zs = z; o.rolle = d.i; o.boden = bodenUnter(st, vis.x, vis.y); o.auf = -1; o.gr = h.gr; o.breit = 0.42; o.schiene = -1;
      if (h.blase) { o.pose = "blase"; o.blase = 1; o.dreh = S(zeit * 1.3) * 0.8; o.blick = "weit"; return o; }
      if (h.r >= 0) {
        var r = L.r[h.r], tg = K.richtung(r, h.rt), rw = Math.atan2(tg[1], tg[0]), ri = r.b[0] > r.a[0] ? 1 : -1, an = null; st.h.forEach(function (a, n) { if (n !== d.i && a.r === h.r && !a.fort && (!an || Math.abs(a.rt - h.rt) < Math.abs(an.rt - h.rt))) an = a; }); o.dir = ri; o.roll = ri > 0 ? rw : winkel(rw - PI); o.pose = "schiene"; o.r = 22; o.flach = 1.2; o.band = 1; o.breit = 0.5; o.schiene = h.r; if (an && Math.abs(an.rt - h.rt) * r.l < 3.4) { o.pose = "paar"; z.vorn = h.rt > an.rt || h.rt === an.rt && d.i === 0; o.blick = "froh"; }
        if (Math.random() < dt * 46) { var q = K.punkt(r, h.rt); E.schleif(q[0], q[1], tg[0] * 1, tg[1], liste.r[h.r].f); } liste.r[h.r].m.uniforms.m.value.set(1, h.rt * r.l, 0, 0); return o;
      }
      if (h.hk >= 0) { var hr = L.h[h.hk]; o.pose = "seil"; o.roll = h.ha; z.w = klemm(h.hw * h.dir / 4, -1, 1); o.flach = 1.15; o.seil = [hr[0], hr[1] - 0.5]; o.r = 16; o.band = klemm(Math.abs(h.hw) / 6, 0, 0.7); return o; }
      if (h.stp) { o.pose = "stampf"; o.r = 34; o.blick = "fest"; o.band = 0.9; return o; }
      if (h.dash > 0) { o.pose = "dash"; o.r = 46; o.blick = "fest"; o.band = 1; o.breit = 0.55; return o; }
      if (h.gr) {
        var k = Math.min(1, sp / 10.5); if (sp > 0.8) { d.ruhe = 0; d.ph += sp * dt * (1.62 + 0.9 * (1 - k)); z.ph = d.ph; z.m = k; o.pose = "lauf"; o.r = 26; o.band = L.auto ? 0.35 : k > 0.97 ? 0.22 : 0; if (h.dir * vx < 0 && sp > 4) { o.pose = "stand"; o.roll = -0.18 * h.dir; if (Math.random() < 0.5) E.staub(vis.x, vis.y - HH, 1, { seite: vx > 0 ? 1 : -1, v: 5 }); } }
        else { d.ruhe += dt; o.dreh = h.dir * (d.ruhe > 0.5 ? 0.45 : 0.95); if (d.ruhe > 24) { o.pose = "schlafen"; o.blick = "zu"; } else if (d.ruhe > 15) o.pose = "sitzen"; else if (d.ruhe > 11) { o.pose = "gitarre"; o.blick = "froh"; } else if (d.ruhe > 6 && d.ruhe < 8.4) { o.pose = "winken"; o.blick = "froh"; o.dreh = 0.1 * h.dir; } }
        return o;
      }
      d.ruhe = 0; if (h.wand) { o.pose = "wand"; o.dir = -h.wand; o.r = 24; o.flach = 0.9; if (h.vy < -1 && Math.random() < 0.4) E.staub(vis.x + h.wand * 0.4, vis.y, 1, { v: 1.5 }); return o; }
      if (h.gl) { o.pose = "gleiten"; o.segel = 1; o.r = 14; o.roll = klemm(-vx * 0.012, -0.2, 0.2); o.flach = 0.9; o.band = 0.3; return o; }
      if (d.salto) { o.pose = "kugel"; o.r = 30; o.band = 0.55; return o; }
      if (h.vy > 21) { o.pose = "pirouette"; o.r = 20; if (!d.wirbel) d.drehen(2, 0.7); o.band = 0.8; } else if (h.vy > -3) { o.pose = "sprung"; o.r = 20; } else { o.pose = "fall"; o.r = 11; if (h.vy < -20) o.blick = "weit"; } o.roll = klemm(-vx * 0.006, -0.1, 0.1); if (h.wl > 0) o.band = 0.6; return o;
    }

    /* Begleiter im Einzelspiel: läuft den Weg des Spielers anderthalb Einheiten dahinter nach */
    var spur = [], dazuk = null;
    function merke(o, h) { var l = spur[spur.length - 1], p = h.auf >= 0 && L.p[h.auf].mv ? K.lage(L.p[h.auf], B.zt) : null, e = { x: o.x, y: o.y, auf: p ? h.auf : -1, rx: p ? o.x - p[0] : 0, ry: p ? o.y - p[1] : 0, pose: o.pose, dir: o.dir, roll: o.roll, flach: o.flach, segel: o.segel, seil: o.seil, band: o.band, breit: o.breit, gr: o.gr, r: o.r, ph: o.zs.ph || 0, m: o.zs.m || 0, w: o.zs.w || 0, blick: o.blick, s: 0, ereig: h.neuSalto || 0, vx: o.vx, boden: o.boden, sch: o.schiene }; h.neuSalto = 0; if (l) { var ds = l.auf >= 0 && l.auf === e.auf ? Math.hypot(e.rx - l.rx, e.ry - l.ry) : Math.hypot(e.x - l.x, e.y - l.y); if (ds > 6) { spur.length = 0; dazuk = null; } else if (ds < 0.004 && e.gr) return; e.s = l.s + (ds > 6 ? 0 : ds); } spur.push(e); if (spur.length > 400) { spur.shift(); if (dazuk !== null) dazuk = Math.max(0, dazuk - 1); } }
    function begleite(d, dt, o, h) {
      if (!spur.length) return false; if (dazuk === null) { dazuk = 0; } var ende = spur[spur.length - 1], n = 0, max = Math.max(1, Math.round(dt * 60 * 3)), ziel = L.auto ? 1.1 : 1.65; while (dazuk < spur.length - 1 && n < max && (ende.s - spur[dazuk].s > ziel + (n ? 1.6 : 0) || !spur[dazuk].gr && spur[dazuk].sch < 0)) { dazuk++; n++; if (spur[dazuk].ereig) d.ueberschlag(1, 0.42); if (n >= 1 && ende.s - spur[dazuk].s < 4) break; }
      var e = spur[dazuk], x = e.x, y = e.y; if (e.auf >= 0) { var q = K.lage(L.p[e.auf], B.zt); x = q[0] + e.rx; y = q[1] + e.ry; } var z = d.z; o.x = x; o.y = y; o.z = -0.72; o.dir = e.dir; o.pose = e.pose; o.roll = e.roll; o.flach = e.flach; o.dreh = undefined; o.segel = e.segel; o.seil = e.seil; o.band = e.band * 0.7; o.breit = 0.36; o.r = e.r; o.blick = e.blick; o.vx = e.vx; o.boden = e.boden; o.gr = e.gr; o.zs = z; o.rolle = d.i; o.blase = 0; z.w = e.w; o.schiene = e.sch;
      if (e.pose === "lauf") { if (n) { z.ph = e.ph + 1.4; z.m = e.m; d.ruhe = 0; } else { o.pose = "stand"; } } if (o.pose === "stand") { d.ruhe += dt; o.dreh = h && h.x < x ? -0.5 : 0.5; if (d.ruhe > 9 && d.ruhe < 13) { o.pose = "tanz"; z.b = zeit * 1.87; o.blick = "froh"; } else if (d.ruhe > 5 && d.ruhe < 6.8) { o.pose = "zeigen"; o.dreh = 1.05; } } if (e.sch >= 0) { var ab = ende.sch === e.sch; o.pose = ab ? "paar" : "schiene"; z.vorn = false; if (ab) o.blick = "froh"; } return true;
    }

    /* ---------- Gesten ---------- */
    var gesten = null, warteGeste = 0;
    B.paar = function (name, a, b, film) { var q = PAARE[name]; if (!q || gesten) return false; a = a || akt[0]; b = b || akt[1]; if (a.x > b.x && name !== "huckepack") { var c = a; a = b; b = c; } gesten = { n: name, q: q, t: 0, a: a, b: b, mx: (a.x + b.x) / 2, knall: 0, film: film }; return true; };
    B.gruppe = function (name, wer, film) { if (!GRUPPEN[name] || gesten) return false; wer = (wer || akt).slice().sort(function (a, b) { return a.x - b.x; }); if (wer.length < 3 && name === "turm") return false; gesten = { n: name, d: GRUPPEN[name], t: 0, wer: wer, knall: 0, film: film }; return true; };
    B.geste = function (i, name) { var d = akt[i]; if (d) d.allein = { n: name, t: 0, d: root.JumpGesten.solo[name] || 1.6 }; };
    /* wer gerade am Boden ruht und nah beieinander steht */
    function ruhende(os, weit) { var l = akt.filter(function (d, i) { var o = os[i]; return o && !o.weg && !o.blase && o.gr && Math.abs(o.vx || 0) < 0.5; }).sort(function (a, b) { return a.x - b.x; }), best = [], r = []; l.forEach(function (d) { if (r.length && (d.x - r[r.length - 1].x > (weit || 2.6) || Math.abs(d.y - r[0].y) > 0.3)) r = []; r.push(d); if (r.length > best.length) best = r.slice(); }); return best; }
    function zufall(l) { return l[Math.floor(Math.random() * l.length)]; }
    function zusammen(l) { if (l.length > 2 && Math.random() < 0.7) return B.gruppe(zufall(["reigen", "turm", "welle", "rein", "tanz"]), l); var k = l.length > 2 ? Math.floor(Math.random() * (l.length - 1)) : 0; return B.paar(zufall(["klatsch", "faust", "umarmen", "kreis", "huckepack", "ruecken", "schnick", "leiter", "tanz"]), l[k], l[k + 1]); }
    B.zusammen = function () { var l = ruhende(os, 3.2); return l.length > 1 && zusammen(l); };
    function gestenTick(dt, os) {
      akt.forEach(function (d, i) { var o = os[i]; if (d.allein && o) { d.allein.t += dt; if (d.allein.t > d.allein.d || Math.abs(o.vx || 0) > 1.5 || !o.gr) d.allein = null; else { o.pose = d.allein.n; o.zs.p = d.allein.t / d.allein.d; o.zs.b = zeit * 1.87; o.blick = "froh"; o.dreh = d.allein.n === "zeigen" ? o.dir * 1.05 : 0.15 * o.dir; if (d.allein.n === "pirouette" && !d.wirbel) d.drehen(2, 0.9); } } });
      akt.forEach(function (d) { if (gesten && (gesten.a === d || gesten.b === d || gesten.wer && gesten.wer.indexOf(d) >= 0)) return; d.ver += (0 - d.ver) * Math.min(1, dt * 12); d.verz += (0 - d.verz) * Math.min(1, dt * 12); }); if (!gesten) return; if (gesten.wer) return gruppeTick(dt, os);
      var g = gesten, q = g.q, u; g.t += dt; u = g.t / q[1]; var o1 = os[g.a.i], o2 = os[g.b.i];
      if (u >= 1 || !o1 || !o2 || Math.abs(o1.vx || 0) > 2 && !g.film || Math.abs(o2.vx || 0) > 2 && !g.film || Math.abs(g.a.x - g.b.x) > 3.4) { gesten = null; return; } var e = sanft(Math.min(1, g.t / 0.2)) * sanft(Math.min(1, (q[1] - g.t) / 0.2)), mx = (g.a.x + g.b.x) / 2, w = q[2] / 2, x1 = mx - w, x2 = mx + w, z1 = 0.25, z2 = 0.25, d1 = q[3], d2 = -q[3];
      if (g.n === "kreis") { var dr = u * 4 * PI * sanft(u * 1.2); x1 = mx + C(dr + PI) * w; x2 = mx + C(dr) * w; z1 = 0.2 + S(dr + PI) * w; z2 = 0.2 + S(dr) * w; d1 = PI / 2 - dr; d2 = -PI / 2 - dr; } if (g.n === "huckepack") { d1 = d2 = 0.7; z2 = 0; }
      g.a.ver = (x1 - g.a.x) * e; g.b.ver = (x2 - g.b.x) * e; g.a.verz = (z1 - (o1.z || 0)) * e; g.b.verz = (z2 - (o2.z || 0)) * e; [[o1, d1, 0], [o2, d2, 1]].forEach(function (y) { y[0].pose = q[0]; y[0].zs.p = u; y[0].zs.b = zeit * 1.87; y[0].rolle = y[2]; y[0].dreh = q[3] ? y[1] : y[2] ? -0.35 : 0.35; if (g.n === "huckepack") y[0].dreh = 0.75; y[0].drehr = g.n === "kreis" ? 60 : 15; y[0].blick = "froh"; y[0].r = 16; y[0].band = 0; });
      if (g.n === "huckepack") o2.y = o2.y + 0.42 * e; if (g.n === "leiter" && u > 0.32) { o2.pose = "kugel"; o2.y += S((u - 0.32) / 0.68 * PI) * 3; if (!g.knall) { g.knall = 1; g.b.ueberschlag(2, q[1] * 0.6); E.sprung(mx, g.b.y - HH); if (B.ton) B.ton("hopp"); } }
      var k = { klatsch: 0.26, faust: 0.42, umarmen: 0.25, ruecken: 0.2, schnick: 0.68 }[g.n]; if (k && u > k && !g.knall) { g.knall = 1; var hy = (g.a.y + g.b.y) / 2 + (g.n === "klatsch" ? 0.75 : g.n === "umarmen" ? 1.1 : 0.25); if (g.n === "umarmen") E.stuecke("herz", mx, hy, ["#ff7aa8", "#ffb0cc"], 9, { v: 4.5, w: PI / 2, br: 2, g: -1, l: 1.3, s: 0.5 }); else if (g.n === "ruecken") E.stuecke("funkel", mx, hy + 0.8, ["#ffffff", "#ffe07a"], 6, { v: 3, g: 0, l: 0.7, s: 0.7, add: 1 }); else E.klatsch(mx, hy); if (B.ton) B.ton(g.n); }
      if ((g.n === "tanz" || g.n === "kreis") && Math.random() < dt * 5) E.stuecke("note", mx + (Math.random() - 0.5) * 2, g.a.y + 1, ["#ffe14d", "#5ff0ff", "#ff8fd0"], 1, { v: 3, w: PI / 2, br: 1, g: -1, l: 1, s: 0.5 });
    }
    /* alle zusammen: Ringelreihen, Turm auf den Schultern, Welle, Hände in die Mitte, Tanz */
    function gruppeTick(dt, os) {
      var g = gesten, n = g.wer.length, mx = 0, u, t; g.t += dt; t = g.t; u = t / g.d; if (u >= 1 || g.wer.some(function (d) { var o = os[d.i]; return !o || !g.film && (Math.abs(o.vx || 0) > 2 || !o.gr); })) { gesten = null; return; } g.wer.forEach(function (d) { mx += d.x / n; }); var e = sanft(Math.min(1, t / 0.3)) * sanft(Math.min(1, (g.d - t) / 0.3));
      g.wer.forEach(function (d, k) {
        var o = os[d.i], x = mx + (k - (n - 1) / 2) * 1.05, z = 0.25, y = 0, w; o.r = 16; o.band = 0; o.blick = "froh"; o.zs.b = zeit * 1.87; o.zs.p = u; o.rolle = k % 2; o.dreh = 0; o.drehr = 15;
        if (g.n === "reigen") { w = (k / n) * 2 * PI + PI + u * 5 * PI * sanft(u * 1.3); var rr = n > 3 ? 1.12 : 0.95; x = mx + C(w) * rr; z = 0.3 + S(w) * rr; o.dreh = Math.atan2(-C(w), -S(w)); o.drehr = 60; o.pose = "reigen"; }
        else if (g.n === "welle") { w = (t - 0.3 - k * 0.2) % 1.05; o.pose = w < 0 || t < 0.3 ? "stand" : w < 0.22 ? "ducken" : w < 0.75 ? "jubel" : "stand"; if (w > 0.22 && w < 0.75) y = S((w - 0.22) / 0.53 * PI) * 0.9; o.r = 26; }
        else if (g.n === "rein") { w = (k - (n - 1) / 2); x = mx + w * 0.62; z = 0.3 + (k % 2 ? -0.35 : 0.3); o.dreh = w < 0 ? 1.1 : -1.1; var b = t * 5.2; if (t < 1.45) { o.pose = "rein"; o.zs.h = Math.abs(S(b)) * 0.05; } else { o.pose = "jubel"; o.dreh = 0; y = S(Math.min(1, (t - 1.45) / 0.5) * PI) * 1.5; } }
        else if (g.n === "turm") { w = klemm((t - 0.25 - (k - 1) * 0.34) / 0.34, 0, 1); var ab = klemm((t - 2.8 - (n - 1 - k) * 0.1) / 0.38, 0, 1), h = k * 1.0, sw = S(t * 3.1) * 0.06 * k * Math.min(1, t); if (k) { y = h * sanft(w) + S(w * PI) * 1.2 * (w < 1 ? 1 : 0); x = mx + (x - mx) * (1 - sanft(w)) + sw; if (ab > 0) { y = h * (1 - ab * ab) + S(ab * PI) * 0.8; x = mx + (mx + (k - (n - 1) / 2) * 1.05 - mx) * sanft(ab); } if (ab > 0 && !d["ab" + g.d]) { d["ab" + g.d] = 1; d.ueberschlag(1, 0.36); } if (ab === 0) d["ab" + g.d] = 0; } else x = mx; z = 0.25 - k * 0.04; o.pose = k === n - 1 && w >= 1 && ab === 0 ? "hoch" : k ? (w > 0 && w < 1 ? "sprung" : w >= 1 ? "balance" : "ducken") : t > 0.4 && t < 2.9 ? "traeger" : "stand"; o.dreh = 0.15; }
        else { o.pose = "tanz"; o.rolle = 0; }
        d.ver = (x - d.x) * e; d.verz = (z - (o.z || 0)) * e; o.y += y * e;
      });
      var hy = g.wer[0].y; if (g.n === "rein" && t > 1.45 && !g.knall) { g.knall = 1; E.klatsch(mx, hy + 0.5); E.stuecke("stern", mx, hy + 0.8, ["#ffe07a", "#5ff0ff", "#ff8fd0", "#a8ff7a"], 16, { v: 9, w: PI / 2, br: 2.4, l: 0.9 }); if (B.ton) B.ton("klatsch"); } if (g.n === "turm" && t > 0.35 + (n - 1) * 0.34 && !g.knall) { g.knall = 1; E.konfetti(mx, hy + n * 1.0, 18); if (B.ton) B.ton("hopp"); } if ((g.n === "tanz" || g.n === "reigen") && Math.random() < dt * 7) E.stuecke("note", mx + (Math.random() - 0.5) * 3, hy + 1, ["#ffe14d", "#5ff0ff", "#ff8fd0", "#a8ff7a"], 1, { v: 3, w: PI / 2, br: 1, g: -1, l: 1, s: 0.5 });
    }
    B.gesteFrei = function () { return !gesten; };

    /* ---------- Kamera ---------- */
    var K0 = B.K = { x: 0, y: 0, d: 22, vor: 0, bx: 0, by: 0, schnitt: true, roll: 0, hy: 0, fall: 0 }, basis = 22, filmK = null;
    B.kamera = function (o) { filmK = o; }; /* Film: {x, y, d, roll, gier, nick} oder null */
    B.beben = function (k) { if (!opt.ruhig) B.wackel = Math.min(1, Math.max(B.wackel, k)); };
    function kamera(dt, oo, st) {
      var asp = BW / BH, tx, ty, td = basis = Math.max(asp > 1.9 ? 20.5 : 22, 7.5 / (Math.tan(18 * PI / 180) * asp)), a = oo.filter(Boolean), e = function (k) { return K0.schnitt ? 1 : 1 - Math.exp(-dt * k); };
      if (filmK) { K0.x = filmK.x; K0.y = filmK.y; K0.d = filmK.d * Math.max(1, 1.2 / asp); K0.roll = filmK.roll || 0; }
      else if (a.length) {
        var x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9, vx = 0, vy = 0, gr = 0; a.forEach(function (o) { x0 = Math.min(x0, o.x); x1 = Math.max(x1, o.x); y0 = Math.min(y0, o.y); y1 = Math.max(y1, o.y); vx += (o.vx || 0) / a.length; vy += (o.vy || 0) / a.length; gr = gr || o.gr || o.schiene >= 0; });
        var hoch = asp < 1 ? 0.5 : 1, zv = L.auto ? 5.2 * Math.min(1, asp / 1.2) : klemm(vx * 0.27, -4, 5) * Math.min(1, asp / 1.3); K0.vor += (zv - K0.vor) * e(L.auto ? 9 : Math.abs(vx) > 6 ? 1.9 : 1.3); tx = (x0 + x1) / 2 + K0.vor; var hy = (y0 + y1) / 2;
        if (gr || Math.abs(hy - K0.hy) > 2.4) K0.hy += (hy - (Math.abs(hy - K0.hy) > 2.4 && !gr ? Math.sign(hy - K0.hy) * 2.4 : 0) - K0.hy) * e(gr ? 6 : 20); else K0.hy += (hy - K0.hy) * e(1.2); if (K0.schnitt) K0.hy = hy; K0.fall += (klemm((-vy - 9) * 0.24, 0, 5.4) - K0.fall) * e(5); ty = K0.hy + 2.1 - K0.fall;
        td += Math.max(0, (x1 - x0) - 15 * Math.min(1, asp / 1.6)) * 0.95 / Math.min(1.6, asp) * 1.55 + Math.max(0, (y1 - y0) - 6) * 1.2 + (a.some(function (o) { return o.schiene >= 0; }) ? 2.2 : 0) + klemm(Math.abs(vx) - 12, 0, 12) * 0.12; if (chef && st && st.boss && st.boss.an && !st.boss.tot) { td += 6.5; tx -= 4.2 * Math.min(1, asp / 1.6); } if (L.v.some(function (o) { return x0 > o.x && x0 < o.x + o.w && hy < o.y + 1 && hy > o.y - 8; })) td *= 0.86; td = Math.min(td, 44);
        var hb = td * Math.tan(18 * PI / 180) * asp; tx = Math.max(tx, L.start[0] - 7.4 + Math.min(hb, 16)); tx = Math.min(tx, L.ziel[0] + 8 - Math.min(hb, 14) * 0.6); K0.x += (tx - K0.x) * e(L.auto ? 14 : 7.5); K0.y += (ty - K0.y) * e(9); K0.d += (td - K0.d) * e(2.2); K0.roll *= 0.9;
      }
      var vs = B.versatz, ve = K0.schnitt ? 1 : 1 - Math.exp(-dt * 5); vs.x += (vs.zx - vs.x) * ve; vs.y += (vs.zy - vs.y) * ve; if (Math.abs(vs.x) + Math.abs(vs.y) > 0.002) { kam.setViewOffset(BW, BH, -vs.x * BW, -vs.y * BH, BW, BH); vs.an = 1; } else if (vs.an) { vs.an = 0; kam.clearViewOffset(); }
      K0.schnitt = false; B.wackel = Math.max(0, B.wackel - dt * 1.9); var w = B.wackel * B.wackel, sx = (S(zeit * 71) + S(zeit * 113 + 2)) * 0.33 * w, sy = (S(zeit * 83 + 1) + S(zeit * 127)) * 0.33 * w; kam.position.set(K0.x + sx, K0.y + sy, K0.d); kam.rotation.set(filmK && filmK.nick || 0, filmK && filmK.gier || 0, K0.roll + S(zeit * 61) * 0.012 * w); if (Math.abs(kam.aspect - asp) > 1e-4) { kam.aspect = asp; kam.updateProjectionMatrix(); } kam.updateMatrixWorld();
    }
    B.schnitt = function () { K0.schnitt = true; };
    /* rückt das Bild zur Seite, wenn ein Blatt einen Teil verdeckt: Anteil der Breite und Höhe, rechts und unten positiv */
    B.versatz = { x: 0, y: 0, zx: 0, zy: 0, an: 0 }; B.rueck = function (x, y) { B.versatz.zx = x || 0; B.versatz.zy = y || 0; };
    B.bild = function (x, y, z) { v3.set(x, y, z || 0).project(kam); return [(v3.x * 0.5 + 0.5) * BW, (0.5 - v3.y * 0.5) * BH]; };
    B.blickfeld = function () { var h = K0.d * Math.tan(18 * PI / 180); return { x: K0.x, y: K0.y, b: h * BW / BH, h: h }; };

    /* ---------- Ereignisse der Regeln ---------- */
    function lupe(f, d) { B.lupe = f; B.lupeT = d; } function steh(s) { B.halt = Math.max(B.halt, s); }
    B.ereignis = function (e, st) {
      var d = akt[e.i || 0], f = d ? d.farbe : "#fff", h = st && e.i !== undefined ? st.h[e.i] : null, x = e.x, y = e.y, ruhig = L.tanz, o, i;
      switch (e.k) {
        case "sprung": d.stoss(-4.4); E.sprung(x, y - HH); break;
        case "doppel": d.ueberschlag(1, 0.42); if (h) h.neuSalto = 1; d.stoss(-3); E.doppel(x, y, f); break;
        case "wand": d.stoss(-4); E.wand(x, y, e.d); break;
        case "dash": E.dash(x, y, e.d, f); d.geister = 0.17; d.stoss(-2); break;
        case "segel": d.stoss(-3); E.stuecke("funkel", x, y + 1.2, ["#ffffff", f], 4, { v: 4, g: 0, l: 0.4, s: 0.5, add: 1 }); break;
        case "trick":
          var gold = e.n >= 3 ? "#ffcb39" : "#49f6ff";
          E.ring(x, y + 0.2, gold, 3.7, 0.38, { dick: 0.26 });
          if (!ruhig) {
            E.stuecke("funkel", x, y + 0.15, [gold, "#ffffff", f], 12, { v: 8, w: PI / 2, br: 2.8, g: 14, s: 0.62, l: 0.52, add: 1 });
            if (e.n >= 3) E.konfetti(x, y, 10);
          }
          break;
        case "land": var k = klemm(-e.v / 27, 0, 1); d.stoss(3 + 6 * k); E.land(x, y, k); break;
        case "feder": d.stoss(-7); E.feder(x, y, P.neon); o = liste.p[e.o]; if (o && o.stoss) o.stoss(); break;
        case "wackelt": o = liste.p[e.o]; if (o) o.zustand = 1; E.stuecke("splitter", x, y - 0.4, ["#c5805e", "#ffd0a0"], 5, { v: 4, w: -PI / 2, br: 2, l: 0.6, s: 0.2, weit: 2 }); break;
        case "bricht": o = liste.p[e.o]; if (o) { o.zustand = 2; o.fallt = 0; E.staub(o.p.x + o.p.w / 2, o.p.y - 0.4, 6, { v: 4 }); } break;
        case "schiene": E.schiene(x, y, liste.r[e.o].f); d.stoss(4); liste.r[e.o].m.uniforms.m.value.x = 1; break;
        case "ab": d.stoss(-4); d.ueberschlag(1, 0.45); if (h) h.neuSalto = 1; E.sprung(x, y - HH); break;
        case "ende": d.stoss(-4); E.ende(x, y, RF[B.nr]); d.ueberschlag(1, 0.5); if (h) h.neuSalto = 1; break;
        case "impuls": E.impuls(x, y); B.beben(0.55); if (!ruhig) lupe(0.35, 0.28); E.blitz("#fff2b0", 0.28); G.u.riss.value = 0.8; break;
        case "bosstreffer": if (chef) { chef.treffer = 1; chef.starr = 1; chef.schreien(0.9); chef.rueck = 8; E.einschlag(chef.x + 2, chef.y + 4, chef.farbe); E.einschlag(chef.x - 0.5, chef.y + 1.5, "#ffffff"); B.beben(0.9); steh(0.07); lupe(0.4, 0.5); } break;
        case "wut": if (chef) { chef.treffer = 1; chef.starr = 1; chef.schreien(1.6); E.einschlag(chef.x + 1, chef.y + 3, chef.farbe); E.blitz("#ff5a3c", 0.5); B.beben(0.85); steh(0.06); lupe(0.45, 0.4); } break;
        case "bosstot": if (chef) { chef.treffer = 1; chef.starr = 1; chef.stirbt = 0.001; chef.schreien(2.2); B.beben(1); steh(0.12); lupe(0.25, 1.1); E.blitz("#ffffff", 0.9); B.portal.offen = 1; } break;
        case "gegner": o = liste.g[e.o]; if (o) o.weg = 1; E.gegner(x, y, e.w); B.beben(e.w === "hopp" ? 0.28 : 0.4); if (!ruhig) steh(e.w === "hopp" ? 0.045 : 0.06); if (e.w === "hopp") { d.stoss(-5); d.ueberschlag(1, 0.4); if (h) h.neuSalto = 1; } break;
        case "gegnerda": o = liste.g[e.o]; if (o) { o.weg = 0; o.k = 0; } break;
        case "glas": o = liste.p[e.o]; if (o) o.g.visible = false, o.fort = 1; E.glas(x, y, 4.2); B.beben(0.45); if (!ruhig) steh(0.06); break;
        case "luke": o = liste.p[e.o]; if (o) o.g.visible = false, o.fort = 1; E.luke(x, y); B.beben(0.6); steh(0.07); break;
        case "runter": d.ueberschlag(1, 0.2); E.funken(x, y + 0.5, f, 6, { v: 6, w: PI / 2, br: 1.4, l: 0.3 }); break;
        case "stampf": d.stoss(11); E.stampf(x, y, f); B.beben(0.62); if (!ruhig) steh(0.05); break;
        case "zusammen": E.stampf(x, y, "#ffd24a"); E.strahlen(x, y + 1, "#ffe07a", 16, 0.9); E.ring(x, y + 0.2, "#ffd24a", 20, 0.6, { hy: 0.14 }); B.beben(1); lupe(0.4, 0.35); break;
        case "seil": E.ring(x, y, "#ffe07a", 3, 0.3); E.stuecke("funkel", x, y, ["#ffe07a"], 5, { v: 4, g: 0, l: 0.4, s: 0.5, add: 1 }); break;
        case "los": d.stoss(-5); d.ueberschlag(1, 0.5); if (h) h.neuSalto = 1; E.doppel(x, y, f); break;
        case "muenze": if (liste.m) { liste.m.nimm(e.o); var nt = L.m[e.o][2], mf = nt ? "#" + new T.Color().setHSL(((nt - 55) / 34 + 1) % 1, 0.95, 0.62).getHexString() : P.funke; E.muenze(x, y, mf, e.w === 2); } break;
        case "koenig": liste.q[e.o].g.visible = false; liste.q[e.o].fort = 1; E.koenig(x, y); B.beben(0.3); E.blitz("#ffd24a", 0.22); break;
        case "kern": o = liste.k[e.o]; if (o) { E.kern(x, y, o.gl.farbe); E.blitz("#ffffff", 0.35); if (!ruhig) { steh(0.06); lupe(0.5, 0.25); } o.frei = 1; o.kf.visible = false; glimmer.push({ o: o, x: x, y: y, n: glimmer.length, t: 0 }); B.jubelT = 0.9; } break;
        case "orb": liste.o[e.o].weg = 1; E.orb(x, y, "#5fe0ff"); d.stoss(-3); break;
        case "schalter": liste.s[e.o].an = 1; E.ring(x, y + 0.4, "#6fffb0", 5, 0.4); E.stuecke("stern", x, y + 0.5, ["#6fffb0", "#ffffff"], 8, { v: 8, w: PI / 2, br: 2.4 }); for (i in liste.p) if (liste.p[i].p.tor === L.s[e.o].id) liste.p[i].auf = 1; B.beben(0.25); break;
        case "check": liste.c[e.o].an = 1; E.check(x, y); B.gruss = 0.001; break;
        case "warnung": o = L.f[e.o]; var w = Q.warnung(); w.g.position.set(o.x, o.y, 0); scene.add(w.g); var art = L.boss ? L.boss.art : ["", "welle", "bagger", "wurm", "blitz", "nacht", "schatten"][B.nr], br = art === "blitz" ? Q.blitz() : Q.brocken(art); br.g.visible = false; scene.add(br.g); brocken.push({ n: e.o, t: 0, w: w, b: br, art: art, x: o.x, y: o.y, sx: chef ? chef.x + 2 : o.x + 5, sy: chef ? chef.y + 9 : o.y + 27 }); if (chef) chef.wurf = 1; E.warnung(o.x, o.y); break;
        case "einschlag": brocken.forEach(function (q) { if (q.n === e.o) q.da = 1; }); if (Math.abs(x - K0.x) < 26) { E.einschlag(x, y, { welle: "#7fe8ff", bagger: "#ffb03c", wurm: "#ff9a4a", blitz: "#fff27a", nacht: "#ff5a3c", schatten: "#b48cff" }[L.boss ? L.boss.art : ["", "welle", "bagger", "wurm", "blitz", "nacht", "schatten"][B.nr]]); B.beben(0.5); if (B.nr === 4) A.blitz.value = 0.8; } break;
        case "tod": E.tod(x, y, [f, d.F.farbe.jacke, d.F.farbe.hell]); d.tot = 1; B.beben(0.6); G.u.riss.value = 1; if (!ruhig) steh(0.05); break;
        case "blase": d.tot = 0; d.skala = 0.2; d.gross = 1; E.platz(x, y); break;
        case "befreit": E.platz(x, y); d.stoss(-5); B.freude = 0.001; break;
        case "zurueck": d.tot = 0; d.skala = 0.05; d.gross = 1; d.band.leer(); d.F.schalWeg(); spur.length = 0; dazuk = null; E.zurueck(x, y, f); K0.schnell = 1; break;
        case "hopp": o = akt[e.o === undefined ? 1 - e.i : e.o]; if (o) { o.trage = 0.32; o.stoss(9); } d.stoss(-6); d.ueberschlag(2, 0.62); E.hopp(x, y, f); break;
        case "ziel": E.ring(x, y, "#ffffff", 6, 0.5); E.stuecke("funkel", x, y, ["#ffffff", f], 12, { v: 8, g: 0, l: 0.8, s: 0.6, add: 1 }); break;
        case "sieg": B.sieg = 0.001; E.blitz("#ffffff", 0.6); E.koenig(L.ziel[0], L.ziel[1] + 2); E.konfetti(x - 4, y, 26); E.konfetti(x + 4, y, 26); if (truhe) truhe.offen = 1; break;
        case "takt": E.takt(x, y - 0.4, e.g, f); break;
        case "daneben": E.ring(x, y, "#8f80b0", 2.6, 0.3, { a: 0.5 }); break;
        case "zeit": liste.takt.forEach(function (m) { m.g.visible = true; }); break;
        case "boss": if (chef) { chef.sicht(true); } break;
        case "entwischt": if (truhe) truhe.fort = 0.001; break;
      }
    };
    /* nach einem Neustart ab Laterne: alles wieder an seinen Platz */
    B.abgleich = function (st) { var i, o; for (i in liste.p) { o = liste.p[i]; o.g.visible = !st.weg[i]; o.fort = st.weg[i]; if (o.p.tor !== undefined) o.auf = st.tor[o.p.tor] ? 1 : 0; } for (i in liste.c) liste.c[i].an = +i <= st.ckn ? 1 : 0; for (i in liste.s) liste.s[i].an = st.tor[L.s[i].id]; for (i in liste.q) { liste.q[i].g.visible = !st.koen[i]; liste.q[i].fort = st.koen[i]; } if (liste.m) L.m.forEach(function (q, j) { if (st.muenz[j]) liste.m.nimm(j); }); for (i in liste.k) if (st.kern.indexOf(+i) >= 0) { o = liste.k[i]; if (!o.frei) { o.frei = 1; o.kf.visible = false; glimmer.push({ o: o, x: st.h[0].x, y: st.h[0].y + 2, n: glimmer.length, t: 9 }); } } for (i in liste.g) liste.g[i].weg = st.geg[i] ? 1 : 0; };

    /* ---------- ein Bild ---------- */
    var os = [{}, {}, {}, {}];
    /* st Regelzustand, vis [{x,y}, …] geglättete Orte, zt geglättete Levelzeit. Ohne st: Film oder Vorschau */
    B.tick = function (dt, st, vis, zt) {
      zuletzt = [st, vis, zt]; zeit += dt; B.zeit = zeit; U.t.value = zeit; B.zt = zt === undefined ? zeit : zt; if (B.takt) { var tb = B.takt(); taktwert = tb; } else tb = B.zt * (L.bpm || K.BPM) / 60; B.schlag = tb; var fr = tb - Math.floor(tb); U.puls.value = Math.exp(-fr * 5.2) * (Math.floor(tb) % 4 === 0 ? 1 : 0.72);
      var aus = akt.map(function () { return null; }), i, q, o, held = [], n = akt.length, da = [];
      if (B.film) { B.film(dt, os); akt.forEach(function (d, i) { aus[i] = os[i].aus ? null : os[i]; if (d.gross) { d.skala += dt * 5; if (d.skala >= 1) { d.skala = 1; d.gross = 0; } } }); }
      else if (st) {
        akt.forEach(function (d) { if (d.gross) { d.gross += dt * 3.4; d.skala = schwung(d.gross - 1); if (d.gross >= 2) { d.gross = 0; d.skala = 1; } } if (d.geister > 0) { d.geister -= dt; d.gt = (d.gt || 0) - dt; if (d.gt <= 0 && d.da) { d.gt = 0.045; E.geist(d.F.teile, d.farbe); } } if (d.trage > 0) d.trage -= dt; });
        if (B.solo) {
          var h = st.h[0], v = akt[0], ov = os[0], oz = os[1]; ausRegel(v, h, st, dt, vis[0], ov); ov.vy = h.vy; if (v.tot || h.tot > 0) { ov.weg = 1; } else { ov.weg = 0; merke(ov, h); } var mit = begleite(akt[1], dt, oz, h); if (!mit) { oz.weg = 1; } else oz.weg = 0; if (h.tot > 0 && mit) { oz.pose = "schreck"; oz.blick = "weit"; oz.dreh = 0.6; }
          if (B.sieg) { ov.pose = oz.pose = "tanz"; ov.zs.b = oz.zs.b = tb; } aus[0] = ov; aus[1] = oz;
        } else akt.forEach(function (d, i) { var h = st.h[i], o = aus[i] = os[i]; if (!h || h.fort) { o.weg = 1; return; } ausRegel(d, h, st, dt, vis[i], o); o.vy = h.vy; o.weg = d.tot || h.tot > 0 ? 1 : 0; if (L.auto) { o.x -= i * (n > 2 ? 0.8 : 0.95); o.z = -0.7 * i; } if (d.trage > 0) { o.pose = "traeger"; o.r = 40; } if (h.ziel && !st.won) { o.pose = Math.floor(zeit / 2 + i) % 2 ? "winken" : "warten"; o.dreh = -0.5; o.z = -0.5; o.blick = "froh"; o.x += (i - (n - 1) / 2) * 0.5; } });
        sieger(dt, aus, st, tb); if (B.jubelT > 0) { B.jubelT -= dt; aus.forEach(function (o) { if (o && !o.weg) { o.blick = "froh"; if (o.gr && Math.abs(o.vx) < 2) o.pose = "hoch"; } }); }
        if (!B.solo && B.gruss) { B.gruss += dt; var gl2 = B.gruss > 0.15 && !gesten ? ruhende(aus, 2.6) : []; if (gl2.length > 1) { if (gl2.length > 2) B.gruppe(zufall(["rein", "welle"]), gl2); else B.paar(Math.random() < 0.5 ? "faust" : "klatsch", gl2[0], gl2[1]); B.gruss = 0; } if (B.gruss > 4) B.gruss = 0; }
        if (!B.sieg && !L.auto && !gesten) { var ru = ruhende(aus, 2.6); if (ru.length > 1) { warteGeste += dt; if (warteGeste > 3.4) { warteGeste = -4; zusammen(ru); } } else warteGeste = Math.min(0, warteGeste); }
      }
      gestenTick(dt, aus.map(function (o) { return o && !o.weg ? o : null; }));
      akt.forEach(function (d, i) { var o = aus[i], da = !!o && !o.weg; if (da !== d.da) d.sicht(da); if (da) { d.zeige(dt, o); if (o.band > 0.5 && Math.random() < dt * 16) E.abfall(o.x, o.y, d.spur); held.push(o); } else d.band.tick(dt, d.x || 0, d.y || 0, 0); });
      if (held.length) { var h0 = held[0], h1 = held[1] || held[0]; if (B.eigen && aus[B.eigen] && !aus[B.eigen].weg) h0 = aus[B.eigen]; U.held.value[0].set(h0.x, h0.y - 0.3, 0); U.held.value[1].set(h1.x, h1.y - 0.3, 0); }
      /* wem die Kamera folgt: im Film dem Drehbuch, online der eigenen Figur, sonst allen, die laufen */
      var fuehrer = aus; if (st) { var fh = function (i) { var h = st.h[i]; return { x: vis[i].x, y: vis[i].y, vx: h.tot > 0 ? 0 : h.vx, vy: h.tot > 0 ? 0 : h.vy, gr: h.gr, schiene: h.r }; }; if (B.solo) fuehrer = [fh(0)]; else if (B.eigen !== undefined) fuehrer = [fh(B.eigen)]; else { fuehrer = []; st.h.forEach(function (h, i) { if (!(h.tot > 0) && !h.blase && !h.fort && (!h.ziel || st.h.every(function (o) { return o.ziel || o.fort; }))) fuehrer.push(fh(i)); }); } }
      /* vorderster und hinterster Held, für Truhe, Glimmer und Endgegner */
      var echt = B.solo ? held.slice(0, 1) : held.filter(function (o) { return !o.blase; }), vorn = echt.reduce(function (a, o) { return !a || o.x > a.x ? o : a; }, null), hinten = echt.reduce(function (a, o) { return !a || o.x < a.x ? o : a; }, null);
      if (B.sieg && !filmK) fuehrer = [{ x: L.ziel[0] - 1.2, y: L.ziel[1] + HH, vx: 0, vy: 0, gr: 1, schiene: -1 }]; kamera(dt, fuehrer, st);
      funken.position.set(K0.x*.96,K0.y+(opt.ruhig?0:Math.sin(zeit*.56)*.45),0);
      funken.material.opacity=opt.ruhig ? .55:.64+.24*Math.sin(zeit*2);
      var bf = B.blickfeld(), tz = B.zt; dyn.forEach(function (q) { var s = !karg && q.x1 > bf.x - bf.b - 7 && q.x0 < bf.x + bf.b + 7 && !q.o.fort; q.g.visible = s; if (s && q.tick) q.tick(tz, dt); });
      for (i in liste.p) { o = liste.p[i]; if (o.l && o.zustand) { if (o.zustand === 1) o.l.forEach(function (g, j) { g.position.y = S(zeit * 60 + j * 2) * 0.045; g.rotation.z = S(zeit * 47 + j) * 0.03; }); else { o.fallt += dt; var zu = st && st.br[i] === undefined; o.l.forEach(function (g, j) { if (zu) { g.position.y = 0; g.rotation.z = 0; g.scale.setScalar(Math.min(1, (g.scale.x || 0.01) + dt * 6)); } else { var f = Math.max(0, o.fallt - j * 0.05); g.position.y = -16 * f * f; g.rotation.z = f * (j % 2 ? 3 : -2.4); g.scale.setScalar(f > 1 ? 0.01 : 1); } }); if (zu && o.l[0].scale.x >= 1) o.zustand = 0; } } if (o.an) { var p = o.p, da = K.an(p, tz), fz = (tz % (2 * K.TAKT)) / K.TAKT; fz = p.takt ? (fz + 1) % 2 : fz; var rest = (1.16 - fz) * K.TAKT, bl = da && rest < 0.42 && Math.floor(zeit * 14) % 2; o.an.visible = da && !bl; o.aus.visible = !da || !!bl; var ks = da ? 1 + 0.12 * Math.exp(-fz * 9) : 1; o.an.scale.set(ks, ks, ks); } if (o.innen) { o.auf2 = (o.auf2 || 0) + ((o.auf ? 1 : 0) - (o.auf2 || 0)) * Math.min(1, dt * 4); o.innen.position.y = -o.auf2 * (o.p.h + 0.6); o.innen.position.x = o.auf2 > 0.02 && o.auf2 < 0.97 ? S(zeit * 50) * 0.03 : 0; } }
      wuerfe(dt); begleiter(dt, B.eigen !== undefined && aus[B.eigen] ? aus[B.eigen] : vorn); jagdhund(dt, vorn, st); if (chef) endgegner(dt, st, hinten); geister.forEach(function (g, i) { verfolger(dt, st, g, i); });
      if (liste.m) liste.m.h.value = BH * PR / (2 * Math.tan(18 * PI / 180)); if (B.regie) B.regie(dt);
      A.tick(dt, kam.position, held, BW / BH, BH * PR / (2 * Math.tan(18 * PI / 180))); var vm = held[0] ? Math.abs(held[0].vx || 0) : 0; E.tempo(L.auto ? 0 : klemm((vm - 15) / 9, 0, 1), held[0] && held[0].vx < 0 ? -1 : 1); E.tick(dt); G.u.riss.value = Math.max(0, G.u.riss.value - dt * 3.4);
    };
    function sieger(dt, aus, st, tb) {
      if (!B.sieg) return; var alt = B.sieg, n = aus.length; B.sieg += dt; var t = B.sieg, zx = L.ziel[0], gy = L.ziel[1] + HH;
      aus.forEach(function (o, i) { if (!o || st.h[i] && st.h[i].fort) return; var lx = zx - 0.65 + (i - (n - 1) / 2) * (n > 2 ? 1.45 : 1.9), u = sanft(t / 0.6); o.weg = 0; if (B.sx === undefined) B.sx = []; if (!B.sx[i]) B.sx[i] = [o.x || lx, o.y || gy]; var s0 = B.sx[i]; o.x = s0[0] + (lx - s0[0]) * u; o.y = s0[1] + (gy - s0[1]) * u + S(u * PI) * 1.4; o.z = 0.3; o.roll = 0; o.vx = 0; o.gr = 1; o.boden = L.ziel[1]; o.segel = 0; o.seil = null; o.blase = 0; o.band = 0; o.pose = t < 0.7 ? "sprung" : "tanz"; o.zs.b = tb; o.dreh = (i < n / 2 ? 0.35 : -0.35); o.blick = "froh"; o.schiene = -1; });
      if (t > 0.75 && alt <= 0.75) { if (n > 2) B.gruppe(zufall(["rein", "turm", "welle"])); else B.paar("klatsch"); } if (t > 5 && alt <= 5) { if (n > 2) B.gruppe("reigen"); else B.paar(zufall(["kreis", "leiter", "umarmen"])); }
      if (Math.floor(t * 1.4) !== Math.floor(alt * 1.4) && t < 12 && B.ton && Math.random() < 0.5) B.ton("rakete"); if (Math.floor(t * 1.4) !== Math.floor(alt * 1.4) && t < 12) E.rakete(zx + (Math.random() - 0.5) * 17, L.ziel[1] + 6 + Math.random() * 5, ["#ff5f8a", "#ffd24a", "#5ff0ff", "#a8ff7a", "#c79aff"][Math.floor(Math.random() * 5)]);
    }
    function wuerfe(dt) { for (var i = brocken.length - 1; i >= 0; i--) { var q = brocken[i]; q.t += dt; var u = q.t / 0.85; if (q.art === "blitz") { if (q.da) { q.a = (q.a === undefined ? 1 : q.a - dt * 3.4); q.b.g.visible = q.a > 0; q.b.g.position.set(q.x, q.y, 0.3); q.b.m.set(q.n * 7.3 + Math.floor(zeit * 24), Math.max(0, q.a), 0, 0); } } else { q.b.g.visible = !q.da; var v = klemm(u, 0, 1); q.b.g.position.set(q.sx + (q.x - q.sx) * v, q.sy + (q.y + 0.9 - q.sy) * v * v + (chef ? S(v * PI) * 6 : 0), 0.4); q.b.g.children[0].rotation.z = zeit * 9; if (q.b.g.children[1]) q.b.g.children[1].rotation.z = zeit * 9; if (q.b.s) q.b.s.visible = !chef; } if (q.da && (q.art !== "blitz" || q.a <= 0) || q.t > 3) { scene.remove(q.w.g); scene.remove(q.b.g); brocken.splice(i, 1); } else if (q.da) q.w.g.visible = false; } }
    /* befreite Glimmer fliegen hinterher */
    function begleiter(dt, h) { glimmer.forEach(function (q) { q.t += dt; q.o.g.visible = true; var x, y; if (B.sieg) { x = L.ziel[0] - 2.4 + q.n * 2.4; y = L.ziel[1] + 3.6 + S(zeit * 2.4 + q.n) * 0.25; } else if (h) { x = h.x - (h.dir < 0 ? -1 : 1) * (1.5 + q.n * 0.72); y = h.y + 0.95 + (q.n % 2) * 0.4 + S(zeit * 3 + q.n * 2) * 0.18; } else { x = q.x; y = q.y; } var k = q.t < 0.5 ? 0 : 1 - Math.exp(-dt * (4.6 - q.n * 0.5)); if (Math.hypot(x - q.x, y - q.y) > 24) k = 1; q.x += (x - q.x) * k; q.y += (y - q.y) * k; q.o.g.position.set(q.x, q.y, -0.5); q.o.g.scale.setScalar(q.t < 0.5 ? 1 + S(q.t * 2 * PI) * 0.5 : 0.92); q.o.s.scale.setScalar(2.2); q.o.gl.tick(zeit, B.sieg || q.t < 0.9 ? "jubel" : "flug"); }); }
    function jagdhund(dt, h, st) { if (!truhe) return; var zx = L.ziel[0], x; if (B.sieg) { truhe.x += (zx + 2.6 - truhe.x) * Math.min(1, dt * 6); if (!truhe.auf) { truhe.auf = 1; E.konfetti(zx + 2.6, L.ziel[1] + 1.4, 30); } if (B.sieg < 2.4 && Math.random() < dt * 40) E.stuecke("karo", zx + 2.6, L.ziel[1] + 1.4, ["#ffd24a", "#fff0a0"], 2, { v: 13, w: PI / 2, br: 0.8, l: 1.1 }); } else if (truhe.fort) { truhe.fort += dt; truhe.x += dt * (16 + truhe.fort * 14); } else { x = Math.min(zx + 1.5, (h ? h.x : truhe.x) + 9.5 + S(zeit * 0.7) * 1.8); var v = klemm((x - truhe.x) * 3.4, -2, 27); if (B.film && truhe.film !== undefined) { x = truhe.film; v = (x - truhe.x) * 5; } truhe.vx += (v - truhe.vx) * Math.min(1, dt * 7); truhe.x += truhe.vx * dt; } var y = bahnY(truhe.x), lauf = Math.abs(truhe.vx) > 1 && !B.sieg; truhe.y += (y[0] - truhe.y) * Math.min(1, dt * (y[1] ? 14 : 22)); truhe.g.position.set(truhe.x, truhe.y, -0.4); truhe.g.rotation.y = B.sieg ? 0 : lauf ? 0.75 : -0.5; truhe.g.rotation.z = y[1] ? S(zeit * 9) * 0.25 : 0; truhe.g.visible = !karg && (truhe.fort ? truhe.fort < 2.5 : true); truhe.tick(zeit, dt, lauf); if (lauf && !y[1] && Math.random() < dt * 14) E.staub(truhe.x - 0.7, truhe.y, 1, { seite: -1 }); if (lauf && Math.random() < dt * 9) E.stuecke("karo", truhe.x - 0.6, truhe.y + 1.2, ["#ffd24a"], 1, { v: 5, w: 2.4, br: 1, l: 0.7, s: 0.26 }); }
    B.truhe = function () { return truhe; };
    var karg = false; B.karg = function (v) { karg = v; if (liste.m && !B.film) liste.m.g.visible = !v; if (truhe) truhe.g.visible = !v; if (chef && v) chef.sicht(false); };
    var zuletzt = []; B.schnell = function (dt) { B.tick(dt, zuletzt[0], zuletzt[1], zuletzt[2]); };
    function endgegner(dt, st, h) { var b = st && st.boss; if (b && !B.film) { chef.k += ((b.an || chef.vorhang ? 1 : 0) - chef.k) * Math.min(1, dt * 2.4); var ab = h ? h.x - b.x : 14, zu = h && ab > 12 ? h.x - 12 - (ab - 12) * 0.25 : b.x; chef.rueck = Math.max(0, (chef.rueck || 0) - dt * 3.2); chef.x += (zu - chef.rueck - chef.x) * Math.min(1, dt * 9); if (h) chef.y += (klemm(h.y - HH, chef.y - 3, chef.y + 3) - chef.y) * Math.min(1, dt * 1.6); chef.starr = Math.max(chef.stirbt ? 1 : 0, chef.starr - dt * 0.62); if (h) { chef.hx = h.x - chef.x; chef.hy = h.y - chef.y; } if (b.an && !b.tot) { var nah = klemm(1 - (h ? h.x - b.x : 9) / 10, 0, 1); chef.nah = nah; B.beben(0.12 + nah * 0.16); if (Math.random() < dt * 10) E.staub(chef.x + 1 + Math.random() * 2, chef.y, 1, { f: chef.farbe, v: 5, h: 4 }); if (!B.ton && Math.random() < dt * 0.35) chef.schreien(0.6); } if (chef.stirbt) { chef.stirbt += dt; chef.tot = klemm((chef.stirbt - 0.5) / 1.6, 0, 1); if (chef.tot < 1 && Math.random() < dt * 13) { E.einschlag(chef.x - 1 + (Math.random() - 0.5) * 9, chef.y + Math.random() * 8, Math.random() < 0.5 ? chef.farbe : "#ffffff"); B.beben(0.6); } if (chef.tot >= 1 && !chef.fertig) { chef.fertig = 1; E.koenig(chef.x, chef.y + 4); E.blitz("#ffffff", 0.7); chef.sicht(false); } } } if (chef.g.visible) { chef.g.position.set(chef.x, chef.y, -0.6); chef.tick(dt); } }
    function verfolger(dt, st, geist, n) { var h = st && st.h[n]; if (!h || !h.sp.length || h.sp.length <= L.schatten || h.tot > 0 || h.ziel || h.fort) { if (geist.an) { geist.sicht(false); geist.an = 0; } return; } var a = h.sp[0], b = h.sp[Math.min(h.sp.length - 1, 1)], u = klemm((h.sk % 3) / 3, 0, 1), x = a[0] + (b[0] - a[0]) * u, y = a[1] + (b[1] - a[1]) * u; if (!geist.an) { geist.sicht(true); geist.an = 1; geist.schalWeg(); geist.px = x; geist.py = y; } geist.px += (x - geist.px) * Math.min(1, dt * 20); geist.py += (y - geist.py) * Math.min(1, dt * 20); var vx = (b[0] - a[0]) * 20, vy = (b[1] - a[1]) * 20; geist.ph += Math.abs(vx) * dt * 1.7; geist.g.position.set(geist.px, geist.py - HH, -0.2); geist.g.rotation.y += ((a[2] < 0 ? -1.05 : 1.05) - geist.g.rotation.y) * Math.min(1, dt * 14); geist.tick(dt, Math.abs(vy) < 1.5 ? "lauf" : vy > 0 ? "sprung" : "fall", { ph: geist.ph, m: Math.min(1, Math.abs(vx) / 10) }); if (Math.random() < dt * 24) E.teil("staub", geist.px + (Math.random() - 0.5) * 0.6, geist.py + (Math.random() - 0.5), { l: 0.6, s: 0.5, s1: 0.05, f: "#4a2f8a", vy: 1, z: -0.4 }); }

    /* ---------- Zeichnen, Grösse, Güte ---------- */
    var schlecht = 0, gut = 0;
    B.male = function () { ren.info.reset(); G.male(scene, kam); };
    B.groesse = function (w, h) { BW = Math.max(2, w); BH = Math.max(2, h); ren.setPixelRatio(PR); ren.setSize(BW, BH, false); G.groesse(Math.round(BW * PR), Math.round(BH * PR), stufe); kam.aspect = BW / BH; kam.updateProjectionMatrix(); U.linie.value = 0.019 * BH * PR / (2 * Math.tan(18 * PI / 180)); };
    /* misst die Bildzeit und nimmt bei Bedarf Schärfe oder Leuchten weg */
    B.guete = function (ms) { if (soft || opt.fest || ms > 200) return; if (ms > 22) { schlecht++; gut = 0; } else { schlecht = Math.max(0, schlecht - 0.5); gut++; } if (schlecht > 50) { schlecht = 0; if (stufe === 2) stufe = 1; else if (PR > 1.05) PR = Math.max(1, PR * 0.82); else if (stufe === 1) stufe = 0; else if (PR > 0.7) PR = Math.max(0.68, PR * 0.85); else return; B.groesse(BW, BH); } };
    B.stand = function () { return { stufe: stufe, pr: PR, aufrufe: ren.info.render.calls, dreiecke: ren.info.render.triangles, soft: soft, teilchen: E && E.zahl }; };
    B.setzeStufe = function (s) { stufe = s; B.groesse(BW, BH); };
    B.liste = function () { return liste; }; B.weg = weg; B.sanft = sanft; B.schwung = schwung; B.klemm = klemm;
    B.neuStart = function () { B.sieg = 0; B.sx = undefined; B.jubelT = 0; gesten = null; akt.forEach(function (d) { d.tot = 0; d.gross = 0; d.skala = 1; d.allein = null; }); };
    return B;
  };
})(window);
