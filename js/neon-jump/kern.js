/* Neon Jump · Kampagne: Regeln. Läuft ohne Browser, feste Schritte von 1/60 s, alles hängt nur an Zustand und Eingabe. y zeigt nach oben. */
(function (root, f) { if (typeof module === "object" && module.exports) module.exports = f(); else root.JumpKern = f(); })(typeof window === "object" ? window : globalThis, function () {
  "use strict";
  var DT = 1 / 60, HW = 0.4, HH = 0.7, LAUF = 11.5, ACC = 95, LUFT = 62, REIB = 90, GRAV = 54, SPRUNG = 19.4, SPRUNG2 = 17.6, FALL = -27, WAND = -5.5, DASH = 26, DASHT = 0.17, SCHIENE = 17, FANG = 1.05, BPM = 112, TAKT = 60 / BPM * 4;
  function lage(p, t) { /* Ort bewegter Dinge */ if (!p.mv) return [p.x, p.y]; var m = p.mv, w = (t / m.per + (m.off || 0)) * 6.28318; return m.kreis ? [p.x + Math.cos(w) * m.kreis, p.y + Math.sin(w) * m.kreis] : [p.x + Math.sin(w) * (m.dx || 0), p.y + Math.sin(w) * (m.dy || 0)]; }
  function an(p, t) { /* Taktplatten: Gruppe 0 und 1 wechseln sich ab, 0,35 s überlappend */ if (p.takt === undefined) return true; var f = (t % (2 * TAKT)) / TAKT; f = p.takt ? (f + 1) % 2 : f; return f < 1.16; }
  function laserAn(l, t) { var f = ((t / l.per + (l.off || 0)) % 1 + 1) % 1; return f < l.teil; }
  function punkt(r, k) { return [r.a[0] + (r.b[0] - r.a[0]) * k, r.a[1] + (r.b[1] - r.a[1]) * k + Math.sin(k * Math.PI) * r.arch]; }
  function held(L, i) { return { x: L.start[0] + i * 1.4, y: L.start[1] + HH, vx: 0, vy: 0, gr: 0, coy: 0, buf: 0, jumps: 0, dash: 0, dashOk: 1, dashD: 1, cd: 0, r: -1, rt: 0, rl: 0, wand: 0, wl: 0, dir: 1, tot: 0, blase: 0, ziel: 0, frei: 0, auf: -1, halt: 0, tode: 0 }; }
  function neu(L, zwei) { return { t: 0, h: zwei ? [held(L, 0), held(L, 1)] : [held(L, 0)], kern: [], muenz: {}, n: 0, weg: {}, br: {}, orb: {}, tor: {}, met: {}, ck: [L.start[0], L.start[1]], ckn: -1, impuls: {}, boss: L.boss ? { x: L.boss.x, hp: L.boss.hp, max: L.boss.hp, st: 0, an: 0, tot: 0 } : null, ev: [], tode: 0, aus: 0, won: false, geh: 0 }; }
  function fest(L, st, k) { var p = L.p[k]; if (p.br && st.br[k] < 0) return false; if (p.glas && st.weg[k]) return false; if (p.tor !== undefined && st.tor[p.tor]) return false; return an(p, st.t); }
  function trifft(x, y, p, q) { return x + HW > q[0] && x - HW < q[0] + p.w && y + HH > q[1] - p.h && y - HH < q[1]; }
  function nahe(L, x) { var b = L.eimer[Math.max(0, Math.min(L.eimer.length - 1, Math.floor((x + 20) / 10)))]; return b || []; }
  function tod(L, st, i, w) { var h = st.h[i]; if (h.frei > 0 || h.tot > 0 || h.blase || st.won) return; st.ev.push({ k: "tod", i: i, x: h.x, y: h.y, w: w }); st.tode++; h.tode++; h.r = -1; h.vx = h.vy = 0; h.dash = 0; h.tot = 0.55; }
  function zurueck(L, st, i) { var h = st.h[i]; h.x = st.ck[0] + (st.h.length > 1 ? i * 1.2 - 0.6 : 0); h.y = st.ck[1] + HH + 0.02; h.vx = h.vy = 0; h.tot = 0; h.blase = 0; h.frei = 1; h.dashOk = 1; h.jumps = 0; h.r = -1; h.dash = 0; h.auf = -1; st.ev.push({ k: "zurueck", i: i, x: h.x, y: h.y }); }
  function allesZurueck(L, st) { st.br = {}; st.orb = {}; st.met = {}; if (st.boss && !st.boss.tot) { st.boss.x = Math.min(st.boss.x, st.ck[0] - 17); st.boss.st = 1.2; } }
  /* ein Schritt. e[i] = {x:-1..1, s: Sprung gehalten, sn: Sprung neu, d: Dash neu} */
  function schritt(L, st, e, nur) {
    var i, k, t0 = st.t, n = st.h.length; st.t += DT; if (!st.won) st.geh += DT;
    for (k in st.br) if (st.br[k] > 0) { st.br[k] -= DT; if (st.br[k] <= 0) { st.br[k] = -2.6; st.ev.push({ k: "bricht", o: +k }); } } else if (st.br[k] < 0) { st.br[k] += DT; if (st.br[k] >= 0) { delete st.br[k]; } }
    for (k in st.orb) { st.orb[k] -= DT; if (st.orb[k] <= 0) delete st.orb[k]; }
    for (i = 0; i < n; i++) if (nur === undefined || nur === i) lauf(L, st, i, e[i] || { x: 0 }, t0);
    if (nur === undefined || nur === 0) welt(L, st);
  }
  function lauf(L, st, i, e, t0) {
    var h = st.h[i], k, p, q, j, l = nahe(L, h.x), t = st.t, vor = [h.x, h.y - HH]; h.frei = Math.max(0, h.frei - DT); h.wl = Math.max(0, h.wl - DT); h.rl = Math.max(0, h.rl - DT); h.cd = Math.max(0, h.cd - DT);
    if (h.tot > 0) { h.tot -= DT; if (h.tot <= 0) { var o = st.h[1 - i]; if (st.h.length > 1 && !(o.tot > 0) && !o.blase) { h.blase = 1; h.y = Math.max(h.y, o.y + 3); st.ev.push({ k: "blase", i: i, x: h.x, y: h.y }); } else { if (st.h.length > 1) zurueck(L, st, 1 - i); allesZurueck(L, st); zurueck(L, st, i); } } return; }
    if (h.blase) { /* Lichtblase treibt zum Partner, Berührung befreit */ var a = st.h[1 - i], dx = a.x - h.x + (e.x || 0) * 3, dy = a.y + 1.6 - h.y; h.x += dx * DT * 1.5; h.y += dy * DT * 1.5; if (!a.blase && !(a.tot > 0) && Math.hypot(a.x - h.x, a.y - h.y) < 1.75) { h.blase = 0; h.vy = 12; h.vx = 0; h.frei = 1.2; h.jumps = 1; h.dashOk = 1; st.ev.push({ k: "befreit", i: i, x: h.x, y: h.y }); } return; }
    if (st.won || h.ziel) { h.vx = 0; return; }
    if (e.sn) h.buf = 0.12; else h.buf = Math.max(0, h.buf - DT);
    /* Lichtschiene */
    if (h.r >= 0) { var r = L.r[h.r];
      if (h.buf > 0) { h.r = -1; h.rl = 0.35; h.vx = 13 * (r.b[0] > r.a[0] ? 1 : -1); h.vy = SPRUNG; h.jumps = 1; h.buf = 0; h.halt = 1; st.ev.push({ k: "ab", i: i, x: h.x, y: h.y }); }
      else { var zw = st.h.length > 1 && st.h[1 - i].r === h.r ? 1.25 : 1; h.rt = Math.min(1, h.rt + SCHIENE * zw * DT / r.l); q = punkt(r, h.rt); h.vx = (q[0] - h.x) / DT; h.vy = (q[1] + HH - h.y) / DT; h.x = q[0]; h.y = q[1] + HH; h.gr = 0;
        if (h.rt >= 1) { var ri = h.r; h.r = -1; h.rl = 0.35; h.vx = 12 * (r.b[0] > r.a[0] ? 1 : -1); h.vy = 4; h.jumps = 0; h.dashOk = 1; if (r.imp && !st.impuls[ri]) { st.impuls[ri] = 1; st.ev.push({ k: "impuls", i: i, o: ri, x: h.x, y: h.y }); if (st.boss && !st.boss.tot) { st.boss.hp--; st.boss.st = 1.8; st.boss.x -= 13; if (st.boss.hp <= 0) { st.boss.tot = 1; st.ev.push({ k: "bosstot", x: st.boss.x, y: h.y }); } else st.ev.push({ k: "bosstreffer", x: st.boss.x, y: h.y }); } } else st.ev.push({ k: "ende", i: i, x: h.x, y: h.y }); } }
      sammeln(L, st, i, l); gefahr(L, st, i, l); return; }
    /* mitfahren */
    if (h.auf >= 0 && h.gr) { p = L.p[h.auf]; if (p.mv) { var a0 = lage(p, t0), a1 = lage(p, t); h.x += a1[0] - a0[0]; h.y += a1[1] - a0[1]; } }
    var ex = Math.max(-1, Math.min(1, e.x || 0)); if (Math.abs(ex) < 0.2) ex = 0; if (ex) h.dir = ex > 0 ? 1 : -1;
    if (e.d && h.dashOk && h.cd <= 0) { h.dash = DASHT; h.dashD = h.dir; h.dashOk = 0; h.cd = 0.3; h.vy = 0; st.ev.push({ k: "dash", i: i, x: h.x, y: h.y, d: h.dir }); }
    if (h.dash > 0) { h.dash -= DT; h.vx = DASH * h.dashD; h.vy = 0; if (h.dash <= 0) h.vx = LAUF * 1.1 * h.dashD; }
    else {
      var z = ex * LAUF, a2 = h.gr ? (ex ? ACC : REIB) : ex ? LUFT : 26; if (h.wl > 0) a2 *= 0.25; if (Math.abs(h.vx) > LAUF && ex * h.vx > 0) a2 = 12; if (h.vx < z) h.vx = Math.min(z, h.vx + a2 * DT); else h.vx = Math.max(z, h.vx - a2 * DT);
      var g = GRAV * (h.vy > 0 && !e.s && h.halt ? 2.1 : Math.abs(h.vy) < 3 && e.s ? 0.6 : 1); h.vy = Math.max(h.wand && h.vy < 0 && ex === h.wand ? WAND : FALL, h.vy - g * DT);
    }
    for (k = 0; k < l.length; k++) if (l[k].k === "w") { p = L.w[l[k].i]; if (h.x > p.x && h.x < p.x + p.w && h.y > p.y && h.y < p.y + p.h) { h.vx += p.ax * DT; if (p.ay && h.dash <= 0) { h.vy = Math.min(p.max || 13, h.vy + p.ay * DT); h.jumps = Math.min(h.jumps, 1); h.dashOk = 1; } } }
    h.coy = h.gr ? 0.1 : Math.max(0, h.coy - DT);
    if (h.buf > 0) {
      if (h.coy > 0) { h.vy = SPRUNG; h.jumps = 1; h.buf = h.coy = 0; h.halt = 1; h.dash = 0; st.ev.push({ k: "sprung", i: i, x: h.x, y: h.y }); }
      else if (h.wand) { h.vy = SPRUNG * 0.95; h.vx = -h.wand * 12.5; h.wl = 0.16; h.jumps = 1; h.buf = 0; h.halt = 1; h.dir = -h.wand; st.ev.push({ k: "wand", i: i, x: h.x, y: h.y, d: h.wand }); h.wand = 0; }
      else if (h.jumps < 2) { h.vy = SPRUNG2; h.jumps = 2; h.buf = 0; h.halt = 1; h.dash = 0; if (ex && ex * h.vx < 0) h.vx = ex * 6; st.ev.push({ k: "doppel", i: i, x: h.x, y: h.y }); }
    }
    /* waagrecht */
    h.x += h.vx * DT; h.wand = 0;
    for (k = 0; k < l.length; k++) if (l[k].k === "p") { j = l[k].i; p = L.p[j]; if (p.durch || !fest(L, st, j)) continue; q = lage(p, t); if (!trifft(h.x, h.y - 0.06, { w: p.w, h: p.h }, q) || h.y - HH > q[1] - 0.16) continue;
      if (p.glas && h.dash > 0) { st.weg[j] = 1; st.ev.push({ k: "glas", i: i, o: j, x: q[0] + p.w / 2, y: q[1] - p.h / 2 }); continue; }
      var s = h.x < q[0] + p.w / 2 ? 1 : -1; if (h.y - HH > q[1] - 0.45 && h.vy <= 2 && !p.tor && p.tor !== 0) { h.y = q[1] + HH; continue; } h.x = s > 0 ? q[0] - HW : q[0] + p.w + HW; if (h.vx * s > 0) { h.vx = 0; h.dash = 0; } if (!h.gr && ex * s > 0 && p.h > 1.5 && p.tor === undefined) h.wand = s; }
    /* senkrecht */
    var war = h.gr, vv = h.vy; h.y += h.vy * DT; h.gr = 0; h.auf = -1;
    for (k = 0; k < l.length; k++) if (l[k].k === "p") { j = l[k].i; p = L.p[j]; if (!fest(L, st, j)) continue; q = lage(p, t); if (h.x + HW - 0.05 <= q[0] || h.x - HW + 0.05 >= q[0] + p.w) continue; var fuss = h.y - HH;
      if (vv <= 0.01 && fuss <= q[1] + (war ? 0.06 : 0.001) && fuss >= q[1] - 0.62 && (!p.durch || vor[1] >= q[1] - 0.12)) { h.y = q[1] + HH; h.vy = 0;
        if (p.feder) { h.vy = p.feder; h.jumps = 1; h.halt = 0; h.dashOk = 1; st.ev.push({ k: "feder", i: i, o: j, x: h.x, y: q[1] }); }
        else { if (!war && vv < -8) st.ev.push({ k: "land", i: i, x: h.x, y: q[1], v: vv }); h.gr = 1; h.jumps = 0; h.dashOk = 1; h.auf = j; if (p.br && !st.br[j]) { st.br[j] = 0.55; st.ev.push({ k: "wackelt", o: j, x: h.x, y: q[1] }); } } }
      else if (!p.durch && vv > 0 && h.y + HH > q[1] - p.h && h.y + HH < q[1] - p.h + 0.7) { h.y = q[1] - p.h - HH; h.vy = 0; } }
    /* Partner als Trampolin */
    if (st.h.length > 1 && vv < -2) { var b = st.h[1 - i]; if (!b.blase && !(b.tot > 0) && b.r < 0 && Math.abs(b.x - h.x) < 0.8 && h.y - HH < b.y + HH && h.y - HH > b.y + 0.1) { h.vy = 25; h.jumps = 1; h.halt = 0; h.dashOk = 1; st.ev.push({ k: "hopp", i: i, x: h.x, y: h.y - HH }); } }
    /* Schiene fangen: Weg gegen Kurve */
    if (h.rl <= 0 && !h.gr && h.vy < 9) { var best = null, bd = FANG, ax = vor[0], ay = vor[1], bx = h.x - ax, by = h.y - HH - ay, l2 = bx * bx + by * by;
      for (k = 0; k < l.length; k++) if (l[k].k === "r") { r = L.r[l[k].i]; for (j = 0; j <= 40; j++) { var f = j / 48, c = punkt(r, f), u = l2 ? Math.max(0, Math.min(1, ((c[0] - ax) * bx + (c[1] - ay) * by) / l2)) : 0, d = Math.hypot(c[0] - ax - u * bx, c[1] - ay - u * by); if (d < bd) { bd = d; best = [l[k].i, f]; } } }
      if (best) { h.r = best[0]; h.rt = best[1]; h.dash = 0; h.dashOk = 1; h.jumps = 0; c = punkt(L.r[h.r], h.rt); h.x = c[0]; h.y = c[1] + HH; st.ev.push({ k: "schiene", i: i, x: h.x, y: h.y, o: h.r }); } }
    sammeln(L, st, i, l); gefahr(L, st, i, l);
  }
  function sammeln(L, st, i, l) {
    var h = st.h[i], k, o, n;
    for (k = 0; k < l.length; k++) { n = l[k].i; switch (l[k].k) {
      case "m": o = L.m[n]; if (!st.muenz[n] && Math.abs(o[0] - h.x) < 0.95 && Math.abs(o[1] - h.y) < 1.15) { st.muenz[n] = 1; st.n++; st.ev.push({ k: "muenze", i: i, o: n, x: o[0], y: o[1] }); } break;
      case "k": o = L.k[n]; if (st.kern.indexOf(n) < 0 && Math.abs(o[0] - h.x) < 1.15 && Math.abs(o[1] - h.y) < 1.3) { st.kern.push(n); st.ev.push({ k: "kern", i: i, o: n, x: o[0], y: o[1], n: st.kern.length }); } break;
      case "o": o = L.o[n]; if (!st.orb[n] && Math.hypot(o[0] - h.x, o[1] - h.y) < 1.25) { st.orb[n] = 2.5; h.dashOk = 1; h.jumps = Math.min(h.jumps, 1); h.cd = 0; st.ev.push({ k: "orb", i: i, o: n, x: o[0], y: o[1] }); } break;
      case "s": o = L.s[n]; if (!st.tor[o.id] && Math.abs(o.x - h.x) < 1 && Math.abs(o.y + HH - h.y) < 0.5) { st.tor[o.id] = 1; st.ev.push({ k: "schalter", i: i, o: n, x: o.x, y: o.y }); } break;
      case "c": o = L.c[n]; if (n > st.ckn && Math.abs(o[0] - h.x) < 1.3 && h.y > o[1] && h.y < o[1] + 6) { st.ckn = n; st.ck = [o[0], o[1]]; st.ev.push({ k: "check", i: i, o: n, x: o[0], y: o[1] }); } break;
      case "z": if (Math.abs(L.ziel[0] - h.x) < 1.6 && h.y > L.ziel[1] && h.y < L.ziel[1] + 5 && !h.ziel && (!st.boss || st.boss.tot)) { h.ziel = 1; h.vx = 0; st.ev.push({ k: "ziel", i: i, x: h.x, y: h.y }); } break; } }
  }
  function tiefe(L, x) { var t = L.tief[Math.max(0, Math.min(L.tief.length - 1, Math.floor((x + 20) / 10)))]; return t === undefined ? L.unten : t; }
  function gefahr(L, st, i, l) {
    var h = st.h[i], k, o, q, n; if (h.y < tiefe(L, h.x)) { tod(L, st, i, "tief"); return; }
    for (k = 0; k < l.length; k++) { n = l[k].i; switch (l[k].k) {
      case "x": o = L.x[n]; if (h.x + HW * 0.6 > o.x && h.x - HW * 0.6 < o.x + o.w && h.y - HH < o.y + 0.62 && h.y + HH > o.y) return tod(L, st, i, "stachel"); break;
      case "n": o = L.n[n]; q = lage(o, st.t); if (Math.hypot(Math.max(0, Math.abs(q[0] - h.x) - HW * 0.6), Math.max(0, Math.abs(q[1] - h.y) - HH * 0.75)) < o.r * 0.86) return tod(L, st, i, "mine"); break;
      case "l": o = L.l[n]; if (laserAn(o, st.t) && Math.abs(o.x - h.x) < HW * 0.6 + 0.16 && h.y + HH * 0.8 > o.y && h.y - HH * 0.8 < o.y + o.h) return tod(L, st, i, "laser"); break;
      case "f": o = L.f[n]; if (st.met[n] === undefined) { if (h.x > o.x - 9 && h.x < o.x + 4) { st.met[n] = 0; st.ev.push({ k: "warnung", o: n, x: o.x, y: o.y }); } } else if (st.met[n] > 0.85 && st.met[n] < 1.25 && Math.abs(o.x - h.x) < 1.35 && Math.abs(o.y + 1 - h.y) < 1.8) return tod(L, st, i, "meteor"); break; } }
    if (st.boss && !st.boss.tot && h.x - HW < st.boss.x) tod(L, st, i, "boss");
  }
  function welt(L, st) {
    for (var k in st.met) { var v = st.met[k]; if (v < 3) { st.met[k] = v + DT; if (v < 0.85 && v + DT >= 0.85) st.ev.push({ k: "einschlag", o: +k, x: L.f[k].x, y: L.f[k].y }); } }
    var b = st.boss, vorn = Math.max.apply(null, st.h.map(function (h) { return h.tot > 0 || h.blase ? -99 : h.x; }));
    if (b && !b.tot) { if (!b.an) { if (vorn > L.start[0] + 5) { b.an = 1; st.ev.push({ k: "boss", x: b.x, y: 0 }); } } else if (b.st > 0) b.st -= DT; else if (vorn > -99) { b.x += (L.boss.v + Math.max(0, vorn - b.x - 17) * 1.2) * DT; } }
    if (!st.won) { var a = st.h.every(function (h) { return h.ziel; }); st.aus = a ? st.aus + DT : 0; if (a && st.aus > 0.05) { st.won = true; st.ev.push({ k: "sieg", x: L.ziel[0], y: L.ziel[1] }); } }
  }
  /* Suchraster in x, damit jeder Schritt nur Nahes prüft */
  function fertig(L) {
    var art = { p: 1, r: 1, w: 1, x: 1, n: 1, l: 1, m: 1, k: 1, o: 1, s: 1, c: 1, f: 1 }, weit = 0; L.eimer = [];
    function rein(k, i, a, b) { weit = Math.max(weit, b); for (var n = Math.floor((a + 17) / 10); n <= Math.floor((b + 23) / 10); n++) if (n >= 0) (L.eimer[n] = L.eimer[n] || []).push({ k: k, i: i }); }
    Object.keys(art).forEach(function (k) { L[k].forEach(function (o, i) { var x = o.a ? Math.min(o.a[0], o.b[0]) : o.x !== undefined ? o.x : o[0], w = o.a ? Math.abs(o.b[0] - o.a[0]) : k === "s" || k === "f" ? 0 : o.w || 0, d = o.mv ? Math.max(Math.abs(o.mv.dx || 0), o.mv.kreis || 0) + (o.r || 0) : o.r || 0; if (k === "f") d = 9; rein(k, i, x - d, x + w + d); }); });
    /* Absturzgrenze: elf unter dem tiefsten Boden der Umgebung */ L.tief = L.eimer.map(function (_, n) { var m = 1e9; for (var j = Math.max(0, n - 2); j < Math.min(L.eimer.length, n + 3); j++) (L.eimer[j] || []).forEach(function (q) { var p = L.p[q.i]; if (q.k === "p" && !p.mauer && p.tor === undefined && !p.glas) m = Math.min(m, p.y - (p.mv ? p.mv.dy || 0 : 0)); }); return m > 1e8 ? undefined : m - 11; });
    rein("z", 0, L.ziel[0], L.ziel[0]); L.weit = weit; L.r.forEach(function (r) { r.l = 0; for (var i = 1, a = punkt(r, 0); i <= 40; i++) { var b = punkt(r, i / 40); r.l += Math.hypot(b[0] - a[0], b[1] - a[1]); a = b; } });
    return L;
  }
  return { DT: DT, HW: HW, HH: HH, TAKT: TAKT, BPM: BPM, lage: lage, an: an, laserAn: laserAn, punkt: punkt, neu: neu, schritt: schritt, tiefe: tiefe, fertig: fertig, fest: fest, zurueck: zurueck, allesZurueck: allesZurueck, nahe: nahe };
});
