// Beweis für die Umleitung: Beide Geräte dürfen NUR über einen Umleitungsserver (TURN) verbinden, kein direkter Weg.
// Gegenprobe: Ohne Zugang aus /api/umleitung kommt keine Verbindung zustande.
//   TURN_MODULE=<Ordner>/node_modules/node-turn node spiele-dev/koop-team/umleitung.cjs
const assert = require("node:assert/strict");
const Turn = require(process.env.TURN_MODULE || "node-turn");
const { starten } = require("./server.cjs");
const { starteBrowser, geraet } = require("./geraet.cjs");
const PORT = 34780;

async function lauf(browser, url, mitZugang) {
  const g = await Promise.all(["Mia", "Tom"].map((n) => geraet(browser, url, n, { nurUmleitung: true })));
  let abrufe = 0;
  for (const x of g)
    await x.kontext.route("**/api/umleitung", (r) => {
      abrufe++;
      r.fulfill({ json: { iceServers: mitZugang ? [{ urls: [`turn:127.0.0.1:${PORT}?transport=udp`], username: "spiel", credential: "probe" }] : [] } });
    });
  const [a, b] = g;
  await a.seite();
  await a.p.waitForTimeout(800);
  assert.equal(abrufe, 0, "Zugang geholt, obwohl noch niemand online spielt");
  await a.p.locator("#team .haupt").tap();
  await a.bis("einladung");
  const link = await a.p.evaluate(() => window.__geteilt.url);
  const t = Date.now();
  await b.seite(link.slice(url.length));
  const ok = await Promise.all([a.verbunden(20000), b.verbunden(20000)]).then(() => true, () => false);
  const ms = Date.now() - t;
  if (ok) {
    await a.starte("zusammen");
    await Promise.all([a.bisSpiel("zusammen", 60000), b.bisSpiel("zusammen", 60000)]);
    await a.p.waitForFunction(() => window.__spielpost > 5, null, { timeout: 30000 });
  }
  const fehler = g.flatMap((x) => x.fehler);
  await Promise.all(g.map((x) => x.kontext.close()));
  return { ok, ms, fehler };
}
(async () => {
  const turn = new Turn({ listeningPort: PORT, listeningIps: ["127.0.0.1"], relayIps: ["127.0.0.1"], authMech: "long-term", credentials: { spiel: "probe" }, debugLevel: "OFF" });
  turn.start();
  const server = await starten(), browser = await starteBrowser();
  try {
    const [mit, ohne] = await Promise.all([lauf(browser, server.url, true), lauf(browser, server.url, false)]);
    console.log(`mit Umleitung: ${mit.ok ? "verbunden nach " + mit.ms + " ms, Spiel läuft auf beiden" : "KEINE Verbindung"}`);
    console.log(`ohne Umleitung: ${ohne.ok ? "verbunden (Test taugt nichts)" : "keine Verbindung, wie erwartet"}`);
    assert.ok(mit.ok && !ohne.ok);
    assert.deepEqual(mit.fehler, []);
  } finally {
    await browser.close();
    await server.zu();
    turn.stop();
  }
  process.exit(0);
})().catch((e) => { console.error(e); process.exit(1); });
