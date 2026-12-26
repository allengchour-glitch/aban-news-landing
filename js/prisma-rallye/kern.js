/* Prisma Rallye · Kampagne: Regeln ohne Grafik, 60 Schritte je Sekunde. Spiel, Gegner, Prüfer und Tests benutzen dieselben.
   Ein Kart lebt in Streckenmetern: s längs, q quer (rechts positiv), psi Winkel zur Strecke, z Höhe über der Fahrbahn. */
(function (root, f) { if (typeof module === "object") module.exports = f(); else root.RallyeKern = f(); })(typeof window === "undefined" ? this : window, function () {
  "use strict";
  var R = {}, DT = R.DT = 1 / 60, M = Math, PI = M.PI, FACH = 24;
  function grenz(x, a, b) { return x < a ? a : x > b ? b : x; }
  function nah(a, b, k) { return a < b ? M.min(b, a + k) : M.max(b, a - k); }
  function wuerfel(z) { z.w = (z.w + 0x6D2B79F5) | 0; var t = M.imul(z.w ^ z.w >>> 15, 1 | z.w); t = t + M.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }
  R.grenz = grenz; R.wuerfel = wuerfel;
  /* Werte: alles in Metern und Sekunden */
  var W = R.W = { v: 40, zieh: 19, brems: 46, roll: 9, lenk: 1.85, wiese: 0.55, g: 34, hopp: 4.2, breit: 1.25, lang: 1.9, stufen: [0.5, 1.15, 1.95], turbo: [0.75, 1.25, 1.95], plus: 1.36, pol: 0.18, kristall: 60 };
  /* Karts: v Spitze, a Zug, l Lenkung, d Drift, w Wiese, m Masse */
  R.KARTS = { funke: ["Funke", 1, 1, 1, 1, 1, 1], pfeil: ["Pfeil", 1.035, 0.88, 0.94, 0.95, 0.85, 0.9], welle: ["Welle", 0.985, 1.05, 1.1, 1.12, 1, 0.9], brocken: ["Brocken", 1.015, 0.86, 0.92, 0.96, 1.25, 1.4], libelle: ["Libelle", 0.975, 1.22, 1.08, 1.02, 1.05, 0.75], komet: ["Komet", 1.03, 1.04, 1.02, 1.06, 0.9, 1.05], flitzer: ["Flitzer", 1.03, 1.12, 0.96, 1.02, 0.8, 1], wirbel: ["Wirbel", 0.99, 1.08, 1.12, 1.14, 0.95, 0.85] };

  /* ---------- Strecke: geschlossene Kurve durch Punkte [x, z, Höhe, halbe Breite] ---------- */
  R.strecke = function (def) {
    var MAL = def.mal || 1.32, P = def.punkte.map(function (p) { return [p[0] * MAL, p[1] * MAL, (p[2] || 0) * MAL, p[3]]; }), n = P.length, roh = [], i, j, k, S = { def: def, welt: def.welt };
    function cr(a, b, c, d, t) { return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t); }
    for (i = 0; i < n; i++) for (j = 0; j < 40; j++) { var p = [0, 1, 2, 3].map(function (k) { function w(q) { var x = P[(q + n) % n]; return x[k] === undefined ? (k === 3 ? def.breit || 8 : 0) : x[k]; } return cr(w(i - 1), w(i), w(i + 1), w(i + 2), j / 40); }); roh.push(p); }
    var weg = [0], m = roh.length; for (i = 1; i <= m; i++) { var a = roh[i - 1], b = roh[i % m]; weg.push(weg[i - 1] + M.hypot(b[0] - a[0], b[1] - a[1])); }
    var L = S.lang = weg[m], N = S.n = M.round(L / 2), ds = S.ds = L / N, X = S.x = new Float64Array(N), Z = S.z = new Float64Array(N), Y = S.y = new Float64Array(N), B = S.b = new Float64Array(N), H = S.h = new Float64Array(N), K = S.k = new Float64Array(N), G = S.g = new Float64Array(N);
    for (i = 0, j = 0; i < N; i++) { var s = i * ds; while (weg[j + 1] < s) j++; var t = (s - weg[j]) / (weg[j + 1] - weg[j] || 1), u = roh[j], v = roh[(j + 1) % m]; X[i] = u[0] + (v[0] - u[0]) * t; Z[i] = u[1] + (v[1] - u[1]) * t; Y[i] = u[2] + (v[2] - u[2]) * t; B[i] = u[3] + (v[3] - u[3]) * t; }
    /* H: Richtung (0 = nach -z, wächst nach rechts), K: Krümmung (rechts positiv), G: Gefälle */
    for (i = 0; i < N; i++) { j = (i + 1) % N; k = (i + N - 1) % N; H[i] = M.atan2(X[j] - X[k], -(Z[j] - Z[k])); G[i] = (Y[j] - Y[k]) / (2 * ds); }
    for (i = 0; i < N; i++) { j = H[(i + 1) % N] - H[(i + N - 1) % N]; while (j > PI) j -= 2 * PI; while (j < -PI) j += 2 * PI; K[i] = j / (2 * ds); }
    for (k = 0; k < 3; k++) { var alt = K.slice(); for (i = 0; i < N; i++) K[i] = (alt[(i + N - 1) % N] + 2 * alt[i] + alt[(i + 1) % N]) / 4; }
    S.rand = def.rand === undefined ? 5 : def.rand; S.runden = def.runden || 3;
    S.mod = function (s) { s %= L; return s < 0 ? s + L : s; };
    S.bei = function (feld, s) { s = S.mod(s) / ds; var i = s | 0, t = s - i; return feld[i % N] * (1 - t) + feld[(i + 1) % N] * t; };
    /* Ort in der Welt: [x, y, z, Richtung] */
    S.ort = function (s, q, o) { o = o || []; s = S.mod(s) / ds; var i = s | 0, t = s - i, j; i %= N; j = (i + 1) % N; var h = H[j] - H[i]; if (h > PI) h -= 2 * PI; if (h < -PI) h += 2 * PI; h = H[i] + h * t; o[0] = X[i] + (X[j] - X[i]) * t + M.cos(h) * q; o[1] = Y[i] + (Y[j] - Y[i]) * t; o[2] = Z[i] + (Z[j] - Z[i]) * t + M.sin(h) * q; o[3] = h; return o; };
    /* Dinge: Orte als Anteil der Runde, Querlagen als Anteil der halben Breite */
    S.dinge = []; S.fach = []; S.gabeln = [];
    (def.dinge || []).forEach(function (d) { S.dazu(d); });
    S.nr = def.nr; return S;
  };
  /* Art, Ort (0..1), Querlage von, bis (-1..1), Zusatz. Ergebnis immer in Metern */
  var LANG = { band: 13, pad: 5, rampe: 9, loch: 12, eis: 26, matsch: 14, insel: 34, tor: 1.5, kiste: 1.5, kristall: 1.5, block: 2, pendel: 2, walze: 2, ring: 1.5, wappen: 1.5 };
  function dazu(S, d) {
    var o = { a: d[0], s: S.mod(d[1] * S.lang), id: S.dinge.length }, z = d[4] || {}, b = S.bei(S.b, o.s); o.l = z.l || LANG[o.a]; o.q0 = d[2] * b; o.q1 = (d[3] === undefined ? d[2] : d[3]) * b; if (o.q0 > o.q1) { var t = o.q0; o.q0 = o.q1; o.q1 = t; } o.q = (o.q0 + o.q1) / 2; o.p = z.p || 0; o.h = z.h || 10; o.r = z.r || 1.3; o.amp = (z.amp || 0) * b; o.t = z.t || 3; o.ph = z.ph || 0; o.art = z.art || 0;
    S.dinge.push(o); var i, e = M.floor((o.s + o.l) / FACH); for (i = M.floor(o.s / FACH); i <= e; i++) { var f = i % M.ceil(S.lang / FACH); (S.fach[f] = S.fach[f] || []).push(o); } return o;
  }
  /* hinter jeder Rampe hängt ein Flugring, abwechselnd links und rechts; eine Gabelung teilt die Bahn in Schildspur (Seite aus x[2]) und Turbospur */
  function ringe(S, def, x, n) { var se = (n % 2 ? 1 : -1) * (def.gespiegelt ? -1 : 1); dazu(S, ["ring", x[1] + (LANG.rampe + 12) / S.lang, se * 0.32, undefined, { h: 1.75 }]); }
  function gabel(S, x) { var l = (x[4] || {}).l || 48, se = x[2] < 0 ? -1 : 1, u = function (m) { return x[1] + m / S.lang; }, o = dazu(S, ["insel", x[1], -0.11, 0.11, { l: l }]), i; o.gabel = se; S.gabeln.push(o); dazu(S, ["wappen", u(l * 0.45), se * 0.55]); [0.12, 0.6].forEach(function (a) { dazu(S, ["pad", u(l * a), -se * 0.38, -se * 0.72]); }); for (i = 0; i < 3; i++) dazu(S, ["kristall", u(l * 0.3 + i * 5), -se * 0.55]); }
  var alt = R.strecke; R.strecke = function (def) { var d = def.dinge, S, rn = 0; S = alt(Object.assign({}, def, { dinge: [] })); S.def = def; (d || []).forEach(function (x) {
      if (x[0] === "gabel") { gabel(S, x); return; } if (x[0] === "rampe") ringe(S, def, x, rn++);
      if (x[0] === "kristalle") { var n = (x[4] || {}).n || 5, i; for (i = 0; i < n; i++) dazu(S, ["kristall", x[1] + i * 5.5 / S.lang, x[2] + (x[3] - x[2]) * (n > 1 ? i / (n - 1) : 0), undefined, x[4]]); }
      else if (x[0] === "kisten") { for (i = 0; i < 4; i++) dazu(S, ["kiste", x[1], x[2] + (x[3] - x[2]) * i / 3, undefined, x[4]]); }
      else dazu(S, x); }); return S; };
  /* seitliche Lage beweglicher Dinge zur Zeit t */
  R.quer = function (o, t) { return o.amp ? o.q + M.sin((t / o.t + o.ph) * 2 * PI) * o.amp : o.q; };

  /* ---------- Rennen ---------- */
  /* o: strecke, fahrer: [{ki, kart, name}], art: rennen|zeit|prisma|drift|jagd|chef, runden, saat, stufe (0 leicht, 1, 2 schwer) */
  R.neu = function (o) {
    var S = o.strecke, z = { S: S, art: o.art || "rennen", t: 0, start: o.start === undefined ? 3.2 : o.start, runden: o.runden || S.runden, w: o.saat || 7, stufe: o.stufe === undefined ? 1 : o.stufe, karts: [], weg: {}, geschosse: [], fallen: [], e: [], platz: 0, nid: 1, ohneDinge: !!o.ohneDinge, uhr: o.uhr || 0, aus: "", panne: o.stufe > 1 ? 1 : 0.8 };
    o.fahrer.forEach(function (f, i) { var K = R.KARTS[f.kart] || R.KARTS.funke, reihe = M.floor(i / 2), k = { i: i, name: f.name, ki: f.ki, fern: !!f.fern, werte: K, s: -6 - reihe * 6.5 - (i % 2) * 2.5, q: (i % 2 ? 1 : -1) * 3.1, psi: 0, v: 0, z: 0, vz: 0, luft: false, runde: 0, drift: 0, lade: 0, stufe: 0, turbo: 0, plus: 1, pol: 0, polT: 0, kr: 0, ding: null, res: null, dingT: 0, komb: {}, schild: 0, blase: 0, magnet: 0, dreh: 0, fall: 0, unver: 0, wiese: false, eis: 0, trick: 0, wind: 0, lenk: 0, tempo: f.tempo || 1, hilfe: f.hilfe === undefined ? 1 : f.hilfe, fertig: 0, platz: i + 1, vor: {}, kette: 0, zahl: { drift: 0, kr: 0, pol: 0, falsch: 0, tricks: 0, treffer: 0, wand: 0, sturz: 0, driftweg: 0, tore: 0 }, bestrunde: 0, rstart: 0, wahl: f.wahl || 0, punkte: 0, topf: 0, chef: f.chef ? { nr: f.chef, leben: 3, t: 7, lade: 0, n: 0 } : null }; k.zahl.drei = k.zahl.treff = k.zahl.kette = k.zahl.schub = k.zahl.ringe = k.zahl.kombo = 0; if (f.ding) k.ding = f.ding; if (f.solo) { k.s = -6; k.q = 0; } z.karts.push(k); });
    return z;
  };
  function melde(z, a, k, x) { z.e.push({ a: a, i: k ? k.i : -1, x: x }); }
  R.turbo = turbo; function turbo(k, t, plus) { k.turbo = M.max(k.turbo, t); k.plus = M.max(k.turbo > 0 ? k.plus : 1, plus || W.plus); }
  function prall(z, k, dreh) { if (k.unver > 0 || k.dreh > 0) return false; if (k.schild) { k.schild = 0; k.unver = 0.6; melde(z, "schildweg", k); return false; } k.dreh = dreh || 0.85; k.drift = 0; k.lade = 0; k.stufe = 0; k.turbo = 0; k.unver = 1.9; k.zahl.treffer++; k.kette = 0; k.topf = 0; if (k.chef) { k.dreh = 1; k.unver = 2; if (k.chef.leben > 0) { k.chef.leben--; k.chef.lade = 0; k.chef.t = 5; melde(z, k.chef.leben ? "panzer" : "panzeraus", k, k.chef.leben); } } if (k.kr > 0) k.kr = M.max(0, k.kr - 3); melde(z, "dreher", k); return true; }
  R.prall = prall;
  /* Kombo: drei verschiedene Kunststücke innert acht Sekunden geben einen langen Turbo */
  var KOMBO = R.KOMBO = 8; function kombo(z, k, art) { if (z.t < 0 || k.chef) return; k.komb[art] = z.t; if (komboStand(z, k) < 3) return; k.komb = {}; k.zahl.kombo++; turbo(k, 2.1, 1.4); melde(z, "kombo", k, k.zahl.kombo); } R.kombo = kombo;
  function komboStand(z, k) { var n = 0, a; for (a in k.komb) if (z.t - k.komb[a] < KOMBO) n++; return n; } R.komboStand = komboStand;
  function heim(z, k) { k.fall = 0.95; k.v = 0; k.drift = 0; k.lade = 0; k.stufe = 0; k.turbo = 0; k.zahl.sturz++; k.kette = 0; k.topf = 0; melde(z, "sturz", k); }
  function fest(k) { return k.dreh <= 0 && k.fall <= 0; }

  /* Eingabe: l Lenken -1..1, d Driften gehalten, b Bremse, p Pol wechseln (Druck), x Ding benutzen (Druck) */
  function fahre(z, k, e) {
    var S = z.S, w = k.werte, b = S.bei(S.b, k.s), kr = S.bei(S.k, k.s), ge = S.bei(S.g, k.s), vmax, x, t;
    ["polT", "dingT", "blase", "magnet", "unver", "eis", "wind"].forEach(function (n) { if (k[n] > 0) k[n] = M.max(0, k[n] - DT); });
    if (k.fall > 0) { k.fall -= DT; k.z -= 14 * DT; if (k.fall <= 0) { /* zurück auf die Strecke, vor kein Loch */ k.z = 0; k.vz = 0; k.luft = false; k.q = 0; k.psi = 0; k.v = 18; k.unver = 2; for (t = 0; t < 14 && gefahr(z, k); t++) k.s += 4; melde(z, "zurueck", k); } return; }
    k.lenk = nah(k.lenk, grenz(e.l || 0, -1, 1), DT * 9);
    if (z.t < 0) e = { l: 0 };
    if (e.p && k.polT <= 0) { k.pol = 1 - k.pol; k.polT = W.pol; melde(z, "pol", k, k.pol); }
    if (e.x && fest(k)) benutze(z, k);
    /* Tempo */
    vmax = W.v * w[1] * k.tempo * (1 + M.min(10, k.kr) * 0.006); if (k.wiese && !k.turbo && !k.luft) vmax *= M.min(1, W.wiese * w[5]); if (k.matsch && !k.turbo) vmax *= 0.6; if (k.turbo > 0) { k.turbo -= DT; vmax *= k.plus; if (k.turbo <= 0) { k.turbo = 0; k.plus = 1; } } if (k.wind >= 0.5) vmax *= 1.07; vmax -= ge * 16;
    if (k.dreh > 0) { k.dreh -= DT; k.v = nah(k.v, 8, 40 * DT); if (k.dreh < 0) k.dreh = 0; }
    else if (z.t < 0) k.v = 0; else if (e.b) k.v = nah(k.v, 0, W.brems * DT); else if (k.v < vmax) k.v = M.min(vmax, k.v + (k.turbo > 0 ? 64 : W.zieh * w[2] * (1.25 - 0.8 * k.v / vmax)) * DT); else k.v = nah(k.v, vmax, (k.wiese ? 30 : W.roll) * DT);
    /* Drift: beginnt mit einem Hüpfer, lädt drei Stufen, gibt beim Loslassen Schub */
    if (e.d && !k.dalt && !k.luft && fest(k) && k.v > 16) { k.vz = W.hopp; k.luft = true; k.hopp = 1; k.will = M.abs(k.lenk) > 0.25 ? M.sign(k.lenk) : 0; melde(z, "hopp", k); }
    if (e.d && k.luft && k.hopp && !k.will && M.abs(k.lenk) > 0.3) k.will = M.sign(k.lenk);
    if (k.drift && (!e.d || k.v < 13 || !fest(k))) { if (k.stufe && fest(k) && k.v >= 13) { turbo(k, W.turbo[k.stufe - 1], 1.24 + 0.06 * k.stufe); k.zahl.drift++; if (k.stufe > 2) k.zahl.drei++; if (k.topf > 0) { k.punkte += M.round(k.topf); melde(z, "punkte", k, M.round(k.topf)); } melde(z, "turbo", k, k.stufe); if (k.stufe > 1) kombo(z, k, "drift"); } k.drift = 0; k.lade = 0; k.stufe = 0; k.topf = 0; }
    if (e.d && !k.luft && !k.drift && fest(k) && k.v > 16 && (k.will || M.abs(k.lenk) > 0.45 && k.dalt)) { k.drift = k.will || M.sign(k.lenk); k.will = 0; k.lade = 0; k.stufe = 0; melde(z, "drift", k); }
    k.dalt = !!e.d; var rate;
    if (k.drift) { x = k.lenk * k.drift; rate = kr * k.v * 0.72 + k.drift * (0.26 + 0.64 * x) * w[4] * grenz(k.v / 30, 0.6, 1.15); /* der Drift folgt der Kurve, gelenkt wird enger oder weiter */ k.lade += DT * (0.95 + 0.4 * grenz(x, -0.45, 1)); k.zahl.driftweg += k.v * DT; k.topf += k.v * DT * (1 + k.stufe) * 1.5; t = k.lade > W.stufen[2] ? 3 : k.lade > W.stufen[1] ? 2 : k.lade > W.stufen[0] ? 1 : 0; if (t > k.stufe) { k.stufe = t; melde(z, "stufe", k, t); } }
    else rate = k.lenk * W.lenk * w[3] * grenz(k.v / 12, 0, 1) * (1 - 0.32 * grenz(k.v / W.v - 0.7, 0, 0.6)) * (k.luft ? 0.45 : 1) * (k.eis > 0 ? 0.55 : 1);
    /* Lenkhilfe: folgt der Kurve teilweise und richtet ohne Eingabe gerade */
    var ruhe = 1 - M.min(1, M.abs(k.lenk) * 1.6); x = k.v * M.cos(k.psi) / M.max(0.35, 1 - k.q * kr); /* Fortschritt längs */
    /* hilfe: 0 aus, 1 normal (Kurven muss man fahren), 2 stark (für Kinder, hält fast von selbst auf der Bahn) */
    if (k.hilfe && !k.drift && fest(k)) { var hi = k.hilfe > 1; rate += kr * x * (hi ? 0.42 + 0.34 * ruhe : 0.36 + (k.luft ? 0.3 : 0)); rate -= k.psi * (hi ? 2.6 : 1.15) * ruhe; if (!k.luft && M.abs(k.q) > b * 0.72) rate -= M.sign(k.q) * (S.def.offen ? (hi ? 1.3 : 0.85) : hi ? 0.5 : 0.22) * (0.35 + 0.65 * ruhe); }
    k.psi += rate * DT - kr * x * DT; if (k.dreh > 0) k.psi *= 0.94; k.psi = grenz(k.psi, -1.25, 1.25);
    k.rate = rate; k.s += x * DT; k.q += k.v * M.sin(k.psi) * DT - (k.drift ? k.drift * k.v * 0.13 * DT : 0) - (k.eis > 0 && !k.luft ? kr * k.v * 0.12 * DT * 8 : 0);
    /* Höhe */
    if (k.luft) { k.vz -= W.g * DT; k.z += k.vz * DT; if (!k.hopp && e.d && !k.trick && k.z > 0.5) { k.trick = 1; k.zahl.tricks++; melde(z, "trick", k); } if (k.z <= 0) { k.z = 0; k.vz = 0; k.luft = false; if (k.trick) { turbo(k, 0.95, 1.34); melde(z, "trickland", k); kombo(z, k, "trick"); } else if (!k.hopp) melde(z, "land", k); k.trick = 0; k.hopp = 0; } }
    /* Rand */
    k.wiese = M.abs(k.q) > b; x = b + S.rand; if (M.abs(k.q) > x - W.breit) {
      if (S.def.offen && !k.luft) { if (M.abs(k.q) > x + 0.6) { heim(z, k); return; } }
      else { t = M.sign(k.q); k.q = t * (x - W.breit); if (k.psi * t > 0) { if (k.v * M.sin(M.abs(k.psi)) > 7) { k.zahl.wand++; k.topf = 0; k.v *= 0.8; melde(z, "wand", k, t); } else k.v *= 0.996; k.psi = -k.psi * 0.35; } } }
    dinge(z, k);
    /* Runde */
    var r = M.floor(k.s / S.lang); if (r > k.runde - 1 && k.s >= 0) { if (r >= k.runde && k.runde > 0) { t = z.t - k.rstart; if (!k.bestrunde || t < k.bestrunde) k.bestrunde = t; } if (r + 1 > k.runde) { k.runde = r + 1; k.rstart = z.t; if (k.runde > z.runden) { if (!k.fertig) { k.fertig = z.t; k.ziel = ++z.platz; melde(z, "ziel", k, k.ziel); } } else if (k.runde > 1) melde(z, "runde", k, k.runde); } }
  }
  function gefahr(z, k) { var f = z.S.fach[M.floor(z.S.mod(k.s) / FACH)] || []; return f.some(function (o) { return (o.a === "loch" || o.a === "insel") && drin(z.S, o, k.s, 6); }); }
  function drin(S, o, s, plus) { var d = S.mod(s) - o.s; if (d < -S.lang / 2) d += S.lang; else if (d > S.lang / 2) d -= S.lang; return d >= -(plus || 0) && d <= o.l + (plus || 0); }
  R.drin = drin;
  function einmal(z, k, o, pause) { if (k.vor[o.id] > z.t) return false; k.vor[o.id] = z.t + (pause || 2.5); return true; }
  function dinge(z, k) {
    var S = z.S, f = S.fach[M.floor(S.mod(k.s) / FACH)], i, o, q, b = W.breit * 0.8; k.matsch = false; if (!f) return;
    for (i = 0; i < f.length; i++) { o = f[i];
      if (!drin(S, o, k.s, o.l < 3 ? 0.9 : 0)) continue; q = o.amp ? R.quer(o, z.t) : o.q; var brei = k.q > o.q0 - b && k.q < o.q1 + b;
      switch (o.a) {
        case "band": case "tor": if (brei && k.z < (o.a === "tor" ? 5 : 0.6) && einmal(z, k, o)) { if (k.pol === o.p) { turbo(k, o.a === "tor" ? 1.15 : 0.85, 1.32); k.kette++; if (k.kette > k.zahl.kette) k.zahl.kette = k.kette; k.zahl.pol++; if (z.art === "prisma") z.uhr += 3.2; if (o.a === "tor") k.zahl.tore++; k.kr = M.min(10, k.kr + 1); melde(z, "richtig", k, k.kette); kombo(z, k, "farbe"); } else { k.v *= 0.72; k.turbo = 0; k.kette = 0; if (z.art === "prisma") z.uhr -= 2; k.zahl.falsch++; melde(z, "falsch", k); } } break;
        case "pad": if (brei && k.z < 0.6 && einmal(z, k, o, 1.2)) { turbo(k, 1.05, 1.36); melde(z, "pad", k); } break;
        case "rampe": if (brei && !k.luft || brei && k.hopp && k.z < 0.9) { x0(z, k, o); } break;
        case "loch": if (k.z <= 0 && k.q > o.q0 && k.q < o.q1 && k.fall <= 0) heim(z, k); break;
        case "eis": if (brei && k.z <= 0) k.eis = 0.25; break;
        case "matsch": if (brei && k.z <= 0) k.matsch = true; break;
        case "insel": if (k.q > o.q0 - W.breit && k.q < o.q1 + W.breit && k.z < 3) { q = k.q < o.q ? -1 : 1; k.q = q < 0 ? o.q0 - W.breit : o.q1 + W.breit; if (k.psi * q < 0) { if (k.v * M.abs(M.sin(k.psi)) > 8) { k.v *= 0.82; melde(z, "wand", k, -q); } k.psi = q * M.abs(k.psi) * 0.4 + q * 0.04; } } break;
        case "kiste": if (M.abs(k.q - q) < 1.9 && k.z < 2.6 && !(z.weg[o.id] > z.t)) { z.weg[o.id] = z.t + 2.2; var neu = null; if (k.dingT <= 0 && (!k.ding || !k.res)) { neu = los(z, k); k.dingT = 0.7; if (k.ding) k.res = neu; else k.ding = neu; } melde(z, "kiste", k, neu); } break;
        case "kristall": if (M.abs(k.q - q) < (k.magnet > 0 ? 7 : 1.75) && k.z < 3.4 && !(z.weg[o.id] > z.t)) { z.weg[o.id] = z.t + (z.art === "jagd" ? 1e9 : 12); k.kr = M.min(10, k.kr + 1); k.zahl.kr++; melde(z, "kristall", k, o.id); } break;
        case "ring": if (M.abs(k.q - q) < 2.3 && k.z > 0.35 && k.z < 5 && einmal(z, k, o)) { turbo(k, 1.3, 1.36); k.zahl.ringe++; k.kr = M.min(10, k.kr + 1); melde(z, "ring", k, k.zahl.ringe); kombo(z, k, "ring"); } break;
        case "wappen": if (M.abs(k.q - q) < 3 && k.z < 3 && !k.schild && einmal(z, k, o)) { k.schild = 1; melde(z, "wappen", k); } break;
        case "block": case "pendel": case "walze": if (M.abs(k.q - q) < o.r + W.breit && k.z < 2.2) { if (prall(z, k)) { k.v *= 0.4; } if (o.a === "block") k.q = q + M.sign(k.q - q || 1) * (o.r + W.breit); } break;
      } }
  }
  function x0(z, k, o) { var S = z.S, d = S.mod(k.s) - o.s; k.z = 0; if (d > o.l - k.v * DT * 1.6) { k.luft = true; k.hopp = 0; k.vz = o.h * grenz(k.v / 36, 0.55, 1.15); k.z = 0.05; k.trick = 0; melde(z, "rampe", k); } }

  /* ---------- Dinge aus den Kisten ---------- */
  R.DINGE = { schub: "Lichtschub", drei: "Dreifachschub", schild: "Prismaschild", blitz: "Funkenball", falle: "Klebstern", magnet: "Kristallmagnet", welle: "Schockwelle", jaeger: "Sternjäger", kette: "Kettenblitz" };
  /* wer hinten liegt, bekommt Stärkeres */
  var LOSE = [["falle", "falle", "schild", "schub", "magnet", "welle"], ["falle", "schild", "schub", "blitz", "magnet", "kette"], ["schub", "blitz", "blitz", "schild", "welle", "kette"], ["drei", "blitz", "drei", "welle", "schub", "jaeger", "kette"]];
  function los(z, k) { var d = wurf(z, k); return d === "jaeger" && (z.stufe < 1 && k.ki || z.art === "chef") ? "schub" : d; }
  function wurf(z, k) { var n = z.karts.length, l = z.art === "chef" && !k.ki && k.platz > 1 ? ["blitz", "blitz", "schub", "drei", "kette"] : LOSE[n < 2 ? 0 : M.min(3, M.floor((k.platz - 1) / n * 4))]; if (n < 2) return ["schub", "schild", "magnet"][M.floor(wuerfel(z) * 3)]; return l[M.floor(wuerfel(z) * l.length)]; }
  function benutze(z, k) {
    var d = k.ding; if (!d || k.dingT > 0) return; k.dingT = 0.25;
    if (d === "schub" || d === "drei") { turbo(k, 1.25, 1.42); k.drei = d === "drei" ? 2 : k.drei; k.ding = d === "drei" ? "drei2" : null; }
    else if (d === "drei2") { turbo(k, 1.25, 1.42); k.ding = "drei1"; } else if (d === "drei1") { turbo(k, 1.25, 1.42); k.ding = null; }
    else { k.ding = null; if (d === "schild") k.schild = 1; if (d === "magnet") k.magnet = 7; if (d === "falle") z.fallen.push({ id: z.nid++, s: k.s - 4, q: k.q, i: k.i, t: z.t }); if (d === "blitz") z.geschosse.push({ id: z.nid++, s: k.s + 3, q: k.q, i: k.i, v: M.max(62, k.v + 22), t: 0, ziel: vorne(z, k) }); if (d === "jaeger") { var e = erster(z, k); z.geschosse.push({ id: z.nid++, s: k.s + 3, q: k.q, i: k.i, v: 72, t: 0, ziel: e, art: 1 }); } if (d === "welle") { melde(z, "welle", k); z.karts.forEach(function (a) { if (a !== k && !a.fern && M.abs(a.s - k.s) < 22 && prall(z, a, 0.7)) k.zahl.treff++; }); } if (d === "kette") { melde(z, "kette", k); z.karts.forEach(function (a) { if (a !== k && !a.fern && a.s > k.s && a.s - k.s < 46 && prall(z, a, 0.65)) k.zahl.treff++; }); } }
    melde(z, "benutzt", k, d); if (!k.ding && k.res) { k.ding = k.res; k.res = null; }
  }
  R.benutze = benutze;
  /* der Sternjäger fliegt an allen vorbei zum Ersten */
  function erster(z, k) { var b = null; z.karts.forEach(function (a) { if (a !== k && !a.fertig && a.s > k.s && (!b || a.s > b.s)) b = a; }); return b ? b.i : -1; }
  function vorne(z, k) { var b = null; if (z.art === "chef" && !k.ki) { z.karts.forEach(function (a) { if (a.chef && a.s > k.s && a.s - k.s < 170) b = a; }); if (b) return b.i; } z.karts.forEach(function (a) { if (a !== k && !a.fertig && a.s > k.s && a.s - k.s < 160 && (!b || a.s < b.s)) b = a; }); return b ? b.i : -1; }
  function getroffen(z, a, i, g) { if (z.karts[i] && i !== a.i) { z.karts[i].zahl.treff++; if (!z.karts[i].fern) kombo(z, z.karts[i], "treffer"); } z.e.push({ a: "getroffen", i: a.i, x: i, g: g }); }
  function flieger(z) {
    z.geschosse = z.geschosse.filter(function (g) { g.t += DT; g.s += g.v * DT; var a = z.karts[g.ziel], x; if (a && a.s > g.s - 4) g.q += grenz((a.q - g.q) * 5, -16, 16) * DT; else g.q *= 0.985; for (x = 0; x < z.karts.length; x++) { a = z.karts[x]; if (a.i !== g.i && !a.fern && (!g.art || a.i === g.ziel) && M.abs(a.s - g.s) < 2.4 && M.abs(a.q - g.q) < 2 && a.z < 2.4) { prall(z, a); getroffen(z, a, g.i, g.id); return false; } } return g.t < (g.art ? 14 : 3.6) && !(g.art && (g.ziel < 0 || z.karts[g.ziel].fertig)); });
    z.fallen = z.fallen.filter(function (g) { for (var x = 0; x < z.karts.length; x++) { var a = z.karts[x]; if (!a.fern && (a.i !== g.i || z.t - g.t > 1.2) && a.z < 1 && M.abs(z.S.mod(a.s - g.s + 5) - 5) < 1.7 && M.abs(a.q - g.q) < 1.8) { prall(z, a, 0.7); getroffen(z, a, g.i, g.id); return false; } } return z.t - g.t < 45; });
  }
  /* Karts schieben sich weg, der Schwerere gewinnt; dicht dahinter gibt es Windschatten */
  function paare(z) {
    var l = z.karts, i, j; for (i = 0; i < l.length; i++) for (j = i + 1; j < l.length; j++) { var a = l[i], b = l[j], ds = b.s - a.s, dq = b.q - a.q; if (z.t < 0) continue; if (M.abs(ds) < 13 && M.abs(ds) > 3 && M.abs(dq) < 1.9) { var h = ds > 0 ? a : b; if (h.v > 26 && !h.luft) { h.wind = M.min(1.2, h.wind + DT * 2); if (h.wind >= 1.15 && einmal(z, h, { id: "w" }, 4)) { turbo(h, 0.8, 1.22); melde(z, "wind", h); if (!h.fern) kombo(z, h, "wind"); } } }
      if (M.abs(ds) < W.lang * 1.15 && M.abs(dq) < W.breit * 1.75 && M.abs(a.z - b.z) < 1.4 && a.fall <= 0 && b.fall <= 0) { var ma = a.werte[6], mb = b.werte[6], sum = ma + mb, t = (W.breit * 1.75 - M.abs(dq)) * (dq < 0 ? -1 : 1); if (!a.fern) a.q -= t * mb / sum * 0.6; if (!b.fern) b.q += t * ma / sum * 0.6; if (einmal(z, a, { id: "k" + j }, 0.5)) { melde(z, "rempler", a, j); [[a, b], [b, a]].forEach(function (p) { if (!p[0].chef || p[1].ki || p[1].fern || p[1].turbo <= 0 || p[1].v <= p[0].v + 1) return; /* online rechnet der Gastgeber den Endgegner */ if (p[0].fern) melde(z, "ramme", p[1], p[0].i); else if (prall(z, p[0], 0.6)) p[1].zahl.treff++; }); } } }
  }
  function reihenfolge(z) { z.karts.slice().sort(function (a, b) { return a.fertig && b.fertig ? (z.nachZeit ? a.fertig - b.fertig : a.ziel - b.ziel) : a.fertig ? -1 : b.fertig ? 1 : b.s - a.s; }).forEach(function (k, i) { k.platz = i + 1; }); }

  /* ---------- Gegner: schauen voraus, driften in engen Kurven, passen den Pol an ---------- */
  R.ki = function (z, k) {
    var S = z.S, w = k.ki || { klug: 0.6 }, e = { l: 0, d: false, b: false, p: false, x: false }, vor = 9 + k.v * 0.42, kv = S.bei(S.k, k.s + vor), kn = S.bei(S.k, k.s + 5), b = S.bei(S.b, k.s + vor), ziel, i, j;
    ziel = grenz(kv * 170, -0.62, 0.62) * b + (w.lage || 0) * b * 0.3; ziel = grenz(ziel, -b * 0.75, b * 0.75);
    var a = M.floor(S.mod(k.s) / FACH), n = M.ceil(S.lang / FACH), best = 0;
    for (i = 0; i < 4; i++) { var f = S.fach[(a + i) % n]; if (!f) continue; for (j = 0; j < f.length; j++) { var o = f[j], d = S.mod(o.s - k.s); if (d > S.lang / 2) d -= S.lang; if (d < -o.l || d > 62) continue; var q = o.amp ? R.quer(o, z.t + d / M.max(10, k.v)) : o.q;
      if (o.gabel && d > 9) { /* Gabelung: mal Schild, mal Turbo */ if (best < 8) { ziel = ((k.i + k.runde) % 2 ? 1 : -1) * (b * 0.5); best = 8; } } else if (o.a === "loch" || o.a === "insel") { if (ziel > o.q0 - 2.4 && ziel < o.q1 + 2.4) { var li = o.q0 + b, re = b - o.q1; if (o.a === "loch" && li < 3 && re < 3) continue; ziel = M.abs(li - re) < 1 ? (k.q < o.q ? o.q0 - 2.8 : o.q1 + 2.8) : li > re ? o.q0 - 2.8 : o.q1 + 2.8; best = 9; } }
      else if (o.a === "block" || o.a === "pendel" || o.a === "walze") { if (M.abs(ziel - q) < o.r + 2.2 && d < 48) { ziel = q + (q > 0 ? -1 : 1) * (o.r + 2.8); best = 8; } }
      else if (o.a === "matsch") { if (best < 7 && ziel > o.q0 - 1.5 && ziel < o.q1 + 1.5) { ziel = o.q > 0 ? o.q0 - 2 : o.q1 + 2; } }
      else if (o.a === "rampe" && best < 6 && w.klug > 0.3) { ziel = grenz(ziel, o.q0 + 1, o.q1 - 1); best = 6; }
      else if ((o.a === "band" || o.a === "tor") && d > -2 && o.q1 - o.q0 < b * 1.5 && w.klug > 0.55) { /* halbe Bahn: lieber hinüberziehen als umschalten */ if (best < 5) { if (o.p === k.pol && d > 6 || k.q > o.q0 && k.q < o.q1 && d <= 6 && o.p === k.pol) { ziel = grenz(ziel, o.q0 + 1.6, o.q1 - 1.6); best = 5; } else if (d < 9 && k.q > o.q0 && k.q < o.q1 && !(k.vor[o.id] > z.t)) { e.p = true; ziel = grenz(ziel, o.q0 + 1.6, o.q1 - 1.6); best = 5; } } }
      else if ((o.a === "band" || o.a === "tor") && best < 5 && d > -2) { ziel = grenz(ziel, o.q0 + 0.6, o.q1 - 0.6); best = 5; if (d < 22 && k.pol !== o.p && !(k.vor[o.id] > z.t)) { if (w.klug > (o.id * 7 + k.i * 3 + k.runde) % 10 / 10) e.p = true; } }
      else if (o.a === "ring" && best < 7 && w.klug > 0.6 && d > 0 && d < 40) { ziel = q; best = 6.5; } else if (o.a === "pad" && best < 4) { ziel = o.q; best = 4; } else if (o.a === "kiste" && best < 3 && !k.ding) { ziel = M.abs(q - k.q) < 4 ? q : ziel; best = 3; } else if (o.a === "kristall" && best < 2 && !(z.weg[o.id] > z.t)) { ziel = q; best = 2; }
    } }
    z.fallen.forEach(function (g) { var d = S.mod(g.s - k.s); if (d < 30 && M.abs(g.q - ziel) < 2.4) ziel = g.q + (g.q > 0 ? -3 : 3); });
    var soll = grenz((ziel - k.q) * 0.05, -0.42, 0.42), x = soll - k.psi; e.l = grenz(x * 3.4 + kn * 24, -1, 1);
    if (k.drift) { e.d = true; e.l = grenz((x + 0.13 * k.drift) * 4.5 - 0.35 * k.drift + kn * 14, -1, 1); if (M.abs(kn) < 0.0055 && k.stufe || kn * k.drift < -0.004 || (k.q * k.drift < -b * 0.75) || k.psi * k.drift > 0.55 || k.q * k.drift > b * 0.85 || S.def.offen && M.abs(k.q) > b * 0.68) e.d = false; }
    else if (w.klug > 0.15 && M.abs(kn) > 0.0125 && M.abs(kv) > 0.0105 && kn * kv > 0 && (!S.def.offen || M.abs(k.q) < b * 0.4) && k.v > 24 && best < 8 && k.eis <= 0 && !k.luft) { e.d = !k.dalt || !!k.will; e.l = M.sign(kn); }
    if (k.luft && k.hopp) { e.d = true; e.l = M.sign(k.will || kn); } if (k.luft && !k.hopp && k.z > 0.6 && w.klug > 0.4) e.d = true;
    if (k.ding && k.dingT <= 0 && z.t > 4) { var warte = (k.i * 37 + M.floor(z.t * 2)) % 9; if (/schub|drei/.test(k.ding) ? M.abs(kv) < 0.008 && !k.turbo : k.ding === "blitz" ? vorne(z, k) >= 0 && warte < 2 : k.ding === "falle" ? M.abs(kv) < 0.012 || warte < 1 : k.ding === "kette" ? z.karts.some(function (a) { return a !== k && a.s > k.s && a.s - k.s < 46; }) && warte < 3 : k.ding === "welle" ? z.karts.some(function (a) { return a !== k && M.abs(a.s - k.s) < 14; }) : warte < 1) e.x = true; }
    return e;
  };
  /* Gummiband: Gegner richten sich sanft nach dem besten Menschen */
  function band(z) { var h = null; z.karts.forEach(function (k) { if (!k.ki && (!h || k.s > h.s)) h = k; }); if (!h) return; z.karts.forEach(function (k) { if (!k.ki || k.fern) return; var d = k.s - h.s, g = k.ki.grund || 0.94, zug = k.ki.zug === undefined ? 0.07 : k.ki.zug; k.tempo = g * (1 - grenz(d / 130, -1, 1) * zug) * (k.chef && !k.chef.leben ? 0.955 : 1); }); }

  /* Eingaben: je Kart ein Satz oder nichts */
  R.schritt = function (z, ein) {
    z.e = []; z.t += DT; if (z.t < DT * 1.5 && z.start > 0) { z.t = -z.start; z.start = 0; }
    if (z.t >= 0 && !z.los) { z.los = true; melde(z, "los"); z.karts.forEach(function (k) { if (k.frueh >= 0.25 && k.frueh <= 1.15) { turbo(k, 1.2, 1.36); k.v = 16; melde(z, "blitzstart", k); } }); }
    band(z); z.karts.forEach(function (k) { if (k.fern) return; var e = k.ki || k.fertig ? R.ki(z, k) : ein && ein[k.i] || {}; if (z.t < 0) { k.frueh = (k.ki ? -z.t < 0.7 && k.ki.klug > 0.7 : e.d) ? (k.frueh || 0) + DT : 0; } fahre(z, k, e); });
    z.karts.forEach(function (k) { if (k.chef && !k.fern) chef(z, k); }); paare(z); flieger(z); uhr(z); reihenfolge(z); return z.e;
  };
  /* Endgegner: holt sichtbar aus, dann kommt sein Angriff. Drei Panzer; ohne Panzer wird er langsamer und greift seltener an */
  function chef(z, k) {
    var c = k.chef, S = z.S, i, h = null; if (z.t < 4 || k.fertig || k.dreh > 0 || k.fall > 0) return; z.karts.forEach(function (a) { if (!a.ki && !a.fertig && (!h || M.abs(a.s - k.s) < M.abs(h.s - k.s))) h = a; });
    if (c.lade > 0) { c.lade -= DT; if (c.lade > 0) return; c.n++; var art = c.nr === 6 ? 1 + c.n % 5 : c.nr, b = S.bei(S.b, k.s), n = z.nid;
      if (art === 1) for (i = -1; i <= 1; i++) z.fallen.push({ id: z.nid++, s: k.s - 5 - M.abs(i) * 2, q: k.q + i * 4, i: k.i, t: z.t });
      if (art === 2 && h) z.geschosse.push({ id: z.nid++, s: k.s + (h.s > k.s ? 3 : -3), q: k.q, i: k.i, v: h.s > k.s ? M.max(60, k.v + 18) : -14, t: 0, ziel: h.i });
      if (art === 3) { var frei = M.floor(wuerfel(z) * 5); for (i = 0; i < 5; i++) if (i !== frei) z.fallen.push({ id: z.nid++, s: k.s - 6, q: (i - 2) * b * 0.42, i: k.i, t: z.t }); }
      if (art === 4) for (i = 0; i < 5; i++) z.fallen.push({ id: z.nid++, s: k.s - 5 - i * 7, q: k.q * 0.5 + M.sin(c.n + i * 1.3) * b * 0.6, i: k.i, t: z.t });
      if (art === 5) { melde(z, "welle", k); z.karts.forEach(function (a) { if (a !== k && !a.fern && M.abs(a.s - k.s) < 17) prall(z, a, 0.7); }); }
      if (c.nr === 6 && c.n % 3 === 0) melde(z, "umpolen", k); if (c.nr === 6 && c.n % 3 === 0) z.karts.forEach(function (a) { if (!a.ki && !a.fern && a.schild <= 0) { a.pol = 1 - a.pol; a.polT = 0.4; melde(z, "umpol", a, a.pol); } });
      melde(z, "chefschlag", k, art); return; }
    c.t -= DT * (c.leben ? 1 : 0.5); if (c.t <= 0 && h && M.abs(h.s - k.s) < 90) { c.t = (z.stufe > 2 ? 4.4 : z.stufe > 1 ? 5.2 : 6.6) + wuerfel(z) * 2; c.lade = 0.95; melde(z, "cheflade", k, c.nr); }
  }
  /* Uhr der Sonderläufe */
  function uhr(z) { if (z.t < 0 || z.aus || !z.uhr) return; var k = z.mein === undefined ? z.karts.filter(function (a) { return !a.ki; })[0] : z.karts[z.mein]; if (k && k.fertig) return; var v = z.uhr; z.uhr = M.max(0, z.uhr - DT); if (M.ceil(z.uhr) < M.ceil(v) && z.uhr < 5) melde(z, "tick", k, M.ceil(z.uhr)); if (!z.uhr) { z.aus = "zeit"; melde(z, "zeitaus", k); } }
  R.fahre = fahre; return R;
});
