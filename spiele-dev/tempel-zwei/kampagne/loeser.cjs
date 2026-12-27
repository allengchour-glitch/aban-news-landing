/* Löser: Breitensuche über Grossschritte (gehen, Aktion, schieben, werfen) mit den echten Regeln aus kern.js.
   Vorsichtig gerechnet: Augen gelten als tödlich, solange niemand sie ablenkt; Zeittore zählen nur mit 70 % Weg.
   Findet er einen Weg, spielt der Bot ihn danach in Echtzeit nach (bot()). */
const K = require("../../../js/tempel-zwei/kampagne/kern.js");
const T = K.tile;
const clone = (st) => { const p = K.pack(st); p.ev = []; p.open = { ...st.open }; p.lit = { ...st.lit }; p.held = {}; return p; };
function key(L, st, wo) {
  const b = st.blocks.filter(Boolean).map((b) => b[0] + "," + b[1]).sort().join(";");
  return [st.h.map((h, i) => wo ? wo(i) : h.x + "," + h.y).join("|"), Object.keys(st.dead).join(), Object.keys(st.on).sort().join(), b, Object.keys(st.filled).join(), Object.values(st.mir).join(""), st.got.slice().sort().join()].join("/");
}
/* erreichbare Felder für Figur i, während die andere steht */
function flood(L, st, i, limit, nurSicher) {
  const h = st.h[i], o = st.h[1 - i], w = clone(st);
  Object.assign(w.timer, st.timer);
  w.h[i] = { ...h, x: -9, y: -9 }; K.settle(L, w);
  const lure = K.lured(L, w);
  const res = new Map([[h.y * L.w + h.x, { x: h.x, y: h.y, d: 0, from: null }]]), q = [res.values().next().value];
  while (q.length) {
    const c = q.shift(); if (limit && c.d >= limit) continue;
    for (const d of K.DIRS) {
      const x = c.x + d[0], y = c.y + d[1], n = y * L.w + x;
      if (res.has(n)) continue;
      if (!K.free(L, w, i, x, y)) continue;
      if (!lure && K.danger(L, w, x, y)) continue;
      if (L.patrols.some((p) => p.off2 && !K.patrolOff(L, w, p) && nahBahn(p, x, y))) continue;
      const e = { x, y, d: c.d + 1, from: c }; res.set(n, e); q.push(e);
    }
  }
  return res;
}
/* Engstelle, die ein Irrlicht versperrt, bis das Licht es auflöst */
const nahBahn = (p, x, y) => { for (let k = 0; k <= 1; k += 0.05) if (Math.hypot(p.path[0][0] + (p.path[1][0] - p.path[0][0]) * k - x, p.path[0][1] + (p.path[1][1] - p.path[0][1]) * k - y) < 0.6) return true; return false; };
const path = (e) => { const p = []; for (; e; e = e.from) p.unshift([e.x, e.y]); return p; };
const near = (h, o) => Math.abs(h.x - o.x) + Math.abs(h.y - o.y) === 1;
function solve(L, { shards = true, max = 60000 } = {}) {
  const s0 = K.create(L); s0.h.forEach((h) => { h.x = T(h.x); h.y = T(h.y); });
  /* Reihenfolge: wenig Schritte, aber Fortschritt (Schalter, Splitter, gefüllte Löcher) zieht vor */
  const seen = new Set([key(L, s0)]), stapel = []; let offen = 0;
  const wert = (n) => n.g + 60 - 4 * (Object.keys(n.st.lit).length + n.st.got.length + Object.keys(n.st.on).length + Object.keys(n.st.filled).length) - 2 * Object.keys(n.st.dead).length;
  const legen = (n) => { const w = Math.max(0, wert(n)); (stapel[w] = stapel[w] || []).push(n); offen++; };
  legen({ st: s0, prev: null, step: null, g: 0 });
  const done = (st) => st.h.every((h, i) => { const o = L.at[h.y * L.w + h.x]; return o && o.t === "exit" && o.who === i; }) && (!shards || st.got.length === L.shards.length);
  const add = (node, st, step) => {
    st.timer = {}; st.gong = {}; st.heat = {}; K.settle(L, st); st.ev = [];
    for (let i = 0; i < 2; i++) { const h = st.h[i]; if (!K.free(L, st, i, h.x, h.y)) return; if (!K.lured(L, st) && K.danger(L, st, h.x, h.y)) return; const o = L.at[h.y * L.w + h.x]; if (o && (o.t === "door" || o.t === "bridge")) return; if (o && o.t === "shard" && !st.got.includes(o.n)) st.got.push(o.n); }
    const k = key(L, st, L.blocks.length && ((i) => { const h = st.h[i]; if (wanted(st, i, h.x, h.y)) return h.x + "," + h.y; let m = 1e9; for (const n of flood(L, st, i).keys()) m = Math.min(m, n); return "r" + m; })); if (seen.has(k)) return; seen.add(k); legen({ st, prev: node, step, g: node.g + 1 });
  };
  const wanted = (st, i, x, y) => {
    const o = L.at[y * L.w + x];
    if (o && ((o.t === "plate" || o.t === "seal") && (o.who === undefined || o.who === i) || o.t === "shade" || o.t === "pad" || o.t === "exit" && o.who === i || o.t === "shard" && !st.got.includes(o.n))) return true;
    return K.DIRS.some((d) => { const p = L.at[(y + d[1]) * L.w + x + d[0]]; if (!p) return false; return p.t === "pad" || p.t === "door" && !st.open[p.k] || K.useful(L, st, p) && !(K.NURFEUER[p.t] && i || K.NURWASSER[p.t] && !i || p.t === "altar" && p.who !== i); });
  };
  const kopf = [];
  while (offen > 0) {
    let w0 = 0; while (!stapel[w0] || (kopf[w0] || 0) >= stapel[w0].length) w0++;
    kopf[w0] = kopf[w0] || 0; const node = stapel[w0][kopf[w0]]; stapel[w0][kopf[w0]++] = null; offen--; const st = node.st;
    if (done(st)) { const steps = []; for (let n = node; n.prev; n = n.prev) steps.unshift(n.step); return { steps, seen: seen.size }; }
    if (seen.size > max) return { fail: "Zustandsgrenze", seen: seen.size };
    for (let i = 0; i < 2; i++) {
      const h = st.h[i], p = st.h[1 - i], o = st.h[1 - i];
      /* darf die andere Figur stehen bleiben, wenn diese sich bewegt? */
      const w = clone(st); w.h[i].x = -9; K.settle(L, w);
      const haelt = K.free(L, w, 1 - i, o.x, o.y) && (K.lured(L, w) || !K.danger(L, w, o.x, o.y));
      if (haelt) {
        const R = flood(L, st, i);
        for (const e of R.values()) if (e.d && !(e.x === o.x && e.y === o.y) && wanted(st, i, e.x, e.y)) { const n = clone(st); n.h[i].x = e.x; n.h[i].y = e.y; add(node, n, { i, t: "geh", path: path(e) }); }
        st.blocks.forEach((b) => { if (!b) return; for (const d of K.DIRS) {
          const e = R.get((b[1] - d[1]) * L.w + b[0] - d[0]); if (!e) continue;
          const n = clone(st); n.h[i].x = e.x; n.h[i].y = e.y;
          if (!K.push(L, n, i, b[0], b[1], d[0], d[1])) continue;
          if (!K.free(L, n, i, b[0], b[1])) continue;
          n.h[i].x = b[0]; n.h[i].y = b[1]; add(node, n, { i, t: "schieb", path: path(e), b: b.slice(), d });
        } });
      }
      for (const d of K.DIRS) {
        const ob = L.at[(h.y + d[1]) * L.w + h.x + d[0]]; if (!ob || !K.useful(L, st, ob)) continue;
        if (K.NURFEUER[ob.t] && i || K.NURWASSER[ob.t] && !i || ob.t === "altar" && ob.who !== i) continue;
        const n = clone(st), step = { i, t: "tu", o: ob.k };
        if (ob.t === "mirror") n.mir[ob.k] = n.mir[ob.k] ? 0 : 1;
        else if (ob.t === "lever" || ob.t === "altar") n.on[ob.ch] = 1;
        else if (ob.t === "gong" || ob.t === "duo") { const g = (ob.t === "duo" ? L.duos[ob.ch] : L.groups["gong" + ob.ch]).map((k) => L.objs[k]).find((x) => x !== ob); if (!near(p, g)) continue; n.on[ob.ch] = 1; step.o2 = g.k; }
        else if (ob.t === "kessel") { if (!near(p, ob)) continue; n.on[ob.ch] = 1; step.o2 = ob.k; }
        else if (ob.t === "timer") {
          n.timer[ob.ch] = ob.s; K.settle(L, n);
          for (let j = 0; j < 2; j++) {
            const R = flood(L, n, j, Math.floor(ob.s * K.SPEED * 0.7) - (j !== i ? 2 : 0));
            for (const e of R.values()) if (e.d && !(e.x === st.h[1 - j].x && e.y === st.h[1 - j].y)) {
              const m = clone(st); m.h[j].x = e.x; m.h[j].y = e.y;
              const vor = e.from && L.at[e.from.y * L.w + e.from.x], hier = L.at[e.y * L.w + e.x], durch = vor && (vor.t === "door" || vor.t === "bridge") && !(hier && hier.t === vor.t);
              if (!durch && !wanted(m, j, e.x, e.y)) continue;
              add(node, m, { i, t: "zeit", o: ob.k, j, path: path(e) });
            }
          } continue;
        } else n.dead[ob.k] = 1;
        add(node, n, step);
      }
      if (near(h, p)) { const l = K.landing(L, st, 1 - i); if (l) { const n = clone(st); n.h[1 - i].x = l.x; n.h[1 - i].y = l.y; add(node, n, { i, t: "wurf", x: l.x, y: l.y }); } }
    }
  }
  return { fail: "kein Weg", seen: seen.size };
}
/* Spielt die Lösung in Echtzeit mit move/act/tick nach, wie ein Solo-Spieler mit einer Figur zur Zeit. */
function bot(L, steps, log) {
  const st = K.create(L), dt = 1 / 30; let swaps = 0, cur = 0;
  const run = (dx, dy) => { const w = K.move(L, st, cur, dx, dy, dt); if (w) K.push(L, st, cur, ...w); K.tick(L, st, dt); st.ev = []; };
  const wait = (s) => { for (let t = 0; t < s; t += dt) run(0, 0); };
  const swap = (i) => { if (cur !== i) { cur = i; swaps++; wait(0.45); } };
  const clear = (x, y) => { for (const p of L.patrols) { if (K.patrolOff(L, st, p)) continue; for (let t = 0; t < 0.75; t += 0.05) { const q = K.patrolPos(p, st.t + t); if (Math.hypot(q[0] - x, q[1] - y) < 1.05) return false; } } return true; };
  const go = (p, eilig) => {
    for (let k = 1; k < p.length; k++) {
      let n = 0; if (!eilig) while (!clear(p[k][0], p[k][1]) && n++ < 900) run(0, 0);
      n = 0; const h = st.h[cur];
      while (Math.hypot(h.x - p[k][0], h.y - p[k][1]) > 0.12) {
        const dx = p[k][0] - h.x, dy = p[k][1] - h.y, l = Math.hypot(dx, dy), v = Math.min(1, l / (K.SPEED * dt)), hits = st.hits;
        run(dx / l * v, dy / l * v);
        if (st.hits > hits) { wait(0.3); const R = flood(L, { ...st, h: st.h.map((h) => ({ ...h, x: T(h.x), y: T(h.y) })) }, cur), e = R.get(p[p.length - 1][1] * L.w + p[p.length - 1][0]); if (!e || eilig) throw Error("getroffen und kein Rückweg"); return go(path(e)); }
        if (st.won) return; if (n++ > 200) throw Error("hängt bei " + h.x.toFixed(2) + "|" + h.y.toFixed(2) + " Ziel " + p[k]);
      }
    }
  };
  const dreh = (o) => { const h = st.h[cur]; h.fx = Math.sign(o.x - T(h.x)); h.fy = Math.sign(o.y - T(h.y)); };
  const use = (o) => { dreh(o); const a = K.act(L, st, cur); if (!a || a.no || a.o && a.o.k !== o.k) throw Error("Aktion trifft nicht: " + JSON.stringify(a && a.t)); };
  steps.forEach((s, n) => {
    try {
      swap(s.i);
      if (s.path && s.t !== "zeit") { /* der Weg gilt ab dem Feld der Figur */ go(s.path); }
      if (s.t === "schieb") { let c = 0; const id = K.blockAt(st, s.b[0], s.b[1]); if (id < 0) throw Error("Stein fehlt"); while (K.blockAt(st, s.b[0], s.b[1]) >= 0) { run(s.d[0], s.d[1]); if (c++ > 60) throw Error("Stein klemmt"); } go([null, s.b]); }
      if (s.t === "tu") { use(L.objs[s.o]); if (s.o2 !== undefined) { cur = 1 - cur; swaps++; wait(0.35); use(L.objs[s.o2]); } wait(0.25); }
      if (s.t === "zeit") { use(L.objs[s.o]); if (s.j !== s.i) { cur = s.j; swaps++; wait(0.35); } go(s.path, true); const c = L.objs[s.o].ch; let z = 0; while (st.timer[c] > 0 && z++ < 900) run(0, 0); wait(0.1); const h = st.h[s.j], e = s.path[s.path.length - 1]; if (T(h.x) !== e[0] || T(h.y) !== e[1]) throw Error("Zeittor verpasst"); }
      if (s.t === "wurf") { const a = K.act(L, st, cur); if (!a || a.t !== "wurf") throw Error("Wurf geht nicht"); wait(1.1); }
      if (n < steps.length - 1) wait(0.12);
    } catch (e) { e.message = "Schritt " + (n + 1) + " " + JSON.stringify(s).slice(0, 160) + ": " + e.message; throw e; }
  });
  for (let k = 0; k < 10 && !st.won; k++) run(0, 0);
  return { won: st.won, t: st.t, hits: st.hits, acts: st.acts, pushes: st.pushes, swaps, got: st.got.length };
}
function text(L, s) {
  const N = ["Ember", "Aqua"], o = s.o !== undefined && L.objs[s.o], e = s.path && s.path[s.path.length - 1], z = e && L.at[e[1] * L.w + e[0]];
  if (s.t === "geh") return N[s.i] + " → " + (z ? z.t + (z.ch || "") : "Feld") + " " + e;
  if (s.t === "schieb") return N[s.i] + " schiebt " + s.b + " " + s.d;
  if (s.t === "wurf") return N[s.i] + " wirft nach " + s.x + "," + s.y;
  if (s.t === "zeit") return N[s.i] + " Zeitschalter, " + N[s.j] + " rennt nach " + e;
  return N[s.i] + " " + o.t + (o.ch || "") + (s.o2 !== undefined ? " (beide)" : "");
}
module.exports = { solve, bot, text, flood, K };
