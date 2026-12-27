/* Prüft den Bildstil im Browser: alle sechs Gebiete, Vorspann, Stufen 0 bis 2 ohne Schattiererfehler, Umschalter Echt/Comic.
   PORT=8120 node spiele-dev/neon-flug/server.cjs, dann node spiele-dev/prisma-rallye/bild-test.cjs [gebiete1|gebiete2|knopf|film|comic] */
const { chromium } = require("playwright"), teil = process.argv[2] || "knopf", ORT = "http://localhost:" + (process.env.PORT || 8120) + "/prisma-rallye.html";
let rot = 0; const ok = (b, t) => { if (!b) rot++; console.log(b ? "gut" : "ROT", t); };
(async () => {
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] }), p = await b.newPage({ bypassCSP: true, viewport: { width: 640, height: 360 } }), F = [];
  p.on("pageerror", (e) => F.push(e.message)); p.on("console", (m) => { if (/shader error|Stelle fehlt|INVALID_/.test(m.text())) F.push(m.text().slice(0, 260)); });
  const auf = async (q) => { await p.goto(ORT + "?" + q); await p.waitForFunction(() => window.PrismaRallye && PrismaRallye.spiel, null, { timeout: 20000 }); await p.evaluate(() => { PrismaRallye.steht = true; if (!PrismaRallye.P.aktiv()) PrismaRallye.P.anlegen("Test", 0); }); };
  const fahrt = async (l, s) => { await p.evaluate((l) => { PrismaRallye.menue.schauWeg(); PrismaRallye.spiel.starte(RallyeLaeufe.nach[l], { ohneFlug: 1 }); }, l); await p.waitForFunction(() => PrismaRallye.spiel.lage !== "laden", null, { timeout: 25000 }); return p.evaluate((s) => { const N = PrismaRallye, i = N.B.ren.info; N.vor(s); i.autoReset = false; i.reset(); N.B.male(); const r = [i.render.calls, i.render.triangles]; i.autoReset = true; return r; }, s); };
  if (/^gebiete/.test(teil)) { for (const n of teil === "gebiete1" ? [1, 2, 3] : [4, 5, 6]) { await auf("stufe=" + (process.env.STUFE || 2) + "&bild=echt"); const e = await fahrt(n + "-1", 5); ok(!F.length, "Gebiet " + n + ": Aufrufe " + e[0] + ", Dreiecke " + e[1]); } }
  if (teil === "film") { await auf("stufe=2&bild=echt"); const an = await p.evaluate(() => { const N = PrismaRallye; N.menue.schauWeg(); return N.filmVor(RallyeLaeufe.nach["1-1"], {}) === true; }); for (let i = 0; i < 8; i++) { await p.waitForTimeout(150); await p.evaluate(() => { PrismaRallye.vor(2.5); PrismaRallye.B.male(); }); } ok(an && !F.length, "Vorspann ohne Fehler"); }
  if (teil === "comic") { await auf("stufe=2&bild=comic"); const c = await fahrt("1-1", 5); ok(!F.length, "Comic, Gebiet 1: Aufrufe " + c[0] + ", Dreiecke " + c[1]); }
  if (teil === "knopf") {
    const st = () => p.evaluate(() => [!!PrismaRallye.B.W.echt, PrismaRallye.P.G.einst.echt].join()); await auf("stufe=0"); ok(await st() === "true,true", "Vorgabe ist Echt");
    for (const [t, soll] of [["Comic", "false,false"], ["Echt", "true,true"]]) { await p.evaluate(() => { PrismaRallye.steht = false; }); await p.locator("button:visible", { hasText: "Einstellungen" }).first().click({ force: true }); const k = p.locator(".wahlzeile", { hasText: "Bildstil" }).locator("button", { hasText: t }); await k.waitFor({ timeout: 8000 }); await Promise.all([p.waitForNavigation({ timeout: 20000 }), k.click({ force: true })]); await p.waitForFunction(() => window.PrismaRallye && PrismaRallye.spiel); ok(await st() === soll, "Umgeschaltet auf " + t); }
    ok(!F.length, "keine Fehler");
  }
  F.forEach((f) => console.log("  ", f)); await b.close(); process.exit(rot ? 1 : 0);
})().catch((e) => { console.log("ROT", e.message.slice(0, 400)); process.exit(1); });
