/* Neon Jump v2: prüft die Neuerungen der v2-Runde kopflos.
   node v2-test.cjs — Physik-Gefühl (Coyote/Puffer/Falltempo), Sturm-Modus (wild) inkl. Boss-Wutphase,
   neuer Gegner «springer» (Bewegung, Verdrahtung, Lösbarkeit), Profil-Default, CSS-Keyframes-Abgleich. */
const fs = require("fs"), pfad = require("path");
const { loese, nach, K } = require("./loeser.cjs"), D = require("../../js/neon-jump/level.js"), PF = require("../../js/neon-jump/profil.js");
let gut = 0, schlecht = 0; const ok = (b, t) => { if (b) gut++; else { schlecht++; console.log("FEHLT", t); } };
const eben = (o = {}) => { const L = { def: {}, p: [{ x: -20, y: 0, w: 80, h: 14, boden: 1 }], r: [], w: [], x: [], n: [], l: [], m: [], k: [], o: [], s: [], c: [], f: [], g: [], start: [4, 0], ziel: [900, 0], boss: null, unten: -11, ...o }; return K.fertig(L); };
const lauf = (L, st, n, e) => { const ev = []; for (let i = 0; i < n; i++) { st.ev = []; K.schritt(L, st, typeof e === "function" ? e(i) : [].concat(e)); ev.push(...st.ev); } return ev; };

/* ---------- 1. Sprung-Gefühl ---------- */
{
  const L = eben(); let s = K.neu(L); lauf(L, s, 10, { x: 0 });
  let hoch = 0, steig = 0, fall = 0, phase = 0;
  lauf(L, s, 90, (i) => { const h = s.h[0]; hoch = Math.max(hoch, h.y); if (phase === 0 && h.vy > 5) phase = 1; if (phase === 1) { steig++; if (h.vy <= 0) phase = 2; } else if (phase === 2) { fall++; if (h.gr) phase = 3; } return [{ x: 0, s: true, sn: i === 0 }]; });
  ok(hoch > 3.9 && hoch < 4.6, "Sprunghöhe bleibt " + hoch.toFixed(2));
  ok(fall > 0 && fall < steig, "Fall schneller als Aufstieg (snappy): Aufstieg " + steig + " Schritte, Fall " + fall + " Schritte");
  /* Coyote 0.12 s: Sprung im 8. Schritt nach der Kante (~0.117 s Coyote-Rest) zählt noch als Bodensprung */
  const L2 = eben({ p: [{ x: -20, y: 0, w: 30, h: 14, boden: 1 }, { x: 40, y: 0, w: 20, h: 14, boden: 1 }] }); s = K.neu(L2); lauf(L2, s, 10, { x: 0 }); s.h[0].x = 10.5;
  const ev = lauf(L2, s, 20, (i) => [{ x: 1, s: i >= 7, sn: i === 7 }]);
  const spr = ev.find((e) => /sprung|doppel/.test(e.k)); ok(spr && spr.k === "sprung", "Coyote: Sprung 0.117 s nach Kante ist Bodensprung, nicht Doppel (" + (spr && spr.k) + ")");
  /* Puffer: Druck kurz vor der Landung geht nicht verloren */
  s = K.neu(L); s.h[0].y = 3; let land = -1; lauf(L, s, 40, () => { if (land < 0 && s.h[0].gr) land = 1; return [{ x: 0 }]; });
  s = K.neu(L); s.h[0].y = 3; let schritt = 0, landSchritt = -1; const ev2 = [];
  for (let i = 0; i < 40; i++) { st = null; }
  s = K.neu(L); s.h[0].y = 3; const probe = K.neu(L); probe.h[0].y = 3; let ls = -1;
  for (let i = 0; i < 40 && ls < 0; i++) { probe.ev = []; K.schritt(L, probe, [{ x: 0 }]); if (probe.h[0].gr) ls = i; }
  const ev3 = lauf(L, s, 40, (i) => [{ x: 0, s: i >= ls - 4, sn: i === ls - 4 }]);
  ok(ev3.some((e) => e.k === "sprung"), "Puffer: Sprung 4 Schritte vor der Landung springt bei der Landung");
}

/* ---------- 2. Neuer Gegner: Springer ---------- */
{
  const sp = { x: 10, y: 0, w: 3.2, v: 2.6, off: 0, art: "springer" }; let mn = 1e9, mx = -1e9;
  for (let t = 0; t < 2.6; t += 0.05) { const q = K.gegner(sp, t); mn = Math.min(mn, q[1]); mx = Math.max(mx, q[1]); }
  ok(mx - mn > 0.8, "Springer hüpft: Höhenunterschied " + (mx - mn).toFixed(2));
  const kr = { x: 10, y: 0, w: 3.4, v: 2.2, off: 0, art: "krabbler" }; mn = 1e9; mx = -1e9;
  for (let t = 0; t < 2.6; t += 0.05) { const q = K.gegner(kr, t); mn = Math.min(mn, q[1]); mx = Math.max(mx, q[1]); }
  ok(mx - mn < 0.01, "Krabbler bleibt am Boden");
  let zahl = 0; D.LEVEL.filter((d) => !d.tanz).forEach((d) => { D.baue(d).g.forEach((g) => { if (g.art === "springer") zahl++; }); });
  ok(zahl >= 6, "Springer in der Kampagne verdrahtet: " + zahl + " Stück");
  ["1-2", "2-3", "3-4", "5-3"].forEach((id) => { const def = D.LEVEL.find((d) => d.id === id), L = D.baue(def), r = loese(L, { kerne: true }), s2 = r.ok && nach(L, r.ein); ok(r.ok && s2.won && !s2.tode && s2.kern.length === 3, id + " mit Springer lösbar " + JSON.stringify(r.ok ? { t: r.t } : r)); });
  /* von oben besiegbar, von der Seite gefährlich */
  const L = eben({ g: [{ x: 12, y: 0, w: 3.2, v: 2.6, off: 0, art: "springer" }] }); let s = K.neu(L); s.h[0].x = 12.5; s.h[0].y = 5;
  const ev = lauf(L, s, 60, { x: 0 }); ok(ev.some((e) => e.k === "gegner" && e.w === "hopp") && !s.tode, "Springer von oben besiegt");
}

/* ---------- 3. Sturm-Modus (wild) ---------- */
{
  ok(PF.EINST.wild === 0, "Profil-Default: Sturm-Modus aus (wild=0)");
  const def = D.LEVEL.find((d) => d.id === "1-5"), n0 = D.baue(def), n1 = D.baue({ ...def, wild: 1 });
  ok(n1.wild === 1 && !n0.wild, "wild-Flag landet im Level");
  ok(n1.boss.hp === n0.boss.hp, "Boss-Leben gleich (Impulsschienen begrenzen die Trefferzahl): " + n0.boss.hp);
  ok(n1.boss.v > n0.boss.v * 1.1, "Boss-Tempo " + n0.boss.v + " -> " + n1.boss.v.toFixed(2));
  const jd = D.jagd(7), j0 = D.baue(jd), j1 = D.baue({ ...jd, wild: 1 });
  ok(j1.boss.plus > j0.boss.plus * 1.2, "Boss-Aufholtempo (Jagd) " + j0.boss.plus + " -> " + j1.boss.plus.toFixed(5));
  const g0 = n0.g.find((g) => g.w), g1 = n1.g.find((g) => g.w); ok(g0 && g1 && g1.v > g0.v * 1.2, "Gegner-Tempo " + g0.v + " -> " + g1.v.toFixed(2));
  const td = D.LEVEL.find((d) => d.truhe), t0 = D.baue(td), t1 = D.baue({ ...td, wild: 1 });
  ok(t1.frist < t0.frist && Math.abs(t1.frist - t0.frist * 0.9) < 1e-9, "Truhenfrist " + t0.frist + " -> " + t1.frist);
  /* Wutphase: ab halbem Boss-Leben genau ein wut-Ereignis, danach schneller */
  const Lw = D.baue({ ...def, wild: 1 }); let s = K.neu(Lw); s.boss.hp = Math.ceil(s.boss.max / 2);
  const evw = lauf(Lw, s, 300, { x: 1 }); ok(s.boss.wut === 1 && evw.filter((e) => e.k === "wut").length === 1, "Wutphase feuert genau einmal");
  const Ln = D.baue(def); s = K.neu(Ln); s.boss.hp = 1;
  const evn = lauf(Ln, s, 300, { x: 1 }); ok(s.boss.wut === 0 && !evn.some((e) => e.k === "wut"), "Ohne Sturm-Modus keine Wutphase");
  /* Sturm-Level bleiben lösbar (Löser mit denselben Regeln) */
  ["1-5", "2-5", "3-5", "4-5", "5-5", "6-5"].forEach((id) => { const d2 = D.LEVEL.find((d) => d.id === id), L2 = D.baue({ ...d2, wild: 1 }), r = loese(L2, { kerne: true }), s2 = r.ok && nach(L2, r.ein); ok(r.ok && s2.won && s2.kern.length === 3, id + " im Sturm-Modus lösbar " + JSON.stringify(r.ok ? { t: r.t } : r)); });
}

/* ---------- 4. CSS: jede benutzte Animation hat ihre Keyframes ---------- */
{
  const css = fs.readFileSync(pfad.join(__dirname, "../../js/neon-jump/stil.css"), "utf8");
  const da = new Set([...css.matchAll(/@keyframes\s+([a-zA-Z0-9_-]+)/g)].map((m) => m[1])), fehlt = [];
  [...css.matchAll(/animation(?:-name)?\s*:\s*([a-zA-Z][a-zA-Z0-9_-]*)/g)].forEach((m) => { if (!/^(none|inherit|initial|unset)$/.test(m[1]) && !da.has(m[1])) fehlt.push(m[1]); });
  ok(!fehlt.length, "Alle Animationen haben Keyframes" + (fehlt.length ? " — fehlen: " + [...new Set(fehlt)].join(", ") : " (" + da.size + " Keyframes)"));
}

console.log("v2-test: " + gut + " gut, " + schlecht + " schlecht");
process.exit(schlecht ? 1 : 0);
