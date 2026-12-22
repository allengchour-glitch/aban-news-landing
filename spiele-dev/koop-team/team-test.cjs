// Zwei-Geräte-Test für «Zu zweit» (js/arcade-team.js, js/koop-wechsel.js). Echte WebRTC-Verbindung,
// eigener Vermittler auf diesem Rechner, keine Verbindung nach aussen.
//   node spiele-dev/koop-team/team-test.cjs            alle Fälle, vier zugleich
//   FALL=neuladen,link node …/team-test.cjs            nur diese
const { starten } = require("./server.cjs");
const { starteBrowser, geraet, paar } = require("./geraet.cjs");
const assert = require("node:assert/strict");
const pause = (ms) => new Promise((r) => setTimeout(r, ms));
const dialog = (g) =>
  g.p.evaluate(() => {
    const d = document.getElementById("koopWechsel")?.shadowRoot.querySelector("dialog");
    return d?.open ? d.innerText : "";
  });
const imDialog = (g, text) => g.p.locator("#koopWechsel dialog button", { hasText: text });
const karte = (g, href) => g.p.locator(`.library a[href="${href}"]`).first();

const FAELLE = {
  async link({ browser, url, sag }) {
    const { a, b, link } = await paar(browser, url);
    assert.match(await a.text(), /Mit Tom verbunden/);
    assert.match(await b.text(), /Mit Mia verbunden/);
    assert.equal(new URL(b.p.url()).hash, "", "Der Link steht noch in der Adresse");
    await pause(400);
    const [ta, tb] = [await a.team(), await b.team()];
    assert.equal(ta.id, tb.id);
    assert.ok(!link.includes(ta.id), "Die Raumnummer aus dem Link gilt weiter");
    // Ein drittes Gerät mit demselben Link kommt nicht hinein und stört nicht.
    const c = await geraet(browser, url, "Eva");
    await c.seite(link.slice(url.length));
    await c.bis("weg", 25000);
    assert.match(await c.text(), /Ein Link gilt nur einmal/);
    assert.deepEqual([await a.stand(), await b.stand()], ["da", "da"]);
    return [a, b, c];
  },
  async ohneName({ browser, url }) {
    const a = await geraet(browser, url, "leer", { spielname: "" });
    await a.seite();
    assert.equal((await a.p.locator("#playerName").innerText()).trim(), "Namen wählen");
    await a.p.locator("#team .haupt").tap();
    await a.p.locator("#teamName").fill("Mia");
    await a.p.locator("#team form button").tap();
    await a.bis("einladung");
    assert.equal((await a.p.locator("#playerName").innerText()).trim(), "Mia");
    const teilen = await a.p.evaluate(() => window.__geteilt.url);
    assert.match(teilen, /&von=Mia$/);
    // Der Partner hat auch noch keinen Namen: er ist trotzdem gleich verbunden und wird danach gefragt.
    const b = await geraet(browser, url, "leer2", { spielname: "" });
    await b.seite(teilen.slice(url.length));
    await Promise.all([a.bis("da"), b.bis("da")]);
    assert.match(await a.text(), /Mit deinem Partner verbunden/);
    await b.p.locator("#teamName").fill("Tom");
    await b.p.locator("#team form button").tap();
    await a.p.waitForFunction(() => /Mit Tom verbunden/.test(document.getElementById("team").innerText));
    assert.equal(await b.p.locator("#teamName").count(), 0);
    return [a, b];
  },
  async neuladen({ browser, url, sag }) {
    const { a, b } = await paar(browser, url);
    await pause(500);
    for (const [wer, x, y] of [["A", a, b], ["B", b, a], ["A", a, b]]) {
      const t = Date.now();
      await x.p.reload({ waitUntil: "domcontentloaded" });
      await Promise.all([x.bis("da", 15000), y.bis("da", 15000)]);
      await pause(150);
      await Promise.all([x.bis("da", 15000), y.bis("da", 15000)]);
      sag(`${wer} lädt neu: nach ${Date.now() - t - 150} ms wieder verbunden`);
    }
    return [a, b];
  },
  async wiederkommen({ browser, url, sag }) {
    const { a, b } = await paar(browser, url);
    await pause(500);
    // Beide schliessen die Seite, danach kommt einmal A, einmal B zuerst.
    for (const [wer, x, y] of [["A", a, b], ["B", b, a]]) {
      await Promise.all([a.p.close(), b.p.close()]);
      await x.seite();
      await x.bis("weg", 15000);
      assert.match(await x.text(), /ist gerade nicht da/);
      await pause(1200);
      const t = Date.now();
      await y.seite();
      await Promise.all([x.bis("da", 20000), y.bis("da", 20000)]);
      sag(`${wer} zuerst da: Partner öffnet die Seite, nach ${Date.now() - t} ms verbunden`);
    }
    // Beide im selben Augenblick
    await Promise.all([a.p.close(), b.p.close()]);
    const t = Date.now();
    await Promise.all([a.seite(), b.seite()]);
    await Promise.all([a.bis("da", 30000), b.bis("da", 30000)]);
    sag(`beide zugleich: nach ${Date.now() - t} ms verbunden`);
    return [a, b];
  },
  async spielen({ browser, url, sag }) {
    const { a, b } = await paar(browser, url);
    // A tippt eine Karte an, B muss nichts tun.
    await karte(a, "/neon-flug.html").scrollIntoViewIfNeeded();
    const t = Date.now();
    await karte(a, "/neon-flug.html").tap();
    await pause(300);
    assert.match(await dialog(b), /Mia startet das Spiel/);
    await Promise.all([a.bisSpiel("flug"), b.bisSpiel("flug")]);
    sag(`Karte angetippt, nach ${Date.now() - t} ms im Spiel`);
    assert.equal(await a.p.evaluate(() => getComputedStyle(document.body).display), "none");
    // B geht mit der Zurück-Taste des Handys hinaus: beide landen in der Auswahl, verbunden.
    await b.p.goBack();
    await Promise.all([a.bisSpiel(""), b.bisSpiel("")]);
    assert.deepEqual([await a.stand(), await b.stand()], ["da", "da"]);
    assert.match(await a.text(), /Tom ist zurück in der Auswahl/);
    for (const g of [a, b]) {
      assert.equal(new URL(g.p.url()).pathname, "/spiele.html");
      assert.equal(await g.p.evaluate(() => getComputedStyle(document.body).display), "block");
      assert.equal(g.rahmen(), undefined);
    }
    // Diesmal startet B: er ist Gastgeber, auch wenn A die Verbindung hält.
    await b.starte("memory");
    await Promise.all([a.bisSpiel("memory"), b.bisSpiel("memory")]);
    assert.match(await b.rahmen().evaluate(() => document.body.innerText), /Du bist P1/);
    assert.match(await a.rahmen().evaluate(() => document.body.innerText), /Du bist P2/);
    // Im Spiel wechseln, ohne zurückzugehen.
    await a.p.locator("#koopWechsel #open").tap();
    await a.p.locator('#koopWechsel button[data-game="pong"]').tap();
    await imDialog(b, "Gemeinsam wechseln").tap();
    await Promise.all([a.bisSpiel("pong"), b.bisSpiel("pong")]);
    await a.p.locator("#koopWechsel #open").tap();
    await imDialog(a, "Zur Spielauswahl").tap();
    await Promise.all([a.bisSpiel(""), b.bisSpiel("")]);
    assert.deepEqual([await a.stand(), await b.stand()], ["da", "da"]);
    return [a, b];
  },
  async ablehnen({ browser, url }) {
    const { a, b } = await paar(browser, url);
    await a.starte("dungeon");
    await imDialog(b, "Nicht jetzt").tap();
    await a.p.waitForFunction(() => /abgebrochen/.test(document.getElementById("koopWechsel").shadowRoot.querySelector("dialog").innerText));
    assert.equal(await dialog(b), "");
    await imDialog(a, "Zurück").tap();
    // Beide tippen im selben Augenblick verschiedene Spiele an: eines gewinnt, niemand bleibt hängen.
    await Promise.all([a.starte("memory"), b.starte("pong")]);
    await a.p.waitForFunction(() => KoopRaum.spiel, null, { timeout: 20000 });
    const key = await a.spiel();
    await b.bisSpiel(key);
    return [a, b];
  },
  async minis({ browser, url }) {
    const { a, b } = await paar(browser, url);
    await karte(a, "/minispiele/").tap();
    assert.match(await dialog(a), /Was spielt ihr\?[\s\S]*20 MINISPIELE/);
    assert.doesNotMatch(await dialog(a), /ABENTEUER/);
    await a.p.locator('#koopWechsel button[data-game="vier-gewinnt"]').tap();
    await Promise.all([a.bisSpiel("vier-gewinnt"), b.bisSpiel("vier-gewinnt")]);
    // Steine fallen auf beiden Brettern gleich.
    const f = a.rahmen();
    await f.locator("#board").tap({ position: { x: 30, y: 60 } });
    await pause(900);
    const brett = (g) => g.rahmen().evaluate(() => document.getElementById("board").innerHTML.replace(/\s+/g, " "));
    assert.equal(await brett(a), await brett(b));
    return [a, b];
  },
  async partnerWeg({ browser, url, sag }) {
    const { a, b } = await paar(browser, url);
    await a.starte("tempel");
    await Promise.all([a.bisSpiel("tempel"), b.bisSpiel("tempel")]);
    assert.match(await b.rahmen().evaluate(() => document.body.innerText), /Der Gastgeber wählt das Level/);
    await b.p.close();
    let t = Date.now();
    await a.p.waitForFunction(() => /Tom ist kurz weg/.test(document.getElementById("koopWechsel").shadowRoot.querySelector("dialog").innerText), null, { timeout: 30000 });
    sag(`Partner verschwindet mitten im Spiel: nach ${Date.now() - t} ms steht es da`);
    t = Date.now();
    await b.seite();
    await Promise.all([a.bis("da", 30000), b.bis("da", 30000)]);
    await a.bisSpiel("", 5000);
    sag(`er öffnet die Seite wieder: nach ${Date.now() - t} ms verbunden, beide in der Auswahl`);
    // Noch einmal, diesmal wartet A nicht und geht selbst zurück.
    await a.starte("memory");
    await Promise.all([a.bisSpiel("memory"), b.bisSpiel("memory")]);
    await b.p.close();
    await imDialog(a, "Zur Spielauswahl").tap({ timeout: 30000 });
    await a.bisSpiel("", 3000);
    await a.bis("weg", 20000);
    await b.seite();
    await Promise.all([a.bis("da", 20000), b.bis("da", 20000)]);
    return [a, b];
  },
  async mittenNeuladen({ browser, url, sag }) {
    const { a, b } = await paar(browser, url);
    for (const [wer, x, y] of [["Host", a, b], ["Gast", b, a]]) {
      await a.starte("memory");
      await Promise.all([a.bisSpiel("memory"), b.bisSpiel("memory")]);
      const t = Date.now();
      await x.p.reload({ waitUntil: "domcontentloaded" });
      await Promise.all([x.bisSpiel("", 40000), y.bisSpiel("", 40000)]);
      await Promise.all([x.bis("da", 40000), y.bis("da", 40000)]);
      sag(`${wer} lädt im Spiel neu: nach ${Date.now() - t} ms beide wieder verbunden in der Auswahl`);
      await pause(300);
    }
    return [a, b];
  },
  async zweiterTab({ browser, url }) {
    const { a, b } = await paar(browser, url);
    const erster = a.p;
    await a.seite();
    await a.bis("tab");
    assert.match(await a.text(), /In einem anderen Tab offen/);
    assert.equal(await b.stand(), "da");
    await erster.close();
    await Promise.all([a.bis("da", 20000), b.bis("da", 20000)]);
    return [a, b];
  },
  async loesen({ browser, url }) {
    const { a, b } = await paar(browser, url);
    await a.p.locator("#team .leise", { hasText: "Team lösen" }).tap();
    await Promise.all([a.bis("allein"), b.bis("allein")]);
    assert.match(await b.text(), /Mia hat das Team gelöst/);
    assert.equal(await a.p.evaluate(() => localStorage.abanTeam), undefined);
    assert.equal(await b.p.evaluate(() => localStorage.abanTeam), undefined);
    // Karten öffnen wieder ganz normal.
    await karte(b, "/lebenspfad.html").tap();
    await b.p.waitForURL(/\/lebenspfad/);
    return [a, b];
  },
  async zweiteEinladung({ browser, url }) {
    const { a, b } = await paar(browser, url);
    const c = await geraet(browser, url, "Eva");
    await c.seite();
    await c.p.locator("#team .haupt").tap();
    await c.bis("einladung");
    const link = await c.p.evaluate(() => window.__geteilt.url);
    await b.p.evaluate((h) => (location.hash = h), new URL(link).hash);
    await b.p.waitForFunction(() => /Eva lädt dich ein/.test(document.getElementById("team").innerText));
    await b.p.locator("#team button", { hasText: "Nein" }).tap();
    assert.match(await b.text(), /Mit Mia verbunden/);
    await b.p.evaluate((h) => (location.hash = h), new URL(link).hash);
    await b.p.locator("#team button", { hasText: "Wechseln" }).tap();
    await Promise.all([c.bis("da"), a.bis("allein")]);
    await b.p.waitForFunction(() => /Mit Eva verbunden/.test(document.getElementById("team").innerText));
    return [a, b, c];
  },
  async wunsch({ browser, url }) {
    // «Zu zweit online» im Menü eines Minispiels führt hierher und startet das Spiel, sobald beide da sind.
    const a = await geraet(browser, url, "Mia");
    await a.seite("/spiele.html#zu=memory");
    await a.p.waitForFunction(() => /startet Memory/.test(document.getElementById("team").innerText));
    await a.p.locator("#team .haupt").tap();
    await a.bis("einladung");
    const link = await a.p.evaluate(() => window.__geteilt.url);
    const b = await geraet(browser, url, "Tom");
    await b.seite(link.slice(url.length));
    await Promise.all([a.bisSpiel("memory"), b.bisSpiel("memory")]);
    return [a, b];
  },
  async schnellerFinger({ browser, url }) {
    // Tipp genau in dem Augenblick, in dem beide in den neuen Raum umziehen.
    const [a, b] = await Promise.all([geraet(browser, url, "Mia"), geraet(browser, url, "Tom")]);
    await a.seite();
    await a.p.locator("#team .haupt").tap();
    await a.bis("einladung");
    await a.p.evaluate(() => {
      const uhr = setInterval(() => {
        if (AbanTeam.stand !== "da") return;
        clearInterval(uhr);
        window.__vorUmzug = !AbanTeam.verbunden;
        document.querySelector('.library a[href="/lebenspfad.html"]').click();
      }, 4);
    });
    await b.seite((await a.p.evaluate(() => window.__geteilt.url)).slice(url.length));
    await Promise.all([a.bisSpiel("lebenspfad"), b.bisSpiel("lebenspfad")]);
    assert.equal(await a.p.evaluate(() => window.__vorUmzug), true, "Der Test hat den Umzug verpasst");
    return [a, b];
  },
  async alteAdresse({ browser, url }) {
    const a = await geraet(browser, url, "Mia");
    await a.seite("/minispiele/online.html?spiel=memory");
    await a.p.waitForURL(/\/spiele\.html/);
    await a.p.waitForFunction(() => /Memory/.test(document.getElementById("team")?.innerText || ""));
    return [a];
  },
  async vermittlerWeg({ browser, url, server, sag }) {
    // Der erste Vermittler fällt aus, während A wartet: beide finden sich trotzdem.
    const a = await geraet(browser, url, "Mia");
    await a.seite();
    await a.p.locator("#team .haupt").tap();
    await a.bis("einladung");
    const link = await a.p.evaluate(() => window.__geteilt.url);
    server.aus(0);
    await pause(3000);
    const b = await geraet(browser, url, "Tom");
    const t = Date.now();
    await b.seite(link.slice(url.length));
    await Promise.all([a.bis("da", 80000), b.bis("da", 80000)]);
    sag(`erster Vermittler aus: nach ${Date.now() - t} ms verbunden`);
    return [a, b];
  },
};

(async () => {
  const wahl = (process.env.FALL || "").split(",").filter(Boolean);
  const namen = wahl.length ? wahl : Object.keys(FAELLE);
  const browser = await starteBrowser();
  let rot = 0;
  const reihe = [...namen];
  const arbeiter = async () => {
    for (let name; (name = reihe.shift()); ) {
      const server = await starten(); // eigener Vermittler je Fall
      const t = Date.now(),
        notizen = [];
      const vorher = new Set(browser.contexts());
      try {
        const geraete = await FAELLE[name]({ browser, url: server.url, server, sag: (x) => notizen.push(x) });
        const fehler = geraete.flatMap((g) => g.fehler);
        assert.deepEqual(fehler, [], "Fehler auf der Seite");
        console.log(`ok   ${name} (${((Date.now() - t) / 1000).toFixed(1)} s)`);
        for (const g of geraete) await g.kontext.close();
      } catch (e) {
        rot++;
        console.log(`ROT  ${name} (${((Date.now() - t) / 1000).toFixed(1)} s): ${e.message.split("\n").slice(0, 6).join(" | ")}\n     ${(e.stack.match(/team-test\.cjs:\d+/g) || []).slice(0, 3).join(" < ")}`);
      }
      for (const n of notizen) console.log("     " + n);
      await server.zu();
    }
  };
  await Promise.all(Array.from({ length: Number(process.env.ZUGLEICH) || 4 }, arbeiter));
  await browser.close();
  console.log(rot ? `${rot} von ${namen.length} Fällen rot` : `Alle ${namen.length} Fälle bestanden`);
  process.exit(rot ? 1 : 0);
})();
