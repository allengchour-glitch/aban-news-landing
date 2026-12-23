// Startet jedes Koop-Spiel auf zwei Geräten und führt beide wieder zurück in die Auswahl.
//   node spiele-dev/koop-team/alle-spiele.cjs             alle Spiele, vier Paare zugleich
//   SPIELE=flug,memory node …/alle-spiele.cjs             nur diese
//   BILDER=/tmp/bilder node …/alle-spiele.cjs             dazu je Gerät ein Bild
//   ECHT=1 BASIS=https://abannews.com node …              die Live-Seite über die echten Vermittler
const fs = require("node:fs");
const path = require("node:path");
const { starten } = require("./server.cjs");
const { starteBrowser, paar } = require("./geraet.cjs");
const GROSS = ["traumhaus", "flug", "dungeon", "survivor", "tempel", "zusammen", "lebenspfad"];
const BILDER = process.env.BILDER;

function minispiele() {
  const fenster = {};
  const datei = path.join(__dirname, "../../js/minispiele-mix/catalog.js");
  new Function("window", fs.readFileSync(datei, "utf8"))(fenster);
  return fenster.MixCatalog.map((m) => m.s);
}

async function spiele({ a, b, reihe, meldung }) {
  let nr = 0;
  for (let key; (key = reihe.shift()); ) {
    const [wer, partner] = nr++ % 2 ? [b, a] : [a, b]; // abwechselnd schlägt der andere vor
    const t = Date.now();
    try {
      const vorher = [await a.spielpost(), await b.spielpost()];
      await wer.starte(key);
      await Promise.all([a.bisSpiel(key, 60000), b.bisSpiel(key, 60000)]);
      const start = Date.now() - t;
      // Manche Spiele schicken erst beim ersten Zug etwas: dann bleibt die Zahl auf 0.
      await a.p.waitForTimeout(2000);
      const post = [(await a.spielpost()) - vorher[0], (await b.spielpost()) - vorher[1]];
      // Was nur ohne Partner Sinn hat, ist im gemeinsamen Spiel weg.
      for (const g of [a, b]) {
        const offen = await g.rahmen().evaluate(() => [...document.querySelectorAll("[data-zweit]")].filter((e) => getComputedStyle(e).display !== "none").length);
        if (offen) throw Error(offen + " Stellen mit data-zweit sind sichtbar");
      }
      if (BILDER)
        for (const g of [a, b]) await g.p.screenshot({ path: path.join(BILDER, `${key}-${g === a ? "a" : "b"}.png`) });
      await partner.p.goBack(); // «Zurück» am Handy des anderen
      await Promise.all([a.bisSpiel("", 10000), b.bisSpiel("", 10000)]);
      const stand = [await a.stand(), await b.stand()];
      meldung(key, stand.every((s) => s === "da"), `Start ${start} ms, Spielpost ${post.join("/")}, danach ${stand.join("/")}`);
    } catch (e) {
      const wo = await Promise.all([a, b].map(async (g) => `${await g.stand()} «${await g.spiel()}»`)).catch(() => []);
      meldung(key, false, e.message.split("\n")[0] + " | " + wo.join(" | "));
      return; // dieses Paar hängt, die übrigen Spiele nimmt ein anderes
    }
  }
}

(async () => {
  const wahl = (process.env.SPIELE || "").split(",").filter(Boolean);
  const reihe = wahl.length ? wahl : [...GROSS, ...minispiele()];
  const zahl = reihe.length;
  if (BILDER) fs.mkdirSync(BILDER, { recursive: true });
  const browser = await starteBrowser();
  let rot = 0,
    fertig = 0;
  const meldung = (key, ok, text) => {
    fertig++;
    if (!ok) rot++;
    console.log(`${ok ? "ok  " : "ROT "} ${key}: ${text}`);
  };
  await Promise.all(
    Array.from({ length: Math.min(zahl, Number(process.env.ZUGLEICH) || 4) }, async () => {
      while (reihe.length) {
        const server = await starten();
        const { a, b } = await paar(browser, process.env.BASIS || server.url);
        await spiele({ a, b, reihe, meldung });
        const fehler = [...a.fehler, ...b.fehler];
        if (fehler.length) meldung("Seitenfehler", false, JSON.stringify(fehler).slice(0, 600));
        await a.kontext.close();
        await b.kontext.close();
        await server.zu();
      }
    }),
  );
  await browser.close();
  console.log(rot ? `${rot} rot` : `Alle ${zahl} Spiele starten auf beiden Geräten und führen beide zurück`);
  process.exit(rot || fertig < zahl ? 1 : 0);
})();
