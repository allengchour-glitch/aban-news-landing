// Zwei getrennte Profile, ausschließlich lokaler Server und Testnachrichten.
const assert = require("node:assert/strict");
const { starteBrowser } = require("./geraet.cjs");
const { starten } = require("./server.cjs");

async function test() {
  const server = await starten();
  const browser = await starteBrowser();
  const namen = ["Anna", "Ben"], texte = ["Wer spielt mit?", "Ich komme!"], zeiten = [];
  async function oeffnen(kontext, name) {
    const p = await kontext.newPage();
    await p.goto(server.url+"/spiele");
    if (name) {
      await p.fill("#anmeldung input", name);
      await p.click("#anmeldung [type=submit]");
      await p.waitForFunction(()=>AbanOnline.sichtbar);
    }
    await p.click("#arcadeChat #auf");
    await p.click("#arcadeChat .platz");
    await p.waitForSelector("#arcadeChat .platzlog");
    return p;
  }
  async function pruefen(p, ich) {
    for (const i of [0,1]) {
      const zeile = p.locator("#arcadeChat article").filter({hasText:texte[i]});
      await zeile.first().waitFor();
      assert.equal(await zeile.count(),1);
      assert.equal(await zeile.locator("b").innerText(),namen[i]+(i===ich?" · Du":""));
      const zeit = await zeile.locator("time").getAttribute("datetime");
      assert.ok(Number.isFinite(Date.parse(zeit)));
      zeiten[i] ??= zeit;
      assert.equal(zeit,zeiten[i]);
    }
  }
  try {
    const kontexte = [], seiten = [];
    for (const i of [0,1]) {
      kontexte[i] = await browser.newContext({viewport:{width:360,height:760},serviceWorkers:"block"});
      const p = seiten[i] = await oeffnen(kontexte[i],namen[i]);
      await p.fill("#arcadeChat form input",texte[i]);
      await p.click("#arcadeChat form button");
      await p.waitForSelector("#arcadeChat article.eigen");
    }
    for (const i of [0,1]) await pruefen(seiten[i],i);
    for (const p of seiten) {
      await p.click("#arcadeChat #zu");
      await p.click("#ich");
      await p.click("#blatt summary");
      await p.getByText("Unsichtbar werden",{exact:true}).click();
      await p.waitForFunction(()=>!AbanOnline.sichtbar);
      await p.close();
    }
    for (const i of [0,1]) {
      const p = await oeffnen(kontexte[i]);
      await pruefen(p,i);
      await p.getByText("Zum Schreiben online gehen",{exact:true}).click();
      await p.waitForSelector("#arcadeChat form input");
      await pruefen(p,i);
    }
    console.log("Chatverlauf und Zuordnung nach gemeinsamer Abmeldung OK");
  } finally {
    await browser.close();
    await server.zu();
  }
}
test().catch(e=>{console.error(e);process.exitCode=1});
