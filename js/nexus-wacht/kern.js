/* Nexus-Wacht · Kampagne: alle Regeln ohne Grafik. 60 Schritte je Sekunde. Spiel, Testspieler und Online-Raum benutzen dieselben.
   Ebene x (rechts), y (nach unten im Bild), Masse in Metern. Karten bestehen aus Feldern von 2 m. */
(function (root, f) { if (typeof module === "object" && module.exports) module.exports = f(); else root.WachtKern = f(); })(typeof window === "object" ? window : globalThis, function () {
  "use strict";
  var R = {}, M = Math, DT = 1 / 60, PI2 = M.PI * 2, F = 2; R.DT = DT; R.FELD = F;
  function klemm(x, a, b) { return x < a ? a : x > b ? b : x; } function weit(a, b) { return M.hypot(a.x - b.x, a.y - b.y); }
  function drehe(a, b, r) { var d = (b - a) % PI2; if (d > M.PI) d -= PI2; if (d < -M.PI) d += PI2; return a + klemm(d, -r, r); } function winkel(a) { a %= PI2; return a > M.PI ? a - PI2 : a < -M.PI ? a + PI2 : a; }
  R.winkel = winkel; R.klemm = klemm;
  /* v2 (Muse): Schwierigkeit. Stufe 3 = «Alptraum», Stufen 0-2 unverändert. Wellen-Skalierung gilt für alle Stufen. */
  R.STUFEN = ["Leicht", "Normal", "Schwer", "Alptraum"]; R.HART = [0.72, 1, 1.35, 1.8]; R.WUCHT = [0.62, 1, 1.3, 1.55];
  R.PAUSE = 7; R.LUECKE = 4; R.TEAMFENSTER = 3; /* Sekunden: Wellenpause / Leerlauf in der Wellenmitte (vorher 10 / 11) */
  R.wellenSkala = function (w) { w = M.max(1, w | 0); var u = w - 1; return { hp: 1 + 0.05 * u, tempo: M.min(1.2, 1 + 0.015 * u), elite: w >= 5 ? M.min(0.2, 0.04 * (w - 4)) : 0 }; };
  /* Rand-Pfeil für den eigenen Helden: null, solange er im mittleren Bildbereich ist, sonst Winkel + Randpunkt (Bildschirmkoordinaten) */
  R.heldPfeil = function (px, py, W, H) { if (px > 40 && py > 60 && px < W - 40 && py < H - 40) return null; var a = M.atan2(py - H / 2, px - W / 2), k = M.min((W / 2 - 46) / M.abs(M.cos(a) || 1e-6), (H / 2 - 74) / M.abs(M.sin(a) || 1e-6)); return { w: a, x: W / 2 + M.cos(a) * k, y: H / 2 + M.sin(a) * k }; };
  /* Puls für den Held-Marker: 0..1, Periode 1,6 s */
  R.markerPuls = function (t) { return 0.5 + 0.5 * M.sin(t * PI2 / 1.6); };

  /* ---------- Zahlen ---------- */
  /* Gegner: Leben, Tempo, Radius, Schaden je Schlag, Lohn (Schrott), Erfahrung */
  R.GEGNER = {
    l: { name: "Läufer", hp: 22, v: 2.7, r: 0.45, d: 6, s: 2, e: 1 }, f: { name: "Flitzer", hp: 15, v: 5.3, r: 0.4, d: 7, s: 2, e: 1, jagt: 1 },
    b: { name: "Brocken", hp: 190, v: 1.55, r: 0.95, d: 24, s: 9, e: 5, schwer: 1 }, w: { name: "Werfer", hp: 34, v: 2.3, r: 0.5, d: 9, s: 4, e: 2, fern: 9 },
    s: { name: "Schildling", hp: 70, v: 2.1, r: 0.62, d: 10, s: 5, e: 3, schild: 1 }, k: { name: "Knaller", hp: 26, v: 3.4, r: 0.5, d: 40, s: 3, e: 2, knall: 2.7 },
    h: { name: "Hüpfer", hp: 38, v: 3.3, r: 0.5, d: 9, s: 3, e: 2, huepft: 1 }, v: { name: "Schwirrer", hp: 24, v: 3.7, r: 0.42, d: 7, s: 3, e: 2, fliegt: 1 },
    m: { name: "Mutter", hp: 120, v: 1.8, r: 0.85, d: 14, s: 6, e: 3, teilt: 4 }, z: { name: "Heiler", hp: 55, v: 2.1, r: 0.55, d: 4, s: 6, e: 3, heilt: 1 }
  };
  /* Waffen: Schaden, Schüsse je Sekunde, Tempo, Reichweite, Zahl, Streuung, Durchschlag, Radius der Wirkung */
  R.WAFFEN = {
    funke: { name: "Funkenwerfer", satz: "Schnell und verlässlich.", d: 11.5, r: 5.2, v: 25, w: 11.5, n: 1, st: 0.05, p: 1 }, streuer: { name: "Streuer", satz: "Stark aus der Nähe.", d: 9, r: 1.8, v: 23, w: 8.2, n: 6, st: 0.55, p: 1, stoss: 5 },
    bogen: { name: "Lichtbogen", satz: "Ein Pfeil, der durch alle fliegt.", d: 31, r: 1.45, v: 34, w: 15, n: 1, st: 0, p: 4 }, blitz: { name: "Blitzstab", satz: "Springt von Gegner zu Gegner.", d: 13, r: 2.7, v: 0, w: 9.5, n: 1, st: 0, p: 0, kette: 3 },
    wirbel: { name: "Wirbelscheibe", satz: "Fliegt hin und zurück.", d: 15, r: 1.5, v: 17, w: 9, n: 1, st: 0.2, p: 99, zurueck: 1 }, knaller: { name: "Knallrohr", satz: "Langsam, aber es kracht.", d: 30, r: 1.02, v: 15, w: 12.5, n: 1, st: 0, p: 0, knall: 2.5 }
  };
  /* Türme: Kosten je Stufe, Reichweite, Schaden, Schüsse je Sekunde */
  R.TUERME = {
    bolzen: { name: "Bolzenturm", satz: "Schiesst schnell auf einen Gegner.", k: [40, 45, 75], w: [9, 10, 11.5], d: [10, 17, 27], r: [2.4, 2.9, 3.6], hp: 160 }, frost: { name: "Frostturm", satz: "Bremst alle ringsum.", k: [45, 50, 80], w: [6, 6.8, 7.8], d: [3, 6, 11], r: [1.1, 1.3, 1.6], hp: 180, brems: [0.42, 0.52, 0.62] },
    moerser: { name: "Mörser", satz: "Trifft ganze Gruppen, aber nichts in der Luft.", k: [65, 70, 110], w: [13, 14, 15.5], d: [30, 52, 85], r: [0.5, 0.58, 0.7], hp: 170, knall: [2.3, 2.6, 3.1] }, blitz: { name: "Blitzturm", satz: "Der Funke springt weiter.", k: [70, 80, 120], w: [8, 9, 10], d: [16, 27, 42], r: [1.05, 1.25, 1.5], hp: 150, kette: [3, 4, 6] },
    sonne: { name: "Sonnenturm", satz: "Heilt und macht euch stärker.", k: [55, 60, 90], w: [6.5, 7.5, 9], d: [3, 5, 8], r: [1, 1, 1], hp: 200, plus: [0.15, 0.25, 0.4] },
    lanze: { name: "Lanzenturm", satz: "Fern, langsam, trifft hart. Auch in der Luft.", k: [80, 90, 140], w: [16, 17.5, 19], d: [55, 95, 150], r: [0.45, 0.5, 0.55], hp: 140 }
  };
  R.TURMLISTE = ["bolzen", "frost", "moerser", "blitz", "sonne", "lanze"];
  /* Helden: gleiche Grundwerte, jeder mit eigener Kraft */
  R.HELDEN = [{ name: "Pico", kraft: "Feuerring", satz: "Eine Flammenwelle rund um Pico.", l: 22 }, { name: "Luma", kraft: "Zeitblase", satz: "Darin laufen alle Gegner langsam.", l: 24 }, { name: "Bo", kraft: "Schutzkuppel", satz: "Hält Geschosse ab und heilt.", l: 26 }, { name: "Ria", kraft: "Sternensprung", satz: "Springt hoch und schlägt alles nieder.", l: 20 }];
  /* Karten beim Stufenaufstieg: höchste Stufe, Name, Text */
  R.KARTEN = {
    schaden: [5, "Mehr Wumms", "Dein Schaden steigt um 20 %"], tempo: [5, "Schneller Finger", "Du schiesst 15 % schneller"], zahl: [3, "Doppelt hält besser", "Ein Geschoss mehr"], durch: [3, "Durchschlag", "Schüsse treffen einen Gegner mehr"], weite: [3, "Adlerauge", "15 % mehr Reichweite"],
    leben: [4, "Dickes Fell", "25 Leben mehr und Heilung"], schuh: [3, "Flinke Sohlen", "Du läufst 8 % schneller"], magnet: [2, "Magnet", "Du ziehst Beute von weiter her an"], klingen: [4, "Kreisklingen", "Eine Klinge mehr kreist um dich"], brand: [3, "Brandsatz", "Treffer brennen nach"], frost: [3, "Raureif", "Treffer bremsen Gegner"],
    funkel: [3, "Überspringen", "Jeder vierte Treffer wird zum Blitz"], glueck: [3, "Glückstreffer", "Mehr Treffer mit dreifachem Schaden"], turm: [4, "Baumeister", "Alle Türme machen 20 % mehr Schaden"], turmt: [3, "Öl im Getriebe", "Alle Türme schiessen 15 % schneller"], kraft: [3, "Volle Ladung", "Deine Kraft lädt 25 % schneller"], rolle: [2, "Rollschuhe", "Ausweichen lädt 25 % schneller"], stern: [3, "Letzter Gruss", "Besiegte Gegner platzen"], kern: [3, "Reaktorschild", "Der Reaktor bekommt einen Schild"]
  };

  /* ---------- Karte lesen ---------- */
  /* # Fels, ~ Wasser oder Lava, = Weg, R Reaktor, r zweiter Reaktor, B Bauplatz, T Barrikade, 1-4 Tore, N Nest, Z Zelle, X Deko-Fels */
  R.karte = function (text, spiegel, def) {
    var z = text.map(function (t) { return spiegel ? t.split("").reverse().join("") : t; }), b = z[0].length, h = z.length, K = { z: z, b: b, h: h, w: b * F, t: h * F, fest: new Uint8Array(b * h), plaetze: [], tore: {}, nester: [], zellen: [], barr: [], kerne: [], fels: [], wasser: [], wege: [] }, x, y, c;
    def = def || {};
    for (y = 0; y < h; y++) for (x = 0; x < b; x++) { c = z[y][x]; var o = { x: (x + 0.5) * F, y: (y + 0.5) * F, fx: x, fy: y }, i = y * b + x; if (c === "#" || c === "X") { K.fest[i] = 1; K.fels.push(o); } else if (c === "~") { K.fest[i] = 2; K.wasser.push(o); } else if (c === "B") { K.fest[i] = 3; K.plaetze.push(o); } else if (c === "=") K.wege.push(o); else if (c === "R") K.kerne.unshift(o); else if (c === "r") { if (def.doppel) K.kerne.push(o); else { K.fest[i] = 3; K.plaetze.push(o); } } else if (/[1-4]/.test(c)) K.tore[c] = o; else if (c === "N") K.nester.push(o); else if (c === "Z") K.zellen.push(o); else if (c === "T") K.barr.push(o); }
    K.festAn = function (px, py) { var a = M.floor(px / F), q = M.floor(py / F); return a < 0 || q < 0 || a >= b || q >= h ? 1 : K.fest[q * b + a]; };
    /* Wegfeld auf 1 m: Abstand zum Ziel, mit Aufschlag nah am Fels */
    var n1 = b * F, n2 = h * F, enge = new Float32Array(n1 * n2); K.n1 = n1; K.n2 = n2;
    for (y = 0; y < n2; y++) for (x = 0; x < n1; x++) { var e = 0; for (var u = -1; u <= 1; u++) for (var v = -1; v <= 1; v++) if (K.festAn(x + 0.5 + u, y + 0.5 + v)) e = 1; enge[y * n1 + x] = K.festAn(x + 0.5, y + 0.5) ? -1 : e ? 2.6 : 1; }
    K.enge = enge; K.feld = function (ziele, alt) {
      var D = alt || new Float32Array(n1 * n2), topf = [], q, i, j, k; D.fill(1e6); for (i = 0; i < 520; i++) topf.push([]); ziele.forEach(function (p) { i = M.floor(p.y) * n1 + M.floor(p.x); if (D[i] > 0) { D[i] = 0; topf[0].push(i); } });
      for (q = 0; q < topf.length; q++) { var l = topf[q]; for (k = 0; k < l.length; k++) { i = l[k]; if (M.floor(D[i]) !== q) continue; var x0 = i % n1, y0 = i / n1 | 0; for (j = 0; j < 8; j++) { var dx = NX[j], dy = NY[j], x1 = x0 + dx, y1 = y0 + dy; if (x1 < 0 || y1 < 0 || x1 >= n1 || y1 >= n2) continue; var m = y1 * n1 + x1; if (enge[m] < 0) continue; if (dx && dy && (enge[y0 * n1 + x1] < 0 || enge[y1 * n1 + x0] < 0)) continue; var d = D[i] + (dx && dy ? 1.414 : 1) * enge[m]; if (d < D[m] - 0.001) { D[m] = d; var t = M.floor(d); if (t < topf.length) topf[t].push(m); } } } }
      return D;
    };
    return K;
  };
  var NX = [1, -1, 0, 0, 1, 1, -1, -1], NY = [0, 0, 1, -1, 1, -1, 1, -1];
  /* Richtung zum Ziel: bester Nachbar aus 16 Feldern, weich gemittelt */
  function richtung(K, D, x, y, o) {
    var i = klemm(M.floor(x), 0, K.n1 - 1), j = klemm(M.floor(y), 0, K.n2 - 1), h = D[j * K.n1 + i], sx = 0, sy = 0, k; if (h >= 1e6) h = 1e5;
    for (k = 0; k < 8; k++) { var a = i + NX[k], b = j + NY[k]; if (a < 0 || b < 0 || a >= K.n1 || b >= K.n2) continue; var d = D[b * K.n1 + a]; if (d >= h) continue; if (NX[k] && NY[k] && (K.enge[j * K.n1 + a] < 0 || K.enge[b * K.n1 + i] < 0)) continue; var w = (h - d) * (h - d), ex = a + 0.5 - x, ey = b + 0.5 - y, l = M.hypot(ex, ey) || 1; sx += ex / l * w; sy += ey / l * w; }
    var q = M.hypot(sx, sy); o[0] = q ? sx / q : 0; o[1] = q ? sy / q : 0; return h;
  }
  R.richtung = richtung;

  /* ---------- Neuer Einsatz ---------- */
  /* def: Einsatz aus einsaetze.js. o: {helden: [{art, waffe, plus: {…}}], stufe 0..3 (3 = Alptraum, v2), saat} */
  R.neu = function (def, o) {
    var K = R.karte(def.karte, def.spiegel, { doppel: def.art === "doppel" }), z = { def: def, K: K, t: 0, n: 0, art: def.art, stufe: o.stufe === undefined ? 1 : o.stufe, saat: (o.saat || 7) >>> 0, ev: [], helden: [], gegner: [], schuesse: [], boese: [], gefahr: [], beute: [], tuerme: [], barr: [], kerne: [], nester: [], zellen: [], zonen: [], pings: [], wunsch: null, teamN: 0, teamWer: -1, teamT: -9, nr: 1, welle: 0, wellen: def.wellen, pause: 7, ruf: [], schrott: def.schrott || 90, xp: 0, rang: 1, tot: 0, serie: 0, serieT: 0, serieMax: 0, gebaut: 0, turmtot: 0, ende: null, wagen: null, chef: null, geholt: 0, brauch: def.brauch || 0, turmart: def.tuerme || R.TURMLISTE, dT: 0 };
    z.eile = def.eile || (K.b >= 27 ? 1.1 : 1); /* v2.1: grosse Karten – die Wege sind länger, dafür laufen die Gegner etwas schneller */
    var p = o.helden.length; z.leute = p; z.hart = R.HART[z.stufe] * (1 + 0.62 * (p - 1)); z.wucht = R.WUCHT[z.stufe];
    var kernHp = (def.kern || 420) * 2; K.kerne.forEach(function (q, i) { z.kerne.push({ i: i, x: q.x, y: q.y, r: 1.5, hp: kernHp, max: kernHp, schild: 0, ruhe: 0, puls: 4 }); });
    if (def.art === "geleit") { var tor = K.tore[def.start || "1"], D = K.feld([z.kerne[0]]), weg = [[tor.x, tor.y]], x = tor.x, y = tor.y, q = [0, 0]; for (var i = 0; i < 900; i++) { if (M.hypot(x - z.kerne[0].x, y - z.kerne[0].y) < 3) break; richtung(K, D, x, y, q); x += q[0] * 0.25; y += q[1] * 0.25; if (i % 4 === 3) weg.push([x, y]); } var lang = 0; weg.forEach(function (a, i) { if (i) lang += M.hypot(a[0] - weg[i - 1][0], a[1] - weg[i - 1][1]); a[2] = lang; }); z.wagen = { x: tor.x, y: tor.y, r: 1.25, hp: kernHp, max: kernHp, puls: 4, s: 0, lang: lang, weg: weg, v: 0, h: 0, schild: 0, ruhe: 0, wagen: 1 }; z.start = weg[M.min(weg.length - 1, 3)]; }
    K.plaetze.forEach(function (q, i) { z.tuerme.push({ i: i, x: q.x, y: q.y, r: 1, art: "", st: 0, hp: 0, max: 1, lade: 0, h: 0, gelegt: 0 }); });
    if (def.tor !== 0) K.barr.forEach(function (q, i) { z.barr.push({ i: i, x: q.x, y: q.y, r: 1.05, hp: 140, max: 140 }); });
    if (def.art === "nester") K.nester.slice(0, def.brauch).forEach(function (q, i) { z.nester.push({ i: i, nr: 9000 + i, x: q.x, y: q.y, r: 1.2, hp: def.nest || 420, max: (def.nest || 420) * z.hart, lade: 3 + i * 1.5, nest: 1 }); }); z.nester.forEach(function (q) { q.hp = q.max; });
    if (def.art === "zellen") neueZelle(z);
    o.helden.forEach(function (h, i) { z.helden.push(held(z, h, i, p)); }); z.feld = K.feld(ziele(z)); z.feldT = 0; if (def.art === "chef") chef(z, def.welt); return z;
  };
  function ziele(z) { return z.wagen ? [z.wagen] : z.kerne.filter(function (k) { return k.hp > 0; }); }
  function held(z, h, i, p) {
    var k = z.wagen ? { x: z.start[0], y: z.start[1] } : z.kerne[0], w = i / p * PI2 + 0.8, plus = h.plus || {}, W = R.WAFFEN[h.waffe] || R.WAFFEN.funke, max = 100 + 10 * (plus.leben || 0), q = { i: i, art: h.art || 0, waffe: R.WAFFEN[h.waffe] ? h.waffe : "funke", W: W, x: k.x + M.cos(w) * 2.6, y: k.y + M.sin(w) * 2.6, vx: 0, vy: 0, h: 0, z: 0, hp: max, max: max, r: 0.45, lade: 0, roll: 0, rollK: 0, rx: 0, ry: 0, unver: 1, kraft: 0.35, sprung: 0, um: 0, rette: 0, k: {}, wahl: null, offen: 0, plus: plus, treffer: 0, zelle: 0, dreh: 0, zahl: { tot: 0, um: 0, schuss: 0, schaden: 0, kraft: 0 }, ruhe: 9 };
    Object.keys(R.KARTEN).forEach(function (n) { q.k[n] = 0; }); return q;
  }
  R.zufall = zuf; function zuf(z) { z.saat = (M.imul(z.saat, 1664525) + 1013904223) >>> 0; return z.saat / 4294967296; }
  function ev(z, a, o) { o = o || {}; o.a = a; z.ev.push(o); return o; } R.ev = ev;
  function neueZelle(z) { var frei = z.K.zellen.filter(function (q) { return !z.zellen.some(function (c) { return c.x === q.x && c.y === q.y; }); }); if (!frei.length) return; var q = frei[M.floor(zuf(z) * frei.length)]; z.zellen.push({ nr: z.nr++, x: q.x, y: q.y, wer: -1 }); ev(z, "zelleda", { x: q.x, y: q.y }); }

  /* ---------- Coop: Ping und Bau-Wunsch (v2) ---------- */
  /* Marke setzen: Gegner in 6 m um den Punkt machen sie zur Gefahr-Marke. Abklingzeit 1,2 s je Held. */
  R.ping = function (z, i, x, y) { var h = z.helden[i]; if (!h || z.ende) return null; if (h.pingT && z.t < h.pingT) return null; h.pingT = z.t + 1.2; x = klemm(x, 1, z.K.w - 1); y = klemm(y, 1, z.K.t - 1); var art = "hier"; for (var j = 0; j < z.gegner.length; j++) if (z.gegner[j].hp > 0 && M.hypot(z.gegner[j].x - x, z.gegner[j].y - y) < 6) { art = "gefahr"; break; } var q = { i: i, x: x, y: y, art: art, t: z.t }; z.pings.push(q); ev(z, "ping", q); return q; };
  /* Bau-Wunsch: ein Held markiert Turmart + Platz, ein anderer (oder er selbst) baut ihn. still=1: ohne Event (Netz-Empfang). */
  R.wunsch = function (z, i, platz, art, still) { var t = z.tuerme[platz], h = z.helden[i]; if (!t || t.art || !h || z.turmart.indexOf(art) < 0) return false; z.wunsch = { i: i, platz: platz, art: art, t: z.t, x: t.x, y: t.y }; if (!still) ev(z, "wunsch", z.wunsch); return true; };
  /* ---------- Gegner ---------- */
  R.gegner = function (z, t, x, y, o) {
    var G = R.GEGNER[t], elite = o && o.elite, g = { nr: z.nr++, t: t, G: G, x: x, y: y, vx: 0, vy: 0, h: 0, r: G.r * (elite ? 1.45 : 1), hp: 1, max: 1, lade: 0.4 + zuf(z) * 0.6, brems: 0, bremsT: 0, brand: 0, brandT: 0, stoss: 0, sx: 0, sy: 0, elite: !!elite, an: 0, z: 0, hop: 0, tick: M.floor(zuf(z) * 12), schlaf: 0, wut: 0, letzter: -1 };
    var ws = R.wellenSkala(z.welle); g.welleHp = ws.hp; g.welleV = ws.tempo; g.max = g.hp = G.hp * z.hart * (z.def.dick || 1) * (elite ? 4.5 : 1) * (o && o.klein ? 0.7 : 1) * ws.hp; z.gegner.push(g); ev(z, "da", { nr: g.nr, t: t, x: x, y: y, elite: g.elite, tor: o && o.tor }); return g;
  };
  /* Schaden an einem Gegner, Nest oder Endgegner. wer: Nummer des Helden, -2 Turm, -1 sonst */
  R.treffe = function (z, g, d, wer, o) {
    if (g.hp <= 0 || g.unter) return 0; o = o || {}; if (wer >= 0 && z.helden[wer].fern && !o.netz) return 0; /* fremde Schüsse rechnet das andere Gerät */
    if (z.gast) { if (wer >= 0) { z.meld(g, d, wer, o); ev(z, "treffer", { nr: g.nr, x: g.x, y: g.y, d: d, krit: o.krit, wer: wer, r: g.r }); } return d; }
    if (g.G && g.G.schild && o.w !== undefined && !o.durch && M.abs(winkel(o.w + M.PI - g.h)) < 1.05) { d *= 0.18; if (!(g.klirr > z.t)) { g.klirr = z.t + 0.15; ev(z, "schildab", { x: g.x, y: g.y, nr: g.nr }); } }
    if (g.chef) { d *= g.chef.weich > 0 ? 2.2 : g.chef.panzer ? 0.12 : 1; } var h = wer >= 0 ? z.helden[wer] : null; g.hp -= d; g.letzter = wer; if (h) h.zahl.schaden += d;
    if (o.stoss && !g.nest && !g.chef && !(g.G && g.G.schwer)) { g.sx += M.cos(o.w) * o.stoss; g.sy += M.sin(o.w) * o.stoss; } if (o.brems && !g.nest) { g.brems = M.max(g.brems, g.chef ? o.brems * 0.35 : o.brems); g.bremsT = o.bremsT || 1.2; } if (o.brand) { g.brand = M.max(g.brand, o.brand); g.brandT = 2.4; }
    ev(z, "treffer", { nr: g.nr, x: g.x, y: g.y, d: d, krit: o.krit, wer: wer, r: g.r }); if (g.hp <= 0) stirb(z, g, wer); return d;
  };
  function stirb(z, g, wer) {
    g.hp = 0; if (g.chef) { z.gefahr = []; z.boese = []; ev(z, "cheftot", { x: g.x, y: g.y }); z.gegner.slice().forEach(function (q) { if (q !== g && q.hp > 0) stirb(z, q, -1); }); return; }
    if (g.nest) { ev(z, "nesttot", { x: g.x, y: g.y, i: g.i }); z.geholt++; for (var i = 0; i < 5; i++) beute(z, g.x + zuf(z) * 3 - 1.5, g.y + zuf(z) * 3 - 1.5, 6, 3); if (z.nester.every(function (n) { return n.hp <= 0; })) z.nesterT = z.t; return; }
    if (g.py) { ev(z, "saeule", { x: g.x, y: g.y }); return; }
    z.tot++; z.serie++; z.serieT = 2.6; if (z.serie > z.serieMax) z.serieMax = z.serie; if (wer === -2) z.turmtot++;
    /* v2 Coop: Team-Combo – zwei verschiedene Helden besiegen Gegner innert R.TEAMFENSTER (3 s) und 14 m: Zähler + Schrott-Bonus, Event «team» */
    if (wer >= 0) { if (z.teamWer >= 0 && z.teamWer !== wer && z.t - z.teamT <= R.TEAMFENSTER && M.hypot(g.x - (z.teamX || 0), g.y - (z.teamY || 0)) <= 14) { z.teamN++; z.schrott += z.teamN * 2; ev(z, "team", { n: z.teamN, x: g.x, y: g.y, wer: wer }); } else z.teamN = 1; z.teamWer = wer; z.teamT = z.t; z.teamX = g.x; z.teamY = g.y; } var h = wer >= 0 ? z.helden[wer] : null, G = g.G; if (h) { h.zahl.tot++; h.kraft = M.min(1, h.kraft + (g.elite ? 0.12 : 0.016) * (1 + 0.25 * h.k.kraft)); }
    ev(z, "tot", { nr: g.nr, t: g.t, x: g.x, y: g.y, wer: wer, elite: g.elite, serie: z.serie }); if (!z.ohneBeute) beute(z, g.x, g.y, G.s * (g.elite ? 5 : 1), G.e * (g.elite ? 6 : 1)); if (g.elite || zuf(z) < 0.012) z.beute.push({ nr: z.nr++, x: g.x + 0.6, y: g.y, a: "herz", t: 0 });
    if (G.teilt) for (i = 0; i < G.teilt; i++) { var w = i / G.teilt * PI2, k = R.gegner(z, "l", g.x + M.cos(w) * 0.8, g.y + M.sin(w) * 0.8, { klein: 1 }); k.sx = M.cos(w) * 6; k.sy = M.sin(w) * 6; k.r *= 0.8; }
    if (G.knall) knall(z, g.x, g.y, G.knall, 45 * z.hart, -1); if (h && h.k.stern && zuf(z) < 0.35) knall(z, g.x, g.y, 1.7 + 0.25 * h.k.stern, 10 + 9 * h.k.stern, wer, { netz: 1 });
  }
  function beute(z, x, y, s, e) { var n = z.beute; for (var i = n.length - 1; i >= 0 && i > n.length - 40; i--) { var b = n[i]; if (b.a === "s" && M.abs(b.x - x) < 1.1 && M.abs(b.y - y) < 1.1) { b.s += s; b.e += e; return; } } n.push({ nr: z.nr++, x: x, y: y, a: "s", s: s, e: e, t: 0 }); }
  /* Knall trifft Gegner ringsum */
  function knall(z, x, y, r, d, wer, o) { ev(z, "knall", { x: x, y: y, r: r, wer: wer, netz: o && o.netz ? 1 : 0 }); nah(z, x, y, r + 1, function (g) { var e = M.hypot(g.x - x, g.y - y) - g.r; if (e < r && !(g.G && g.G.fliegt && o && o.boden)) R.treffe(z, g, d * (1 - 0.45 * klemm(e / r, 0, 1)), wer, { w: M.atan2(g.y - y, g.x - x), stoss: 4, durch: 1, brems: o && o.brems, netz: o && o.netz }); }); } R.knall = knall;
  /* Nachbarn über ein grobes Raster */
  function raster(z) { var G = z.ras = z.ras || new Map(); G.clear(); z.gegner.forEach(function (g) { if (g.hp <= 0) return; var k = (g.y / 3 | 0) * 64 + (g.x / 3 | 0), l = G.get(k); if (l) l.push(g); else G.set(k, [g]); }); }
  function nah(z, x, y, r, f) { var a, b, i, l, x0 = M.max(0, (x - r) / 3 | 0), x1 = (x + r) / 3 | 0, y0 = M.max(0, (y - r) / 3 | 0), y1 = (y + r) / 3 | 0; for (b = y0; b <= y1; b++) for (a = x0; a <= x1; a++) { l = z.ras.get(b * 64 + a); if (l) for (i = 0; i < l.length; i++) if (l[i].hp > 0) f(l[i]); } z.nester.forEach(function (n) { if (n.hp > 0) f(n); }); if (z.chef && z.chef.hp > 0) f(z.chef); if (z.pylone) z.pylone.forEach(function (n) { if (n.hp > 0) f(n); }); } R.nah = nah;
  function naechster(z, x, y, w, o) { var b = null, d = w; o = o || {}; nah(z, x, y, w, function (g) { if (g.unter || o.boden && g.G && g.G.fliegt || o.nicht && o.nicht.indexOf(g) >= 0) return; var e = M.hypot(g.x - x, g.y - y) - g.r + (g.nest ? 1.5 : 0); if (o.kern && g.dist !== undefined) e = e * 0.25 + g.dist * 0.12; if (M.hypot(g.x - x, g.y - y) - g.r < w && e < d && (!o.sicht || sicht(z, o.sicht, g))) { d = e; b = g; } }); return b; } R.naechster = naechster;
  function sicht(z, a, b, zu) { var n = M.ceil(M.hypot(b.x - a.x, b.y - a.y) / 0.8), i; for (i = 1; i < n; i++) { var f = z.K.festAn(a.x + (b.x - a.x) * i / n, a.y + (b.y - a.y) * i / n); if (f === 1 || zu && f) return false; } return true; } R.sicht = sicht;
  /* gegen Fels, Wasser und Bauplätze schieben */
  function schiebe(K, o, r, luft) { var x0 = M.floor((o.x - r) / F), x1 = M.floor((o.x + r) / F), y0 = M.floor((o.y - r) / F), y1 = M.floor((o.y + r) / F), a, b, stoss = false; if (!luft) for (b = y0; b <= y1; b++) for (a = x0; a <= x1; a++) { var f = a < 0 || b < 0 || a >= K.b || b >= K.h ? 1 : K.fest[b * K.b + a]; if (!f) continue; var nx = klemm(o.x, a * F, a * F + F), ny = klemm(o.y, b * F, b * F + F), dx = o.x - nx, dy = o.y - ny, d = M.hypot(dx, dy); if (d >= r) continue; if (d < 1e-6) { var l = o.x - a * F, re = a * F + F - o.x, ob = o.y - b * F, un = b * F + F - o.y, m = M.min(l, re, ob, un); if (m === l) o.x = a * F - r; else if (m === re) o.x = a * F + F + r; else if (m === ob) o.y = b * F - r; else o.y = b * F + F + r; } else { o.x = nx + dx / d * r; o.y = ny + dy / d * r; } stoss = true; } if (o.x < r) { o.x = r; stoss = true; } if (o.y < r) { o.y = r; stoss = true; } if (o.x > K.w - r) { o.x = K.w - r; stoss = true; } if (o.y > K.t - r) { o.y = K.t - r; stoss = true; } return stoss; } R.schiebe = schiebe;

  /* ---------- Schaden an der eigenen Seite ---------- */
  R.schild = function (z, n) { ziele(z).forEach(function (b) { b.schildMax = (b.schildMax || 0) + n; b.schild = b.schildMax; }); };
  R.schadeHeld = function (z, h, d, w) {
    if (h.fern && z.biss && h.hp > 0 && !z.ende) { z.biss(h, d, w); return true; } if (h.hp <= 0 || h.unver > 0 || h.roll > 0 || h.fern || h.sprung > 0 || z.ende) return false; if (z.zonen.some(function (q) { return q.a === "kuppel" && M.hypot(q.x - h.x, q.y - h.y) < q.r; })) d *= 0.35;
    d *= z.wucht; h.hp -= d; h.unver = 0.34; h.ruhe = 0; h.treffer++; ev(z, "autsch", { i: h.i, x: h.x, y: h.y, d: d, w: w }); if (h.hp <= 0) { h.hp = 0; h.um = z.leute > 1 ? 14 : 5; h.rette = 0; h.zahl.um++; h.vx = h.vy = 0; if (h.zelle) { h.zelle = 0; z.zellen.forEach(function (c) { if (c.wer === h.i) { c.wer = -1; c.x = h.x; c.y = h.y; } }); } ev(z, "um", { i: h.i, x: h.x, y: h.y }); } return true;
  };
  function schadeBau(z, b, d) { if (b.hp <= 0) return; d *= z.wucht; if (b.schild > 0) { var s = M.min(b.schild, d); b.schild -= s; d -= s; } b.hp -= d; b.ruhe = 0; var art = b.wagen ? "wagen" : b.kern !== undefined || b.r === 1.5 ? "kern" : b.art ? "turm" : "barr"; ev(z, "bauautsch", { was: art, i: b.i, x: b.x, y: b.y, d: d }); if (b.hp <= 0) { b.hp = 0; ev(z, "bauweg", { was: art, i: b.i, x: b.x, y: b.y }); if (art === "turm") { b.art = ""; b.st = 0; } if (art === "kern" || art === "wagen") verloren(z, b); } }
  function verloren(z, b) { if (z.ende) return; z.ende = { sieg: false, t: z.t, x: b.x, y: b.y }; ev(z, "verloren", { x: b.x, y: b.y }); }
  function gewonnen(z) { if (z.ende) return; z.ende = { sieg: true, t: z.t }; ev(z, "gewonnen"); z.gegner.slice().forEach(function (g) { if (g.hp > 0) stirb(z, g, -1); }); }
  R.rest = function (z) { if (z.wagen) return z.wagen.hp / z.wagen.max; return M.min.apply(null, z.kerne.map(function (k) { return k.hp / k.max; })); };

  /* ---------- Stufe und Karten ---------- */
  R.braucht = function (r) { return 8 + r * 5 + (r > 7 ? (r - 7) * 6 : 0); };
  function mische(z, h) { var l = Object.keys(R.KARTEN).filter(function (n) { return h.k[n] < R.KARTEN[n][0] && !(n === "durch" && (h.W.kette || h.W.knall || h.W.zurueck)); }), a = []; while (a.length < 3 && l.length) a.push(l.splice(M.floor(zuf(z) * l.length), 1)[0]); return a.length ? a : null; }
  R.waehle = function (z, h, n) { if (!h.wahl || !h.wahl[n]) return false; var k = h.wahl[n]; h.k[k]++; h.wahl = null; h.offen--; ev(z, "karte", { i: h.i, k: k, x: h.x, y: h.y }); if (k === "leben") { h.max += 25; h.hp = M.min(h.max, h.hp + 60); } if (k === "kern") R.schild(z, 60); if (h.offen > 0) h.wahl = mische(z, h); return true; };

  /* ---------- Bauen ---------- */
  R.platzBei = function (z, h) { var b = null, d = 3.3; z.tuerme.forEach(function (t) { var e = weit(t, h); if (e < d) { d = e; b = t; } }); return b; };
  R.preis = function (z, t, art, h) { var T = R.TUERME[t.art || art]; if (!T || t.st >= 3) return 0; return M.round(T.k[t.st] * (1 - 0.05 * ((h && h.plus.bau) || 0))); };
  R.baue = function (z, i, art, wer) { var t = z.tuerme[i], h = z.helden[wer]; if (!t || z.ende) return false; if (t.art && t.art !== art && art) return false; if (!t.art && z.turmart.indexOf(art) < 0) return false; var p = R.preis(z, t, art, h); if (!p || z.schrott < p) { if (p) ev(z, "arm", { i: wer }); return false; } if (z.gast) { z.bau(i, art, wer); return true; } z.schrott -= p; t.gelegt += p; if (z.wunsch && z.wunsch.platz === i && z.wunsch.art === art) { if (wer !== z.wunsch.i) ev(z, "wunschok", { i: z.wunsch.i, von: wer, x: t.x, y: t.y }); z.wunsch = null; } var neu = !t.art; if (neu) { t.art = art; z.gebaut++; t.lade = 0.3; } t.st++; t.max = R.TUERME[t.art].hp * (1 + 0.5 * (t.st - 1)); t.hp = t.max; ev(z, neu ? "gebaut" : "ausgebaut", { i: i, art: t.art, st: t.st, x: t.x, y: t.y, wer: wer }); return true; };
  R.verkaufe = function (z, i, wer) { var t = z.tuerme[i]; if (!t || !t.art) return false; if (z.gast) { z.bau(i, "", wer); return true; } z.schrott += M.round(t.gelegt * 0.7); t.gelegt = 0; ev(z, "verkauft", { i: i, x: t.x, y: t.y }); t.art = ""; t.st = 0; t.hp = 0; return true; };

  /* ---------- Held ---------- */
  /* e: {x, y Lauf, zx, zy Zielen, d Ausweichen, k Kraft, s Schiessen von Hand} */
  function lauf(z, h, e) {
    var dt = DT, k = h.k; h.unver = M.max(0, h.unver - dt); h.ruhe += dt; if (h.hp <= 0) {
      if (h.fern) return; h.um -= dt; if (z.leute > 1) { var hilf = z.helden.some(function (a) { return a !== h && a.hp > 0 && weit(a, h) < 2.2; }); h.rette = klemm(h.rette + (hilf ? dt / 1.8 : -dt), 0, 1); if (h.rette >= 1) auf(z, h, 0.6); } if (h.hp <= 0 && h.um <= 0) { var b = z.wagen || z.kerne.filter(function (q) { return q.hp > 0; })[0]; if (b) { h.x = b.x + 2.4; h.y = b.y + 1; } auf(z, h, 1); } return;
    }
    var l = M.hypot(e.x, e.y), v = 6.6 * (1 + 0.08 * k.schuh + 0.02 * (h.plus.schuh || 0)) * (h.zelle ? 0.76 : 1) * (h.matsch > z.t ? 0.62 : 1); if (l > 1) { e.x /= l; e.y /= l; l = 1; }
    if (h.sprung > 0) { h.sprung -= dt; h.z = 4.4 * M.sin(M.PI * klemm(1 - h.sprung / 0.75, 0, 1)); h.x += h.sx * dt; h.y += h.sy * dt; if (h.sprung <= 0) { h.z = 0; h.unver = 0.5; var r = 4.6; ev(z, "aufschlag", { i: h.i, x: h.x, y: h.y, r: r }); if (!h.fern) nah(z, h.x, h.y, r + 1, function (g) { var d = weit(g, h) - g.r; if (d < r) R.treffe(z, g, kraftD(h, 95), h.i, { w: M.atan2(g.y - h.y, g.x - h.x), stoss: 14, durch: 1, brems: 0.85, bremsT: 1.8 }); }); } schiebe(z.K, h, h.r, h.sprung > 0); return; }
    if (h.roll > 0) { h.roll -= dt; h.vx = h.rx * 17; h.vy = h.ry * 17; h.x += h.vx * dt; h.y += h.vy * dt; if (h.roll <= 0) { h.vx = h.rx * v; h.vy = h.ry * v; } }
    else { var be = l > 0.1 ? 60 : 48, tx = e.x * v, ty = e.y * v, dx = tx - h.vx, dy = ty - h.vy, d = M.hypot(dx, dy), m = M.min(1, be * dt / (d || 1)); h.vx += dx * m; h.vy += dy * m; h.x += h.vx * dt; h.y += h.vy * dt; }
    h.rollK = M.max(0, h.rollK - dt); if (e.d && !h.dAlt && h.roll <= 0 && h.rollK <= 0) { var a = l > 0.2 ? M.atan2(e.y, e.x) : h.h; h.rx = M.cos(a); h.ry = M.sin(a); h.roll = 0.24; h.rollK = 1.5 * (1 - 0.25 * k.rolle); ev(z, "rolle", { i: h.i, x: h.x, y: h.y, w: a }); } h.dAlt = e.d;
    schiebe(z.K, h, h.r); [z.kerne, z.barr, z.wagen ? [z.wagen] : [], z.nester].forEach(function (q) { q.forEach(function (b) { if (b.hp <= 0 && !(b.r === 1.5)) return; var dx = h.x - b.x, dy = h.y - b.y, d = M.hypot(dx, dy), r = b.r * 0.86 + h.r; if (d < r && d > 1e-4) { h.x = b.x + dx / d * r; h.y = b.y + dy / d * r; } }); }); if (h.fern) return;
    if (h.hp < h.max && h.ruhe > 5) h.hp = M.min(h.max, h.hp + dt * 5);
    /* schiessen: von selbst auf den nächsten, oder von Hand in die gezielte Richtung */
    var W = h.W, wt = W.w * (1 + 0.15 * k.weite), hand = M.hypot(e.zx || 0, e.zy || 0) > 0.3, ziel = null, sonne = 1; z.tuerme.forEach(function (t) { if (t.art === "sonne" && weit(t, h) < R.TUERME.sonne.w[t.st - 1]) sonne = M.max(sonne, 1 + R.TUERME.sonne.plus[t.st - 1]); }); h.sonne = sonne; h.lade -= dt;
    if (!hand) { if (h.ziel && (h.ziel.hp <= 0 || h.ziel.unter || weit(h.ziel, h) - h.ziel.r > wt)) h.ziel = null; if (z.n % 6 === h.i % 6 || !h.ziel) { ziel = naechster(z, h.x, h.y, wt, { sicht: h }) || naechster(z, h.x, h.y, wt); h.ziel = ziel; } ziel = h.ziel; }
    var wz = hand ? M.atan2(e.zy, e.zx) : ziel ? vorhalt(h, ziel, W.v) : l > 0.15 ? M.atan2(h.vy, h.vx) : h.h; h.h = drehe(h.h, wz, dt * (ziel || hand ? 26 : 12)); h.zielt = !!(ziel || hand);
    if ((ziel || hand) && h.lade <= 0 && h.roll <= 0 && M.abs(winkel(wz - h.h)) < 0.35) { h.lade = 1 / (W.r * (1 + 0.15 * k.tempo) * (1 + 0.03 * (h.plus.tempo || 0))); schiesse(z, h, wz, sonne, wt, ziel); }
    /* Kreisklingen */
    if (k.klingen) { h.dreh += dt * 3.1; for (var i = 0; i < k.klingen; i++) { var w = h.dreh + i / k.klingen * PI2, kx = h.x + M.cos(w) * 2.5, ky = h.y + M.sin(w) * 2.5; nah(z, kx, ky, 1.4, function (g) { if (M.hypot(g.x - kx, g.y - ky) < g.r + 0.45 && !(g.kl > z.t)) { g.kl = z.t + 0.35; R.treffe(z, g, 13 * (1 + 0.2 * k.schaden), h.i, { w: M.atan2(g.y - h.y, g.x - h.x), stoss: 3, durch: 1 }); } }); } }
    /* Kraft */
    h.kraft = M.min(1, h.kraft + dt / (R.HELDEN[h.art].l * 1.9) * (1 + 0.25 * k.kraft + 0.06 * (h.plus.kraft || 0))); if (e.k && !h.kAlt && h.kraft >= 1) kraft(z, h, e); h.kAlt = e.k;
  }
  function kraftD(h, d) { return d * (1 + 0.12 * h.k.schaden + 0.08 * (h.plus.kraft || 0)); }
  function auf(z, h, teil) { h.hp = h.max * teil; h.um = 0; h.rette = 0; h.unver = 2.2; ev(z, "auf", { i: h.i, x: h.x, y: h.y }); }
  function vorhalt(h, g, v) { if (!v) return M.atan2(g.y - h.y, g.x - h.x); var t = M.hypot(g.x - h.x, g.y - h.y) / v * 0.8; return M.atan2(g.y + (g.vy || 0) * t - h.y, g.x + (g.vx || 0) * t - h.x); }
  function wert(z, h, sonne) { return h.W.d * (1 + 0.2 * h.k.schaden) * (1 + 0.04 * (h.plus.schaden || 0)) * sonne; }
  function schiesse(z, h, w, sonne, wt, ziel) {
    var W = h.W, n = W.n + h.k.zahl * (W.n > 3 ? 2 : 1), i, d = wert(z, h, sonne) * (h.k.zahl && W.n < 3 ? 1 - 0.09 * h.k.zahl : 1); h.zahl.schuss++; h.schussT = z.t; ev(z, "schuss", { i: h.i, x: h.x, y: h.y, w: w, art: h.waffe });
    if (W.kette) { for (i = 0; i < 1 + h.k.zahl; i++) { var a = i ? naechster(z, h.x, h.y, wt, { nicht: getroffen }) : ziel || naechster(z, h.x + M.cos(w) * 4, h.y + M.sin(w) * 4, 5), getroffen = i ? getroffen : []; if (a) { getroffen.push(a); kette(z, h, a, d, h.i, W.kette + h.k.durch); } } return; }
    for (i = 0; i < n; i++) { var st = n > 1 ? (i / (n - 1) - 0.5) * M.max(W.st, 0.16 * (n - 1)) : (zuf(z) - 0.5) * W.st, q = w + st; z.schuesse.push({ nr: z.nr++, a: h.waffe, x: h.x + M.cos(q) * 0.6, y: h.y + M.sin(q) * 0.6, vx: M.cos(q) * W.v, vy: M.sin(q) * W.v, w: q, d: d, t: 0, max: wt / W.v, p: W.p + (W.zurueck ? 0 : h.k.durch), wer: h.i, hat: [], knall: W.knall ? W.knall * (1 + 0.1 * h.k.weite) : 0, zurueck: W.zurueck, stoss: W.stoss || 1.6 }); }
  }
  function kette(z, von, g, d, wer, n, o) { var x = von.x, y = von.y, hat = [], pkt = [[x, y]]; while (g && n-- > 0) { hat.push(g); pkt.push([g.x, g.y]); var w = M.atan2(g.y - y, g.x - x); x = g.x; y = g.y; treffer(z, g, d, wer, w, o); d *= 0.82; g = naechster(z, x, y, 4.6, { nicht: hat }); } ev(z, "blitz", { p: pkt, wer: wer }); }
  /* Treffer eines Helden mit allen Karten */
  function treffer(z, g, d, wer, w, o) { var h = wer >= 0 ? z.helden[wer] : null, q = { w: w, stoss: o && o.stoss || 1.2, durch: o && o.durch }; if (h) { var k = h.k; if (zuf(z) < 0.05 + 0.08 * k.glueck + 0.015 * (h.plus.glueck || 0)) { d *= 3; q.krit = 1; } if (k.brand) q.brand = 5 * k.brand; if (k.frost) { q.brems = 0.16 + 0.12 * k.frost; q.bremsT = 1.3; } R.treffe(z, g, d, wer, q); if (k.funkel && !(o && o.blitz)) { h.fz = (h.fz || 0) + 1; if (h.fz % 4 === 0) kette(z, g, naechster(z, g.x, g.y, 4.6, { nicht: [g] }), 7 + 6 * k.funkel, wer, 1 + k.funkel, { blitz: 1, durch: 1 }); } } else R.treffe(z, g, d, wer, q); }
  function kraft(z, h, e) {
    h.kraft = 0; h.zahl.kraft++; var a = h.art, q = ev(z, "kraft", { i: h.i, art: a, x: h.x, y: h.y });
    if (a === 0) z.zonen.push({ nr: z.nr++, a: "feuer", x: h.x, y: h.y, r: 0.5, t: 0, d: 0.55, max: 6.6, wer: h.i, dmg: kraftD(h, 75), hat: [] });
    if (a === 1) z.zonen.push({ nr: z.nr++, a: "zeit", x: h.x, y: h.y, r: 6.8, t: 0, d: 5 + 0.3 * (h.plus.kraft || 0), wer: h.i, dmg: kraftD(h, 9) });
    if (a === 2) z.zonen.push({ nr: z.nr++, a: "kuppel", x: h.x, y: h.y, r: 4.8, t: 0, d: 7 + 0.3 * (h.plus.kraft || 0), wer: h.i, dmg: kraftD(h, 14) });
    if (a === 3) { var g = naechster(z, h.x, h.y, 9), l = M.hypot(e.x, e.y), w = l > 0.2 ? M.atan2(e.y, e.x) : g ? M.atan2(g.y - h.y, g.x - h.x) : h.h, d = l > 0.2 ? 6 : g ? M.min(7, weit(g, h)) : 0; h.sprung = 0.75; h.sx = M.cos(w) * d / 0.75; h.sy = M.sin(w) * d / 0.75; q.sx = h.sx; q.sy = h.sy; }
  }
  R.kraftZone = kraft; R.schuss = function (z, h, w) { schiesse(z, h, w, h.sonne || 1, h.W.w * (1 + 0.15 * h.k.weite), null); };

  /* ---------- Schritt: Gegner ---------- */
  var o2 = [0, 0];
  function geh(z, g) {
    var G = g.G, dt = DT, K = z.K, i; g.an += dt; if (g.bremsT > 0) { g.bremsT -= dt; if (g.bremsT <= 0) g.brems = 0; } if (g.brandT > 0) { g.brandT -= dt; g.brandZ = (g.brandZ || 0) + dt; if (g.brandZ > 0.4) { g.brandZ = 0; R.treffe(z, g, g.brand, g.letzter >= 0 ? g.letzter : -1, { durch: 1, netz: 1 }); if (g.hp <= 0) return; } }
    var zeit = 1 - g.brems; z.zonen.forEach(function (q) { if (q.a === "zeit" && M.hypot(q.x - g.x, q.y - g.y) < q.r) zeit = M.min(zeit, 0.26); }); if (g.schlaf > 0) { g.schlaf -= dt; zeit = 0; }
    var ziel = null, dz = 1e9, bau = z.wagen || null; if (!z.wagen) { var kd = 1e9; z.kerne.forEach(function (k) { var d = weit(k, g); if (k.hp > 0 && d < kd) { kd = d; bau = k; } }); } if (!bau) return;
    /* wen greift er an? Helden in der Nähe, sonst den Reaktor */
    var sehn = G.jagt ? 60 : G.fern ? G.fern : 4.2; z.helden.forEach(function (h) { if (h.hp <= 0) return; var d = weit(h, g); if (d < sehn && d < dz) { dz = d; ziel = h; } }); if (G.knall && !G.jagt || G.schwer) ziel = null; var v = G.v * (g.welleV || 1) * zeit * (g.elite ? 0.82 : 1) * (g.wut > z.t ? 1.35 : 1) * (z.eile || 1), vx = 0, vy = 0;
    var gerade = G.fliegt || G.huepft, db = weit(bau, g) - bau.r - g.r; g.lade -= dt * zeit;
    if (G.fern && (ziel || db < G.fern - 1 || g.turmziel)) { /* Werfer: Abstand halten und schiessen */
      var t = ziel || bau, dt2 = weit(t, g); if (dt2 < G.fern && (sicht(z, g, t) || t === bau)) { g.h = drehe(g.h, M.atan2(t.y - g.y, t.x - g.x), dt * 8); if (dt2 < 4.5 && ziel) { vx = -M.cos(g.h) * v * 0.7; vy = -M.sin(g.h) * v * 0.7; } if (g.lade <= 0) { g.lade = 2.3; ev(z, "wirft", { nr: g.nr, x: g.x, y: g.y, w: g.h }); R.kugel(z, g.x, g.y, g.h, 8.5, G.d, 0.28, g.nr); } } else { richtung(K, z.feld, g.x, g.y, o2); vx = o2[0] * v; vy = o2[1] * v; }
    } else {
      if (ziel && !G.jagt && !G.fliegt && !G.huepft && z.n % 10 === g.tick % 10) g.zu = !sicht(z, g, ziel, 1); if (ziel && !G.jagt && g.zu) ziel = null; if (ziel && G.jagt && !sicht(z, g, ziel, 1)) { if (!z.jfeld) { z.jfeld = K.feld(z.helden.filter(function (h) { return h.hp > 0; })); z.jfeldT = z.t; } g.dist = richtung(K, z.jfeld, g.x, g.y, o2); vx = o2[0]; vy = o2[1]; } else if (ziel) { vx = (ziel.x - g.x) / (dz || 1); vy = (ziel.y - g.y) / (dz || 1); } else if (gerade) { var q = M.hypot(bau.x - g.x, bau.y - g.y) || 1; vx = (bau.x - g.x) / q; vy = (bau.y - g.y) / q; } else { g.dist = richtung(K, z.feld, g.x, g.y, o2); vx = o2[0]; vy = o2[1]; }
      if (g.G.fliegt) { vx += M.sin(z.t * 2.2 + g.nr) * 0.4 * -vy; vy += M.sin(z.t * 2.2 + g.nr) * 0.4 * vx; } vx *= v; vy *= v; if (G.huepft) { g.hop -= dt * zeit; if (g.hop <= -0.55) { g.hop = 0.62; ev(z, "hopp", { nr: g.nr }); } if (g.hop > 0) { g.z = M.sin((0.62 - g.hop) / 0.62 * M.PI) * 1.7; vx *= 1.75; vy *= 1.75; } else { g.z = 0; vx = vy = 0; } }
      /* zuschlagen: Held, Reaktor, Barrikade, Turm */
      var opfer = null, art = ""; if (ziel && dz < g.r + 0.45 + 0.35) { opfer = ziel; art = "held"; } else if (db < 0.35) { opfer = bau; art = "bau"; } else if (!gerade) { for (i = 0; i < z.barr.length; i++) if (z.barr[i].hp > 0 && weit(z.barr[i], g) < z.barr[i].r + g.r + 0.3) { opfer = z.barr[i]; art = "bau"; } if (!opfer && (G.schwer || g.elite || G.knall)) for (i = 0; i < z.tuerme.length; i++) if (z.tuerme[i].art && weit(z.tuerme[i], g) < 1.25 + g.r) { opfer = z.tuerme[i]; art = "bau"; } }
      if (opfer) { if (art === "bau") { vx = vy = 0; } g.h = drehe(g.h, M.atan2(opfer.y - g.y, opfer.x - g.x), dt * 10); if (G.knall && art === "bau") { g.hp = 0; ev(z, "knall", { x: g.x, y: g.y, r: G.knall, boese: 1 }); ev(z, "tot", { nr: g.nr, t: g.t, x: g.x, y: g.y, wer: -1 }); schadeBau(z, opfer, G.d); z.helden.forEach(function (h) { if (weit(h, g) < G.knall) R.schadeHeld(z, h, 18, 0); }); return; } if (g.lade <= 0) { g.lade = G.schwer ? 1.5 : 0.95; g.hieb = z.t; ev(z, "hieb", { nr: g.nr, x: g.x, y: g.y }); var sd = G.d * (g.elite ? 1.8 : 1); if (art === "held") R.schadeHeld(z, opfer, sd, g.h); else schadeBau(z, opfer, G.schwer ? sd : sd * 0.55); } } else if (vx || vy) g.h = drehe(g.h, M.atan2(vy, vx), dt * 7);
    }
    if (G.heilt) { g.heil = (g.heil || 0) + dt * zeit; if (g.heil > 2.6) { g.heil = 0; var ja = 0; nah(z, g.x, g.y, 4.2, function (a) { if (a !== g && !a.nest && a.hp < a.max && weit(a, g) < 4.2) { a.hp = M.min(a.max, a.hp + a.max * (a.chef ? 0.004 : 0.22)); ja = 1; } }); if (ja) ev(z, "heil", { x: g.x, y: g.y, r: 4.2 }); } }
    /* Abstand untereinander */
    if (z.n % 2 === g.nr % 2) { var ax = 0, ay = 0; nah(z, g.x, g.y, g.r + 0.6, function (a) { if (a === g || a.chef) return; var dx = g.x - a.x, dy = g.y - a.y, d = M.hypot(dx, dy) || 0.01, r = (g.r + a.r) * 0.95; if (d < r) { ax += dx / d * (r - d); ay += dy / d * (r - d); } }); g.ax = klemm(ax * 5, -3, 3); g.ay = klemm(ay * 5, -3, 3); }
    g.vx = vx; g.vy = vy; g.x += (vx + (g.ax || 0) + g.sx) * dt; g.y += (vy + (g.ay || 0) + g.sy) * dt; g.sx *= 0.87; g.sy *= 0.87; schiebe(K, g, M.min(g.r, 0.9), gerade || g.an > 100);
    if (!gerade) for (i = 0; i < z.barr.length; i++) { var b = z.barr[i]; if (b.hp > 0) { var bx = g.x - b.x, by = g.y - b.y, bd = M.hypot(bx, by), br = b.r + g.r * 0.9; if (bd < br && bd > 0.01) { g.x = b.x + bx / bd * br; g.y = b.y + by / bd * br; } } }
  }
  /* Geschoss der Gegner */
  R.kugel = function (z, x, y, w, v, d, r, von, o) { var q = { nr: z.nr++, x: x, y: y, vx: M.cos(w) * v, vy: M.sin(w) * v, d: d, r: r || 0.3, t: 0, max: o && o.max || 3.2, art: o && o.art || "k", bieg: o && o.bieg || 0 }; z.boese.push(q); return q; };
  /* Angekündigte Gefahr: kreis, linie, ring, strahl. t zählt herunter bis zum Schlag */
  R.gefahr = function (z, a, o) { o.a = a; o.nr = z.nr++; o.t = 0; o.vor = o.vor === undefined ? 1 : o.vor; o.dauer = o.dauer || 0.15; o.d = o.d || 20; z.gefahr.push(o); ev(z, "gefahr", { q: o }); return o; };
  function trifftGefahr(q, h) {
    var dx = h.x - q.x, dy = h.y - q.y, d = M.hypot(dx, dy), u = q.t - q.vor, c, s, l, b;
    if (q.a === "kreis") return d < q.r + h.r * 0.5; if (q.a === "ring") return M.abs(d - (q.r0 || 0) - u * q.v) < 0.55 && d < q.r; if (q.a === "linie" || q.a === "strahl") { var w = q.w + (q.dw || 0) * M.max(0, u); c = M.cos(w); s = M.sin(w); l = dx * c + dy * s; b = M.abs(-dx * s + dy * c); return l > -0.3 && l < q.l && b < q.b / 2 + h.r * 0.6; } return false;
  }
  function gefahren(z) { for (var i = z.gefahr.length - 1; i >= 0; i--) { var q = z.gefahr[i]; q.t += DT; if (q.folgt && q.folgt.hp > 0) { q.x = q.folgt.x; q.y = q.folgt.y; } if (q.t >= q.vor) { if (!q.los) { q.los = 1; ev(z, "schlag", { q: q }); if (!z.gast) { if (q.zone) z.zonen.push({ nr: z.nr++, a: q.zone, x: q.x, y: q.y, r: q.r, t: 0, d: q.zd || 6 }); if (q.bau && q.a === "kreis") { z.tuerme.forEach(function (t) { if (t.art && M.hypot(t.x - q.x, t.y - q.y) < q.r + 0.8) schadeBau(z, t, q.d * 1.2); }); z.kerne.forEach(function (t) { if (M.hypot(t.x - q.x, t.y - q.y) < q.r + 1.2) schadeBau(z, t, q.d * 0.6); }); } } } z.helden.forEach(function (h) { if (h.fern || h.hp <= 0 || h.z > 0.6) return; if (trifftGefahr(q, h) && R.schadeHeld(z, h, q.d, M.atan2(h.y - q.y, h.x - q.x)) && q.matsch) h.matsch = z.t + 2; }); if (q.t > q.vor + q.dauer) z.gefahr.splice(i, 1); } } }

  /* ---------- Schritt: Geschosse, Zonen, Türme ---------- */
  function schuesse(z) {
    var i, q, K = z.K; for (i = z.schuesse.length - 1; i >= 0; i--) { q = z.schuesse[i]; q.t += DT; var h = z.helden[q.wer];
      if (q.zurueck && q.t > q.max) { if (!q.um) { q.um = 1; q.hat.length = 0; } var dx = h.x - q.x, dy = h.y - q.y, l = M.hypot(dx, dy) || 1; q.vx += (dx / l * 21 - q.vx) * 0.14; q.vy += (dy / l * 21 - q.vy) * 0.14; if (l < 0.8 || q.t > q.max * 4) { z.schuesse.splice(i, 1); continue; } }
      q.x += q.vx * DT; q.y += q.vy * DT; var weg = !q.zurueck && q.t > q.max; if (!weg && !q.um && q.wer >= 0 && K.festAn(q.x, q.y) === 1) { if (q.zurueck) q.t = M.max(q.t, q.max + 0.001); else { weg = true; ev(z, "prall", { x: q.x, y: q.y, a: q.a }); } }
      if (!weg) { var g = null; nah(z, q.x, q.y, 1.6, function (a) { if (!g && !a.unter && M.hypot(a.x - q.x, a.y - q.y) < a.r + 0.26 && q.hat.indexOf(a.nr) < 0) g = a; }); if (g) { q.hat.push(g.nr); if (q.knall) weg = true; else { if (q.wer < 0) R.treffe(z, g, q.d, q.wer, { w: q.w, stoss: 1 }); else treffer(z, g, q.d, q.wer, M.atan2(q.vy, q.vx), { stoss: q.stoss, durch: q.zurueck || q.a === "bogen" }); if (q.p-- <= 0) weg = true; } } }
      if (weg) { if (q.knall) knall(z, q.x, q.y, q.knall, q.d, q.wer); z.schuesse.splice(i, 1); } }
    for (i = z.boese.length - 1; i >= 0; i--) { q = z.boese[i]; q.t += DT; if (q.bieg) { var w = M.atan2(q.vy, q.vx) + q.bieg * DT, v = M.hypot(q.vx, q.vy); q.vx = M.cos(w) * v; q.vy = M.sin(w) * v; } q.x += q.vx * DT; q.y += q.vy * DT; var aus = q.t > q.max || q.x < 0 || q.y < 0 || q.x > K.w || q.y > K.t || q.art === "k" && K.festAn(q.x, q.y) === 1; if (!aus) z.zonen.forEach(function (o) { if (o.a === "kuppel" && M.hypot(o.x - q.x, o.y - q.y) < o.r) { aus = true; ev(z, "abprall", { x: q.x, y: q.y }); } }); if (!aus) z.helden.forEach(function (h) { if (!aus && h.hp > 0 && h.roll <= 0 && h.z < 0.6 && M.hypot(h.x - q.x, h.y - q.y) < q.r + h.r * 0.8) { if (h.fern) aus = true; else if (R.schadeHeld(z, h, q.d, M.atan2(q.vy, q.vx))) aus = true; } }); if (!aus && !z.gast) { var b = z.wagen ? [z.wagen] : z.kerne; b.forEach(function (k) { if (!aus && k.hp > 0 && M.hypot(k.x - q.x, k.y - q.y) < k.r + q.r) { aus = true; schadeBau(z, k, q.art === "g" ? 3 : q.d); } }); } if (aus) { ev(z, "kugelweg", { x: q.x, y: q.y }); z.boese.splice(i, 1); } }
  }
  function zonen(z) {
    for (var i = z.zonen.length - 1; i >= 0; i--) { var q = z.zonen[i]; q.t += DT; var h = q.wer >= 0 ? z.helden[q.wer] : null, eigen = h && !h.fern;
      if (q.a === "feuer") { q.r = 0.5 + q.max * M.sqrt(klemm(q.t / q.d, 0, 1)); if (eigen) nah(z, q.x, q.y, q.r + 1, function (g) { if (q.hat.indexOf(g.nr) < 0 && M.hypot(g.x - q.x, g.y - q.y) - g.r < q.r) { q.hat.push(g.nr); R.treffe(z, g, q.dmg, q.wer, { w: M.atan2(g.y - q.y, g.x - q.x), stoss: 11, durch: 1, brand: 12 }); } }); }
      if ((q.a === "zeit" || q.a === "kuppel") && z.n % 30 === 0) { if (eigen) nah(z, q.x, q.y, q.r + 1, function (g) { if (M.hypot(g.x - q.x, g.y - q.y) - g.r < q.r) R.treffe(z, g, q.dmg, q.wer, { w: M.atan2(g.y - q.y, g.x - q.x), stoss: q.a === "kuppel" ? 9 : 0, durch: 1 }); }); if (q.a === "kuppel") z.helden.forEach(function (a) { if (!a.fern && a.hp > 0 && M.hypot(a.x - q.x, a.y - q.y) < q.r) a.hp = M.min(a.max, a.hp + 7); }); }
      if (/sporen|lava|eis/.test(q.a)) z.helden.forEach(function (a) { if (a.fern || a.hp <= 0 || a.z > 0.5 || M.hypot(a.x - q.x, a.y - q.y) > q.r) return; if (q.a === "eis") a.matsch = z.t + 0.3; else if (z.n % 36 === 0) { a.unver = M.min(a.unver, 0); R.schadeHeld(z, a, q.a === "lava" ? 9 : 6, 0); if (q.a === "sporen") a.matsch = z.t + 0.7; } });
      if (q.t > q.d) z.zonen.splice(i, 1); }
  }
  function tuerme(z) {
    var plusD = 1, plusT = 1; z.helden.forEach(function (h) { plusD += 0.2 * h.k.turm + 0.03 * (h.plus.turm || 0); plusT += 0.15 * h.k.turmt; });
    z.tuerme.forEach(function (t) { if (!t.art) return; var T = R.TUERME[t.art], s = t.st - 1, w = T.w[s]; t.lade -= DT * plusT; if (t.hp < t.max && z.helden.some(function (h) { return h.hp > 0 && weit(h, t) < 2.8; })) t.hp = M.min(t.max, t.hp + t.max * 0.16 * DT);
      if (t.art === "sonne") { if (t.lade <= 0) { t.lade = 1; ev(z, "sonne", { i: t.i, x: t.x, y: t.y, r: w }); if (!z.gast) { z.kerne.concat(z.wagen ? [z.wagen] : []).forEach(function (k) { if (k.hp > 0 && weit(k, t) < w + 1.5) k.hp = M.min(k.max, k.hp + T.d[s] * 0.35); }); z.tuerme.forEach(function (k) { if (k.art && weit(k, t) < w + 1) k.hp = M.min(k.max, k.hp + T.d[s] * 1.5); }); } z.helden.forEach(function (h) { if (!h.fern && h.hp > 0 && weit(h, t) < w) h.hp = M.min(h.max, h.hp + T.d[s]); }); } return; }
      if (t.art === "frost") { if (t.lade <= 0 && naechster(z, t.x, t.y, w)) { t.lade = 1 / T.r[s]; ev(z, "frost", { i: t.i, x: t.x, y: t.y, r: w }); if (!z.gast) nah(z, t.x, t.y, w + 1, function (g) { if (weit(g, t) - g.r < w) R.treffe(z, g, T.d[s] * plusD, -2, { w: 0, durch: 1, brems: T.brems[s], bremsT: 1.5 }); }); } return; }
      if (z.n % 5 === t.i % 5 || t.ziel && t.ziel.hp <= 0) t.ziel = naechster(z, t.x, t.y, w, { boden: t.art === "moerser", kern: 1 }); var g = t.ziel; if (!g || g.hp <= 0) return; t.h = drehe(t.h, vorhalt(t, g, 22), DT * 9); if (t.lade > 0) return; t.lade = 1 / T.r[s]; var a = M.atan2(g.y - t.y, g.x - t.x);
      if (t.art === "bolzen") { ev(z, "turmschuss", { i: t.i, art: t.art, x: t.x, y: t.y, w: t.h }); z.schuesse.push({ nr: z.nr++, a: "bolzen", x: t.x + M.cos(a) * 1.1, y: t.y + M.sin(a) * 1.1, vx: M.cos(t.h) * 24, vy: M.sin(t.h) * 24, w: t.h, d: T.d[s] * plusD, t: 0, max: w / 24 + 0.05, p: t.st > 2 ? 1 : 0, wer: -2, hat: [], stoss: 1 }); }
      if (t.art === "lanze") { ev(z, "turmschuss", { i: t.i, art: t.art, x: t.x, y: t.y, w: t.h }); z.schuesse.push({ nr: z.nr++, a: "lanze", x: t.x + M.cos(a) * 1.1, y: t.y + M.sin(a) * 1.1, vx: M.cos(t.h) * 40, vy: M.sin(t.h) * 40, w: t.h, d: T.d[s] * plusD, t: 0, max: w / 40 + 0.05, p: 0, wer: -2, hat: [], stoss: 1 }); }
      if (t.art === "blitz") { ev(z, "turmschuss", { i: t.i, art: t.art, x: t.x, y: t.y, w: a }); kette(z, t, g, T.d[s] * plusD, -2, T.kette[s], { durch: 1 }); }
      if (t.art === "moerser") { var fl = 0.95; ev(z, "turmschuss", { i: t.i, art: t.art, x: t.x, y: t.y, w: a, zx: g.x + g.vx * fl, zy: g.y + g.vy * fl, fl: fl }); if (!z.gast) z.ruf.push({ t: z.t + fl, bombe: 1, x: g.x + g.vx * fl, y: g.y + g.vy * fl, r: T.knall[s], d: T.d[s] * plusD }); }
    });
  }

  /* ---------- Wellen ---------- */
  /* "l8 f4@2 b1!" : 8 Läufer, 4 Flitzer aus Tor 2, 1 Brocken als Anführer */
  R.liesWelle = function (t) { return t.split(" ").filter(Boolean).map(function (q) { var m = /^([a-z])(\d+)(@([1-4]))?(!)?$/.exec(q); if (!m) throw new Error("Welle " + q); return { t: m[1], n: +m[2], tor: m[4] || "", elite: !!m[5] }; }); };
  var DAUER = /zellen|nester|geleit|chef/; function starteWelle(z) { var l = R.liesWelle(z.wellen[z.welle % z.wellen.length]), tore = z.def.tore || Object.keys(z.K.tore), mal = 1.7 * (1 + 0.3 * (z.leute - 1)), t = z.t, dauer = DAUER.test(z.art) ? 0.62 : 1; z.welle++; ev(z, "welle", { n: z.welle, von: z.wellen.length }); l.forEach(function (q, i) { var n = q.elite ? q.n : M.max(1, M.round(q.n * mal * dauer)), tor = q.tor ? [q.tor] : tore, e = q.t === "b" || q.t === "m" ? 1.6 : 0.62; for (var j = 0; j < n; j++) z.ruf.push({ t: t + i * 1.4 + j * e + (n > 3 && j >= n / 2 && dauer === 1 ? R.LUECKE : 0), g: q.t, tor: tor[(j + i) % tor.length], elite: q.elite || (dauer === 1 && zuf(z) < R.wellenSkala(z.welle).elite) }); }); }
  R.fruehRuf = function (z) { if (z.pause > 1 && z.pause < 90 && !z.ende && z.welle < z.wellen.length) { if (z.gast) { z.bau(-1, "ruf", 0); return true; } var b = M.round(z.pause * 1.5); z.schrott += b; z.pause = 0; ev(z, "frueh", { b: b }); return true; } return false; };
  function ablauf(z) {
    var i; for (i = z.ruf.length - 1; i >= 0; i--) { var q = z.ruf[i]; if (q.t > z.t) continue; z.ruf.splice(i, 1); if (q.bombe) { knall(z, q.x, q.y, q.r, q.d, -2, { boden: 1 }); continue; } if (z.gegner.length > 130) { q.t = z.t + 0.5; z.ruf.push(q); continue; } var o = z.K.tore[q.tor] || z.K.tore["1"]; R.gegner(z, q.g, o.x + (zuf(z) - 0.5) * 1.2, o.y + (zuf(z) - 0.5) * 1.2, { elite: q.elite, tor: q.tor }); }
    if (z.ende) return; var leer = !z.gegner.length && !z.ruf.some(function (r) { return r.g; }), endlos = z.def.endlos, dauer = DAUER.test(z.art);
    if (z.pause > 0) { z.pause -= DT; if (z.pause <= 0) starteWelle(z); } else if (dauer) { if (leer || z.t - (z.wt || 0) > (z.def.takt || 24)) { z.wt = z.t; z.pause = 2.5; } } else if (leer) { if (z.welle >= z.wellen.length && !endlos) return gewonnen(z); z.pause = R.PAUSE; z.schrott += 12 + z.welle * 3; ev(z, "welleweg", { n: z.welle, letzte: z.welle === z.wellen.length - 1 }); if (endlos) { z.hart *= 1.07; } }
    if (z.art === "zellen" && z.geholt >= z.brauch || z.art === "nester" && z.geholt >= z.brauch || z.art === "chef" && z.chef.hp <= 0 || z.art === "geleit" && z.wagen.s >= z.wagen.lang - 0.1) gewonnen(z);
  }
  function auftrag(z) {
    var w = z.wagen, i; if (w && !z.ende) { var n = 0; z.helden.forEach(function (h) { if (h.hp > 0 && weit(h, w) < 7) n++; }); var voll = n ? w.lang / (z.def.fahrt || 125) * (1 + 0.15 * (n - 1)) : 0; if (z.gegner.some(function (g) { return g.hp > 0 && weit(g, w) < w.r + g.r + 0.6; })) voll *= 0.35; w.v += (voll - w.v) * 0.04; w.s = M.min(w.lang, w.s + w.v * DT); for (i = w.k || 1; i < w.weg.length - 1 && w.weg[i][2] < w.s; i++); w.k = i; var a = w.weg[i - 1], b = w.weg[i], u = klemm((w.s - a[2]) / (b[2] - a[2] || 1), 0, 1), x = a[0] + (b[0] - a[0]) * u, y = a[1] + (b[1] - a[1]) * u; if (w.v > 0.05) w.h = drehe(w.h, M.atan2(b[1] - a[1], b[0] - a[0]), DT * 2.5); w.x = x; w.y = y; if (z.t - z.feldT > 0.5) { z.feldT = z.t; z.K.feld([w], z.feld); } }
    if (z.art === "zellen") { z.zellen.forEach(function (c) { if (c.wer < 0) { z.helden.forEach(function (h) { if (c.wer < 0 && h.hp > 0 && !h.zelle && weit(h, c) < 1.3) { c.wer = h.i; h.zelle = c.nr; ev(z, "zelle", { i: h.i, x: c.x, y: c.y }); } }); } else { var h = z.helden[c.wer]; c.x = h.x; c.y = h.y; if (h.hp <= 0) { c.wer = -1; h.zelle = 0; } else if (weit(h, z.kerne[0]) < 3.1) { h.zelle = 0; c.weg = 1; z.geholt++; z.zelleT = z.t + (z.def.ruhe || 7); z.schrott += 15; z.kerne[0].hp = M.min(z.kerne[0].max, z.kerne[0].hp + z.kerne[0].max * 0.06); ev(z, "abgabe", { i: h.i, x: h.x, y: h.y, n: z.geholt }); } } }); var v = z.zellen.length; z.zellen = z.zellen.filter(function (c) { return !c.weg; }); while (!(z.zelleT > z.t) && z.zellen.length < M.min(1 + (z.leute > 1 ? 1 : 0) + (z.leute > 3 ? 1 : 0), z.brauch - z.geholt)) { var vor = z.zellen.length; neueZelle(z); if (z.zellen.length === vor) break; } }
    z.nester.forEach(function (n) { if (n.hp <= 0) return; n.lade -= DT; if (n.lade <= 0 && z.gegner.length < 90) { n.lade = (z.def.nesttakt || 6) * (0.85 + 0.3 * zuf(z)); var l = z.def.brut || ["l", "l", "f"], t = l[M.floor(zuf(z) * l.length)]; ev(z, "brut", { x: n.x, y: n.y, i: n.i }); for (var j = 0; j < 2; j++) R.gegner(z, t, n.x + 1.5 * (j ? 1 : -1), n.y + 1.3, {}); } });
  }
  R.rang = function (z) { z.helden.forEach(function (h) { h.offen++; if (!h.wahl && !h.fern) h.wahl = mische(z, h); }); };
  function sammle(z) { if (z.pings.length) z.pings = z.pings.filter(function (q) { return z.t - q.t < 4; }); if (z.wunsch && z.t - z.wunsch.t > 25) z.wunsch = null;
    for (var i = z.beute.length - 1; i >= 0; i--) { var b = z.beute[i], n = null, d = 1e9; b.t += DT; z.helden.forEach(function (h) { if (h.hp <= 0) return; var e = weit(h, b); if (e < d) { d = e; n = h; } }); if (!n) continue; var zug = b.a === "herz" ? 1.2 : 2.6 * (1 + 0.7 * n.k.magnet + 0.12 * (n.plus.magnet || 0)); if (z.sauge) zug = 99; if (d < zug && b.t > 0.25) b.zieh = 1; if (b.zieh) { var v = M.min(22, 7 + b.t * 9) * DT; b.x += (n.x - b.x) / (d || 1) * M.min(v, d); b.y += (n.y - b.y) / (d || 1) * M.min(v, d); if (d < 0.75) { z.beute.splice(i, 1); if (b.a === "herz") { if (!n.fern) n.hp = M.min(n.max, n.hp + n.max * 0.3); ev(z, "herz", { i: n.i, x: b.x, y: b.y }); } else { if (!z.gast) { z.schrott += b.s; z.xp += b.e; } ev(z, "beute", { i: n.i, s: b.s }); } } } else if (b.t > 45 && b.a !== "herz") b.zieh = 1; }
    while (!z.gast && z.xp >= R.braucht(z.rang)) { z.xp -= R.braucht(z.rang); z.rang++; ev(z, "rang", { n: z.rang }); R.rang(z); }
    z.kerne.concat(z.wagen ? [z.wagen] : []).forEach(function (k) { k.ruhe += DT; if (k.schildMax && k.ruhe > 6 && k.schild < k.schildMax) k.schild = M.min(k.schildMax, k.schild + 12 * DT); if (z.gast || k.hp <= 0 || z.ende) return; k.puls -= DT; if (k.puls <= 0 && z.n % 15 === 0) { var n = 0; nah(z, k.x, k.y, 4, function (g) { if (!g.nest && weit(g, k) < 3.6 + g.r) n++; }); if (n > 3) { k.puls = 14; ev(z, "kernpuls", { x: k.x, y: k.y, r: 5.5, i: k.i }); nah(z, k.x, k.y, 6.5, function (g) { if (weit(g, k) < 5.5 + g.r && !g.chef) R.treffe(z, g, 16 * z.hart, -1, { w: M.atan2(g.y - k.y, g.x - k.x), stoss: 17, durch: 1, brems: 0.5, bremsT: 1.6 }); }); } } });
  }

  /* ---------- Endgegner: Schrittfolgen aus Angriffen ---------- */
  R.CHEFS = { 1: { name: "Rammbock Rumo", hp: 6200, r: 1.7, v: 2.2 }, 2: { name: "Dünenschlund", hp: 7600, r: 1.6, v: 4.2 }, 3: { name: "Mutter Morchel", hp: 8900, r: 1.9, v: 0 }, 4: { name: "Meister Klirr", hp: 10000, r: 1.5, v: 2.4 }, 5: { name: "Schmied Glut", hp: 11900, r: 1.8, v: 2 }, 6: { name: "Der Nexus", hp: 13000, r: 2.1, v: 1.4 } };
  function chef(z, nr) { var C = R.CHEFS[nr], o = z.K.tore["1"], hp = C.hp * z.hart; var c = z.chef = { nr: 8000, chef: { nr: nr, weich: 0, panzer: 0, ph: 0, folge: 0, akt: null, t: 0 }, G: { schwer: 1 }, x: o.x, y: o.y, vx: 0, vy: 0, h: 0, r: C.r, v: C.v, hp: hp, max: hp, z: 0, brems: 0, bremsT: 0, an: 0, sx: 0, sy: 0, unter: 0 }; c.x = z.K.w / 2; c.y = nr === 3 ? z.K.t * 0.24 : 5; }
  /* je Endgegner und Phase eine Reihe von Angriffen; jeder hat Dauer und Taten zu festen Zeiten */
  var AKT = {
    geh: { d: 2.2, tick: function (z, c) { var h = opfer(z, c); if (h) { var w = M.atan2(h.y - c.y, h.x - c.x); c.h = drehe(c.h, w, DT * 3); if (weit(h, c) > 3.4) { c.vx = M.cos(c.h) * c.v; c.vy = M.sin(c.h) * c.v; } } } },
    matt: { d: 3.4, an: function (z, c) { c.chef.weich = 3.4; ev(z, "matt", { x: c.x, y: c.y }); } }, puste: { d: 0.9 },
    ramme: { d: 3.1, an: function (z, c) { var h = opfer(z, c); c.h = h ? M.atan2(h.y - c.y, h.x - c.x) : 0; c.rs = 0; R.gefahr(z, "linie", { x: c.x, y: c.y, w: c.h, l: 40, b: 3.4, vor: 1.05, d: 0.001, dauer: 0.05 }); }, tick: function (z, c, t) { if (t > 1.05 && !c.rs) { var x = c.x, y = c.y; c.x += M.cos(c.h) * 21 * DT; c.y += M.sin(c.h) * 21 * DT; z.helden.forEach(function (h) { if (weit(h, c) < c.r + h.r) R.schadeHeld(z, h, 32, c.h); }); z.kerne.forEach(function (k) { if (weit(k, c) < c.r + k.r) { schadeBau(z, k, 45); c.rs = 1; } }); if (c.x < c.r || c.y < c.r || c.x > z.K.w - c.r || c.y > z.K.t - c.r || c.rs || t > 2.9) { c.x = klemm(c.x, c.r, z.K.w - c.r); c.y = klemm(c.y, c.r, z.K.t - c.r); c.rs = 1; ev(z, "krach", { x: c.x, y: c.y }); if (!(t > 2.9)) { c.chef.akt = "matt"; c.chef.t = 0; AKT.matt.an(z, c); } } } } },
    stampf: { d: 1.9, an: function (z, c) { R.gefahr(z, "kreis", { x: c.x, y: c.y, r: 4.4, vor: 0.95, d: 24, bau: 1 }); R.gefahr(z, "ring", { x: c.x, y: c.y, r0: 1, r: 17, v: 8.5, vor: 0.95, dauer: 2, d: 18 }); } },
    faecher: { d: 2.2, bei: [0.6, 1.1, 1.6], tu: function (z, c, i) { var h = opfer(z, c), w = h ? M.atan2(h.y - c.y, h.x - c.x) : 0; c.h = w; for (var j = -3; j <= 3; j++) R.kugel(z, c.x, c.y, w + j * 0.2 + (i % 2 ? 0.1 : 0), 8, 11, 0.36, c.nr, { art: "g" }); ev(z, "speit", { x: c.x, y: c.y, w: w }); } },
    kranz: { d: 2.4, bei: [0.5, 1, 1.5, 2], tu: function (z, c, i) { var n = 16; for (var j = 0; j < n; j++) R.kugel(z, c.x, c.y, (j + i * 0.5) / n * PI2, 6.4, 11, 0.36, c.nr, { art: "g", bieg: i % 2 ? 0.25 : -0.25 }); ev(z, "speit", { x: c.x, y: c.y, w: 0 }); } },
    graben: { d: 4.2, an: function (z, c) { c.unter = 1; ev(z, "grab", { x: c.x, y: c.y }); }, tick: function (z, c, t) { var h = opfer(z, c); if (t < 2.5 && h) { c.h = drehe(c.h, M.atan2(h.y - c.y, h.x - c.x), DT * 4); c.vx = M.cos(c.h) * 7.5; c.vy = M.sin(c.h) * 7.5; } if (t > 2.5 && !c.gs) { c.gs = 1; R.gefahr(z, "kreis", { x: c.x, y: c.y, r: 4, vor: 0.95, d: 32, bau: 1 }); } if (t > 3.45 && c.unter) { c.unter = 0; ev(z, "auftauch", { x: c.x, y: c.y }); for (var j = 0; j < 10; j++) R.kugel(z, c.x, c.y, j / 10 * PI2, 7, 10, 0.34, c.nr, { art: "g" }); } }, aus: function (z, c) { c.gs = 0; c.unter = 0; } },
    wurzeln: { d: 2.8, bei: [0.2, 0.7, 1.2, 1.7], tu: function (z, c) { var h = zufOpfer(z); if (h) { var w = M.atan2(h.y - c.y, h.x - c.x); c.h = w; R.gefahr(z, "linie", { x: c.x, y: c.y, w: w, l: 24, b: 1.9, vor: 1, d: 22, dauer: 0.5 }); } } },
    sporen: { d: 3, bei: [0.3, 0.8, 1.3, 1.8, 2.3], tu: function (z, c, i) { var h = zufOpfer(z), a = zuf(z) * PI2, r = i % 2 ? 0 : 2 + zuf(z) * 4; if (h) R.gefahr(z, "kreis", { x: klemm(h.x + M.cos(a) * r, 1, z.K.w - 1), y: klemm(h.y + M.sin(a) * r, 1, z.K.t - 1), r: 2.5, vor: 1.25, d: 12, zone: z.def.welt === 5 ? "lava" : z.def.welt === 4 ? "eis" : "sporen", zd: 5.5 }); } },
    rufe: { d: 1.8, bei: [0.6], tu: function (z, c) { var l = R.liesWelle({ 1: "l6 f3", 2: "l5 h3", 3: "l6 m1", 4: "s3 w3", 5: "k4 l5", 6: "f4 s2 v4" }[c.chef.nr]); ev(z, "ruft", { x: c.x, y: c.y }); l.forEach(function (q) { for (var j = 0; j < q.n; j++) { var w = zuf(z) * PI2; if (z.gegner.length < 60) R.gegner(z, q.t, klemm(c.x + M.cos(w) * 4, 1, z.K.w - 1), klemm(c.y + M.sin(w) * 3, 1, z.K.t - 1), {}); } }); } },
    strahl: { d: 5.2, an: function (z, c) { var h = opfer(z, c), w = h ? M.atan2(h.y - c.y, h.x - c.x) : 0, s = zuf(z) < 0.5 ? 1 : -1, n = c.chef.nr === 6 && c.chef.ph > 0 ? 4 : c.chef.ph > 1 ? 3 : 2; c.vx = c.vy = 0; for (var j = 0; j < n; j++) R.gefahr(z, "strahl", { x: c.x, y: c.y, w: w + 0.7 * -s + j / n * PI2, dw: s * 0.62, l: 30, b: 1.1, vor: 1.2, dauer: 3.8, d: 20 }); } },
    hagel: { d: 3.4, bei: [0.1, 0.5, 0.9, 1.3, 1.7, 2.1, 2.5], tu: function (z, c, i) { z.helden.forEach(function (h) { if (h.hp > 0) R.gefahr(z, "kreis", { x: h.x + h.vx * 0.5, y: h.y + h.vy * 0.5, r: 2.1, vor: 0.95, d: 19 }); }); for (var j = 0; j < 2; j++) R.gefahr(z, "kreis", { x: 2 + zuf(z) * (z.K.w - 4), y: 2 + zuf(z) * (z.K.t - 4), r: 2.1, vor: 1.1, d: 19 }); } },
    hammer: { d: 3.6, bei: [0.1, 1.1, 2.1], tu: function (z, c, i) { var h = opfer(z, c); if (h) { c.h = M.atan2(h.y - c.y, h.x - c.x); var d = M.min(weit(h, c), 6.5), x = c.x + M.cos(c.h) * d, y = c.y + M.sin(c.h) * d; c.hz = [x, y]; ev(z, "holtaus", { x: x, y: y }); R.gefahr(z, "kreis", { x: x, y: y, r: 2.9, vor: 0.9, d: 30, bau: 1 }); R.gefahr(z, "ring", { x: x, y: y, r0: 1, r: 14, v: 9, vor: 0.9, dauer: 1.5, d: 16 }); } } },
    risse: { d: 2.6, bei: [0.3, 1.2], tu: function (z, c, i) { var w0 = zuf(z) * PI2; for (var j = 0; j < 5; j++) R.gefahr(z, "linie", { x: c.x, y: c.y, w: w0 + j / 5 * PI2, l: 22, b: 1.7, vor: 1.15, d: 24, dauer: 0.7 }); } },
    schild: { d: 20, an: function (z, c) { c.chef.panzer = 1; c.x = z.K.w / 2; c.y = 6; ev(z, "schildhoch", { x: c.x, y: c.y }); z.pylone = []; z.K.nester.slice(0, 4).forEach(function (q, i) { z.pylone.push({ nr: 8100 + i, py: 1, nest: 1, i: i, x: q.x, y: q.y, r: 0.9, hp: 260 * z.hart, max: 260 * z.hart }); }); z.pylone.forEach(function (q) { q.nest = 0; q.G = { schwer: 1 }; }); }, tick: function (z, c, t) { if (z.pylone.every(function (q) { return q.hp <= 0; })) { c.chef.panzer = 0; c.chef.akt = "matt"; c.chef.t = 0; AKT.matt.an(z, c); z.pylone = null; } else if (t > 18 && !z.ende) c.chef.t = 6; if (z.n % 150 === 0) AKT.hagel.tu(z, c, 0); if (z.n % 420 === 0) AKT.rufe.tu(z, c); }, aus: function (z, c) { c.chef.panzer = 0; } }
  };
  R.AKT = AKT;
  var FOLGE = {
    1: [["geh", "ramme", "geh", "ramme", "stampf"], ["ramme", "ramme", "rufe", "stampf", "geh"], ["ramme", "stampf", "ramme", "ramme", "faecher"]], 2: [["graben", "faecher", "geh", "graben", "matt"], ["graben", "kranz", "graben", "matt", "rufe"], ["graben", "graben", "faecher", "kranz", "matt"]],
    3: [["wurzeln", "sporen", "rufe", "matt"], ["sporen", "wurzeln", "kranz", "matt", "rufe"], ["wurzeln", "sporen", "wurzeln", "kranz", "matt"]], 4: [["geh", "faecher", "hagel", "strahl", "matt"], ["sporen", "strahl", "rufe", "faecher", "matt"], ["hagel", "strahl", "kranz", "sporen", "matt"]],
    5: [["geh", "hammer", "risse", "matt"], ["hammer", "sporen", "rufe", "risse", "matt"], ["hammer", "risse", "sporen", "hammer", "matt"]], 6: [["faecher", "hagel", "schild", "kranz", "geh"], ["strahl", "rufe", "ramme", "schild", "kranz"], ["strahl", "risse", "schild", "hammer", "kranz", "hagel"]]
  };
  function opfer(z, c) { var b = null, d = 1e9; z.helden.forEach(function (h) { if (h.hp > 0) { var e = weit(h, c); if (e < d) { d = e; b = h; } } }); return b || z.kerne[0]; } function zufOpfer(z) { var l = z.helden.filter(function (h) { return h.hp > 0; }); return l.length ? l[M.floor(zuf(z) * l.length)] : z.kerne[0]; }
  function chefTick(z) {
    var c = z.chef, C = c && c.chef; if (!c || c.hp <= 0 || z.ende) return; c.an += DT; if (c.an < 2.2) return; if (c.bremsT > 0 && (c.bremsT -= DT) <= 0) c.brems = 0; if (C.weich > 0) C.weich -= DT; var ph = c.hp < c.max * 0.33 ? 2 : c.hp < c.max * 0.67 ? 1 : 0; if (ph > C.ph) { C.ph = ph; C.folge = 0; ev(z, "phase", { n: ph, x: c.x, y: c.y }); R.gefahr(z, "ring", { x: c.x, y: c.y, r0: 1, r: 14, v: 11, vor: 0.5, dauer: 1.2, d: 12 }); }
    if (!C.akt) { var l = FOLGE[C.nr][C.ph]; C.akt = l[C.folge++ % l.length]; C.t = 0; C.bei = 0; ev(z, "akt", { n: C.akt }); if (AKT[C.akt].an) AKT[C.akt].an(z, c); } var A = AKT[C.akt], mal = z.stufe >= 3 ? 1.3 : z.stufe > 1 ? 1.15 : z.stufe ? 1 : 0.88; C.t += DT * mal; c.vx = c.vy = 0; if (A.tick) A.tick(z, c, C.t); A = AKT[C.akt]; if (A.bei) while (C.bei < A.bei.length && A.bei[C.bei] <= C.t) A.tu(z, c, C.bei++); var v = 1 - c.brems; c.x += c.vx * DT * v; c.y += c.vy * DT * v; c.x = klemm(c.x, c.r, z.K.w - c.r); c.y = klemm(c.y, c.r, z.K.t - c.r); if (C.t > A.d) { if (A.aus) A.aus(z, c); C.akt = null; }
    if (!c.unter) z.helden.forEach(function (h) { if (h.hp > 0 && weit(h, c) < c.r + h.r * 0.7 && C.weich <= 0) R.schadeHeld(z, h, 14, M.atan2(h.y - c.y, h.x - c.x)); });
    if (weit(c, z.kerne[0]) < c.r + 1.5 && z.n % 60 === 0 && !c.unter) schadeBau(z, z.kerne[0], 8);
  }

  /* ---------- Ein Schritt ---------- */
  /* ein: Eingaben je Held (fehlt eine, steht er still) */
  R.schritt = function (z, ein) {
    z.ev.length = 0; z.t += DT; z.n++; raster(z); if (z.jfeld && z.t - z.jfeldT > 0.4) z.jfeld = null; if (z.serieT > 0 && (z.serieT -= DT) <= 0) z.serie = 0;
    z.helden.forEach(function (h, i) { lauf(z, h, ein && ein[i] || { x: 0, y: 0 }); }); if (!z.gast) { var l = z.gegner, i, n; for (i = 0, n = l.length; i < n; i++) if (l[i].hp > 0) geh(z, l[i]); chefTick(z); }
    schuesse(z); zonen(z); tuerme(z); gefahren(z); if (!z.gast) { ablauf(z); auftrag(z); } sammle(z); z.gegner = z.gegner.filter(function (g) { return g.hp > 0; }); return z.ev;
  };
  /* ---------- Speicherpunkte ---------- */
  /* Zahl, die steigt, sobald ein neuer Speicherpunkt fällig ist: Welle, Zelle, Nest, Wegstück oder Phase */
  R.haltzahl = function (z) { return z.art === "chef" ? z.chef.chef.ph : z.art === "geleit" ? M.floor(z.wagen.s / z.wagen.lang * 4) : z.art === "zellen" ? M.floor(z.geholt / 2) : z.art === "nester" ? z.geholt : z.pause > 0 ? z.welle : -1; };
  R.halt = function (z) {
    var o = { zahl: R.haltzahl(z), saat: z.saat, leute: z.leute, stufe: z.stufe }; ["t", "welle", "schrott", "xp", "rang", "tot", "serieMax", "gebaut", "turmtot", "geholt", "hart"].forEach(function (n) { o[n] = M.round(z[n] * 1000) / 1000; }); o.turmweg = z.turmweg || 0; o.hoechst = z.hoechst || 0;
    o.kerne = z.kerne.map(function (k) { return [M.round(k.hp), k.schildMax || 0]; }); if (z.wagen) o.wagen = [M.round(z.wagen.hp), z.wagen.s, z.wagen.schildMax || 0]; o.tuerme = z.tuerme.map(function (t) { return [t.art, t.st, M.round(t.hp), t.gelegt]; }); o.barr = z.barr.map(function (b) { return M.round(b.hp); }); o.nester = z.nester.map(function (n) { return M.round(n.hp); }); if (z.chef) o.chef = [M.round(z.chef.hp), z.chef.chef.ph];
    o.helden = z.helden.map(function (h) { return { k: Object.assign({}, h.k), max: h.max, treffer: h.treffer, zahl: Object.assign({}, h.zahl), offen: h.offen, kraft: h.kraft }; }); return JSON.parse(JSON.stringify(o));
  };
  /* gibt einem frisch gebauten Einsatz den gespeicherten Stand; Helden stehen gesund am Start */
  R.setze = function (z, o) {
    ["t", "welle", "schrott", "xp", "rang", "tot", "serieMax", "gebaut", "turmtot", "geholt", "turmweg", "hoechst", "saat"].forEach(function (n) { var v = +o[n]; if (isFinite(v) && v >= 0) z[n] = v; }); if (o.leute === z.leute && o.stufe === z.stufe && o.hart > 0) z.hart = +o.hart; z.feldT = z.t; z.wt = z.t; z.pause = 6;
    (o.kerne || []).forEach(function (q, i) { var k = z.kerne[i]; if (k) { k.hp = klemm(q[0], k.max * 0.35, k.max); k.schildMax = k.schild = +q[1] || 0; } }); if (z.wagen && o.wagen) { var w = z.wagen; w.hp = klemm(o.wagen[0], w.max * 0.35, w.max); w.s = klemm(+o.wagen[1] || 0, 0, w.lang * 0.95); w.schildMax = w.schild = +o.wagen[2] || 0; for (var i = 1; i < w.weg.length - 1 && w.weg[i][2] < w.s; i++); w.x = w.weg[i][0]; w.y = w.weg[i][1]; z.helden.forEach(function (h, j) { h.x = w.x + M.cos(j * 1.57 + 0.8) * 2.6; h.y = w.y + M.sin(j * 1.57 + 0.8) * 2.6; schiebe(z.K, h, h.r); }); z.K.feld([w], z.feld); }
    (o.tuerme || []).forEach(function (q, i) { var t = z.tuerme[i]; if (!t || !R.TUERME[q[0]]) return; t.art = q[0]; t.st = klemm(q[1] | 0, 1, 3); t.max = R.TUERME[t.art].hp * (1 + 0.5 * (t.st - 1)); t.hp = klemm(q[2], t.max * 0.3, t.max); t.gelegt = +q[3] || 0; }); (o.barr || []).forEach(function (q, i) { if (z.barr[i]) z.barr[i].hp = klemm(+q || 0, 0, z.barr[i].max); }); (o.nester || []).forEach(function (q, i) { if (z.nester[i]) z.nester[i].hp = klemm(+q || 0, 0, z.nester[i].max); });
    if (z.chef && o.chef) { z.chef.chef.ph = klemm(o.chef[1] | 0, 0, 2); z.chef.hp = klemm(+o.chef[0] || z.chef.max, 1, z.chef.max); }
    z.helden.forEach(function (h, i) { var q = o.helden && (o.helden[i] || o.helden[0]); if (!q) return; Object.keys(h.k).forEach(function (n) { h.k[n] = klemm((q.k || {})[n] | 0, 0, R.KARTEN[n][0]); }); h.max += 25 * h.k.leben; h.hp = h.max; if (o.helden[i]) { h.treffer = +q.treffer || 0; Object.keys(h.zahl).forEach(function (n) { h.zahl[n] = +(q.zahl || {})[n] || 0; }); } h.kraft = klemm(+q.kraft || 0, 0.35, 1); h.offen = klemm(q.offen | 0, 0, 30); if (h.offen > 0 && !h.fern) h.wahl = mische(z, h); }); z.haltzahl = R.haltzahl(z); return z;
  };
  return R;
});
