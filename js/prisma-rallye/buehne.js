/* Prisma Rallye · Kampagne: Bühne. Zeigt einen Rennzustand: Welt, Karts, Kamera, und macht aus Ereignissen der Regeln Bewegung und Effekte. */
(function (root) {
  "use strict";
  var PI = Math.PI, S = Math.sin, C = Math.cos, M = Math, STUFE = ["#8fd8ff", "#4fb8ff", "#ff9a2a", "#ff5fd8"];
  function klemm(x, a, b) { return x < a ? a : x > b ? b : x; }
  function winkel(a) { while (a > PI) a -= 2 * PI; while (a < -PI) a += 2 * PI; return a; }
  root.RallyeBuehne = function (T, canvas, opt) {
    opt = opt || {}; var B = { zeit: 0, wackel: 0, wechsel: 0 }, handy = !!opt.handy, soft = false;
    var ren = new T.WebGLRenderer({ canvas: canvas, antialias: !handy, powerPreference: "high-performance", alpha: false, stencil: false }); ren.setClearColor("#120a24", 1);
    try { var gl = ren.getContext(), inf = gl.getExtension("WEBGL_debug_renderer_info"); soft = !!(inf && /swiftshader|llvmpipe|software/i.test(gl.getParameter(inf.UNMASKED_RENDERER_WEBGL))); } catch (e) {}
    var W = root.RallyeWerk(T), U = W.U, D = root.JumpDinge(T, W), G = root.JumpGlanz(T, ren), kam = new T.PerspectiveCamera(66, 1.78, 0.35, 1400), scene, A, E, St, karts = [], BW = 1280, BH = 720, o = [], o2 = [], ziel = new T.Vector3(), ort = new T.Vector3(), v3 = new T.Vector3();
    var stufe = opt.stufe !== undefined ? opt.stufe : soft ? 0 : handy ? 1 : 2, PR = M.min(root.devicePixelRatio || 1, handy ? 1.6 : 2), klein = handy || soft || stufe < 1; if (soft) PR = M.min(PR, 1);
    B.ren = ren; B.W = W; B.D = D; B.G = G; B.kam = kam; B.T = T; B.soft = soft; B.karts = karts; B.klein = klein;
    B.groesse = function (w, h) { BW = w || BW; BH = h || BH; ren.setPixelRatio(PR); ren.setSize(BW, BH, false); kam.aspect = BW / BH; if (B.vx || B.vy) kam.setViewOffset(BW, BH, B.vx * BW, B.vy * BH, BW, BH); kam.updateProjectionMatrix(); G.groesse(M.round(BW * PR), M.round(BH * PR), stufe); if (E) { E.px.value = BH * PR * 0.9; E.linien.material.uniforms.asp.value = BW / BH; } if (A) A.luft.material.uniforms.px.value = BH * PR; };
    B.setzeStufe = function (n) { stufe = n; PR = M.min(root.devicePixelRatio || 1, n < 1 ? 1 : n < 2 ? 1.5 : 2); G.stufe = -1; B.groesse(); };
    /* läuft es zu langsam, wird das Bild gröber */
    var lang = 0, gut = 0; B.guete = function (ms) { if (soft || opt.fest) return; lang = lang * 0.95 + (ms > 24 && ms < 200 ? 1 : 0) * 0.05; if (lang > 0.6 && gut-- < 0) { lang = 0; gut = 240; if (PR > 1) { PR = M.max(1, PR - 0.35); B.groesse(); } else if (stufe > 0) B.setzeStufe(stufe - 1); } };

    B.weg = function () { karts.forEach(function (k) { k.K.weg(); k.spur.weg(); k.licht.weg(); }); karts.length = 0; if (marke) { marke.geometry.dispose(); marke.material.dispose(); marke = null; } if (B.geist) { B.geist.K.weg(); B.geist = null; } if (A) A.weg(); if (E) E.weg(); A = E = scene = null; };
    /* def: Strecke, liste: [{kart, lack, fahrer, anzug}], ich: eigener Platz oder -1 */
    B.lade = function (strecke, liste, ich, gd) {
      B.weg(); scene = B.scene = new T.Scene();
      if (!opt.ruhig) root.AbanLicht?.(T, scene, "prisma-rallye");
      St = B.St = strecke; A = B.A = root.RallyeWelt(T, W, D, scene, strecke, { klein: klein }); E = B.E = root.RallyeEffekte(T, W, scene, { klein: klein }); G.u.kraft.value = A.F.kraft; G.u.ecke.value = 0.6; B.ich = ich === undefined ? 0 : ich;
      liste.forEach(function (l, i) { var K = root.RallyeKart(T, W, scene, { kart: l.kart, lack: l.lack, fahrer: l.fahrer, anzug: l.anzug, nr: i, fern: i !== B.ich && klein }); if (l.chef) chefschmuck(K, l.chef); karts.push({ gr: l.chef ? 1.34 : 1, chef: l.chef, K: K, spur: E.spur(46, 0.92, false), licht: E.spur(20, 0.75, true), s: 0, q: 0, h: 0, y: 0, hebe: 0, roll: 0, x: 0, z: 0, an: 0 }); });
      marke = null; if (karts[B.ich]) { marke = new T.Mesh(new T.OctahedronGeometry(0.34, 0), W.licht("#ffd84a", "float f=pow(1.-abs(dot(normalize(vN),normalize(cameraPosition-vP))),1.2);c.a=.55+f*.45;", {})); marke.material.depthTest = false; marke.renderOrder = 95; marke.frustumCulled = false; marke.scale.set(1, 1.7, 1); scene.add(marke); }
      B.geist = gd ? geist(gd) : null; kopf = null; geschosse.forEach(function (m) { m.visible = false; }); geschosse = []; fallen = {}; B.groesse(); return A;
    };

    /* Geist der Bestzeit: dasselbe Kart, nur aus Licht */
    function geist(gd) {
      var K = root.RallyeKart(T, W, scene, { kart: gd.kart, lack: gd.lack, fahrer: gd.fahrer, anzug: gd.anzug, nr: 0, fern: klein }), m = W.licht("#9fe8ff", "float f=pow(1.-abs(dot(normalize(vN),normalize(cameraPosition-vP))),1.5);c.a=.10+f*.55;", {}), p = [], v = 0, vs = 0; K.g.traverse(function (x) { if (x.isMesh) { if (x.material && x.material.uniforms && x.material.uniforms.a) { x.visible = false; x.userData.nie = 1; } else x.material = m; } });
      return { K: K, sicht: function (x) { K.sicht(x); }, setze: function (s, q, h, psi) { St.ort(s, q, p); K.g.position.set(p[0], p[1] + h, p[2]); K.g.rotation.set(-M.atan(St.bei(St.g, s)), PI - p[3] - psi, 0, "YXZ"); if (B.dt) { v = klemm((s - vs) / B.dt, 0, 60); K.tick(B.dt, { l: 0, v: v, pol: 0, luft: h > 0.3 }, B.zeit); K.g.traverse(function (x) { if (x.userData.nie) x.visible = false; }); } vs = s; } };
    }
    /* Endgegner: grösser, mit eigenem Kopfschmuck und drei kreisenden Panzerplatten */
    function chefschmuck(K, nr) {
      var b = W.bau(), KU = new T.SphereGeometry(1, 16, 12), KE = new T.ConeGeometry(1, 1, 14), ZY = new T.CylinderGeometry(1, 1, 1, 20), i, w, st = W.stoff({ rand: 0.7 }), g = new T.Group();
      if (nr === 1) { b.rein(ZY, "#1f3a6a", [0, 0.1, 0], 0, [0.52, 0.14, 0.52]); b.rein(KU, "#f4f8ff", [0, 0.24, 0], 0, [0.56, 0.24, 0.56]); b.rein(W.kiste(0.6, 0.05, 0.34, 0.02, true), "#1a1030", [0, 0.04, 0.46], [0.2, 0, 0]); b.rein(KU, "#ffd24a", [0, 0.17, 0.52], 0, [0.12, 0.12, 0.05], 0.4); }
      if (nr === 2) { b.rein(new T.TorusGeometry(0.56, 0.06, 8, 26, PI), "#2a2148", [0, 0, 0]); [-1, 1].forEach(function (s) { b.rein(ZY, "#ff4fa8", [s * 0.58, 0, 0], [0, 0, PI / 2], [0.2, 0.16, 0.2], 0.5); }); for (i = 0; i < 5; i++) b.rein(KE, i % 2 ? "#5ff0ff" : "#ff4fa8", [0, 0.5 - M.abs(i - 1.5) * 0.08, 0.34 - i * 0.18], [-0.5 + i * 0.25, 0, 0], [0.1, 0.42, 0.1], 0.6); }
      if (nr === 3 || nr === 6) { var fa = nr === 3 ? ["#8affea", "#ff8af0"] : ["#c8d0e8", "#6a3fff"]; b.rein(ZY, nr === 3 ? "#ffd24a" : "#4a4468", [0, 0.08, 0], 0, [0.46, 0.16, 0.46], 0.15); for (i = 0; i < 7; i++) { w = i / 7 * 2 * PI; b.rein(new T.OctahedronGeometry(1, 0), fa[i % 2], [S(w) * 0.42, 0.34, C(w) * 0.42], [C(w) * 0.25, 0, -S(w) * 0.25], [0.1, i % 2 ? 0.24 : 0.34, 0.1], 0.7); } }
      if (nr === 4) { b.rein(ZY, "#6a3416", [0, 0.06, 0], 0, [0.74, 0.07, 0.74]); b.rein(ZY, "#8a4a20", [0, 0.4, 0], 0, [0.42, 0.62, 0.42]); b.rein(ZY, "#ff8fc0", [0, 0.2, 0], 0, [0.44, 0.13, 0.44], 0.2); b.rein(KU, "#fff4e4", [0, 0.72, 0], 0, [0.44, 0.13, 0.44]); b.rein(KU, "#ff3f5c", [0, 0.92, 0], 0, 0.14, 0.3); }
      if (nr === 5) { [-1, 1].forEach(function (s) { b.rein(W.schlauch([[s * 0.3, 0, 0], [s * 0.66, 0.16, 0], [s * 0.78, 0.56, 0.08]], [0.15, 0.12, 0.03], 12, 9), "#f4f9ff"); }); b.rein(KU, "#5a7fd8", [0, 0.06, 0], 0, [0.52, 0.26, 0.52]); b.rein(new T.TorusGeometry(0.5, 0.09, 8, 24), "#ffffff", [0, -0.02, 0], [PI / 2, 0, 0]); }
      var geo = b.fertig(), m = new T.Mesh(geo, st); m.add(new T.Mesh(geo, W.kontur(0.03, "#1a0d2e"))); g.add(m); (K.F.kopf || K.F.g).add(g); g.position.y = K.F.kopf ? 0.56 : 1.6; g.scale.setScalar(0.62); K.hut = g;
      b = W.bau(); b.rein(new T.CylinderGeometry(0.5, 0.32, 0.12, 6), "#ffd24a", [0, 0, 0], [PI / 2, 0, 0], [1, 1, 1.2], 0.35); b.rein(new T.CylinderGeometry(0.34, 0.2, 0.18, 6), L_[nr], [0, 0, 0.02], [PI / 2, 0, 0], [1, 1, 1.2], 0.7); geo = b.fertig(); K.panzer = [0, 1, 2].map(function () { var p = new T.Mesh(geo, st); p.add(new T.Mesh(geo, W.kontur(0.035, "#1a0d2e"))); K.g.add(p); return p; });
    }
    var L_ = { 1: "#ff7a3a", 2: "#ff4fa8", 3: "#2fe0d0", 4: "#ff7ab8", 5: "#5ab4ff", 6: "#8a5fff" };

    /* ---------- Karts setzen ---------- */
    var kopf = null, marke = null, geschosse = [], fallen = {}, gkugel = new T.SphereGeometry(0.75, 16, 12), gstoff = null;
    function rampe(k) { var f = St.fach[M.floor(St.mod(k.s) / 24)] || [], i; for (i = 0; i < f.length; i++) if (f[i].a === "rampe") { var d = St.mod(k.s - f[i].s); if (d <= f[i].l && k.q > f[i].q0 - 1 && k.q < f[i].q1 + 1) return d / f[i].l * 1.7; } return 0; }
    function setze(dt, k, a, alpha, z) {
      if(a===karts[B.ich]){
        if(!a.pfeile){
          a.pfeile=(function(){
    var tex=document.createElement("canvas");tex.width=128;tex.height=256;
    var c=tex.getContext("2d");
    c.strokeStyle="white";c.lineWidth=11;
    for(var i=0;i<4;i++){
      c.globalAlpha=(i+1)*.25;c.beginPath();c.moveTo(12,60+i*60);
      c.lineTo(64,16+i*60);c.lineTo(116,60+i*60);c.stroke();
    }
    var mat=new T.MeshBasicMaterial({map:new T.CanvasTexture(tex),transparent:true,depthWrite:false,blending:T.AdditiveBlending});
    var band=new T.Mesh(new T.PlaneGeometry(2,3),mat);
    band.rotation.x=-Math.PI/2;
    return band;
  })();
          a.K.g.add(a.pfeile);
        }
        var spurP=a.pfeile;
        spurP.visible=!k.luft&&!k.fall&&(k.turbo>0||!!k.drift||k.wind>.3);
        spurP.position.set(0,.055,-2.3);
        spurP.material.color.setHex(k.turbo>0?0xffbb47:k.drift?0x61edff:0xb790ff);
        spurP.material.opacity=opt.ruhig ? .7 : .72+.22*Math.sin(z.t*12);
      }
      var s = k.s, q = k.q, zh = k.z, psi = k.psi; if (a.vs !== undefined && M.abs(s - a.vs) < 5) { s = a.vs + (s - a.vs) * alpha; q = a.vq + (q - a.vq) * alpha; zh = a.vz + (zh - a.vz) * alpha; psi = a.vp + (psi - a.vp) * alpha; }
      St.ort(s, q, o); var re = k.luft && !k.hopp ? 0 : rampe(k); if (re > 0 || !k.luft) a.hebe = re > a.hebe || re === 0 && a.hebe < 0.05 ? re : M.max(re, a.hebe - dt * 9); else a.hebe = M.max(0, a.hebe - dt * (k.vz < 0 ? 2.4 : 0.4));
      var g = St.bei(St.g, s), h = o[3] + psi; a.x = o[0]; a.y = o[1] + zh + a.hebe; a.z = o[2]; a.h = h; a.o = o[1]; a.sicht = !(k.fall > 0 && k.fall < 0.35);
      var r = a.K.g.rotation, st = M.atan(g) * C(psi) + (re > 0 ? 0.18 : 0); a.st = (a.st || 0) + (st - (a.st || 0)) * M.min(1, dt * 12); a.K.g.position.set(a.x, a.y, a.z); r.set(-a.st, PI - h, 0, "YXZ"); a.K.g.scale.setScalar(a.gr);
      if (a.platzAlt === undefined) a.platzAlt = k.platz; else if (k.platz !== a.platzAlt && z.t > 1 && !k.fertig) { a.pose = k.platz < a.platzAlt ? "kart_lachen" : "kart_schreck"; a.poseT = 0.7; a.platzAlt = k.platz; } if (a.poseT > 0) { a.poseT -= dt; if (a.poseT <= 0) a.pose = undefined; }
      a.K.tick(dt, { l: k.lenk, v: k.v, drift: k.drift, turbo: k.turbo, plus: k.plus, luft: k.luft, pol: k.pol, schild: k.schild, dreh: k.dreh, trick: k.trick, wiese: k.wiese, unver: k.unver, z: zh + a.hebe, jubel: k.fertig || a.jubel > 0, pose: a.pose, blick: a.blick, kd: a.kd || 0 }, B.zeit); if (a.jubel > 0) a.jubel -= dt;
      /* Funken beim Driften, Staub, Turbolicht, Spuren */
      var fx = S(h), fz = -C(h), rx = C(h), rz = S(h), hx = a.x - fx * 0.95, hz = a.z - fz * 0.95, da = v3.set(a.x, a.y, a.z).distanceTo(kam.position) < 90, R = M.random;
      if (da) {
        if (k.drift && !k.luft) { a.fk = (a.fk || 0) + dt * (klein ? 34 : 80); while (a.fk > 1) { a.fk--; var se = R() < 0.72 ? -k.drift : k.drift, f = STUFE[k.stufe]; E.hell.rein(hx + rx * se * 0.95, a.y + 0.12, hz + rz * se * 0.95, -fx * k.v * 0.22 + rx * se * (2 + R() * 5), 1.5 + R() * 5.5, -fz * k.v * 0.22 + rz * se * (2 + R() * 5), f, 0.28 + R() * 0.3, k.stufe ? 0.3 + 0.1 * k.stufe : 0.18, 17, k.stufe > 2 ? 1 : 0, 1); if (R() < 0.12) E.dunst.rein(hx + rx * se * 0.9, a.y + 0.25, hz + rz * se * 0.9, -fx * 3, 0.8, -fz * 3, "#d8d0f0", 0.55, 1.1, -1, 0, 1.4); } }
        if (k.wiese && !k.luft && k.v > 8) { a.fw = (a.fw || 0) + dt * 26; while (a.fw > 1) { a.fw--; E.dunst.rein(hx + rx * (R() - 0.5) * 1.8, a.y + 0.2, hz + rz * (R() - 0.5) * 1.8, -fx * 4 + R() * 2 - 1, 2 + R() * 2, -fz * 4 + R() * 2 - 1, A.F.schulter[1], 0.6, 1.2, 2, 0, 1); } }
        if (k.turbo > 0) { a.ft = (a.ft || 0) + dt * (klein ? 20 : 46); while (a.ft > 1) { a.ft--; E.hell.rein(hx - fx * 1 + rx * (R() - 0.5), a.y + 0.6 + R() * 0.3, hz - fz + rz * (R() - 0.5), fx * k.v * 0.35, R(), fz * k.v * 0.35, R() < 0.5 ? "#ffb03a" : a.K.farbe[4], 0.35, 0.5, 0, 0, 0.6); } }
        if (k.eis > 0 && R() < dt * 30) E.hell.rein(hx, a.y + 0.2, hz, R() * 4 - 2, 3, R() * 4 - 2, "#dff8ff", 0.5, 0.3, 9, 2, 1);
      }
      a.spur.tick(dt, hx, a.o + 0.05, hz, h, k.drift && !k.luft && da ? 0.42 : 0, "#140a24"); a.licht.tick(dt, hx - fx * 0.7, a.y + 0.55, hz - fz * 0.7, h, k.turbo > 0 && da ? 0.55 : k.wind > 0.3 ? 0.18 : 0, k.turbo > 0 ? (k.plus > 1.4 ? "#ff5fd8" : "#ffa83a") : "#bfefff");
      if (a.K.panzer) { var le = k.chef ? k.chef.leben : 0; a.K.panzer.forEach(function (p, i) { p.visible = i < le; var w = B.zeit * 2.1 + i * 2 * PI / 3, l = k.chef && k.chef.lade > 0 ? 1 + 0.35 * S(B.zeit * 30) : 1; p.position.set(S(w) * 1.75, 1.05 + 0.12 * S(B.zeit * 3 + i), C(w) * 1.75); p.rotation.y = w; p.scale.setScalar(l); }); }
      a.vs = k.s; a.vq = k.q; a.vz = k.z; a.vp = k.psi; a.K.sicht(a.sicht);
    }
    B.merke = function (z) { z.karts.forEach(function (k, i) { var a = karts[i]; if (a) { a.vs = k.s; a.vq = k.q; a.vz = k.z; a.vp = k.psi; } }); };

    /* ---------- Kamera ---------- */
    B.kamera = { art: "fahrt" }; var fov = 66, kh = 0, ky = 0, kq = 0, seit = 0, erste = true, blick = new T.Vector3(), letzteArt = null, wechsel = 0, altPos = new T.Vector3(), tmpPos = new T.Vector3();
    B.schnitt = function () { erste = true; };
    /* schiebt das Bild zur Seite, damit neben einem Menü Platz bleibt (Anteil der Breite und Höhe) */
    B.versatz = function (x, y) { if (B.vx === x && B.vy === y) return; B.vx = x; B.vy = y; if (x || y) kam.setViewOffset(BW, BH, x * BW, y * BH, BW, BH); else kam.clearViewOffset(); };
    function kamera(dt, z) {
      var K = B.kamera, k, a, f = function (r) { return erste ? 1 : 1 - M.exp(-dt * r); };
      var modus = K.f ? "film" : K.art || "fahrt"; if (modus !== letzteArt) { if (letzteArt !== null && (kam.position.x || kam.position.y || kam.position.z)) { altPos.copy(kam.position); wechsel = 0.55; } letzteArt = modus; }
      if (K.f) { K.t = (K.t || 0) + dt; K.f(kam, K.t, blick, B); kam.up.set(S(K.roll || 0), 1, 0); kam.lookAt(blick); if (K.fov && kam.fov !== K.fov) { kam.fov = K.fov; kam.updateProjectionMatrix(); } erste = true; B.E.linien.material.uniforms.k.value = K.linien || 0; }
      else if (K.art === "kreis") { K.t = (K.t || 0) + dt; a = karts[K.i === undefined ? B.ich : K.i]; var w = K.t * (K.tempo || 0.45) + (K.w || 0), ab = K.ab || 5.4; kam.position.set(a.x + C(w) * ab, a.y + (K.h || 1.9), a.z + S(w) * ab); blick.set(a.x, a.y + 1, a.z); kam.up.set(0, 1, 0); kam.lookAt(blick); if (kam.fov !== 50) { kam.fov = 50; kam.updateProjectionMatrix(); } fov = 50; B.E.linien.material.uniforms.k.value = 0; erste = true; }
      else {
        a = karts[K.i === undefined ? B.ich : K.i]; k = z.karts[K.i === undefined ? B.ich : K.i]; var s = a.vs, tr = St.ort(s, 0, o2)[3], hz = tr + winkel(a.h - tr) * 0.62 + (k.drift || 0) * 0.05, hoch = handy && BH > BW;
        kh = erste ? hz : kh + winkel(hz - kh) * f(k.drift ? 5.2 : 7.5); var di = (hoch ? 7.2 : 5.9) + (k.turbo > 0 ? 1.0 : 0) + k.v * 0.018, ho = hoch ? 3.6 : 2.75; seit = erste ? di : seit + (di - seit) * f(4); if (K.zurueck) { kam.position.set(a.x + S(a.h) * 6, a.y + 2.4, a.z - C(a.h) * 6); blick.set(a.x - S(a.h) * 6, a.y + 1, a.z + C(a.h) * 6); }
        else { ky = erste ? a.y : ky + (a.y - ky) * f(k.luft ? 5 : 11); ort.set(a.x - S(kh) * seit, ky + ho - (k.luft ? 0.25 : 0), a.z + C(kh) * seit); kam.position.copy(ort); blick.set(a.x + S(kh) * 7, ky + 1.15 + (a.y - ky) * 0.5, a.z - C(kh) * 7); }
        if (B.wackel > 0) { var q = B.wackel * (opt.ruhig ? 0 : 1); kam.position.x += (M.random() - 0.5) * q; kam.position.y += (M.random() - 0.5) * q * 0.7; B.wackel = M.max(0, B.wackel - dt * 1.6); }
        kam.up.set(S(-(k.drift || 0) * 0.035 - a.K.steuer * 0.02) * C(kh), 1, S(-(k.drift || 0) * 0.035 - a.K.steuer * 0.02) * S(kh)); kam.lookAt(blick); var zf = (hoch ? 78 : 64) + klemm(k.v - 30, 0, 14) * 0.4 + (k.turbo > 0 ? 14 : 0); if (opt.ruhig) zf = 68; fov = erste ? zf : fov + (zf - fov) * f(k.turbo > 0 ? 7 : 3); kam.fov = fov; kam.updateProjectionMatrix(); var lk = E.linien.material.uniforms.k; lk.value += ((opt.ruhig ? 0 : k.turbo > 0 ? 1 : k.wind > 0.5 ? 0.35 : k.v > 35 ? 0.3 : 0) - lk.value) * f(6); erste = false;
      }
      if (wechsel > 0) { wechsel -= dt; var wq = klemm(wechsel / 0.55, 0, 1); wq = wq * wq * (3 - 2 * wq); tmpPos.copy(kam.position); kam.position.lerpVectors(tmpPos, altPos, wq); }
      kam.updateMatrixWorld(true); G.u.riss.value = M.max(0, G.u.riss.value - dt * 2.4);
    }

    /* ---------- Ereignisse der Regeln ---------- */
    B.ereignis = function (e, z) {
      var a = karts[e.i], k = z.karts[e.i], ich = e.i === B.ich, F = a && a.K.farbe, x = a && a.x, y = a && a.y, zz = a && a.z; if (!a || v3.set(x, y, zz).distanceTo(kam.position) > 110) return; var fx = S(a.h) * k.v * 0.6, fz = -C(a.h) * k.v * 0.6;
      switch (e.a) {
        case "hopp": a.K.stoss(2.4); break; case "land": case "trickland": a.K.stoss(-4.2); E.burst(x, y + 0.2, zz, 12, ["#ffffff", A.F.schulter[0]], { dunst: 1, flach: 1, v: 5, gross: 1.1, fall: 0, vx: fx, vz: fz }); if (ich) B.wackel = 0.16; if (e.a === "trickland") { E.burst(x, y + 0.7, zz, 26, ["#ffe14d", "#ff6fc8", "#6fe8ff", "#ffffff"], { v: 10, art: 1, gross: 0.75, vx: fx, vz: fz }); E.ring(x, y + 0.2, zz, "#ffe14d", 6, 0.45); } break;
        case "rampe": a.K.stoss(3); E.burst(x, y, zz, 14, ["#ffb03a", "#fff0a0"], { v: 6, vx: fx, vz: fz }); break; case "trick": a.K.art2 = M.random() < 0.5 ? 1 : 0; a.jubel = 0.8; E.ring(x, y + 1, zz, F[4], 4, 0.4, 1); E.burst(x, y + 1, zz, 18, [F[4], "#ffffff", F[2]], { v: 8, art: 1, gross: 0.6, vx: fx, vz: fz }); break;
        case "stufe": E.burst(x - S(a.h), y + 0.3, zz + C(a.h), 8 + e.x * 5, [STUFE[e.x], "#ffffff"], { v: 7 + e.x, vx: fx, vz: fz, gross: 0.45 }); break;
        case "turbo": case "pad": case "wind": case "blitzstart": a.K.stoss(-2); E.ring(x - S(a.h) * 1.4, y + 0.8, zz + C(a.h) * 1.4, e.a === "turbo" ? STUFE[e.x] : "#ffd24a", 3.4, 0.35, 1); E.burst(x - S(a.h), y + 0.5, zz + C(a.h), 16, ["#ffb03a", "#ffffff", e.a === "turbo" ? STUFE[e.x] : "#ffe14d"], { v: 8, vx: fx, vz: fz }); if (ich) { B.wackel = 0.12; if (!opt.ruhig) G.u.riss.value = M.max(G.u.riss.value, 0.35); } break;
        case "richtig": var pf = root.RallyePol[k.pol]; E.ring(x, y + 0.15, zz, pf, 7, 0.5); E.burst(x, y + 0.6, zz, 24, [pf, "#ffffff"], { v: 10, vx: fx, vz: fz, gross: 0.5 }); break; case "falsch": E.burst(x, y + 0.6, zz, 16, ["#8a80a8", "#5a5080"], { v: 6, dunst: 1, gross: 1.2, fall: 0, vx: fx * 0.6, vz: fz * 0.6 }); if (ich) B.wackel = 0.22; break;
        case "pol": E.burst(x, y + 1.6, zz, 9, [root.RallyePol[e.x], "#ffffff"], { v: 4, vx: fx * 1.5, vz: fz * 1.5, gross: 0.35, dauer: 0.4 }); break;
        case "kristall": E.burst(x, y + 1.1, zz, 9, ["#ffe14d", "#fff6c0"], { v: 5, art: 1, gross: 0.5, vx: fx * 1.4, vz: fz * 1.4, dauer: 0.45 }); break; case "kiste": E.burst(x, y + 1.4, zz, 26, ["#ff6f8f", "#6fd8ff", "#ffe14d", "#9aff8a"], { v: 9, art: 2, gross: 0.55, vx: fx, vz: fz }); break;
        case "dreher": case "schildweg": E.burst(x, y + 0.8, zz, 26, e.a === "dreher" ? ["#ffd24a", "#ffffff", "#ff7a4a"] : ["#8fe9ff", "#ffffff"], { v: 9, art: 1, gross: 0.7, vx: fx * 0.5, vz: fz * 0.5 }); E.ring(x, y + 0.9, zz, e.a === "dreher" ? "#ff7a4a" : "#8fe9ff", 5, 0.4, 1); if (ich) { B.wackel = 0.45; if (!opt.ruhig) G.u.riss.value = 1; } break;
        case "ring": E.ring(x, y + 1, zz, "#ffd84a", 7, 0.5, 1); E.burst(x, y + 1, zz, 30, ["#ffd84a", "#fff6c0", "#ff8ff0"], { v: 11, art: 1, gross: 0.7, vx: fx, vz: fz }); a.jubel = 0.7; if (ich && !opt.ruhig) G.u.riss.value = M.max(G.u.riss.value, 0.4); break;
        case "wappen": E.ring(x, y + 1, zz, "#8fe9ff", 6, 0.5, 1); E.burst(x, y + 1, zz, 24, ["#8fe9ff", "#9dffc0", "#ffffff"], { v: 8, gross: 0.5, vx: fx, vz: fz }); break;
        case "kombo": ["#ff5b6e", "#ffe14d", "#2fd8ff"].forEach(function (c, i) { E.ring(x, y + 0.3 + i * 0.7, zz, c, 9 - i * 2, 0.55 + i * 0.12, i ? 1 : 0); }); E.burst(x, y + 1, zz, 60, ["#ff5b6e", "#ffb03a", "#ffe14d", "#a2ee4a", "#2fd8ff", "#c77dff"], { v: 14, art: 1, gross: 0.85, dauer: 1, vx: fx, vz: fz }); a.jubel = 1.2; if (ich) { B.wackel = 0.2; if (!opt.ruhig) G.u.riss.value = 0.7; } break;
        case "wand": E.burst(x + C(a.h) * e.x, y + 0.5, zz + S(a.h) * e.x, 14, ["#ffd24a", "#ffffff"], { v: 7, vx: fx * 0.7, vz: fz * 0.7, gross: 0.35 }); a.K.stoss(1.6); if (ich) B.wackel = 0.2; break; case "rempler": E.burst(x, y + 0.6, zz, 6, ["#ffffff", "#ffe14d"], { v: 5, vx: fx, vz: fz, gross: 0.35 }); break;
        case "welle": E.ring(x, y + 0.4, zz, "#ff6fe0", 24, 0.7); E.ring(x, y + 0.9, zz, "#ffffff", 18, 0.6); E.burst(x, y + 0.8, zz, 34, ["#ff6fe0", "#a98bff", "#ffffff"], { v: 18, flach: 1, gross: 0.7 }); if (ich) B.wackel = 0.3; break; case "zurueck": E.ring(x, y + 1, zz, "#8fe9ff", 4, 0.5, 1); E.burst(x, y + 1, zz, 18, ["#8fe9ff", "#ffffff"], { v: 5 }); break;
        case "kette": E.ring(x, y + 0.9, zz, "#5ff0ff", 12, 0.5, 1); E.burst(x, y + 1, zz, 30, ["#5ff0ff", "#ffe14d", "#ffffff"], { v: 13, art: 1, gross: 0.6, vx: fx, vz: fz }); if (ich) B.wackel = M.max(B.wackel, 0.18); break; case "hupe": E.ring(x, y + 1.9, zz, "#ffffff", 2.8, 0.35, 1); E.burst(x, y + 1.9, zz, 8, ["#ffffff", F[4]], { v: 4, gross: 0.35, dauer: 0.35 }); break;
        case "cheflade": E.ring(x, y + 0.3, zz, L_[e.x], 5, 0.9); E.burst(x, y + 2.4, zz, 16, [L_[e.x], "#ffffff"], { v: 4, gross: 0.5, vx: fx * 1.5, vz: fz * 1.5 }); a.K.stoss(3); break; case "chefschlag": E.ring(x, y + 0.8, zz, "#ffffff", 7, 0.4, 1); E.burst(x, y + 0.8, zz, 30, [L_[a.chef] || "#ff6fe0", "#ffffff"], { v: 11, gross: 0.7, vx: fx, vz: fz }); a.K.stoss(-3); B.wackel = M.max(B.wackel, 0.14); break;
        case "panzer": case "panzeraus": E.ring(x, y + 1, zz, "#ffd24a", e.a === "panzer" ? 9 : 18, 0.6, 1); E.ring(x, y + 0.3, zz, "#ffffff", 12, 0.5); E.burst(x, y + 1.2, zz, e.a === "panzer" ? 40 : 90, ["#ffd24a", "#ffffff", L_[a.chef] || "#ff6fe0"], { v: 16, art: 2, gross: 0.8, dauer: 1, fall: 9, vx: fx, vz: fz }); B.wackel = 0.35; if (!opt.ruhig) G.u.riss.value = 0.8; break;
        case "umpol": E.ring(x, y + 1, zz, root.RallyePol[k.pol], 6, 0.5, 1); E.burst(x, y + 1.2, zz, 26, [root.RallyePol[k.pol], "#6a3fff"], { v: 9, vx: fx, vz: fz, gross: 0.6 }); if (ich) B.wackel = 0.3; break;
        case "ziel": a.jubel = 9; E.burst(x, y + 2, zz, 60, ["#ff6f8f", "#6fd8ff", "#ffe14d", "#9aff8a", "#ffffff"], { v: 15, art: 2, gross: 0.7, dauer: 1.6, fall: 8, vx: fx, vz: fz, hoch: 5 }); break;
      }
    };
    /* fliegende Bälle und liegende Fallen */
    function flug(z) {
      gstoff = gstoff || W.stoff({ rand: 1, tusche: 0 }); var i = 0; z.geschosse.forEach(function (g) { var m = geschosse[i], ja = g.art ? 1 : 0; if (m && m.userData.art !== ja) { scene.remove(m); m.geometry.dispose(); m = null; } if (!m) { var b = W.bau(); if (ja) { b.rein(new T.OctahedronGeometry(1), "#5ff0ff", 0, 0, [0.5, 0.5, 1.5], 0.9); b.rein(new T.OctahedronGeometry(1), "#ffe14d", 0, 0, [1.5, 0.4, 0.4], 0.9); b.rein(new T.OctahedronGeometry(1), "#ffe14d", 0, 0, [0.4, 1.5, 0.4], 0.9); } else { b.rein(gkugel, "#ffe14d", 0, 0, 1, 0.9); b.rein(new T.TorusGeometry(1.05, 0.12, 8, 24), "#ff6fd8", 0, [1, 0, 0], 1, 0.9); } m = geschosse[i] = new T.Mesh(b.fertig(), gstoff); m.userData.art = ja; scene.add(m); } m.visible = true; St.ort(g.s, g.q, o); m.position.set(o[0], o[1] + (ja ? 2.3 : 0.95), o[2]); if (ja) m.rotation.set(0, -o[3], B.zeit * 11); else m.rotation.set(B.zeit * 9, B.zeit * 7, 0); if (ja) { if (M.random() < 0.6) E.hell.rein(o[0], o[1] + 2.3, o[2], M.random() * 2 - 1, M.random() - 0.5, M.random() * 2 - 1, M.random() < 0.6 ? "#2fb8ff" : "#ffb03a", 0.6, 0.55, 0, 0, 1); } else if (M.random() < 0.8) E.hell.rein(o[0], o[1] + 0.95, o[2], M.random() * 3 - 1.5, 1, M.random() * 3 - 1.5, M.random() < 0.5 ? "#ffe14d" : "#ff6fd8", 0.4, 0.8, 0, 0, 1); i++; }); for (; i < geschosse.length; i++) geschosse[i].visible = false;
      var da = {}; z.fallen.forEach(function (g) { da[g.id] = 1; var m = fallen[g.id]; if (!m) { var b = W.bau(), K = new T.SphereGeometry(1, 12, 8); for (var j = 0; j < 5; j++) { var w = j / 5 * 2 * PI; b.rein(K, "#ff6fb0", [C(w) * 0.5, 0.3, S(w) * 0.5], [0, -w, 0], [0.5, 0.26, 0.24], 0.35); } b.rein(K, "#ffd24a", [0, 0.42, 0], 0, [0.36, 0.3, 0.36], 0.5); m = fallen[g.id] = new T.Mesh(b.fertig(), gstoff); m.add(new T.Mesh(m.geometry, W.kontur(0.04, "#3a1030"))); scene.add(m); } St.ort(g.s, g.q, o); m.position.set(o[0], o[1], o[2]); m.rotation.y = B.zeit; m.scale.setScalar(1 + 0.08 * S(B.zeit * 6)); }); Object.keys(fallen).forEach(function (n) { if (!da[n]) { scene.remove(fallen[n]); fallen[n].geometry.dispose(); delete fallen[n]; } });
    }

    /* eine Bildzeit. z: Rennzustand, alpha: Anteil zum nächsten Rechenschritt */
    B.tick = function (dt, z, alpha) {
      B.zeit += dt; B.dt = dt; U.t.value = B.zeit; U.puls.value *= M.exp(-dt * 6); U.linie.value = BH * PR * 1.1; if (B.takt) { B.takt(dt); }
      z.karts.forEach(function (k, i) { if (karts[i]) setze(dt, k, karts[i], alpha === undefined ? 1 : alpha, z); }); if (marke) { var mk = karts[B.ich] || karts[0]; if (mk) { marke.visible = !!mk.sicht; marke.position.set(mk.x, mk.y + 3.15 + M.sin(B.zeit * 3.2) * 0.16, mk.z); marke.rotation.y = B.zeit * 2.4; } } var e = karts[B.ich] || karts[0]; if (e) U.held.value[0].set(e.x, e.y + 0.5, e.z);
      kamera(dt, z); A.tick(dt, B.zeit, z, kam.position, kam); flug(z); E.tick(dt);
    };
    B.male = function () { G.male(scene, kam); };
    B.punkt = function (i, hoch) { var a = karts[i]; v3.set(a.x, a.y + (hoch || 2.6), a.z).project(kam); return { x: (v3.x + 1) / 2 * BW, y: (1 - v3.y) / 2 * BH, da: v3.z < 1 && M.abs(v3.x) < 1.1 && M.abs(v3.y) < 1.1, fern: kam.position.distanceTo(karts[i].K.g.position) }; };
    return B;
  };
})(window);
