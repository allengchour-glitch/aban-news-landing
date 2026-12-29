// Zwei getrennte Profile, lokaler Posteingang und zwei Vermittler.
// node spiele-dev/koop-team/duell-wiederanmeldung.cjs
const { starten } = require("./server.cjs");
const { starteBrowser, geraet } = require("./geraet.cjs");

(async () => {
  const server = await starten(0);
  const browser = await starteBrowser();
  try {
    const [host, gast] = await Promise.all(["Mia", "Tom"].map(async (name) => {
      const g = await geraet(browser, server.url, name);
      const p = await g.seite("/spiele-duell");
      await p.evaluate(async name => {
        localStorage.aban_broker = name === "Mia" ? "0" : "1";
        await AbanOnline.anmelden(name, 1);
      }, name);
      return p;
    }));
    await host.evaluate(() => AbanOnline.auffrischen());
    await host.waitForFunction(() => AbanOnline.leute.some(q => q.name === "Tom"));
    await host.evaluate(() => AbanOnline.anfragen(AbanOnline.leute.find(q => q.name === "Tom")));
    await gast.evaluate(() => AbanOnline.auffrischen());
    let offline = true;
    await gast.route("**/peerjs/id*", r => offline ? r.abort() : r.continue());
    await gast.getByRole("button", { name: "Annehmen", exact: true }).first().click();
    await gast.locator("#status").getByText(/automatisch erneut/).waitFor({ timeout: 15000 });
    offline = false;
    // Auch ohne online-Ereignis muss der nächste Versuch gelingen.
    await Promise.all([host, gast].map(p => p.waitForSelector("#chat:visible", { timeout: 20000 })));
    await gast.fill("#message", "Hallo Mia");
    await gast.click("#chat button");
    await host.locator("#log").getByText(/Hallo Mia/).waitFor();
    console.log("OK – einmal eingeladen, nach Ausfall verbunden, Nachricht angekommen");
  } finally {
    await browser.close();
    await server.zu();
  }
})().catch(e => { console.error(e); process.exitCode = 1; });
