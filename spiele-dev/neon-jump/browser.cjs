/* Neon Jump · Kampagne im echten Browser. Server: PORT=8120 node spiele-dev/neon-flug/server.cjs
   node browser.cjs tasten | tipp | netz [2-4] [level]     (Playwright muss über NODE_PATH erreichbar sein) */
const { chromium } = require("playwright"), { loese, K } = require("./loeser.cjs"), D = require("../../js/neon-jump/level.js");
const [, , art = "tasten", zahl = "2", level = "1-1"] = process.argv, URL0 = (process.env.SEITE || "http://localhost:8120") + "/neon-jump-kampagne.html?stufe=0"; let rot = 0; const ok = (b, t) => { if (!b) rot++; console.log(b ? "gut  " : "FEHLT", t); };
(async () => {
  const b = await chromium.launch({ executablePath: process.env.NEON_CHROME || undefined, args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--autoplay-policy=no-user-gesture-required"] }), n = art === "netz" ? +zahl : 1, tipp = art === "tipp", cx = await b.newContext({ viewport: n > 1 ? { width: 640, height: 360 } : { width: 844, height: 390 }, hasTouch: tipp, isMobile: tipp });
  /* jede Seite bekommt einen eigenen Speicher, sonst teilen alle dasselbe Profil */
  await cx.addInitScript(() => { const m = {}; Object.defineProperty(window, "localStorage", { value: { getItem: (k) => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: (k) => { delete m[k]; } } }); });
  const S = []; for (let i = 0; i < n; i++) { const p = await cx.newPage(); p.on("pageerror", (e) => ok(false, "Seite " + i + ": " + e.message)); p.on("response", (r) => r.status() >= 400 && ok(false, r.status() + " " + r.url())); S.push(p); }
  const alle = (f) => Promise.all(S.map(f)), warte = (p, f, ms, a) => p.waitForFunction(f, a, { timeout: ms || 15000, polling: 50 }).then(() => true, () => false), P = S[0];
  await alle((p) => p.goto(URL0 + (n > 1 ? "&mp=local" : ""))); ok((await alle((p) => warte(p, () => window.NeonJump && NeonJump.karte && NeonJump.karte.an && !document.getElementById("warte"), 40000))).every(Boolean), "Titel steht");
  await alle((p, i) => p.evaluate(([i, bis]) => { const N = NeonJump, s = N.P.neu(["Mia", "Ben", "Lea", "Tom"][i], 0); for (const id of JumpProfil.IDS) { if (id === bis) break; JumpProfil.werte(s, JumpProfil.DEF[id], { da: true, zeit: 50, sturz: 0, funken: 50, takt: 50, rest: 1, kern: 0, punkte: 0, fluss: 0, weg: "" }); } N.P.sichere(); }, [i, level]));
  if (n === 1) {
    await P.evaluate(() => { NeonJump.menue.weg(); NeonJump.spiel.starte({ id: "1-1", film: false }); }); ok(await warte(P, () => NeonJump.spiel.lage === "spiel", 25000), "Level läuft");
    await P.evaluate(() => { window.E = {}; NeonJump.tester = (e, st) => { window.tickNr = (window.tickNr || 0) + 1; window.X = st.h[0].x; window.Y = Math.max(window.Y || 0, st.h[0].y); window.EIN = e[0]; }; }); const x = () => P.evaluate(() => window.X), hoch = () => P.evaluate(() => { const y = window.Y; window.Y = 0; return y; });
    if (!tipp) {
      const x0 = await x(); await P.keyboard.down("ArrowRight"); await P.waitForTimeout(500); ok(await x() > x0 + 2, "Pfeil rechts läuft"); await hoch(); await P.keyboard.down("Space"); await P.waitForTimeout(450); await P.keyboard.up("Space"); ok(await hoch() > 2.5, "Leertaste springt"); await P.keyboard.up("ArrowRight");
      await P.waitForTimeout(900); const x1 = await x(); await P.keyboard.down("KeyA"); await P.waitForTimeout(350); await P.keyboard.up("KeyA"); ok(await x() < x1 - 0.5, "A läuft nach links"); await P.keyboard.press("Escape"); await P.waitForTimeout(300); ok(await P.evaluate(() => NeonJump.menue.offen === "pause"), "Esc öffnet die Pause"); await P.keyboard.press("Escape"); await P.waitForTimeout(300); ok(await P.evaluate(() => NeonJump.spiel.lage === "spiel"), "Esc schliesst die Pause");
    } else {
      // Software-WebGL kann deutlich langsamer als Echtzeit laufen. In Simulationsschritten prüfen.
      await P.waitForFunction(() => Number.isFinite(window.X));
      async function sim(ms) {
        const ziel = await P.evaluate(ms => window.tickNr + Math.round(ms * 60 / 1000), ms);
        await P.waitForFunction(n => window.tickNr >= n, ziel);
      }
      const c = await cx.newCDPSession(P), t = (type, l) => c.send("Input.dispatchTouchEvent", { type, touchPoints: l.map(([x, y], id) => ({ x, y, id })) }), x0 = await x(); await t("touchStart", [[160, 280]]); await t("touchMove", [[215, 280]]); await sim(500); ok(await x() > x0 + 2, "Schieben nach rechts läuft"); await hoch(); await t("touchStart", [[215, 280], [640, 250]]); await sim(420); ok(await hoch() > 2.2, "Tippen rechts springt, der linke Daumen bleibt"); await t("touchEnd", []); await sim(700); const x1 = await x(); await sim(250); ok(Math.abs(await x() - x1) < 0.4, "Loslassen hält an");
      const pad = await P.locator(".t-lauf").boundingBox(), mitte = pad.x + pad.width / 2, fuss = pad.y + pad.height / 2;
      await t("touchStart", [[mitte - 30, fuss]]);
      ok(await warte(P, () => window.EIN.x === -1), "Links läuft direkt ohne Wischbewegung");
      await t("touchMove", [[mitte + 30, fuss]]);
      ok(await warte(P, () => window.EIN.x === 1), "Richtungswechsel mit demselben Finger");
      await t("touchCancel", []);
      ok(await warte(P, () => window.EIN.x === 0), "Abgebrochene Berührung bleibt nicht hängen");
    }
  } else {
    await alle((p) => p.evaluate(() => NeonJump.menue.zeige("raum", {}))); await P.evaluate(() => NeonJump.netz.oeffne()); ok(await warte(P, () => NeonJump.netz.phase === "lobby"), "Raum offen"); const code = await P.evaluate(() => NeonJump.netz.code);
    for (let i = 1; i < n; i++) { await S[i].evaluate((c) => NeonJump.netz.betrete(c), code); ok(await warte(P, (n) => NeonJump.netz.leute.length === n, 15000, i + 1), "Spieler " + (i + 1) + " ist da"); } await P.evaluate(() => NeonJump.netz.los()); ok((await alle((p) => warte(p, () => NeonJump.gruppe && NeonJump.karte.art === "karte" && !NeonJump.menue.offen))).every(Boolean), "alle auf der Karte");
    const L = D.baue(D.LEVEL.find((l) => l.id === level)), ein = loese(L, { kerne: true }).ein;
    /* jeder folgt dem Lösungsweg mit etwas Abstand; Zufall aus der Leitung darf ihn nicht umwerfen */
    await alle((p) => p.evaluate((ein) => { const K = JumpKern, ent = (c) => ({ x: (c & 3) - 1, s: !!(c & 4), sn: !!(c & 8), d: !!(c & 16), r: !!(c & 32) }), E = NeonJump.gruppe.eigen; let L0 = null, W = [], n = 0; NeonJump.tester = (e, st, L) => { if (L !== L0) { L0 = L; n = 0; W = []; const s = K.neu(L, 1); for (let k = 0; k < ein.length + 30 && !s.won; k++) { W.push(JSON.parse(JSON.stringify(s.h[0]))); s.ev = []; K.schritt(L, s, [ent(ein[k] === undefined ? 2 : ein[k])]); } } const v = n - 6 * E, w = W[v], h = st.h[E]; e[E] = v < 0 ? { x: 0 } : ent(ein[v] === undefined ? 2 : ein[v]); if (w && !h.ziel && !h.blase && !h.tot) Object.assign(h, JSON.parse(JSON.stringify(w)), { tode: h.tode }); n++; }; }, ein));
    await P.evaluate((id) => { NeonJump.karte.waehle(id); NeonJump.spiel.starte({ id, film: false }); }, level); ok((await alle((p) => warte(p, () => NeonJump.spiel.lage === "spiel", 30000))).every(Boolean), "alle im Level"); ok((await alle((p) => warte(p, () => NeonJump.menue.offen === "ergebnis", 90000))).every(Boolean), "alle sehen das Ergebnis");
    const r = await alle((p) => p.evaluate(() => { const s = NeonJump.spiel.zustand().st; return JSON.stringify([+s.geh.toFixed(2), s.n, s.p, s.kern.slice().sort(), s.tode, NeonJump.gruppe.stand.lv]); })); ok(r.every((x) => x === r[0]), "überall dasselbe Ergebnis " + r[0]); await P.evaluate(() => NeonJump.spiel.raus()); ok((await alle((p) => warte(p, () => NeonJump.spiel.lage === "karte" && NeonJump.karte.an))).every(Boolean), "gemeinsam zurück auf der Karte");
  }
  console.log(rot ? rot + " rot" : "alles grün"); await b.close(); process.exit(rot ? 1 : 0);
})().catch((e) => { console.log("ABBRUCH", e.message); process.exit(1); });
