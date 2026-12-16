/* Lebenspfad: plastische Details an den Feldern.
   Je Feld ein Pflasterkranz um den Sockel, Kiesel und Grasbüschel am Fuss und ein kleines Wahrzeichen
   der Feldart (Münzstapel, Herz, Bücher, Ballone, Fragezeichen, Wegweiser, Zielflagge, Glücksrad, Pokal …).
   Alles statisch, ohne Zufall (fester Hash je Feld), in Abschnitten von 48 Einheiten gebündelt.
   Wahrzeichen stehen neben dem Laufweg und werden dem Abstandslöser als feste Körper gemeldet. */
(function (global) {
  "use strict";

  function LPFieldDetail(THREE, opt) {
    var fields = opt.fields, coarse = !!opt.coarse, COL = opt.colors || {};
    var th = opt.terrainHeight || function () { return 0; };
    var chapterOf = opt.chapterOfField || function () { return 0; };
    var lanes = opt.lanes || [], avoid = (opt.avoid || []).slice();
    var CELL = 48, cells = {}, tmp = new THREE.Color();
    var LANE_CLEAR = 2.25, ORN_R = 0.46, ORN_SC = 1.55;
    var GRASS = [0x4f9a3d, 0x3f9450, 0x7fa83a, 0xb89a3e, 0xc08a3c, 0xb8763a, 0x9a6a34, 0xe8eef2];

    function hash(a, b) { var s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); }
    function rgb(hex, k) { tmp.setHex(hex); k = k === undefined ? 1 : k; return [Math.min(1.6, tmp.r * k), Math.min(1.6, tmp.g * k), Math.min(1.6, tmp.b * k)]; }
    function mix(a, b, t) { return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; }
    function bucket(x, z, kind) { var k = Math.floor(x / CELL) + "," + Math.floor(z / CELL) + "|" + kind; return cells[k] || (cells[k] = { p: [], c: [], kind: kind }); }
    function segDist(px, pz, l) {
      var dx = l.bx - l.ax, dz = l.bz - l.az, t = ((px - l.ax) * dx + (pz - l.az) * dz) / (dx * dx + dz * dz || 1);
      t = Math.max(0, Math.min(1, t)); return Math.hypot(px - l.ax - dx * t, pz - l.az - dz * t);
    }
    function laneDist(px, pz) { var d = 1e9; for (var i = 0; i < lanes.length; i++) { var l = lanes[i]; if (Math.abs(l.ax - px) > 16 && Math.abs(l.bx - px) > 16) continue; var q = segDist(px, pz, l); if (q < d) d = q; } return d; }

    /* Zeichner: schreibt Dreiecke mit Eckfarben in den Abschnitt; Ursprung, Drehung um die Hochachse und Massstab je Ding. */
    function Pen(kind, ox, oy, oz, yaw, sc) {
      var B = bucket(ox, oz, kind), cs = Math.cos(yaw || 0), sn = Math.sin(yaw || 0); sc = sc || 1;
      function v(p, c) { B.p.push(ox + (p[0] * cs + p[2] * sn) * sc, oy + p[1] * sc, oz + (-p[0] * sn + p[2] * cs) * sc); B.c.push(c[0], c[1], c[2]); }
      function tri(a, b, c, k) { v(a, k); v(b, k); v(c, k); }
      function quad(a, b, c, d, k) { tri(a, b, c, k); tri(a, c, d, k); }
      var pen = {
        tri: tri, quad: quad,
        box: function (x, y, z, w, h, d, c, ry, ct) {
          var a = Math.cos(ry || 0), b = Math.sin(ry || 0), hw = w / 2, hd = d / 2;
          function P(sx, yy, sz) { return [x + sx * hw * a + sz * hd * b, yy, z - sx * hw * b + sz * hd * a]; }
          var y1 = y + h, q = [P(-1, y, -1), P(1, y, -1), P(1, y, 1), P(-1, y, 1), P(-1, y1, -1), P(1, y1, -1), P(1, y1, 1), P(-1, y1, 1)];
          quad(q[4], q[5], q[6], q[7], ct || c); quad(q[0], q[1], q[5], q[4], c); quad(q[1], q[2], q[6], q[5], c);
          quad(q[2], q[3], q[7], q[6], c); quad(q[3], q[0], q[4], q[7], c);
        },
        cyl: function (x, y, z, rt, rb, h, n, c, ct) {
          for (var i = 0; i < n; i++) {
            var a0 = i / n * 6.2832, a1 = (i + 1) / n * 6.2832, c0 = Math.cos(a0), s0 = Math.sin(a0), c1 = Math.cos(a1), s1 = Math.sin(a1);
            var b0 = [x + c0 * rb, y, z + s0 * rb], b1 = [x + c1 * rb, y, z + s1 * rb], t0 = [x + c0 * rt, y + h, z + s0 * rt], t1 = [x + c1 * rt, y + h, z + s1 * rt];
            if (rt > 0.001) { quad(b0, b1, t1, t0, c); tri([x, y + h, z], t0, t1, ct || c); } else tri(b0, b1, [x, y + h, z], c);
          }
        },
        ball: function (x, y, z, r, c, sy, n, m) {
          n = n || 7; m = m || 4; sy = sy || 1;
          for (var j = 0; j < m; j++) for (var i = 0; i < n; i++) {
            var p0 = j / m * Math.PI, p1 = (j + 1) / m * Math.PI, a0 = i / n * 6.2832, a1 = (i + 1) / n * 6.2832;
            var P = function (p, a) { return [x + Math.sin(p) * Math.cos(a) * r, y + Math.cos(p) * r * sy, z + Math.sin(p) * Math.sin(a) * r]; };
            var k = j === 0 ? mix(c, [1, 1, 1], 0.18) : (j === m - 1 ? mix(c, [0, 0, 0], 0.18) : c);
            if (j > 0) tri(P(p0, a0), P(p1, a0), P(p0, a1), k);
            if (j < m - 1) tri(P(p0, a1), P(p1, a0), P(p1, a1), k);
          }
        },
        /* flache Form in der x/y-Ebene (zur Kamera gewandt) mit Tiefe: Herz, Stern, Pfeil, Schild */
        prism: function (pts, cx, cy, z, depth, c, cs2) {
          var z0 = z - depth / 2, z1 = z + depth / 2, n = pts.length;
          for (var i = 0; i < n; i++) {
            var a = pts[i], b = pts[(i + 1) % n];
            tri([cx, cy, z1], [a[0], a[1], z1], [b[0], b[1], z1], c); tri([cx, cy, z0], [b[0], b[1], z0], [a[0], a[1], z0], cs2 || c);
            quad([a[0], a[1], z0], [b[0], b[1], z0], [b[0], b[1], z1], [a[0], a[1], z1], cs2 || c);
          }
        }
      };
      return pen;
    }

    var WHITE = [1, 1, 1], WOOD = rgb(0x8a5a3a), GOLD = rgb(0xffc21f), STONE = rgb(0xd7ccb8);
    function star(cx, cy, ro, ri, n) { var p = []; for (var k = 0; k < n * 2; k++) { var a = k * Math.PI / n + Math.PI / 2, q = k % 2 ? ri : ro; p.push([cx + Math.cos(a) * q, cy + Math.sin(a) * q]); } return p; }
    function heart(cx, cy, s) { var p = []; for (var k = 0; k < 16; k++) { var t = k / 16 * 6.2832; p.push([cx + s * 16 * Math.pow(Math.sin(t), 3) / 17, cy + s * (13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t)) / 17]); } return p; }

    /* Wahrzeichen je Feldart. Vorderseite zeigt nach +z (zur Kamera). Rückgabe: höchster Punkt (für Glitzern). */
    var ORN = {
      "g+": function (S, G) {
        S.cyl(-0.2, 0, 0.05, 0.17, 0.17, 0.34, 10, rgb(0xe0a514), rgb(0xffe07a));
        S.cyl(0.17, 0, 0.12, 0.17, 0.17, 0.2, 10, rgb(0xe0a514), rgb(0xffe07a));
        S.cyl(0.02, 0, -0.2, 0.17, 0.17, 0.5, 10, rgb(0xd49a10), rgb(0xffe07a));
        for (var k = 1; k < 5; k++) S.cyl(0.02, k * 0.1 - 0.012, -0.2, 0.176, 0.176, 0.012, 10, rgb(0xb8820a));
        S.ball(0.33, 0.2, -0.16, 0.2, rgb(0xc79a5a), 1, 7, 4); S.cyl(0.33, 0.36, -0.16, 0.1, 0.05, 0.09, 6, rgb(0xa87c40));
        G.prism(star(0.02, 0.66, 0.11, 0.045, 4), 0.02, 0.66, -0.2, 0.03, rgb(0xfff2b0));
        return 0.75;
      },
      "g-": function (S, G) {
        S.box(0, 0, 0, 0.08, 0.72, 0.08, WOOD);
        S.prism([[-0.34, 0.66], [0.34, 0.66], [0, 1.24]], 0, 0.86, 0.05, 0.05, rgb(0xff4d4d), rgb(0xc93030));
        S.prism([[-0.2, 0.73], [0.2, 0.73], [0, 1.07]], 0, 0.86, 0.08, 0.02, WHITE);
        S.box(0, 0.86, 0.09, 0.05, 0.14, 0.02, rgb(0x33323a)); S.box(0, 0.78, 0.09, 0.05, 0.045, 0.02, rgb(0x33323a));
        S.cyl(0.3, 0, 0.18, 0.13, 0.13, 0.035, 8, rgb(0xe0a514), rgb(0xffe07a)); S.cyl(-0.28, 0, 0.12, 0.11, 0.11, 0.035, 8, rgb(0xe0a514), rgb(0xffe07a));
        return 1.24;
      },
      "h": function (S, G) {
        S.box(0, 0, 0, 0.06, 0.62, 0.06, rgb(0xf0e8d8));
        S.prism(heart(0, 0.92, 0.34), 0, 0.92, 0, 0.14, rgb(0xff5db8), rgb(0xd93f96));
        G.prism(heart(-0.07, 0.99, 0.09), -0.07, 0.99, 0.08, 0.01, rgb(0xffd0ea));
        S.cyl(0.3, 0, 0.12, 0.15, 0.11, 0.2, 8, rgb(0xb8693a), rgb(0x6a4a2a));
        S.ball(0.24, 0.3, 0.12, 0.08, rgb(0xff8ac4)); S.ball(0.36, 0.33, 0.1, 0.08, rgb(0xffd166)); S.ball(0.31, 0.28, 0.2, 0.07, rgb(0xffffff));
        return 1.22;
      },
      "w": function (S, G) {
        S.box(0, 0, 0, 0.6, 0.11, 0.42, rgb(0x2f7dff), 0.12, rgb(0x5a9aff)); S.box(0.02, 0.02, 0.01, 0.57, 0.07, 0.44, rgb(0xf5efe0), 0.12);
        S.box(0, 0.11, 0, 0.54, 0.1, 0.38, rgb(0xff8c5a), -0.2, rgb(0xffa67a)); S.box(0.02, 0.13, 0.01, 0.51, 0.06, 0.4, rgb(0xf5efe0), -0.2);
        S.box(0, 0.21, 0, 0.46, 0.1, 0.34, rgb(0x3fb37a), 0.3, rgb(0x62cf96)); S.box(0.02, 0.23, 0.01, 0.43, 0.06, 0.36, rgb(0xf5efe0), 0.3);
        S.cyl(0.36, 0, -0.14, 0.035, 0.035, 0.52, 6, rgb(0xffd166)); S.cyl(0.36, 0.52, -0.14, 0, 0.035, 0.09, 6, rgb(0xe8c9a0)); S.cyl(0.36, -0.0, -0.14, 0.04, 0.04, 0.05, 6, rgb(0xff8ab0));
        S.ball(-0.02, 0.4, 0.02, 0.1, rgb(0xe8413a)); S.box(-0.02, 0.48, 0.02, 0.015, 0.06, 0.015, rgb(0x5a3a1a));
        G.prism(star(-0.02, 0.72, 0.1, 0.04, 4), -0.02, 0.72, 0.02, 0.03, rgb(0xcfe4ff));
        return 0.8;
      },
      "f": function (S, G) {
        S.box(0, 0, 0, 0.34, 0.26, 0.34, rgb(0x1fd97a), 0.2, rgb(0x5aeaa0));
        S.box(0, 0, 0, 0.36, 0.265, 0.08, rgb(0xffd166), 0.2); S.box(0, 0, 0, 0.08, 0.265, 0.36, rgb(0xffd166), 0.2);
        S.box(-0.1, 0.26, 0, 0.015, 0.78, 0.015, WHITE); S.box(0.12, 0.26, 0.02, 0.015, 0.56, 0.015, WHITE);
        S.ball(-0.1, 1.22, 0, 0.21, rgb(0x1fd97a), 1.15, 8, 5); S.ball(0.12, 1.0, 0.02, 0.19, rgb(0xffd166), 1.15, 8, 5);
        S.cyl(-0.1, 0.96, 0, 0.045, 0, 0.05, 5, rgb(0x16a85e)); S.cyl(0.12, 0.76, 0.02, 0.04, 0, 0.05, 5, rgb(0xd9a520));
        return 1.46;
      },
      "q": function (S, G) {
        S.box(0, 0, 0, 0.1, 0.2, 0.1, rgb(0x5a4a8a));
        S.box(0, 0.2, 0, 0.56, 0.56, 0.56, rgb(0x8a5aff), 0.0, rgb(0xa98aff));
        var z = 0.29, w = WHITE;
        G.box(0, 0.66, z, 0.26, 0.06, 0.02, w); G.box(0.11, 0.55, z, 0.06, 0.13, 0.02, w); G.box(0.05, 0.5, z, 0.16, 0.06, 0.02, w);
        G.box(0, 0.41, z, 0.06, 0.11, 0.02, w); G.box(0, 0.29, z, 0.07, 0.07, 0.02, w); G.box(-0.11, 0.6, z, 0.06, 0.08, 0.02, w);
        S.prism(star(0, 0.92, 0.13, 0.055, 5), 0, 0.92, 0, 0.05, rgb(0xffd166));
        return 1.05;
      },
      "x": function (S, G) {
        S.box(0, 0, 0, 0.08, 1.18, 0.08, WOOD); S.cyl(0, 1.18, 0, 0, 0.07, 0.08, 4, rgb(0x6a4428));
        S.prism([[-0.02, 0.86], [0.36, 0.86], [0.52, 0.97], [0.36, 1.08], [-0.02, 1.08]], 0.2, 0.97, 0.05, 0.05, rgb(0x1fc4c8), rgb(0x16989c));
        S.prism([[0.02, 0.56], [-0.36, 0.56], [-0.52, 0.67], [-0.36, 0.78], [0.02, 0.78]], -0.2, 0.67, 0.05, 0.05, rgb(0xfff2d8), rgb(0xd8c8a8));
        return 1.26;
      },
      "r": function (S, G) {
        S.box(-0.2, 0, 0, 0.05, 1.3, 0.05, rgb(0xf0e8d8));
        for (var a = 0; a < 4; a++) for (var b = 0; b < 3; b++) S.box(-0.175 + 0.07 + a * 0.14, 0.86 + b * 0.14, 0, 0.14, 0.14, 0.02, (a + b) % 2 ? rgb(0x26252c) : WHITE);
        S.cyl(0.26, 0, 0.14, 0.03, 0.17, 0.4, 8, rgb(0xff7a2a)); S.cyl(0.26, 0.14, 0.14, 0.105, 0.125, 0.06, 8, WHITE); S.box(0.26, 0, 0.14, 0.4, 0.03, 0.4, rgb(0xff7a2a));
        return 1.3;
      },
      "z": function (S, G) {
        S.box(0, 0, -0.06, 0.1, 0.62, 0.08, rgb(0x6a4a8a)); S.box(0, 0, -0.06, 0.44, 0.06, 0.24, rgb(0x6a4a8a));
        var cols = [0xd94fd0, 0xffd166, 0x1fc4c8, 0xff7a2a, 0x8a5aff, 0x1fd97a, 0xff5db8, 0x2f7dff], R = 0.4, cy = 0.82;
        for (var k = 0; k < 8; k++) { var a0 = k / 8 * 6.2832, a1 = (k + 1) / 8 * 6.2832, c = rgb(cols[k]);
          S.tri([0, cy, 0.02], [Math.cos(a0) * R, cy + Math.sin(a0) * R, 0.02], [Math.cos(a1) * R, cy + Math.sin(a1) * R, 0.02], c);
          S.quad([Math.cos(a0) * R, cy + Math.sin(a0) * R, -0.04], [Math.cos(a1) * R, cy + Math.sin(a1) * R, -0.04], [Math.cos(a1) * R, cy + Math.sin(a1) * R, 0.02], [Math.cos(a0) * R, cy + Math.sin(a0) * R, 0.02], rgb(0xf0e8d8));
          G.box(Math.cos(a0) * (R - 0.03), cy + Math.sin(a0) * (R - 0.03) - 0.015, 0.03, 0.03, 0.03, 0.015, WHITE); }
        G.prism(star(0, cy, 0.07, 0.07, 4), 0, cy, 0.04, 0.03, rgb(0xfff2b0));
        S.prism([[-0.07, 1.33], [0.07, 1.33], [0, 1.18]], 0, 1.28, 0.04, 0.04, rgb(0xe8413a));
        return 1.33;
      },
      "m": function (S, G) {
        S.cyl(0, 0, 0, 0.3, 0.36, 0.14, 8, STONE, rgb(0xe8dfcc)); S.cyl(0, 0.14, 0, 0.22, 0.26, 0.2, 8, rgb(0xc9bda6), rgb(0xe8dfcc));
        S.cyl(0, 0.34, 0, 0.05, 0.12, 0.14, 8, GOLD); S.cyl(0, 0.48, 0, 0.24, 0.07, 0.3, 10, rgb(0xffc21f), rgb(0xd49a10));
        S.cyl(0, 0.78, 0, 0.25, 0.24, 0.03, 10, rgb(0xffe07a));
        S.box(-0.3, 0.56, 0, 0.1, 0.035, 0.035, GOLD); S.box(-0.34, 0.56, 0, 0.035, 0.18, 0.035, GOLD); S.box(-0.3, 0.72, 0, 0.1, 0.035, 0.035, GOLD);
        S.box(0.3, 0.56, 0, 0.1, 0.035, 0.035, GOLD); S.box(0.34, 0.56, 0, 0.035, 0.18, 0.035, GOLD); S.box(0.3, 0.72, 0, 0.1, 0.035, 0.035, GOLD);
        G.prism(star(0, 1.02, 0.17, 0.07, 5), 0, 1.02, 0, 0.05, rgb(0xfff2b0));
        return 1.2;
      },
      "e0": function (S, G) { // Laterne
        S.cyl(0, 0, 0, 0.1, 0.14, 0.1, 6, rgb(0x4a4a56)); S.box(0, 0.1, 0, 0.07, 0.9, 0.07, rgb(0x4a4a56));
        S.box(0, 1.0, 0, 0.26, 0.04, 0.26, rgb(0x4a4a56)); G.box(0, 1.04, 0, 0.2, 0.24, 0.2, rgb(0xffe9a8), 0, rgb(0xfff6d8));
        S.cyl(0, 1.28, 0, 0, 0.2, 0.14, 4, rgb(0x3a3a46));
        return 1.42;
      },
      "e1": function (S, G) { // Kartenständer mit Stern
        S.box(-0.14, 0, -0.04, 0.04, 0.56, 0.04, WOOD); S.box(0.14, 0, -0.04, 0.04, 0.56, 0.04, WOOD); S.box(0, 0, -0.2, 0.04, 0.5, 0.04, WOOD);
        S.box(0, 0.24, 0.0, 0.46, 0.62, 0.03, rgb(0xfffaf0)); S.box(0, 0.22, 0.02, 0.5, 0.04, 0.06, WOOD);
        S.prism(star(0, 0.6, 0.15, 0.065, 5), 0, 0.6, 0.03, 0.02, rgb(0xe9c46a));
        S.box(0, 0.36, 0.02, 0.3, 0.025, 0.01, rgb(0xc9bda6)); S.box(0, 0.31, 0.02, 0.22, 0.025, 0.01, rgb(0xc9bda6));
        return 0.9;
      },
      "e2": function (S, G) { // Blumenkasten
        S.box(0, 0, 0, 0.62, 0.2, 0.3, rgb(0xb8763a), 0, rgb(0x6a4a2a)); S.box(0, 0.17, 0, 0.66, 0.04, 0.34, rgb(0x9a6030));
        var fc = [0xff5d7d, 0xffd166, 0xffffff, 0xa98aff, 0xff8ac4];
        for (var k = 0; k < 5; k++) { var x = -0.22 + k * 0.11, zz = (k % 2 ? 0.05 : -0.04), hh = 0.2 + (k * 37 % 5) * 0.03;
          S.box(x, 0.2, zz, 0.02, hh, 0.02, rgb(0x3f9450)); S.ball(x, 0.2 + hh + 0.04, zz, 0.06, rgb(fc[k]), 1, 6, 3); }
        return 0.5;
      }
    };

    var placements = [], byField = {}, tris = 0, stats = { fields: 0, ornaments: 0, skipped: 0, stones: 0, pebbles: 0, tufts: 0 };

    function neighbourGap(i) { var f = fields[i], d = 1e9; for (var j = 0; j < fields.length; j++) { if (j === i) continue; var g = Math.hypot(fields[j].x - f.x, fields[j].z - f.z) - (fields[j].rsock || 1.85); if (g < d) d = g; } return d; }
    function blocked(x, z, r) {
      var k; for (k = 0; k < avoid.length; k++) { var a = avoid[k]; if (Math.hypot(x - a.x, z - a.z) < a.r + r) return true; }
      for (k = 0; k < placements.length; k++) { var p = placements[k]; if (Math.hypot(x - p.x, z - p.z) < p.r + r + 0.3) return true; }
      return false;
    }

    for (var i = 0; i < fields.length; i++) {
      var f = fields[i], ty = f.type, rs = f.rsock || 1.85, y0 = f.yoff || 0, ch = Math.max(0, Math.min(7, chapterOf(i))), tc = rgb(COL[ty] === undefined ? 0xe9c46a : (ty === "e" ? 0xe9c46a : COL[ty]));
      stats.fields++;
      // --- Pflasterkranz um den Sockel -------------------------------------------------------------
      var gap = neighbourGap(i), ro = Math.min(rs + 0.3, gap - 0.04);
      if (ro > rs + 0.12) {
        var S0 = Pen("solid", f.x, y0, f.z, 0, 1), rm = (rs + ro) / 2, n = Math.max(10, Math.round(6.2832 * rm / (coarse ? 0.62 : 0.4)));
        for (var k = 0; k < n; k++) {
          var hk = hash(i * 3.1 + k, 7.7), a0 = (k + 0.07) / n * 6.2832, a1 = (k + 0.93) / n * 6.2832, top = 0.09 + hk * 0.035, r1 = ro - hash(k, i + 2.2) * 0.05;
          var base = mix(STONE, hk > 0.55 ? rgb(0xa99d86) : rgb(0xcfc4ae), 0.85), c = (k % 6 === 2) ? mix(base, tc, 0.38) : base, cd = mix(c, [0, 0, 0], 0.22);
          var A = [Math.cos(a0) * rs, top, Math.sin(a0) * rs], Bq = [Math.cos(a1) * rs, top, Math.sin(a1) * rs], C2 = [Math.cos(a1) * r1, top, Math.sin(a1) * r1], D = [Math.cos(a0) * r1, top, Math.sin(a0) * r1];
          S0.quad(A, Bq, C2, D, c); S0.quad(D, C2, [C2[0], -0.02, C2[2]], [D[0], -0.02, D[2]], cd);
          tris += 4; stats.stones++;
        }
        // dunkle Fuge unter den Steinen
        for (k = 0; k < n; k++) { var b0 = k / n * 6.2832, b1 = (k + 1) / n * 6.2832, dk = rgb(0x8a8272);
          S0.quad([Math.cos(b0) * rs, 0.075, Math.sin(b0) * rs], [Math.cos(b1) * rs, 0.075, Math.sin(b1) * rs], [Math.cos(b1) * (ro - 0.03), 0.075, Math.sin(b1) * (ro - 0.03)], [Math.cos(b0) * (ro - 0.03), 0.075, Math.sin(b0) * (ro - 0.03)], dk); tris += 2; }
      }
      // --- Wahrzeichen: freier Platz neben dem Weg, bevorzugt hinter dem Feld ----------------------
      var kind = ty === "e" ? (hash(i, 4.4) < 0.62 ? "e" + Math.floor(hash(i, 9.1) * 3) : null) : ty;
      if (kind && ORN[kind]) {
        var best = null;
        for (var d = rs + 1.05; d <= rs + 1.9 && !best; d += 0.2) {
          for (var s = 0; s < 24; s++) {
            var an = s / 24 * 6.2832, x = f.x + Math.cos(an) * d, z = f.z + Math.sin(an) * d, ld = laneDist(x, z);
            if (ld < LANE_CLEAR) continue;
            var ok = true; for (var j = 0; j < fields.length && ok; j++) if (j !== i && Math.hypot(fields[j].x - x, fields[j].z - z) < (fields[j].rsock || 1.85) + ORN_R * ORN_SC + 0.3) ok = false;
            if (!ok || blocked(x, z, ORN_R * ORN_SC + 0.15)) continue;
            var score = -Math.sin(an) * 1.2 + Math.min(ld, 3.2) * 0.25 - Math.abs(Math.cos(an)) * 0.15 + hash(i, s) * 0.05;
            if (!best || score > best.s) best = { s: score, x: x, z: z };
          }
        }
        if (best) {
          var gy = th(best.x, best.z) - 0.02, sc = ORN_SC * (kind === "m" ? 1.2 : 1);
          var topY = ORN[kind](Pen("solid", best.x, gy, best.z, 0, sc), Pen("glow", best.x, gy, best.z, 0, sc)) * sc;
          var pl = { x: best.x, z: best.z, r: ORN_R * sc, h: topY, y: gy, field: i, type: kind, body: { position: { x: best.x, y: gy, z: best.z } } };
          placements.push(pl); byField[i] = pl; stats.ornaments++;
        } else stats.skipped++;
      }
      // --- Kiesel und Büschel am Fuss ------------------------------------------------------------
      var np = coarse ? 4 : 10;
      for (k = 0; k < np; k++) {
        var pa = hash(i + 0.5, k * 1.7) * 6.2832, pd = rs + 0.5 + hash(k * 2.3, i + 1.1) * 0.55, px = f.x + Math.cos(pa) * pd, pz = f.z + Math.sin(pa) * pd;
        if (laneDist(px, pz) < 1.35 || blocked(px, pz, 0.2)) continue;
        var far = true; for (j = 0; j < fields.length && far; j++) if (j !== i && Math.hypot(fields[j].x - px, fields[j].z - pz) < (fields[j].rsock || 1.85) + 0.35) far = false;
        if (!far) continue;
        var py = th(px, pz) - 0.03, hp = hash(i * 1.3, k + 5.5);
        if (hp < 0.6 || coarse) {
          var pr = 0.09 + hp * 0.14, pc = mix(rgb(0xb9b2a4), rgb(0x8f8a80), hash(k, i * 0.7)); if (ch === 7) pc = mix(pc, WHITE, 0.6);
          Pen("solid", px, py, pz, pa, 1).ball(0, pr * 0.35, 0, pr, pc, 0.62, 6, 3); tris += 24; stats.pebbles++;
        } else {
          var gc = rgb(GRASS[ch], 0.95 + hash(k, i) * 0.2), T = Pen("solid", px, py, pz, pa, 1);
          if (ch === 7) { T.ball(0, 0.05, 0, 0.16, rgb(0xf4f8fb), 0.5, 6, 3); tris += 24; }
          else for (var b = 0; b < 4; b++) { var ba = b * 1.6 + hp * 3, bx = Math.cos(ba) * 0.07, bz = Math.sin(ba) * 0.07, bh = 0.2 + hash(b, k + i) * 0.16;
            T.tri([bx - 0.035, 0, bz], [bx + 0.035, 0, bz], [bx * 2.4, bh, bz * 2.4], b % 2 ? gc : mix(gc, [0, 0, 0], 0.15)); tris++; }
          stats.tufts++;
        }
      }
    }

    // --- Abschnitte zu Netzen ---------------------------------------------------------------------
    var solid = new THREE.MeshStandardMaterial({ color: 0xffffff, vertexColors: true, flatShading: true, roughness: 0.85, metalness: 0, envMapIntensity: 0.3, side: THREE.DoubleSide });
    var glow = new THREE.MeshBasicMaterial({ color: 0xffffff, vertexColors: true, side: THREE.DoubleSide });
    var roots = [], total = 0;
    Object.keys(cells).forEach(function (key) {
      var cl = cells[key]; if (!cl.p.length) return;
      var g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.Float32BufferAttribute(cl.p, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(cl.c, 3));
      g.computeVertexNormals(); g.computeBoundingSphere(); g.computeBoundingBox();
      var m = new THREE.Mesh(g, cl.kind === "glow" ? glow : solid);
      m.name = "LPFieldDetail:" + cl.kind + ":" + key.split("|")[0]; m.castShadow = cl.kind === "solid"; m.receiveShadow = cl.kind === "solid"; m.matrixAutoUpdate = false;
      opt.scene.add(m); roots.push(m); total += cl.p.length / 9;
    });
    stats.triangles = total; stats.chunks = roots.length;
    return { roots: roots, stats: stats, placements: placements, byField: byField, laneClear: LANE_CLEAR };
  }

  global.LPFieldDetail = LPFieldDetail;
})(window);
