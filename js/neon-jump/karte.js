/* Neon Jump · Kampagne: Weltkarte. Je Gebiet sieben kleine Inseln auf der echten Bühne, die Helden fahren auf Lichtschienen von Level zu Level.
   Je mehr Level geschafft sind, desto heller wird das Gebiet. Dieselbe Bühne trägt den Titel, die Figurenwahl und die Garderobe. */
(function (root) {
  "use strict";
  var K = root.JumpKern, D = root.JumpLevel, PF = root.JumpProfil, S = root.JumpKlang, Z = root.JumpZeichen, HH = K.HH, PI = Math.PI, SCHRITT = 12.6;
  var HOCH = [[0, 2.6, 0.8, 3.8, 1.8, 4.6, 2.8, 4.2], [0, 1.8, 4.2, 2.2, 5, 3, 5.6, 4.4]];
  function klemm(x, a, b) { return x < a ? a : x > b ? b : x; } function sanft(u) { u = klemm(u, 0, 1); return u * u * (3 - 2 * u); } function wahl(l) { return l[Math.floor(Math.random() * l.length)]; }

  root.JumpKarte = function (N) {
    var B = N.B, M = { an: false, welt: 1, ort: "1-1", art: "karte" }, d = document, el = N.karteEl, L = null, orte = [], dinge = [], marken = [], helden = [], gang = null, kam = { x: 0, y: 0, d: 30, z: null }, dunkel = 0, dunkelZiel = 0, gesteT = 4, neuWeg = null, zeit = 0, wischen = null, dom = {}, n = 2;
    function stand() { return N.spiel.stand(); } function def(id) { return PF.DEF[id]; }

    /* ---------- Bühne ---------- */
    function baueWelt(w) {
      var H = HOCH[w % 2 ? 0 : 1], i; L = { def: { id: "karte" + w, welt: w }, p: [], r: [], w: [], x: [], n: [], l: [], m: [], k: [], o: [], s: [], c: [], f: [], g: [], h: [], q: [], v: [], frist: 0, start: [4, 0], boss: null, gleiten: false, schatten: 0 };
      orte = PF.IDS.slice((w - 1) * 7, w * 7).map(function (id, i) { return { id: id, i: i, x: 4 + i * SCHRITT, y: H[i] }; }); L.leer = []; orte.forEach(function (o) { L.p.push({ x: o.x - 3.5, y: o.y, w: 7, h: 17, boden: 1 }); L.leer.push([o.x - 2.6, o.x + 2.6, o.y]); });
      for (i = 0; i < 6; i++) L.r.push({ a: [orte[i].x + 2.8, orte[i].y + 0.55], b: [orte[i + 1].x - 2.8, orte[i + 1].y + 0.55], arch: 1.3 + (i % 3) * 0.7 }); var e = { x: orte[6].x + SCHRITT, y: H[7] }; L.p.push({ x: e.x - 3.4, y: e.y, w: 6.8, h: 17, boden: 1 }); L.r.push({ a: [orte[6].x + 2.8, orte[6].y + 0.55], b: [e.x - 2.8, e.y + 0.55], arch: 1.4 }); L.ziel = [e.x + 0.6, e.y]; L.unten = -12; L.oben = 16; return K.fertig(L);
    }
    /* Helden: allein zwei, sonst so viele wie die Gruppe */
    function lade(w, wer) {
      var q = wer || N.spiel.spieler(); M.welt = w; n = Math.max(2, q.zahl); B.film = null; B.kamera(null); baueWelt(w); B.lade(L, { zahl: n, art: q.art, satz: q.satz, spur: q.spur }); B.eigen = undefined; bestuecke(w); helden = []; for (var i = 0; i < n; i++) helden.push({ x: 0, y: 0, dir: 1, ph: i, pose: "stand", t: Math.random() * 3 });
      dunkelZiel = dunkelheit(w); dunkel = dunkelZiel; B.A.nacht(dunkel); B.film = zeige; B.regie = null; gang = null; B.neuStart();
    }
    function dunkelheit(w) { var s = stand(), f = 0; if (!s) return w === 1 ? 0.25 : 0; for (var i = 1; i < 6; i++) if (PF.fertig(s, w + "-" + i)) f++; return 0.5 * (1 - f / 5); }
    /* was auf den Inseln steht: Laternen, der Endgegner klein im Hintergrund, Note, Truhe, befreite Glimmer */
    function bestuecke(w) {
      var s = stand(), T = B.T, Q = B.Q, li = B.liste(); dinge = [];
      orte.forEach(function (o, i) {
        var fertig = s && PF.fertig(s, o.id), g = s && s.lv[o.id] ? s.lv[o.id].g : 0, x; o.offen = !s ? i === 0 : N.spiel.offen(o.id); o.fertig = fertig;
        if (i < 5) { x = Q.laterne(); x.g.position.set(o.x + (i === 4 ? -2.4 : 2.1), o.y, -1.1); B.scene.add(x.g); dinge.push({ o: o, tick: function (t, dt) { x.g.visible = M.art !== "wahl" && M.art !== "schrank"; x.tick(t, dt, o.fertig ? 1 : 0); } }); }
        if (i === 4 && !fertig) { var c = root.JumpChef(T, B.W, B.D, Q, B.scene, def(o.id).boss.art); c.k = 1; c.x = o.x + 1.5; c.y = o.y; c.sicht(false); c.hx = -6; c.hy = 1; dinge.push({ o: o, weg: function () { c.weg(); }, fern: function () { c.sicht(false); }, tick: function (t, dt) { c.k = 1; c.sicht(true); c.g.scale.setScalar(0.34); c.g.position.set(o.x + 1.2 + Math.sin(t * 0.5) * 0.4, o.y - 0.1 + Math.sin(t * 0.8) * 0.25, -4.6); c.maul = Math.max(0, Math.sin(t * 0.7) - 0.6) * 2; c.tick(dt); } }); }
        if (i === 5) { x = noteBauen(); x.position.set(o.x + 2, o.y + 1.7, -0.9); B.scene.add(x); dinge.push({ o: o, tick: function (t) { x.rotation.y = Math.sin(t * 1.3) * 0.6; x.position.y = o.y + 1.6 + Math.abs(Math.sin((B.schlag || 0) * PI)) * 0.3; } }); }
        if (i === 6) { x = Q.truhe(); x.g.position.set(o.x + 2, o.y, -0.7); x.g.rotation.y = -0.5; B.scene.add(x.g); dinge.push({ o: o, tick: function (t, dt) { var h = o.fertig ? 0 : Math.max(0, Math.sin(t * 1.7)) * Math.abs(Math.sin(t * 13)) * 0.12; x.auf = o.fertig ? 1 : 0; x.g.position.y = o.y + h; x.tick(t, dt, false); } }); }
        for (var k = 0; k < 3; k++) if (g >> k & 1) (function (k) { var gl = Q.glimmer(((w - 1) * 7 + i) * 3 + k), gx = o.x + [-2.7, -1.5, 2.95][k], gz = [-0.7, -1.5, -0.2][k]; gl.g.position.set(gx, o.y + 0.38, gz); gl.g.scale.setScalar(0.95); B.scene.add(gl.g); dinge.push({ o: o, tick: function (t) { var da = helden[0] && Math.abs(helden[0].x - o.x) < 5; gl.g.position.y = o.y + 0.38 + (da ? Math.abs(Math.sin(t * 5 + k * 2)) * 0.35 : 0); gl.tick(t, da ? "jubel" : ""); } }); })(k);
      });
      for (var i = 0; i < 6; i++) li.r[i].fort = !(orte[i + 1].offen || s && orte[i].fertig && i < 4); li.r[6].fort = !(s && w < 6 && PF.fertig(s, w + "-5")); if (!orte[6].offen) li.r[5].fort = true; B.portal.offen = li.r[6].fort ? 0.12 : 1;
    }
    function noteBauen() { var T = B.T, s = new T.Shape(); s.moveTo(-0.1, 0); s.absellipse(-0.36, 0, 0.36, 0.27, 0, PI * 2, false, 0.3); var b = B.W.bau(), g = new T.ExtrudeGeometry(s, { depth: 0.16, bevelEnabled: true, bevelThickness: 0.06, bevelSize: 0.05, bevelSegments: 2, curveSegments: 14 }); g.translate(0, 0, -0.08); b.rein(g, "#ffd84a", 0, 0, 1, 0.5, "#fff6c0"); b.rein(new T.BoxGeometry(0.13, 1.35, 0.17), "#ffd84a", [-0.06, 0.68, 0], 0, 1, 0.5, "#fff6c0"); b.rein(new T.BoxGeometry(0.62, 0.24, 0.17), "#ffd84a", [0.22, 1.22, 0], [0, 0, -0.35], 1, 0.5, "#fff6c0"); var f = b.fertig(), gr = new T.Group(); gr.add(new T.Mesh(f, B.Q.stoff), new T.Mesh(f, B.Q.kontur), B.Q.schein("#ffd84a", 3.4, 0.5)); return gr; }

    /* ---------- Wege der Helden ---------- */
    function pfad(a, b) {
      var p = [], dir = b > a ? 1 : -1, i, o, z, r, A, E, m, k; function strecke(x0, y0, x1, y1, hoch, pose, boden) { var m = Math.max(2, Math.ceil(Math.hypot(x1 - x0, y1 - y0) / 0.28)); for (var u = 1; u <= m; u++) p.push({ x: x0 + (x1 - x0) * u / m, y: y0 + (y1 - y0) * u / m + Math.sin(u / m * PI) * hoch + HH, pose: pose, dir: dir, roll: 0, boden: boden, v: pose === "lauf" ? 9.5 : 11.5, sch: -1 }); }
      for (i = a; i !== b; i += dir) {
        o = orte[i]; z = orte[i + dir]; k = dir > 0 ? i : i - 1; r = L.r[k]; A = dir > 0 ? r.a : r.b; E = dir > 0 ? r.b : r.a; strecke(o.x, o.y, A[0] - dir * 1.1, o.y, 0, "lauf", o.y); strecke(A[0] - dir * 1.1, o.y, A[0], A[1], 0.8, "sprung"); m = Math.ceil(r.l / 0.3);
        for (var u = 1; u <= m; u++) { var rt = dir > 0 ? u / m : 1 - u / m, q = K.punkt(r, rt), t = K.richtung(r, rt); p.push({ x: q[0] - t[1] * HH, y: q[1] + t[0] * HH, pose: "schiene", dir: dir, roll: Math.atan2(t[1], t[0]), v: 23, sch: k, rt: rt }); } strecke(E[0], E[1], E[0] + dir * 1.3, z.y, 0.9, "sprung"); strecke(E[0] + dir * 1.3, z.y, z.x, z.y, 0, "lauf", z.y);
      }
      var l = 0; p.forEach(function (q, i) { if (i) l += Math.hypot(q.x - p[i - 1].x, q.y - p[i - 1].y); q.s = l; }); return { p: p, l: l, s: 0, dir: dir, eile: Math.abs(b - a) > 2 ? 1.9 : Math.abs(b - a) > 1 ? 1.45 : 1, i: [], ziel: b };
    }
    function platz(k, dir) { return -dir * k * 1.35 + (n > 2 ? dir * (n - 2) * 0.5 : 0); }
    function stelleHin(i) { var o = orte[i]; gang = null; helden.forEach(function (h, k) { h.x = o.x + platz(k, 1); h.y = o.y + HH; h.dir = 1; h.pose = "stand"; h.roll = 0; h.boden = o.y; h.band = 0; }); }
    function leer(o) { o.weg = 0; o.aus = 0; o.z = 0; o.roll = 0; o.dreh = undefined; o.drehr = undefined; o.flach = undefined; o.blick = "normal"; o.segel = 0; o.seil = null; o.blase = 0; o.band = 0; o.breit = 0.42; o.vx = 0; o.gr = 1; o.r = 18; o.skala = 1; o.druck = 0; o.rolle = undefined; o.schiene = -1; o.boden = undefined; }
    function zeige(dt, os) {
      zeit += dt; var i, k, h, o, q, a; if (gang) { var kopf = gang.p[Math.min(gang.p.length - 1, gang.i[0] || 0)]; gang.s += kopf.v * gang.eile * dt; }
      for (k = 0; k < n; k++) {
        h = helden[k]; o = os[k]; leer(o); a = B.akt[k]; var ax = h.x, ay = h.y;
        if (gang) {
          var s = Math.min(gang.l - (k ? Math.abs(platz(k, gang.dir) - platz(0, gang.dir)) : 0) + platz(0, gang.dir) * gang.dir, gang.s - k * 1.5); i = gang.i[k] || 0; while (i < gang.p.length - 1 && gang.p[i].s < s) i++; gang.i[k] = i; q = gang.p[i]; var x = q.x, y = q.y; if (s < 0) { x = gang.p[0].x + s * gang.dir; y = gang.p[0].y; }
          var u = 1 - Math.exp(-dt * (gang.s < 4 ? 14 : 60)); h.x += (x - h.x) * u; h.y += (y - h.y) * u; h.dir = gang.dir; h.pose = s < 0 ? "lauf" : q.pose; h.roll = s < 0 ? 0 : q.roll; h.boden = s < 0 ? gang.p[0].boden : q.boden; h.sch = s < 0 ? -1 : q.sch; h.rt = q.rt; var v = dt > 0 ? Math.hypot(h.x - ax, h.y - ay) / dt : 0; h.v = v; if (h.pose === "lauf" && v < 0.7) h.pose = "stand";
          if (h.pose === "schiene" && h.alt !== "schiene") S.spiel("schiene", { laut: 0.5, dicht: 0.05 }); if (h.pose === "sprung" && h.alt !== "sprung") { S.spiel("sprung" + (k % 3), { laut: 0.4 }); a.stoss(-1.2); } if (h.alt === "sprung" && h.pose === "lauf") { a.stoss(2); B.E.staub(h.x, h.y - HH, 4); } h.alt = h.pose;
        }
        o.x = h.x; o.y = h.y; o.dir = h.dir; o.pose = h.pose; o.roll = h.roll || 0; o.boden = h.boden; o.zs = a.z; var z = a.z;
        if (h.pose === "lauf") { var m = Math.min(1, h.v / 10.5); a.ph += h.v * dt * (1.62 + 0.9 * (1 - m)); z.ph = a.ph; z.m = m; o.r = 26; o.vx = h.v * h.dir; }
        else if (h.pose === "schiene") { o.r = 22; o.flach = 1.2; o.band = 1; o.breit = 0.5; o.schiene = h.sch; o.vx = h.dir * 23; if (k < 2 && n === 2) { o.pose = "paar"; z.vorn = k === 0; o.blick = "froh"; } var sg = B.liste().r[h.sch]; if (sg) { if (k === 0) sg.m.uniforms.m.value.set(1, h.rt * L.r[h.sch].l, 0, 0); if (Math.random() < dt * 40) { var pt = K.punkt(L.r[h.sch], h.rt), tg = K.richtung(L.r[h.sch], h.rt); B.E.schleif(pt[0], pt[1], tg[0] * h.dir, tg[1] * h.dir, sg.f); } } }
        else if (h.pose === "sprung") { o.band = 0.4; o.r = 20; }
        else ruhe(k, h, o, dt);
      }
      if (gang && gang.s > gang.l + n * 1.5) { M.angekommen = true; gang = null; helden.forEach(function (h) { h.pose = "stand"; }); } S.schleife("schleif", gang && helden[0].pose === "schiene" ? 0.3 : 0, 1);
      dinge.forEach(function (q) { if (Math.abs(q.o.x - kam.x) < 44) q.tick(zeit, dt); else if (q.fern) q.fern(); }); if (Math.abs(dunkel - dunkelZiel) > 0.002) { dunkel += klemm(dunkelZiel - dunkel, -dt * 0.22, dt * 0.22); B.A.nacht(dunkel); } if (neuWeg) wegWaechst(dt);
      gesteT -= dt; if (!gang && gesteT <= 0 && B.gesteFrei()) { gesteT = 6 + Math.random() * 6; if (M.art === "karte" || M.art === "titel") { if (n > 2 && Math.random() < 0.6) B.gruppe(wahl(["welle", "rein", "reigen", "tanz"]), undefined, 1); else B.paar(wahl(["klatsch", "faust", "schnick", "ruecken", "kreis", "tanz", "leiter"]), B.akt[0], B.akt[1], 1); } }
      kamera(dt); marken.length && ortsmarken();
    }
    /* stehen: Blick zur Kamera, ab und zu etwas Eigenes. In der Figurenwahl zeigt sich die gewählte */
    function ruhe(k, h, o, dt) {
      var z = B.akt[k].z; h.t -= dt; o.dreh = h.dreh === undefined ? 0.42 * h.dir : h.dreh; if (h.t <= 0) { h.t = 3 + Math.random() * 6; h.was = h.was ? "" : wahl(["winken", "tanz", "", "gitarre", "zeigen", ""]); if (h.was) h.t = 2.2; }
      if (M.art === "wahl") { var w = M.wahlen, ich = w ? w[k] > 0 : k === M.gewaehlt; o.dreh = ich ? 0 : w ? (k < 2 ? 0.35 : -0.35) : (k < M.gewaehlt ? 0.55 : -0.55); o.z = w ? (ich ? 0.3 : -0.4) : ich ? 0.9 : -0.3; o.blick = ich ? "froh" : "normal"; o.pose = ich ? (h.wahlT > 0 || w && w[k] === 2 ? "hoch" : "tanz") : "stand"; z.b = B.schlag || 0; if (h.wahlT > 0) h.wahlT -= dt; o.skala = ich ? 1.12 : 0.94; return; }
      if (M.art === "schrank") { /* nur die gewählte Figur; für die Lichtspur fliegt sie eine Schleife */
        var hier = orte[ortNr(M.ort)]; if (k !== (M.wer || 0)) { o.weg = 1; return; } o.x = hier.x; o.dreh = M.drehung; o.pose = h.wahlT > 0 ? "hoch" : "stand"; if (h.wahlT > 0) { h.wahlT -= dt; o.blick = "froh"; }
        if (M.probe) { h.w = (h.w || 0) + dt * 5.2; o.x = hier.x + Math.sin(h.w) * 1.25; o.y = hier.y + HH + 1.2 - Math.cos(h.w) * 1.05; o.roll = Math.atan2(Math.sin(h.w) * 1.05, Math.cos(h.w) * 1.25); o.pose = "schiene"; o.dreh = undefined; o.boden = undefined; o.gr = 0; o.band = 1; o.breit = 0.5; o.r = 60; o.blick = "froh"; o.vx = Math.cos(h.w) * 8; } return; }
      if (h.was && B.gesteFrei()) { o.pose = h.was; z.b = B.schlag || 0; z.ph = zeit * 9; o.blick = "froh"; if (h.was === "winken" || h.was === "gitarre") o.dreh = 0.1; }
    }

    /* ---------- Kamera ---------- */
    function ziel() {
      var h = helden[0], asp = N.breit / N.hoch, hoch = asp < 1, flach = N.hoch <= 540, o = orte[ortNr(M.ort)] || orte[0];
      if (M.art === "titel") return hoch ? { x: h.x - 0.6, y: h.y + 1.1, d: 11 } : { x: h.x - 3.4 * Math.min(1.2, asp / 1.6), y: h.y + 1.5, d: 11.5 }; if (M.art === "wahl") return { x: o.x, y: o.y + (d.body.dataset.blatt === "raum" ? (hoch ? -0.6 : flach ? -0.5 : 0.1) : hoch ? 0.4 : flach ? (d.body.dataset.blatt === "neu" ? -0.75 : 0.1) : 0.95), d: hoch ? Math.max(8.6, 4.6 / asp) : 11.5 }; if (M.art === "schrank") return { x: o.x, y: o.y + HH + (hoch ? 0.45 : 0.55), d: hoch ? 8.6 : 8 };
      return hoch ? { x: h.x, y: h.y - 2.2, d: 19 } : { x: klemm(h.x + 2, 4 + 14, orte[6].x - 2), y: h.y * 0.45 + (flach ? -0.75 : 0.1), d: flach ? 33 : 35 };
    }
    function kamera(dt) { if (kam.fremd) return; var z = ziel(), k = kam.schnitt ? 1 : 1 - Math.exp(-dt * (gang ? 5 : 3.2)); kam.schnitt = 0; kam.x += (z.x - kam.x) * k; kam.y += (z.y - kam.y) * k; kam.d += (z.d - kam.d) * k; B.kamera({ x: kam.x, y: kam.y + Math.sin(zeit * 0.5) * 0.12, d: kam.d, roll: 0 }); }
    /* 3D-Orte in Bildpunkte: Schilder an der Inselkante */
    function ortsmarken() { marken.forEach(function (m) { var p = B.bild(m.o.x, m.o.y - 1.75, 1.5); m.e.style.transform = "translate(" + p[0].toFixed(1) + "px," + p[1].toFixed(1) + "px)"; m.e.style.visibility = p[0] < -60 || p[0] > N.breit + 60 ? "hidden" : ""; }); }
    /* ein neuer Weg: Licht läuft über die Lücke, dann steht die Schiene */
    function wegWaechst(dt) { var w = neuWeg; w.t += dt; var r = L.r[w.r], u = klemm((w.t - 0.5) / 0.9, 0, 1); if (u > 0 && u < 1) { var q = K.punkt(r, u); for (var i = 0; i < 3; i++) B.E.abfall(q[0], q[1], "sterne"); if (!w.ton) { w.ton = 1; S.spiel("tor", { laut: 0.6 }); } } if (u >= 1) { B.liste().r[w.r].fort = false; B.E.ring && B.E.ring(orte[w.r + 1] ? orte[w.r + 1].x : L.ziel[0], (orte[w.r + 1] ? orte[w.r + 1].y : L.ziel[1]) + 1, "#ffd84a", 3); S.spiel("aufstieg", { laut: 0.5 }); neuWeg = null; if (w.f) w.f(); } }

    /* ---------- Bedienfläche ---------- */
    function knopf(k, z, t, f, titel) { var b = d.createElement("button"); b.type = "button"; b.className = k; b.innerHTML = Z(z) + (t ? "<span>" + t + "</span>" : ""); if (titel) b.setAttribute("aria-label", titel); b.addEventListener("click", f); return b; }
    function baueDom() {
      el.innerHTML = '<div class="k-orte"></div><header class="k-kopf"><button type="button" class="k-profil"></button><div class="k-leiste"></div></header><div class="k-welt"><h1></h1><p></p><nav class="k-welten" aria-label="Gebiete"></nav></div><section class="k-tafel" aria-live="polite"></section>'; dom.orte = el.querySelector(".k-orte"); dom.kopf = el.querySelector(".k-kopf"); dom.profil = el.querySelector(".k-profil"); dom.leiste = el.querySelector(".k-leiste"); dom.welt = el.querySelector(".k-welt"); dom.tafel = el.querySelector(".k-tafel");
      dom.profil.addEventListener("click", function () { N.menue.zeige(N.gruppe ? "koop" : "profile"); }); [["zwei", "Zusammen", "koop"], ["hemd", "Garderobe", "garderobe"], ["stern", "Extras", "extras"], ["rad", "Einstellungen", "einst"]].forEach(function (q) { var b = knopf("k-knopf k-" + q[2], q[0], q[1], function () { if (q[2] === "koop") N.zusammen(); else N.menue.zeige(q[2]); }); dom.leiste.appendChild(b); });
      dom.l = knopf("k-pfeil k-l", "links", "", function () { weltWechsel(-1); }, "Vorheriges Gebiet"); dom.r = knopf("k-pfeil k-r", "rechts", "", function () { weltWechsel(1); }, "Nächstes Gebiet"); el.appendChild(dom.l); el.appendChild(dom.r);
      dom.orte.addEventListener("pointerdown", function (e) { wischen = { x: e.clientX, id: e.pointerId }; }); el.addEventListener("pointerup", function (e) { if (!wischen) return; var dx = e.clientX - wischen.x; wischen = null; if (Math.abs(dx) > 46) M.schritt(dx < 0 ? 1 : -1); });
    }
    function sternreihe(b) { return [1, 2, 4].map(function (k) { return Z("stern", b & k ? "da" : "leer"); }).join(""); }
    function marke(o) {
      var s = stand(), lv = s && s.lv[o.id], b = d.createElement("button"), i = o.i; b.type = "button"; b.className = "k-ort" + (o.offen ? "" : " zu") + (lv && lv.s ? " fertig" : "") + (i === 4 ? " boss" : i === 5 ? " musik" : i === 6 ? " truhe" : ""); b.innerHTML = "<i>" + (!o.offen ? Z("schloss") : i === 4 ? Z("boss") : i === 5 ? Z("note") : i === 6 ? Z("truhe") : "<b>" + (i + 1) + "</b>") + '</i><span class="k-sterne">' + (o.offen ? sternreihe(lv ? lv.s : 0) : "") + "</span>"; b.setAttribute("aria-label", o.id + " " + def(o.id).name + (o.offen ? "" : ", gesperrt"));
      b.addEventListener("click", function () { if (N.netz && N.netz.frage(o.offen ? o.id : "")) return; if (M.ort === o.id && !gang) { if (o.offen) M.spiele(); } else waehle(o.id); }); dom.orte.appendChild(b); return { e: b, o: o };
    }
    function maleDom() {
      var s = stand(), w = D.WELT[M.welt - 1], g = N.gruppe, p = N.P.aktiv(); dom.orte.innerHTML = ""; marken = orte.map(marke); el.style.setProperty("--welt", w.farbe); dom.welt.querySelector("h1").textContent = w.name; var fg = s ? PF.glimmer(s, M.welt) : 0; dom.welt.querySelector("p").innerHTML = "<span>" + Z("stern") + (s ? PF.sterne(s, M.welt) : 0) + "/21</span><span>" + Z("glimmer") + fg + "/21</span>" + (s ? '<span class="k-balken"><i style="transform:scaleX(' + (PF.sterne(s) / 126).toFixed(3) + ')"></i></span><span>' + PF.sterne(s) + "/126 · " + PF.rang(PF.sterne(s)).name + "</span>" : "");
      if (g) dom.profil.innerHTML = Z("zwei") + "<span><b>" + g.namen.map(root.JumpEsc).join(" + ") + "</b><small>" + PF.sterne(s) + " Sterne zusammen</small></span>"; else if (p) { var r = PF.rang(PF.sterne(p)); dom.profil.innerHTML = gesicht(p.art, p.satz[p.art]) + "<span><b>" + root.JumpEsc(p.name) + "</b><small>" + r.name + "</small></span><em>" + Z("funke") + p.funken + "</em>"; }
      var nv = dom.welt.querySelector("nav"); nv.innerHTML = ""; D.WELT.forEach(function (x, i) { var b = d.createElement("button"), auf = N.spiel.offen((i + 1) + "-1"); b.type = "button"; b.className = (i + 1 === M.welt ? "an" : "") + (auf ? "" : " zu"); b.style.setProperty("--f", x.farbe); b.setAttribute("aria-label", x.name + (auf ? "" : ", gesperrt")); b.tabIndex = -1; b.addEventListener("click", function () { weltWechsel(i + 1 - M.welt); }); nv.appendChild(b); });
      dom.leiste.querySelector(".k-extras").classList.toggle("neu", !!p && p.tag.d !== PF.datum()); dom.l.hidden = M.welt <= 1; dom.r.hidden = M.welt >= 6; dom.r.classList.toggle("zu", M.welt < 6 && !N.spiel.offen((M.welt + 1) + "-1")); M.tafel();
    }
    function gesicht(art, satz) { return N.menue.gesicht(art, satz); }
    /* Tafel zum gewählten Level: Missionen, Bestzeit, Glimmer, Spielen */
    M.tafel = function () {
      var o = orte[ortNr(M.ort)], q = def(M.ort), s = stand(), lv = s && s.lv[M.ort], m = PF.missionen(q), h = s && s.halt && s.halt.id === M.ort && s.halt.ckn >= 0 ? s.halt : null, t = dom.tafel, nr = PF.IDS.indexOf(M.ort) * 3; marken.forEach(function (k) { k.e.classList.toggle("an", k.o.id === M.ort); k.e.setAttribute("aria-current", k.o.id === M.ort ? "true" : "false"); });
      var gl = [0, 1, 2].map(function (k) { return '<i class="' + (lv && lv.g >> k & 1 ? "da" : "leer") + '" style="--z:' + N.menue.glimmerFarbe(nr + k) + '">' + Z("glimmer") + "</i>"; }).join(""); t.classList.toggle("zu", !o.offen);
      t.innerHTML = '<i class="t-bild" style="background-image:url(' + N.menue.bild("level/" + M.ort) + ')"></i><div class="t-kopf"><p>' + (q.boss ? "Endgegner" : q.tanz ? "Musiklevel" : q.truhe ? "Truhenjagd" : "Level") + " " + M.ort + "</p><h2>" + root.JumpEsc(q.name) + "</h2></div>" + (o.offen ? '<ul class="t-ziele">' + m.map(function (x, i) { return '<li class="' + (lv && lv.s >> i & 1 ? "da" : "") + '">' + Z("stern") + "<span>" + x + "</span></li>"; }).join("") + '</ul><p class="t-werte"><span class="t-glimmer">' + gl + "</span>" + (lv && lv.z ? "<span>" + Z("uhr") + root.JumpUhr(lv.z, 1) + "</span>" : "") + "</p>" : '<p class="t-grund">' + Z("schloss") + PF.grund(s || PF.stand(), M.ort) + "</p>");
      if (o.offen && N.P.G.einst.wild) t.insertAdjacentHTML("beforeend", '<p class="t-sturm">Sturm-Modus ist an: Endgegner und Gegner sind schwerer.</p>');
      var f = d.createElement("div"); f.className = "t-tun"; if (N.netz && N.netz.gast()) { f.innerHTML = "<p class=\"t-gast\"><b>" + root.JumpEsc(N.netz.chef()) + " wählt</b><small>Tippe auf ein Level, um es vorzuschlagen.</small></p>"; } else if (o.offen) { if (h) f.appendChild(knopf("knopf gross t-spielen", "laterne", "Weiter ab Laterne " + (h.ckn + 1), function () { M.spiele(h); })); f.appendChild(knopf("knopf " + (h ? "" : "gross t-spielen"), "spiel", h ? "Von vorn" : "Spielen", function () { M.spiele(); })); } t.appendChild(f);
      if (N.nachTafel) N.nachTafel(t, o);
    };
    M.fokus = function () { var b = dom.tafel.querySelector(".t-spielen") || (marken[ortNr(M.ort)] || {}).e; if (b && b.focus) b.focus({ preventScroll: true }); };
    function ortNr(id) { return Math.max(0, Math.min(6, +id[2] - 1)); }
    /* erreichbar ist jede Insel, zu der die Schienen stehen; gesperrte zeigt die Tafel, ohne hinzufahren */
    function waehle(id, still) { if (N.netz) N.netz.ort(id); var j = ortNr(id), i = ortNr(M.steht || M.ort); M.ort = id; M.tafel(); if (!still) S.spiel("wahl", { laut: 0.5 }); if (orte[j].offen && (gang ? gang.ziel : i) !== j) { if (gang) stelleHin(gang.ziel); gang = pfad(gang ? gang.ziel : i, j); M.steht = id; } }
    M.waehle = waehle; M.schritt = function (r) { if (N.netz && N.netz.gast()) return true; var j = ortNr(M.ort) + r; if (j < 0) return weltWechsel(-1); if (j > 6 || !orte[j].offen && j > ortNr(M.ort) && !orte[ortNr(M.ort)].offen) return weltWechsel(1); waehle(orte[j].id); M.fokus(); return true; };
    function weltWechsel(r) { if (N.netz && N.netz.gast()) return true; var w = M.welt + r; if (!r || w < 1 || w > 6 || M.wechsel) return false; if (!N.spiel.offen(w + "-1")) { S.spiel("fehler", { laut: 0.5 }); dom.r.classList.remove("nein"); void dom.r.offsetWidth; dom.r.classList.add("nein"); return true; } M.wechsel = true; N.A.farben([D.WELT[w - 1].farbe, "#170d2b", "#5ff0ff", "#170d2b", D.WELT[M.welt - 1].farbe]); N.A.vorhang(true, function () { setTimeout(function () { M.ort = w + (r > 0 ? "-1" : "-5"); if (!N.spiel.offen(M.ort)) M.ort = w + "-1"; aufbauen(w); N.A.vorhang(false); M.wechsel = false; M.fokus(); }, 30); }); return true; }
    function aufbauen(w, von) { if (N.netz && M.art === "karte") N.netz.ort(von || M.ort); lade(w); M.steht = von || M.ort; stelleHin(ortNr(M.steht)); kam.schnitt = 1; maleDom(); S.umwelt(w); }

    /* ---------- von aussen ---------- */
    /* id: Level, zu dem es weitergeht. Kam es gerade frei, wächst zuerst der Weg */
    M.oeffne = function (id, art) {
      M.an = true; M.art = art || "karte"; var s = stand(), alt = M.ort, x = id || M.ort || s && s.weit || "1-1"; if (!def(x)) x = "1-1"; if (s && !N.spiel.offen(x)) x = PF.naechstes(s) || "1-1"; var w = +x[0], von = M.art === "karte" && id && alt !== x && +alt[0] === w && N.spiel.offen(alt) ? alt : null; M.ort = von || x; aufbauen(w, von); N.spiel.lage = "karte"; S.musik("karte", { blende: 1.2 }); S.antrieb(0.6, 0.5); S.dumpf(0); zeigeDom();
      if (von) { var frisch = M.gesehen && !M.gesehen[x]; if (frisch && ortNr(x) === ortNr(von) + 1) { B.liste().r[ortNr(von)].fort = true; neuWeg = { r: ortNr(von), t: 0, f: function () { if (M.ort === von) waehle(x, 1); } }; } else setTimeout(function () { if (M.an && M.ort === von) waehle(x, 1); }, 700); } M.gesehen = {}; if (s) PF.IDS.forEach(function (k) { if (N.spiel.offen(k)) M.gesehen[k] = 1; });
    };
    function zeigeDom() { el.hidden = false; el.className = "karte a-" + M.art; N.I.stelle("menue"); if (M.art === "karte") M.fokus(); }
    /* Ansicht wechseln, ohne neu zu bauen: karte, titel, wahl, schrank */
    M.ansicht = function (art, o) { o = o || {}; M.art = art; M.drehung = 0.35; M.probe = 0; if (o.wer !== undefined) M.wer = o.wer; if (gang) stelleHin(gang.ziel); if (o.neu) { lade(M.welt, o.neu); stelleHin(ortNr(M.ort)); helden.forEach(function (h, k) { h.x = orte[ortNr(M.ort)].x + (k - 1.5) * 1.75; h.dir = 1; }); kam.schnitt = !!o.schnitt; } else if (o.zurueck) { aufbauen(M.welt); kam.schnitt = 0; } if (el.hidden) zeigeDom(); el.className = "karte a-" + art; if (art === "karte") { maleDom(); M.fokus(); } };
    M.wahlFigur = function (i) { M.gewaehlt = i; var h = helden[i]; if (h) { h.wahlT = 0.7; B.akt[i].stoss(-2); S.ruf(wahl(["juhu", "hallo", "ja"]), i, 0, 0.8); } }; M.held = function (i) { return helden[i || 0]; }; M.freude = function (i) { if (helden[i]) { helden[i].wahlT = 0.9; B.akt[i].stoss(-2); } };
    /* wie lange noch gefahren wird, dann erst spielen */
    M.spiele = function (h) { var o = orte[ortNr(M.ort)]; if (!o.offen || N.spiel.lage === "laden" || N.netz && N.netz.gast()) return; S.spiel("los", { laut: 0.6 }); S.spiel("startruf", { laut: 0.5 }); N.spiel.starte({ id: M.ort, halt: h || null }); };
    M.weg = function () { if (!M.an) return; M.an = false; el.hidden = true; dinge.forEach(function (q) { if (q.weg) q.weg(); }); dinge = []; marken = []; gang = null; neuWeg = null; B.film = null; B.regie = null; B.kamera(null); S.schleife("schleif", 0); S.stillSchleifen(); };
    M.nav = function (r) { var a = d.activeElement, oben = a && dom.kopf.contains(a); if (M.art !== "karte" || M.wechsel) return false; if (oben) { if (r === "ab") { M.fokus(); return true; } var l = [dom.profil].concat([].slice.call(dom.leiste.children)), i = l.indexOf(a) + (r === "links" ? -1 : r === "rechts" ? 1 : 0); if (l[i]) l[i].focus(); return true; } if (r === "links" || r === "rechts") { var t = dom.tafel.contains(a) ? [].slice.call(dom.tafel.querySelectorAll("button")) : []; if (t.length > 1 && M.tafelfokus) return true; return M.schritt(r === "links" ? -1 : 1) || true; } if (r === "auf") { t = [].slice.call(dom.tafel.querySelectorAll("button")); i = t.indexOf(a); if (i > 0) t[i - 1].focus(); else dom.profil.focus(); return true; } t = [].slice.call(dom.tafel.querySelectorAll("button")); i = t.indexOf(a); if (t[i + 1]) t[i + 1].focus(); else M.fokus(); return true; };
    M.neu = function () { if (M.an) { aufbauen(M.welt); } }; M.maleDom = function () { if (M.an) maleDom(); }; M.fahrt = function () { return !!gang; }; M.orte = function () { return orte; };
    baueDom(); return M;
  };
})(window);
