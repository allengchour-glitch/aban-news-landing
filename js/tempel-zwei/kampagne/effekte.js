/* Tempel der Zwei · Kampagne: Teilchen, Stosswellen, Lichtbänder, Wackeln. */
(function (root) {
  "use strict";
  root.TempelEffekte = function (T, scene, opt) {
    var N = opt.klein ? 520 : 1100, F = {}, list = [], rings = [], bands = [], flashes = [];
    F.shake = 0; F.ruhig = !!opt.ruhig;
    function pool(add) {
      var g = new T.BufferGeometry(), p = new Float32Array(N * 3), c = new Float32Array(N * 4), s = new Float32Array(N * 2);
      g.setAttribute("position", new T.BufferAttribute(p, 3)); g.setAttribute("farbe", new T.BufferAttribute(c, 4)); g.setAttribute("groesse", new T.BufferAttribute(s, 2));
      var m = new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: add ? T.AdditiveBlending : T.NormalBlending, uniforms: { h: { value: 700 } },
        vertexShader: "attribute vec4 farbe;attribute vec2 groesse;varying vec4 c;varying float f;uniform float h;void main(){c=farbe;f=groesse.y;vec4 v=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*v;gl_PointSize=min(180.,groesse.x*h/-v.z);}",
        /* f: 0 weich, 1 Tropfen, 2 Stern, 3 Rauch, 4 Schnipsel */
        fragmentShader: "varying vec4 c;varying float f;void main(){vec2 p=gl_PointCoord*2.-1.;float r=length(p),a;if(f<.5)a=pow(max(0.,1.-r),1.6);else if(f<1.5)a=smoothstep(1.,.72,r)*(.55+.45*smoothstep(.9,.0,length(p-vec2(-.3,-.35))));else if(f<2.5)a=max(0.,1.-r)*max(smoothstep(.16,.0,abs(p.x)),smoothstep(.16,.0,abs(p.y)))+.5*pow(max(0.,1.-r),4.);else if(f<3.5)a=smoothstep(1.,.1,r)*.5;else a=step(abs(p.x),.6)*step(abs(p.y),.38);a*=c.a;if(a<.01)discard;gl_FragColor=vec4(c.rgb,a);}" });
      var o = new T.Points(g, m); o.frustumCulled = false; o.renderOrder = add ? 6 : 5; scene.add(o);
      return { g: g, p: p, c: c, s: s, m: m, n: 0 };
    }
    var hell = pool(true), matt = pool(false), tmp = new T.Color();
    function r(a, b) { return a + Math.random() * (b - a); }
    F.r = r;
    /* ein Teilchen: Ort, Tempo, Leben, Grösse, Farbe, Form, Schwere, hell? */
    F.t = function (x, y, z, vx, vy, vz, l, s, col, f, g, add, s2, zug) {
      if (list.length >= N * 1.5) return;
      tmp.set(col); list.push({ x: x, y: y, z: z, vx: vx, vy: vy, vz: vz, l: l, d: l, s: s, s2: s2 === undefined ? s * 0.3 : s2, r: tmp.r, g: tmp.g, b: tmp.b, f: f || 0, w: g || 0, a: add !== false, zug: zug || 0 });
    };
    F.feuer = function (x, y, z, n, k) { k = k || 1; for (var i = 0; i < n; i++) F.t(x + r(-0.3, 0.3) * k, y + r(0, 0.3), z + r(-0.3, 0.3) * k, r(-0.5, 0.5) * k, r(1, 2.6) * k, r(-0.5, 0.5) * k, r(0.35, 0.85), r(0.35, 0.8) * k, ["#ffdf7a", "#ff9a3c", "#ff5a1f"][i % 3], 0, 1.2, true, 0.05); };
    F.wasser = function (x, y, z, n, k) { k = k || 1; for (var i = 0; i < n; i++) { var a = r(0, 6.28), v = r(0.6, 2.6) * k; F.t(x, y, z, Math.cos(a) * v, r(1.6, 4) * k, Math.sin(a) * v, r(0.45, 0.9), r(0.13, 0.3) * k, ["#8fe9ff", "#4cc4f5", "#d6fbff"][i % 3], 1, -9, false, 0.08); } };
    F.dampf = function (x, y, z, n, k) { k = k || 1; for (var i = 0; i < n; i++) F.t(x + r(-0.4, 0.4) * k, y + r(0, 0.4), z + r(-0.4, 0.4) * k, r(-0.5, 0.5) * k, r(0.9, 2.4) * k, r(-0.5, 0.5) * k, r(0.9, 1.9), r(0.5, 0.9) * k, i % 2 ? "#eaf6f5" : "#c8dcdf", 3, 0.4, false, r(1.4, 2.4) * k); };
    F.staub = function (x, y, z, n, k, col) { k = k || 1; for (var i = 0; i < n; i++) { var a = 6.283 * i / n + r(-0.2, 0.2), v = r(1, 2.4) * k; F.t(x + Math.cos(a) * 0.3, y + 0.12, z + Math.sin(a) * 0.3, Math.cos(a) * v, r(0.2, 1), Math.sin(a) * v, r(0.4, 0.9), r(0.3, 0.55) * k, col || "#c9bda2", 3, 0, false, 0.9 * k, 3); } };
    F.funken = function (x, y, z, n, col, k) { k = k || 1; for (var i = 0; i < n; i++) { var a = r(0, 6.28), b = r(-0.3, 1.4), v = r(1.5, 5) * k; F.t(x, y, z, Math.cos(a) * Math.cos(b) * v, Math.sin(b) * v, Math.sin(a) * Math.cos(b) * v, r(0.4, 1), r(0.2, 0.55) * k, Array.isArray(col) ? col[i % col.length] : col, i % 3 ? 0 : 2, -5, true, 0.03, 1.4); } };
    F.schnipsel = function (x, y, z, n, cols) { for (var i = 0; i < n; i++) { var a = r(0, 6.28), v = r(0.5, 3.4); F.t(x, y, z, Math.cos(a) * v, r(3, 7.5), Math.sin(a) * v, r(1.4, 2.8), r(0.16, 0.3), (cols || ["#ffd36b", "#ff8c5a", "#7fe3ff", "#b7f5c9", "#fff"])[i % 5], 4, -5, false, 0.14, 1.1); } };
    /* Spirale aus zwei Farben, die sich um eine Achse windet (Zusammenspiel) */
    F.spirale = function (x, y, z, n, hoch, rad, a, b) { for (var i = 0; i < n; i++) { var s = i % 2, w = i / n * 12 + s * Math.PI, h = i / n * hoch, q = rad * (1 - 0.6 * i / n); F.t(x + Math.cos(w) * q, y + h, z + Math.sin(w) * q, -Math.sin(w) * 2, r(0.7, 1.6), Math.cos(w) * 2, r(0.6, 1.3), r(0.35, 0.7), s ? a : b, 0, 0.5, true, 0.05); } };
    /* Geschoss: Teilchenstrom von A nach B */
    F.strom = function (a, b, n, art) { for (var i = 0; i < n; i++) { var l = r(0.22, 0.42), q = r(0, 0.12); F.t(a.x + r(-0.1, 0.1), a.y + r(-0.1, 0.1), a.z + r(-0.1, 0.1), (b.x - a.x) / l + r(-0.8, 0.8), (b.y - a.y) / l + r(0.2, 1.6), (b.z - a.z) / l + r(-0.8, 0.8), l + q, r(0.2, 0.55), art ? ["#8fe9ff", "#4cc4f5", "#e2fdff"][i % 3] : ["#ffe08a", "#ff9a3c", "#ff5a1f"][i % 3], art ? 1 : 0, -2, !art, 0.12); } };
    var ringGeo = new T.RingGeometry(0.86, 1, 48); ringGeo.rotateX(-Math.PI / 2);
    F.ring = function (x, y, z, col, max, d) { var o = rings.find(function (q) { return !q.on; }); if (!o) { if (rings.length > 14) return; o = { m: new T.Mesh(ringGeo, new T.MeshBasicMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide })) }; o.m.renderOrder = 4; scene.add(o.m); rings.push(o); } o.on = 1; o.t = 0; o.d = d || 0.6; o.max = max || 3; o.m.material.color.set(col); o.m.position.set(x, y, z); o.m.visible = true; };
    F.blitz = function (x, y, z, col, k) { var o = flashes[0]; if (!o) { o = { l: new T.PointLight(0xffffff, 0, 11) }; scene.add(o.l); flashes.push(o); } o.l.color.set(col); o.l.position.set(x, y, z); o.v = k || 2; };
    F.blitz(0, -50, 0, "#fff", 0); /* Licht einmal anlegen, sonst übersetzt WebGL mitten im Spiel neu */
    /* Leuchtendes Band zwischen zwei Punkten */
    F.band = function (a, b, ca, cb, d) {
      var o = bands.find(function (q) { return !q.on; });
      if (!o) { if (bands.length > 3) return; var g = new T.BufferGeometry(), M = 40; g.setAttribute("position", new T.BufferAttribute(new Float32Array(M * 6), 3)); g.setAttribute("color", new T.BufferAttribute(new Float32Array(M * 6), 3)); var ix = []; for (var i = 0; i < M - 1; i++) ix.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); g.setIndex(ix); o = { M: M, g: g, m: new T.Mesh(g, new T.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide })) }; o.m.frustumCulled = false; o.m.renderOrder = 7; scene.add(o.m); bands.push(o); }
      o.on = 1; o.t = 0; o.d = d || 1; o.a = a; o.b = b; o.ca = new T.Color(ca); o.cb = new T.Color(cb); o.m.visible = true;
    };
    F.wackeln = function (k) { if (!F.ruhig) F.shake = Math.max(F.shake, k); };
    F.hoehe = function (h) { hell.m.uniforms.h.value = matt.m.uniforms.h.value = h; };
    F.leer = function () { list.length = 0; rings.concat(bands).forEach(function (o) { o.on = 0; o.m.visible = false; }); F.shake = 0; };
    F.anzahl = function () { return list.length; };
    F.tick = function (dt) {
      hell.n = matt.n = 0;
      for (var i = list.length - 1; i >= 0; i--) {
        var q = list[i]; q.l -= dt; if (q.l <= 0) { list[i] = list[list.length - 1]; list.pop(); continue; }
        var z = q.zug ? Math.exp(-q.zug * dt) : 1; q.vx *= z; q.vz *= z; q.vy = q.vy * z + q.w * dt; q.x += q.vx * dt; q.y += q.vy * dt; q.z += q.vz * dt;
        if (q.w < -1 && q.y < 0.05 && q.vy < 0 && q.y > -0.6) { q.vy *= -0.3; q.vx *= 0.6; q.vz *= 0.6; q.y = 0.05; }
        var P = q.a ? hell : matt; if (P.n >= N) continue; var n = P.n++, k = q.l / q.d;
        P.p[n * 3] = q.x; P.p[n * 3 + 1] = q.y; P.p[n * 3 + 2] = q.z;
        P.c[n * 4] = q.r; P.c[n * 4 + 1] = q.g; P.c[n * 4 + 2] = q.b; P.c[n * 4 + 3] = Math.min(1, k * 2.2) * (q.f === 3 ? Math.min(1, (1 - k) * 6) * 0.8 : 1);
        P.s[n * 2] = q.s2 + (q.s - q.s2) * k; P.s[n * 2 + 1] = q.f;
      }
      [hell, matt].forEach(function (P) { P.g.setDrawRange(0, P.n); P.g.attributes.position.needsUpdate = P.g.attributes.farbe.needsUpdate = P.g.attributes.groesse.needsUpdate = true; });
      rings.forEach(function (o) { if (!o.on) return; o.t += dt / o.d; if (o.t >= 1) { o.on = 0; o.m.visible = false; return; } var e = 1 - Math.pow(1 - o.t, 3); o.m.scale.setScalar(0.2 + e * o.max); o.m.material.opacity = (1 - o.t) * 0.9; });
      bands.forEach(function (o) {
        if (!o.on) return; o.t += dt; if (o.t >= o.d) { o.on = 0; o.m.visible = false; return; }
        var a = o.a, b = o.b, P = o.g.attributes.position.array, C = o.g.attributes.color.array, f = Math.min(1, o.t * 5) * Math.min(1, (o.d - o.t) * 3), g = Math.min(1, o.t * 3.5);
        for (var i = 0; i < o.M; i++) {
          var u = i / (o.M - 1), v = u * 0.5 * g, s = u < 0.5 ? u * g : 1 - (1 - u) * g; v = s;
          var w = s * 14 - o.t * 11, am = 0.32 * Math.sin(Math.PI * u), x = a.x + (b.x - a.x) * s, y = a.y + (b.y - a.y) * s + Math.sin(Math.PI * s) * 0.9 + Math.sin(w) * am, zz = a.z + (b.z - a.z) * s + Math.cos(w) * am, br = 0.09 + 0.05 * Math.sin(w * 2);
          P[i * 6] = P[i * 6 + 3] = x; P[i * 6 + 1] = y - br; P[i * 6 + 4] = y + br; P[i * 6 + 2] = P[i * 6 + 5] = zz;
          tmp.copy(o.ca).lerp(o.cb, u).multiplyScalar(f * 1.6);
          for (var k = 0; k < 2; k++) { C[i * 6 + k * 3] = tmp.r; C[i * 6 + k * 3 + 1] = tmp.g; C[i * 6 + k * 3 + 2] = tmp.b; }
        }
        o.g.attributes.position.needsUpdate = o.g.attributes.color.needsUpdate = true;
      });
      flashes.forEach(function (o) { if (o.v > 0) { o.v = Math.max(0, o.v - dt * 4 * Math.max(0.6, o.v)); o.l.intensity = o.v; } });
      F.shake = Math.max(0, F.shake - dt * 1.6 * Math.max(0.3, F.shake * 2));
    };
    return F;
  };
})(typeof window === "undefined" ? this : window);
