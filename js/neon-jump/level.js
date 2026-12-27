/* Neon Jump · Kampagne: Bausteine, 42 Level und alles, was daraus zusammengesetzt wird (Tageslauf, Nachtjagd, Baukasten).
   Ein Level ist eine Folge von Bausteinen; b.x und b.y sind die rechte obere Ecke des letzten Bodens. k = Nummer, bei der ein Lichtkern sitzt. */
(function (root, f) { if (typeof module === "object" && module.exports) module.exports = f(require("./kern.js"), require("./konzert.js")); else root.JumpLevel = f(root.JumpKern, root.JumpKonzert); })(typeof window === "object" ? window : globalThis, function (K, KO) {
  "use strict";
  var B = {
    boden: function (b, w, g, d) { b.x += g || 0; b.y += d || 0; b.p({ x: b.x, y: b.y, w: w, h: 14, boden: 1 }); if (w > 5) b.reihe(b.x + 2, b.y, Math.min(5, w / 2 | 0)); b.x += w; },
    platte: function (b, w, g, d, o) { b.x += g; b.y += d; var p = { x: b.x, y: b.y, w: w, h: 0.9 }; for (var k in o) p[k] = o[k]; b.p(p); b.x += w; return p; },
    stufen: function (b, n, g, d, w, k) { for (var i = 0; i < n; i++) { B.platte(b, w || 3.4, g, d); b.L.m.push([b.x - (w || 3.4) / 2, b.y + 1.2]); if (k === i) b.kern(b.x - (w || 3.4) / 2, b.y + 6.1); } B.boden(b, 8, g, d > 0 ? 0 : d); },
    graben: function (b, g, k) { b.bogen(b.x, b.y, g); if (k) b.kern(b.x + g / 2, b.y + 6.4); B.boden(b, 8, g, 0); },
    stachel: function (b, n, w, a, k) { var x = b.x + 3; B.boden(b, 4 + n * (w + a), 0, 0); for (var i = 0; i < n; i++) { b.L.x.push({ x: x, y: b.y, w: w }); b.bogen(x - 1.5, b.y, w + 3); if (k === i) b.kern(x + w / 2, b.y + 5.6); x += w + a; } },
    feder: function (b, d, k) { b.x += 1.5; b.p({ x: b.x, y: b.y - 0.4, w: 3, h: 0.9, feder: Math.sqrt(2 * 54 * (d + 3.2)) }); for (var i = 1; i < 5; i++) b.L.m.push([b.x + 1.5, b.y + 1 + i * d / 5]); if (k) b.kern(b.x + 1.5, b.y + d + 5.2); b.x += 3; B.boden(b, 9, 2.2, d); },
    schiene: function (b, l, d, a, o) { o = o || {}; var y = b.y + 1.3, r = { a: [b.x + 2, y], b: [b.x + l, y + d - 0.4], arch: a, imp: o.imp ? 1 : 0 }; b.schiene(r); if (o.k) { var q = K.punkt(r, o.k); b.kern(q[0], q[1] + 5.2); } if (o.mine) { q = K.punkt(r, o.mine); b.L.n.push({ x: q[0], y: q[1] + 0.9, r: 0.7 }); } if (o.flatter) { q = K.punkt(r, o.flatter); b.L.g.push({ x: q[0], y: q[1] + 1.2, art: "flatter", mv: { dy: 0.2, per: 2 } }); } B.boden(b, 10, l + 2, d); },
    /* n Loopings hintereinander */
    looping: function (b, n, k) {
      var y = b.y + 1.3, x = b.x + 2, p = [[x, y]], R = 3.5, i, j; x = b.x + 7; for (i = 0; i < n; i++) { for (j = 0; j <= 40; j++) { var w = j / 40 * 6.28318; p.push([x + Math.sin(w) * R + j / 40 * 1.6, y + R - Math.cos(w) * R]); } if (k === i) b.kern(x + 0.8, y + R + 0.3); x += 1.6; p.push([x + 3.4, y]); x += 6.8; }
      p.push([x - 1, y - 0.1], [x + 2, y - 0.4]); b.schiene({ pkt: p }); B.boden(b, 10, x + 2 - b.x + 1.5, 0);
    },
    /* zwei Schienen übereinander: unten sicher, oben der Lichtkern */
    zwilling: function (b, l, d, a, k, mine) { var y = b.y + 1.3, r = { a: [b.x + 3.5, y], b: [b.x + l, y + d - 0.4], arch: a }, o = { a: [b.x + 4, y + 5], b: [b.x + l - 2, y + d + 4.6], arch: a + 0.6 }; b.schiene(r); b.schiene(o); if (k) { var q = K.punkt(o, k); b.kern(q[0], q[1] + 4.6); } if (mine) { q = K.punkt(r, mine); b.L.n.push({ x: q[0], y: q[1] + 0.9, r: 0.7 }); } B.boden(b, 10, l + 2, d); },
    fahrt: function (b, n, dx, dy, per, k) { for (var i = 0; i < n; i++) { var g = 3.6 + dx; B.platte(b, 4, g, 0, { mv: { dx: dx, dy: dy, per: per, off: i * 0.5 } }); b.L.m.push([b.x - 2, b.y + 1.3 + dy]); if (k === i) b.kern(b.x - 2, b.y + 6 + dy); b.x += dx; } B.boden(b, 8, 3.6, 0); },
    broesel: function (b, n, d, k) { for (var i = 0; i < n; i++) { B.platte(b, 3, 2.6, d, { br: 1 }); b.L.m.push([b.x - 1.5, b.y + 1.2]); if (k === i) b.kern(b.x - 1.5, b.y - 3.2 + (d < 0 ? 8 : 9)); } B.boden(b, 8, 3, 0); },
    takt: function (b, n, d, k) { for (var i = 0; i < n; i++) { B.platte(b, 4.4, 2, d, { takt: i % 2 }); b.L.m.push([b.x - 2.2, b.y + 1.2]); if (k === i) b.kern(b.x - 2.2, b.y + 6.2); } B.boden(b, 8, 2, 0); },
    kamin: function (b, h, k) { B.boden(b, 7.6, 0, 0); var x = b.x; b.p({ x: x - 5.6, y: b.y + h + 2.6, w: 1.2, h: h - 1.4, mauer: 1 }); b.p({ x: x, y: b.y + h, w: 1.2, h: h + 14, mauer: 1 }); for (var i = 1; i < h / 2.4; i++) b.L.m.push([x - 2.2, b.y + i * 2.4]); if (k) b.kern(x - 2.2, b.y + h + 5.6); b.y += h; B.boden(b, 9, 0, 0); },
    glas: function (b, k) { B.boden(b, 11, 0, 0); var x = b.x - 4; b.p({ x: x, y: b.y + 4.6, w: 0.7, h: 4.6, glas: 1 }); b.p({ x: x - 0.4, y: b.y + 18, w: 1.5, h: 13.4, mauer: 1 }); b.L.m.push([x + 2, b.y + 1.2]); if (k) b.kern(x - 1.8, b.y + 5.6); },
    /* zu breit ohne Dash-Kugeln */
    weit: function (b, n, k) { for (var i = 1; i <= n; i++) { b.L.o.push([b.x + i * 11 - 1, b.y + 2.6]); if (k === i) b.kern(b.x + i * 11 - 1, b.y + 6.6); } B.boden(b, 9, n * 11 + 9, 0); },
    laser: function (b, n, per, k) { var x = b.x + 5; B.boden(b, 6 + n * 5, 0, 0); for (var i = 0; i < n; i++) { b.L.l.push({ x: x, y: b.y, h: 9, per: per, off: -i * 0.23, teil: 0.46 }); b.L.m.push([x + 2.5, b.y + 1.2]); if (k === i) b.kern(x + 2.5, b.y + 6); x += 5; } },
    auf: function (b, h, k) { b.L.w.push({ x: b.x + 1, y: b.y - 6, w: 5, h: h + 8, ax: 0, ay: 95, max: 15 }); for (var i = 1; i < 6; i++) b.L.m.push([b.x + 3.5, b.y + i * h / 5]); if (k) b.kern(b.x + 3.5, b.y + h + 5.4); B.boden(b, 9, 7, h); },
    gegen: function (b, l, k) { b.L.w.push({ x: b.x, y: b.y - 3, w: l, h: 16, ax: -34, ay: 0 }); var e = b.x + l; while (b.x + 6.4 < e) { B.platte(b, 3.4, 3, 0); b.L.m.push([b.x - 1.7, b.y + 1.2]); } if (k) b.kern(b.x - 1.7, b.y + 5.6); B.boden(b, 8, 3, 0); },
    /* Weite, die nur mit dem Schal als Segel zu schaffen ist; auf = Säulen mit Aufwind */
    segel: function (b, g, d, auf, k) { for (var i = 1; i <= auf; i++) { b.L.w.push({ x: b.x + i * g / (auf + 1) - 2, y: b.y - 9, w: 4, h: 13, ax: 0, ay: 95, max: 13 }); if (k === i) b.kern(b.x + i * g / (auf + 1), b.y + 9); } for (i = 1; i < 8; i++) b.L.m.push([b.x + g * i / 8, b.y + 3.6 - i * 0.35 + d * i / 8]); if (k && !auf) b.kern(b.x + g * 0.45, b.y + 5.8); B.boden(b, 9, g, d); },
    minen: function (b, n, k) { var x = b.x + 6; B.boden(b, 6 + n * 7, 0, 0); for (var i = 0; i < n; i++) { b.L.n.push({ x: x, y: b.y + 2.6, r: 0.8, mv: { kreis: 2, per: 2.6, off: i * 0.4 } }); if (k === i) b.kern(x, b.y + 2.6); x += 7; } },
    pendel: function (b, n, k) { for (var i = 0; i < n; i++) { B.platte(b, 4.4, 3.4, 0); b.L.n.push({ x: b.x + 1.7, y: b.y + 1.8, r: 0.75, mv: { dy: 3.4, per: 2.4, off: i * 0.35 } }); b.L.m.push([b.x - 2.2, b.y + 1.2]); if (k === i) b.kern(b.x - 2.2, b.y + 6); } B.boden(b, 8, 3.4, 0); },
    tor: function (b, d, k) { var id = b.tore++; B.boden(b, 17, 0, 0); var x = b.x - 17; b.p({ x: x + 4, y: b.y + d, w: 4.4, h: 0.9, durch: 1 }); if (d > 4.5) b.p({ x: x + 0.4, y: b.y + d / 2 + 0.3, w: 2.8, h: 0.9, durch: 1 }); b.L.s.push({ x: x + 6.2, y: b.y + d, id: id }); b.p({ x: x + 13, y: b.y + 7, w: 1, h: 7, tor: id }); b.p({ x: x + 12.7, y: b.y + 20, w: 1.6, h: 13, mauer: 1 }); if (k) b.kern(x + 6.2, b.y + d + 5.4); },
    meteor: function (b, n, k) { var x = b.x + 7; B.boden(b, 9 + n * 5, 0, 0); for (var i = 0; i < n; i++) { b.L.f.push({ x: x, y: b.y }); if (k === i) b.kern(x + 2.5, b.y + 5.4); else b.L.m.push([x + 2.5, b.y + 1.2]); x += 5; } },
    /* Dunkelinge am Boden */
    krabbler: function (b, n, k) { var x = b.x + 4; B.boden(b, 5 + n * 6, 0, 0); for (var i = 0; i < n; i++) { b.L.g.push({ x: x, y: b.y, w: 3.4, v: 2.2, off: i * 0.37, art: "krabbler" }); b.L.m.push([x + 1.7, b.y + 3.6]); if (k === i) b.kern(x + 1.7, b.y + 7.2); x += 6; } },
    springer: function (b, n, k) { var x = b.x + 4; B.boden(b, 5 + n * 6, 0, 0); for (var i = 0; i < n; i++) { b.L.g.push({ x: x, y: b.y, w: 3.2, v: 2.6, off: i * 0.37, art: "springer" }); b.L.m.push([x + 1.6, b.y + 3.6]); if (k === i) b.kern(x + 1.6, b.y + 7.2); x += 6; } },
    igel: function (b, n, k) { var x = b.x + 4; B.boden(b, 5 + n * 7, 0, 0); for (var i = 0; i < n; i++) { b.L.g.push({ x: x, y: b.y, w: 3, v: 1.7, off: i * 0.41, art: "igel" }); b.L.m.push([x + 1.5, b.y + 1.2], [x + 3, b.y + 1.2]); if (k === i) b.kern(x + 1.5, b.y + 6); x += 7; } },
    /* Steg aus Flatterern über einem Abgrund: von einem zum nächsten springen */
    flatter: function (b, n, d, k) { for (var i = 0; i < n; i++) { var x = b.x + 4.8 + i * 5.8, y = b.y + 1 + d * (i + 1) / (n + 1); b.L.g.push({ x: x, y: y, art: "flatter", mv: { dy: 0.4, per: 2.4, off: i * 0.3 } }); b.L.m.push([x, y + 2.6]); if (k === i) b.kern(x, y + 6); } B.boden(b, 9, n * 5.8 + 4, d); },
    /* Lichtringe über dem Abgrund: mit dem Schal von Ring zu Ring */
    schwung: function (b, n, d, k) { for (var i = 0; i < n; i++) { var x = b.x + 5.5 + i * 11.5, y = b.y + 5.6 + d * i / n; b.L.h.push([x, y]); for (var j = -1; j < 2; j++) b.L.m.push([x + j * 1.7, y - 3.5 + Math.abs(j) * 0.55]); if (k === i) b.kern(x + 5.7, y + 1.8); } B.boden(b, 10, n * 11.5 + 1, d); },
    /* geheime Kammer unter einer rissigen Bodenplatte: Stampfer öffnet, unten Funken (und ein Glimmer), eine Feder bringt zurück */
    keller: function (b, k) {
      B.boden(b, 6, 0, 0); var x = b.x, y = b.y, i; b.p({ x: x, y: y, w: 4, h: 0.9, luke: 1 }); b.p({ x: x + 4, y: y, w: 13, h: 2.6, boden: 1 }); b.p({ x: x, y: y - 8.5, w: 17, h: 6, boden: 1, unten: 1 }); b.p({ x: x + 0.5, y: y - 8.1, w: 3, h: 0.9, feder: Math.sqrt(2 * 54 * 12.5) });
      for (i = 0; i < 12; i++) b.L.m.push([x + 5.2 + (i % 6) * 1.4, y - 7.2 + (i > 5 ? 1.5 : 0)]); if (k) b.kern(x + 14.6, y - 7.2); else b.L.q.push([x + 14.4, y - 7.2]); b.L.v.push({ x: x, y: y - 2.6, w: 17, h: 5.9 }); b.x = x + 17; B.boden(b, 5, 0, 0); for (i = 0; i < 4; i++) b.L.m.push([x + 5 + i * 1.5, y + 1.2]);
    },
    check: function (b) { B.boden(b, 8.5, 0, 0); b.L.c.push([b.x - 6, b.y]); b.L.q.push([b.x - 2.2, b.y + 1.3]); }
  };
  function baue(def) {
    if (def.tanz) return KO.baue(def);
    var L = { def: def, p: [], r: [], w: [], x: [], n: [], l: [], m: [], k: [], o: [], s: [], c: [], f: [], g: [], h: [], q: [], v: [], frist: def.frist || 0, start: [4, 0], boss: null, gleiten: def.gleiten !== undefined ? def.gleiten : def.welt >= 4, schatten: def.schatten || 0 };
    var b = { L: L, x: -4, y: 0, tore: 0, p: function (o) { L.p.push(o); }, kern: function (x, y) { L.k.push([x, y]); }, reihe: function (x, y, n) { for (var i = 0; i < n; i++) L.m.push([x + i * 1.5, y + 1.2]); }, bogen: function (x, y, g) { for (var i = 1; i < 5; i++) L.m.push([x + g * i / 5, y + 1.6 + Math.sin(i / 5 * Math.PI) * 2.2]); },
      schiene: function (r) { K.taste(r); L.r.push(r); for (var i = 2, n = Math.max(9, Math.round(r.l / 3.2)); i < n; i++) { var u = i / (n + 1), q = K.punkt(r, u), t = K.richtung(r, u); if (Math.abs(u - 0.5) > 0.06 || r.pkt) L.m.push([q[0] - t[1] * 0.8, q[1] + t[0] * 0.8]); } } };
    b.p({ x: -6, y: 16, w: 2, h: 30, mauer: 1, rand: 1 }); B.boden(b, 15, 0, 0);
    def.teile.forEach(function (t) { t = t.slice(); B[t.shift()].apply(null, [b].concat(t)); });
    B.boden(b, 13, 0, 0); L.ziel = [b.x - 6, b.y]; b.p({ x: b.x, y: b.y + 16, w: 2, h: 30, mauer: 1, rand: 1 });
    if (def.kerne) { /* Kerne auf erreichbarer Höhe über Laternen, Start und Ziel verteilen */ var o = [[8, 0]].concat(L.c, [[L.ziel[0] - 5, L.ziel[1]]]); [0.34, 0.67, 1].forEach(function (f, i) { var q = o[Math.min(o.length - 1, Math.max(i, Math.round(f * (o.length - 1))))] || o[o.length - 1]; L.k.push([q[0] + (i && o.length < 3 ? -2.5 * i : 0), q[1] + 5.7]); }); }
    var tief = 0; L.p.forEach(function (p) { tief = Math.min(tief, p.y); }); L.unten = tief - 11; L.oben = Math.max.apply(null, L.p.filter(function (p) { return !p.mauer; }).map(function (p) { return p.y; })) + 12;
    if (def.boss) L.boss = { x: -16, hp: def.boss.hp, v: def.boss.v, plus: def.boss.plus || 0, art: def.boss.art };
    if (def.wild) { /* Sturm-Modus: Gegner flinker, Endgegner zäher und schneller, Truhenfrist knapper */
      L.wild = 1; L.g.forEach(function (o) { if (o.w) o.v *= 1.3; else if (o.mv && o.mv.per) o.mv.per *= 0.85; });
      if (L.boss) { L.boss.v *= 1.15; L.boss.plus = (L.boss.plus || 0) * 1.3; } if (L.frist) L.frist *= 0.9;
    }
    return K.fertig(L);
  }

  var WELT = [
    { id: 1, name: "Sonnenküste", sub: "Lerne zu fliegen", text: "Als das Licht über der Küste erlosch, blieben nur die Schienen. Wer auf ihnen gleitet, bringt Funke für Funke das Leuchten zurück.", boss: "Die Flutwelle", farbe: "#ff9a5a" },
    { id: 2, name: "Neonstadt", sub: "Nichts bleibt stehen", text: "Die Stadt läuft weiter, obwohl niemand mehr da ist. Lifte fahren, Dächer bröckeln, Tore warten auf jemanden, der sie öffnet.", boss: "Der Abrissbagger", farbe: "#ff4fb0" },
    { id: 3, name: "Kristallhöhle", sub: "Spring im Takt", text: "Tief im Berg schlägt die Musik noch. Die Kristalle folgen ihr: Auf jeden Takt erscheinen die einen und verschwinden die anderen.", boss: "Der Steinwurm", farbe: "#3fe0d0" },
    { id: 4, name: "Sturmhimmel", sub: "Der Schal wird zum Segel", text: "Über den Wolken weht ein Wind, der trägt oder stösst. Halte den Sprung im Fallen, dann trägt dich dein Schal.", boss: "Das Gewitter", farbe: "#ffd84a" },
    { id: 5, name: "Herz der Nacht", sub: "Alles, was du kannst", text: "Hier begann die Dunkelheit. Sie weiss, dass du kommst, und sie holt auf.", boss: "Die Nacht", farbe: "#ff5a3c" },
    { id: 6, name: "Morgenrot", sub: "Für alle, die nicht aufhören wollen", text: "Die Nacht ist vorbei, der Himmel gehört wieder euch. Nur euer eigener Schatten ist noch schneller als ihr.", boss: "Der letzte Schatten", farbe: "#b48cff" }];

  /* [Nummer, Name, Hinweis, Bausteine, Gespräch (P Pico, L Luma), Besonderes] */
  var D = [
    ["1-1", "Erste Schritte", "Laufen und springen. Halte die Taste für hohe Sprünge.", [["graben", 5], ["stufen", 3, 3, 1.4, 4, 1], ["graben", 7, 1], ["check"], ["schiene", 22, 1, 2, { k: 0.5 }], ["krabbler", 1], ["check"], ["stufen", 3, 3.4, 1.6, 4], ["graben", 8], ["schiene", 26, -4, 3]],
      ["P|Es ist so dunkel geworden. Hörst du das auch?", "L|Die Schienen summen noch. Da ist Licht drin!", "P|Dann holen wir es raus. Wer zuerst am Tor ist!"]],
    ["1-2", "Zweimal hoch", "In der Luft noch einmal springen. Auf Dunkelinge kannst du draufspringen.", [["graben", 12], ["krabbler", 2, 1], ["springer", 1], ["stufen", 3, 4, 3, 3.6, 2], ["stachel", 2, 3, 4], ["check"], ["graben", 12, 1], ["schiene", 26, -3, 3], ["krabbler", 3], ["check"], ["stufen", 4, 5, 2.4, 3.4], ["graben", 13], ["stachel", 3, 3, 4]],
      ["L|Da läuft etwas Schwarzes herum.", "P|Dunkelinge. Spring ihnen auf den Kopf, das mögen sie nicht."]],
    ["1-3", "Lichtschiene", "Spring auf die Schiene. Ein Sprung löst dich wieder.", [["schiene", 24, 2, 2, { k: 0.45 }], ["stachel", 1, 4, 3], ["looping", 1, 0], ["check"], ["keller"], ["feder", 7, 1], ["schiene", 28, -2, 4, { mine: 0.62 }], ["krabbler", 2], ["check"], ["looping", 2], ["graben", 11], ["schiene", 32, -5, 2]],
      ["P|Ist das ein Looping?", "L|Das sind drei Loopings.", "P|Bester Tag meines Lebens."]],
    ["1-4", "Funkensprung", "Mit dem Dash schiesst du geradeaus, durch Glas und durch Igel.", [["glas"], ["igel", 2], ["graben", 13], ["stachel", 1, 7, 4, 0], ["check"], ["weit", 1, 1], ["feder", 6], ["schiene", 26, -5, 2, { k: 0.4 }], ["glas"], ["check"], ["schwung", 2, 0], ["igel", 2], ["weit", 1], ["stufen", 3, 5, 2, 3.4], ["schiene", 28, -4, 3, { mine: 0.6 }]],
      ["L|Der da hat Stacheln.", "P|Dann eben mitten durch. Dash!"]],
    ["1-5", "Die Flutwelle", "Lauf! Drei Impulsschienen schlagen sie zurück.", [["graben", 5], ["schiene", 24, 1, 2, { imp: 1 }], ["stachel", 2, 3, 4], ["meteor", 2], ["check"], ["stufen", 2, 3, 1.4, 4, 0], ["krabbler", 2], ["schiene", 24, 0, 3, { imp: 1, k: 0.5 }], ["feder", 5], ["check"], ["meteor", 3], ["graben", 8, 1], ["looping", 1], ["schiene", 26, -2, 2, { imp: 1 }]],
      ["L|Pico? Warum ist das Meer plötzlich hinter uns?", "P|Nicht umdrehen. LAUF!"], { boss: { art: "welle", hp: 3, v: 7.2 } }],

    ["2-1", "Fahrstuhl", "Die Lifte fahren auch ohne dich. Wart auf den richtigen Moment.", [["fahrt", 2, 0, 2.4, 3.4, 0], ["graben", 9], ["fahrt", 2, 2.6, 0, 3.6, 1], ["check"], ["schiene", 24, 3, 2], ["fahrt", 2, 0, 3, 3, 1], ["krabbler", 2], ["check"], ["graben", 12], ["fahrt", 3, 2.4, 0, 3.2], ["feder", 6], ["fahrt", 2, 0, 3, 2.8], ["schiene", 26, -5, 2]],
      ["P|Eine ganze Stadt, und niemand zu Hause.", "L|Die Lifte fahren trotzdem. Irgendwer hat das Licht angelassen."]],
    ["2-2", "Morsche Dächer", "Bröckelnde Platten halten einen halben Atemzug.", [["broesel", 3, 0, 1], ["stachel", 2, 3, 4], ["broesel", 4, 1.1, 2], ["check"], ["schwung", 2, 1], ["broesel", 5, 0, 3], ["keller"], ["schiene", 22, -3, 2], ["check"], ["broesel", 4, -0.8], ["feder", 7], ["igel", 2], ["broesel", 5, 0.8], ["schiene", 28, -4, 3, { flatter: 0.5 }]],
      ["L|Tritt nicht zu fest auf.", "P|Ich wiege nichts. Ich bestehe aus Kapuze."]],
    ["2-3", "Torwächter", "Oben liegt der Schalter, unten das Tor.", [["tor", 4], ["krabbler", 2], ["springer", 2], ["tor", 6.6, 1], ["check"], ["fahrt", 2, 2.4, 0, 3.2], ["graben", 9, 1], ["tor", 6.6], ["zwilling", 28, 2, 2, 0.5], ["check"], ["schwung", 3, 0], ["tor", 6.6], ["feder", 5], ["igel", 2], ["fahrt", 2, 0, 2.6, 3]],
      ["P|Zu. Alles zu.", "L|Schau nach oben. Da blinkt ein Knopf."]],
    ["2-4", "Hochhaus", "Zwischen zwei Wänden kommst du immer höher.", [["kamin", 9], ["schiene", 24, -4, 2, { k: 0.5 }], ["check"], ["kamin", 12, 1], ["broesel", 3, -1, 1], ["feder", 6], ["glas"], ["check"], ["fahrt", 2, 0, 3, 3], ["kamin", 14], ["flatter", 3, -2], ["schiene", 32, -9, 2], ["kamin", 10]],
      ["L|Kein Lift?", "P|Wer braucht einen Lift, wenn es zwei Wände gibt."]],
    ["2-5", "Der Abrissbagger", "Er reisst alles ein, was hinter dir liegt.", [["graben", 8], ["broesel", 2, 0, 1], ["meteor", 2], ["schiene", 24, 1, 2, { imp: 1 }], ["check"], ["stachel", 2, 3, 4, 1], ["krabbler", 2], ["fahrt", 1, 0, 1, 2.4], ["schiene", 26, 0, 3, { imp: 1 }], ["check"], ["meteor", 3], ["broesel", 3, 0], ["looping", 1], ["schiene", 26, -2, 2, { imp: 1, k: 0.5 }]],
      ["P|Der war doch eben noch eine Baustelle.", "L|Jetzt ist er sauer. Und er wirft!"], { boss: { art: "bagger", hp: 3, v: 7.4 } }],

    ["3-1", "Taktgefühl", "Die Kristalle wechseln im Takt der Musik.", [["takt", 3, 0, 1], ["krabbler", 2], ["takt", 4, 1, 2], ["check"], ["schiene", 24, -2, 3, { k: 0.5 }], ["keller"], ["takt", 4, 0], ["check"], ["takt", 5, 0.8], ["flatter", 2, 0], ["feder", 6], ["takt", 5, -0.6], ["looping", 2]],
      ["L|Hörst du den Takt? Die Kristalle hören ihn auch.", "P|Dann tanzen wir hier durch."]],
    ["3-2", "Glasgarten", "Scherben bringen Glück, aber nur mit Schwung.", [["glas", 1], ["weit", 1], ["glas"], ["takt", 3, 0, 1], ["check"], ["weit", 2, 2], ["igel", 3], ["check"], ["takt", 4, 0.9], ["glas"], ["zwilling", 28, 2, 2.4], ["weit", 2], ["stachel", 1, 7, 4]],
      ["P|Darf ich?", "L|Es ist niemand da, der es verbietet.", "P|KLIRR!"]],
    ["3-3", "Tiefer Schacht", "Hinauf an der Wand, hinunter auf der Schiene.", [["kamin", 10, 1], ["schiene", 28, -9, 2, { k: 0.5 }], ["minen", 2], ["check"], ["kamin", 13], ["broesel", 4, -1.2, 2], ["schiene", 24, 0, 3], ["check"], ["schwung", 3, 1], ["takt", 4, 0], ["kamin", 11], ["glas"], ["schiene", 30, -10, 2]],
      ["L|Wie tief geht das hier runter?", "P|Bis die Musik ganz laut ist."]],
    ["3-4", "Echo", "Zwei Schienen übereinander: Unten ist es sicher, oben glänzt es.", [["minen", 2, 1], ["zwilling", 30, 0, 2.6, 0.5, 0.6], ["takt", 4, 0.8], ["check"], ["pendel", 2, 1], ["takt", 5, 0], ["krabbler", 2], ["springer", 1], ["check"], ["pendel", 3], ["takt", 4, 0.8], ["weit", 1], ["looping", 2], ["schiene", 26, -4, 3, { mine: 0.55 }]],
      ["P|Haaallo!", "L|Aaallo! … llo! … lo!", "P|Das warst du, oder?"]],
    ["3-5", "Der Steinwurm", "Er frisst sich durch den Berg. Bleib im Takt.", [["takt", 2, 0, 1], ["schiene", 24, 0, 2, { imp: 1 }], ["meteor", 2], ["glas"], ["check"], ["graben", 11, 1], ["krabbler", 2], ["schiene", 26, 1, 3, { imp: 1 }], ["stachel", 2, 3, 4], ["check"], ["meteor", 3], ["takt", 3, 0], ["zwilling", 26, 0, 2.2], ["schiene", 26, -2, 2, { imp: 1, k: 0.5 }]],
      ["L|Der Boden bewegt sich.", "P|Das ist nicht der Boden."], { boss: { art: "wurm", hp: 3, v: 7.6 } }],

    ["4-1", "Segelschal", "Halte den Sprung im Fallen: Dein Schal trägt dich.", [["segel", 18, 0, 0, 1], ["auf", 12], ["segel", 24, -3, 0], ["check"], ["schiene", 28, -8, 2, { k: 0.4 }], ["segel", 34, 0, 1, 1], ["krabbler", 2], ["check"], ["auf", 14], ["gegen", 18], ["segel", 48, 2, 2], ["schiene", 34, -12, 3]],
      ["P|Mein Schal zieht mich nach oben!", "L|Dann halt dich fest. An dir selbst."]],
    ["4-2", "Rotes Licht", "Die Laser zählen bis zwei.", [["laser", 3, 2.2, 1], ["fahrt", 2, 0, 2.4, 3], ["laser", 4, 2, 2], ["check"], ["gegen", 24, 1], ["segel", 30, 0, 1], ["laser", 3, 1.8], ["check"], ["zwilling", 28, 3, 3], ["laser", 4, 1.9], ["flatter", 3, 2], ["auf", 12], ["laser", 4, 1.8]],
      ["L|Rot heisst warten.", "P|Rot heisst: kurz warten."]],
    ["4-3", "Pendelflug", "Zwischen den Pendeln ist immer eine Lücke.", [["pendel", 3, 1], ["auf", 10], ["pendel", 3, 2], ["check"], ["weit", 2, 1], ["schiene", 30, -6, 3, { mine: 0.6 }], ["minen", 2], ["check"], ["schwung", 4, 1], ["segel", 36, 0, 1], ["igel", 3], ["minen", 3], ["looping", 2]],
      ["P|Links, rechts, links, rechts.", "L|Nicht mitzählen. Mitfliegen."]],
    ["4-4", "Wolkenbruch", "Wo es leuchtet, schlägt es ein.", [["meteor", 3, 1], ["gegen", 20], ["meteor", 4, 2], ["check"], ["auf", 14, 1], ["laser", 3, 2], ["schiene", 26, -8, 2], ["meteor", 3], ["check"], ["segel", 44, 0, 2], ["pendel", 2], ["meteor", 4], ["gegen", 22], ["flatter", 4, 1]],
      ["L|Siehst du die Kreise am Boden?", "P|Hübsch. Was bedeuten d… AAH!"]],
    ["4-5", "Das Gewitter", "Es ist schnell. Du bist schneller.", [["graben", 9], ["meteor", 2, 1], ["schiene", 26, 0, 3, { imp: 1 }], ["check"], ["pendel", 1], ["krabbler", 2], ["auf", 8, 1], ["schiene", 26, -4, 2, { imp: 1 }], ["check"], ["meteor", 3], ["segel", 22, 0, 0], ["looping", 1], ["schiene", 28, 0, 3, { imp: 1, k: 0.5 }]],
      ["P|Es zählt die Sekunden zwischen Blitz und Donner.", "L|Wie viele sind es?", "P|Null."], { boss: { art: "blitz", hp: 3, v: 7.8 } }],

    ["5-1", "Schwarzer Regen", "Alles fällt. Bleib in Bewegung.", [["broesel", 3, 0, 1], ["meteor", 4, 2], ["takt", 4, 0.6], ["check"], ["laser", 3, 1.8], ["fahrt", 3, 2.4, 0, 3, 1], ["meteor", 3], ["keller"], ["igel", 2], ["check"], ["schwung", 3, 0], ["broesel", 4, 1], ["meteor", 4], ["schiene", 28, -4, 3, { mine: 0.6 }], ["takt", 4, 0]],
      ["L|Hier hat es angefangen, oder?", "P|Ja. Und hier hört es auf."]],
    ["5-2", "Uhrwerk", "Lifte, Laser, Lücken: ein einziger Takt.", [["fahrt", 2, 0, 3, 2.8, 0], ["laser", 4, 1.9, 1], ["tor", 6.6], ["check"], ["pendel", 3, 1], ["takt", 5, 0.7], ["weit", 1], ["check"], ["laser", 4, 1.8], ["schwung", 3, 1], ["fahrt", 3, 0, 2.6, 2.6], ["kamin", 12], ["takt", 5, -0.8], ["looping", 3]],
      ["P|Tick.", "L|Tack.", "P|Los!"]],
    ["5-3", "Dein Schatten", "Er läuft genau deinen Weg. Bleib nicht stehen.", [["graben", 9], ["krabbler", 2, 0], ["springer", 2], ["stufen", 3, 4, 2.4, 3.6], ["check"], ["schiene", 26, 0, 3, { k: 0.5 }], ["broesel", 4, 0.5], ["stachel", 2, 3, 4], ["check"], ["segel", 24, -2, 0], ["feder", 6, 1], ["flatter", 3, 0], ["looping", 2], ["graben", 12]],
      ["L|Pico, dreh dich langsam um.", "P|Da steh ich. Nochmal.", "L|Und er sieht nicht freundlich aus."], { schatten: 32 }],
    ["5-4", "Ohne Netz", "Fast kein Boden mehr. Vertrau den Schienen.", [["schiene", 26, 2, 3, { mine: 0.6 }], ["weit", 2, 1], ["broesel", 5, 0, 2], ["check"], ["zwilling", 30, 0, 3.4, 0.5, 0.55], ["gegen", 24], ["pendel", 3], ["segel", 46, 0, 2], ["check"], ["takt", 5, 0.8], ["schiene", 32, 0, 4, { mine: 0.5 }], ["flatter", 4, 0], ["weit", 2], ["schiene", 34, -4, 4]],
      ["P|Siehst du den Boden?", "L|Welchen Boden?"]],
    ["5-5", "Die Nacht", "Vier Impulse, dann ist Morgen.", [["graben", 9], ["schiene", 26, 0, 3, { imp: 1 }], ["meteor", 2, 1], ["check"], ["takt", 2, 0], ["krabbler", 2], ["schiene", 26, 1, 3, { imp: 1 }], ["stachel", 2, 4, 4], ["check"], ["meteor", 3], ["broesel", 3, 0, 1], ["schiene", 28, -2, 3, { imp: 1 }], ["glas"], ["check"], ["weit", 1], ["meteor", 3], ["looping", 2], ["schiene", 30, 0, 4, { imp: 1, k: 0.5 }]],
      ["L|Das ist sie. Die ganze Dunkelheit auf einmal.", "P|Hast du Angst?", "L|Ja. Du?", "P|Ja. Laufen wir trotzdem?", "L|Laufen wir trotzdem."], { boss: { art: "nacht", hp: 4, v: 8 } }],

    ["6-1", "Regenbogenbahn", "Sechs Loopings und kein Halt.", [["looping", 2, 0], ["zwilling", 30, 4, 3, 0.5], ["flatter", 3, 0], ["check"], ["looping", 3], ["schiene", 34, -6, 5, { k: 0.5, mine: 0.62 }], ["weit", 2], ["check"], ["schiene", 30, 5, 4, { flatter: 0.45 }], ["zwilling", 34, -4, 4, 0, 0.4], ["looping", 1], ["segel", 46, 0, 2]],
      ["P|Die Sonne! Schau, die Sonne!", "L|Und ein Regenbogen. Und da oben fahren Schienen darauf."]],
    ["6-2", "Flatterhimmel", "Der Boden ist sehr weit weg. Die Flatterer sind es nicht.", [["flatter", 4, 2, 1], ["segel", 34, 0, 1], ["flatter", 5, -1, 2], ["check"], ["pendel", 3], ["flatter", 4, 3], ["laser", 4, 1.7, 1], ["check"], ["schwung", 5, 2], ["flatter", 6, 0], ["auf", 14], ["segel", 62, -4, 3]],
      ["L|Die Dunkelinge hier oben haben Flügel.", "P|Dann sind es jetzt Trittsteine."]],
    ["6-3", "Taktschatten", "Im Takt bleiben, obwohl dir jemand folgt.", [["takt", 4, 0, 1], ["krabbler", 3], ["takt", 5, 0.8], ["check"], ["broesel", 5, 0.6, 2], ["schiene", 28, -4, 3, { k: 0.5 }], ["stachel", 3, 3, 4], ["check"], ["takt", 6, 0], ["flatter", 3, 1], ["glas"], ["takt", 5, -0.8], ["looping", 2]],
      ["P|Er tanzt sogar besser als ich.", "L|Das ist nicht schwer."], { schatten: 36 }],
    ["6-4", "Die lange Reise", "Von allem etwas. Am Ende das Meer.", [["graben", 13], ["igel", 3, 1], ["kamin", 12], ["fahrt", 3, 0, 3, 2.6], ["check"], ["takt", 5, 0.8, 2], ["glas"], ["weit", 2], ["pendel", 3], ["check"], ["laser", 4, 1.7], ["zwilling", 32, 0, 3, 0.5, 0.6], ["meteor", 4], ["schwung", 3, 0], ["segel", 48, 0, 2], ["check"], ["keller"], ["tor", 6.6], ["broesel", 5, 1], ["minen", 3], ["flatter", 4, 0], ["looping", 3], ["schiene", 40, -12, 4]],
      ["L|Weisst du noch, der erste Graben?", "P|Fünf Meter. Ich hatte solche Angst.", "L|Und heute?", "P|Heute bin ich schneller als meine Angst."]],
    ["6-5", "Der letzte Schatten", "Er kennt jeden deiner Schritte. Fünf Impulse.", [["krabbler", 2], ["schiene", 26, 0, 3, { imp: 1 }], ["takt", 3, 0, 1], ["meteor", 3], ["check"], ["flatter", 2, 0], ["schiene", 26, 1, 3, { imp: 1 }], ["igel", 2], ["check"], ["broesel", 3, 0], ["looping", 2], ["schiene", 28, -2, 3, { imp: 1, k: 0.5 }], ["meteor", 4], ["check"], ["weit", 1, 1], ["schiene", 28, 0, 4, { imp: 1 }], ["segel", 24, 0, 0], ["check"], ["takt", 4, 0], ["meteor", 3], ["schiene", 32, 0, 4, { imp: 1 }]],
      ["P|Du bist die ganze Zeit hinter mir hergelaufen.", "L|Vielleicht will er nur ans Licht. Wie wir.", "P|Dann komm mit. Wenn du kannst!"], { boss: { art: "schatten", hp: 5, v: 8.2 } }]];
  /* Musiklevel: ein Buchstabe je Takt (siehe TAKTE in konzert.js), 32 Takte = A A B A */
  var MUSIK = [
    ["1-6", "Heimweg am Meer", "Du läufst von selbst. Spring im Takt, die Funken spielen die Melodie.", "aaba abaj baca dabj fafb facj bada dbea", ["L|Hörst du? Die Funken klingen!", "P|Wenn wir sie im Takt erwischen, spielen wir das ganze Lied."]],
    ["2-6", "Niemand zu Hause", "Ein Konzert für eine leere Stadt.", "baeb dcaj ebfd dbcj fdfe huej kbgd cefb", ["P|Für wen spielen wir eigentlich?", "L|Für die Lifte. Die haben sonst nichts."]],
    ["3-6", "Der Berg zählt mit", "Der Berg schlägt den Takt.", "ddcb kegj cdfe hgbj ufpd fecj gdhk eifb", ["L|Eins, zwei, drei …", "P|… vier! Der Berg war schneller."]],
    ["4-6", "Schal im Wind", "Nicht der Wind entscheidet. Der Takt.", "gcfe dpbj kgie hofj gifp dkcj wchg fiqb", ["P|Ich hab ein Orchester im Kopf.", "L|Das ist der Donner. Er spielt mit."]],
    ["5-6", "Sie holt auf", "Schneller, lauter, dunkler.", "mdkc hpgj ntbi cfqj ipuc mnkj gtih kqfe", ["L|Die Nacht hat auch ein Lied.", "P|Es ist zu gut. Das nehmen wir ihr weg."]],
    ["6-6", "Der erste Morgen", "Das letzte Lied. Für alle, die ihr befreit habt.", "bcfg pdkj itmc ufhj gipk ncfj mqti cgfb", ["L|Alle Glimmer sind da. Schau, sie warten auf uns.", "P|Dann spielen wir ihnen den Morgen."]]];
  /* Truhenjagd: die Truhe rennt voraus, nach frist Sekunden ist sie weg */
  var TRUHE = [
    ["1-7", "Haltet die Truhe!", "Sie hat Beine. Und nur wenig Geduld.", [["graben", 7], ["schiene", 28, 2, 2, { k: 0.5 }], ["krabbler", 2], ["looping", 1], ["check"], ["schwung", 2, 0, 0], ["stufen", 3, 3.4, 1.4, 4], ["feder", 6], ["schiene", 30, -5, 3], ["graben", 9, 1]], ["P|Die Truhe hat gerade gewinkt.", "L|Truhen winken nicht.", "P|Die schon. Hinterher!"], 27],
    ["2-7", "Dieb über den Dächern", "Über Dächer, unter Lampions hindurch.", [["broesel", 3, 0, 1], ["glas"], ["schwung", 2, 0, 1], ["zwilling", 28, 1, 2], ["check"], ["igel", 2], ["weit", 1], ["flatter", 3, 0], ["schiene", 30, -3, 3, { k: 0.5 }], ["broesel", 4, 0.8], ["looping", 1]], ["L|Sie klettert die Fassade hoch!", "P|Mit diesen kurzen Beinchen? Respekt."], 30],
    ["3-7", "Das Grollen unter Tage", "Die Truhe kennt eine Abkürzung.", [["looping", 2, 0], ["kamin", 9], ["schwung", 3, 0, 1], ["schiene", 28, -7, 3], ["check"], ["glas"], ["krabbler", 3], ["zwilling", 28, 0, 2, 0.5], ["weit", 2], ["feder", 7], ["schiene", 30, -8, 2]], ["P|Da vorne klimpert es.", "L|Und hinter uns grollt es. Schneller!"], 34],
    ["4-7", "Truhe im Aufwind", "Sie hat einen Fallschirm. Du hast einen Schal.", [["segel", 24, 0, 0, 1], ["auf", 12], ["schwung", 3, 0, 1], ["segel", 36, -3, 1], ["check"], ["flatter", 4, 2], ["schiene", 32, -9, 3], ["igel", 2], ["weit", 2, 1], ["segel", 44, 0, 2]], ["L|Sie fliegt. Die Truhe fliegt.", "P|Natürlich fliegt sie. Warum auch nicht."], 35],
    ["5-7", "Gold brennt nicht", "Heisser Boden, flinke Truhe.", [["broesel", 4, 0.5, 1], ["schwung", 3, 0], ["stachel", 2, 4, 4], ["looping", 2, 1], ["check"], ["takt", 4, 0.6], ["glas"], ["schiene", 32, 0, 4, { k: 0.45, mine: 0.62 }], ["igel", 3], ["weit", 2], ["schwung", 3, 1], ["schiene", 30, -4, 3]], ["P|Wer hat denn hier eine Schatztruhe verloren?", "L|Niemand. Sie hat sich selbst verloren."], 40],
    ["6-7", "Die letzte Truhe", "Sie will gar nicht weg. Sie will spielen.", [["looping", 3, 0], ["schwung", 5, 2, 2], ["zwilling", 32, 0, 3, 0, 0.5], ["check"], ["flatter", 5, 0], ["schiene", 34, 4, 5, { mine: 0.4 }], ["weit", 3, 1], ["glas"], ["segel", 46, 0, 2], ["schwung", 4, 0], ["looping", 2], ["schiene", 38, -10, 4]], ["L|Ich glaube, sie mag uns.", "P|Dann sollten wir sie nicht warten lassen."], 56]];
  TRUHE.forEach(function (m) { D.push([m[0], m[1], m[2], m[3], m[4], { truhe: 1, frist: m[5] }]); });
  MUSIK.forEach(function (m) { D.push([m[0], m[1], m[2], [], m[4], { tanz: m[3], lied: "welt" + m[0][0] }]); });
  D.sort(function (a, b) { return a[0] < b[0] ? -1 : 1; });
  var LEVEL = D.map(function (d) { var o = { id: d[0], welt: +d[0][0], name: d[1], ziel: d[2], teile: d[3], rede: d[4] || [], boss: null }; for (var k in d[5]) o[k] = d[5][k]; return o; });

  /* ---------- Bausteine mit drei Stufen für Tageslauf, Nachtjagd und Baukasten: [Zeichen, Name, leicht, mittel, schwer] ---------- */
  var SATZ = [
    ["a", "Graben", ["graben", 7], ["graben", 11], ["graben", 13]],
    ["b", "Treppe", ["stufen", 3, 3, 1.4, 4], ["stufen", 4, 4.4, 2.2, 3.6], ["stufen", 5, 5, 2.6, 3.2]],
    ["c", "Stacheln", ["stachel", 1, 3, 3], ["stachel", 2, 4, 4], ["stachel", 3, 5, 4]],
    ["d", "Feder", ["feder", 5], ["feder", 7], ["feder", 9]],
    ["e", "Schiene", ["schiene", 22, 1, 2], ["schiene", 28, -3, 3, { mine: 0.6 }], ["schiene", 34, 0, 5, { mine: 0.5 }]],
    ["f", "Looping", ["looping", 1], ["looping", 2], ["looping", 3]],
    ["g", "Doppelschiene", ["zwilling", 26, 1, 2], ["zwilling", 30, 0, 2.6, 0, 0.6], ["zwilling", 32, 3, 3.4, 0, 0.5]],
    ["h", "Lift", ["fahrt", 1, 0, 2, 3.4], ["fahrt", 2, 2.4, 0, 3.2], ["fahrt", 3, 0, 3, 2.6]],
    ["i", "Bröckelplatten", ["broesel", 3, 0], ["broesel", 4, 0.9], ["broesel", 5, 1.1]],
    ["j", "Taktkristalle", ["takt", 3, 0], ["takt", 4, 0.8], ["takt", 5, 0.9]],
    ["k", "Kamin", ["kamin", 8], ["kamin", 11], ["kamin", 14]],
    ["l", "Glaswand", ["glas"], ["glas"], ["glas"]],
    ["m", "Dash-Kugeln", ["weit", 1], ["weit", 2], ["weit", 3]],
    ["n", "Laser", ["laser", 2, 2.4], ["laser", 3, 2], ["laser", 4, 1.7]],
    ["o", "Aufwind", ["auf", 9], ["auf", 12], ["auf", 16]],
    ["p", "Gegenwind", ["gegen", 14], ["gegen", 20], ["gegen", 26]],
    ["q", "Segelflug", ["segel", 18, -2, 0], ["segel", 34, 0, 1], ["segel", 46, 0, 2]],
    ["r", "Minenkreis", ["minen", 1], ["minen", 2], ["minen", 3]],
    ["s", "Pendel", ["pendel", 1], ["pendel", 2], ["pendel", 4]],
    ["t", "Schalter und Tor", ["tor", 4], ["tor", 6.6], ["tor", 6.6]],
    ["u", "Einschläge", ["meteor", 2], ["meteor", 3], ["meteor", 5]],
    ["v", "Dunkelinge", ["krabbler", 1], ["krabbler", 2], ["krabbler", 4]],
    ["w", "Igel", ["igel", 1], ["igel", 2], ["igel", 3]],
    ["y", "Lichtringe", ["schwung", 1, 0], ["schwung", 2, 0], ["schwung", 4, 1]],
    ["z", "Geheime Kammer", ["keller"], ["keller"], ["keller"]],
    ["x", "Flattersteg", ["flatter", 2, 0], ["flatter", 3, 1], ["flatter", 5, 0]]];
  var SBUCH = {}; SATZ.forEach(function (s) { SBUCH[s[0]] = s; });
  function wuerfel(n) { var s = (n >>> 0) || 1; return function () { s = Math.imul(s ^ s >>> 15, 2246822519) + 0x6D2B79F5 | 0; var t = Math.imul(s ^ s >>> 13, 3266489917); return ((t ^ t >>> 16) >>> 0) / 4294967296; }; }
  function keim(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return h >>> 0; }
  /* Bauplan "a1f2c3" -> Bausteine; nach je drei Teilen eine Laterne, dazu drei Lichtkerne gleichmässig verteilt */
  function ausPlan(plan, ohneCheck) { var t = [], n = 0; for (var i = 0; i + 1 < plan.length; i += 2) { var s = SBUCH[plan[i]], g = +plan[i + 1]; if (!s || !(g >= 1 && g <= 3)) continue; if (!ohneCheck && n && n % 3 === 0) t.push(["check"]); t.push(s[1 + g]); n++; } return t; }
  function gueltig(plan) { return typeof plan === "string" && /^([a-z][1-3]){3,18}$/.test(plan); }
  function streue(r, n, stufe) { /* n Bausteine ohne direkte Wiederholung */ var p = "", vor = ""; while (n--) { var s; do s = SATZ[Math.floor(r() * SATZ.length)]; while (s[0] === vor || vor && "do".indexOf(vor) >= 0 && "do".indexOf(s[0]) >= 0); vor = s[0]; p += s[0] + stufe(n, r); } return p; }
  function mitKernen(def) { /* Kerne auf hohen, erreichbaren Punkten: über den Laternen und vor dem Ziel */ def.kerne = 1; return def; }
  function tag(datum) { var r = wuerfel(keim("neonjump" + datum)), w = 1 + Math.floor(r() * 6), plan = streue(r, 9, function (n) { return n > 5 ? 1 + (r() < 0.5 ? 1 : 0) : 2 + (r() < 0.35 ? 1 : 0); }); return mitKernen({ id: "tag", welt: w, name: "Tageslauf", ziel: "Heute für alle dieselbe Strecke.", teile: ausPlan(plan), plan: plan, rede: [], boss: null, gleiten: true }); }
  function jagd(n) { var r = wuerfel(n), plan = streue(r, 70, function (i) { var q = (70 - i) / 26; return Math.max(1, Math.min(3, 1 + Math.floor(q * (0.5 + r() * 0.7)))); }); return { id: "jagd", welt: 5, name: "Nachtjagd", ziel: "Die Nacht holt auf. Wie weit kommst du?", teile: ausPlan(plan, true), plan: plan, rede: [], boss: { art: "nacht", hp: 999, v: 6.4, plus: 0.0022 }, gleiten: true }; }
  function eigen(plan, welt) { return { id: "bau", welt: Math.max(1, Math.min(6, welt | 0 || 1)), name: "Eigene Strecke", ziel: "Aus dem Baukasten.", teile: ausPlan(plan), plan: plan, rede: [], boss: null, gleiten: true, kerne: 1 }; }
  return { WELT: WELT, LEVEL: LEVEL, SATZ: SATZ, baue: baue, B: B, tag: tag, jagd: jagd, eigen: eigen, ausPlan: ausPlan, gueltig: gueltig, wuerfel: wuerfel, keim: keim };
});
