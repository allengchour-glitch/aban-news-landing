/* Neon Jump · Kampagne: Musiklevel. Zuerst steht der Tanz (Schritte im Takt), daraus rechnet dieselbe Sprungphysik den Weg,
   und unter jede Landung kommt ein Boden. Jede Note der Melodie wird ein Funke genau dort, wo man in diesem Moment ist. */
(function (root, f) { if (typeof module === "object" && module.exports) module.exports = f(require("./kern.js"), require("./lieder.js")); else root.JumpKonzert = f(root.JumpKern, root.JumpLieder); })(typeof window === "object" ? window : globalThis, function (K, LIED) {
  "use strict";
  var N = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 }, BPM = 128;
  function hoehe(s) { var p = N[s[0]], i = 1; while (s[i] === "#" || s[i] === "b") { p += s[i] === "#" ? 1 : -1; i++; } return p + 12 * (+s.slice(i) + 1); }
  function noten(s, start) { var l = [], b = start; s.split("|").forEach(function (t) { t.split(" ").forEach(function (w) { var q = w.split(":"); l.push([b, hoehe(q[0]), +q[1]]); b += +q[1]; }); }); return l; }
  /* Schritte je Takt (vier Schläge): l laufen, k Hüpfer, j Sprung, d Doppelsprung, x Hüpfer über Stacheln, s Dash durch einen Igel,
     g Sprung auf einen Flatterer, G Kette von Flatterern, r Lichtschiene, c Laterne. Zahl = Schläge bis zur Landung. */
  var TAKTE = {
    a: "l1 k1 l1 k1", b: "j1.5 l.5 j1.5 l.5", c: "j1 j1 j2", d: "x2 x2", e: "g2.5 l1.5", f: "r4", g: "d2 d2", h: "s2 j1.5 l.5", i: "G4", j: "l1 c3", k: "j1 j1 j1 l1", m: "k1 k1 x2",
    n: "s2 x2", o: "j1.5 j1.5 k1", p: "G3 l1", q: "d2 j1 k1", t: "x1 x1 x2", u: "r3 k1", v: "l2 l2", w: "j2 j2"
  };
  function baue(def) {
    var lied = LIED[def.lied], sb = 60 / BPM, V = K.LAUF, HH = K.HH, L = { def: def, p: [], r: [], w: [], x: [], n: [], l: [], m: [], k: [], o: [], s: [], c: [], f: [], g: [], start: [4, 0], boss: null, gleiten: false, schatten: 0, auto: 1, bpm: BPM };
    var X = function (t) { return L.start[0] + V * t; }, FR = function (b) { return Math.round(b * sb * 60); }, weg = [], y = 0, seg = { x: -4, y: 0 }, b = 0, tanz = [], schritte = [];
    function zu(x) { if (x - seg.x > 0.5) L.p.push({ x: seg.x, y: seg.y, w: x - seg.x, h: 14, boden: 1 }); seg = null; }
    function leer(boden) { return { p: [{ x: -9e3, y: boden === undefined ? -9e3 : boden, w: boden === undefined ? 1 : 2e4, h: 14 }], r: [], w: [], x: [], n: [], l: [], m: [], k: [], o: [], s: [], c: [], f: [], g: [], start: L.start, ziel: [9e3, 0], boss: null, auto: 1, unten: -1e5, nurHier: 1 }; }
    /* rechnet n Bilder ab Schlag b; tasten(i) sagt, was gedrückt ist */
    function rechne(Lt, n, tasten, steht) {
      K.fertig(Lt, X(b * sb) - 30, X(b * sb) + 90); Lt.tief = []; var st = K.neu(Lt), h = st.h[0], l = []; st.t = FR(b) / 60; h.x = X(st.t); h.y = y + HH; h.vx = V; h.coy = steht ? 0 : 0.1; h.gr = steht ? 1 : 0; h.auf = steht ? 0 : -1;
      for (var i = 0; i < n; i++) { K.schritt(Lt, st, [tasten(i)]); l.push([h.x, h.y, h.vy, h.gr, h.r]); if (h.tot > 0) throw Error("Sturz im Tanz " + def.id + " Schlag " + b); } l.st = st; return l;
    }
    var halten = function (i) { return { x: 1, s: true, sn: i === 0 }; }, tippen = function (i) { return { x: 1, s: i < 3, sn: i === 0 }; }, laufen = function () { return { x: 1 }; };
    function lande(l) { /* der Boden beginnt etwas vor der Landung, aber nie dort, wo man noch von unten kommt */
      var e = l[l.length - 1], j = l.length - 1; if (e[2] > -0.5) throw Error("landet nicht: " + def.id + " Schlag " + b); while (j > 0 && l[j][1] >= e[1] - 0.001) j--; y = e[1] - HH; seg = { x: e[0] - Math.min(1.7, (e[0] - l[j][0]) * 0.42), y: y }; }
    var plan = ["l4"]; def.tanz.replace(/\s/g, "").split("").forEach(function (z) { plan = plan.concat(TAKTE[z].split(" ")); });
    plan.push("l4");
    plan.forEach(function (w) {
      var art = w[0], n = +w.slice(1), f = FR(b + n) - FR(b), l, Lt, t0 = b, i; if (!seg) seg = { x: X(b * sb) - 1, y: y };
      if (art === "l" || art === "c") { l = rechne(leer(y), f, laufen, 1); if (art === "c") { L.c.push([X(b * sb) + 1.2, y]); } }
      else if (art === "x" || art === "k") { l = rechne(leer(y), f, tippen, 1); tanz.push([b, "s"]); if (art === "x") { L.x.push({ x: l[0][0] + 2.1, y: y, w: 1.3 }); } }
      else if (art === "s") { L.g.push({ x: X(b * sb) + 2.1, y: y, art: "igel" }); Lt = leer(y); Lt.g.push(L.g[L.g.length - 1]); l = rechne(Lt, f, function (i) { return { x: 1, d: i === 0 }; }, 1); tanz.push([b, "d"]); }
      else {
        zu(X(b * sb) + 1.5); Lt = leer(); tanz.push([b, "S"]);
        if (art === "j") l = rechne(Lt, f, halten);
        else if (art === "d") { var m = FR(b + n * 0.45) - FR(b); l = rechne(Lt, f, function (i) { return { x: 1, s: true, sn: i === 0 || i === m }; }); tanz.push([b + n * 0.45, "D"]); }
        else if (art === "g" || art === "G") { var wann = art === "g" ? [1.35] : []; if (art === "G") for (i = 1.25; i <= n - 1.7; i++) wann.push(i); wann.forEach(function (q) { var k = FR(b + q) - FR(b), v = rechne(Lt, k, halten), e = v[v.length - 1], o = { x: e[0], y: e[1] - 1.1, art: "flatter", mv: { dy: 0, per: 2 }, zeit: FR(b + q) / 60 }; Lt.g.push(o); L.g.push(o); }); l = rechne(Lt, f, halten); }
        else if (art === "r") {
          var k1 = FR(b + 1.1) - FR(b), v = rechne(Lt, k1, halten), e = v[v.length - 1], x0 = e[0] - 0.4, y0 = e[1] - HH, x1 = X((b + n - 0.7) * sb), p = [], d = def.hoch && schritte.length % 2 ? 2 : -1; for (i = 0; i <= 60; i++) { var u = i / 60; p.push([x0 + (x1 - x0) * u, y0 + d * u * u * (3 - 2 * u) + Math.sin(u * Math.PI * 2 * Math.max(1, Math.round((n - 1.8) / 2))) * 1.1]); }
          var r = { pkt: p }; Lt.r.push(r); l = rechne(Lt, f, halten); if (!l.some(function (q) { return q[4] >= 0; })) throw Error("Schiene verpasst"); L.r.push(r);
        }
        lande(l); schritte.push(w);
      }
      l.forEach(function (q) { weg.push([q[0], q[1]]); }); b += n;
    });
    zu(X(b * sb) + 14); var ende = X(b * sb) + 14; L.ziel = [ende - 7, y]; L.p.push({ x: ende, y: y + 16, w: 2, h: 30, mauer: 1, rand: 1 }, { x: -6, y: 16, w: 2, h: 30, mauer: 1, rand: 1 });
    /* Melodie als Funken: A A B A nach vier Schlägen Vorlauf. 0,083 s später gesetzt, weil man einen Funken schon am Rand einsammelt */
    var mel = noten(lied.a, 4).concat(noten(lied.a, 36), noten(lied.b, 68), noten(lied.a, 100)); L.lied = mel;
    mel.forEach(function (q) { var i = Math.round((q[0] * sb + 0.083) * 60), p = weg[Math.min(weg.length - 1, i)]; if (p) L.m.push([p[0], p[1] + 0.1, q[1]]); });
    var tief = 1e9; L.p.forEach(function (p) { if (!p.mauer) tief = Math.min(tief, p.y); }); /* Glimmer genau auf dem Weg, kurz nach einem Schritt; nur wer den Takt trifft, nimmt sie mit */
    [0.24, 0.55, 0.86].forEach(function (f) { var q = tanz[Math.round(f * (tanz.length - 1))], p = weg[FR(q[0]) + 9]; L.k.push([p[0], p[1] + 0.3]); });
    L.unten = tief - 11; L.oben = Math.max.apply(null, L.p.filter(function (p) { return !p.mauer; }).map(function (p) { return p.y; })) + 12; L.tanz = tanz.map(function (q) { return [q[0], q[1], FR(q[0]) / 60]; }); L.weg = weg; L.dauer = b * sb;
    return K.fertig(L);
  }
  return { baue: baue, BPM: BPM, hoehe: hoehe, noten: noten, TAKTE: TAKTE };
});
