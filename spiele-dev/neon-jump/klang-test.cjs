/* Klang im echten Browser: Plan, Dateien, Gleichlauf, Schichten, Schleifen. Aufruf: PORT=8120 node spiele-dev/neon-flug/server.cjs, dann node spiele-dev/neon-jump/klang-test.cjs */
const { chromium } = require("playwright"), fs = require("fs"), path = require("path"), R = path.join(__dirname, "../../"), PORT = process.env.PORT || 8120; let gut = 0, rot = 0;
function ok(b, t) { if (b) gut++; else { rot++; console.log("ROT ", t); } }
(async () => {
  const b = await chromium.launch({ args: ["--autoplay-policy=no-user-gesture-required"] }), p = await b.newPage(); const fehler = []; p.on("pageerror", (e) => fehler.push(e.message)); p.on("response", (r) => { if (r.status() >= 400 && /neon-jump/.test(r.url())) fehler.push(r.status() + " " + r.url()); });
  await p.goto("http://localhost:" + PORT + "/404.html").catch(() => {}); await p.setContent("<p>Klang</p>");
  for (const f of ["kern", "lieder", "klangplan", "klang", "ton"]) await p.addScriptTag({ content: fs.readFileSync(R + "js/neon-jump/" + f + ".js", "utf8") });
  const plan = await p.evaluate(() => JumpKlangplan), da = new Set(fs.readdirSync(R + "audio/neon-jump").map((x) => x.replace(".mp3", "")));
  /* jede Datei, die der Abspieler holen kann */
  ["effekte", "karte", "vorspann", "dunkel", "hoffnung", "tunnel", "sieg", "ende"].concat([1, 2, 3, 4, 5, 6].flatMap((n) => ["welt" + n + "-a", "welt" + n + "-b", "konzert" + n, "umwelt" + n]), ["boss-a", "boss-b", "truhe-a", "truhe-b"]).forEach((n) => ok(da.has(n), "Datei fehlt: " + n));
  /* jeder Name, der in Bühne, Filmen und Spiel vorkommt, steht im Plan */
  const quell = ["buehne", "film", "drehbuch", "ton", "spiel", "menue", "menue2", "karte", "bau", "netz"].map((f) => R + "js/neon-jump/" + f + ".js").filter((f) => fs.existsSync(f)).map((f) => fs.readFileSync(f, "utf8")).join("\n"), namen = new Set(); quell.replace(/\bton\((?:[\d.a-z+* ()]+, )?"([a-zA-Z0-9]+)"(?! \+)/g, (_, n) => namen.add(n)); quell.replace(/\b(?:S\.)?spiel\((?:[^()"]*\? )?"([a-zA-Z0-9]+)"( \+)?/g, (_, n, mehr) => { if (!mehr) namen.add(n); else ok(Object.keys(plan.plan).some((k) => k.indexOf(n) === 0 && k !== n), "keine Fassung von «" + n + "»"); });
  const um = await p.evaluate(() => (window.JumpTon || {}).NAMEN || {}); for (const n of namen) if (!plan.plan[n] && !um[n] && !/^(silbe|bruell|einschlag|funke$|herz$)/.test(n)) ok(false, "kein Geräusch «" + n + "»"); ok(namen.size > 20, "Namen gefunden: " + namen.size);
  await p.evaluate(() => { JumpKlang.wecken(); }); await p.waitForFunction(() => JumpKlang.zustand().effekte, null, { timeout: 20000 });
  ok((await p.evaluate(() => JumpKlang.zustand().ac)) === "running", "Tonausgabe läuft");
  /* Geräusch hörbar */
  const laut = async (f, ms) => { await p.evaluate(f); await p.waitForTimeout(ms || 90); return p.evaluate(() => JumpKlang.messen()); };
  ok((await laut(() => JumpKlang.messen(), 60)) < 1e-4, "vorher still"); for (const n of ["sprung0", "stampf", "bosstreffer", "tod"]) { ok((await laut("JumpKlang.spiel('" + n + "')")) > 0.004, n + " hörbar"); await p.waitForTimeout(150); }
  ok((await laut(() => JumpKlang.funke(76))) > 0.003, "Funke hörbar"); ok((await laut(() => JumpKlang.silbe("2", 0.5))) > 0.002, "Stimme hörbar"); await p.waitForTimeout(1400);
  /* Musik in zwei Schichten, im Gleichlauf mit einer Uhr */
  await p.evaluate(() => { window.t0 = performance.now(); JumpKlang.musik("welt1", { ab: () => (performance.now() - t0) / 1000, blende: 0.05 }); }); await p.waitForFunction(() => JumpKlang.zustand().schichten === 2, null, { timeout: 20000 });
  await p.waitForTimeout(700); let a = []; for (let i = 0; i < 12; i++) { a.push(await p.evaluate(() => JumpKlang.gleich((performance.now() - t0) / 1000))); await p.waitForTimeout(80); } const mittel = a.slice(4).reduce((s, x) => s + x, 0) / 8; ok(Math.abs(mittel) < 0.06, "Musik im Gleichlauf, Abweichung " + (mittel * 1000).toFixed(1) + " ms"); console.log("Abweichung ms:", a.map((x) => (x * 1000).toFixed(0)).join(" "));
  const mit = await laut(() => {}, 300); await p.evaluate(() => JumpKlang.antrieb(0, 0.05)); await p.waitForTimeout(500); const ohne = await p.evaluate(() => JumpKlang.messen()); ok(ohne > 0.002, "ohne Antrieb bleibt die Melodie"); console.log("laut mit/ohne Antrieb", mit.toFixed(3), ohne.toFixed(3));
  /* Sprung in der Zeit (Musiklevel beginnt an der Laterne neu) */
  await p.evaluate(() => { t0 = performance.now() - 30000; JumpKlang.gleich(30); }); await p.waitForTimeout(400); const nach = await p.evaluate(() => JumpKlang.gleich((performance.now() - t0) / 1000)); ok(Math.abs(nach) < 0.08, "nach dem Sprung wieder gleich: " + (nach * 1000).toFixed(0) + " ms");
  /* Schleifen, Umgebung, Stille */
  await p.evaluate(() => { JumpKlang.schleife("schleif", 0.8, 1.1); JumpKlang.umwelt(3); }); await p.waitForTimeout(900); let z = await p.evaluate(() => JumpKlang.zustand()); ok(z.schleifen[0] === "schleif", "Schienenton läuft"); ok(z.umwelt === 3, "Umgebung läuft"); await p.evaluate(() => { JumpKlang.stillSchleifen(); JumpKlang.musik(""); JumpKlang.umwelt(0); }); await p.waitForTimeout(2600); ok((await p.evaluate(() => JumpKlang.messen())) < 2e-3, "am Ende still"); z = await p.evaluate(() => JumpKlang.zustand()); ok(!z.schleifen.length && !z.musik, "alles beendet");
  await p.evaluate(() => { JumpKlang.an(false); }); ok((await p.evaluate(() => JumpKlang.spiel("klick"))) === null, "stumm spielt nichts");
  ok(!fehler.length, "Fehler: " + fehler.join(" | ")); console.log(rot ? "KLANG ROT " : "KLANG GRÜN ", gut, "gut,", rot, "rot"); await b.close(); process.exit(rot ? 1 : 0);
})().catch((e) => { console.log(e); process.exit(1); });
