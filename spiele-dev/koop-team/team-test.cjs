// Zwei-Geräte-Test für «Zu zweit» (js/arcade-team.js, js/koop-wechsel.js). Echte WebRTC-Verbindung,
// eigener Vermittler auf diesem Rechner, keine Verbindung nach aussen.
//   node spiele-dev/koop-team/team-test.cjs            alle Fälle, vier zugleich
//   FALL=neuladen,link node …/team-test.cjs            nur diese
//   ECHT=1 BASIS=https://abannews.com node …           die Live-Seite über die echten Vermittler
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
    // Noch kein Profil: beide melden sich zuerst an, die Einladung wartet so lange.
    const anmelden = async (g, name) => {
      await g.p.locator("#anmeldung input").fill(name);
      await g.p.locator("text=Nur für mich spielen").tap();
      await g.p.waitForFunction((n) => document.querySelector("#ich b")?.textContent === n, name);
    };
    const a = await geraet(browser, url, "leer", { spielname: "" });
    await a.seite();
    await anmelden(a, "Mia");
    await a.p.locator("#team .haupt").tap();
    await a.bis("einladung");
    const teilen = await a.p.evaluate(() => window.__geteilt.url);
    assert.match(teilen, /&von=Mia$/);
    const b = await geraet(browser, url, "leer2", { spielname: "" });
    await b.seite(teilen.slice(url.length));
    await Promise.all([a.bis("da"), b.bis("da")]);
    assert.match(await b.p.locator("#anmeldung h1").innerText(), /Mia lädt dich ein/);
    assert.match(await a.text(), /Mit deinem Partner verbunden/);
    await anmelden(b, "Tom");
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
      assert.match(new URL(g.p.url()).pathname, /^\/spiele(\.html)?$/);
      assert.equal(await g.p.evaluate(() => getComputedStyle(document.body).display), "block");
      assert.equal(g.rahmen(), undefined);
    }
    // Diesmal startet B: er ist Gastgeber, auch wenn A die Verbindung hält.
    await b.starte("memory");
    await Promise.all([a.bisSpiel("memory"), b.bisSpiel("memory")]);
    assert.match(await b.rahmen().evaluate(() => document.body.innerText), /Du bist Spieler 1/);
    assert.match(await a.rahmen().evaluate(() => document.body.innerText), /Du bist Spieler 2/);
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
    await a.starte("flug");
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
  async nochmal({ browser, url, sag }) {
    // «Nochmal» im Spiel oder ein Neuladen des Spiels: beide landen von selbst in derselben neuen Runde.
    const { a, b } = await paar(browser, url);
    await a.starte("memory");
    await Promise.all([a.bisSpiel("memory"), b.bisSpiel("memory")]);
    const runde = (g) => g.rahmen()?.url() || "";
    const neueRunde = async (was, tun) => {
      const alt = runde(a);
      assert.equal(runde(b), alt);
      const t = Date.now();
      await tun();
      while (runde(a) === alt || runde(a) !== runde(b) || (await a.spiel()) !== "memory" || (await b.spiel()) !== "memory") {
        assert.ok(Date.now() - t < 15000, was + ": keine gemeinsame neue Runde");
        await pause(100);
      }
      sag(`${was}: nach ${Date.now() - t} ms in der neuen Runde`);
      assert.deepEqual([await a.stand(), await b.stand()], ["da", "da"]);
    };
    const bitte = (g) => g.rahmen().evaluate(() => parent.postMessage("nochmal", location.origin));
    await neueRunde("Gast tippt «Nochmal»", async () => {
      await bitte(b);
      await a.p.waitForFunction(() => /Tom will nochmal spielen/.test(document.getElementById("koopWechsel").shadowRoot.querySelector("dialog").innerText), null, { timeout: 5000 });
    });
    // Ist einer schneller, ist der Rahmen des anderen beim Tippen schon weg: auch das ist ein gültiger Ablauf.
    await neueRunde("beide tippen zugleich", () => Promise.allSettled([bitte(a), bitte(b)]));
    await pause(5200); // davor gilt ein Neuladen als Fehler des Spiels
    await neueRunde("Spiel lädt sich neu", () => a.rahmen().evaluate(() => location.reload()));
    // Lädt es sich gleich nach dem Start neu, gehen beide in die Auswahl statt im Kreis.
    await a.rahmen().evaluate(() => location.reload());
    await Promise.all([a.bisSpiel("", 10000), b.bisSpiel("", 10000)]);
    await pause(1500);
    assert.deepEqual([await a.spiel(), await b.spiel()], ["", ""]);
    // Verlässt das Spiel seine Seite (Knopf «‹ Spiele»), ist es keine neue Runde: beide in die Auswahl.
    await a.starte("memory");
    await Promise.all([a.bisSpiel("memory"), b.bisSpiel("memory")]);
    await pause(5200);
    await b.rahmen().evaluate(() => void (location.href = "/spiele.html"));
    await Promise.all([a.bisSpiel("", 10000), b.bisSpiel("", 10000)]);
    await pause(4500); // länger als der Countdown einer neuen Runde
    assert.deepEqual([await a.spiel(), await b.spiel(), await a.stand(), await b.stand()], ["", "", "da", "da"]);
    // Der Browser meldet dabei, dass die Spieleseite nicht in einen Rahmen darf (_headers). Das ist gewollt.
    b.fehler.splice(0, b.fehler.length, ...b.fehler.filter((f) => !/frame-ancestors|'localStorage' property/.test(f)));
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
    await a.p.waitForURL(/\/spiele(\.html)?([?#]|$)/);
    await a.p.waitForFunction(() => /Memory/.test(document.getElementById("team")?.innerText || ""));
    return [a];
  },
  async netzwand({ browser, url, sag }) {
    // B sitzt in einem Netz ohne direkten Weg. Beide erfahren den Grund, und nach dem Netzwechsel klappt es von selbst.
    const a = await geraet(browser, url, "Mia");
    await a.seite();
    await a.p.locator("#team .haupt").tap();
    await a.bis("einladung");
    const link = await a.p.evaluate(() => window.__geteilt.url);
    const b = await geraet(browser, url, "Tom", { dicht: true });
    const t = Date.now();
    await b.seite(link.slice(url.length));
    await b.bis("netzwand", 40000);
    sag(`kein direkter Weg: B weiss es nach ${Date.now() - t} ms`);
    assert.match(await b.text(), /Mia ist da, aber eure Netze passen nicht zusammen/);
    await a.bis("netzwand", 60000);
    sag(`A weiss es nach ${Date.now() - t} ms`);
    await b.p.evaluate(() => (window.__dicht = false));
    const t2 = Date.now();
    await Promise.all([a.bis("da", 60000), b.bis("da", 60000)]);
    sag(`Netz gewechselt: nach ${Date.now() - t2} ms verbunden`);
    return [a, b];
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
  const basis = process.env.BASIS;
  // Vermittler ausschalten und Netze sperren geht nur auf diesem Rechner.
  const namen = wahl.length ? wahl : Object.keys(FAELLE).filter((n) => process.env.ECHT !== "1" || !["vermittlerWeg", "netzwand"].includes(n));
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
        const geraete = await FAELLE[name]({ browser, url: basis || server.url, server, sag: (x) => notizen.push(x) });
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
