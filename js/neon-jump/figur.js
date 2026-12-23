/* Neon Jump · Kampagne: Pico und Luma. Beide aus denselben Teilen, mit Gelenken an Schulter, Ellbogen, Hüfte und Knie.
   Eine Haltung ist ein Satz Winkel; jede Haltung fliesst weich in die nächste. */
(function (root) {
  "use strict";
  /* je Anzug vier Farbsätze: Pico, Luma, Bo, Ria */
  function f(jacke, hell, hose, schuh, schal, auge) { return { jacke: jacke, hell: hell, hose: hose, schuh: schuh, schal: schal, auge: auge }; }
  var FARBEN = {
    funke: ["Funke", [f("#ff6a3c", "#ffb25e", "#3b2358", "#ffd24a", "#ffcf3f", "#fff3b0"), f("#16b9cc", "#7ff0e4", "#28306b", "#ff6fb0", "#ff5fa6", "#d6fff4"), f("#7a52e8", "#cdb8ff", "#2b2152", "#b6f25a", "#a2ee4a", "#f0ffd0"), f("#f4f1ff", "#ffffff", "#4a4488", "#ff4f5f", "#ff4457", "#ffd8dc")]],
    zucker: ["Zuckerwatte", [f("#ff8fc0", "#ffd3e6", "#5a3f8c", "#8fe6ff", "#8fe6ff", "#ffffff"), f("#a98bff", "#dccfff", "#3f4a8c", "#ffe58a", "#ffe58a", "#ffffff"), f("#8fe3c0", "#e0fff0", "#4a5a8c", "#ff9fc8", "#ff8fc0", "#ffffff"), f("#ffd9a0", "#fff6dc", "#8a5a8c", "#b79bff", "#b79bff", "#ffffff")]],
    wald: ["Waldlicht", [f("#7fbf3f", "#d3f08a", "#4a3524", "#ff9a4a", "#ff7a3c", "#fff6b8"), f("#1f9d7a", "#8ff0c4", "#2a3f3a", "#ffd24a", "#ffd24a", "#eaffd8"), f("#b06a3a", "#f2c890", "#3f4a26", "#9fe05a", "#9fe05a", "#fff0c8"), f("#e8dcb4", "#fffbe6", "#5a4a30", "#e0503c", "#e0503c", "#ffe0c0")]],
    frost: ["Frost", [f("#eaf4ff", "#ffffff", "#5a7fb8", "#3fb8ff", "#3fa8ff", "#8fe9ff"), f("#9fc8ff", "#e2f1ff", "#3a5490", "#ffffff", "#f4fbff", "#8fe9ff"), f("#5f7fe0", "#c4d4ff", "#26356e", "#8ff0ff", "#7fe8ff", "#d0f8ff"), f("#c8b8ff", "#f2ecff", "#4f4a96", "#ff8fc8", "#ff8fc8", "#ffe4f4")]],
    nacht: ["Mitternacht", [f("#3a3560", "#ff5f7a", "#1d1a38", "#ff5f7a", "#ff3f63", "#ff9aa8"), f("#2c4468", "#5ff0ff", "#17233f", "#5ff0ff", "#2fe0ff", "#a8f7ff"), f("#33404a", "#c6ff5a", "#182228", "#c6ff5a", "#b4f23c", "#e8ffb0"), f("#54325c", "#ffc84a", "#2a1834", "#ffc84a", "#ffb82a", "#ffe9a8")]],
    gold: ["Goldrausch", [f("#ffc83c", "#fff2b8", "#7a4312", "#ffffff", "#ff4a3c", "#ffffff"), f("#f2e6ce", "#ffffff", "#8a6420", "#ffc83c", "#ffc83c", "#fff2b0"), f("#c8742c", "#ffd9a0", "#4a2a14", "#fff0b0", "#3fd0c0", "#fff2c8"), f("#fff0a8", "#ffffff", "#9a5a2c", "#d04a8c", "#d04a8c", "#ffe0f0")]]
  };
  FARBEN.schwarz = ["Schatten", [0, 1, 2, 3].map(function () { return f("#160c28", "#4a2f8a", "#0e0820", "#22143f", "#6a3fff", "#ff5f8a"); })]; /* nur für den Schatten, nicht zur Wahl */
  root.JumpFigurNamen = ["Pico", "Luma", "Bo", "Ria"];
  root.JumpFigurFarben = FARBEN;
  /* Reihenfolge der Winkel. a/s/e Arm (Schwung, Abspreizen, Ellbogen), b/x/k/f Bein (Schwung, Abspreizen, Knie, Fuss), 1 links, 2 rechts */
  var NULL = { hy: 0, dreh: 0, rolle: 0, tilt: 0, twist: 0, neig: 0, kn: 0, kd: 0, kr: 0, a1: 0, s1: 0.16, e1: 0.3, a2: 0, s2: 0.16, e2: 0.3, b1: 0, x1: 0.04, k1: 0, f1: 0, b2: 0, x2: 0.04, k2: 0, f2: 0, sy: 1, z: 0 }, NAMEN = Object.keys(NULL);
  function mit(o) { var r = {}; NAMEN.forEach(function (n) { r[n] = o[n] === undefined ? NULL[n] : o[n]; }); return r; }
  var S = Math.sin, C = Math.cos;
  var H = {
    stand: function (z) { var a = S(z.t * 2.1); return mit({ hy: -0.012 + a * 0.012, tilt: 0.03, twist: S(z.t * 0.7) * 0.1, kn: a * 0.03, kd: S(z.t * 0.53) * 0.3, a1: 0.05 + a * 0.05, a2: -0.05 + a * 0.05, e1: 0.35, e2: 0.35, s1: 0.2 + a * 0.02, s2: 0.2 + a * 0.02, b1: 0.06, b2: -0.08, k1: 0.05, k2: 0.05, x1: 0.09, x2: 0.09 }); },
    /* ph läuft mit dem Weg, m 0..1 vom Gehen zum Rennen */
    lauf: function (z) {
      var p = z.ph, m = z.m, s = S(p), c = C(p), A = 0.45 + 0.6 * m;
      function bein(w) { var sw = S(w), vor = C(w); return [0.18 * m + A * sw, 0.18 + (0.55 + 1.1 * m) * Math.pow(Math.max(0, vor * 0.8 + 0.2), 1.3) + 0.25 * m * Math.max(0, -sw)]; }
      var l = bein(p), r = bein(p + Math.PI);
      return mit({ hy: -0.03 - 0.02 * m + Math.abs(c) * (0.03 + 0.07 * m), tilt: 0.08 + 0.3 * m, twist: -s * (0.12 + 0.24 * m), neig: c * 0.05, kn: -0.05 - 0.18 * m, kr: s * 0.05, a1: -s * (0.5 + 0.75 * m) + 0.1, a2: s * (0.5 + 0.75 * m) + 0.1, e1: 0.5 + 1.15 * m, e2: 0.5 + 1.15 * m, s1: 0.2, s2: 0.2, b1: l[0], k1: l[1], b2: r[0], k2: r[1], f1: 0.3 * Math.max(0, -s) * m, f2: 0.3 * Math.max(0, s) * m });
    },
    sprung: function () { return mit({ tilt: 0.12, kn: -0.2, a1: 2.35, s1: 0.75, e1: 0.2, a2: -0.8, s2: 0.5, e2: 0.6, b1: 1.25, k1: 1.5, b2: -0.45, k2: 0.35, f2: 0.6, hy: 0.02 }); },
    fall: function (z) { var w = S(z.t * 16) * 0.12; return mit({ tilt: -0.06, kn: 0.16, a1: 2.5 + w, s1: 1.05, e1: 0.25, a2: 2.3 - w, s2: 1.05, e2: 0.25, b1: 0.65, k1: 0.85, b2: -0.25, k2: 0.75, x1: 0.18, x2: 0.18, f1: 0.3, f2: 0.4 }); },
    gleiten: function (z) { var w = S(z.t * 5) * 0.07; return mit({ tilt: 0.22, neig: w, kn: -0.12, a1: 2.95, s1: 0.72 + w, e1: 0.05, a2: 2.95, s2: 0.72 - w, e2: 0.05, b1: 0.25 + w, k1: 0.55, b2: -0.35 - w, k2: 0.7, x1: 0.1, x2: 0.1, f1: 0.5, f2: 0.6 }); },
    kugel: function () { return mit({ tilt: 0.75, kn: 0.5, a1: 1.15, s1: 0.1, e1: 1.5, a2: 1.15, s2: 0.1, e2: 1.5, b1: 2.05, k1: 2.25, b2: 2.05, k2: 2.25, hy: 0.06 }); },
    dash: function () { return mit({ tilt: 1.12, kn: -0.85, a1: 2.05, s1: 0.05, e1: 0.05, a2: -0.55, s2: 0.25, e2: 0.2, b1: -0.35, k1: 0.15, b2: -0.62, k2: 0.5, f1: 0.7, f2: 0.7, hy: 0.16 }); },
    wand: function (z) { return mit({ tilt: -0.12, kn: -0.12, kd: -0.35, a1: 2.3, s1: 0.6, e1: 0.15, a2: 1.45, s2: 0.5, e2: 0.5, b1: 1.35, k1: 1.65, b2: 0.35, k2: 1.05, f1: -0.2, f2: -0.35, z: 0.1, hy: -0.02 + S(z.t * 30) * 0.008 }); },
    schiene: function (z) { var w = S(z.t * 7.3) * 0.16, q = S(z.t * 4.1) * 0.1; return mit({ hy: -0.16 + S(z.t * 11) * 0.012, tilt: 0.34, twist: 0.5, neig: w * 0.35, kd: 0.35, kn: -0.12, a1: 1.15 + w, s1: 0.75 + q, e1: 0.2, a2: -1.15 - w, s2: 0.7 - q, e2: 0.1, b1: 0.72, k1: 0.95, x1: 0.12, b2: -0.42, k2: 0.85, x2: 0.14, f1: 0.15, f2: 0.1 }); },
    /* zu zweit auf der Schiene: der hintere Arm greift nach dem anderen */
    paar: function (z) { var h = H.schiene(z); if (z.vorn) { h.a2 = -1.45; h.s2 = 0.35; h.e2 = 0.05; h.a1 = 2.5; h.s1 = 0.75; } else { h.a1 = 1.55; h.s1 = 0.25; h.e1 = 0.1; } return h; },
    blase: function (z) { var h = H.kugel(); h.dreh = 0; h.neig = S(z.t * 1.6) * 0.3; h.kn = 0.2; return h; },
    /* am Lichtring: beide Hände halten den Schal über dem Kopf, die Beine schwingen nach (z.w = Schwung) */
    seil: function (z) { var w = z.w || 0, q = S(z.t * 9) * 0.05; return mit({ hy: 0.03, tilt: -0.05 - w * 0.12, kn: -0.32, a1: 2.98, s1: -0.02, e1: 0.12, a2: 2.98, s2: -0.02, e2: 0.3, b1: 0.35 + w * 0.75 + q, k1: 0.55 - w * 0.25, b2: -0.1 + w * 0.65 - q, k2: 0.85 - w * 0.3, x1: 0.06, x2: 0.06, f1: 0.5, f2: 0.6, sy: 1.04 }); },
    /* Stampfer: Knie angezogen, Fäuste nach unten */
    stampf: function (z) { return mit({ hy: 0.05, tilt: 0.32, kn: 0.1, a1: 0.55, s1: 0.55, e1: 0.15, a2: 0.55, s2: 0.55, e2: 0.15, b1: 1.5, k1: 2.0, x1: 0.16, b2: 1.5, k2: 2.0, x2: 0.16, f1: 0.5, f2: 0.5, sy: 0.94 }); },
    /* am Tor warten: Arme verschränkt, Fuss tippt */
    warten: function (z) { var k = Math.max(0, S(z.t * 7)); return mit({ hy: -0.01, tilt: -0.04, kd: S(z.t * 0.8) * 0.5, kn: 0.05, a1: 0.95, s1: -0.22, e1: 1.75, a2: 0.85, s2: -0.22, e2: 1.85, b1: 0.12, k1: 0.05, b2: -0.05, k2: 0.05, x1: 0.1, x2: 0.12, f1: -0.4 * k }); },
    /* Glimmer hochhalten */
    hoch: function (z) { var h = S(z.t * 5) * 0.03; return mit({ hy: 0.02 + h, tilt: -0.12, kn: -0.42, a1: 2.85, s1: 0.18, e1: 0.15, a2: 2.85, s2: 0.18, e2: 0.15, b1: 0.05, x1: 0.12, x2: 0.12, sy: 1.03 }); },
    /* ---------- Gesten allein: z.p läuft 0..1, z.t frei ---------- */
    zeigen: function (z) { var w = S(z.t * 6) * 0.04; return mit({ tilt: 0.06, twist: 0.25, kd: 0.1, kn: -0.1, a1: 1.55 + w, s1: 0.1, e1: 0.05, a2: -0.25, s2: 0.35, e2: 1.2, b1: 0.25, k1: 0.15, b2: -0.2, x1: 0.1, x2: 0.12 }); },
    hinauf: function (z) { return mit({ tilt: -0.14, kn: -0.55, kd: S(z.t * 0.9) * 0.2, a1: 0.1, s1: 0.25, e1: 0.4, a2: 0.1, s2: 0.25, e2: 0.4, b1: 0.05, b2: -0.08, x1: 0.1, x2: 0.1 }); },
    schreck: function (z) { var w = S(z.t * 34) * 0.05; return mit({ hy: -0.1 + w * 0.4, tilt: -0.22, kn: -0.15, a1: 1.5 + w, s1: 0.55, e1: 1.85, a2: 1.5 - w, s2: 0.55, e2: 1.85, b1: 0.35, k1: 0.7, b2: -0.25, k2: 0.55, x1: 0.16, x2: 0.16 }); },
    zittern: function (z) { var w = S(z.t * 41) * 0.045; return mit({ hy: -0.2, tilt: 0.42, kn: 0.25, kd: w * 3, a1: 1.05 + w, s1: -0.18, e1: 2.1, a2: 1.05 - w, s2: -0.18, e2: 2.1, b1: 0.75, k1: 1.35, b2: 0.6, k2: 1.3, x1: 0.02, x2: 0.02, neig: w }); },
    sitzen: function (z) { var a = S(z.t * 2) * 0.03; return mit({ hy: -0.4, tilt: -0.12, kn: a, kd: S(z.t * 0.5) * 0.3, a1: -0.55, s1: 0.4, e1: 0.05, a2: -0.55, s2: 0.4, e2: 0.05, b1: 1.45 + a * 2, k1: 0.25, b2: 1.38 - a * 2, k2: 0.2, x1: 0.16, x2: 0.16, f1: -0.4, f2: -0.4 }); },
    schlafen: function (z) { var a = S(z.t * 1.5) * 0.04; return mit({ hy: -0.4 + a * 0.3, tilt: 0.12 + a, kn: 0.5 + a, kr: 0.3, a1: 0.5, s1: 0.1, e1: 1.1, a2: 0.5, s2: 0.1, e2: 1.1, b1: 1.5, k1: 0.35, b2: 1.42, k2: 0.3, x1: 0.16, x2: 0.16, f1: -0.3, f2: -0.3 }); },
    gitarre: function (z) { var s = S(z.t * 15), c = Math.abs(S(z.t * 5.8)); return mit({ hy: -0.12 + 0.08 * c, tilt: -0.22, kn: 0.35 * s * 0.5 + 0.1, kr: 0.2 * S(z.t * 5.8), a1: 1.15, s1: 0.85, e1: 0.9, a2: 0.75 + s * 0.35, s2: 0.1, e2: 1.5, b1: 0.75, k1: 0.9, b2: -0.35, k2: 0.75, x1: 0.25, x2: 0.25, twist: -0.3 }); },
    salut: function () { return mit({ tilt: -0.05, kn: -0.05, a1: 2.25, s1: 0.55, e1: 1.9, a2: -0.05, s2: 0.08, e2: 0.05 }); },
    denken: function (z) { return mit({ tilt: 0.05, kr: 0.22, kn: 0.05, kd: S(z.t * 0.8) * 0.2, a1: 1.15, s1: -0.1, e1: 2.05, a2: 0.75, s2: -0.3, e2: 1.7, b1: 0.05, b2: -0.05, x1: 0.09, x2: 0.12, f1: -0.35 * Math.max(0, S(z.t * 5)) }); },
    lachen: function (z) { var h = Math.abs(S(z.t * 11)); return mit({ hy: -0.06 + h * 0.035, tilt: 0.28 - h * 0.12, kn: -0.35 + h * 0.15, a1: 0.85, s1: -0.2, e1: 1.9, a2: 0.85, s2: -0.2, e2: 1.9, b1: 0.25, k1: 0.4, b2: 0.05, k2: 0.35, x1: 0.12, x2: 0.12 }); },
    pirouette: function (z) { return mit({ hy: 0.08, tilt: 0, kn: -0.2, a1: 2.95, s1: 0.1, e1: 0.35, a2: 2.95, s2: 0.1, e2: 0.35, b1: 0.9, k1: 1.9, x1: 0.35, b2: 0, k2: 0, f2: 0.8, sy: 1.05 }); },
    landen: function (z) { var p = Math.min(1, z.p || 0), q = 1 - p; return mit({ hy: -0.34 * q, tilt: 0.75 * q, kn: -0.35 * q, a1: 0.9 * q, s1: 0.3 + 0.35 * q, e1: 0.15, a2: -1.5 * q, s2: 0.35, e2: 0.15, b1: 1.35 * q, k1: 1.75 * q, b2: -0.35 * q, k2: 1.45 * q, x1: 0.2, x2: 0.15 }); },
    flug: function (z) { var w = S(z.t * 7) * 0.08; return mit({ tilt: 1.25, kn: -0.95, a1: 2.6 + w, s1: 0.5, e1: 0.05, a2: 2.6 - w, s2: 0.5, e2: 0.05, b1: -0.25 + w, k1: 0.25, b2: -0.35 - w, k2: 0.45, x1: 0.22, x2: 0.22, f1: 0.7, f2: 0.7, hy: 0.1 }); },
    /* ---------- Gesten zu zweit: z.i = 0 oder 1 sagt, wer welche Rolle hat ---------- */
    faust: function (z) { var p = z.p || 0, v = Math.min(1, p * 5) * (p < 0.42 ? 1 : Math.max(0, 1 - (p - 0.42) * 7)), n = p > 0.45 ? S((p - 0.45) * 40) * 0.35 : 0; return mit({ tilt: 0.1 * v - 0.06, twist: -0.35 * v, a1: 1.55 * v + (1 - v) * (p > 0.45 ? 1.2 : 0), s1: 0.06 + Math.abs(n) * 0.6, e1: 0.05 + (1 - v) * 0.9, a2: p > 0.45 ? 1.2 : -0.3, s2: 0.2 + Math.abs(n) * 0.6, e2: 0.9, b1: 0.3 * v, k1: 0.35, b2: -0.25 * v, k2: 0.2, x1: 0.1, x2: 0.12, kr: n * 0.3 }); },
    umarmen: function (z) { var w = S(z.t * 3.4) * 0.09, i = z.i ? -1 : 1; return mit({ hy: 0.01 + Math.abs(w) * 0.2, tilt: 0.16, neig: w * i, kn: 0.05, kr: 0.28 * i, a1: 1.35, s1: 0.28, e1: 0.85, a2: 1.6, s2: 0.28, e2: 0.85, b1: 0.12, k1: 0.15, b2: z.i ? -0.6 : -0.05, k2: z.i ? 1.2 : 0.1, x1: 0.08, x2: 0.08 }); },
    haende: function (z) { return mit({ tilt: -0.34, kn: 0.1, a1: 1.62, s1: 0.12, e1: 0.02, a2: 1.62, s2: 0.12, e2: 0.02, b1: 0.45 + S(z.t * 14) * 0.25, k1: 0.35, b2: 0.35 - S(z.t * 14) * 0.25, k2: 0.35, x1: 0.1, x2: 0.1 }); },
    huckepack: function (z) { return z.i ? mit({ hy: 0, tilt: 0.3, kn: -0.35, kr: S(z.t * 5) * 0.08, a1: 1.55, s1: 0.1, e1: 0.75, a2: z.t % 3 < 1.5 ? 2.9 : 1.55, s2: 0.25, e2: 0.4, b1: 1.05, k1: 1.15, x1: 0.5, b2: 1.05, k2: 1.15, x2: 0.5 }) : mit({ hy: -0.1, tilt: 0.42, kn: -0.4, a1: -0.5, s1: 0.28, e1: 1.1, a2: -0.5, s2: 0.28, e2: 1.1, b1: 0.35, k1: 0.5, b2: -0.1, k2: 0.4, x1: 0.12, x2: 0.12 }); },
    ruecken: function (z) { var n = S(z.t * 3) * 0.04; return mit({ hy: -0.02, tilt: -0.1, kn: -0.02 + n, kr: 0.1, a1: 0.95, s1: -0.25, e1: 1.85, a2: 0.88, s2: -0.25, e2: 1.9, b1: 0.35, k1: 0.45, b2: -0.02, k2: 0.02, x1: 0.05, x2: 0.05 }); },
    schnick: function (z) { var p = z.p || 0, n = Math.min(3, p * 4.6), k = n < 3 ? Math.abs(S(n * Math.PI)) : 0, aus = p > 0.68, froh = aus && !z.i, h = aus ? Math.abs(S(z.t * 8)) : 0; return aus ? (froh ? mit({ hy: h * 0.25, a1: 2.95, s1: 0.8, a2: 2.95, s2: 0.8, e1: 0.15, e2: 0.15, k1: 0.4 * h, b1: 0.2 * h, x1: 0.15, x2: 0.15, kn: -0.2 }) : mit({ tilt: 0.45, kn: 0.55, a1: 0.35, s1: 0.05, e1: 0.05, a2: 0.35, s2: 0.05, e2: 0.05, b1: 0.05, x1: 0.06, x2: 0.06, hy: -0.03 })) : mit({ tilt: 0.12, twist: -0.2, a1: 0.95 + 0.55 * k, s1: 0.05, e1: 1.05 - 0.35 * k, a2: -0.15, s2: 0.25, e2: 1.5, b1: 0.2, k1: 0.15, b2: -0.15, x1: 0.1, x2: 0.1, hy: 0.03 * k }); },
    leiter: function (z) { return mit({ hy: -0.2, tilt: 0.5, kn: -0.7, a1: 0.95, s1: -0.05, e1: 0.75, a2: 0.95, s2: -0.05, e2: 0.75, b1: 0.75, k1: 1.25, b2: 0.55, k2: 1.2, x1: 0.24, x2: 0.24 }); },
    traeger: function () { return mit({ hy: -0.14, tilt: 0.1, kn: -0.55, a1: 2.95, s1: 0.72, e1: 0.1, a2: 2.95, s2: 0.72, e2: 0.1, b1: 0.5, k1: 0.95, b2: 0.35, k2: 0.95, x1: 0.2, x2: 0.2, sy: 0.9 }); },
    winken: function (z) { return mit({ hy: S(z.t * 9) * 0.02, tilt: -0.04, kr: S(z.t * 4.5) * 0.12, a1: 2.95, s1: 0.95 + S(z.t * 11) * 0.3, e1: 0.15, a2: -0.1, s2: 0.3, e2: 0.6, b1: 0.1, x1: 0.1, x2: 0.12 }); },
    klatsch: function (z) { var p = z.p, s = Math.min(1, p * 4) * (1 - Math.max(0, (p - 0.7) / 0.3)); return mit({ hy: S(Math.min(1, p * 1.4) * Math.PI) * 0.35, tilt: 0.05 * s, a1: 2.35 * s, s1: 0.45 * s + 0.1, e1: 0.1, a2: -0.5 * s, s2: 0.4, e2: 0.6, b1: 0.6 * s, k1: 0.9 * s, b2: -0.2 * s, k2: 0.3 * s, kn: -0.25 * s }); },
    jubel: function (z) { var h = Math.abs(S(z.t * 6.2)); return mit({ hy: h * 0.42, tilt: -0.08, kn: -0.25, a1: 2.95, s1: 0.75 + 0.3 * h, e1: 0.15, a2: 2.95, s2: 0.75 + 0.3 * h, e2: 0.15, b1: 0.35 * h, k1: 0.8 * h, b2: 0.2 * h, k2: 0.6 * h, x1: 0.12 + 0.2 * h, x2: 0.12 + 0.2 * h, sy: 0.95 + 0.07 * h }); },
    /* ---------- Gesten zu dritt und zu viert ---------- */
    reigen: function (z) { var k = S(z.t * 13); return mit({ hy: -0.03 + Math.abs(k) * 0.05, tilt: -0.16, kn: -0.05, a1: 0.35, s1: 1.32, e1: 0.1, a2: 0.35, s2: 1.32, e2: 0.1, b1: 0.35 + k * 0.4, k1: 0.45, b2: 0.35 - k * 0.4, k2: 0.45, x1: 0.1, x2: 0.1 }); },
    balance: function (z) { var w = S(z.t * 6 + (z.i || 0) * 1.4); return mit({ hy: -0.05, tilt: 0.08, neig: w * 0.14, kr: -w * 0.18, kn: -0.1, a1: 0.35, s1: 1.45 + w * 0.3, e1: 0.15, a2: 0.35, s2: 1.45 - w * 0.3, e2: 0.15, b1: 0.3, k1: 0.55, b2: 0.2, k2: 0.5, x1: 0.16, x2: 0.16 }); },
    rein: function (z) { return mit({ tilt: 0.38, kn: -0.42, a1: 1.75, s1: 0.02, e1: 0.05, a2: -0.35, s2: 0.35, e2: 0.7, b1: 0.35, k1: 0.35, b2: -0.3, k2: 0.25, x1: 0.1, x2: 0.12, hy: -0.03 + (z.h || 0) }); },
    ducken: function () { return mit({ hy: -0.27, tilt: 0.62, kn: -0.3, a1: -0.4, s1: 0.4, e1: 0.4, a2: -0.4, s2: 0.4, e2: 0.4, b1: 1.15, k1: 1.65, b2: 1.0, k2: 1.6, x1: 0.18, x2: 0.18 }); },
    /* Siegestanz im Takt, vier Figuren zu je zwei Schlägen */
    tanz: function (z) {
      var b = z.b, n = Math.floor(b / 2) % 4, s = S(b * Math.PI), c = Math.abs(C(b * Math.PI / 1)), g = z.i ? -1 : 1;
      if (n === 0) return mit({ hy: -0.1 * c, neig: 0.22 * s, tilt: 0.05, twist: 0.4 * s, a1: 1.6, s1: 0.4, e1: 1.6 + s * 0.6, a2: 1.6, s2: 0.4, e2: 1.6 - s * 0.6, k1: 0.5 * c, k2: 0.5 * c, b1: 0.25 * c, b2: 0.25 * c, x1: 0.2, x2: 0.2, kr: -0.2 * s });
      if (n === 1) return mit({ hy: 0.16 * c, neig: -0.1 * s, a1: s > 0 ? 2.8 : 0.2, s1: 0.8, e1: 0.15, a2: s > 0 ? 0.2 : 2.8, s2: 0.8, e2: 0.15, b1: s > 0 ? 0.9 : 0, k1: s > 0 ? 1.3 : 0, b2: s > 0 ? 0 : 0.9, k2: s > 0 ? 0 : 1.3, x1: 0.1, x2: 0.1, kr: 0.2 * s });
      if (n === 2) return mit({ hy: -0.18 + 0.06 * c, tilt: 0.25, twist: 0.7 * s * g, a1: 0.15, s1: 1.45, e1: 0.2, a2: 0.15, s2: 1.45, e2: 0.2, b1: 0.6, k1: 1.0, b2: -0.3, k2: 0.7, x1: 0.25, x2: 0.25, neig: 0.12 * s });
      return mit({ hy: 0.3 * c, tilt: -0.1, a1: 2.95, s1: 0.95 + 0.3 * s, e1: 0.1, a2: 2.95, s2: 0.95 - 0.3 * s, e2: 0.1, b1: 0.4 * c, k1: 0.9 * c, b2: 0.2 * c, k2: 0.9 * c, x1: 0.22, x2: 0.22, kn: -0.2 });
    },
    tot: function (z) { return mit({ dreh: 0, tilt: -0.5, kn: -0.4, a1: 2.0, s1: 1.2, e1: 0.2, a2: 1.9, s2: 1.2, e2: 0.2, b1: 0.8, k1: 0.4, b2: 0.3, k2: 0.6, x1: 0.5, x2: 0.5, hy: 0.1 }); }
  };

  root.JumpFigur = function (T, W, scene, i, satz) {
    var F = { g: new T.Group(), teile: [], i: i, P: mit({}), v: {}, t: i * 1.7 + 0.01 }, stoff = W.stoff({ rand: 0.75 }), kont = W.kontur(0.024), farbe;
    F.stoff = stoff; scene.add(F.g); F.g.rotation.order = "YXZ";
    var kugel = new T.SphereGeometry(1, 40, 28), sohle = W.drehform([[0, -1], [0.86, -1], [1, -0.4], [1, 0.4], [0.88, 1], [0, 1]], 28), klein = new T.SphereGeometry(1, 16, 12), torus = new T.TorusGeometry(1, 0.2, 14, 44), pivot, huefte, torso, kopf, arm, bein, zipf, zipf2, augen, schal;
    function gelenk(eltern, x, y, z) { var g = new T.Group(); g.position.set(x, y, z); eltern.add(g); return g; }
    function teil(g, bau) { var m = new T.Mesh(bau.fertig(), stoff), k = new T.Mesh(m.geometry, kont); m.frustumCulled = k.frustumCulled = false; g.add(m, k); F.teile.push(m); return m; }
    function baue(f) {
      farbe = f; F.farbe = f; F.g.clear(); F.teile.forEach(function (m) { m.geometry.dispose(); }); F.teile = []; var b, s;
      pivot = gelenk(F.g, 0, 0.74, 0); var unten = gelenk(pivot, 0, -0.74, 0); huefte = gelenk(unten, 0, 0.53, 0);
      b = W.bau(); b.rein(kugel, f.hose, [0, 0.02, 0], 0, [0.17, 0.13, 0.15]); teil(huefte, b);
      torso = gelenk(huefte, 0, 0.03, 0); b = W.bau();
      b.rein(W.drehform([[0, -0.03], [0.13, -0.02], [0.186, 0.05], [0.2, 0.16], [0.186, 0.27], [0.14, 0.36], [0, 0.42]], 22), f.jacke, 0, 0, [1, 1, 0.86]);
      b.rein(torus, f.hell, [0, 0.03, 0], [Math.PI / 2, 0, 0], [0.17, 0.148, 0.2]); /* Bund */
      b.rein(W.kiste(0.028, 0.27, 0.03, 0.012), f.auge, [0, 0.185, 0.166], [0.0, 0, 0], 1, 0.9); /* leuchtender Reissverschluss */
      b.rein(new T.OctahedronGeometry(0.042), f.auge, [0.092, 0.235, 0.152], [0, 0.45, 0], [0.8, 1.35, 0.5], 1); /* Funke auf der Brust */
      b.rein(kugel, f.hose, [0, 0.2, -0.185], 0, [0.135, 0.15, 0.095]); b.rein(torus, f.hell, [0, 0.2, -0.262], 0, [0.075, 0.075, 0.08]); b.rein(klein, f.auge, [0, 0.2, -0.262], 0, [0.062, 0.062, 0.04], 1); /* Rucksack mit Lichtkern */
      b.rein(torus, f.schal, [0, 0.4, 0], [Math.PI / 2 + 0.08, 0, 0], [0.135, 0.125, 0.42]); b.rein(torus, f.schal, [0, 0.355, 0.012], [Math.PI / 2 - 0.1, 0.12, 0], [0.155, 0.145, 0.38]); teil(torso, b);
      kopf = gelenk(torso, 0, 0.42, 0); b = W.bau();
      b.rein(kugel, f.jacke, [0, 0.305, -0.05], 0, [0.36, 0.352, 0.325]); b.rein(kugel, f.jacke, [0, 0.24, -0.09], 0, [0.3, 0.27, 0.29]);
      b.rein(torus, f.hell, [0, 0.285, 0.15], [-0.05, 0, 0], [0.285, 0.258, 0.34]); /* Kapuzenrand */
      b.rein(kugel, "#1a1233", [0, 0.283, 0.13], 0, [0.284, 0.257, 0.222]); /* Gesicht im Schatten */
      if (i === 1) { /* Luma: zwei spitze Ohren an der Kapuze */
        [-1, 1].forEach(function (s) { b.rein(W.drehform([[0.13, -0.05], [0.118, 0.04], [0.08, 0.15], [0.036, 0.235], [0, 0.258]], 14), f.jacke, [s * 0.205, 0.545, -0.02], [-0.08, 0, -s * 0.38], [1, 1.05, 0.72]); b.rein(W.drehform([[0.085, 0], [0.05, 0.11], [0.02, 0.17], [0, 0.185]], 10), f.hell, [s * 0.206, 0.56, 0.046], [-0.12, 0, -s * 0.38], [0.92, 1, 0.5]); });
      }
      if (i === 2) [-1, 1].forEach(function (s) { /* Bo: zwei runde Bärenohren */ b.rein(kugel, f.jacke, [s * 0.262, 0.565, -0.05], [0, 0, -s * 0.5], [0.138, 0.132, 0.092]); b.rein(kugel, f.hell, [s * 0.268, 0.572, 0.012], [0, 0, -s * 0.5], [0.086, 0.082, 0.05]); });
      teil(kopf, b); zipf2 = null;
      if (i === 3) { /* Ria: zwei lange Hasenohren, schwingen nach */
        [-1, 1].forEach(function (s) { var o = gelenk(kopf, s * 0.135, 0.56, -0.06); b = W.bau(); b.rein(W.schlauch([[0, -0.08, 0], [s * 0.02, 0.1, -0.02], [s * 0.05, 0.27, -0.06], [s * 0.1, 0.42, -0.16], [s * 0.15, 0.5, -0.28]], [0.075, 0.095, 0.1, 0.076, 0.004], 18, 14), f.jacke, 0, 0, [1, 1, 1]); b.rein(W.schlauch([[s * 0.01, 0.04, 0.066], [s * 0.035, 0.2, 0.056], [s * 0.07, 0.33, -0.008], [s * 0.105, 0.41, -0.085]], [0.028, 0.048, 0.042, 0.006], 12, 10), f.schal); teil(o, b); if (s < 0) zipf = o; else zipf2 = o; });
      } else if (!i) { /* Pico: Zipfel mit Leuchtkugel, schwingt nach */
        zipf = gelenk(kopf, 0, 0.56, -0.1); b = W.bau(); b.rein(W.schlauch([[0, -0.1, 0.06], [0, 0.07, -0.03], [0, 0.17, -0.16], [0, 0.15, -0.32], [0, 0.07, -0.42]], [0.23, 0.17, 0.11, 0.07, 0.04], 14, 12), f.jacke); b.rein(klein, f.auge, [0, 0.045, -0.445], 0, 0.068, 1); teil(zipf, b);
      } else zipf = null;
      augen = { offen: [], froh: [] };
      [-1, 1].forEach(function (s) {
        var a = new T.Mesh(kugelAuge(f.auge), stoff); a.position.set(s * 0.108, 0.29, 0.335); a.rotation.y = s * 0.3; kopf.add(a); augen.offen.push(a);
        b = W.bau(); b.rein(new T.TorusGeometry(0.062, 0.021, 8, 14, Math.PI), f.auge, 0, 0, [1, 1.05, 0.6], 1); a = new T.Mesh(b.fertig(), stoff); a.position.set(s * 0.112, 0.262, 0.338); a.rotation.y = s * 0.3; a.visible = false; kopf.add(a); augen.froh.push(a);
      });
      arm = [1, -1].map(function (s) {
        var o = gelenk(torso, s * 0.185, 0.315, 0), u; b = W.bau(); b.rein(W.kapsel(0.082, 0.07, 0.165), f.jacke); teil(o, b); u = gelenk(o, 0, -0.17, 0); b = W.bau();
        b.rein(W.kapsel(0.07, 0.066, 0.1), f.jacke); b.rein(torus, f.hell, [0, -0.115, 0], [Math.PI / 2, 0, 0], [0.066, 0.066, 0.12]); b.rein(kugel, "#fff4e2", [0, -0.19, 0.005], 0, [0.078, 0.088, 0.082]); b.rein(klein, "#fff4e2", [-s * 0.045, -0.165, 0.052], 0, [0.034, 0.05, 0.034]); teil(u, b); return { o: o, u: u };
      });
      bein = [1, -1].map(function (s) {
        var o = gelenk(huefte, s * 0.092, -0.01, 0), u, p; b = W.bau(); b.rein(W.kapsel(0.1, 0.082, 0.18), f.hose); teil(o, b); u = gelenk(o, 0, -0.19, 0); b = W.bau();
        b.rein(W.kapsel(0.082, 0.07, 0.14), f.hose); b.rein(torus, f.hell, [0, -0.15, 0], [Math.PI / 2, 0, 0], [0.07, 0.07, 0.16]); teil(u, b); p = gelenk(u, 0, -0.205, 0); b = W.bau();
        b.rein(kugel, f.schuh, [0, -0.045, 0.058], 0, [0.098, 0.078, 0.158]); b.rein(kugel, f.schuh, [0, -0.01, -0.01], 0, [0.085, 0.08, 0.09]); b.rein(sohle, "#ffffff", [0, -0.105, 0.052], 0, [0.096, 0.025, 0.163], 0.75); b.rein(sohle, "#ffffff", [0, 0.02, 0.108], [0.55, 0, 0], [0.052, 0.012, 0.032], 0.4); teil(p, b); return { o: o, u: u, p: p };
      });
      /* Schal: zwei Bänder, die im Wind nachlaufen */
      if (schal) schal.forEach(function (x) { scene.remove(x.m); x.m.geometry.dispose(); }); schal = [0, 1].map(function (n) { return band(n, f.schal); });
    }
    function kugelAuge(c) { var b = W.bau(); b.rein(kugel, c, 0, 0, [0.046, 0.08, 0.024], 1); return b.fertig(); }
    var N = 9;
    function band(n, c) {
      var g = new T.BufferGeometry(), k = [], j, uv = []; g.setAttribute("position", new T.BufferAttribute(new Float32Array(N * 6), 3)); for (j = 0; j < N - 1; j++) k.push(j * 2, j * 2 + 1, j * 2 + 2, j * 2 + 1, j * 2 + 3, j * 2 + 2); for (j = 0; j < N; j++) uv.push(0, j / (N - 1), 1, j / (N - 1)); g.setIndex(k); g.setAttribute("uv", new T.Float32BufferAttribute(uv, 2));
      var m = new T.Mesh(g, new T.ShaderMaterial({ side: T.DoubleSide, uniforms: { c: { value: new T.Color(c) }, u: { value: new T.Color(c).multiplyScalar(0.62) }, k: { value: new T.Color("#170d2b") } }, vertexShader: "varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}", fragmentShader: "uniform vec3 c,u,k;varying vec2 v;void main(){float r=abs(v.x-.5)*2.;vec3 f=mix(c,u,smoothstep(.1,.9,v.x)*.55);float s=step(.74,v.y)*step(fract(v.y*15.),.5);f=mix(f,vec3(1.),s*.55);f=mix(f,k,max(smoothstep(.68,.8,r),smoothstep(.955,.97,v.y)));gl_FragColor=vec4(f,1.);}" })); m.frustumCulled = false; scene.add(m);
      return { m: m, p: null, n: n, l: n ? 0.115 : 0.15 };
    }
    var anker = new T.Vector3(), q = new T.Vector3();
    function schwinge(dt) {
      torso.updateWorldMatrix(true, false);
      schal.forEach(function (x) {
        anker.set(x.n ? 0.07 : -0.05, 0.38, -0.15).applyMatrix4(torso.matrixWorld); var j, p;
        if (!x.p || Math.hypot(x.p[0][0] - anker.x, x.p[0][1] - anker.y) > 4) { x.p = []; for (j = 0; j < N; j++) x.p.push([anker.x - 0.03 * j, anker.y - x.l * j, anker.z - 0.04, anker.x, anker.y - x.l * j, anker.z]); }
        var h = Math.min(dt, 1 / 30), vx = (anker.x - x.p[0][0]) / Math.max(h, 1e-3), vy = (anker.y - x.p[0][1]) / Math.max(h, 1e-3), v = Math.min(1.4, Math.hypot(vx, vy) / 9); x.p[0][0] = anker.x; x.p[0][1] = anker.y; x.p[0][2] = anker.z;
        for (j = 1; j < N; j++) { p = x.p[j]; var ox = p[0], oy = p[1], oz = p[2], f = S(F.t * 13 - j * 1.05 + x.n * 1.8) * (6 + 26 * v) * j / N, d = 0.93; p[0] += (p[0] - p[3]) * d - vx * 0.12 * h; p[1] += (p[1] - p[4]) * d + (-15 + 11 * v + f) * h * h * 1.3; p[2] += (p[2] - p[5]) * d + S(F.t * 7 + j + x.n * 2) * 6 * h * h; p[3] = ox; p[4] = oy; p[5] = oz; if (F.boden !== null && p[1] < F.boden + 0.045) { p[1] = F.boden + 0.045; p[2] -= 0.4 * h; } }
        for (var r = 0; r < 5; r++) for (j = 1; j < N; j++) { var a = x.p[j - 1], b = x.p[j], dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], l = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-4, z = (l - x.l) / l; if (j === 1) { b[0] -= dx * z; b[1] -= dy * z; b[2] -= dz * z; } else { b[0] -= dx * z * 0.6; b[1] -= dy * z * 0.6; b[2] -= dz * z * 0.6; a[0] += dx * z * 0.4; a[1] += dy * z * 0.4; a[2] += dz * z * 0.4; } }
        var o = x.m.geometry.attributes.position; for (j = 0; j < N; j++) { p = x.p[j]; var c = x.p[Math.min(N - 1, j + 1)], e = x.p[Math.max(0, j - 1)], ux = c[0] - e[0], uy = c[1] - e[1], ul = Math.hypot(ux, uy) || 1e-4, w = (0.05 + 0.062 * Math.pow(j / (N - 1), 0.7)) * (1 - 0.18 * S(F.t * 5 + j * 0.8 + x.n)); o.setXYZ(j * 2, p[0] - uy / ul * w, p[1] + ux / ul * w, p[2] + 0.03 * x.n); o.setXYZ(j * 2 + 1, p[0] + uy / ul * w, p[1] - ux / ul * w, p[2] + 0.03 * x.n + 0.01); } o.needsUpdate = true;
      });
    }
    /* am Ring: beide Bänder laufen von den Händen hinauf zum Haken */
    F.seil = null;
    function spanne() { var a = F.ort("handl", anker), hx = F.seil[0], hy = F.seil[1], j; schal.forEach(function (x) { var o = x.m.geometry.attributes.position; x.p = null; for (j = 0; j < N; j++) { var u = j / (N - 1), px = a.x + (hx - a.x) * u, py = a.y + (hy - a.y) * u, ux = hx - a.x, uy = hy - a.y, l = Math.hypot(ux, uy) || 1, w = 0.085 - 0.03 * S(u * Math.PI), d = (x.n ? 1 : -1) * 0.1 * S(u * 9.5 + F.t * 4) ; o.setXYZ(j * 2, px - uy / l * (w + d), py + ux / l * (w + d), a.z + 0.05 * x.n); o.setXYZ(j * 2 + 1, px + uy / l * (w - d), py - ux / l * (w - d), a.z + 0.05 * x.n + 0.02); } o.needsUpdate = true; }); }
    F.boden = null;
    F.schalWeg = function () { schal.forEach(function (x) { x.p = null; }); };
    F.sicht = function (v) { F.g.visible = v; schal.forEach(function (x) { x.m.visible = v; }); };
    F.umziehen = function (n) { baue((FARBEN[n] || FARBEN.funke)[1][i % 4]); };
    /* blick: normal | froh | weit | fest | zu */
    F.blick = "normal"; var zwinkern = 2 + i, zv = 0;
    /* eine Bildzeit: Haltung n mit Angaben z ansteuern, r = wie schnell sie übernimmt */
    F.tick = function (dt, n, z, r) {
      z = z || {}; F.t += dt; z.t = F.t; var h = (H[n] || H.stand)(z), f = 1 - Math.exp(-dt * (r || 18)), P = F.P; NAMEN.forEach(function (k) { P[k] += (h[k] - P[k]) * f; });
      pivot.rotation.set(P.dreh + (z.salto || 0), 0, P.rolle); huefte.position.y = 0.53 + P.hy; huefte.position.z = P.z; huefte.rotation.set(0, 0, 0); torso.rotation.set(P.tilt, P.twist, P.neig, "YXZ"); kopf.rotation.set(P.kn - P.tilt * 0.55, P.kd - P.twist * 0.6, P.kr - P.neig * 0.5, "YXZ");
      [0, 1].forEach(function (s) { var g = s ? -1 : 1, a = s + 1; arm[s].o.rotation.set(-P["a" + a], 0, g * P["s" + a], "XZY"); arm[s].u.rotation.x = -P["e" + a]; bein[s].o.rotation.set(-P["b" + a], 0, g * P["x" + a], "XZY"); bein[s].u.rotation.x = P["k" + a]; bein[s].p.rotation.x = P["f" + a] + P["b" + a] * 0.35 - P["k" + a] * 0.32; });
      var y = P.sy, sq = z.druck || 0; y *= 1 - sq; pivot.scale.set(1 / Math.sqrt(y), y, 1 / Math.sqrt(y)); pivot.position.y = 0.74 * y;
      if (zipf) { zv += (-(F.zieh || 0) * 0.05 - zipf.rotation.x) * 180 * dt - zv * 9 * dt; zipf.rotation.x += zv * dt; zipf.rotation.x = Math.max(-0.8, Math.min(0.8, zipf.rotation.x)); if (zipf2) { zipf2.rotation.x += (zipf.rotation.x * 1.15 - zipf2.rotation.x) * Math.min(1, dt * 16); zipf.rotation.z = 0.1 + zv * 0.012; zipf2.rotation.z = -0.1 - zv * 0.012; } }
      zwinkern -= dt; if (zwinkern < -0.12) zwinkern = 1.6 + Math.random() * 3; var zu = zwinkern < 0 && F.blick === "normal" || F.blick === "zu", froh = F.blick === "froh";
      augen.offen.forEach(function (a, s) { a.visible = !froh; var k = F.blick === "weit" ? 1.28 : 1; a.scale.set(k, zu ? 0.12 : F.blick === "fest" ? 0.62 : k, 1); a.rotation.z = F.blick === "fest" ? (s ? 0.42 : -0.42) : 0; }); augen.froh.forEach(function (a) { a.visible = froh; });
      F.g.updateMatrixWorld(true); if (F.seil) spanne(); else schwinge(dt);
    };
    /* Ort eines Körperteils in der Welt */
    F.kopf = kopf; F.ort = function (was, v) { var g = was === "handl" ? arm[0].u : was === "handr" ? arm[1].u : was === "kopf" ? kopf : was === "fussl" ? bein[0].p : was === "fussr" ? bein[1].p : torso; return (v || q).set(0, was.indexOf("hand") === 0 ? -0.19 : was === "kopf" ? 0.3 : 0, 0).applyMatrix4(g.matrixWorld); };
    F.weg = function () { schal.forEach(function (x) { scene.remove(x.m); x.m.geometry.dispose(); x.m.material.dispose(); }); scene.remove(F.g); F.teile.forEach(function (m) { m.geometry.dispose(); }); stoff.dispose(); kont.dispose(); };
    F.umziehen(satz || "funke"); return F;
  };
  root.JumpFigur.H = H;
})(window);
