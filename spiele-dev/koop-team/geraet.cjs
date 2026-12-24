// Ein «Gerät» = eigener Browser-Kontext mit eigenem Speicher. Die Vermittlung läuft über server.cjs,
// die Datenkanäle sind echtes WebRTC.
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || "playwright");
// ECHT=1: über die echten Vermittler im Internet statt über server.cjs, zum Beispiel für die Live-Seite.
const ECHT = process.env.ECHT === "1";
const starteBrowser = () =>
  chromium.launch({
    executablePath: process.env.NEON_CHROME,
    ...(ECHT && process.env.HTTPS_PROXY ? { proxy: { server: process.env.HTTPS_PROXY, bypass: "127.0.0.1,localhost" } } : {}),
    args: ["--no-sandbox", "--enable-unsafe-swiftshader", "--use-angle=swiftshader", "--disable-features=WebRtcHideLocalIpsWithMdns", "--autoplay-policy=no-user-gesture-required"],
  });
async function geraet(browser, basis, name, { breite = 390, hoehe = 844, spielname = name, dicht = false, nurUmleitung = false } = {}) {
  const kontext = await browser.newContext({ viewport: { width: breite, height: hoehe }, hasTouch: true, isMobile: true, locale: "de-CH" });
  await kontext.addInitScript(({ spielname, echt, dicht, nurUmleitung }) => {
    window.__dicht = dicht; // ein Netz, das keinen direkten Weg zulässt
    if (spielname && !localStorage.getItem("abanArcade")) localStorage.setItem("abanArcade", JSON.stringify({ name: spielname }));
    // Schon angemeldet, aber nur für sich: den Anmeldeschirm prüft hub-test.cjs.
    if (spielname && !localStorage.getItem("abanProfile")) localStorage.setItem("abanProfile", JSON.stringify({ aktiv: "p1", liste: [{ id: "p1", name: spielname, bild: 0, online: false }] }));
    navigator.share = (d) => ((window.__geteilt = d), Promise.resolve());
    let Echt;
    // Zählt, was vom Spiel des Partners ankommt (Umschlag aus js/koop-wechsel.js).
    window.__spielpost = 0;
    const zaehlen = (c) => c?.on("data", (d) => d?.t === "__aban_pair1" && d.op === "play" && window.__spielpost++);
    window.__offen = 0; // offene Datenkanäle, egal in welchem Spiel
    const oeffner = (c) => c?.on("open", () => window.__offen++);
    Object.defineProperty(window, "Peer", {
      configurable: true,
      get: () => Echt,
      set(v) {
        Echt = class extends v {
          constructor(id, o) {
            if (id && typeof id === "object") [id, o] = [undefined, id]; // PeerJS erlaubt auch nur die Einstellungen
            super(id, echt ? o : { ...o, host: location.hostname, port: +location.port, secure: false, path: "/m" + (o?.host === "peerjs.92k.de" ? 1 : 0) + "/", config: nurUmleitung ? { iceServers: o.config.iceServers, iceTransportPolicy: "relay" } : { iceServers: [], iceTransportPolicy: window.__dicht ? "relay" : "all" } });
            this.on("connection", zaehlen);
            this.on("connection", oeffner);
          }
          connect(...a) {
            const c = super.connect(...a);
            zaehlen(c);
            oeffner(c);
            return c;
          }
        };
      },
    });
  }, { spielname, echt: ECHT, dicht, nurUmleitung });
  const fehler = [];
  const g = {
    name,
    kontext,
    fehler,
    async seite(pfad = "/spiele.html") {
      const p = await kontext.newPage();
      p.on("pageerror", (e) => {
        // PeerJS meldet das selbst, wenn man genau beim Kanalaufbau trennt. Ohne Folge für die Seite.
        if (!/_initializeDataChannel/.test(e.message)) fehler.push(name + ": " + e.message);
      });
      p.on("console", (m) => {
        const wo = m.text() + m.location().url;
        if (ECHT && /peerjs\.92k\.de/.test(wo)) return; // der zweite Vermittler ist nicht von überall erreichbar
        if (m.type() === "error" && !/api\/|favicon|ERR_CONNECTION|status of (40|503)|WebSocket connection/.test(wo)) fehler.push(name + " Konsole: " + m.text().slice(0, 200));
      });
      await p.goto(basis + pfad, { waitUntil: "domcontentloaded" });
      g.p = p;
      return p;
    },
    stand: () => g.p.evaluate(() => window.AbanTeam?.stand),
    team: () => g.p.evaluate(() => window.AbanTeam?.team),
    spiel: () => g.p.evaluate(() => window.KoopRaum?.spiel || ""),
    text: () => g.p.locator("#team").innerText(),
    // Wartet auf einen Stand und meldet, wie lange es gedauert hat.
    async bis(stand, ms = 20000) {
      const t = Date.now();
      await g.p.waitForFunction((s) => window.AbanTeam?.stand === s, stand, { timeout: ms, polling: 50 });
      return Date.now() - t;
    },
    // Verbunden und im endgültigen Raum.
    verbunden: (ms = 20000) => g.p.waitForFunction(() => window.AbanTeam?.verbunden, null, { timeout: ms, polling: 50 }),
    starte: (key) => g.p.evaluate((k) => AbanTeam.spiele(k), key),
    async bisSpiel(key, ms = 30000) {
      const t = Date.now();
      await g.p.waitForFunction((k) => (window.KoopRaum?.spiel || "") === k, key, { timeout: ms, polling: 50 });
      return Date.now() - t;
    },
    spielpost: () => g.p.evaluate(() => window.__spielpost),
    rahmen: () => g.p.frames().find((f) => /[?&]duo=1/.test(f.url())),
  };
  return g;
}
// Zwei Geräte, fertig verbunden.
async function paar(browser, basis, opt = {}) {
  const [a, b] = await Promise.all([geraet(browser, basis, "Mia", opt), geraet(browser, basis, "Tom", opt)]);
  await a.seite();
  await a.p.locator("#team .haupt").tap();
  await a.bis("einladung");
  const link = await a.p.evaluate(() => window.__geteilt.url);
  await b.seite(link.slice(basis.length));
  await Promise.all([a.verbunden(), b.verbunden()]);
  return { a, b, link };
}
module.exports = { starteBrowser, geraet, paar };
