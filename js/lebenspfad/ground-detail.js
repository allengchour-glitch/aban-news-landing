/* Lebenspfad: Bodendetails entlang des Wegs — Grasbüschel, Blüten, Kiesel und kleine Dinge je Lebenskapitel.
   Rein dekorativ und zustandslos: eigener Hash, kein Einfluss auf Spiel- oder Netzwerk-Zufall.
   Abstandsregeln (in Einheiten der Welt): niedriger Bewuchs bleibt ausserhalb der Feldringe und des Wegbands,
   alles, was höher als ein Schuh ist, steht so weit weg, dass auch vier Autos auf einem Feld es nicht berühren. */
(function (global) {
  "use strict";
  function hash(a, b) {
    var n = Math.imul(a + 7919, 374761393) ^ Math.imul(b + 104729, 668265263);
    n = Math.imul(n ^ (n >>> 13), 1274126177);
    return ((n ^ (n >>> 16)) >>> 0) / 4294967296;
  }
  function segDist(px, pz, s) {
    var dx = s.bx - s.ax, dz = s.bz - s.az, t = ((px - s.ax) * dx + (pz - s.az) * dz) / (dx * dx + dz * dz || 1);
    t = Math.max(0, Math.min(1, t));
    return Math.hypot(px - s.ax - dx * t, pz - s.az - dz * t);
  }

  global.LPGroundDetail = function (THREE, options) {
    var scene = options.scene, fields = options.fields || [], lanes = options.lanes || [];
    var groundY = options.terrainHeight, coarse = !!options.coarse, chapters = options.chapters || [];
    var avoid = (options.avoid || []).map(function (a) { return { x: a.x, z: a.z, r: a.r }; });
    var bounds = options.bounds || { x0: -222, x1: 262, z0: -97, z1: 97 };
    var chapterOfField = options.chapterOfField || function (i) { return Math.min(7, Math.floor(i / 18)); };
    var density = coarse ? 0.42 : 1, PROP_SCALE = 1.4;

    // --- schnelle Abstandsabfragen -------------------------------------------------------------
    var CELL = 10, fieldGrid = {}, laneGrid = {}, avoidGrid = {};
    function put(grid, x, z, r, item) {
      for (var gx = Math.floor((x - r) / CELL); gx <= Math.floor((x + r) / CELL); gx++)
        for (var gz = Math.floor((z - r) / CELL); gz <= Math.floor((z + r) / CELL); gz++) {
          var k = gx + "," + gz; (grid[k] || (grid[k] = [])).push(item);
        }
    }
    fields.forEach(function (f, i) { put(fieldGrid, f.x, f.z, 9, { x: f.x, z: f.z, i: i, m: f.type === "m" }); });
    lanes.forEach(function (s) {
      var cx = (s.ax + s.bx) / 2, cz = (s.az + s.bz) / 2, r = Math.hypot(s.bx - s.ax, s.bz - s.az) / 2 + 6;
      put(laneGrid, cx, cz, r, s);
    });
    avoid.forEach(function (a) { put(avoidGrid, a.x, a.z, a.r + 3, a); });
    function cellOf(grid, x, z) { return grid[Math.floor(x / CELL) + "," + Math.floor(z / CELL)] || []; }
    function nearestField(x, z) {
      var best = null, bd = 1e9, list = cellOf(fieldGrid, x, z);
      for (var i = 0; i < list.length; i++) { var d = Math.hypot(x - list[i].x, z - list[i].z) - (list[i].m ? 0.6 : 0); if (d < bd) { bd = d; best = list[i]; } }
      return { d: bd, f: best };
    }
    function laneDist(x, z) {
      var bd = 1e9, list = cellOf(laneGrid, x, z);
      for (var i = 0; i < list.length; i++) { var d = segDist(x, z, list[i]); if (d < bd) bd = d; }
      return bd;
    }
    function blocked(x, z, pad) {
      var list = cellOf(avoidGrid, x, z);
      for (var i = 0; i < list.length; i++) if (Math.hypot(x - list[i].x, z - list[i].z) < list[i].r + pad) return true;
      return false;
    }

    // --- Farben je Kapitel ---------------------------------------------------------------------
    var C = function (hex) { return new THREE.Color(hex); };
    var grass = [0x4f9a3d, 0x3f9450, 0x7fa83a, 0xb89a3e, 0xc08a3c, 0xb8763a, 0x9a6a34, 0xc9d6dc];
    var bloom = [
      [0xff8fb1, 0xffd45e, 0xffffff, 0x8fc7ff], [0xffd45e, 0xff9f6b, 0xffffff, 0xb49cff],
      [0xb49cff, 0xffffff, 0xffe27a, 0x7fd4c1], [0xff9f6b, 0xffe27a, 0xfff4d6, 0xf27d7d],
      [0xff6f91, 0xffb3c7, 0xfff0f4, 0xffc66b], [0xff7a5c, 0xffc66b, 0xfff0d9, 0xe86a8a],
      [0xd9822b, 0xe9b44c, 0xb5562f, 0xf2d9a0], [0xffffff, 0xd9ecf7, 0xbfdff0, 0xf4f9fc]];
    var stone = [0x9aa39c, 0x8d968f, 0xb3b9ae, 0xa59f92];
    var toy = [0xff6b6b, 0x4dabf7, 0xffd43b, 0x69db7c, 0xda77f2];
    var paper = [0xe8d9b8, 0xc9b28a, 0xb7c9d6, 0xd6b7b7];

    // --- Geometrien (klein, wenige Dreiecke) ---------------------------------------------------
    function tuftGeometry() {
      var pos = [], blades = [[0, 0.03, 0.36, 0.1], [2.1, 0.028, 0.3, -0.12], [4.2, 0.026, 0.25, 0.08], [1.0, 0.022, 0.2, 0.14], [3.2, 0.024, 0.28, -0.06]];
      blades.forEach(function (b, k) {
        var a = b[0], ca = Math.cos(a), sa = Math.sin(a), ox = Math.cos(a * 1.7 + k) * 0.05, oz = Math.sin(a * 1.3 + k) * 0.05;
        var w = b[1] * 2.2, h = b[2], lean = b[3];
        pos.push(ox - ca * w, 0, oz - sa * w, ox + ca * w, 0, oz + sa * w, ox + (-sa) * lean + ca * lean * 0.3, h, oz + ca * lean + sa * lean * 0.3);
      });
      var g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals();
      // Normalen nach oben: Büschel wirken hell und gleichmässig, auch von hinten
      var n = g.attributes.normal; for (var i = 0; i < n.count; i++) n.setXYZ(i, 0, 1, 0);
      return g;
    }
    var geo = {
      tuft: tuftGeometry(),
      head: (function () { var g = new THREE.OctahedronGeometry(0.085, 0); g.scale(1, 0.6, 1); g.translate(0, 0.27, 0); return g; })(),
      pebble: (function () { var g = new THREE.IcosahedronGeometry(0.17, 0); g.scale(1, 0.55, 0.85); g.translate(0, 0.05, 0); return g; })(),
      ball: new THREE.SphereGeometry(0.5, coarse ? 7 : 10, coarse ? 5 : 7),
      box: new THREE.BoxGeometry(1, 1, 1),
      cone: (function () { var g = new THREE.ConeGeometry(0.5, 1, 7); g.translate(0, 0.5, 0); return g; })()
    };
    var lists = { tuft: [], head: [], pebble: [], ball: [], box: [], cone: [] };
    var placements = [], rejected = 0;
    function push(type, x, y, z, sx, sy, sz, ry, color, rx, rz) {
      lists[type].push({ x: x, y: y, z: z, sx: sx, sy: sy, sz: sz, ry: ry || 0, rx: rx || 0, rz: rz || 0, c: color });
    }
    function shade(hex, k, tint) { var c = C(hex); c.multiplyScalar(k); if (tint) c.lerp(tint, 0.18); return c; }

    // --- Streuen: um jedes Feld und entlang der Wege -------------------------------------------
    var RULE = { // Mindestabstand zum nächsten Feld (Mittelpunkt) und zur Wegmitte, Freiraum zu Bauten
      tuft: { field: 3.3, lane: 1.7, pad: 0.15 },
      head: { field: 3.9, lane: 2.3, pad: 0.4 },
      pebble: { field: 3.3, lane: 1.7, pad: 0.3 },
      prop: { field: 4.7, lane: 3.0, pad: 0.9 }
    };
    function spot(seed, lane, cx, cz, minD, spread) {
      var a = hash(seed, lane) * Math.PI * 2, t = hash(seed, lane + 1), d = minD + Math.pow(t, 1.55) * spread;
      return { x: cx + Math.cos(a) * d, z: cz + Math.sin(a) * d };
    }
    function ok(p, rule, extra) {
      if (p.x < bounds.x0 || p.x > bounds.x1 || p.z < bounds.z0 || p.z > bounds.z1) return false;
      var nf = nearestField(p.x, p.z); if (nf.d < rule.field) return false;
      if (laneDist(p.x, p.z) < rule.lane) return false;
      if (blocked(p.x, p.z, rule.pad + (extra || 0))) return false;
      return true;
    }
    function propSet(ci, x, y, z, seed) {
      var r = hash(seed, 91), col, s, ry = hash(seed, 92) * 6.283;
      if (ci === 0) { // Spielzeug: Bälle und Bauklötze
        if (r < 0.5) { s = 0.36 + hash(seed, 93) * 0.2; push("ball", x, y + s * 0.5, z, s, s, s, ry, C(toy[(hash(seed, 94) * toy.length) | 0])); return 0.3; }
        s = 0.3 + hash(seed, 93) * 0.14; push("box", x, y + s * 0.5, z, s, s, s, ry, C(toy[(hash(seed, 94) * toy.length) | 0]));
        if (hash(seed, 95) < 0.45) push("box", x + 0.05, y + s * 1.42, z - 0.03, s * 0.82, s * 0.82, s * 0.82, ry + 0.6, C(toy[(hash(seed, 96) * toy.length) | 0]));
        return 0.34;
      }
      if (ci === 1 || ci === 2) { // Bücherstapel
        var n = 2 + ((hash(seed, 93) * 3) | 0);
        for (var b = 0; b < n; b++) push("box", x + (hash(seed, 100 + b) - .5) * 0.06, y + 0.045 + b * 0.09, z + (hash(seed, 110 + b) - .5) * 0.06, 0.42, 0.085, 0.3, ry + (hash(seed, 120 + b) - .5) * 0.7, C(ci === 1 ? toy[(hash(seed, 130 + b) * toy.length) | 0] : paper[(hash(seed, 130 + b) * paper.length) | 0]));
        return 0.36;
      }
      if (ci === 3 || ci === 4) { // Stadt: Leitkegel und Kisten
        if (r < 0.5) { push("cone", x, y, z, 0.32, 0.5, 0.32, ry, C(0xf2793a)); push("box", x, y + 0.02, z, 0.44, 0.04, 0.44, ry, C(0x3b3f45)); return 0.34; }
        s = 0.42 + hash(seed, 93) * 0.16; push("box", x, y + s * 0.5, z, s * 1.15, s, s, ry, C(ci === 3 ? 0xb58b56 : 0xc77f8e)); return 0.48;
      }
      if (ci === 5) { // Gartenzaun-Stück
        var ca = Math.cos(ry), sa = Math.sin(ry);
        for (var k = -2; k <= 2; k++) push("box", x + ca * k * 0.26, y + 0.22, z - sa * k * 0.26, 0.07, 0.44 + (k % 2 ? 0 : 0.05), 0.05, ry, C(0xf6f1e4));
        push("box", x, y + 0.3, z, 1.22, 0.05, 0.035, ry, C(0xe9e2d0)); push("box", x, y + 0.14, z, 1.22, 0.05, 0.035, ry, C(0xe9e2d0));
        return 0.72;
      }
      if (ci === 6) { // Herbst: Kürbisse und Laubhaufen
        if (r < 0.55) { s = 0.4 + hash(seed, 93) * 0.22; push("ball", x, y + s * 0.36, z, s, s * 0.74, s, ry, C(r < 0.3 ? 0xe07b1f : 0xd9962e)); push("box", x, y + s * 0.74, z, 0.05, 0.1, 0.05, ry, C(0x5b6b2e)); return 0.34; }
        push("ball", x, y + 0.08, z, 0.9, 0.3, 0.8, ry, C(0xb5562f)); push("ball", x + 0.22, y + 0.1, z + 0.1, 0.6, 0.26, 0.6, ry, C(0xd9962e)); return 0.52;
      }
      // Winter: Schneehügel und kleine Schneemänner
      if (r < 0.6) { push("ball", x, y + 0.06, z, 1.1 + hash(seed, 93) * 0.6, 0.34, 0.9 + hash(seed, 94) * 0.5, ry, C(0xf6fafc)); return 0.75; }
      push("ball", x, y + 0.24, z, 0.56, 0.52, 0.56, ry, C(0xffffff)); push("ball", x, y + 0.62, z, 0.38, 0.36, 0.38, ry, C(0xfdfefe));
      push("cone", x + Math.sin(ry) * 0.18, y + 0.62, z + Math.cos(ry) * 0.18, 0.06, 0.16, 0.06, ry, C(0xf08a3c), Math.PI / 2, 0);
      return 0.36;
    }

    var perField = { clump: Math.max(1, Math.round(5 * density)), tuft: Math.round(14 * density), pebble: Math.round(5 * density), prop: coarse ? 1 : 2 };
    var CLUMP = { field: 4.3, lane: 2.7, pad: 0.9 }; // Mitte einer Insel; ihre Halme reichen höchstens 0,85 weit
    for (var fi = 0; fi < fields.length; fi++) {
      var f = fields[fi], ci = Math.max(0, Math.min(7, chapterOfField(fi))), seed = fi * 131 + 17;
      var tint = C(chapters[ci] && chapters[ci].ground !== undefined ? chapters[ci].ground : grass[ci]);
      var k, p, y, s, m, pal = bloom[ci];
      // Blumen- und Grasinseln: aus der Spielkamera gut sichtbar
      for (k = 0; k < perField.clump; k++) {
        p = spot(seed + k * 29, 71, f.x, f.z, CLUMP.field, 10.5);
        if (!ok(p, CLUMP)) { rejected++; continue; }
        var flowers = hash(seed + k, 72) < 0.72, n = 6 + ((hash(seed + k, 73) * 4) | 0), main = pal[(hash(seed + k, 74) * pal.length) | 0];
        for (m = 0; m < n; m++) {
          var ma = hash(seed + k * 31 + m, 75) * 6.283, md = Math.sqrt(hash(seed + k * 31 + m, 76)) * 0.85;
          var mx = p.x + Math.cos(ma) * md, mz = p.z + Math.sin(ma) * md, my = groundY(mx, mz), ms = 1.25 + hash(seed + k * 31 + m, 77) * 0.75;
          push("tuft", mx, my - 0.03, mz, ms, ms * (0.85 + hash(seed + k * 31 + m, 78) * 0.4), ms, hash(seed + k * 31 + m, 79) * 6.283,
            ci === 7 && m % 2 ? shade(0xe6eef2, 0.95) : shade(grass[ci], 0.62 + hash(seed + k * 31 + m, 80) * 0.3, tint));
          if (flowers && m < 5) { var hs = 1.5 + hash(seed + k * 31 + m, 81) * 0.8;
            push("head", mx, my + 0.02, mz, hs, hs, hs, ma, C(hash(seed + k * 31 + m, 82) < 0.7 ? main : pal[(hash(seed + k * 31 + m, 83) * pal.length) | 0])); }
        }
      }
      // einzelne Büschel füllen die Fläche
      for (k = 0; k < perField.tuft; k++) {
        p = spot(seed + k * 7, 1, f.x, f.z, RULE.tuft.field, 13);
        if (!ok(p, RULE.tuft)) { rejected++; continue; }
        y = groundY(p.x, p.z); s = 0.95 + hash(seed + k, 3) * 0.75;
        push("tuft", p.x, y - 0.02, p.z, s, s * (0.8 + hash(seed + k, 4) * 0.5), s, hash(seed + k, 5) * 6.283,
          ci === 7 && hash(seed + k, 8) < 0.5 ? shade(0xe6eef2, 0.9 + hash(seed + k, 9) * 0.1) : shade(grass[ci], 0.66 + hash(seed + k, 6) * 0.34, tint));
      }
      for (k = 0; k < perField.pebble; k++) {
        p = spot(seed + k * 11, 41, f.x, f.z, RULE.pebble.field, 12);
        if (!ok(p, RULE.pebble)) { rejected++; continue; }
        y = groundY(p.x, p.z); s = 0.9 + hash(seed + k, 43) * 1.5;
        push("pebble", p.x, y, p.z, s, s, s, hash(seed + k, 44) * 6.283, shade(stone[(hash(seed + k, 45) * stone.length) | 0], 0.9 + hash(seed + k, 46) * 0.2, ci === 7 ? C(0xffffff) : null));
        if (hash(seed + k, 47) < 0.4) push("pebble", p.x + 0.26 * s, y, p.z + 0.12 * s, s * 0.6, s * 0.6, s * 0.6, 1.3, shade(stone[(hash(seed + k, 48) * stone.length) | 0], 0.95));
      }
      for (k = 0; k < perField.prop; k++) {
        if (hash(seed + k, 60) > 0.7) continue;
        p = spot(seed + k * 17, 61, f.x, f.z, RULE.prop.field, 6.5);
        if (!ok(p, RULE.prop)) { rejected++; continue; }
        // nicht auf andere Dinge dieses Moduls stellen
        var clash = false; for (var pi = placements.length - 1; pi >= 0 && pi > placements.length - 40; pi--) if (Math.hypot(placements[pi].x - p.x, placements[pi].z - p.z) < placements[pi].r + 1.2) { clash = true; break; }
        if (clash) { rejected++; continue; }
        y = groundY(p.x, p.z);
        var start = {}; Object.keys(lists).forEach(function (t) { start[t] = lists[t].length; });
        var pr = propSet(ci, p.x, y, p.z, seed + k * 19) * PROP_SCALE;
        Object.keys(lists).forEach(function (t) { for (var q = start[t]; q < lists[t].length; q++) { var it = lists[t][q]; // um den Standpunkt vergrössern
          it.x = p.x + (it.x - p.x) * PROP_SCALE; it.z = p.z + (it.z - p.z) * PROP_SCALE; it.y = y + (it.y - y) * PROP_SCALE; it.sx *= PROP_SCALE; it.sy *= PROP_SCALE; it.sz *= PROP_SCALE; } });
        placements.push({ x: p.x, z: p.z, r: pr, chapter: ci, field: fi });
      }
    }

    // --- Instanzen bauen ------------------------------------------------------------------------
    var roots = [], stats = { instances: 0, triangles: 0, rejected: rejected, props: placements.length, coarse: coarse, types: {} };
    var dummy = new THREE.Object3D(), wind = { value: 0 }, CHUNK = 48;
    function sway(material) { // Halme und Blüten wiegen sich: Auslenkung wächst mit der Höhe, Phase aus dem Standort
      material.onBeforeCompile = function (shader) {
        shader.uniforms.lpTime = wind;
        shader.vertexShader = "uniform float lpTime;\n" + shader.vertexShader.replace("#include <begin_vertex>",
          "#include <begin_vertex>\n#ifdef USE_INSTANCING\n float lpPh = instanceMatrix[3].x * 0.37 + instanceMatrix[3].z * 0.23;\n float lpK = max(0.0, position.y) * 0.42;\n transformed.x += sin(lpTime * 1.6 + lpPh) * lpK;\n transformed.z += cos(lpTime * 1.1 + lpPh * 1.3) * lpK * 0.6;\n#endif");
      };
      material.customProgramCacheKey = function () { return "lp-ground-sway"; };
      return material;
    }
    function build(type, items, material, geometry, label) {
      var mesh = new THREE.InstancedMesh(geometry, material, items.length);
      mesh.name = "LPGroundDetail:" + type + (label || "");
      for (var i = 0; i < items.length; i++) {
        var it = items[i]; dummy.position.set(it.x, it.y, it.z); dummy.rotation.set(it.rx, it.ry, it.rz); dummy.scale.set(it.sx, it.sy, it.sz); dummy.updateMatrix();
        mesh.setMatrixAt(i, dummy.matrix); mesh.setColorAt(i, it.c);
      }
      mesh.instanceMatrix.needsUpdate = true; if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
      mesh.castShadow = false; mesh.receiveShadow = type !== "tuft" && type !== "head";
      scene.add(mesh); roots.push(mesh); return mesh;
    }
    Object.keys(lists).forEach(function (type) {
      var items = lists[type]; if (!items.length) return;
      var moving = type === "tuft" || type === "head";
      var material = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: type === "ball" || type === "box" ? 0.75 : 1, metalness: 0, flatShading: type !== "ball", side: type === "tuft" ? THREE.DoubleSide : THREE.FrontSide });
      if (moving) { // eigene räumliche Abschnitte: der allgemeine Abschnitts-Bündler lässt Materialien mit eigenem Shader aus
        sway(material); var cells = {};
        items.forEach(function (it) { var k = Math.floor(it.x / CHUNK) + "," + Math.floor(it.z / CHUNK); (cells[k] || (cells[k] = [])).push(it); });
        Object.keys(cells).forEach(function (k) {
          var part = cells[k], g = geo[type].clone(), cx = 0, cy = 0, cz = 0, r = 0;
          part.forEach(function (it) { cx += it.x; cy += it.y; cz += it.z; }); cx /= part.length; cy /= part.length; cz /= part.length;
          part.forEach(function (it) { r = Math.max(r, Math.hypot(it.x - cx, it.y - cy, it.z - cz)); });
          g.boundingSphere = new THREE.Sphere(new THREE.Vector3(cx, cy, cz), r + 1.5); // Instanzen stehen in Weltkoordinaten
          build(type, part, material, g, ":" + k).frustumCulled = true; // r128 schaltet das Ausblenden für InstancedMesh ab
        });
        stats.chunks = (stats.chunks || 0) + Object.keys(cells).length;
      } else build(type, items, material, geo[type]);
      var tris = (geo[type].index ? geo[type].index.count : geo[type].attributes.position.count) / 3;
      stats.types[type] = items.length; stats.instances += items.length; stats.triangles += tris * items.length;
    });
    return { roots: roots, stats: stats, placements: placements, rules: RULE, wind: wind };
  };
})(typeof window !== "undefined" ? window : globalThis);
