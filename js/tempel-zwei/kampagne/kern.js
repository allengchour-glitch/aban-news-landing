/* Tempel der Zwei · Kampagne: Spielkern ohne Grafik.
   Läuft im Browser und in Node (Löser und Tests benutzen genau diese Regeln).
   Koordinaten in Feldern: (x|y), Feldmitte ist ganzzahlig. Figur 0 = Ember, 1 = Aqua. */
(function (root, make) {
  if (typeof module === "object" && module.exports) module.exports = make();
  else root.TempelKern = make();
})(typeof window === "undefined" ? this : window, function () {
  "use strict";
  var SPEED = 4.8, HALF = 0.27, GONG = 1.8, KESSEL = 5, FLUG = 0.95, DUO = 1.2;
  /* Fenster-Faktoren für die Stufe «Fluch des Tempels» (1 = normal). Das Duo-Fenster bleibt immer 1,2 s, sonst wäre es solo unlösbar. */
  var FEN = { gong: 1, kessel: 1 };
  function setFenster(g, k) { FEN.gong = g; FEN.kessel = k; }
  var DIRS = [[1, 0], [-1, 0], [0, 1], [0, -1]];
  /* Zeichen, die in jeder Karte dasselbe bedeuten */
  var FEST = {
    v: { t: "vines" }, i: { t: "ice" }, g: { t: "crust" }, S: { t: "shade" },
    "/": { t: "mirror", m: 0 }, "\\": { t: "mirror", m: 1 }, "=": { t: "grate" },
    E: { t: "exit", who: 0 }, A: { t: "exit", who: 1 }, "*": { t: "shard" }
  };
  /* Felder, auf denen man nie steht */
  var SOLID = { mirror: 1, grate: 1, lever: 1, duo: 1, timer: 1, gong: 1, kessel: 1, crystal: 1, light: 1, altar: 1, eye: 1, seed: 1 };
  var USABLE = { vines: 1, ice: 1, crust: 1, mirror: 1, lever: 1, duo: 1, timer: 1, gong: 1, kessel: 1, altar: 1, seed: 1 };
  var NURFEUER = { vines: 1, ice: 1 }, NURWASSER = { crust: 1, seed: 1 };

  function parse(def) {
    var rows = def.map, h = rows.length, w = 0, x, y;
    rows.forEach(function (r) { w = Math.max(w, r.length); });
    var L = { def: def, w: w, h: h, base: [], objs: [], at: {}, start: [null, null], blocks: [], shards: [], groups: {}, patrols: def.patrols || [] };
    for (y = 0; y < h; y++) for (x = 0; x < w; x++) {
      var c = rows[y][x] || " ", b = ".", o = (def.o && def.o[c]) || FEST[c];
      if (c === "#" || c === "O" || c === " " || c === "L" || c === "W") b = c;
      else if (c === "1" || c === "2") L.start[+c - 1] = [x, y];
      else if (c === "B") L.blocks.push([x, y]);
      else if (o) {
        var q = { k: L.objs.length, x: x, y: y, c: c };
        for (var p in o) q[p] = o[p];
        if (q.t === "bridge") b = " ";
        if (q.auf) b = q.auf;
        if (q.t === "shard") { q.n = L.shards.length; L.shards.push(q); }
        if (q.ch && (q.t === "seal" || q.t === "gong")) (L.groups[q.t + q.ch] = L.groups[q.t + q.ch] || []).push(q.k);
        L.objs.push(q); L.at[y * w + x] = q;
      } else if (c !== ".") throw Error("Unbekanntes Zeichen «" + c + "» in " + def.id);
      L.base.push(b);
    }
    L.duos = {}; L.objs.forEach(function (o) { if (o.t === "duo") (L.duos[o.ch] = L.duos[o.ch] || []).push(o.k); });
    L.eyes = L.objs.filter(function (o) { return o.t === "eye"; });
    L.doors = L.objs.filter(function (o) { return o.t === "door" || o.t === "bridge"; });
    L.seeds = L.objs.filter(function (o) { return o.t === "seed"; });
    /* Pflanzenbrücken: vom Samen aus über alle Abgrundfelder */
    L.seedTiles = {};
    L.seeds.forEach(function (s) {
      var px = s.x + s.dir[0], py = s.y + s.dir[1]; s.tiles = [];
      while (L.base[py * w + px] === " " && !L.at[py * w + px]) { s.tiles.push([px, py]); L.seedTiles[py * w + px] = s.k; px += s.dir[0]; py += s.dir[1]; }
      if (!s.tiles.length) throw Error("Samen ohne Abgrund in " + def.id);
    });
    if (!L.start[0] || !L.start[1]) throw Error("Startfeld fehlt in " + def.id);
    return L;
  }
  function create(L) {
    var st = { t: 0, h: [], dead: {}, on: {}, timer: {}, gong: {}, duo: {}, heat: {}, blocks: L.blocks.map(function (b) { return b.slice(); }),
      filled: {}, mir: {}, got: [], open: {}, lit: {}, eyes: L.eyes.map(function (e) { return { a: e.a0 || 0, p: 0, cold: 0 }; }),
      hits: 0, acts: 0, pushes: 0, won: false, ev: [] };
    for (var i = 0; i < 2; i++) st.h.push({ x: L.start[i][0], y: L.start[i][1], safe: L.start[i].slice(), cd: 0, fly: null, push: 0, tp: 0 });
    L.objs.forEach(function (o) { if (o.t === "mirror") st.mir[o.k] = o.m; });
    settle(L, st);
    st.ev = [];
    return st;
  }
  function tile(v) { return Math.round(v); }
  function idx(L, x, y) { return y * L.w + x; }
  function inside(L, x, y) { return x >= 0 && y >= 0 && x < L.w && y < L.h; }
  function blockAt(st, x, y) { for (var i = 0; i < st.blocks.length; i++) if (st.blocks[i] && st.blocks[i][0] === x && st.blocks[i][1] === y) return i; return -1; }
  function active(L, st, ch) { return !!(st.on[ch] || st.timer[ch] > 0 || st.lit[ch] || st.held && st.held[ch]); }

  /* Kann Figur i auf (x|y) stehen? Blöcke zählen nicht, die prüft der Aufrufer. */
  function walk(L, st, i, x, y) {
    if (!inside(L, x, y)) return false;
    var n = idx(L, x, y), b = L.base[n], o = L.at[n];
    if (b === "#" || b === "O") return false;
    if (o) {
      if (SOLID[o.t]) return false;
      if ((o.t === "vines" || o.t === "ice" || o.t === "crust") && !st.dead[o.k]) return false;
      if (o.t === "door" && !st.open[o.k]) return false;
      if (o.t === "bridge") return !!(st.open[o.k] || st.filled[n]);
    }
    if (st.filled[n]) return true;
    if (b === " ") return L.seedTiles[n] !== undefined && !!st.dead[L.seedTiles[n]];
    if (b === "L") return i === 0;
    if (b === "W") return i === 1;
    return true;
  }
  function free(L, st, i, x, y) { return walk(L, st, i, x, y) && blockAt(st, x, y) < 0; }
  function opaque(L, st, x, y) {
    if (!inside(L, x, y)) return true;
    var n = idx(L, x, y), b = L.base[n], o = L.at[n];
    if (b === "#" || b === "O") return true;
    if (blockAt(st, x, y) >= 0) return true;
    if (!o) return false;
    if (o.t === "vines" || o.t === "ice") return !st.dead[o.k];
    if (o.t === "door") return !st.open[o.k];
    return o.t === "crystal" || o.t === "mirror" || o.t === "light" || o.t === "kessel" || o.t === "altar" || o.t === "gong" || o.t === "eye";
  }
  /* Lichtstrahlen: Liste von Strecken und beleuchtete Kanäle */
  function beams(L, st) {
    var segs = [], lit = {}, hit = {};
    L.objs.forEach(function (l) {
      if (l.t !== "light" || (l.need && !l.need.every(function (c) { return active(L, st, c); }))) return;
      var x = l.x, y = l.y, d = l.dir.slice(), from = [x, y], n = 0;
      while (n++ < 200) {
        x += d[0]; y += d[1];
        if (!inside(L, x, y)) { segs.push([from[0], from[1], x, y]); break; }
        var o = L.at[idx(L, x, y)];
        if (o && o.t === "mirror") {
          segs.push([from[0], from[1], x, y]); from = [x, y];
          d = st.mir[o.k] ? [d[1], d[0]] : [-d[1], -d[0]];
          continue;
        }
        if (o && o.t === "crystal") { segs.push([from[0], from[1], x, y]); lit[o.ch] = 1; hit[o.k] = 1; break; }
        if (opaque(L, st, x, y)) { segs.push([from[0], from[1], x - d[0] * 0.5, y - d[1] * 0.5]); break; }
      }
    });
    return { segs: segs, lit: lit, hit: hit };
  }
  function pressed(L, st, o) {
    for (var i = 0; i < 2; i++) { var h = st.h[i]; if (h && !h.fly && tile(h.x) === o.x && tile(h.y) === o.y && (o.who === undefined || o.who === i)) return true; }
    return o.who === undefined && blockAt(st, o.x, o.y) >= 0;
  }
  /* Platten, Siegel, Licht und Tore bis zum ruhigen Zustand durchrechnen */
  function settle(L, st) {
    for (var r = 0; r < 5; r++) {
      var held = {}, changed = false;
      L.objs.forEach(function (o) { if (o.t === "plate" && pressed(L, st, o)) held[o.ch] = 1; });
      st.held = held;
      for (var g in L.groups) if (g.indexOf("seal") === 0) {
        var ch = g.slice(4);
        if (!st.on[ch] && L.groups[g].every(function (k) { return pressed(L, st, L.objs[k]); })) { st.on[ch] = 1; changed = true; st.ev.push({ k: "seal", ch: ch, o: L.groups[g] }); }
      }
      var b = beams(L, st); st.segs = b.segs; st.hit = b.hit;
      for (var c in b.lit) if (!st.lit[c]) { changed = true; st.ev.push({ k: "lit", ch: c }); }
      for (c in st.lit) if (!b.lit[c]) changed = true;
      st.lit = b.lit;
      L.doors.forEach(function (d) {
        var on = d.any ? d.any.some(function (c) { return active(L, st, c); }) : d.need.every(function (c) { return active(L, st, c); });
        if (d.inv) on = !on;
        if (!on && d.t === "door" && blockAt(st, d.x, d.y) >= 0) on = true; /* ein Stein hält das Tor offen */
        if (!!st.open[d.k] !== on) { st.open[d.k] = on; changed = true; st.ev.push({ k: on ? "open" : "close", o: d.k, x: d.x, y: d.y }); }
      });
      if (!changed) break;
    }
  }
  /* ---------- Auge ---------- */
  function sight(L, st, x0, y0, x1, y1) {
    var d = Math.hypot(x1 - x0, y1 - y0), n = Math.ceil(d / 0.12);
    var sx = tile(x0), sy = tile(y0);
    for (var i = 1; i < n; i++) {
      var x = tile(x0 + (x1 - x0) * i / n), y = tile(y0 + (y1 - y0) * i / n);
      if (x === sx && y === sy) continue;
      if (x === tile(x1) && y === tile(y1)) break;
      if (opaque(L, st, x, y)) return false;
    }
    return true;
  }
  function eyeOff(L, st, e) { return !!(e.off && e.off.every(function (c) { return active(L, st, c); })); }
  function lured(L, st) {
    for (var i = 0; i < 2; i++) { var h = st.h[i]; if (!h || h.fly) continue; var o = L.at[idx(L, tile(h.x), tile(h.y))]; if (o && o.t === "shade") return o; }
    return null;
  }
  function danger(L, st, x, y) {
    var o = L.at[idx(L, x, y)]; if (o && o.t === "shade") return false;
    return L.eyes.some(function (e) { return !eyeOff(L, st, e) && Math.hypot(e.x - x, e.y - y) <= e.r + 0.4 && [[0, 0], [0.2, 0], [-0.2, 0], [0, 0.2], [0, -0.2]].some(function (q) { return sight(L, st, e.x, e.y, x + q[0], y + q[1]); }); });
  }
  function patrolPos(p, t) {
    var len = 0, i, seg = [];
    for (i = 1; i < p.path.length; i++) { var d = Math.hypot(p.path[i][0] - p.path[i - 1][0], p.path[i][1] - p.path[i - 1][1]); seg.push(d); len += d; }
    var s = ((t + (p.off || 0)) * p.v) % (2 * len); if (s > len) s = 2 * len - s;
    for (i = 0; i < seg.length; i++) { if (s <= seg[i] || i === seg.length - 1) { var f = seg[i] ? Math.min(1, s / seg[i]) : 0; return [p.path[i][0] + (p.path[i + 1][0] - p.path[i][0]) * f, p.path[i][1] + (p.path[i + 1][1] - p.path[i][1]) * f]; } s -= seg[i]; }
  }
  function patrolOff(L, st, p) { return !!(p.off2 && active(L, st, p.off2)); }
  function onPatrol(L, x, y) {
    return L.patrols.some(function (p) {
      for (var i = 1; i < p.path.length; i++) {
        var a = p.path[i - 1], b = p.path[i], l2 = Math.pow(b[0] - a[0], 2) + Math.pow(b[1] - a[1], 2), f = l2 ? Math.max(0, Math.min(1, ((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / l2)) : 0;
        if (Math.hypot(x - a[0] - f * (b[0] - a[0]), y - a[1] - f * (b[1] - a[1])) < 1.05) return true;
      } return false;
    });
  }
  /* ---------- Bewegung ---------- */
  function fits(L, st, i, x, y) {
    for (var a = -1; a < 2; a += 2) for (var b = -1; b < 2; b += 2) if (!free(L, st, i, tile(x + a * HALF), tile(y + b * HALF))) return false;
    return true;
  }
  /* Bewegt Figur i. `schieben` ist falsch beim Gast: Steine verschiebt nur der Gastgeber. */
  function move(L, st, i, dx, dy, dt) {
    var h = st.h[i], l = Math.hypot(dx, dy); h.push = 0;
    if (h.fly || st.won || l < 0.05) { h.pt = 0; return null; }
    if (l > 1) { dx /= l; dy /= l; }
    /* Rutscht die Figur an einer Wand entlang, behält sie ihr Tempo */
    var s = SPEED * dt, ax = Math.abs(dx), ay = Math.abs(dy), v = Math.min(1, l), want = null, zuX = ax > 0.01 && !fits(L, st, i, h.x + dx * s, h.y), zuY = ay > 0.01 && !fits(L, st, i, h.x, h.y + dy * s);
    if (zuX && !zuY && ay > 0.3) dy = dy > 0 ? v : -v; if (zuY && !zuX && ax > 0.3) dx = dx > 0 ? v : -v;
    if (!zuX) { if (fits(L, st, i, h.x + dx * s, h.y)) h.x += dx * s; } else if (ax > 0.35) want = ecke(L, st, i, h, "x", "y", dx > 0 ? 1 : -1, dy, s * v);
    if (!zuY) { if (fits(L, st, i, h.x, h.y + dy * s)) h.y += dy * s; } else if (ay > 0.35) want = ecke(L, st, i, h, "y", "x", dy > 0 ? 1 : -1, dx, s * v) || want;
    if (want) { h.push = 1; h.pt = (h.pt || 0) + dt; if (h.pt > 0.14) { h.pt = 0; return want; } } else h.pt = 0;
    return null;
  }
  /* Vorn blockiert: Stein schieben oder um die Ecke in die nächste Öffnung gleiten. a = Laufachse, q = Querachse */
  function ecke(L, st, i, h, a, q, r, quer, s) {
    var va = tile(h[a]) + r, tq = tile(h[q]), ab = h[q] - tq, x = a === "x", frei = function (u, w) { return free(L, st, i, x ? u : w, x ? w : u); }, stein = blockAt(st, x ? va : tq, x ? tq : va) >= 0;
    if (stein && Math.abs(quer) < 0.55 && Math.abs(ab) < 0.42) return x ? [va, tq, r, 0] : [tq, va, 0, r];
    var ziel = null, n = tq + (ab > 0 ? 1 : -1);
    if (frei(va, tq)) ziel = tq; else if (!stein && Math.abs(ab) > (L.at[x ? idx(L, va, tq) : idx(L, tq, va)] ? 0.34 : 0.16) && frei(va, n) && frei(tile(h[a]), n)) ziel = n;
    if (ziel === null || Math.abs(quer) > 0.3 && (ziel - h[q]) * quer < 0) return null;
    var c = Math.max(-s, Math.min(s, ziel - h[q])); if (x ? fits(L, st, i, h.x, h.y + c) : fits(L, st, i, h.x + c, h.y)) h[q] += c;
    return null;
  }
  function canPush(L, st, x, y, dx, dy) {
    var b = blockAt(st, x, y); if (b < 0) return false;
    var tx = x + dx, ty = y + dy;
    if (!inside(L, tx, ty) || blockAt(st, tx, ty) >= 0) return false;
    for (var i = 0; i < 2; i++) if (st.h[i] && tile(st.h[i].x) === tx && tile(st.h[i].y) === ty) return false;
    var n = idx(L, tx, ty), o = L.at[n], bb = L.base[n];
    if (bb === "#" || bb === "O") return false;
    if (o) {
      if (o.t === "exit" || SOLID[o.t] || o.t === "pad") return false;
      if (o.t === "door" && !st.open[o.k]) return false;
      if ((o.t === "vines" || o.t === "ice" || o.t === "crust") && !st.dead[o.k]) return false;
    }
    return true;
  }
  function push(L, st, i, x, y, dx, dy) {
    if (!canPush(L, st, x, y, dx, dy)) return false;
    var b = blockAt(st, x, y), tx = x + dx, ty = y + dy, n = idx(L, tx, ty), bb = L.base[n];
    st.blocks[b] = [tx, ty]; st.pushes++;
    var hole = !st.filled[n] && (bb === "L" || bb === "W" || bb === " " && !(L.at[n] && L.at[n].t === "bridge" && st.open[L.at[n].k]) && !(L.seedTiles[n] !== undefined && st.dead[L.seedTiles[n]]));
    if (hole) { st.filled[n] = 1; st.blocks[b] = null; }
    st.ev.push({ k: hole ? "sink" : "push", b: b, x: tx, y: ty, fx: x, fy: y, i: i });
    settle(L, st);
    return true;
  }
  /* ---------- Aktion ---------- */
  function useful(L, st, o) {
    if (!USABLE[o.t]) return false;
    if (o.t === "mirror") return !o.fix;
    if (o.t === "timer") return true;
    if (o.t === "lever" || o.t === "duo" || o.t === "altar" || o.t === "gong" || o.t === "kessel") return !st.on[o.ch];
    return !st.dead[o.k];
  }
  function landing(L, st, i) {
    var h = st.h[i], o = L.at[idx(L, tile(h.x), tile(h.y))];
    if (!o || o.t !== "pad" || h.fly) return null;
    var x = o.x + o.dir[0] * o.n, y = o.y + o.dir[1] * o.n;
    return free(L, st, i, x, y) ? { x: x, y: y, o: o } : null;
  }
  /* Was würde die Aktionstaste tun? */
  function target(L, st, i) {
    var h = st.h[i]; if (h.fly) return null;
    var x = tile(h.x), y = tile(h.y), p = st.h[1 - i], best = null, bs = 9;
    if (Math.abs(tile(p.x) - x) + Math.abs(tile(p.y) - y) === 1 && landing(L, st, 1 - i)) return { t: "wurf", x: tile(p.x), y: tile(p.y) };
    DIRS.forEach(function (d) {
      if (!inside(L, x + d[0], y + d[1])) return;
      var o = L.at[idx(L, x + d[0], y + d[1])]; if (!o || !useful(L, st, o)) return;
      var s = Math.hypot(o.x - h.x, o.y - h.y) - 0.35 * (d[0] * (h.fx || 0) + d[1] * (h.fy || 0));
      var no = NURFEUER[o.t] && i !== 0 || NURWASSER[o.t] && i !== 1 || o.t === "altar" && o.who !== i;
      if (no) s += 2;
      if (s < bs) { bs = s; best = { t: o.t, o: o, x: o.x, y: o.y, no: no }; }
    });
    if (!best && Math.hypot(p.x - h.x, p.y - h.y) < 1.45 && !p.fly) return { t: "five", x: p.x, y: p.y };
    return best;
  }
  function act(L, st, i) {
    var a = target(L, st, i); if (!a || st.won) return null;
    if (a.no) return a;
    var o = a.o, e = { k: a.t, i: i, x: a.x, y: a.y, o: o ? o.k : -1 };
    if (a.t === "wurf") {
      var l = landing(L, st, 1 - i), p = st.h[1 - i];
      p.tp++; p.fly = { x0: p.x, y0: p.y, x1: l.x, y1: l.y, t: 0 }; e.x1 = l.x; e.y1 = l.y;
    } else if (a.t === "five") { st.ev.push(e); return a; }
    else if (o.t === "mirror") st.mir[o.k] = st.mir[o.k] ? 0 : 1;
    else if (o.t === "timer") st.timer[o.ch] = o.s;
    else if (o.t === "duo") {
      st.duo[o.k] = DUO;
      if ((L.duos[o.ch] || []).every(function (k) { return st.duo[k] > 0; })) { st.on[o.ch] = 1; st.ev.push({ k: "duos", ch: o.ch, o: L.duos[o.ch] }); }
    }
    else if (o.t === "gong") {
      st.gong[o.k] = GONG * FEN.gong;
      if (L.groups["gong" + o.ch].every(function (k) { return st.gong[k] > 0; })) { st.on[o.ch] = 1; st.ev.push({ k: "gongs", ch: o.ch, o: L.groups["gong" + o.ch] }); }
    } else if (o.t === "kessel") {
      var q = st.heat[o.k] = st.heat[o.k] || [0, 0]; q[i] = KESSEL * FEN.kessel;
      if (q[0] > 0 && q[1] > 0) { st.on[o.ch] = 1; st.ev.push({ k: "dampf", x: o.x, y: o.y, o: o.k }); }
    } else if (o.t === "lever" || o.t === "altar") st.on[o.ch] = 1;
    else st.dead[o.k] = 1;
    st.acts++; st.ev.push(e); settle(L, st);
    return a;
  }
  function hurt(L, st, i, why) {
    var h = st.h[i]; if (h.cd > 0 || h.fly) return;
    st.ev.push({ k: "hit", i: i, x: h.x, y: h.y, why: why, x1: h.safe[0], y1: h.safe[1] });
    h.x = h.safe[0]; h.y = h.safe[1]; h.cd = 1.4; h.tp++; st.hits++;
  }
  /* Weltuhr. `gast`: nur die Anzeige weiterlaufen lassen, Treffer, Splitter und Sieg entscheidet der Gastgeber. */
  function tick(L, st, dt, gast) {
    if (st.won) return;
    st.t += dt;
    var c, i, k;
    for (c in st.timer) if (st.timer[c] > 0) { st.timer[c] -= dt; if (st.timer[c] <= 0) st.ev.push({ k: "timeout", ch: c }); }
    for (c in st.gong) if (st.gong[c] > 0) st.gong[c] -= dt;
    for (c in st.duo) if (st.duo[c] > 0) st.duo[c] -= dt;
    for (c in st.heat) for (i = 0; i < 2; i++) if (st.heat[c][i] > 0) st.heat[c][i] -= dt;
    for (i = 0; i < 2; i++) {
      var h = st.h[i]; if (h.cd > 0) h.cd -= dt;
      if (h.fly) { var f = h.fly; f.t += dt / FLUG; var m = Math.min(1, f.t); h.x = f.x0 + (f.x1 - f.x0) * m; h.y = f.y0 + (f.y1 - f.y0) * m; if (m >= 1) { h.fly = null; h.x = f.x1; h.y = f.y1; st.ev.push({ k: "land", i: i, x: h.x, y: h.y }); } }
    }
    settle(L, st);
    var lure = lured(L, st);
    L.eyes.forEach(function (e, n) {
      var s = st.eyes[n], off = eyeOff(L, st, e); s.cold = off ? 2 : lure ? 1 : 0;
      var goal;
      if (off) return;
      if (lure) goal = Math.atan2(lure.y - e.y, lure.x - e.x);
      else {
        var done = (e.fury || []).filter(function (c) { return active(L, st, c); }).length;
        s.p += dt * e.v * (1 + 0.3 * done);
        goal = e.arc ? (e.a0 || 0) + Math.sin(s.p) * e.arc : (e.a0 || 0) + s.p;
      }
      var d = goal - s.a; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
      s.a += d * Math.min(1, dt * (lure ? 5 : 8));
      if (lure || gast) return;
      for (k = 0; k < 2; k++) {
        var h = st.h[k]; if (h.fly || h.cd > 0) continue;
        var dx = h.x - e.x, dy = h.y - e.y, l = Math.hypot(dx, dy); if (l > e.r + 0.3 || l < 0.6) continue;
        var cs = Math.cos(s.a), sn = Math.sin(s.a);
        if (dx * cs + dy * sn > 0 && Math.abs(dx * sn - dy * cs) < 0.36 && sight(L, st, e.x, e.y, h.x, h.y)) hurt(L, st, k, "eye");
      }
    });
    if (gast) return;
    L.patrols.forEach(function (p) {
      if (patrolOff(L, st, p)) return; var q = patrolPos(p, st.t);
      for (k = 0; k < 2; k++) if (Math.hypot(st.h[k].x - q[0], st.h[k].y - q[1]) < 0.72) hurt(L, st, k, "geist");
    });
    var out = 0;
    for (i = 0; i < 2; i++) {
      h = st.h[i]; if (h.fly) continue;
      var x = tile(h.x), y = tile(h.y), o = L.at[idx(L, x, y)];
      if (!walk(L, st, i, x, y)) { h.x = h.safe[0]; h.y = h.safe[1]; h.tp++; st.ev.push({ k: "zurueck", i: i, x: h.x, y: h.y }); continue; }
      if (!(o && (o.t === "door" || o.t === "bridge")) && !onPatrol(L, x, y) && !danger(L, st, x, y)) h.safe = [x, y];
      if (o && o.t === "shard" && st.got.indexOf(o.n) < 0) { st.got.push(o.n); st.ev.push({ k: "shard", i: i, x: x, y: y, o: o.k }); }
      if (o && o.t === "exit" && o.who === i) out++;
    }
    if (out === 2) { st.won = true; st.ev.push({ k: "win" }); }
  }
  /* Karte spiegeln (Tagesprüfung): links wird rechts */
  function spiegeln(def) {
    var w = 0, d = JSON.parse(JSON.stringify(def)); d.map.forEach(function (r) { w = Math.max(w, r.length); });
    d.map = d.map.map(function (r) { while (r.length < w) r += " "; return r.split("").reverse().map(function (c) { return c === "/" ? "\\" : c === "\\" ? "/" : c; }).join(""); });
    for (var k in d.o) { var o = d.o[k]; if (o.dir) o.dir[0] = -o.dir[0]; if (o.t === "eye") { o.v = -o.v; o.a0 = Math.PI - (o.a0 || 0); } if (o.t === "mirror") o.m = o.m ? 0 : 1; }
    (d.patrols || []).forEach(function (p) { p.path.forEach(function (q) { q[0] = w - 1 - q[0]; }); });
    return d;
  }
  /* Kürzester Weg für den Partner, der gerufen wird: meidet Blicke */
  function weg(L, st, i, zx, zy, nah) {
    var h = st.h[i], s = [tile(h.x), tile(h.y)], q = [s], von = {}, lure = lured(L, st); von[idx(L, s[0], s[1])] = -1;
    while (q.length) {
      var c = q.shift(), n = idx(L, c[0], c[1]);
      if (Math.abs(c[0] - zx) + Math.abs(c[1] - zy) <= (nah || 0)) { var p = []; while (n !== -1) { p.unshift([n % L.w, Math.floor(n / L.w)]); n = von[n]; } return p; }
      for (var k = 0; k < 4; k++) { var x = c[0] + DIRS[k][0], y = c[1] + DIRS[k][1], m = idx(L, x, y); if (von[m] !== undefined || !free(L, st, i, x, y) || !lure && danger(L, st, x, y)) continue; von[m] = n; q.push([x, y]); }
    }
    return null;
  }
  /* Der Teil des Zustands, den Netz, Rückgängig und Löser brauchen */
  function pack(st) {
    return JSON.parse(JSON.stringify({ t: st.t, h: st.h, dead: st.dead, on: st.on, timer: st.timer, gong: st.gong, duo: st.duo, heat: st.heat, blocks: st.blocks, filled: st.filled, mir: st.mir, got: st.got, eyes: st.eyes, hits: st.hits, acts: st.acts, pushes: st.pushes, won: st.won }));
  }
  function unpack(L, st, p, keep) {
    var h = st.h; for (var k in p) if (k !== "h") st[k] = p[k];
    st.h = p.h.map(function (n, i) { return keep === i && h[i] ? h[i] : n; });
    var ev = st.ev; settle(L, st); st.ev = ev;
  }
  return { SPEED: SPEED, HALF: HALF, GONG: GONG, KESSEL: KESSEL, DUO: DUO, FLUG: FLUG, setFenster: setFenster, DIRS: DIRS, parse: parse, create: create, walk: walk, free: free, blockAt: blockAt, active: active, settle: settle, beams: beams,
    danger: danger, lured: lured, sight: sight, eyeOff: eyeOff, patrolPos: patrolPos, patrolOff: patrolOff, onPatrol: onPatrol, move: move, canPush: canPush, push: push, target: target, act: act, landing: landing, tick: tick,
    spiegeln: spiegeln, weg: weg, pack: pack, unpack: unpack, useful: useful, tile: tile, idx: idx, SOLID: SOLID, NURFEUER: NURFEUER, NURWASSER: NURWASSER };
});
