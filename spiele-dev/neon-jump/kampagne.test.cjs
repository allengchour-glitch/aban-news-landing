/* Neon Jump · Kampagne: prüft Regeln und Lösbarkeit ohne Browser.
   node kampagne.test.cjs [regeln|level N|reserve N|satz N|tage N|jagd|musik]   N = Teil 0..3 für parallele Läufe; ohne Angabe läuft alles. */
const { loese, nach, K } = require("./loeser.cjs"), D = require("../../js/neon-jump/level.js");
let gut = 0, schlecht = 0; const ok = (b, t) => { if (b) gut++; else { schlecht++; console.log("FEHLT", t); } };
const wahl = process.argv[2], teil = process.argv[3], dran = (n) => !wahl || wahl === n, mein = (i) => teil === undefined || i % 4 === +teil;
const eben = (o = {}) => { const L = { def: {}, p: [{ x: -20, y: 0, w: 80, h: 14, boden: 1 }], r: [], w: [], x: [], n: [], l: [], m: [], k: [], o: [], s: [], c: [], f: [], g: [], start: [4, 0], ziel: [900, 0], boss: null, unten: -11, ...o }; return K.fertig(L); };
const lauf = (L, st, n, e) => { const ev = []; for (let i = 0; i < n; i++) { st.ev = []; K.schritt(L, st, typeof e === "function" ? e(i) : [].concat(e)); ev.push(...st.ev); } return ev; };

if (dran("regeln")) {
  let L = eben(), s = K.neu(L), ev; lauf(L, s, 10, { x: 0 }); ok(s.h[0].gr === 1 && Math.abs(s.h[0].y - 0.7) < 1e-6, "steht auf dem Boden");
  let hoch = 0; lauf(L, s, 60, (i) => { hoch = Math.max(hoch, s.h[0].y); return [{ x: 0, s: true, sn: i === 0 }]; }); ok(hoch > 3.9 && hoch < 4.6, "Sprunghöhe " + hoch);
  s = K.neu(L); lauf(L, s, 10, { x: 0 }); let kurz = 0; lauf(L, s, 60, (i) => { kurz = Math.max(kurz, s.h[0].y); return [{ x: 0, s: i < 3, sn: i === 0 }]; }); ok(kurz < hoch - 1, "kurz gedrückt springt tiefer: " + kurz.toFixed(2));
  s = K.neu(L); lauf(L, s, 10, { x: 0 }); ev = lauf(L, s, 50, (i) => [{ x: 1, s: true, sn: i === 0 || i === 20 || i === 30 }]); ok(ev.filter((e) => e.k === "doppel").length === 1, "nur ein Doppelsprung");
  s = K.neu(L); lauf(L, s, 10, { x: 0 }); ev = lauf(L, s, 1, [{ x: 1, d: true }]); ok(ev[0] && ev[0].k === "dash" && s.h[0].vx === 26, "Dash");
  /* gepufferter Sprung und Coyote-Zeit */
  s = K.neu(L); s.h[0].y = 1.6; ev = lauf(L, s, 30, (i) => [{ x: 0, s: true, sn: i === 6 }]); ok(ev.some((e) => e.k === "sprung" || e.k === "doppel"), "Sprung kurz vor dem Boden geht nicht verloren");
  L = eben({ p: [{ x: -20, y: 0, w: 30, h: 14, boden: 1 }, { x: 40, y: 0, w: 20, h: 14, boden: 1 }] }); s = K.neu(L); let ab = -1; ev = lauf(L, s, 90, () => { const h = s.h[0]; if (ab < 0 && !h.gr && h.x > 10) ab = 0; else if (ab >= 0) ab++; return [{ x: 1, s: ab >= 0, sn: ab === 3 }]; }); ok(ev.find((e) => /sprung|doppel/.test(e.k)).k === "sprung", "kurz nach der Kante zählt noch als Sprung vom Boden");
  /* Gegner */
  const G = (art, x = 12) => eben({ g: [{ x, y: 0, art }] });
  L = G("krabbler"); s = K.neu(L); s.h[0].x = 12; s.h[0].y = 5; ev = lauf(L, s, 60, { x: 0 }); ok(ev.some((e) => e.k === "gegner" && e.w === "hopp") && !s.tode, "Dunkeling von oben besiegt");
  L = G("igel"); s = K.neu(L); s.h[0].x = 12; s.h[0].y = 5; lauf(L, s, 40, { x: 0 }); ok(s.tode === 1, "Igel sticht von oben");
  L = G("igel"); s = K.neu(L); lauf(L, s, 5, { x: 0 }); s.h[0].x = 9.5; ev = lauf(L, s, 12, (i) => [{ x: 1, d: i === 0 }]); ok(ev.some((e) => e.k === "gegner" && e.w === "dash") && !s.tode, "Dash geht durch den Igel");
  L = G("krabbler"); s = K.neu(L); lauf(L, s, 90, { x: 1 }); ok(s.tode === 1, "seitliche Berührung ist ein Sturz");
  L = eben({ p: [{ x: -20, y: 0, w: 25, h: 14, boden: 1 }], g: [{ x: 12, y: 1, art: "flatter", mv: { dy: 0, per: 1 } }] }); s = K.neu(L); s.h[0].x = 12; s.h[0].y = 4; lauf(L, s, 20, { x: 0 }); ok(s.geg[0] > 0 && s.geg[0] < 3, "Flatterer kommt wieder"); 
  /* Gleiten */
  for (const g of [false, true]) { L = eben({ gleiten: g }); s = K.neu(L); s.h[0].y = 30; lauf(L, s, 60, { x: 0, s: true }); ok(g ? s.h[0].vy > -5 && s.h[0].gl === 1 : s.h[0].vy < -20, "Gleiten " + g + " " + s.h[0].vy.toFixed(1)); }
  /* Schatten */
  L = eben({ schatten: 32 }); s = K.neu(L); lauf(L, s, 60, { x: 1 }); ok(!s.tode, "Schatten holt einen Läufer nicht ein"); lauf(L, s, 120, { x: 0 }); ok(s.tode === 1, "Stehenbleiben: Schatten erwischt dich");
  s = K.neu(L); lauf(L, s, 300, { x: 0 }); ok(!s.tode, "am Start darf man warten");
  /* Schiene und Looping */
  const S = D.baue({ welt: 1, teile: [["looping", 2]] }); s = K.neu(S); let oben = 0, r = loese(S); ok(r.ok, "Looping lösbar"); s = nach(S, r.ein); ok(s.won, "Looping nachgespielt");
  L = eben({ p: [{ x: -20, y: 0, w: 30, h: 14, boden: 1 }], r: [{ a: [10, 1], b: [60, 1], arch: 2 }] });
  const fahr = (zwei) => { const q = K.neu(L, zwei); q.h.forEach((h, i) => { h.x = 11 + i; h.y = 3; h.gr = 0; h.vy = -5; }); let n = 0; while (q.h[0].r < 0 && n++ < 60) K.schritt(L, q, [{ x: 0 }, { x: 0 }]); n = 0; while (q.h[0].r >= 0 && n++ < 600) K.schritt(L, q, [{ x: 0 }, { x: 0 }]); return n; };
  const ein = fahr(false), zwei = fahr(true); ok(zwei < ein * 0.9, `zu zweit auf der Schiene schneller: ${zwei} statt ${ein}`);
  /* Koop: Trampolin, Blase, Rettung */
  L = eben(); s = K.neu(L, true); s.h[0].x = s.h[1].x = 10; s.h[0].y = 4; ev = lauf(L, s, 40, [{ x: 0 }, { x: 0 }]); ok(ev.some((e) => e.k === "hopp" && e.i === 0), "Partner als Trampolin");
  L = eben({ x: [{ x: 14, y: 0, w: 3 }] }); s = K.neu(L, true); s.h[1].x = 2; ev = lauf(L, s, 400, (i) => [{ x: i < 80 ? 1 : 0 }, { x: 0 }]); ok(ev.some((e) => e.k === "blase") && ev.some((e) => e.k === "befreit") && !s.h[0].blase, "Blase treibt zum Partner und platzt");
  L = eben({ x: [{ x: 10, y: 0, w: 30 }] }); s = K.neu(L, true); ev = lauf(L, s, 300, () => [{ x: 1 }, { x: 1 }]); ok(ev.filter((e) => e.k === "zurueck").length >= 2, "beide gestürzt: beide zurück zur Laterne");
  /* Bau */
  D.LEVEL.forEach((d) => { const Q = D.baue(d); if (d.tanz) { ok(Q.k.length === 3 && Q.c.length === 3, d.id + " Kerne und Laternen"); ok(d.rede.length > 1, d.id + " Gespräch"); return; } ok(Q.k.length === 3, d.id + " drei Kerne, hat " + Q.k.length); ok(Q.m.length > 25, d.id + " Funken " + Q.m.length); ok(d.rede.length >= 1 && d.rede.every((x) => /^[PL]\|.{2,90}$/.test(x)), d.id + " Gespräch"); if (d.boss) ok(Q.r.filter((x) => x.imp).length === d.boss.hp, d.id + " Impulse"); else ok(Q.c.length >= 1, d.id + " Laterne"); });
  ok(D.LEVEL.length === 36 && new Set(D.LEVEL.map((l) => l.name)).size === 36, "36 Level, 36 Namen");
  ok(D.gueltig("a1b2c3") && !D.gueltig("a1b2") && !D.gueltig("a4b2c3") && !D.gueltig("<b>") && !D.gueltig(null) && !D.gueltig("a1".repeat(19)), "Baupläne prüfen");
}
if (dran("level")) D.LEVEL.filter((d) => !d.tanz).forEach((d, i) => { if (!mein(i)) return; const L = D.baue(d), r = loese(L, { kerne: true }), s = r.ok && nach(L, r.ein); ok(r.ok && s.won && !s.tode && s.kern.length === 3, `${d.id} ${JSON.stringify(r.ok ? { t: r.t, tode: s.tode } : r)}`); });
/* Reserve: Gefahren grösser, Platten schmaler, Laser länger, Boss und Schatten schneller. Auch dann muss es einen Weg geben. */
if (dran("reserve")) D.LEVEL.filter((d) => !d.tanz).forEach((d, i) => { if (!mein(i)) return; const L = D.baue(d);
  L.x.forEach((o) => { o.x -= 0.35; o.w += 0.7; }); L.n.forEach((o) => { o.r += 0.22; }); L.l.forEach((o) => { o.teil += 0.08; }); L.p.forEach((p) => { if (!p.mauer && !p.glas && p.tor === undefined && !p.feder && !p.boden) { p.x += 0.3; p.w -= 0.6; } }); if (L.boss) L.boss.v *= 1.12; if (L.schatten) L.schatten -= 6;
  const r = loese(L); ok(r.ok, `${d.id} mit Reserve ${JSON.stringify(r.ok ? 1 : r)}`); });
if (dran("satz")) { let n = 0; D.SATZ.forEach((s) => [1, 2, 3].forEach((g) => { if (!mein(n++)) return; for (const gl of [true, false]) { if (!gl && s[0] === "q") continue; const L = D.baue({ welt: 1, teile: [s[1 + g]], gleiten: gl }), r = loese(L); ok(r.ok, `Baustein ${s[1]} Stufe ${g} gleiten ${gl} ${JSON.stringify(r.ok ? 1 : r)}`); } })); }
if (dran("tage")) for (let t = 0; t < 48; t++) { if (!mein(t)) continue; const dt = new Date(Date.UTC(2026, 11, 20) + t * 864e5).toISOString().slice(0, 10), d = D.tag(dt), L = D.baue(d), r = loese(L, { kerne: true }), s = r.ok && nach(L, r.ein); ok(r.ok && s.won, `Tageslauf ${dt} ${d.plan} ${JSON.stringify(r.ok ? 1 : r)}`); ok(L.k.length === 3, dt + " Kerne"); ok(D.gueltig(d.plan) && D.tag(dt).plan === d.plan, dt + " gleicher Tag, gleiche Strecke"); }
if (dran("jagd")) for (const n of [1, 2, 3]) { const d = D.jagd(n), L = D.baue(d); ok(L.weit > 1200, "Jagd lang genug " + Math.round(L.weit)); const kurz = D.baue({ ...d, teile: d.teile.slice(0, 30) }), r = loese(kurz, { max: 150000 }); ok(r.ok || r.wo === "ziel" && r.x > kurz.weit - 40, `Jagd ${n} läuft ${JSON.stringify(r.ok ? r.t : r)}`); }
/* Musiklevel: im Takt getippt kommt man ohne Sturz durch, bis 90 ms daneben auch; wer nicht tippt, stürzt */
if (dran("musik")) D.LEVEL.filter((d) => d.tanz).forEach((d) => {
  const L = D.baue(d), zufall = (n) => () => (n = (n * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
  const spiel = (r, zwei) => { const s = K.neu(L, zwei), z = [0, 1].map(() => L.tanz.map((q) => Math.round((q[2] + r()) * 60))), g = [0, 0, 0]; for (let i = 0; i < 60 * 90 && !s.won && s.tode < 9; i++) { const f = Math.round(s.t * 60); s.ev = []; K.schritt(L, s, z.map((t) => ({ x: 0, sn: t.includes(f) }))); s.ev.forEach((e) => { if (e.k === "takt") g[e.g]++; }); } s.g = g; return s; };
  let s = spiel(() => 0); ok(s.won && !s.tode && s.n === L.m.length && s.kern.length === 3 && s.g[2] === L.tanz.length, `${d.id} genau im Takt: ${s.won} ${s.tode} ${s.n}/${L.m.length} Kerne ${s.kern.length} ${s.g}`);
  for (let n = 1; n < 6; n++) { const q = zufall(n * 99); s = spiel(() => q() * 0.18 - 0.09); ok(s.won && !s.tode, `${d.id} mit 90 ms Ungenauigkeit ${s.tode}`); }
  s = spiel(() => 0, true); ok(s.won && !s.tode, d.id + " zu zweit"); s = spiel(() => 1e3); ok(s.tode > 2, d.id + " ohne Tippen gibt es kein Durchkommen");
});
console.log(`${gut} grün, ${schlecht} rot`); process.exit(schlecht ? 1 : 0);
