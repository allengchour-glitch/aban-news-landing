// Spieleseite: anmelden, sich sehen, einladen, zusammen spielen. Zwei Geräte, echtes WebRTC, die echte Funktion
// functions/api/arcade-online.js mit Speicher im Arbeitsspeicher.
//   node einladung-test.cjs seite            Anmeldung, Liste, Winken, Antworten, stumm, Abmelden
//   node einladung-test.cjs wacht rift …    Einladung in diese Spiele, bis beide verbunden sind
//   node einladung-test.cjs spaet:tempel     der Gast ist zuerst da, der Gastgeber kommt 15 Sekunden später
// Ohne Angabe läuft alles nacheinander.
const assert = require("node:assert/strict");
const { starteBrowser, geraet } = require("./geraet.cjs");
const { starten } = require("./server.cjs");
const SPIELE = ["menschheit", "wacht", "rallye", "jump", "tempel", "rift", "lebenspfad", "flug", "survivor", "traumhaus", "minis"];
const was = process.argv.slice(2);
if (!was.length) was.push("seite", ...SPIELE, "spaet:tempel", "spaet:rift");
const bild = process.env.BILDER;

async function anmelden(g, art = 1, online = true) {
  await g.seite();
  await g.p.fill("#anmeldung input", g.name);
  await g.p.click(`.arten button:nth-child(${art})`);
  await g.p.click(online ? "#anmeldung [type=submit]" : "text=Nur für mich spielen");
  await g.p.waitForFunction((on) => AbanOnline.sichtbar === on && !document.querySelector("#anmeldung").open, online);
}
const zettel = (g, text, ms = 12000) => g.p.locator("#arcadePost .z", { hasText: text }).first().waitFor({ timeout: ms });
const druecke = (g, text) => g.p.locator("#arcadePost button", { hasText: text }).first().click();
const sieht = (g, name, ms = 20000) => g.p.locator("#leute button", { hasText: name }).first().waitFor({ timeout: ms });

(async () => {
  const s = await starten(0), browser = await starteBrowser();
  let rot = 0;
  for (const fall of was) {
    const t0 = Date.now(), nr = was.indexOf(fall) + 1, [mia, tom] = ["Mia" + nr, "Tom" + nr], // eigene Namen: die vorigen stehen noch in der Liste
      [a, b] = await Promise.all([mia, tom].map((n) => geraet(browser, s.url, n, { spielname: "" })));
    try {
      if (fall === "seite") {
        await anmelden(a, 2);
        await anmelden(b, 3);
        await sieht(b, mia);
        await a.p.evaluate(() => AbanOnline.auffrischen());
        await sieht(a, tom);
        // Grüssen und zurückgrüssen
        await a.p.locator("#leute button").click();
        await a.p.click("text=Nur winken");
        await zettel(b, mia + " winkt dir");
        await druecke(b, "Zurückwinken");
        await zettel(a, tom + " winkt dir"); // auch über dem offenen Fenster
        await druecke(a, "Zurückwinken");
        await a.p.click("#blatt .zu");
        // Neu laden: weiter angemeldet, keine alte Post
        await b.p.reload();
        await sieht(b, mia);
        assert.equal(await b.p.evaluate(() => document.querySelector("#anmeldung").open), false);
        await b.p.waitForTimeout(1500);
        assert.equal(await b.p.locator("#arcadePost .z", { hasText: mia + " lädt" }).count(), 0);
        // Stumm schalten
        await b.p.locator("#leute button").click();
        await b.p.click(`text=${mia} stumm schalten`);
        assert.equal(await b.p.locator("#leute button").count(), 0);
        // Unsichtbar werden: sofort aus der Liste
        await b.p.click("#ich");
        await b.p.click("text=Unsichtbar werden");
        await b.p.waitForFunction(() => !AbanOnline.sichtbar);
        await b.p.waitForTimeout(500);
        await a.p.evaluate(() => AbanOnline.auffrischen());
        await a.p.waitForFunction(() => !document.querySelector("#leute button"), null, { timeout: 8000 });
        // Zweites Profil
        await b.p.click("#ich");
        await b.p.click("text=Profil wechseln");
        await b.p.click(".profile button:last-child");
        await b.p.fill("#anmeldung input", "Eva");
        await b.p.click("text=Nur für mich spielen");
        await b.p.waitForFunction(() => document.querySelector("#ich b")?.textContent === "Eva");
        assert.equal(await b.p.evaluate(() => AbanArcade.profile().name), "Eva");
        assert.equal(await b.p.evaluate(() => AbanOnline.sichtbar), false);
      } else if (fall.startsWith("spaet:")) {
        const spiel = fall.slice(6);
        await Promise.all([anmelden(a), anmelden(b)]);
        const [gast, wirt] = await a.p.evaluate((k) => { const r = AbanOnline.raum(k); return [AbanOnline.adresse(k, r, true), AbanOnline.adresse(k, r)]; }, spiel);
        await b.p.goto(s.url + gast, { waitUntil: "domcontentloaded" });
        await b.p.waitForTimeout(15000);
        if (bild) await b.p.screenshot({ path: bild + "/" + spiel + "-sucht.png" });
        await a.p.goto(s.url + wirt, { waitUntil: "domcontentloaded" });
        await b.p.waitForFunction(() => window.__offen > 0, null, { timeout: 30000 });
        await b.p.waitForTimeout(2500);
      } else {
        await Promise.all([anmelden(a, 2), anmelden(b, 3)]);
        await a.p.evaluate(() => AbanOnline.auffrischen());
        await sieht(a, tom);
        // Über die Karte des Spiels: Person wählen, einladen
        await a.p.locator(`[data-spiel="${fall}"] [data-online]`).click();
        await a.p.locator("#blatt .wahl label", { hasText: tom }).click();
        await a.p.click("text=Einladen und starten");
        await zettel(b, mia + " lädt dich ein");
        await druecke(b, "Mitspielen");
        if (["traumhaus", "minis"].includes(fall)) {
          await Promise.all([a.verbunden(25000), b.verbunden(25000)]);
          if (fall === "traumhaus") await Promise.all([a.bisSpiel(fall), b.bisSpiel(fall)]);
          else await b.p.waitForTimeout(1500);
        } else {
          await Promise.all([a, b].map((g) => g.p.waitForFunction(() => window.__offen > 0, null, { timeout: 40000 })));
          if (fall === "menschheit") {
            await b.p.waitForFunction(() => window.abDuo?.boot?.world?.cities[0].muehlbach, null, {timeout:40000});
            await b.p.waitForSelector("#muehlbach[open] #mwLeiste");
          } else await zettel(a, tom + " kommt dazu", 15000);
        }
        await b.p.waitForTimeout(1500);
      }
      if (bild) for (const g of [a, b]) await g.p.screenshot({ path: `${bild}/${fall.replace(":", "-")}-${g.name}.png` });
      const f = [...a.fehler, ...b.fehler];
      if (f.length) throw new Error(f.join(" | ").slice(0, 600));
      console.log("ok   " + fall + "  " + ((Date.now() - t0) / 1000).toFixed(1) + " s");
    } catch (e) {
      rot++;
      console.log("ROT  " + fall + "  " + e.message.slice(0, 700));
      if (bild) for (const g of [a, b]) await g.p?.screenshot({ path: `${bild}/${fall.replace(":", "-")}-${g.name}-rot.png` }).catch(() => {});
    }
    await Promise.all([a.kontext.close(), b.kontext.close()]);
  }
  await browser.close();
  process.exit(rot ? 1 : 0);
})();
