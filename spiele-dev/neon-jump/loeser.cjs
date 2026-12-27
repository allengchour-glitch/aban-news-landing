/* Sucht für ein Level Eingaben, die wirklich zum Ziel führen (Breitensuche mit den echten Spielregeln).
   loese(L, {kerne}) -> {ok, t, tode:0, ein:[...]} · ein ist die Eingabe je 1/60 s als Zahl */
const K = require("../../js/neon-jump/kern.js");
const AKT = [[1, 0, 0], [1, 1, 0], [1, 2, 0], [0, 0, 0], [-1, 0, 0], [0, 1, 0], [-1, 1, 0], [1, 0, 1], [1, 1, 1], [-1, 0, 1], [1, 3, 0], [0, 3, 0], [0, 0, 0, 1]]; /* Richtung, Sprung (1 halten, 2 kurz, 3 weiter halten zum Gleiten), Dash, Stampfer */
const kopie = (s) => ({ ...s, h: s.h.map((h) => ({ ...h, sp: h.sp.slice() })), kern: s.kern.slice(), muenz: s.muenz, weg: { ...s.weg }, br: { ...s.br }, orb: { ...s.orb }, tor: { ...s.tor }, met: { ...s.met }, geg: { ...s.geg }, impuls: { ...s.impuls }, ck: s.ck.slice(), boss: s.boss && { ...s.boss }, ev: [] });
const code = (x, s, sn, d, r) => (x + 1) | (s ? 4 : 0) | (sn ? 8 : 0) | (d ? 16 : 0) | (r ? 32 : 0), ent = (c) => ({ x: (c & 3) - 1, s: !!(c & 4), sn: !!(c & 8), d: !!(c & 16), r: !!(c & 32) });
function haufen() { const a = []; return { get n() { return a.length; }, rein(f, v) { a.push([f, v]); let i = a.length - 1; while (i) { const p = (i - 1) >> 1; if (a[p][0] <= a[i][0]) break; [a[p], a[i]] = [a[i], a[p]]; i = p; } }, raus() { const r = a[0], l = a.pop(); if (a.length) { a[0] = l; let i = 0; for (;;) { let m = i, c = 2 * i + 1; if (c < a.length && a[c][0] < a[m][0]) m = c; if (c + 1 < a.length && a[c + 1][0] < a[m][0]) m = c + 1; if (m === i) break; [a[m], a[i]] = [a[i], a[m]]; i = m; } } return r[1]; } }; }
function etappe(L, von, ziel, fertig, max) {
  const q = haufen(), ges = new Map(), schl = (n) => { const h = n.s.h[0], b = L.zeit ? Math.floor(n.s.t * 4) % 48 : 0; return [Math.round(h.x * 1.6), Math.round(h.y * 1.6), Math.round(h.vy / 5), Math.round(h.vx / 6), h.jumps, h.dashOk, h.r, h.wand, b, Object.keys(n.s.tor).length, Object.keys(n.s.weg).length, Object.keys(n.s.br).length, h.gl, Object.keys(n.s.geg).length, h.hk, h.hk < 0 ? 0 : Math.round(h.ha * 5) * 20 + Math.round(h.hw * 2), h.stp].join(); };
  von.forEach((n) => q.rein(0, n)); let zahl = 0, weit = von[0], ende = max; const an = [];
  while (q.n && zahl++ < ende) {
    const n = q.raus(); if (n.s.h[0].x > weit.s.h[0].x) weit = n;
    for (const a of AKT) { const h0 = n.s.h[0]; if (a[2] && (!h0.dashOk || h0.cd > 0)) continue; if (h0.r >= 0 && (a[0] !== 1 || a[2] || a[3])) continue; if (h0.hk >= 0 && (a[2] || a[3] || a[1] > 1)) continue; if (h0.stp && (a[0] || a[1] || a[2])) continue; if (a[3] && (!L.luke || h0.gr || h0.stp)) continue; if (a[1] === 3 && (!L.gleiten || h0.gr || h0.r >= 0)) continue; if (a[1] && a[1] < 3 && !(h0.gr || h0.coy > 0 || h0.wand || h0.jumps < 2 || h0.r >= 0 || h0.hk >= 0)) continue;
      const s = kopie(n.s), ein = []; let tot = false, fertigJetzt = false;
      for (let f = 0; f < 6; f++) { const c = code(a[0], a[1] === 1 || a[1] === 3 || (a[1] === 0 && n.halt && s.h[0].vy > 0) || (a[1] === 2 && f < 3), a[1] && a[1] < 3 && f === 0, a[2] && f === 0, a[3] && f === 0); ein.push(c); s.ev = []; K.schritt(L, s, [ent(c)]); if (s.h[0].tot > 0) { tot = true; break; } if (fertig(s)) { fertigJetzt = true; break; } }
      if (tot) continue; const m = { s, vor: n, ein, halt: a[1] === 1 || a[1] === 3 || (a[1] === 0 && n.halt) }; const k = schl(m); if (ges.has(k) && ges.get(k) <= s.t) continue; ges.set(k, s.t); if (fertigJetzt) { an.push(m); if (an.length >= 24) return { ok: an, zahl }; ende = Math.min(ende, zahl + 700); continue; } const [zx, zy] = ziel(s), h = s.h[0]; q.rein((s.t - von[0].s.t) + (Math.abs(zx - h.x) / 11.5 + Math.max(0, zy - h.y - 3) / 14) * 1.7, m); }
  }
  return { ok: an.length ? an : null, weit, zahl };
}
function loese(L, o = {}) {
  L.zeit = L.p.some((p) => p.mv || p.takt !== undefined) || L.n.some((n) => n.mv) || L.l.length || L.g.length; let n = [{ s: K.neu(L), vor: null, ein: [] }], zahl = 0; const plan = [];
  L.luke = L.p.some((p) => p.luke);
  if (o.kerne) { L.k.forEach((k, i) => plan.push([k[0], "kern " + (i + 1), () => k, (s) => s.kern.includes(i)])); L.p.forEach((p, j) => p.luke && L.v.some((v) => v.x === p.x && L.k.some((k) => k[0] > v.x && k[0] < v.x + v.w && k[1] < p.y - 3)) && plan.push([p.x + 2, "luke", () => [p.x + 2, p.y + 1], (z) => z.weg[j]])); }
  L.s.forEach((s) => plan.push([s.x, "schalter " + s.id, () => [s.x, s.y + 1], (z) => z.tor[s.id]])); L.c.forEach((c, i) => plan.push([c[0], "check " + (i + 1), () => [c[0], c[1] + 1], (z) => z.ckn >= i])); if (L.boss) L.r.forEach((r, i) => r.imp && plan.push([r.b[0], "impuls " + i, () => r.b, (z) => z.impuls[i]]));
  plan.sort((a, b) => a[0] - b[0]); plan.push([0, "ziel", () => [L.ziel[0], L.ziel[1] + 1], (s) => s.won || s.h[0].ziel]);
  for (const [, name, z, f] of plan) { if (n.every((m) => f(m.s))) continue; const r = etappe(L, n, z, f, o.max || 60000); zahl += r.zahl; if (!r.ok) return { ok: false, wo: name, x: +r.weit.s.h[0].x.toFixed(1), y: +r.weit.s.h[0].y.toFixed(1), zahl }; n = r.ok; }
  n = n.reduce((a, m) => m.s.t < a.s.t ? m : a); const ein = []; for (let m = n; m; m = m.vor) ein.unshift(...m.ein); return { ok: true, t: +n.s.t.toFixed(1), ein, zahl, kerne: n.s.kern.length, muenzen: 0 };
}
/* spielt eine Eingabe von vorn nach */
function nach(L, ein) { const s = K.neu(L); for (const c of ein) K.schritt(L, s, [ent(c)]); for (let i = 0; i < 20 && !s.won; i++) K.schritt(L, s, [{ x: 0 }]); return s; }
module.exports = { loese, nach, ent, code, K };
if (require.main === module) { const D = require("../../js/neon-jump/level.js"), a = process.argv.slice(2); D.LEVEL.filter((l) => !a.length || a.some((x) => l.id.startsWith(x))).forEach((d) => { const L = D.baue(d), t0 = Date.now(), r = loese(L, { kerne: true }), s = r.ok && nach(L, r.ein); console.log(d.id, r.ok ? `ok ${r.t}s kerne ${r.kerne}/${L.k.length} nach:${s.won && !s.tode}` : `FEHLT ${r.wo} weit ${r.x}|${r.y}`, r.zahl, "Knoten", Date.now() - t0, "ms, Breite", Math.round(L.weit)); }); }
