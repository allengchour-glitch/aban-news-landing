/* Echtes Spiel im Browser, gesteuert vom Lösungsweg. node spielt.cjs <level …> [--bilder ordner] [--netz]
   Prüft: Level gewonnen, 0 JS-Fehler, 3 Splitter, Ergebnisblatt, Sterne gespeichert. */
const { chromium } = require("playwright"), { solve, K } = require("./loeser.cjs"), { level } = require("../../../js/tempel-zwei/kampagne/level.js");
const arg = process.argv.slice(2), bi = arg.indexOf("--bilder"), dir = bi >= 0 ? arg.splice(bi, 2)[1] : null, ni = arg.indexOf("--netz"), netz = ni >= 0 && !!arg.splice(ni, 1);
const steps = {}; for (const id of arg) { const L = K.parse(level.find((l) => l.id === id)); steps[id] = solve(L).steps.map((s) => ({ ...s })); }
/* läuft in der Seite: führt die Schritte für die Figuren aus, die dieses Gerät steuert */
const fahrer = ({ steps, wer }) => {
  const g = window.__tk; let n = 0, k = 0, warte = 0, sub = 0; window.__n = () => n; window.__setn = (v) => { if (v > n) { n = v; k = 0; sub = 0; } };
  const near = (h, x, y) => Math.hypot(h.x - x, h.y - y);
  g.auto = () => {
    const r = [[0, 0], [0, 0]], st = g.st, s = steps[n]; if (!s || g.modus !== "spiel" || st.won) return r; if (warte > 0) { warte--; return r; }
    const naechster = () => { n++; k = 0; sub = 0; warte = 6; window.__fertig && window.__fertig(n); };
    if (wer !== undefined && s.o2 !== undefined) { /* gemeinsam: jede Seite drückt selbst */ const o = g.L.objs[wer === s.i ? s.o : s.o2], h = st.h[wer]; if (st.on[o.ch]) { if (!wer) naechster(); } else { h.fx = Math.sign(o.x - Math.round(h.x)); h.fy = Math.sign(o.y - Math.round(h.y)); g.tun(wer); warte = 25; } return r; }
    const i = s.t === "zeit" && sub ? s.j : s.o2 !== undefined && sub ? 1 - s.i : s.i; if (wer !== undefined && i !== wer) return r;
    if (g.art === "solo" && g.aktiv !== i) { g.wechsel(); warte = 4; return r; } const h = st.h[i]; if (h.fly) return r;
    const geh = (p, eilig) => { while (k < p.length && near(h, p[k][0], p[k][1]) < 0.16) k++; if (k >= p.length) return true; const z = p[k], K = g.K; if (h.cd > 0.6) { const w = K.weg(g.L, st, i, p[p.length - 1][0], p[p.length - 1][1]); if (w) { s.path = w; k = 0; } return false; }
      if (!eilig && near(h, z[0], z[1]) > 0.8) for (const q of g.L.patrols) if (!K.patrolOff(g.L, st, q)) for (let t = 0; t < 0.8; t += 0.05) { const c = K.patrolPos(q, st.t + t); if (Math.hypot(c[0] - z[0], c[1] - z[1]) < 1.05) return false; }
      const dx = z[0] - h.x, dy = z[1] - h.y, l = Math.hypot(dx, dy), v = Math.min(1, l * 3 + 0.12); r[i] = [dx / l * v, dy / l * v]; return false; };
    const schau = (o) => { h.fx = Math.sign(o.x - Math.round(h.x)); h.fy = Math.sign(o.y - Math.round(h.y)); };
    if (s.t === "geh") { if (geh(s.path)) naechster(); }
    else if (s.t === "schieb") { if (g.K.blockAt(st, s.b[0], s.b[1]) < 0) { if (near(h, s.b[0], s.b[1]) < 0.16) naechster(); else { const l = near(h, s.b[0], s.b[1]); r[i] = [(s.b[0] - h.x) / l * 0.5, (s.b[1] - h.y) / l * 0.5]; } } else if (geh(s.path)) r[i] = s.d; }
    else if (s.t === "tu") { const o = g.L.objs[sub ? s.o2 : s.o]; if (sub === 9) { naechster(); return r; } schau(o); g.tun(i); if (s.o2 !== undefined && !sub) { sub = 1; warte = 3; } else { sub = 0; naechster(); warte = 14; } }
    else if (s.t === "wurf") { g.tun(i); naechster(); warte = 45; }
    else if (s.t === "zeit") { if (!sub) { schau(g.L.objs[s.o]); g.tun(i); sub = 1; warte = 1; } else if (geh(s.path, true)) naechster(); }
    return r;
  };
};
(async () => {
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] }); let rot = 0;
  const lauf = async (id) => {
    const c = await b.newContext({ viewport: { width: 900, height: 600 } }), p = await c.newPage(), f = []; p.on("pageerror", (e) => f.push(e.message)); p.on("console", (m) => m.type() === "error" && f.push(m.text().slice(0, 160)));
    let gp;
    if (netz) {
      await p.goto("http://localhost:8120/tempel-kampagne.html?alles&blind&mp=local"); await p.waitForFunction(() => window.__tk); await p.click("#bOnline"); await p.click("#bRaum"); await p.waitForFunction(() => document.getElementById('code').textContent.length===4); const code = await p.textContent("#code");
      gp = await c.newPage(); gp.on("pageerror", (e) => f.push("Gast: " + e.message)); await gp.goto("http://localhost:8120/tempel-kampagne.html?alles&blind&mp=local&raum=" + code); await Promise.all([p, gp].map((q) => q.waitForFunction(() => window.__tk&&window.__tk.verbunden, null, { timeout: 20000 })));
    } else { await p.goto("http://localhost:8120/tempel-kampagne.html?alles" + (dir ? "&voll" : "&blind&tempo=2")); await p.waitForFunction(() => window.__tk); }
    if (netz) { /* Schrittzähler zwischen beiden Seiten abgleichen */ await p.exposeFunction("__fertig", (n) => gp.evaluate((v) => window.__setn(v), n)); await gp.exposeFunction("__fertig", (n) => p.evaluate((v) => window.__setn(v), n)); await gp.evaluate(fahrer, { steps: steps[id], wer: 1 }); }
    await p.evaluate(fahrer, { steps: steps[id], wer: netz ? 0 : undefined }); await p.evaluate((i) => window.__tk.los(i), id);
    let n = 0, gut = false; const t0 = Date.now(), max = dir ? 100000 : 58000;
    while (Date.now() - t0 < max) { const z = await p.evaluate("[window.__n(),window.__tk.modus,window.__tk.st.t]"); if (dir && z[0] !== n) { n = z[0]; await p.waitForTimeout(250); await p.screenshot({ path: `${dir}/${id}-s${n}.jpg`, quality: 80 }); } if (z[1] === "sieg") { gut = true; break; } await p.waitForTimeout(dir ? 60 : 250); }
    let e = await p.evaluate("({n:window.__n(),t:window.__tk.st.t,hits:window.__tk.st.hits,got:window.__tk.st.got.length,h:window.__tk.st.h.map(h=>[+h.x.toFixed(2),+h.y.toFixed(2)])})"); if (gut) { await p.waitForFunction(() => !document.getElementById('sieg').hidden, null, { timeout: 15000 }); if (dir) { await p.waitForTimeout(1500); await p.screenshot({ path: `${dir}/${id}-sieg.png` }); } e.sterne = await p.evaluate((i) => window.__tk.P.stern[i], id); if (gp) { await gp.waitForFunction(() => !document.getElementById('sieg').hidden, null, { timeout: 15000 }); e.gast = await gp.evaluate((i) => window.__tk.P.stern[i], id); } }
    const ok = gut && !f.length && e.got === 3 && e.sterne && e.sterne[1] && (!gp || e.gast[1]); if (!ok) rot++; console.log(ok ? "ok " : "ROT", id, JSON.stringify(e), "von", steps[id].length, f.slice(0, 3).join(" | ")); await c.close();
  };
  const q = arg.slice(); await Promise.all(Array.from({ length: dir ? 1 : netz ? 3 : 7 }, async () => { while (q.length) await lauf(q.shift()); })); await b.close(); process.exit(rot ? 1 : 0);
})();
