/* Neon Jump · Kampagne: Filme. Sie laufen auf derselben Bühne wie das Spiel, mit denselben Figuren und derselben Kamera.
   Ein Drehbuch legt Schlüsselbilder auf eine Zeitachse: wer wann wo steht, was er tut, was er sagt, wohin die Kamera fährt. */
(function (root) {
  "use strict";
  var K = root.JumpKern, HH = K.HH, S = Math.sin, C = Math.cos, PI = Math.PI; function klemm(x, a, b) { return x < a ? a : x > b ? b : x; } function sanft(u) { u = klemm(u, 0, 1); return u * u * (3 - 2 * u); } function mix(a, b, u) { return a + (b - a) * u; }
  root.JumpFilm = function (B, o) {
    o = o || {}; var T = B.T, M = { an: false, name: "" }, d = document, el = o.el || d.body, dom = {}, r = null, zeit = 0;
    function neu(k, e) { var n = d.createElement("div"); n.className = k; (e || dom.g).appendChild(n); return n; }
    dom.g = neu("nj-film", el); dom.g.hidden = true; dom.ob = neu("f-balken f-ob"); dom.un = neu("f-balken f-un"); dom.bl = neu("f-blende"); dom.ruf = neu("f-ruf"); dom.kar = neu("f-karte"); dom.ti = neu("f-titel"); dom.wo = neu("f-wort"); dom.sp = neu("f-blase"); dom.wer = neu("f-wer", dom.sp); dom.tx = neu("f-text", dom.sp); dom.zi = neu("f-zipfel", dom.sp);
    dom.w = d.createElement("button"); dom.w.type = "button"; dom.w.className = "f-weiter"; dom.w.textContent = "Überspringen"; dom.g.appendChild(dom.w); dom.w.addEventListener("click", function (e) { e.stopPropagation(); M.ende(); }); dom.g.addEventListener("pointerdown", function (e) { if (e.target !== dom.w) M.weiter(); });
    function ton(n, v, a) { if (o.ton) o.ton(n, v, a); } function musik(n, s, v, ab) { if (o.musik) o.musik(n, s, v, ab); }
    /* P und L sind die Figuren auf Platz 1 und 2, M und Z die auf Platz 3 und 4; in den Texten stehen die Namen der wirklich gewählten Figuren */
    var PLATZ = { P: 0, L: 1, M: 2, Z: 3 }; function name(w) { var a = B.akt[PLATZ[w]]; return a ? a.name : ""; } function sag(x) { return x.replace(/Pico/g, "\u0001").replace(/Luma/g, "\u0002").replace(/PICOOO/g, name("P").toUpperCase() + "OO").replace(/\u0001/g, name("P")).replace(/\u0002/g, name("L")); }

    /* ---------- Regie: alles, was ein Drehbuch benutzen darf ---------- */
    function Regie() {
      var R = { t: 0, ev: [], kam: [], sag: [], dunkel: [[0, 0]], blend: [], immer: [], dinge: [], rest: [], bis: 0, extra: [], titel_: [], beb: [] };
      function an(t, f, muss) { R.ev.push({ t: t, f: f, m: muss }); R.bis = Math.max(R.bis, t); return R; } R.an = an;
      function Rolle(i, da) {
        var q = { i: i, x: 0, y: 0, z: 0, dir: 1, seg: [], tat: [], ph: i, sicht: [[0, 1]], darst: da || null };
        q.bei = function (x, y, dir, z) { q.x = x; q.y = y; q.dir = dir || 1; q.z = z || 0; return q; };
        q.geh = function (a, b, x, w) { q.seg.push(Object.assign({ a: a, b: b, x: x, art: "lauf" }, w || {})); R.bis = Math.max(R.bis, b); return q; };
        /* hoch: Scheitel über der Verbindungslinie, salto: Umdrehungen */
        q.spring = function (a, b, x, y, hoch, salto, w) { q.seg.push(Object.assign({ a: a, b: b, x: x, y: y, h: hoch === undefined ? 2.4 : hoch, art: "sprung" }, w || {})); an(a, function () { var f = q.darst || B.akt[i]; f.stoss(-4.5); if (salto) f.ueberschlag(salto, (b - a) * 0.85); if (!(w && w.leise)) { ton("sprung", 0.6); B.E.sprung(f.x || 0, (f.y || 0) - HH); } }); if (!q.darst && B.akt[i + 2]) { an(a + 0.18 + i * 0.06, function () { var f = B.akt[i + 2]; f.stoss(-4.5); if (salto) f.ueberschlag(salto, (b - a) * 0.85); }); an(b + 0.18 + i * 0.06, function () { if (!(w && w.ohneland)) B.akt[i + 2].stoss(8); }); } an(b, function () { var f = q.darst || B.akt[i]; if (w && w.ohneland) return; f.stoss(8); B.E.land(x, y === undefined ? q.y : y, 0.8); ton("land", 0.7); }); return q; };
        q.zieh = function (a, b, x, y, z, w) { q.seg.push(Object.assign({ a: a, b: b, x: x, y: y, z: z, art: "zug" }, w || {})); R.bis = Math.max(R.bis, b); return q; };
        q.tu = function (t, pose, w) { q.tat.push(Object.assign({ t: t, p: pose }, w || {})); return q; };
        q.weg = function (t) { q.sicht.push([t, 0]); return q; }; q.da = function (t) { q.sicht.push([t, 1]); return q; };
        return q;
      }
      R.P = Rolle(0); R.L = Rolle(1); R.rolle = function (satz, x, y, dir) { var da = B.Darsteller(0, satz, "licht"), q = Rolle(2, da); q.bei(x, y, dir); q.o = {}; q.zs = {}; R.extra.push(q); R.rest.push(function () { da.weg(); }); return q; };
      R.kamera = function (t, x, y, dd, w) { R.kam.push(Object.assign({ t: t, x: x, y: y, d: dd }, w || {})); R.bis = Math.max(R.bis, t); return R; };
      R.schnitt = function (t, x, y, dd, w) { return R.kamera(t, x, y, dd, Object.assign({ s: 1 }, w || {})); };
      R.licht = function (t, k) { R.dunkel.push([t, k]); return R; }; R.blende = function (t, a, f) { R.blend.push([t, a, f || "#000"]); return R; };
      R.beben = function (t, k, dauer) { R.beb.push([t, t + (dauer || 0.1), k]); return R; };
      R.ton = function (t, n, v, a) { return an(t, function () { ton(n, v, a); }); }; R.musik = function (t, n, s, v, ab) { return an(t, function () { musik(n, s, v, ab); }, 1); }; R.antrieb = function (t, v) { return an(t, function () { if (o.antrieb) o.antrieb(v); }, 1); };
      R.dauer = function (x) { return 1 + x.length * 0.05; };
      R.spricht = function (t, wer, x, w) { var z = R.dauer(x) * (w && w.k || 1); x = sag(x); R.sag.push(Object.assign({ a: t, b: t + z, wer: wer, x: x }, w || {})); R.bis = Math.max(R.bis, t + z); return t + z; };
      /* mehrere Zeilen "P|Text" nacheinander, mit passender Geste */
      R.redet = function (t, zeilen, w) { zeilen.forEach(function (z, n) { var i = z.indexOf("|"), wer = z.slice(0, i), x = z.slice(i + 1), q = R[wer], a = R[wer === "P" ? "L" : "P"], e = R.spricht(t, wer, x, w), g = /LAUF|AAH|Festhal/.test(x) ? "schreck" : /[!]$/.test(x) ? ["hoch", "zeigen", "winken"][n % 3] : /[?]$/.test(x) ? ["denken", "zeigen"][n % 2] : ["zeigen", "denken", "lachen"][(n + x.length) % 3]; if (q && !(w && w.still)) { q.tu(t, g, { schau: a, blick: g === "lachen" || g === "hoch" || g === "winken" ? "froh" : g === "schreck" ? "weit" : "normal" }); a.tu(t, "stand", { schau: q }); } t = e + 0.12; }); return t; };
      R.wort = function (t, dauer, x) { an(t, function () { zeig(dom.wo, x); }); an(t + dauer, function () { dom.wo.classList.remove("an"); }); return R; };
      R.titel = function (t, dauer, gross, klein, farbe) { an(t, function () { titel(dom.ti, gross, klein, farbe); ton("titel", 0.8); }); an(t + dauer, function () { dom.ti.classList.remove("an"); }); return R; };
      R.karte = function (t, dauer, gross, klein, farbe) { an(t, function () { titel(dom.kar, gross, klein, farbe); ton("karte", 0.9); }); an(t + dauer, function () { dom.kar.classList.remove("an"); }); return R; };
      R.ruf = function (t, dauer, x, ort, farbe) { x = sag(x); an(t, function () { dom.ruf.textContent = x; dom.ruf.style.setProperty("--f", farbe || "#ff5a6a"); dom.ruf.classList.add("an"); R.rufOrt = ort; }); an(t + dauer, function () { dom.ruf.classList.remove("an"); }); return R; };
      R.dazu = function (g) { B.scene.add(g); R.rest.push(function () { B.scene.remove(g); g.traverse(function (m) { if (m.geometry) m.geometry.dispose(); }); }); return g; };
      R.ding = function (name, art, x, y, z, k) { var g = new T.Group(), geo = B.D.hol(name, art, 1)[0].clone(), a = new T.Mesh(geo, B.Q.stoff), b = new T.Mesh(geo, B.Q.kontur); g.add(a, b); g.position.set(x, y, z || 0); g.scale.setScalar(k || 1); return R.dazu(g); };
      R.glimmer = function (nr, x, y) { var q = B.Q.glimmer(nr), s = B.Q.schein(q.farbe, 2, 0.5); q.g.add(s); R.dazu(q.g); q.x = x; q.y = y; q.z = 0; q.k = 0.9; q.art = "flug"; q.s = s; R.immer.push(function (t) { q.g.position.set(q.x, q.y, q.z); q.g.scale.setScalar(Math.max(0.001, q.k)); q.tick(B.zeit, q.art); }); return q; };
      R.chef = function (art) { var c = root.JumpChef(T, B.W, B.D, B.Q, B.scene, art); c.x = -12; c.y = 0; c.k = 0; c.sicht(false); R.rest.push(function () { c.weg(); }); R.immer.push(function (t, dt) { if (c.g.visible) { c.g.position.set(c.x, c.y, c.z === undefined ? -0.6 : c.z); c.tick(dt); } }); return c; };
      R.paar = function (t, name) { return an(t, function () { var g = { klatsch: "rein", umarmen: "rein", kreis: "reigen", tanz: "tanz", ruecken: "welle" }[name]; if (B.akt.length > 2 && g && !(w_ === "allein")) B.gruppe(g, null, true); else B.paar(name, B.akt[0], B.akt[1], true); }); }; var w_ = "";
      /* die dritte und vierte Figur machen dasselbe wie P und L, etwas später und aussen daneben */
      R.mit = B.akt.slice(2).map(function (d, k) { var v = k ? R.L : R.P, q = Object.create(v); q.vor = v; q.neben = k ? R.P : R.L; q.k = k; q.ph = k; q.ab = 0; q.sicht = v.sicht; return q; });
      R.jeden = function (f) { R.immer.push(f); return R; };
      /* Lichttunnel zwischen zwei Gebieten: füllt das Bild, die Landschaft ist so lange weg */
      R.tunnel = function (a, b, f1, f2) {
        var m = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { t: { value: 0 }, u: { value: 0 }, asp: { value: 1.78 }, a: { value: new T.Color(f1) }, b: { value: new T.Color(f2) } }, vertexShader: "varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,.998,1.);}", fragmentShader: B.W.RAUSCH + "uniform float t,u,asp;uniform vec3 a,b;varying vec2 v;void main(){vec2 p=(v-vec2(.62+.06*sin(t*1.7),.52+.07*cos(t*1.3)))*vec2(asp,1.);float d=length(p),w=atan(p.y,p.x)+.35*sin(t*.8)+.5/(d+.35),z=.42/(d+.02)+t*3.4;vec3 c=mix(a,b,smoothstep(.25,.75,u))*.20;for(int i=0;i<3;i++){float k=float(i),q=w*(5.+k*4.)/6.28318*1.;float n=h2(vec2(mod(floor(q*2.),10.+k*8.),k+floor(z*(.5+.2*k))));float s=smoothstep(.5,.06,abs(fract(q*2.)-.5))*step(.55,n)*smoothstep(0.,.25,fract(z*(.5+.2*k)))*smoothstep(1.,.45,fract(z*(.5+.2*k)));c+=mix(mix(a,b,smoothstep(.2,.8,u+.3*(n-.5))),vec3(1.),n*n*.5)*s*(.9-.18*k)*smoothstep(.02,.30,d);}float ri=smoothstep(.12,.0,abs(fract(z*.5)-.5));c+=mix(b,vec3(1.),.35)*ri*.5*smoothstep(.03,.25,d);c+=mix(b,vec3(1.),.7)*exp(-d*(9.-6.5*u))*(1.1+1.2*u);gl_FragColor=vec4(c,1.);}" }));
        m.frustumCulled = false; m.renderOrder = -90; R.dazu(m); m.visible = false; an(a, function () { m.visible = true; B.A.g.visible = false; B.karg(true); }); an(b, function () { m.visible = false; B.A.g.visible = true; B.karg(false); }, 1); R.rest.push(function () { B.A.g.visible = true; B.karg(false); });
        R.immer.push(function (t) { if (!m.visible) return; var q = m.material.uniforms; q.t.value = t - a; q.u.value = (t - a) / (b - a); var f = B.blickfeld(); q.asp.value = f.b / f.h; }); return R;
      };
      return R;
    }
    function zeig(e, x) { e.textContent = x; e.classList.add("an"); }
    function titel(e, gross, klein, farbe) { e.innerHTML = ""; e.style.setProperty("--f", farbe || "#5ff0ff"); var k = d.createElement("p"), h = d.createElement("h2"); k.textContent = klein || ""; gross.split("").forEach(function (c, i) { var s = d.createElement("span"); s.textContent = c === " " ? "\u00a0" : c; s.style.setProperty("--i", i); h.appendChild(s); }); if (gross.length > 13) h.className = "lang"; e.appendChild(k); e.appendChild(h); void e.offsetWidth; e.classList.add("an"); }

    /* ---------- Auswertung an einem Zeitpunkt ---------- */
    function spur(l, t) { var i, a = l[0]; for (i = 0; i < l.length; i++) if (l[i][0] <= t) a = l[i]; else return a[1] + (l[i][1] - a[1]) * sanft((t - a[0]) / Math.max(1e-4, l[i][0] - a[0])); return a[1]; }
    function ort(q, t) { var x = q.x, y = q.y, z = q.z, s, i, akt = null, vx = 0, vy = 0, u; for (i = 0; i < q.seg.length; i++) { s = q.seg[i]; if (t < s.a) break; var nx = s.x === undefined ? x : s.x, ny = s.y === undefined ? y : s.y, nz = s.z === undefined ? z : s.z; if (t >= s.b) { x = nx; y = ny; z = nz; akt = null; continue; } u = (t - s.a) / (s.b - s.a); akt = s; var e = s.art === "lauf" ? (s.weich ? sanft(u) : u) : s.art === "zug" ? (s.linear ? u : sanft(u)) : u, dd = s.b - s.a; vx = (nx - x) / dd; if (s.art === "sprung") { vy = (ny - y) / dd + s.h * 4 * (1 - 2 * u) / dd; y = mix(y, ny, s.fall ? u * u : u) + s.h * 4 * u * (1 - u); } else { vy = (ny - y) / dd; y = mix(y, ny, e); } x = mix(x, nx, e); z = mix(z, nz, e); break; } return { x: x, y: y, z: z, vx: akt ? vx : 0, vy: akt ? vy : 0, s: akt, u: u }; }
    function spiele(q, t, dt, a, platz) {
      var p = ort(q, t), i, w = null; for (i = 0; i < q.tat.length; i++) if (q.tat[i].t <= t + 1e-6 && (!w || q.tat[i].t >= w.t)) w = q.tat[i]; var da = 1; q.sicht.forEach(function (v) { if (v[0] <= t) da = v[1]; });
      a.aus = !da; a.weg = 0; a.x = p.x; a.y = p.y + HH; a.z = p.z; a.vx = 0; a.gr = 1; a.r = 14; a.roll = 0; a.band = 0; a.breit = 0.42; a.segel = 0; a.seil = null; a.blase = 0; a.dreh = undefined; a.drehr = 11; a.flach = undefined; a.blick = "normal"; a.boden = B.bodenUnter(null, p.x, p.y + HH); a.rolle = q.i > 1 ? 0 : q.i; a.skala = 1; a.schiene = -1; a.druck = 0; a.dir = q.dir;
      if (p.s && p.s.art === "lauf") { q.dir = p.vx < 0 ? -1 : 1; q.ph += Math.abs(p.vx) * dt * 1.75; a.zs.ph = q.ph; a.zs.m = klemm(Math.abs(p.vx) / 10.5, 0.28, 1); a.pose = p.s.pose || "lauf"; a.dir = q.dir; a.r = 24; a.vx = p.vx; }
      else if (p.s && p.s.art === "sprung") { if (Math.abs(p.vx) > 0.4) q.dir = p.vx < 0 ? -1 : 1; a.dir = q.dir; a.gr = 0; a.pose = p.s.pose || ((q.darst || B.akt[platz === undefined ? q.i : platz]).salto ? "kugel" : p.vy > 0 ? "sprung" : "fall"); a.r = 18; a.band = p.s.band === undefined ? 0.7 : p.s.band; a.blick = p.vy < -9 ? "weit" : "normal"; }
      else if (w) { a.pose = w.p; a.zs.p = klemm((t - w.t) / (w.d || 1.6), 0, 1); } else a.pose = "stand";
      if (p.s && p.s.art === "zug") { a.gr = 0; a.pose = p.s.pose || a.pose; if (p.s.band) a.band = p.s.band; if (p.s.segel) a.segel = 1; }
      if (w && !(p.s && p.s.art !== "zug")) { if (w.dreh !== undefined) a.dreh = w.dreh; else if (w.dir) { a.dir = q.dir = w.dir; a.flach = w.flach; } else if (w.schau) { var g = ort(w.schau, t); a.dreh = g.x > p.x ? 0.72 : -0.72; q.dir = g.x > p.x ? 1 : -1; } else a.dreh = q.dir * 0.5; if (w.blase) a.blase = 1; if (w.segel) a.segel = 1; if (w.seil) a.seil = w.seil; if (w.band) a.band = w.band; if (w.roll) a.roll = w.roll; if (w.skala) a.skala = w.skala; }
      if (w && w.blick) a.blick = w.blick; if (p.s && p.s.blick) a.blick = p.s.blick; a.zs.b = B.schlag || t * 1.87; if (w && w.f) w.f(a, t - w.t, dt); if (p.s && p.s.f) p.s.f(a, t - p.s.a, dt);
    }
    function kamera(t) { var l = r.kam, i, a = l[0], b = null; if (!a) return null; for (i = 0; i < l.length; i++) if (l[i].t <= t) a = l[i]; else { b = l[i]; break; } if (!b || b.s) return { x: a.x, y: a.y, d: a.d, roll: a.roll || 0, nick: a.nick || 0, gier: a.gier || 0 }; var u = (t - a.t) / Math.max(1e-4, b.t - a.t); u = b.art === "linear" ? u : b.art === "raus" ? 1 - Math.pow(1 - u, 3) : b.art === "rein" ? u * u * u : sanft(u); return { x: mix(a.x, b.x, u), y: mix(a.y, b.y, u), d: mix(a.d, b.d, u), roll: mix(a.roll || 0, b.roll || 0, u), nick: mix(a.nick || 0, b.nick || 0, u), gier: mix(a.gier || 0, b.gier || 0, u) }; }

    /* ---------- Ablauf ---------- */
    function bild(dt, os) {
      if (!r) return; r.t += dt; var t = r.t, n; os.forEach(function (o) { o.zs = o.zs || {}; }); r.ev.forEach(function (e) { if (!e.x && e.t <= t) { e.x = 1; e.f(); } }); if (!r) return;
      spiele(r.P, t, dt, os[0]); spiele(r.L, t, dt, os[1]);
      r.mit.forEach(function (q, k) { /* aussen neben dem Vorbild, 0,18 s später */
        var o = os[k + 2], t2 = Math.max(0, t - 0.18 - k * 0.06), a = ort(q.vor, t2), b = ort(q.neben, t2), z = a.x > b.x + 0.05 ? 1 : a.x < b.x - 0.05 ? -1 : k ? -1 : 1; q.ab += (z * 1.42 - q.ab) * (q.los ? Math.min(1, dt * 5) : 1); q.los = 1; q.dir = q.vor.dir; spiele(q, t2, dt, o, k + 2); o.x += q.ab; o.z = (o.z || 0) - 0.75; if (o.pose === "seil") o.seil = null; if (o.boden !== undefined) o.boden = B.bodenUnter(null, o.x, o.y); });
      r.extra.forEach(function (q) { q.o.zs = q.zs; spiele(q, t, dt, q.o); if (q.o.aus) { if (q.darst.da) q.darst.sicht(false); } else { if (!q.darst.da) q.darst.sicht(true); q.darst.zeige(dt, q.o); } });
      for (n = 0; n < r.immer.length; n++) r.immer[n](t, dt); r.beb.forEach(function (b) { if (t >= b[0] && t < b[1]) B.beben(b[2]); }); B.A.nacht(spur(r.dunkel, t));
      var k = kamera(t); if (k) { k.x += S(zeit * 0.7) * 0.05 * k.d / 14; k.y += S(zeit * 0.53 + 1) * 0.045 * k.d / 14; } B.kamera(k); zeit += dt; if (t >= r.bis + 0.05) schluss();
    }
    function regie() { /* nach der Kamera: Schrift an die Köpfe setzen */
      if (!r) return; var t = r.t, s = null; r.sag.forEach(function (q) { if (t >= q.a && t < q.b) s = q; });
      if (s) { if (r.redner !== s) { r.redner = s; dom.sp.className = "f-blase an w-" + s.wer; dom.wer.textContent = s.name || name(s.wer) || ""; dom.tx.textContent = ""; s.n = 0; } var n = Math.min(s.x.length, Math.floor((t - s.a) * 30)); if (n !== s.n) { if (Math.floor(n / 3) !== Math.floor(s.n / 3) && /[a-zäöü]/i.test(s.x[n - 1] || "")) ton("silbe" + s.wer, 0.5, Math.random()); s.n = n; dom.tx.innerHTML = ""; dom.tx.appendChild(d.createTextNode(s.x.slice(0, n))); var h = d.createElement("i"); h.textContent = s.x.slice(n); dom.tx.appendChild(h); }
        var q = s.ort ? s.ort() : (function () { var v = B.akt[PLATZ[s.wer] || 0] || B.akt[0]; if (s.wer === "X" && r.extra[0]) v = r.extra[0].darst; return [v.x + v.ver, v.y + 1.35]; })(), p = B.bild(q[0], q[1]), bf = el.clientWidth || root.innerWidth, hf = el.clientHeight || root.innerHeight, w = dom.sp.offsetWidth, hh = dom.sp.offsetHeight, x = klemm(p[0] - w / 2, 12, bf - w - 12), y = klemm(p[1] - hh - 16, 10 + hf * 0.09, hf - hh - 10); dom.sp.style.transform = "translate(" + Math.round(x) + "px," + Math.round(y) + "px)"; dom.zi.style.left = klemm(p[0] - x, 22, w - 22) + "px"; }
      else if (r.redner) { r.redner = null; dom.sp.className = "f-blase"; }
      if (r.rufOrt && dom.ruf.classList.contains("an")) { var u = r.rufOrt(), v = B.bild(u[0], u[1]); dom.ruf.style.left = klemm(v[0], 90, (el.clientWidth || root.innerWidth) - 90) + "px"; dom.ruf.style.top = Math.max(60, v[1]) + "px"; }
      var bl = r.blend, i, a = null, b = null; for (i = 0; i < bl.length; i++) if (bl[i][0] <= t) a = bl[i]; else { b = bl[i]; break; } var al = a ? b ? mix(a[1], b[1], (t - a[0]) / (b[0] - a[0])) : a[1] : 0; dom.bl.style.opacity = al; if (al > 0) dom.bl.style.background = (a[1] >= (b ? b[1] : 0) ? a : b || a)[2];
    }
    function aufraeumen(alles) { if (!r) return; var q = r; r = null; q.rest.forEach(function (f) { f(); }); B.film = null; B.regie = null; B.kamera(null); B.A.nacht(0); if (B.chef && !q.behalt) { B.chef.vorhang = 0; } [dom.sp, dom.ti, dom.kar, dom.wo, dom.ruf].forEach(function (e) { e.classList.remove("an"); }); dom.bl.style.opacity = 0; dom.g.classList.remove("an"); }
    function schluss() { var q = r, f = M.fertig; if (!q) return; q.ev.forEach(function (e) { if (!e.x && e.m) { e.x = 1; e.f(); } }); aufraeumen(); M.an = false; setTimeout(function () { if (!M.an) dom.g.hidden = true; }, 450); B.akt.forEach(function (a) { a.ver = a.verz = 0; a.salto = a.wirbel = null; a.skala = 1; a.F.schalWeg(); }); if (B.neuStart) B.neuStart(); if (f) { M.fertig = null; f(); } }
    M.ende = function () { if (M.an) { M.abgebrochen = true; ton("klick", 0.6); schluss(); } };
    /* tippen: die laufende Zeile zu Ende, sonst nichts überspringen */
    M.weiter = function () { if (!r) return; var t = r.t, s = null; r.sag.forEach(function (q) { if (t >= q.a && t < q.b) s = q; }); if (s && t - s.a > 0.25) { var bis = s.b, n = 0; if ((t - s.a) * 30 < s.x.length && s.b - t > 0.7) bis = Math.max(t, s.a + s.x.length / 30); else ton("klick", 0.35); while (r && r.t < bis - 1e-3 && n++ < 600) B.schnell(1 / 60); } };
    M.starte = function (f, daten, fertig) { if (M.an) aufraeumen(); M.abgebrochen = false; r = Regie(); M.fertig = fertig; M.an = true; dom.g.hidden = false; void dom.g.offsetWidth; dom.g.classList.add("an"); f(r, B, daten || {}); r.ev.sort(function (a, b) { return a.t - b.t; }); r.kam.sort(function (a, b) { return a.t - b.t; }); r.dunkel.sort(function (a, b) { return a[0] - b[0]; }); r.blend.sort(function (a, b) { return a[0] - b[0]; }); [r.P, r.L].concat(r.extra).forEach(function (q) { q.seg.sort(function (a, b) { return a.a - b.a; }); }); var m = B.liste().m; if (m) { m.g.visible = false; r.rest.push(function () { m.g.visible = true; }); } B.film = bild; B.regie = regie; B.schnitt(); return r; };
    M.lauf = function () { return r; };
    /* Der Endgegner fällt: kein eigener Film, die Kamera schwenkt mitten im Lauf in Zeitlupe hinüber */
    M.fall = function (fertig) { var c = B.chef, k = B.K, a = { x: k.x, y: k.y, d: k.d }, t = 0; if (!c || M.an) return; dom.g.hidden = false; void dom.g.offsetWidth; dom.g.classList.add("an", "kurz"); titel(dom.kar, "BESIEGT!", o.bossname ? o.bossname() : "", c.farbe); B.regie = function (dt) { t += dt; var u = sanft(t / 0.35) * (1 - sanft((t - 2.3) / 0.5)); B.kamera({ x: mix(a.x, c.x + 1.5, u), y: mix(a.y, c.y + 4.6, u), d: mix(a.d, 21, u) }); if (t > 0.5) dom.kar.classList.add("an"); if (t > 2.8) { B.regie = null; B.kamera(null); dom.kar.classList.remove("an"); dom.g.classList.remove("an", "kurz"); setTimeout(function () { if (!M.an) dom.g.hidden = true; }, 450); if (fertig) fertig(); } }; dom.kar.classList.remove("an"); };
    return M;
  };
})(window);
