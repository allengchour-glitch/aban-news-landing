/* Bilder: node bilder.cjs <ordner> <breite>x<höhe> <level|menue>[:sekunden] …   (Server auf 8120) */
const { chromium } = require("playwright");
(async () => {
  const [dir, wh, ...l] = process.argv.slice(2), [w, h] = wh.split("x").map(Number), b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  await Promise.all(l.map(async (x) => {
    const [id, sek = "4", js] = x.split(":"), p = await b.newPage({ viewport: { width: w, height: h }, hasTouch: w < 700, isMobile: w < 700, bypassCSP: false }); p.on("pageerror", (e) => console.log(id, "FEHLER", e.message)); p.on("console", (m) => m.type() === "error" && console.log(id, m.text().slice(0, 140)));
    await p.goto("http://localhost:8120/tempel-kampagne.html?voll&alles"); await p.waitForFunction(() => window.__tk); if (id !== "menue") await p.evaluate((i) => window.__tk.los(i), id);
    await p.waitForFunction((s) => (window.__sek = (window.__sek || 0) + 0, window.__tk.modus !== "menue" ? window.__tk.st.t > s : performance.now() / 1000 > s * 3), +sek, { timeout: 90000 }); if (js) { await p.evaluate(js.replace(/;/g, ";")); await p.waitForTimeout(600); }
    await p.screenshot({ path: `${dir}/${id}-${w}.png` }); console.log(id, JSON.stringify(await p.evaluate(() => window.__tk.B.info())));
  })); await b.close();
})();
